"""Parts 1-5, 7 and 8 of followup_analysis/PLAN.md for one dataset.  python followup_analysis/analyses.py FR|IT|GEFCOM

Trains nothing. The networks' forecasts come from results/*/months. The regression baseline's hourly errors are
recomputed with the frozen gating.baseline code (least squares, deterministic) and checked against the saved daily MAE.
"""
import sys
from pathlib import Path

import holidays
import numpy as np
import pandas as pd
from scipy.stats import rankdata

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "exploratory"))
from common import ci, evaluate, run, saved, week_draws  # noqa: E402
from gating import baseline, references  # noqa: E402

NAME = sys.argv[1]
OUT = Path("followup_analysis/results/by_dataset")
OUT.mkdir(parents=True, exist_ok=True)
NETS = ("real", "ungated", "shuffled", "signal_input", "constant")
COUNTRY, YEARS = {"FR": ("FR", range(2016, 2026)), "IT": ("IT", range(2016, 2026)),
                  "GEFCOM": ("US", range(2005, 2013))}[NAME]


def save(rows, part):
    pd.DataFrame(rows).assign(dataset=NAME).to_csv(OUT / f"{part}_{NAME}.csv", index=False)


# ---------------------------------------------------------------- data
y, temp, _, period, _, _, operator = run.load(NAME)
data, te, daily, z, preds = saved(NAME)
days, Y = daily.index, data.Y[te]
cold, hot = daily.cold.to_numpy(bool), daily.hot.to_numpy(bool)
stress = cold | hot
zt = z.reindex(days).to_numpy()
tz, first, _, months = run.SETUP[NAME]
err = baseline.stored_errors(y, temp, tz, first, str(months[-1]))
errs = {c: evaluate.errors(Y, preds[c].mean(0)) for c in NETS}
errs |= {"seasonal_naive": references.seasonal_naive(data, te), "regression_baseline": references.to_days(err, days, tz)}
if operator is not None:
    errs["operator_forecast"] = references.to_days(y - operator, days, tz)
check = {k: np.abs(np.nanmean(np.abs(e), axis=(1, 2)) - daily[k].to_numpy()).max() for k, e in errs.items()}
assert max(check.values()) < 1e-6, check  # every hourly error reproduces the saved daily MAE
groups = {"all": np.ones(len(days), bool), "stress": stress, "cold": cold, "hot": hot}
mae = {k: daily[k].to_numpy() for k in daily.columns if k not in ("cold", "hot")}

# ---------------------------------------------------------------- 1. scale-free accuracy
load_day = np.nanmean(Y, axis=(1, 2))
flat = Y.reshape(len(Y), -1)
peak = np.nanargmax(flat, axis=1)
rows = []
for k in mae:
    e = errs.get(k)
    for g, m in groups.items():
        r = dict(model=k, days=g, n=int(m.sum()), mae=mae[k][m].mean(),
                 nmae_pct=100 * mae[k][m].mean() / load_day[m].mean(),
                 skill_vs_weekly_repeat=1 - mae[k][m].mean() / mae["seasonal_naive"][m].mean())
        if e is None:  # LightGBM: only daily MAE was saved
            r |= dict(mape_pct=np.nan, peak_hour_mae=np.nan, note="hourly forecasts not saved")
        else:
            r |= dict(mape_pct=100 * np.nanmean(np.abs(e) / Y, axis=(1, 2))[m].mean(),
                      peak_hour_mae=np.abs(e.reshape(len(e), -1)[np.arange(len(e)), peak])[m].mean(), note="")
        rows.append(r)
save(rows, "1_scale_free")


# ---------------------------------------------------------------- 2. Diebold-Mariano
def dm(d, lag=7):
    d = d - d.mean()
    n = len(d)
    v = (d @ d) / n + 2 * sum((1 - k / (lag + 1)) * (d[k:] @ d[:-k]) / n for k in range(1, lag + 1))
    return np.sqrt(v / n)


from scipy.stats import norm  # noqa: E402
cmp = pd.read_csv(f"results/{NAME}/comparison.csv")
rows = []
for c in ("ungated", "shuffled", "signal_input", "constant"):
    for g, m in (("all", groups["all"]), ("stress", stress)):
        d = (mae["real"] - mae[c])[m]
        se = dm(d)
        t = d.mean() / se
        b = cmp[(cmp.control == c) & (cmp.days == g)]
        rows.append(dict(control=c, days=g, n=len(d), mean_d=d.mean(), nw_se=se, dm_stat=t,
                         p_two_sided=2 * norm.sf(abs(t)),
                         protocol_upper95=b.upper95.iloc[0] if len(b) else np.nan,
                         protocol_passed=b.passed.iloc[0] if len(b) else np.nan))
save(rows, "2_diebold_mariano")

# ---------------------------------------------------------------- 3. signed bias
rows = []
for c in NETS:
    e = errs[c]
    s, n = np.nansum(e, axis=(1, 2)), np.sum(~np.isnan(e), axis=(1, 2))
    for g, m in (("all", groups["all"]), ("cold", cold), ("hot", hot)):
        lo, hi = ci([s[m][i].sum() / n[m][i].sum() for i in week_draws(days[m])])
        rows.append(dict(config=c, days=g, n=int(m.sum()), bias=s[m].sum() / n[m].sum(), lo90=lo, hi90=hi))
save(rows, "3_bias")

# ---------------------------------------------------------------- 4. structure and signal
wk, rows = evaluate.weeks(days), []
for label, a, b in (("structure: constant - ungated", "constant", "ungated"),
                    ("signal: real - constant", "real", "constant")):
    d = mae[a] - mae[b]
    for g, m in (("all", groups["all"]), ("stress", stress)):
        boot = evaluate.week_bootstrap(d, wk, m, 10_000, 0)
        rows.append(dict(split=label, days=g, n=int(m.sum()), mean_d=d[m].mean(),
                         change_pct=100 * (mae[a][m].mean() / mae[b][m].mean() - 1),
                         lo90=np.quantile(boot, .05), hi90=np.quantile(boot, .95), upper95=np.quantile(boot, .95)))
save(rows, "4_gate_split")

# ---------------------------------------------------------------- 5. signal diagnostics
other = ~stress
rows = []
for g, m in (("stress", stress), ("cold", cold), ("hot", hot), ("other", other), ("all", groups["all"])):
    lo, hi = ci([zt[m][i].mean() for i in week_draws(days[m])]) if m.any() else (np.nan, np.nan)
    rows.append(dict(group=g, n=int(m.sum()), mean_z=zt[m].mean() if m.any() else np.nan,
                     median_z=np.median(zt[m]) if m.any() else np.nan, lo90=lo, hi90=hi))
save(rows, "5a_z_by_group")


def auc(score, positive):
    r = rankdata(score)
    p, n = positive.sum(), (~positive).sum()
    return (r[positive].sum() - p * (p + 1) / 2) / (p * n)


rows = []
for g, m in (("all", groups["all"]), ("stress", stress)):
    u = mae["ungated"][m]
    top = u >= np.quantile(u, .9)
    rows.append(dict(days=g, n=int(m.sum()), n_top=int(top.sum()), auc=auc(zt[m], top)))
save(rows, "5b_auc")

hol = set(holidays.country_holidays(COUNTRY, years=YEARS))
is_hol = np.array([d.date() in hol for d in days])
in_win = np.array([any((d - pd.Timedelta(days=k)).date() in hol for k in range(1, 9)) for d in days])
topz = zt >= np.quantile(zt, .9)


def r2(X, v):
    fit = X @ np.linalg.lstsq(X, v, rcond=None)[0]
    return 1 - ((v - fit) ** 2).sum() / ((v - v.mean()) ** 2).sum()


one = np.ones(len(days))
M = np.eye(12)[days.month - 1][:, 1:]
base = mae["regression_baseline"]
save([dict(days_with_holiday_in_window_pct=100 * in_win.mean(),
           top_decile_z_with_holiday_in_window_pct=100 * in_win[topz].mean(),
           mean_z_with=zt[in_win].mean(), mean_z_without=zt[~in_win].mean(),
           r2_holiday=r2(np.column_stack([one, in_win]), zt),
           r2_holiday_and_month=r2(np.column_stack([one, in_win, M]), zt),
           r2_month_only=r2(np.column_stack([one, M]), zt),
           baseline_mae_all=base.mean(), baseline_mae_without_holiday_days=base[~is_hol].mean(),
           baseline_mae_without_holiday_in_window=base[~in_win].mean(),
           n_holiday_days=int(is_hol.sum()))], "5c_holidays")

worst = base >= np.quantile(base, .95)
wd = set(days[worst])
after = np.array([any(d - pd.Timedelta(days=k) in wd for k in range(1, 8)) for d in days])
save([dict(n_worst_baseline_days=int(worst.sum()), worst_days_that_are_holidays=int((worst & is_hol).sum()),
           share_top_decile_z_after_pct=100 * after[topz].mean(), share_all_days_after_pct=100 * after.mean())],
     "5d_after_failure")

prev_stress = np.r_[False, stress[:-1] & (np.diff(days.values).astype("timedelta64[D]").astype(int) == 1)]
onset = stress & ~prev_stress
d = mae["real"] - mae["ungated"]
rows = []
for g, m in (("stress", stress), ("cold", cold), ("hot", hot)):
    a, b = m & onset, m & ~onset
    if not (a.any() and b.any()):
        rows.append(dict(group=g, n_onset=int(a.sum()), n_later=int(b.sum())))
        continue
    draws = [i for i in week_draws(days) if a[i].any() and b[i].any()]
    lo, hi = ci([d[i][a[i]].mean() - d[i][b[i]].mean() for i in draws])
    rows.append(dict(group=g, n_onset=int(a.sum()), n_later=int(b.sum()), d_onset=d[a].mean(), d_later=d[b].mean(),
                     onset_minus_later=d[a].mean() - d[b].mean(), lo90=lo, hi90=hi,
                     z_onset=zt[a].mean(), z_later=zt[b].mean()))
save(rows, "5e_onset")

pd.DataFrame({"z": zt, "cold": cold, "hot": hot, "holiday": is_hol, "holiday_in_window": in_win},
             index=days).rename_axis("local_day").to_csv(OUT / f"daily_{NAME}.csv")

# ---------------------------------------------------------------- 7. epochs
v = pd.read_csv(f"results/{NAME}/validation_mae_by_epoch.csv", index_col=0)
import json  # noqa: E402
shared = json.loads(Path(f"results/{NAME}/epochs.json").read_text())["epochs"]
save([dict(config=c, shared_epoch=shared, own_best_epoch=int(v[c].idxmin()), own_best_mae=v[c].min(),
           mae_at_shared=v[c].loc[shared], difference=v[c].loc[shared] - v[c].min()) for c in v.columns], "7_epochs")

# ---------------------------------------------------------------- 8. US values
if NAME == "GEFCOM":
    X, n = data.X[te], data.names
    col = lambda s: X[:, [i for i, v in enumerate(n) if v.startswith(s)]]
    tmin, tmax = col("temp_h").min(1), col("temp_h").max(1)
    C = np.column_stack([col("weekday_"), col("year_"), col("holiday"), tmin, tmax, tmin ** 2, tmax ** 2,
                         col("load_d2").mean(1), col("load_d7").mean(1), col("load_d1").mean(1)])
    C = np.column_stack([one, (C - C.mean(0)) / np.where(C.std(0) > 0, C.std(0), 1)])
    ly, firsty = np.log(mae["ungated"]), np.asarray(days.year == days.year[0])
    oos = lambda Mx: 1 - ((ly[~firsty] - Mx[~firsty] @ np.linalg.lstsq(Mx[firsty], ly[firsty], rcond=None)[0]) ** 2
                          ).sum() / ((ly[~firsty] - ly[~firsty].mean()) ** 2).sum()
    rank = pd.Series(zt, index=days).groupby(days.year).rank(pct=True).to_numpy()
    save([dict(version=k, r2_year2=oos(Mx)) for k, Mx in
          (("without z", C), ("z as used", np.column_stack([C, zt])),
           ("z clipped to [-3, 3]", np.column_stack([C, np.clip(zt, -3, 3)])),
           ("z rank within year", np.column_stack([C, rank])))] +
         [dict(version="z in test period", mean=zt.mean(), sd=zt.std(ddof=1), min=zt.min(), max=zt.max())],
         "8a_us_r2")
    mo = days.month
    summer, winter = np.isin(mo, [6, 7, 8]), np.isin(mo, [12, 1, 2])
    save([dict(days=g, n=int(m.sum()), baseline_mae=base[m].mean(), ungated_mae=mae["ungated"][m].mean())
          for g, m in (("hot stress", hot), ("other Jun-Aug", summer & ~hot), ("cold stress", cold),
                       ("other Dec-Feb", winter & ~cold), ("all", groups["all"]))], "8b_us_baseline")
print(NAME, "done; max daily-MAE mismatch", max(check.values()))
