"""Final eligibility audit: weather, load and 144-hour rules together. PROVISIONAL until reviewed; freezes nothing.

A day is eligible for a country only if
  weather  all five cities have a valid temperature at every local hour (pilot.country_day_temps)
  load     no target hour is missing, and no input window (D-2, D-7, D-1 00:00-08:00) meets a gap over 2 hours
  errors   at least 144 of the 168 hours ending 08:00 local on D-1 can have a baseline error: the hour has
           observed (not interpolated) load, its local day has eligible weather, and it is in 2016 or later
No baseline is fitted: the third rule counts hours for which an error could be computed.
Thresholds use every weather-eligible training day, because the protocol removes only weather-excluded days
from thresholds. The alternative (fully eligible training days) is printed as a sensitivity check.

  python final_eligibility.py   -> reports/final_eligibility/
"""
import datetime as dt
from pathlib import Path

import pandas as pd

import pilot
from audit_entsoe_full import runs, series

OUT = Path("reports/final_eligibility")
PERIODS = (("baseline_first_fit", "2015-01-16", "2015-12-31"), ("baseline_errors_only", "2016-01-01", "2016-01-31"),
           ("training", "2016-02-01", "2022-12-31"), ("validation", "2023-01-01", "2023-12-31"),
           ("test", "2024-01-01", "2025-12-31"))
NET = ("training", "validation", "test")


def weather():
    files = sorted((pilot.OUT / "gfs_days").glob("*.csv")) + sorted((pilot.OUT / "gfs_days_remaining").glob("*.csv"))
    hourly, bad = pilot.country_day_temps(pd.concat(map(pd.read_csv, files)), pd.read_csv("data_manifest.csv"))
    return hourly.groupby(["country", "local_day"]).agg(["min", "max"]), bad


def week(day):
    y, w, _ = dt.date.fromisoformat(day).isocalendar()
    return f"{y}-W{w:02d}"


def stress(days, lo, hi):
    return days.tmin_c < lo, days.tmax_c > hi


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    temps, bad = weather()
    print("country-days downloaded but failing the weather rule:", len(bad))
    rows, gaps = [], []
    for c in ("FR", "IT"):
        tz = pilot.TZ[c]
        load = series(c, "actual")["hourly"]
        gap = pd.Series(0, index=load.index)
        for a, b, n in runs(load.isna()):
            gap[a:b] = n
            gaps.append((c, a, b, n, a.tz_convert(tz), b.tz_convert(tz)))
        local = load.index.tz_convert(tz)
        wet = pd.Series(local.strftime("%Y-%m-%d"), index=load.index).isin(set(temps.loc[c].index))
        can = (load.notna() & wet & (local.year >= 2016)).astype(int)
        hours = lambda d: pd.DatetimeIndex(pilot.local_day_hours(d, tz))
        for period, a, b in PERIODS:
            for D in (x.date() for x in pd.date_range(a, b)):
                s, back = str(D), lambda k: hours(D - dt.timedelta(days=k))
                y1 = back(1)
                y1 = y1[y1.tz_convert(tz).hour < 8]
                miss = int((gap[hours(D)] > 0).sum())
                long = [k for k, h in (("D-1", y1), ("D-2", back(2)), ("D-7", back(7))) if gap[h].max() > 2] \
                    if period in NET else []
                w_ok = (c, s) in temps.index
                window = pd.date_range(end=y1[-1], periods=168, freq="h")
                n_err = int(can[window].sum()) if period in NET else None
                why = ([] if w_ok else ["weather"]) + (["missing_target_load"] if miss else []) + \
                      (["long_input_gap"] if long else []) + (["under_144_errors"] if n_err is not None and n_err < 144 else [])
                t = temps.loc[(c, s)] if w_ok else {"min": None, "max": None}
                rows.append(dict(country=c, local_day=s, period=period, eligible=not why, reasons=";".join(why),
                    missing_target_hours=miss, long_gap_inputs=";".join(long), baseline_errors_of_168=n_err,
                    tmin_c=t["min"], tmax_c=t["max"], week=week(s)))
    d = pd.DataFrame(rows)
    d[["cold", "hot"]] = False
    thr, sens = [], []
    for c in ("FR", "IT"):
        tr = d[(d.country == c) & (d.period == "training")]
        te = d[(d.country == c) & (d.period == "test")]
        for name, base in (("weather-eligible", tr[tr.tmin_c.notna()]), ("fully eligible", tr[tr.eligible])):
            lo, hi = base.tmin_c.quantile(0.05), base.tmax_c.quantile(0.95)
            cold, hot = stress(te, lo, hi)
            k = te.eligible & (cold | hot)
            sens.append((c, name, len(base), round(lo, 3), round(hi, 3), int(k.sum())))
            if name == "weather-eligible":
                d.loc[te.index, "cold"], d.loc[te.index, "hot"] = cold, hot
    d["baseline_errors_of_168"] = d.baseline_errors_of_168.astype("Int64")
    d.to_csv(OUT / "all_days.csv", index=False)
    for p in NET:
        d[(d.period == p) & d.eligible][["country", "local_day"]].to_csv(OUT / f"{p}_dates.csv", index=False)
    d[~d.eligible].drop(columns=["tmin_c", "tmax_c"]).to_csv(OUT / "exclusion_register.csv", index=False)
    st = d[(d.period == "test") & (d.cold | d.hot)]
    st[st.eligible].to_csv(OUT / "stress_days.csv", index=False)
    pd.DataFrame(gaps, columns=["country", "first_hour_utc", "last_hour_utc", "hours", "first_hour_local",
                                "last_hour_local"]).to_csv(OUT / "missing_load_hours.csv", index=False)
    print(d.groupby(["country", "period"], sort=False).agg(days=("eligible", "size"), eligible=("eligible", "sum")))
    print("\nReasons (a day can have several)\n", d[~d.eligible].groupby(["country", "period", "reasons"], sort=False).size())
    n = d[d.period.isin(NET)]
    print("\n144-hour rule\n", n.assign(full=n.baseline_errors_of_168 == 168, under=n.baseline_errors_of_168 < 144)
          .groupby(["country", "period"], sort=False).agg(days=("full", "size"), all168=("full", "sum"),
          under144=("under", "sum"), lowest=("baseline_errors_of_168", "min")))
    print("lowest among eligible", n[n.eligible].groupby(["country", "period"]).baseline_errors_of_168.min().to_dict())
    print("days failing only this rule:", n[n.reasons == "under_144_errors"][["country", "local_day", "baseline_errors_of_168"]].values.tolist())
    print("\nThresholds and count sensitivity"); [print(x) for x in sens]
    e = st[st.eligible]
    print("\nStress days lost to eligibility:", st[~st.eligible][["country", "local_day", "reasons"]].values.tolist())
    for c, g in e.groupby("country"):
        print(c, "stress", len(g), "cold", int(g.cold.sum()), "hot", int(g.hot.sum()), "| weeks", g.week.nunique(),
              "cold", g[g.cold].week.nunique(), "hot", g[g.hot].week.nunique(), "| days per week",
              g.week.value_counts().value_counts().sort_index().to_dict(), "| year", g.local_day.str[:4].value_counts().to_dict(),
              "| month", g.local_day.str[5:7].value_counts().sort_index().to_dict())
    old = pd.read_csv("reports/stress_days.csv")
    print("identical to pilot stress list:", set(zip(old.country, old.local_day)) == set(zip(e.country, e.local_day)))
    x = d[~d.eligible & d.period.isin(NET)]
    print("\nExclusions by year", x.groupby(["country", x.local_day.str[:4]]).size().to_dict())
    print("by month", x.groupby(["country", x.local_day.str[5:7]]).size().to_dict())
    print("by weekday (0=Mon)", x.groupby(["country", pd.to_datetime(x.local_day).dt.day_of_week]).size().to_dict())
    fr = d[(d.country == "FR") & (d.period == "training") & d.tmin_c.notna()]
    print("FR training mean tmin/tmax kept vs excluded\n", fr.groupby("eligible")[["tmin_c", "tmax_c"]].mean().round(2))


if __name__ == "__main__":
    main()
