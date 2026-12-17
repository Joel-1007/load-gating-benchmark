"""Part F: semi-synthetic positive control.  python positive_control.py CONDITION REPLICATE"""
import sys

import numpy as np
import pandas as pd
import torch
from scipy.signal import lfilter

from common import OUT, run
from gating import baseline, evaluate, real
from gating.dataset import assemble
from gating.network import fit_predict

CONDITIONS = {"null": (0, 0), "noise_only": (0, 1), "effect_025": (.25, 0), "effect_05": (.5, 0), "effect_05_noise": (.5, 1)}
EPOCHS, SEEDS = 160, range(5)


def simulate(cond, rep):
    d, k = CONDITIONS[cond]
    r = np.random.default_rng([list(CONDITIONS).index(cond), rep])
    tz, T = run.SETUP["FR"][0], real.temperature("FR")
    full = pd.date_range(T.index[0], T.index[-1], freq="h")
    T = T.reindex(full).interpolate()  # simulated load only: the few missing weather days are bridged here
    loc = full.tz_convert(tz)
    obs = run.series("FR", "actual")["hourly"]
    obs = obs[(obs.index >= "2016-01-01") & (obs.index < "2023-01-01")]
    ol = obs.index.tz_convert(tz)
    prof = obs.groupby([ol.day_of_week, ol.hour]).mean().unstack().to_numpy()[loc.day_of_week, loc.hour]
    day = loc.tz_localize(None).normalize()
    all_days = pd.date_range(day[0], day[-1])
    R = np.empty(len(all_days), int)
    R[0] = r.integers(2)
    for i in range(1, len(R)):
        R[i] = R[i - 1] ^ (r.random() < 1 / 21)
    R = pd.Series(R, index=all_days)
    on = R.reindex(day).to_numpy()
    t = T.to_numpy()
    noise = lfilter([np.sqrt(1 - .95 ** 2)], [1, -.95], r.normal(size=len(t)))
    y = prof + (1 + d * on) * (1500 * np.maximum(0, 15 - t) + 500 * np.maximum(0, t - 22)) + 700 * (1 + k * on) * noise
    return pd.Series(y, index=full), T, R, tz


def main(cond, rep):
    torch.set_num_threads(2)
    y, T, R, tz = simulate(cond, rep)
    days = pd.date_range("2016-02-01", "2025-12-30")
    D = assemble(y, T, days, tz, set())
    tr, te = np.asarray(days <= "2022-12-30"), np.asarray(days >= "2024-01-01")
    z, *_ = baseline.standardise(baseline.variability(baseline.stored_errors(y, T, tz, "2016-01", "2025-12"), days, tz), tr)
    on = R.reindex(days).to_numpy()
    ideal = (on - on[tr].mean()) / on[tr].std()
    rows, Y = [], D.Y[te]
    for sig, s in (("study signal", z.to_numpy()), ("true regime", ideal)):
        for c in ("ungated", "real", "shuffled", "signal_input"):
            if c == "ungated" and sig == "true regime":
                continue
            p = np.mean([fit_predict(D.X[tr], D.Y[tr], s[tr], D.X[te], s[te], c, q, EPOCHS) for q in SEEDS], axis=0)
            e = evaluate.daily_mae(Y, p)
            rows.append((cond, rep, "none" if c == "ungated" else sig, c, e.mean(), e[on[te] == 1].mean(), e[on[te] == 0].mean(),
                         z[te][on[te] == 1].mean(), z[te][on[te] == 0].mean()))
    pd.DataFrame(rows, columns=["condition", "replicate", "signal", "config", "mae", "mae_on", "mae_off", "z_on", "z_off"]) \
        .to_csv(OUT / f"F_{cond}_{rep}.csv", index=False)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
