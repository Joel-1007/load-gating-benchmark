"""Download the GFS days the protocol needs but the pilot did not: 16 Jan 2015 - 31 Jan 2016, and 2023.

Uses pilot.py's day_temps() unchanged, so source, cities, run, leads and interpolation are the same.
Writes pilot_out/gfs_days_remaining/, separate from the frozen pilot days. Resumes if interrupted;
failed days are logged with a UTC time and left for the failure audit, never filled.

  python fetch_gfs_remaining.py
"""
import datetime as dt
import fcntl
import sys

import pandas as pd

import pilot

DEST = pilot.OUT / "gfs_days_remaining"
PERIODS = (("2015-01-16", "2016-01-31"), ("2023-01-01", "2023-12-31"))


def log(*parts):
    print(dt.datetime.now(pilot.UTC).isoformat(timespec="seconds"), *parts, flush=True)


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    lock = open(pilot.OUT / "gfs_remaining.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit("Another copy is already running.")
    days = [d.date() for a, b in PERIODS for d in pd.date_range(a, b)]
    failed = 0
    for i, day in enumerate(days, 1):
        f = DEST / f"{day}.csv"
        if not f.exists():
            try:
                pilot.day_temps(day).to_csv(f.with_suffix(".tmp"), index=False)
                f.with_suffix(".tmp").replace(f)
            except Exception as e:
                failed += 1
                log("FAILED", day, repr(e)[:200])
        if i % 50 == 0:
            log(f"{i}/{len(days)}")
    log(f"finished: {len(list(DEST.glob('*.csv')))} of {len(days)} days saved, {failed} failed in this run")


if __name__ == "__main__":
    main()
