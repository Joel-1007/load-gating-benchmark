"""Download the full ENTSO-E load series, 2015-2025, as raw XML, one file per area, kind and month.

France and Italy: actual load (6.1.A) and day-ahead forecast (6.1.B). Italian zones: actual load only,
to check the national total. Months are local calendar months, as in pilot.py. Raw replies go to
data/entsoe/ and are never overwritten; failures are logged and left missing. Resumes if interrupted.
Calabria is requested for every year, so that its start date comes from the data.

  ENTSOE_TOKEN must be set (from .env). It is never printed.
  python fetch_entsoe_full.py
"""
import calendar
import datetime as dt
import os
import sys
import time
from pathlib import Path

import requests

import pilot

RAW = Path("data/entsoe")
YEARS = range(2015, 2026)


def jobs():
    for area in pilot.AREAS:
        for kind, process in (("actual", "A16"), ("dayahead", "A01")):
            if kind == "dayahead" and area not in ("FR", "IT"):
                continue
            for y in YEARS:
                for m in range(1, 13):
                    yield area, kind, process, y, m


def main():
    token = os.environ.get("ENTSOE_TOKEN") or sys.exit("Set ENTSOE_TOKEN first.")
    RAW.mkdir(parents=True, exist_ok=True)
    todo = list(jobs())
    saved = failed = 0
    for i, (area, kind, process, y, m) in enumerate(todo, 1):
        dest = RAW / f"{area}_{kind}_{y}{m:02d}.xml"
        if dest.exists():
            continue
        tz = pilot.TZ[area[:2]]
        first = pilot.local_day_hours(dt.date(y, m, 1), tz)[0]
        last = pilot.local_day_hours(dt.date(y, m, calendar.monthrange(y, m)[1]), tz)[-1]
        error = ""
        for attempt in range(4):
            try:
                r = requests.get("https://web-api.tp.entsoe.eu/api", timeout=180, params={
                    "securityToken": token, "documentType": "A65", "processType": process,
                    "outBiddingZone_Domain": pilot.AREAS[area],
                    "periodStart": first.strftime("%Y%m%d%H%M"),
                    "periodEnd": (last + dt.timedelta(hours=1)).strftime("%Y%m%d%H%M")})
                # A "no matching data" reply is an acknowledgement document: keep it as evidence.
                if r.status_code == 200 or b"No matching data found" in r.content:
                    tmp = dest.with_suffix(".tmp")
                    tmp.write_bytes(r.content)
                    tmp.replace(dest)
                    dest.chmod(0o444)
                    error = ""
                    saved += 1
                    break
                error = f"HTTP {r.status_code}"
            except requests.RequestException as e:
                error = type(e).__name__  # the message could contain the request address and token
            time.sleep(60 if error == "HTTP 429" else 10 * 2 ** attempt)
        if error:
            failed += 1
            print("FAILED", area, kind, f"{y}-{m:02d}", error, flush=True)
        if i % 50 == 0:
            print(f"{dt.datetime.now():%H:%M:%S} {i}/{len(todo)}", flush=True)
        time.sleep(1)
    print(f"finished: {len(list(RAW.glob('*.xml')))} of {len(todo)} files, {saved} new, {failed} failed")


if __name__ == "__main__":
    main()
