"""Provenance table for the stress-day GFS extraction (does not modify pilot.py or its outputs).

Reads pilot_out/gfs_days/*.csv (written by `pilot.py stress`) and data_manifest.csv, and writes
pilot_out/gfs_provenance.csv with one row per city and target hour:
  country, point, lat, lon, eurostat_fua_code, weight_in_country, local_day, init_utc, lead_h,
  valid_utc, temp_c, missing, source_files
`source_files` names the two 3-hourly GFS files (NCAR d084001) whose values were linearly
interpolated for that hour; they are the same file when the lead is a multiple of 3.
Days that pilot.py did not save get one row per country with missing=True.

  python annotate_gfs.py
"""
import math
import sys
from pathlib import Path

import pandas as pd

OUT = Path("pilot_out")
DAYS = OUT / "gfs_days"
DEST = OUT / "gfs_provenance.csv"
PERIODS = (("2016-02-01", "2022-12-31"), ("2024-01-01", "2025-12-31"))


def gfs_file(init, lead):
    return f"gfs.0p25.{init:%Y%m%d%H}.f{lead:03d}.grib2"


def main():
    if DEST.exists():
        sys.exit(f"{DEST} exists; move it aside first (no silent overwrite).")
    man = pd.read_csv("data_manifest.csv")
    keep = ["country", "point", "lat", "lon", "eurostat_fua_code", "weight_in_country"]
    frames = []
    for f in sorted(DAYS.glob("*.csv")):
        d = pd.read_csv(f)
        init = pd.Timestamp(d.init_utc.iloc[0])
        lo = d.lead_h.map(lambda x: 3 * math.floor(x / 3))
        hi = d.lead_h.map(lambda x: 3 * math.ceil(x / 3))
        d["source_files"] = [gfs_file(init, a) if a == b else f"{gfs_file(init, a)}|{gfs_file(init, b)}"
                             for a, b in zip(lo, hi)]
        d["missing"] = d.temp_c.isna()
        frames.append(d)
    have = pd.concat(frames).merge(man[keep], on=["country", "point"], how="left", validate="many_to_one")
    expected = {str(x.date()) for a, b in PERIODS for x in pd.date_range(a, b)}
    absent = sorted(expected - set(have.local_day))
    gaps = pd.DataFrame([{"country": c, "local_day": day, "missing": True}
                         for day in absent for c in ("FR", "IT")])
    cols = keep + ["local_day", "init_utc", "lead_h", "valid_utc", "temp_c", "missing", "source_files"]
    out = pd.concat([have, gaps], ignore_index=True).reindex(columns=cols)
    out.sort_values(["country", "local_day", "valid_utc", "point"], na_position="first").to_csv(DEST, index=False)
    print(f"{len(have.local_day.unique())} of {len(expected)} days present; {len(absent)} absent; "
          f"{int(have.missing.sum())} missing temperatures in saved days -> {DEST}")


if __name__ == "__main__":
    main()
