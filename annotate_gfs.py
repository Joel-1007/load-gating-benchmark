"""Provenance table for the stress-day GFS extraction (does not modify pilot.py or its outputs).

Reads pilot_out/gfs_days/*.csv (written by `pilot.py stress`) and data_manifest.csv, and writes
pilot_out/gfs_provenance.csv with one row per city and target hour:
  country, point, lat, lon, eurostat_fua_code, weight_in_country, local_day, init_utc, lead_h,
  valid_utc, temp_c, missing, source_files, retrieval
`source_files` names the two 3-hourly GFS files (NCAR d084001) whose values were linearly
interpolated for that hour; they are the same file when the lead is a multiple of 3.
`retrieval` is "opendap", or the method in reports/recovered_days.csv for a recovered day.
Days that pilot.py did not save get one row per country with missing=True.

Validation uses the same rule as `pilot.py stress` (country_day_temps): a country-day is eligible only
if all five manifest cities have exactly one row at each real local hour (23, 24 or 25) with a valid
temperature. Each row carries country_day_eligible and exclusion_reason. Also written:
  pilot_out/provenance_excluded_country_days.csv   one row per excluded country-day, with reason
  pilot_out/provenance_exclusion_summary.csv       counts by country, year and reason
Days listed in reports/excluded_days.csv keep their recorded status (e.g. missing_required_forecast_input).

  python annotate_gfs.py
"""
import math
import sys
from pathlib import Path

import pandas as pd

from pilot import country_day_temps

OUT = Path("pilot_out")
DAYS = OUT / "gfs_days"
DEST = OUT / "gfs_provenance.csv"
EXCL = OUT / "provenance_excluded_country_days.csv"
SUMM = OUT / "provenance_exclusion_summary.csv"
KNOWN = Path("reports/excluded_days.csv")
RECOVERED = Path("reports/recovered_days.csv")
PERIODS = (("2016-02-01", "2022-12-31"), ("2024-01-01", "2025-12-31"))


def gfs_file(init, lead):
    return f"gfs.0p25.{init:%Y%m%d%H}.f{lead:03d}.grib2"


def main():
    for f in (DEST, EXCL, SUMM):
        if f.exists():
            sys.exit(f"{f} exists; move it aside first (no silent overwrite).")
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
    raw = pd.concat(frames, ignore_index=True)
    recovered = pd.read_csv(RECOVERED).set_index("local_day")["retrieval"].to_dict() if RECOVERED.exists() else {}
    raw["retrieval"] = raw.local_day.map(lambda d: recovered.get(d, "opendap"))
    _, bad = country_day_temps(raw, man)
    have = raw.merge(man[keep], on=["country", "point"], how="left", validate="many_to_one")
    expected = {str(x.date()) for a, b in PERIODS for x in pd.date_range(a, b)}
    known = pd.read_csv(KNOWN).set_index("local_day")["status"].to_dict() if KNOWN.exists() else {}
    present = set(zip(raw.country, raw.local_day))
    absent = pd.DataFrame([{"country": c, "local_day": day, "reason": known.get(day, "not_downloaded")}
                           for day in sorted(expected) for c in ("FR", "IT") if (c, day) not in present],
                          columns=["country", "local_day", "reason"])
    excluded = pd.concat([bad, absent], ignore_index=True).sort_values(["country", "local_day"])
    excluded.to_csv(EXCL, index=False)
    summ = (excluded.assign(year=excluded.local_day.str[:4])
            .groupby(["country", "year", "reason"]).size().rename("country_days").reset_index())
    summ.to_csv(SUMM, index=False)
    reason = excluded.set_index(["country", "local_day"])["reason"]
    have["exclusion_reason"] = [reason.get((c, d), "") for c, d in zip(have.country, have.local_day)]
    have["country_day_eligible"] = have.exclusion_reason.eq("")
    gaps = absent.rename(columns={"reason": "exclusion_reason"}).assign(missing=True, country_day_eligible=False)
    cols = keep + ["local_day", "init_utc", "lead_h", "valid_utc", "temp_c", "missing", "source_files", "retrieval",
                   "country_day_eligible", "exclusion_reason"]
    out = pd.concat([have, gaps], ignore_index=True).reindex(columns=cols)
    out.sort_values(["country", "local_day", "valid_utc", "point"], na_position="first").to_csv(DEST, index=False)
    n_eligible = len(present) - len(bad)
    print(f"{raw.local_day.nunique()} of {len(expected)} days saved; {n_eligible} of {2 * len(expected)} "
          f"country-days eligible; {len(excluded)} excluded -> {EXCL}")
    print(summ.to_string(index=False) if len(summ) else "no exclusions")


if __name__ == "__main__":
    main()
