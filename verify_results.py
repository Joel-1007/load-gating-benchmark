"""Recalculate the confirmatory comparison from the saved forecasts and raw load, without gating/evaluate.py.

Also prints two-sided 90% intervals (descriptive; not part of the success rule).

  python verify_results.py
"""
import csv
import json
import random
from collections import defaultdict
from datetime import date
from glob import glob

import numpy as np

import run_experiment as run

REPS, worst = 4000, 0.0
for name in ("FR", "IT", "GEFCOM"):
    y, tz = (run.gefcom.hourly()[0] if name == "GEFCOM" else run.series(name, "actual")["hourly"]), run.SETUP[name][0]
    obs = defaultdict(list)
    for t, v in zip(y.index.tz_convert(tz), y):
        obs[t.strftime("%Y-%m-%d")].append((t.hour, v))
    flags = {r["local_day"]: "True" in (r["cold"], r["hot"]) for r in csv.DictReader(open(f"results/{name}/daily_mae.csv"))}
    mae = defaultdict(dict)
    for f in sorted(glob(f"results/{name}/months/*.npz")):
        z = np.load(f)
        for c in ("real", "ungated", "shuffled", "signal_input"):
            p = z[c].mean(0)
            for i, d in enumerate(z["days"]):
                mae[c][str(d)] = sum(abs(v - p[i, h]) for h, v in obs[str(d)]) / len(obs[str(d)])
    saved = {(r["control"], r["days"]): r for r in csv.DictReader(open(f"results/{name}/comparison.csv"))}
    for c in ("ungated", "shuffled", "signal_input"):
        for group in ("stress", "all"):
            wk = defaultdict(lambda: [0.0, 0])
            for d in mae["real"]:
                w = wk[tuple(date.fromisoformat(d).isocalendar()[:2])]
                if group == "all" or flags[d]:
                    w[0] += mae["real"][d] - mae[c][d]; w[1] += 1
            W, rnd = list(wk.values()), random.Random(1)
            mean = sum(a for a, _ in W) / sum(n for _, n in W)
            b = []
            for _ in range(REPS):
                s = rnd.choices(W, k=len(W)); b.append(sum(a for a, _ in s) / sum(n for _, n in s))
            lo, hi = np.quantile(b, [.05, .95])
            r = saved[c, group]
            limit = 0 if group == "stress" else .01 * np.mean(list(mae[c].values()))
            worst = max(worst, abs(mean - float(r["mean_d"])))
            print(f"{name:7}{c:13}{group:7} mean {mean:8.2f}  90% [{lo:7.2f}, {hi:7.2f}]  limit {limit:6.2f}  "
                  f"passed {hi < limit}  saved {r['passed']}")
            assert (hi < limit) == (r["passed"] == "True")
print("largest difference in mean from the saved results:", worst)
