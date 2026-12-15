"""Reference forecasts, as errors in the same (day, occurrence, hour) layout as the targets. Descriptive only."""
import numpy as np
import pandas as pd

from .dataset import local_parts, training_rows


def to_days(s, days, tz):
    """Hourly UTC series -> (n, 2, 24)."""
    p = local_parts(s.index, tz)
    row = p.day.map(pd.Series(range(len(days)), index=days))
    k = row.notna().to_numpy()
    out = np.full((len(days), 2, 24), np.nan)
    out[row[k].astype(int), p.occ[k], p.hour[k]] = s[k]
    return out


def seasonal_naive(data, keep):
    """Same clock hour seven days earlier."""
    i = data.names.index("load_d7_h0")
    return data.Y[keep] - data.X[keep][:, None, i:i + 24]


def lightgbm(data, months, rounds=100, **settings):
    """One model per clock hour on the same inputs, refitted monthly like the networks."""
    import lightgbm as lgb
    out = []
    for m in pd.PeriodIndex(months, freq="M"):
        tr, te = training_rows(data.days, m.start_time), np.asarray(data.days.to_period("M") == m)
        pred = np.empty((te.sum(), 24))
        for h in range(24):
            y = data.Y[tr][:, :, h]
            r, occ = np.nonzero(~np.isnan(y))
            model = lgb.train({"objective": "l1", "seed": 0, "verbose": -1, "num_threads": 1, "deterministic": True,
                               **settings}, lgb.Dataset(data.X[tr][r], y[r, occ]), num_boost_round=rounds)
            pred[:, h] = model.predict(data.X[te])
        out.append(data.Y[te] - pred[:, None, :])
    return np.concatenate(out)
