"""Audit the full ENTSO-E load series, 2015-2025, from the raw monthly XML files. Read-only; fills nothing.

Reads the XML directly instead of through pilot.parse_load(), which silently keeps the last value when an
interval appears twice. Checks: missing and duplicated intervals, resolution changes, long runs of repeated
A03 values, implausible values, the Italian zone sum, and days dropped by the protocol's load rule.

  python audit_entsoe_full.py   -> reports/load_audit/*.csv and a summary on standard output
"""
import calendar
import datetime as dt
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

import pilot

RAW, OUT = Path("data/entsoe"), Path("reports/load_audit")
STEP = {"PT15M": 15, "PT30M": 30, "PT60M": 60}
ZONES = [a for a in pilot.AREAS if a.startswith("IT_")]


def read(path):
    """Every interval stated or implied by one file: (start, value, minutes, stated, revision series)."""
    root = ET.fromstring(path.read_bytes())
    ns = root.tag.split("}")[0] + "}"
    if "Acknowledgement" in root.tag:
        return [], " ".join(e.text or "" for e in root.iter(ns + "text"))
    rows = []
    for k, s in enumerate(root.findall(ns + "TimeSeries")):
        curve = s.findtext(ns + "curveType", "A01")
        for p in s.findall(ns + "Period"):
            iv = p.find(ns + "timeInterval")
            a, b = (pd.Timestamp(iv.findtext(ns + t)) for t in ("start", "end"))
            res = STEP[p.findtext(ns + "resolution")]
            pts = [(int(x.findtext(ns + "position")), float(x.findtext(ns + "quantity")))
                   for x in p.findall(ns + "Point")]
            d = dict(pts)
            if len(d) != len(pts):
                print("REPEATED POSITION inside a period:", path.name, a)
            last = None
            for pos in range(1, int((b - a) / pd.Timedelta(minutes=res)) + 1):
                stated = pos in d
                if stated:
                    last = d[pos]
                elif curve != "A03" or last is None:
                    continue
                rows.append((a + pd.Timedelta(minutes=res * (pos - 1)), last, res, stated, k))
    return rows, ""


def months():
    return [(y, m) for y in range(2015, 2026) for m in range(1, 13)]


def month_hours(y, m, tz):
    a = pilot.local_day_hours(dt.date(y, m, 1), tz)[0]
    b = pilot.local_day_hours(dt.date(y, m, calendar.monthrange(y, m)[1]), tz)[-1]
    return pd.date_range(a, b, freq="h")


def series(area, kind):
    """Hourly means from complete hours only, plus the problems found."""
    tz, rows, empty, outside = pilot.TZ[area[:2]], [], [], 0
    for y, m in months():
        r, msg = read(RAW / f"{area}_{kind}_{y}{m:02d}.xml")
        if msg:
            empty.append(f"{y}-{m:02d}")
        hrs = month_hours(y, m, tz)
        inside = [x for x in r if hrs[0] <= x[0] < hrs[-1] + pd.Timedelta(hours=1)]
        outside += len(r) - len(inside)
        rows += inside
    df = pd.DataFrame(rows, columns=["t", "mw", "res", "stated", "k"])
    df["t"] = pd.to_datetime(df.t, utc=True)
    dup = df[df.duplicated("t", keep=False)].sort_values("t")
    conflict = dup.groupby("t").mw.nunique().gt(1).sum() if len(dup) else 0
    one = df.drop_duplicates("t", keep="last").sort_values("t")
    # Overlap between different resolutions is not caught by equal start times: test covered minutes too.
    cov = one.assign(h=one.t.dt.floor("h")).groupby("h").agg(mins=("res", "sum"), mw=("mw", "mean"), n=("res", "nunique"))
    full = pd.date_range(month_hours(2015, 1, tz)[0], month_hours(2025, 12, tz)[-1], freq="h")
    hourly = cov.mw.where(cov.mins == 60).reindex(full)
    return dict(df=one, dup=dup, conflict=int(conflict), over=int((cov.mins > 60).sum()),
                part=int((cov.mins < 60).sum()), hourly=hourly, empty=empty, outside=outside, tz=tz)


def runs(mask):
    """(first, last, length) of each run of True."""
    g = (mask != mask.shift()).cumsum()
    return [(x.index[0], x.index[-1], len(x)) for _, x in mask.groupby(g) if x.iloc[0]]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    summary, gaps, res_rows, flat, odd, got = [], [], [], [], [], {}
    for area in pilot.AREAS:
        for kind in ("actual", "dayahead") if area in ("FR", "IT") else ("actual",):
            s = got[area, kind] = series(area, kind)
            name, h, d = f"{area}_{kind}", s["hourly"], s["df"]
            g = runs(h.isna())
            gaps += [(name, a, b, n) for a, b, n in g]
            r = d.res.ne(d.res.shift())
            res_rows += [(name, t, v) for t, v in zip(d.t[r], d.res[r])]
            eq = h.eq(h.shift()) & h.notna()
            flat += [(name, a - pd.Timedelta(hours=1), b, n + 1, h[a]) for a, b, n in runs(eq) if n >= 2]
            med = h.groupby([h.index.hour, h.index.month]).transform("median")
            jump = h.diff().abs() / med
            bad = h[(h <= 0) | (h < 0.4 * med) | (h > 2 * med) | (jump > 0.35)]
            odd += [(name, t, v, round(v / med[t], 2)) for t, v in bad.items()]
            summary.append(dict(series=name, hours_expected=len(h), hours_missing=int(h.isna().sum()),
                gap_runs=len(g), longest_gap_h=max([n for *_, n in g], default=0), partial_hours=s["part"],
                duplicate_intervals=s["dup"].t.nunique(), duplicates_with_conflict=s["conflict"],
                overcovered_hours=s["over"], intervals_outside_month=s["outside"],
                a03_repeats=int((~d.stated).sum()), flat_runs_3h=sum(1 for x in flat if x[0] == name),
                longest_flat_h=max([x[3] for x in flat if x[0] == name], default=0),
                odd_values=len(bad), min_mw=h.min(), max_mw=h.max(), months_no_data=len(s["empty"]),
                first_hour=h.first_valid_index()))
            s["dup"].to_csv(OUT / f"duplicates_{name}.csv", index=False) if len(s["dup"]) else None
            print("done", name, file=sys.stderr, flush=True)
    for n, rows, cols in (("gaps", gaps, ["series", "first_utc", "last_utc", "hours"]),
                          ("resolution_changes", res_rows, ["series", "from_utc", "minutes"]),
                          ("flat_runs", flat, ["series", "first_utc", "last_utc", "hours", "mw"]),
                          ("odd_values", odd, ["series", "hour_utc", "mw", "ratio_to_median"])):
        pd.DataFrame(rows, columns=cols).to_csv(OUT / f"{n}.csv", index=False)
    S = pd.DataFrame(summary)
    S.to_csv(OUT / "summary.csv", index=False)
    print(S.T.to_string())
    z = pd.DataFrame({a: got[a, "actual"]["hourly"] for a in ZONES})
    nat = got["IT", "actual"]["hourly"]
    diff = (z.sum(axis=1, min_count=1) - nat).rename("zones_minus_national")
    need = [a for a in ZONES if a != "IT_CALA"]
    ok = z[need].notna().all(axis=1) & nat.notna()
    D = diff[ok].abs()
    print("\nItaly zone sum minus national, hours compared", len(D), "| within 1 MW", int((D <= 1).sum()),
          "| max", D.max())
    by = pd.DataFrame({"diff": diff[ok], "cala": z.IT_CALA[ok].notna()})
    by = by.groupby(by.index.year).agg(hours=("diff", "size"), mean=("diff", "mean"), mn=("diff", "min"),
        mx=("diff", "max"), over1MW=("diff", lambda x: int((x.abs() > 1).sum())), calabria_hours=("cala", "sum"))
    print(by.round(1).to_string())
    diff[ok][D > 1].to_csv(OUT / "italy_zone_differences.csv")


if __name__ == "__main__":
    main()
