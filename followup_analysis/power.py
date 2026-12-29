"""Part 6 of followup_analysis/PLAN.md: power of the frozen success rule. Uses only results/*/daily_mae.csv."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gating import evaluate  # noqa: E402

OUT = Path("followup_analysis/results")
CONTROLS, DELTAS, REPS = ("ungated", "shuffled", "signal_input"), np.arange(0, 10.01, 0.5), 2000


def setup(names):
    """Per comparison: weekly sums of centred d and counts on a shared list of calendar weeks."""
    t = {n: pd.read_csv(f"results/{n}/daily_mae.csv", index_col=0, parse_dates=True) for n in names}
    allw = np.unique(np.concatenate([evaluate.weeks(x.index) for x in t.values()]))
    comps = []
    for n, x in t.items():
        w = np.searchsorted(allw, evaluate.weeks(x.index))
        stress = (x.cold | x.hot).to_numpy()
        for c in CONTROLS:
            d = (x.real - x[c]).to_numpy()
            for g, keep in (("stress", stress), ("all", np.ones(len(d), bool))):
                se = evaluate.week_bootstrap(d, evaluate.weeks(x.index), keep, 10_000, 0).std(ddof=1)
                ctrl = x[c].to_numpy()[keep].mean()
                comps.append(dict(dataset=n, control=c, days=g, se=se, control_mae=ctrl,
                                  limit=0.0 if g == "stress" else 0.01 * ctrl,
                                  total=np.bincount(w[keep], d[keep] - d[keep].mean(), len(allw)),
                                  count=np.bincount(w[keep], minlength=len(allw)).astype(float)))
    return comps, len(allw)


def power(names, label, seed=0):
    comps, nw = setup(names)
    draw = np.random.default_rng(seed).integers(0, nw, (REPS, nw))
    rows, rule = [], []
    for delta in DELTAS:
        passes = []
        for c in comps:
            cnt = c["count"][draw].sum(1)
            mean = c["total"][draw].sum(1) / cnt - delta / 100 * c["control_mae"]
            ok = mean + 1.645 * c["se"] < c["limit"]
            passes.append(ok)
            rows.append(dict(group=label, dataset=c["dataset"], control=c["control"], days=c["days"],
                             delta_pct=delta, power=ok.mean(), se=c["se"], control_mae=c["control_mae"]))
        rule.append(dict(group=label, delta_pct=delta, power_all_pass=np.all(passes, axis=0).mean(),
                         comparisons=len(comps), weeks=nw))
    return pd.DataFrame(rows), pd.DataFrame(rule)


def first80(df, keys, col):
    return df.groupby(keys).apply(lambda g: g.loc[g[col] >= .8, "delta_pct"].min(), include_groups=False) \
        .rename("smallest_delta_pct_for_80pct_power").reset_index()


a, ra = power(["FR", "IT"], "FR and IT (primary)")
b, rb = power(["GEFCOM"], "US (secondary)")
per, rule = pd.concat([a, b]), pd.concat([ra, rb])
per.to_csv(OUT / "6_power_by_comparison.csv", index=False)
rule.to_csv(OUT / "6_power_rule.csv", index=False)
s = first80(per, ["group", "dataset", "control", "days"], "power")
s = pd.concat([s, first80(rule, ["group"], "power_all_pass").assign(dataset="rule", control="all", days="all")])
s.to_csv(OUT / "6_power_summary.csv", index=False)
print(s.to_string(index=False))
