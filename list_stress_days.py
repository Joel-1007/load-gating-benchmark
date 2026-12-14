"""List the test-period stress days, and the days the 144-hour rule will drop because of missing weather.

Uses pilot.py's rule on eligible country-days. Writes reports/stress_days.csv. The second part is
arithmetic on the exclusion list only: a baseline error needs that day's temperature, so an excluded
day has no errors; the protocol drops day D if fewer than 144 of the 168 hours ending 08:00 local on
D-1 have one. Load gaps are not included because the full load series is not downloaded yet.
"""
import datetime as dt

import pandas as pd

import pilot

man = pd.read_csv("data_manifest.csv")
raw = pd.concat(map(pd.read_csv, sorted((pilot.OUT / "gfs_days").glob("*.csv"))))
hourly, _ = pilot.country_day_temps(raw, man)
daily = hourly.groupby(["country", "local_day"]).agg(["min", "max"])
rows = []
for c in ("FR", "IT"):
    d = daily.loc[c]
    tr, te = d[d.index <= "2022-12-31"], d[d.index >= "2024-01-01"]
    cold = te["min"] < tr["min"].quantile(0.05)
    hot = te["max"] > tr["max"].quantile(0.95)
    for day in te.index[cold | hot]:
        rows.append({"country": c, "local_day": day, "tmin_c": round(te["min"][day], 3),
                     "tmax_c": round(te["max"][day], 3), "cold": cold[day], "hot": hot[day]})
out = pd.DataFrame(rows)
out.to_csv("reports/stress_days.csv", index=False)
iso = pd.to_datetime(out.local_day).dt.isocalendar()
out["week"] = iso.year.astype(str) + "-" + iso.week.astype(str)
print(out.groupby("country").agg(stress_days=("local_day", "size"), cold=("cold", "sum"), hot=("hot", "sum"),
                                 weeks=("week", "nunique")))
print("cold weeks", out[out.cold].groupby("country").week.nunique().to_dict())

missing = set(pd.read_csv("reports/excluded_days.csv").local_day)
tz = pilot.TZ["FR"]  # same offsets as Europe/Rome
for day in sorted({str(x.date()) for m in missing for x in pd.date_range(m, periods=12)}):
    end = dt.datetime.fromisoformat(day).replace(hour=8, tzinfo=tz) - dt.timedelta(days=1)
    stop = end.astimezone(pilot.UTC)
    n = sum(str((stop - dt.timedelta(hours=i)).astimezone(tz).date()) not in missing for i in range(1, 169))
    if n < 144:
        print("144-hour rule drops", day, "errors available:", n)
