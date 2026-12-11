"""Data-feasibility pilot for the gating protocol (draft 3).

  python pilot.py selftest              offline checks, no downloads
  python pilot.py entsoe                needs env var ENTSOE_TOKEN
  python pilot.py gfs                   sample temperatures, Jan 2020 and Jul 2025
  python pilot.py publication           upload times of GFS files (2021 onwards)
  python pilot.py gefcom PATH_TO_LOAD   inspect unzipped GEFCom2014 load folder
  python pilot.py stress                count stress days (long run, resumable)

Outputs go to ./pilot_out. Requires: requests pandas numpy xarray netCDF4 scipy
"""
import calendar
import datetime as dt
import hashlib
import os
import sys
import time
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OUT = Path("pilot_out")
UTC = dt.timezone.utc
TZ = {"FR": ZoneInfo("Europe/Paris"), "IT": ZoneInfo("Europe/Rome")}
PILOT_MONTHS = [(2020, 1), (2025, 7)]

# Area codes are NOT verified online. An empty or error reply is a finding.
AREAS = {
    "FR": "10YFR-RTE------C",
    "IT": "10YIT-GRTN-----B",
    "IT_NORD": "10Y1001A1001A73I",
    "IT_CNOR": "10Y1001A1001A70O",
    "IT_CSUD": "10Y1001A1001A71M",
    "IT_SUD": "10Y1001A1001A788",
    "IT_SARD": "10Y1001A1001A74G",
    "IT_SICI": "10Y1001A1001A75E",
    "IT_CALA": "10Y1001C--00096J",  # expected to be absent in 2020
}

# Approximate city centres (lat, lon). Fill population in data_manifest.csv.
POINTS = {
    "FR": {"Paris": (48.857, 2.352), "Lyon": (45.764, 4.836), "Marseille": (43.296, 5.370),
           "Toulouse": (43.605, 1.444), "Lille": (50.629, 3.057)},
    "IT": {"Milan": (45.464, 9.190), "Rome": (41.903, 12.496), "Naples": (40.852, 14.268),
           "Turin": (45.070, 7.687), "Palermo": (38.116, 13.361)},
}
DODS = "https://tds.gdex.ucar.edu/thredds/dodsC/files/g/d084001/{d:%Y}/{d:%Y%m%d}/gfs.0p25.{d:%Y%m%d}00.f{lead:03d}.grib2"
AWS = "https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.{d:%Y%m%d}/00/atmos/gfs.t00z.pgrb2.0p25.f{lead:03d}"


# ---------- time handling ----------
def local_day_hours(day, tz):
    """All real hours (UTC) of a local calendar day: 23, 24 or 25 of them."""
    start = dt.datetime(day.year, day.month, day.day, tzinfo=tz).astimezone(UTC)
    nxt = day + dt.timedelta(days=1)
    end = dt.datetime(nxt.year, nxt.month, nxt.day, tzinfo=tz).astimezone(UTC)
    n = int((end - start).total_seconds() // 3600)
    return [start + dt.timedelta(hours=i) for i in range(n)]


def leads_for(day, tz):
    """Lead (h) of each target hour from the 00 UTC run on day-1, and the 3 h steps needed."""
    init = dt.datetime(day.year, day.month, day.day, tzinfo=UTC) - dt.timedelta(days=1)
    leads = [(t - init).total_seconds() / 3600 for t in local_day_hours(day, tz)]
    lo, hi = int(min(leads) // 3 * 3), int(-(-max(leads) // 3) * 3)
    return init, leads, list(range(lo, hi + 1, 3))


# ---------- ENTSO-E ----------
def parse_load(xml_bytes):
    root = ET.fromstring(xml_bytes)
    ns = root.tag.split("}")[0] + "}" if "}" in root.tag else ""
    if "Acknowledgement" in root.tag:
        raise ValueError(" ".join(e.text or "" for e in root.iter(ns + "text")))
    values, filled = {}, 0
    for series in root.findall(ns + "TimeSeries"):
        curve = series.findtext(ns + "curveType", "A01")
        for period in series.findall(ns + "Period"):
            iv = period.find(ns + "timeInterval")
            start = pd.Timestamp(iv.findtext(ns + "start"))
            end = pd.Timestamp(iv.findtext(ns + "end"))
            res = period.findtext(ns + "resolution")
            step = pd.Timedelta(minutes={"PT15M": 15, "PT30M": 30, "PT60M": 60}[res])
            pts = {int(p.findtext(ns + "position")): float(p.findtext(ns + "quantity"))
                   for p in period.findall(ns + "Point")}
            last = None
            for pos in range(1, int((end - start) / step) + 1):
                if pos in pts:
                    last = pts[pos]
                elif curve == "A03" and last is not None:
                    filled += 1  # A03: an omitted point repeats the previous value
                else:
                    continue
                values[start + (pos - 1) * step] = (last, step)
    return values, filled


def to_hourly(values):
    """Hourly means; an hour counts only if its sub-intervals are all present."""
    if not values:
        return pd.Series(dtype=float)
    df = pd.DataFrame({"mw": [v for v, _ in values.values()],
                       "minutes": [s.total_seconds() / 60 for _, s in values.values()]},
                      index=pd.DatetimeIndex(values.keys())).sort_index()
    g = df.groupby(df.index.floor("h"))
    return g["mw"].mean()[g["minutes"].sum() >= 60]


def entsoe():
    import requests
    token = os.environ.get("ENTSOE_TOKEN")
    if not token:
        sys.exit("Set ENTSOE_TOKEN first.")
    rows, series = [], {}
    for year, month in PILOT_MONTHS:
        for area, eic in AREAS.items():
            tz = TZ[area[:2]]
            first = local_day_hours(dt.date(year, month, 1), tz)[0]
            last = local_day_hours(dt.date(year, month, calendar.monthrange(year, month)[1]), tz)[-1]
            expected = pd.date_range(first, last, freq="h")
            for kind, process in (("actual", "A16"), ("dayahead", "A01")):
                row = {"month": f"{year}-{month:02d}", "area": area, "kind": kind, "expected_hours": len(expected)}
                try:
                    r = requests.get("https://web-api.tp.entsoe.eu/api", timeout=120, params={
                        "securityToken": token, "documentType": "A65", "processType": process,
                        "outBiddingZone_Domain": eic,
                        "periodStart": first.strftime("%Y%m%d%H%M"),
                        "periodEnd": (last + dt.timedelta(hours=1)).strftime("%Y%m%d%H%M")})
                    raw = OUT / f"entsoe_{area}_{kind}_{year}{month:02d}.xml"
                    raw.write_bytes(r.content)
                    row["sha256"] = hashlib.sha256(r.content).hexdigest()
                    values, filled = parse_load(r.content)
                    h = to_hourly(values).reindex(expected)
                    series[(year, month, area, kind)] = h
                    row.update(missing_hours=int(h.isna().sum()), a03_filled=filled,
                               resolutions="/".join(sorted({str(int(s.total_seconds() // 60)) for _, s in values.values()})))
                except Exception as e:  # record the failure, keep going; never print the URL (it holds the token)
                    row["error"] = type(e).__name__ + ": " + str(e).replace(token, "***")[:200]
                rows.append(row)
                print(row)
                time.sleep(1)
    pd.DataFrame(rows).to_csv(OUT / "entsoe_report.csv", index=False)
    for year, month in PILOT_MONTHS:
        nat = series.get((year, month, "IT", "actual"))
        zones = [series[k] for k in series if k[:2] == (year, month) and k[2].startswith("IT_")
                 and k[3] == "actual" and series[k].notna().any()]
        if nat is None or not zones:
            print(f"{year}-{month:02d}: cannot compare Italy national with zones")
            continue
        total = pd.concat(zones, axis=1).sum(axis=1, min_count=len(zones))
        gap = ((total - nat) / nat * 100).abs().dropna()
        print(f"{year}-{month:02d}: Italy national vs sum of {len(zones)} zones, "
              f"mean abs gap {gap.mean():.2f}%, max {gap.max():.2f}%")


# ---------- GFS ----------
def point_temps(init_day, lead, points):
    """2 m temperature (deg C), bilinear, at each point for one forecast file."""
    import xarray as xr
    url = DODS.format(d=init_day, lead=lead)
    for attempt in range(4):
        try:
            with xr.open_dataset(url, decode_times=False) as ds:
                v = ds["Temperature_height_above_ground"]
                for dim in v.dims:
                    if dim.startswith("height_above_ground"):
                        v = v.sel({dim: 2})
                lat = "lat" if "lat" in v.dims else "latitude"
                lon = "lon" if "lon" in v.dims else "longitude"
                box = v.sel({lat: slice(52, 37), lon: slice(0, 16)}).squeeze().load()
            return {n: float(box.interp({lat: a, lon: o})) - 273.15 for n, (a, o) in points.items()}
        except OSError:
            if attempt == 3:
                raise
            time.sleep(5 * 2 ** attempt)


def day_temps(day, countries=("FR", "IT")):
    """Hourly point temperatures for local day `day`, from the 00 UTC run on day-1."""
    frames = []
    cache = {}
    points = {n: p for c in countries for n, p in POINTS[c].items()}
    for country in countries:
        init, leads, steps = leads_for(day, TZ[country])
        for s in steps:
            if s not in cache:
                cache[s] = point_temps(init.date(), s, points)
        data = {n: np.interp(leads, steps, [cache[s][n] for s in steps]) for n in POINTS[country]}
        f = pd.DataFrame(data).melt(var_name="point", value_name="temp_c")
        f["valid_utc"] = [t.isoformat() for t in local_day_hours(day, TZ[country])] * len(POINTS[country])
        f["lead_h"] = leads * len(POINTS[country])
        f["country"], f["local_day"], f["init_utc"] = country, day.isoformat(), init.isoformat()
        frames.append(f)
    return pd.concat(frames)


def gfs():
    days = [dt.date(y, m, d) for y, m in PILOT_MONTHS for d in (1, 15, 28)]
    days += [dt.date(2025, 3, 30), dt.date(2025, 10, 26)]  # clock-change days
    frames, failed = [], []
    for day in days:
        try:
            frames.append(day_temps(day))
            print("ok", day)
        except Exception as e:
            failed.append((day, repr(e)[:200]))
            print("FAILED", day, repr(e)[:200])
    if frames:
        pd.concat(frames).to_csv(OUT / "gfs_sample.csv", index=False)
    print(f"{len(frames)} days ok, {len(failed)} failed")


def publication():
    """S3 Last-Modified of the f048 file. A date long after the run means a re-upload, not evidence."""
    import requests
    rows = []
    for day in pd.date_range("2021-04-01", "2025-12-01", freq="MS"):
        init = day.to_pydatetime().replace(tzinfo=UTC)
        r = requests.head(AWS.format(d=init, lead=48), timeout=60)
        lm = r.headers.get("Last-Modified") if r.ok else None
        delay = (parsedate_to_datetime(lm) - init).total_seconds() / 3600 if lm else None
        verdict = ("unknown" if delay is None or delay > 24 else
                   "ok" if delay < 8 else "too late")  # 10:00 local is 08:00 UTC in summer
        rows.append({"init": init.date(), "status": r.status_code, "delay_h": delay, "verdict": verdict})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "gfs_publication.csv", index=False)
    print(df.verdict.value_counts())
    print("Years before 2021 are not covered by this check.")


# ---------- GEFCom2014 ----------
def gefcom(folder):
    files = sorted(Path(folder).rglob("*.csv"))
    if not files:
        sys.exit("No CSV files found.")
    total = 0
    for f in files:
        df = pd.read_csv(f, dtype={"TIMESTAMP": str})
        cols = {c.upper(): c for c in df.columns}
        if "LOAD" not in cols:
            print(f"{f.name}: no LOAD column, columns {list(df.columns)[:5]}")
            continue
        have = df[df[cols["LOAD"]].notna()]
        stamp = cols.get("TIMESTAMP", df.columns[0])
        span = f"{have[stamp].iloc[0]} .. {have[stamp].iloc[-1]}" if len(have) else "-"
        print(f"{f.relative_to(folder)}: {len(have)} load hours, {span}")
        if f.name.lower().endswith("train.csv"):
            total += len(have)
    print(f"\nLoad hours across *train.csv files: {total}")
    print("2005-2011 is 61344 hours; to November 2011 is 60600 (December may sit in a solution file).")
    print("Check the first and last timestamps above by eye; the raw format is ambiguous to parse.")


# ---------- stress days ----------
def stress_flags(daily, train_end="2022-12-31", test=("2024-01-01", "2025-12-31")):
    tr = daily.loc["2016-02-01":train_end]
    lo, hi = tr["tmin"].quantile(0.05), tr["tmax"].quantile(0.95)
    te = daily.loc[test[0]:test[1]]
    cold, hot = te["tmin"] < lo, te["tmax"] > hi
    return lo, hi, len(te), int((cold | hot).sum()), int(cold.sum()), int(hot.sum())


TEMP_BOUNDS_C = (-80.0, 60.0)  # physical plausibility only; no real French or Italian value lies outside


def country_day_temps(allt, man):
    """Population-weighted hourly temperature for complete country-days only.

    A country's local day is eligible only if every city in the manifest for that country has
    exactly one row at each of the day's real local hours (23, 24 or 25) and every temperature
    is finite and within TEMP_BOUNDS_C. Otherwise the whole country-day is excluded: no averaging
    over the remaining cities, no substitution, no interpolation.
    Returns (hourly, excluded): hourly is a Series indexed by (country, local_day, valid_utc);
    excluded has columns country, local_day, reason.
    """
    pop = man.set_index(["country", "point"])["population"].astype(float)
    cities = man.groupby("country")["point"].apply(frozenset).to_dict()
    hourly, excluded = [], []
    for (country, day), g in allt.groupby(["country", "local_day"], sort=True):
        hours = {t.isoformat() for t in local_day_hours(dt.date.fromisoformat(day), TZ[country])}
        reasons = []
        have = set(g["point"])
        if have - cities[country]:
            reasons.append("unexpected_city")
        if cities[country] - have:
            reasons.append("missing_city")
        if g.duplicated(["point", "valid_utc"]).any():
            reasons.append("duplicate_row")
        if set(g["valid_utc"]) - hours:
            reasons.append("unexpected_hour")
        if any(set(g.loc[g.point == p, "valid_utc"]) != hours for p in cities[country] & have):
            reasons.append("missing_hour")
        t = pd.to_numeric(g["temp_c"], errors="coerce")
        if not (np.isfinite(t) & t.between(*TEMP_BOUNDS_C)).all():
            reasons.append("invalid_temperature")
        if reasons:
            excluded.append({"country": country, "local_day": day, "reason": ";".join(reasons)})
            continue
        w = g["point"].map(lambda p: pop[(country, p)]).to_numpy()
        h = g.assign(wt=t.to_numpy() * w, w=w).groupby("valid_utc")[["wt", "w"]].sum()
        hourly.append(pd.Series((h.wt / h.w).to_numpy(),
                                index=pd.MultiIndex.from_product([[country], [day], h.index],
                                                                 names=["country", "local_day", "valid_utc"])))
    hourly = pd.concat(hourly) if hourly else pd.Series(dtype=float)
    return hourly, pd.DataFrame(excluded, columns=["country", "local_day", "reason"])


def stress():
    path = Path("data_manifest.csv")
    if not path.exists():
        rows = [{"country": c, "point": n, "lat": a, "lon": o, "population": "", "source": "", "year": ""}
                for c, pts in POINTS.items() for n, (a, o) in pts.items()]
        pd.DataFrame(rows).to_csv(path, index=False)
        sys.exit("Wrote data_manifest.csv. Fill population, source and year, then rerun.")
    man = pd.read_csv(path)
    if man.population.isna().any():
        sys.exit("data_manifest.csv still has empty population values.")
    cache = OUT / "gfs_days"
    cache.mkdir(exist_ok=True)
    days = [d.date() for a, b in (("2016-02-01", "2022-12-31"), ("2024-01-01", "2025-12-31"))
            for d in pd.date_range(a, b)]
    for i, day in enumerate(days):
        f = cache / f"{day}.csv"
        if not f.exists():
            try:
                df = day_temps(day)
                df.to_csv(f.with_suffix(".tmp"), index=False)
                f.with_suffix(".tmp").replace(f)
            except Exception as e:
                print("FAILED", day, repr(e)[:150])
        if i % 100 == 0:
            print(f"{i}/{len(days)}")
    have = sorted(cache.glob("*.csv"))
    print(f"{len(have)} of {len(days)} days downloaded")
    allt = pd.concat(map(pd.read_csv, have))
    hourly, excluded = country_day_temps(allt, man)
    expected = {(c, str(d)) for c in ("FR", "IT") for d in days}
    present = set(zip(allt.country, allt.local_day))
    excluded = pd.concat([excluded, pd.DataFrame([{"country": c, "local_day": d, "reason": "not_downloaded"}
                                                  for c, d in sorted(expected - present)],
                                                 columns=excluded.columns)], ignore_index=True)
    excluded.to_csv(OUT / "stress_excluded_country_days.csv", index=False)
    print(f"Excluded country-days: {len(excluded)} -> {OUT / 'stress_excluded_country_days.csv'}")
    t = hourly.groupby(["country", "local_day"]).agg(["min", "max"])
    for c in ("FR", "IT"):
        d = t.loc[c].rename(columns={"min": "tmin", "max": "tmax"})
        d.index = pd.to_datetime(d.index)
        d = d.sort_index()
        n_train = len(d.loc["2016-02-01":"2022-12-31"])
        lo, hi, n, s, cold, hot = stress_flags(d)
        print(f"{c}: thresholds {lo:.1f} / {hi:.1f} C from {n_train} eligible training days; "
              f"{s} stress days of {n} eligible test days (cold {cold}, hot {hot})"
              f" -> {'enough' if s >= 40 else 'INCONCLUSIVE'}")
    if len(have) < len(days):
        print("Counts are provisional until every day is downloaded. Rerun to retry.")


# ---------- offline checks ----------
def selftest():
    paris = TZ["FR"]
    for day, n in ((dt.date(2025, 1, 15), 24), (dt.date(2025, 3, 30), 23), (dt.date(2025, 10, 26), 25)):
        _, leads, steps = leads_for(day, paris)
        assert len(leads) == n and steps[0] <= min(leads) and steps[-1] >= max(leads), (day, leads)
        assert 21 <= steps[0] and steps[-1] <= 48
    ns = "urn:test"
    xml = (f'<GL_MarketDocument xmlns="{ns}"><TimeSeries><curveType>A03</curveType><Period>'
           '<timeInterval><start>2025-07-01T00:00Z</start><end>2025-07-01T02:00Z</end></timeInterval>'
           '<resolution>PT15M</resolution>'
           '<Point><position>1</position><quantity>100</quantity></Point>'
           '<Point><position>5</position><quantity>200</quantity></Point>'
           '</Period></TimeSeries></GL_MarketDocument>').encode()
    values, filled = parse_load(xml)
    h = to_hourly(values)
    assert filled == 6 and list(h) == [100.0, 200.0], (filled, list(h))
    idx = pd.date_range("2016-02-01", "2025-12-31")
    d = pd.DataFrame({"tmin": 10.0, "tmax": 20.0}, index=idx)
    d.loc["2024-01-05", "tmin"] = -9
    d.loc["2025-07-05", "tmax"] = 45
    assert stress_flags(d)[3:] == (2, 1, 1)
    selftest_country_day()
    print("selftest passed")


def selftest_country_day():
    """Whole country-day excluded on any missing row, city or temperature; others unaffected."""
    man = pd.DataFrame([{"country": c, "point": p, "population": float(i + 1)}
                        for c, pts in POINTS.items() for i, p in enumerate(pts)])
    temp = {p: 10.0 + i for pts in POINTS.values() for i, p in enumerate(pts)}  # city i: 10+i C

    def rows(country, day):
        return [{"country": country, "local_day": day, "point": p, "valid_utc": t.isoformat(), "temp_c": temp[p]}
                for p in POINTS[country] for t in local_day_hours(dt.date.fromisoformat(day), TZ[country])]

    good = [("FR", "2025-01-15"), ("FR", "2025-03-30"), ("IT", "2025-01-15"), ("IT", "2025-10-26")]
    allt = pd.DataFrame(sum((rows(c, d) for c, d in good), []))
    drop_row = pd.DataFrame(rows("FR", "2025-01-16")).drop(index=5)                 # one Paris hour gone
    nan_temp = pd.DataFrame(rows("IT", "2025-01-16"))
    nan_temp.loc[nan_temp.point == "Rome", "temp_c"] = [np.nan] + [temp["Rome"]] * 23  # one Rome hour NaN
    no_city = pd.DataFrame(rows("FR", "2025-01-17")).query("point != 'Lille'")        # Lille absent all day
    bad_val = pd.DataFrame(rows("IT", "2025-01-17"))
    bad_val.loc[3, "temp_c"] = 999.0                                                  # implausible value
    allt = pd.concat([allt, drop_row, nan_temp, no_city, bad_val], ignore_index=True)

    hourly, excluded = country_day_temps(allt, man)
    got = {(r.country, r.local_day): r.reason for r in excluded.itertuples()}
    assert got == {("FR", "2025-01-16"): "missing_hour", ("IT", "2025-01-16"): "invalid_temperature",
                   ("FR", "2025-01-17"): "missing_city", ("IT", "2025-01-17"): "invalid_temperature"}, got
    days = hourly.groupby(["country", "local_day"]).size().to_dict()
    assert days == {("FR", "2025-01-15"): 24, ("FR", "2025-03-30"): 23,
                    ("IT", "2025-01-15"): 24, ("IT", "2025-10-26"): 25}, days
    weights = man.set_index("point").population
    for c in POINTS:
        expect = sum(temp[p] * weights[p] for p in POINTS[c]) / sum(weights[p] for p in POINTS[c])
        assert np.allclose(hourly.loc[c].to_numpy(), expect), c


if __name__ == "__main__":
    cmds = {"selftest": selftest, "entsoe": entsoe, "gfs": gfs, "publication": publication,
            "gefcom": gefcom, "stress": stress}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    OUT.mkdir(exist_ok=True)
    cmds[sys.argv[1]](*sys.argv[2:])
