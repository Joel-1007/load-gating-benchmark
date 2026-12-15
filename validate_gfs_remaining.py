"""Check the second set of GFS days (2015 - January 2016, and 2023) against the protocol's weather rule.

Same rule as the pilot: a country-day counts only if all five cities have a valid temperature at every local
hour. Also checks the run date and duplicate rows. Read-only.

  python validate_gfs_remaining.py
"""
import pandas as pd

import pilot
from fetch_gfs_remaining import DEST, PERIODS

files = sorted(DEST.glob("*.csv"))
raw = pd.concat(map(pd.read_csv, files), ignore_index=True)
want = {f"{d:%Y-%m-%d}" for a, b in PERIODS for d in pd.date_range(a, b)}
_, bad = pilot.country_day_temps(raw, pd.read_csv("data_manifest.csv"))
init = pd.to_datetime(raw.init_utc, utc=True)
day = pd.to_datetime(raw.local_day, utc=True)
print("files", len(files), "of", len(want), "| missing:", sorted(want - {f.stem for f in files}),
      "| unexpected:", sorted({f.stem for f in files} - want))
print("country-days failing the five-city/hours rule:", len(bad))
print("rows with a run other than 00 UTC on D-1:", int((init != day - pd.Timedelta(days=1)).sum()))
print("duplicate rows:", int(raw.duplicated(["country", "point", "valid_utc"]).sum()),
      "| blank temperatures:", int(raw.temp_c.isna().sum()))
print("rows whose file name differs from local_day:",
      sum(set(pd.read_csv(f, usecols=["local_day"]).local_day) != {f.stem} for f in files))
print(raw.groupby(["country", "point"]).temp_c.agg(["min", "mean", "max"]).round(1).to_string())
