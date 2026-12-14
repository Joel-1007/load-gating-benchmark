"""Freeze the eligible-day list before any modelling.

  python freeze_eligible_days.py MAC_DAYS.txt   write reports/eligible_days.csv (refuses to overwrite)
  python freeze_eligible_days.py --check        verify the saved day files still match the frozen list

One row per country-day of the training and test periods: eligible or not, why not, the SHA-256 of the
day file, how it was retrieved and which machine fetched it. MAC_DAYS.txt names the files the Mac
downloaded before the lidcns days were merged in.
"""
import hashlib
import sys
from pathlib import Path

import pandas as pd

from annotate_gfs import DAYS, KNOWN, PERIODS, RECOVERED
from pilot import country_day_temps

DEST = Path("reports/eligible_days.csv")


def sha(day):
    f = DAYS / f"{day}.csv"
    return hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else ""


def build(mac):
    raw = pd.concat(map(pd.read_csv, sorted(DAYS.glob("*.csv"))), ignore_index=True)
    _, bad = country_day_temps(raw, pd.read_csv("data_manifest.csv"))
    reason = bad.set_index(["country", "local_day"])["reason"].to_dict()
    known = pd.read_csv(KNOWN).set_index("local_day")["status"].to_dict()
    recovered = pd.read_csv(RECOVERED).set_index("local_day")["retrieval"].to_dict()
    present = set(zip(raw.country, raw.local_day))
    rows = []
    for period, (a, b) in zip(("training", "test"), PERIODS):
        for day in pd.date_range(a, b).strftime("%Y-%m-%d"):
            digest = sha(day)
            for c in ("FR", "IT"):
                why = reason.get((c, day), "") if (c, day) in present else known.get(day, "not_downloaded")
                rows.append({"country": c, "local_day": day, "period": period, "eligible": why == "",
                             "exclusion_reason": why, "day_file_sha256": digest,
                             "retrieval": recovered.get(day, "opendap") if digest else "",
                             "downloaded_by": ("mac" if f"{day}.csv" in mac or day in recovered else "lidcns")
                             if digest else ""})
    return pd.DataFrame(rows).sort_values(["country", "local_day"])


def check():
    frozen = pd.read_csv(DEST, keep_default_na=False)
    days = frozen.drop_duplicates("local_day")
    wrong = [d for d, h in zip(days.local_day, days.day_file_sha256) if sha(d) != h]
    extra = sorted({f.stem for f in DAYS.glob("*.csv")} - set(days.local_day))
    print(f"{len(days) - len(wrong)} of {len(days)} days match the frozen list; changed: {wrong}; extra: {extra}")
    return not wrong and not extra


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        sys.exit(0 if check() else 1)
    if DEST.exists():
        sys.exit(f"{DEST} exists: the list is frozen. Nothing overwritten.")
    out = build(set(Path(sys.argv[1]).read_text().split()))
    out.to_csv(DEST, index=False)
    print(out.groupby(["country", "period"]).eligible.agg(["sum", "size"]))
    print(out[~out.eligible].to_string(index=False))
    print(out.drop_duplicates("local_day").groupby(["downloaded_by", "retrieval"]).size())
