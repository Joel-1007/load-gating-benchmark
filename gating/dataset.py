"""Turn hourly load and forecast temperature (UTC index) into one input row and one target per day.

Nothing here fits a model. Load inputs stop at 08:00 local on D-1; the clock-change rules are the protocol's.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

ISSUE_LOAD_HOUR = 8  # load is known for periods ending no later than 08:00 on D-1


@dataclass
class Data:
    days: pd.DatetimeIndex   # local calendar days, no time zone
    X: np.ndarray            # (n, p) raw inputs, not yet scaled
    Y: np.ndarray            # (n, 2, 24) first and, on a 25 h day, second observation of each clock hour
    names: list


def local_parts(index, tz):
    loc = index.tz_convert(tz)
    f = pd.DataFrame({"day": loc.tz_localize(None).normalize(), "hour": loc.hour}, index=index)
    f["occ"] = f.groupby(["day", "hour"]).cumcount()
    return f


def fill_short_gaps(s, limit=2):
    """Linear interpolation of gaps of at most `limit` hours; longer gaps stay missing in full."""
    na = s.isna()
    length = na.groupby((na != na.shift()).cumsum()).transform("sum")
    return s.where(~(na & (length <= limit)), s.interpolate(limit_area="inside"))


def profile(s, tz):
    """Day x 24 clock hours. A repeated hour is averaged; the hour absent on a 23 h day is interpolated."""
    p = local_parts(s.index, tz)
    g = s.groupby([p.day, p.hour])
    out = g.mean().where(g.count() == g.size()).unstack()
    present = g.size().unstack()
    for day in present.index[present[2].isna() & present[1].notna() & present[3].notna()]:
        out.loc[day, 2] = (out.loc[day, 1] + out.loc[day, 3]) / 2
    return out


def calendar(days, holiday_set):
    wd = np.eye(7)[days.day_of_week]
    ang = 2 * np.pi * (days.day_of_year.to_numpy() - 1) / np.where(days.is_leap_year, 366, 365)
    hol = np.array([d.date() in holiday_set for d in days], float)
    return np.column_stack([wd, np.sin(ang), np.cos(ang), hol])


def assemble(load, temp, days, tz, holiday_set):
    days = pd.DatetimeIndex(days)
    # A gap reaching the 08:00 cut-off would be interpolated with a load not yet known at issue time.
    last = pd.DatetimeIndex([(d - pd.Timedelta(days=1) + pd.Timedelta(hours=ISSUE_LOAD_HOUR - 1)).tz_localize(tz)
                             for d in days]).tz_convert("UTC")
    if load.reindex(last).isna().any():
        raise ValueError(f"load gap at the 08:00 cut-off: {list(days[load.reindex(last).isna().to_numpy()])[:5]}")
    L, T = profile(fill_short_gaps(load), tz), profile(temp, tz)
    back = lambda k: L.reindex(days - pd.Timedelta(days=k)).to_numpy()
    X = np.column_stack([back(2), back(7), back(1)[:, :ISSUE_LOAD_HOUR], T.reindex(days).to_numpy(),
                         calendar(days, holiday_set)])
    names = [f"load_d2_h{h}" for h in range(24)] + [f"load_d7_h{h}" for h in range(24)] + \
            [f"load_d1_h{h}" for h in range(ISSUE_LOAD_HOUR)] + [f"temp_h{h}" for h in range(24)] + \
            [f"weekday_{i}" for i in range(7)] + ["year_sin", "year_cos", "holiday"]
    p = local_parts(load.index, tz)
    Y = np.full((len(days), 2, 24), np.nan)
    row = p.day.map(pd.Series(range(len(days)), index=days))
    k = row.notna().to_numpy()
    Y[row[k].astype(int), p.occ[k], p.hour[k]] = load[k]
    if np.isnan(X).any():
        raise ValueError(f"missing inputs on {list(days[np.isnan(X).any(axis=1)])[:5]}")
    return Data(days, X, Y, names)


def known_before(month, tz):
    """UTC time up to which load is known when the first day of `month` is forecast: 08:00 on the day before."""
    d = pd.Timestamp(month).normalize() - pd.Timedelta(days=1) + pd.Timedelta(hours=ISSUE_LOAD_HOUR)
    return d.tz_localize(tz).tz_convert("UTC")


def training_rows(days, month):
    """Days complete at that moment. The last day of the previous month is not, so it is left out."""
    return np.asarray(days <= pd.Timestamp(month) - pd.Timedelta(days=2))
