"""The confirmatory run for one dataset. Written after the freeze; all modelling code is in the frozen gating/ package.

  python run_experiment.py FR|IT|GEFCOM             real run: needs docs/decisions/TRAINING_AUTHORISED.md
  python run_experiment.py FR|IT|GEFCOM --rehearsal same steps on made-up load and temperature, tiny settings
  ... --epochs-only | --worker K/N                  only choose the epochs | only forecast every N-th month from K (0-based)
  python run_experiment.py --verdict                the protocol's success rule, from the FR and IT results

It stops if any frozen file has changed. Finished months are kept, so an interrupted run continues where it stopped.
launch.sh runs the epoch choice, then the months in parallel workers, then the tables. Workers do not change results:
each month is trained from its own fixed seeds.
"""
import datetime as dt
import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

import freeze
import pilot
from audit_entsoe_full import series
from gating import baseline, evaluate, experiment, gefcom, real, references
from gating.dataset import assemble

SEEDS, EPOCHS_MAX, REPS = range(10), 200, 10_000
SETUP = {  # tz, first month with stored errors, validation year, test months
    "FR": (pilot.TZ["FR"], "2016-01", 2023, pd.period_range("2024-01", "2025-12", freq="M")),
    "IT": (pilot.TZ["IT"], "2016-01", 2023, pd.period_range("2024-01", "2025-12", freq="M")),
    "GEFCOM": (gefcom.TZ, "2006-01", 2009, pd.period_range("2010-01", "2011-12", freq="M"))}


def log(*a):
    print(dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), *a, flush=True)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(name):
    """Hourly load and temperature, assembled days, period of each day, cold and hot flags, operator forecast."""
    if name == "GEFCOM":
        y, temp = gefcom.hourly()
        data, period = gefcom.load_gefcom()
        s = pd.read_csv("reports/gefcom_stress_days.csv", parse_dates=["local_day"]).set_index("local_day")
        flag = lambda k: s[k].reindex(data.days, fill_value=False).to_numpy(bool)
        return y, temp, data, period.to_numpy(), flag("cold"), flag("hot"), None
    data, info = real.load_country(name)
    return (series(name, "actual")["hourly"], real.temperature(name), data, info.period.to_numpy(),
            info.cold.to_numpy(bool), info.hot.to_numpy(bool), series(name, "dayahead")["hourly"])


def make_up(index, tz):
    """Made-up load and temperature with a daily, weekly and yearly pattern. Uses no observed value."""
    r, loc = np.random.default_rng(0), index.tz_convert(tz)
    t = 14 - 10 * np.cos(2 * np.pi * loc.day_of_year / 365) + 3 * np.sin(2 * np.pi * loc.hour / 24)
    t = pd.Series(t + r.normal(0, 1, len(index)), index=index)
    y = 1000 + 15 * (t - 16).abs() + 100 * np.sin(2 * np.pi * (loc.hour - 6) / 24) - 80 * (loc.day_of_week >= 5)
    return y + r.normal(0, 10, len(index)), t


def main(name, rehearsal, epochs_only=False, worker=None):
    changed, n = freeze.check()
    if changed:
        sys.exit(f"Frozen files changed, stopping: {changed[:10]}")
    if not rehearsal:
        experiment.require_authorisation()
    torch.set_num_threads(2)
    out = Path("results_rehearsal" if rehearsal else "results") / name
    out.mkdir(parents=True, exist_ok=True)
    tz, first, val_year, months = SETUP[name]
    seeds, most, reps = (range(2), 3, 200) if rehearsal else (SEEDS, EPOCHS_MAX, REPS)
    log(name, "rehearsal on made-up data" if rehearsal else "REAL RUN", "| frozen files unchanged:", n)

    y, temp, data, period, cold, hot, operator = load(name)
    if rehearsal:
        y, temp = make_up(y.index, tz)
        data, operator = assemble(y, temp, data.days, tz, set()), None if operator is None else y + 5
    train, test = period == "training", period == "test"
    stress = cold | hot
    log("days", {p: int((period == p).sum()) for p in ("training", "validation", "test")},
        "| stress days", int(stress[test].sum()))

    err = baseline.stored_errors(y, temp, tz, first, str(months[-1]))
    v = baseline.variability(err, data.days, tz)
    if v.isna().any():
        sys.exit(f"{int(v.isna().sum())} eligible days have no gate signal, stopping")
    z, mu, sd = baseline.standardise(v, train)
    if worker is None:
        pd.DataFrame({"v": v, "z": z}).rename_axis("local_day").to_csv(out / "gate_signal.csv")
    log("baseline errors stored")

    f = out / "epochs.json"
    if worker and not f.exists():
        sys.exit("choose the epochs before starting workers")
    if not f.exists():
        e, table = experiment.choose_epochs(data, z, val_year, most, seeds, synthetic=rehearsal)
        table.to_csv(out / "validation_mae_by_epoch.csv")
        f.write_text(json.dumps({"epochs": e}))
    epochs = json.loads(f.read_text())["epochs"]
    log("epochs chosen on", val_year, ":", epochs)

    if epochs_only:
        return
    (out / "months").mkdir(exist_ok=True)
    for m in months[worker[0]::worker[1]] if worker else months:
        f = out / "months" / f"{m}.npz"
        if not f.exists():
            days, p = experiment.run(data, z, [m], epochs, seeds, synthetic=rehearsal)
            tmp = f.with_suffix(".tmp.npz")
            np.savez_compressed(tmp, days=days.strftime("%Y-%m-%d").to_numpy(str), **p)
            tmp.replace(f)
            log("month", m, "done")
    if worker:
        return log("worker finished")
    parts = [np.load(out / "months" / f"{m}.npz") for m in months]
    days = data.days[test]
    if list(np.concatenate([q["days"] for q in parts])) != list(days.strftime("%Y-%m-%d")):
        sys.exit("forecast days differ from the test days, stopping")
    preds = {c: np.concatenate([q[c] for q in parts], axis=1) for c in experiment.CONFIGS}

    Y, main_ = data.Y[test], {c: p.mean(0) for c, p in preds.items()}
    lgb_days, lgb_err, record = references.lightgbm(data, z, months)
    if not lgb_days.equals(days):
        sys.exit("LightGBM days differ from the test days, stopping")
    errs = {c: evaluate.errors(Y, p) for c, p in main_.items()}
    errs |= {"seasonal_naive": references.seasonal_naive(data, test),
             "regression_baseline": references.to_days(err, days, tz), "lightgbm": lgb_err}
    if operator is not None:
        errs["operator_forecast"] = references.to_days(y - operator, days, tz)
    groups = {"all": np.ones(len(days), bool), "stress": stress[test], "cold": cold[test], "hot": hot[test]}

    comparison = evaluate.compare(Y, main_, days, stress[test], reps)
    comparison.to_csv(out / "comparison.csv", index=False)
    evaluate.accuracy(errs, groups).to_csv(out / "accuracy.csv", index=False)
    for g in ("all", "stress"):
        evaluate.by_hour(errs, groups[g]).to_csv(out / f"mae_by_hour_{g}.csv")
    table, wins = evaluate.seed_wins(Y, preds, stress[test])
    table.rename_axis("seed").to_csv(out / "stress_mae_by_seed.csv")
    daily = pd.DataFrame({k: np.nanmean(np.abs(e), axis=(1, 2)) for k, e in errs.items()}, index=days)
    daily.assign(cold=cold[test], hot=hot[test]).rename_axis("local_day").to_csv(out / "daily_mae.csv")
    (out / "lightgbm_parameters.json").write_text(json.dumps(record, indent=1))
    (out / "run.json").write_text(json.dumps(dict(
        dataset=name, rehearsal=rehearsal, finished_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        epochs=epochs, seeds=list(seeds), bootstrap_samples=reps, signal_mean=mu, signal_sd=sd,
        share_of_seeds_gate_better_on_stress_days=wins, missing_hours={k: int((np.isnan(e) & ~np.isnan(Y)).sum())
                                                                     for k, e in errs.items()},
        freeze_manifest_sha256=sha(freeze.MANIFEST), script_sha256=sha(__file__), python=platform.python_version(),
        torch=torch.__version__, numpy=np.__version__, pandas=pd.__version__), indent=1))
    log("finished")


def verdict(folder="results"):
    r = {}
    for c in ("FR", "IT"):
        if json.loads((Path(folder) / c / "run.json").read_text())["rehearsal"] != (folder != "results"):
            sys.exit("rehearsal and real results are mixed, stopping")
        r[c] = pd.read_csv(Path(folder) / c / "comparison.csv")
        print(c, r[c].round(3).to_string(index=False), sep="\n")
    print("\nHypothesis", "SUPPORTED" if evaluate.supported(r) else "NOT SUPPORTED",
          "under the protocol's rule" + (" (made-up data: no meaning)" if folder != "results" else ""))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--verdict":
        verdict("results_rehearsal" if "--rehearsal" in args else "results")
    elif args and args[0] in SETUP and set(args[1:]) <= {"--rehearsal", "--epochs-only"}:
        main(args[0], "--rehearsal" in args, "--epochs-only" in args)
    elif len(args) >= 3 and args[0] in SETUP and args[1] == "--worker" and set(args[3:]) <= {"--rehearsal"}:
        main(args[0], "--rehearsal" in args, worker=tuple(map(int, args[2].split("/"))))
    else:
        sys.exit(__doc__)
