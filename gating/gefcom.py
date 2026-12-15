"""Load GEFCom2014-L for the secondary replication and assemble its inputs. Fits nothing.

Stamps are hour-ending and written without separators (112005 = 1/1/2005), so the hourly order resolves them, as in
reports/gefcom_audit.py. Every day has 24 hours, so there are no clock changes: stamps are treated as a fixed clock.
Temperature is the mean of the 25 stations, observed (oracle), converted from Fahrenheit to Celsius.
"""
from pathlib import Path
from zoneinfo import ZoneInfo

import holidays
import pandas as pd

from .dataset import assemble

ROOT, TZ = Path("data/gefcom/Load"), ZoneInfo("UTC")  # a fixed clock, not a claim about the utility's time zone
PERIODS = (("training", "2006-02-01", "2008-12-31"), ("validation", "2009-01-01", "2009-12-31"),
           ("test", "2010-01-01", "2011-12-31"))


def hourly():
    files = [ROOT / f"Task {k}/L{k}-train.csv" for k in range(1, 16)]
    d = pd.concat([pd.read_csv(f, dtype={"TIMESTAMP": str}) for f in files])
    end = pd.read_csv(ROOT / "Solution to Task 15/solution15_L.csv", dtype={"TIMESTAMP": str})
    warm = pd.read_csv(ROOT / "Solution to Task 15/solution15_L_temperature.csv")
    stations = [f"w{i}" for i in range(1, 26)]
    d = d[d.LOAD.notna()]
    # File order is hourly from 2005-01-01 01:00 (audited: no gap, no duplicate); check every stamp against it.
    t = pd.date_range("2005-01-01 01:00", periods=len(d) + len(end), freq="h")
    for raw, k in zip([*d.TIMESTAMP, *end.TIMESTAMP], t):
        if raw != f"{k.month}{k.day}{k.year} {k.hour}:00":
            raise ValueError(f"stamp {raw} is not {k}")
    if [(pd.Timestamp(a).date(), int(h)) for a, h in zip(warm.iloc[:, 0], warm.iloc[:, 1])] != \
            [((k - pd.Timedelta(hours=1)).date(), (k - pd.Timedelta(hours=1)).hour + 1) for k in t[len(d):]]:
        raise ValueError("December 2011 temperatures do not line up with the load")
    fahrenheit = pd.concat([d[stations], warm[stations]]).mean(axis=1, skipna=False).to_numpy()
    start = (t - pd.Timedelta(hours=1)).tz_localize("UTC")  # hour-ending -> hour-starting, as for ENTSO-E
    return (pd.Series([*d.LOAD, *end.LOAD], index=start, dtype=float),
            pd.Series((fahrenheit - 32) / 1.8, index=start))


def stress_days(temp):
    g = temp.groupby(temp.index.tz_localize(None).normalize()).agg(["min", "max"])
    tr, te = g[PERIODS[0][1]:PERIODS[0][2]], g[PERIODS[2][1]:PERIODS[2][2]]
    lo, hi = tr["min"].quantile(0.05), tr["max"].quantile(0.95)
    return lo, hi, te["min"] < lo, te["max"] > hi


def load_gefcom():
    load, temp = hourly()
    period = pd.concat([pd.Series(p, index=pd.date_range(a, b)) for p, a, b in PERIODS])
    off = holidays.country_holidays("US", years=range(2005, 2013))
    return assemble(load, temp, period.index, TZ, set(off)), period
