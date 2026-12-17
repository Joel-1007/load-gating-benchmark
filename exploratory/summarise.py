"""Tables for parts C and F. Figures: figures.py."""
import glob

import pandas as pd
from scipy.stats import t as student

from common import NAMES, OUT

# C
rows = []
for n in NAMES:
    g = pd.concat(map(pd.read_csv, glob.glob(str(OUT / f"C_gates_{n}_*.csv"))))
    mae = pd.read_csv(f"results/{n}/daily_mae.csv", index_col=0)["real"].mean()
    lo, hi = g.z.quantile(.1), g.z.quantile(.9)
    rows.append(dict(dataset=n, network_days=len(g), max_diff_from_saved=g.max_diff_from_saved.max(),
        mean_gate=g.gate_mean.mean(), mean_gate_low_z=g.gate_mean[g.z <= lo].mean(), mean_gate_high_z=g.gate_mean[g.z >= hi].mean(),
        mean_abs_w=g.mean_abs_w.mean(), forecast_change=g.forecast_change.mean(), change_low_z=g.forecast_change[g.z <= lo].mean(),
        change_high_z=g.forecast_change[g.z >= hi].mean(), change_pct_of_mae=100 * g.forecast_change.mean() / mae))
C = pd.DataFrame(rows); C.to_csv(OUT / "C_summary.csv", index=False); print(C.round(3).T.to_string())
# F
# keep_default_na: pandas would otherwise read the condition name "null" as missing and groupby would drop it
f = pd.concat(pd.read_csv(p, keep_default_na=False) for p in sorted(glob.glob(str(OUT / "F_*_[0-9].csv"))))
assert f.condition.nunique() == 5 and (f.groupby("condition").replicate.nunique() == 10).all()
f.to_csv(OUT / "F_all_replicates.csv", index=False)
rows = []
for cond, g in f.groupby("condition"):
    for sig in ("study signal", "true regime"):
        p = {c: g[(g.config == c) & g.signal.isin([sig, "none"])].set_index("replicate") for c in ("real", "ungated", "shuffled", "signal_input")}
        for k in ("ungated", "shuffled", "signal_input"):
            for m in ("mae", "mae_on", "mae_off"):
                d = 100 * (p["real"][m] / p[k][m] - 1)
                h = student.ppf(.975, len(d) - 1) * d.std(ddof=1) / len(d) ** .5
                rows.append((cond, sig, k, m, len(d), p[k][m].mean(), p["real"][m].mean(), d.mean(), d.mean() - h, d.mean() + h))
F = pd.DataFrame(rows, columns=["condition", "signal", "control", "days", "replicates", "control_mae", "gate_mae", "change_pct", "lo95", "hi95"])
F.to_csv(OUT / "F_summary.csv", index=False); print(F[F.days == "mae"].round(2).to_string())
zz = f[f.config == "ungated"].groupby("condition")[["z_on", "z_off", "mae_on", "mae_off"]].mean(); zz.to_csv(OUT / "F_signal_by_regime.csv"); print(zz.round(2))
print(f.groupby(["condition", "signal", "config"]).mae.mean().unstack().round(0))
