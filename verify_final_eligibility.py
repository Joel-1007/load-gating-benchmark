"""Second calculation of the final eligibility audit, sharing no code with final_eligibility.py or pilot.py.

Reads the raw XML with regular expressions and the day files with the csv module, builds plain sets of hours,
and compares every country-day with reports/final_eligibility/all_days.csv.

  python verify_final_eligibility.py
"""
import csv
import glob
import re
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

H, U = timedelta(hours=1), timezone.utc
TZ = {"FR": ZoneInfo("Europe/Paris"), "IT": ZoneInfo("Europe/Rome")}
POP = {(r["country"], r["point"]): float(r["population"]) for r in csv.DictReader(open("data_manifest.csv"))}


def midnight(d, z):
    return datetime(d.year, d.month, d.day, tzinfo=z).astimezone(U)


def span(a, b):
    return [a + H * i for i in range(int((b - a) / H))]


def day_hours(d, z):
    return span(midnight(d, z), midnight(d + timedelta(1), z))


def load_hours(c):
    mins = defaultdict(int)
    for f in glob.glob(f"data/entsoe/{c}_actual_*.xml"):
        for p in re.findall(r"<Period>(.*?)</Period>", open(f).read(), re.S):
            a, b = (datetime.strptime(re.search(rf"<{t}>(.*?)</{t}>", p)[1], "%Y-%m-%dT%H:%MZ").replace(tzinfo=U)
                    for t in ("start", "end"))
            m = int(re.search(r"PT(\d+)M", p)[1])
            first = min(map(int, re.findall(r"<position>(\d+)<", p)))  # A03: later omissions are repeats
            t = a + timedelta(minutes=m * (first - 1))
            while t < b:
                mins[t.replace(minute=0)] += m
                t += timedelta(minutes=m)
    return {t for t, m in mins.items() if m == 60}


def temps():
    out = {}
    for f in glob.glob("pilot_out/gfs_days/*.csv") + glob.glob("pilot_out/gfs_days_remaining/*.csv"):
        cell = defaultdict(dict)
        for r in csv.DictReader(open(f)):
            cell[r["country"], r["local_day"]][r["point"], datetime.fromisoformat(r["valid_utc"])] = float(r["temp_c"])
        for (c, d), v in cell.items():
            pts = [p for k, p in POP if k == c]
            hrs = day_hours(date.fromisoformat(d), TZ[c])
            if set(v) == {(p, h) for p in pts for h in hrs} and all(-80 < x < 60 for x in v.values()):
                tot = sum(POP[c, p] for p in pts)
                x = [sum(v[p, h] * POP[c, p] for p in pts) / tot for h in hrs]
                out[c, d] = min(x), max(x)
    return out


def pct(v, q):
    v = sorted(v); k = (len(v) - 1) * q; i = int(k)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (k - i)


T = temps()
rep = {(r["country"], r["local_day"]): r for r in csv.DictReader(open("reports/final_eligibility/all_days.csv"))}
wrong = n = 0
for c, z in TZ.items():
    have = load_hours(c)
    tr = [v for (k, d), v in T.items() if k == c and "2016-02-01" <= d <= "2022-12-31"]
    lo, hi = pct([v[0] for v in tr], .05), pct([v[1] for v in tr], .95)
    stress, weeks, d = 0, set(), date(2016, 2, 1)

    def long_gap(hrs):
        for h in hrs:
            if h not in have:
                a = b = h
                while a - H not in have: a -= H
                while b + H not in have: b += H
                if (b - a) / H + 1 > 2: return True
        return False

    while d <= date(2025, 12, 31):
        s, ago = str(d), lambda k: d - timedelta(k)
        cut = datetime(ago(1).year, ago(1).month, ago(1).day, 8, tzinfo=z).astimezone(U)
        err = sum(h in have and (c, str(h.astimezone(z).date())) in T for h in span(cut - 168 * H, cut))
        ok = ((c, s) in T and all(h in have for h in day_hours(d, z)) and err >= 144
              and not any(map(long_gap, (span(midnight(ago(1), z), cut), day_hours(ago(2), z), day_hours(ago(7), z)))))
        r = rep[c, s]
        is_st = s >= "2024" and (c, s) in T and (T[c, s][0] < lo or T[c, s][1] > hi)
        same = ok == (r["eligible"] == "True") and err == int(r["baseline_errors_of_168"]) and \
            is_st == ("True" in (r["cold"], r["hot"]))
        wrong += not same; n += 1
        if ok and is_st: stress += 1; weeks.add(d.isocalendar()[:2])
        d += timedelta(1)
    print(c, f"thresholds {lo:.3f} / {hi:.3f}, stress days {stress}, weeks {len(weeks)}")
print(f"{n - wrong} of {n} country-days agree on eligibility, error count and stress flag")
