"""Parts A, B, D and E of exploratory/PLAN.md."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata

from common import NAMES, OUT, ci, evaluate, saved, week_draws

pear = lambda a, b: np.corrcoef(a, b)[0, 1]
spear = lambda a, b: pear(rankdata(a), rankdata(b))
A, Q, B, D, E = [], [], [], [], []
for name in NAMES:
    data, te, daily, z, preds = saved(name)
    days, zt = daily.index, z.reindex(daily.index).to_numpy()
    stress = (daily.cold | daily.hot).to_numpy()
    for target in ("ungated", "regression_baseline"):
        y = daily[target].to_numpy()
        typical = (zt <= np.quantile(zt, .99)) & (y <= np.quantile(y, .99))
        for g, m in (("all", np.ones(len(y), bool)), ("stress", stress), ("other", ~stress), ("all, no extremes", typical)):
            draws = week_draws(days[m])
            for k, f in (("pearson", pear), ("spearman", spear)):
                lo, hi = ci([f(zt[m][i], y[m][i]) for i in draws[:4000 if k == "pearson" else 2000]])
                A.append((name, target, g, int(m.sum()), k, f(zt[m], y[m]), lo, hi))
        q = pd.qcut(zt, 5, labels=False)
        draws = week_draws(days)
        for j in range(5):
            lo, hi = ci([y[i][q[i] == j].mean() if (q[i] == j).any() else np.nan for i in draws])
            Q.append((name, target, j + 1, int((q == j).sum()), zt[q == j].mean(), y[q == j].mean(), lo, hi))
    # B: information beyond the network's other inputs
    X, n = data.X[te], data.names
    col = lambda s: X[:, [i for i, v in enumerate(n) if v.startswith(s)]]
    tmin, tmax = col("temp_h").min(1), col("temp_h").max(1)
    C = np.column_stack([col("weekday_"), col("year_"), col("holiday"), tmin, tmax, tmin ** 2, tmax ** 2,
                         col("load_d2").mean(1), col("load_d7").mean(1), col("load_d1").mean(1)])
    C = (C - C.mean(0)) / np.where(C.std(0) > 0, C.std(0), 1)
    C = np.column_stack([np.ones(len(C)), C])
    Cz, ly = np.column_stack([C, zt]), np.log(daily["ungated"].to_numpy())
    beta = lambda i: np.linalg.lstsq(Cz[i], ly[i], rcond=None)[0][-1]
    first = np.asarray(days.year == days.year[0])
    r2 = lambda M: 1 - ((ly[~first] - M[~first] @ np.linalg.lstsq(M[first], ly[first], rcond=None)[0]) ** 2).sum() \
        / ((ly[~first] - ly[~first].mean()) ** 2).sum()
    lo, hi = ci([beta(i) for i in week_draws(days, 2000)])
    B.append((name, beta(np.arange(len(ly))), lo, hi, r2(C), r2(Cz)))
    # D: seeds and ensemble
    Y = data.Y[te]
    for g, m in (("all", np.ones(len(stress), bool)), ("stress", stress)):
        for c, p in preds.items():
            single = np.array([evaluate.daily_mae(Y[m], q[m]).mean() for q in p])
            ens = evaluate.daily_mae(Y[m], p.mean(0)[m]).mean()
            D.append((name, g, c, single.mean(), single.std(ddof=1), ens, single.mean() - ens,
                      p[:, m].std(0, ddof=1).mean()))
    # E: the US spike
    if name == "GEFCOM":
        keep = np.asarray((days < "2011-08-28") | (days > "2011-09-06"))
        E.append(evaluate.compare(Y[keep], {c: p.mean(0)[keep] for c, p in preds.items()}, days[keep], stress[keep])
                 .assign(days_removed=int((~keep).sum())))
save = lambda rows, cols, f: pd.DataFrame(rows, columns=cols).to_csv(OUT / f, index=False)
save(A, ["dataset", "error_of", "days", "n", "measure", "value", "lo90", "hi90"], "A_correlation.csv")
save(Q, ["dataset", "error_of", "quintile", "n", "mean_z", "mae", "lo90", "hi90"], "A_quintiles.csv")
save(B, ["dataset", "coef_z_on_log_mae", "lo90", "hi90", "r2_year2_without_z", "r2_year2_with_z"], "B_added_information.csv")
save(D, ["dataset", "days", "config", "mean_seed_mae", "sd_seed_mae", "ensemble_mae", "gain", "seed_spread"], "D_seeds.csv")
pd.concat(E).to_csv(OUT / "E_us_without_spike.csv", index=False)
