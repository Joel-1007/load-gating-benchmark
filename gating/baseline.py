"""Regression baseline B, its stored out-of-sample errors, and the gate signal z."""
import numpy as np
import pandas as pd

from .dataset import known_before, local_parts


def features(temp, tz, origin):
    """Trend, month, weekday-by-hour, and T, T^2, T^3 each interacted with month and with hour."""
    loc = temp.index.tz_convert(tz)
    m, h, w = loc.month.to_numpy() - 1, loc.hour.to_numpy(), loc.day_of_week.to_numpy()
    trend = ((temp.index - origin) / pd.Timedelta(days=365.25)).to_numpy()
    M, H = np.eye(12)[m], np.eye(24)[h]
    cols = [trend[:, None], M, np.eye(168)[w * 24 + h]]
    for p in (1, 2, 3):
        t = (temp.to_numpy() / 20.0) ** p
        cols += [M * t[:, None], H * t[:, None]]
    return np.hstack(cols)


def stored_errors(load, temp, tz, first_month, last_month):
    """Monthly refits on every hour known by then. Each month's errors are written once and never revised."""
    ok = load.notna() & temp.reindex(load.index).notna()
    y, T = load[ok], temp.reindex(load.index)[ok]
    F, month = features(T, tz, load.index[0]), T.index.tz_convert(tz).tz_localize(None).to_period("M")
    err = pd.Series(np.nan, index=load.index)
    for p in pd.period_range(first_month, last_month, freq="M"):
        fit = np.asarray(y.index < known_before(p.start_time, tz))
        now = np.asarray(month == p)
        coef, *_ = np.linalg.lstsq(F[fit], y.to_numpy()[fit], rcond=None)  # minimum norm: dummies are collinear
        err[y.index[now]] = y.to_numpy()[now] - F[now] @ coef
    return err


def variability(err, days, tz, need=144, width=168):
    """v_D: standard deviation of the errors in the 168 hours ending 08:00 on D-1; NaN below `need` errors."""
    out = []
    for d in days:
        end = known_before(d, tz)
        w = err.reindex(pd.date_range(end - pd.Timedelta(hours=width), end, freq="h", inclusive="left"))
        out.append(w.std(ddof=1) if w.count() >= need else np.nan)
    return pd.Series(out, index=pd.DatetimeIndex(days))


def standardise(v, train_mask):
    mu, sd = v[train_mask].mean(), v[train_mask].std(ddof=1)
    return (v - mu) / sd, mu, sd
