"""Sensitivity of the stress thresholds and counts to the missing days (sensitivity analysis only).

Recomputes the primary result from pilot_out/gfs_provenance.csv without using pilot.py, then repeats it
without the recovered day and with the three missing training days set to impossible extremes, which
bounds their possible effect. The extremes are bounds, not data. Writes
reports/stress_threshold_sensitivity.csv.
"""
import pandas as pd

TEST_START, TRAIN_END = "2024-01-01", "2022-12-31"


def count(daily, train):
    test = daily[daily.index >= TEST_START]
    lo, hi = train["min"].quantile(0.05), train["max"].quantile(0.95)
    cold, hot = test["min"] < lo, test["max"] > hi
    return {"train_days": len(train), "cold_threshold_c": round(lo, 3), "hot_threshold_c": round(hi, 3),
            "test_days": len(test), "cold": int(cold.sum()), "hot": int(hot.sum()),
            "stress_days": int((cold | hot).sum())}


man = pd.read_csv("data_manifest.csv")[["country", "point", "population"]]
p = pd.read_csv("pilot_out/gfs_provenance.csv", low_memory=False)
p = p[p.country_day_eligible].merge(man, on=["country", "point"])
p["wt"] = p.temp_c * p.population
h = p.groupby(["country", "local_day", "valid_utc"])[["wt", "population"]].sum()
daily = (h.wt / h.population).groupby(["country", "local_day"]).agg(["min", "max"])
rows = []
for c in ("FR", "IT"):
    d = daily.loc[c]
    tr = d[d.index <= TRAIN_END]
    cases = {"primary": tr, "without recovered 2022-12-02": tr.drop("2022-12-02")}
    for name, v in (("cold", -50.0), ("hot", 55.0)):
        cases[f"bound: 3 missing training days extremely {name}"] = pd.concat(
            [tr, pd.DataFrame({"min": [v] * 3, "max": [v] * 3})])
    for name, t in cases.items():
        rows.append({"country": c, "case": name,
                     "type": "primary" if name == "primary" else "sensitivity", **count(d, t)})
out = pd.DataFrame(rows)
out.to_csv("reports/stress_threshold_sensitivity.csv", index=False)
print(out.to_string(index=False))
