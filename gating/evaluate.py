"""Daily errors, whole-week bootstrap and the protocol's success rule."""
import numpy as np
import pandas as pd

from .network import PRIMARY


def daily_mae(Y, pred):
    """Average over the 23, 24 or 25 hours that exist."""
    return np.nanmean(np.abs(Y - pred[:, None, :]), axis=(1, 2))


def weeks(days):
    iso = pd.DatetimeIndex(days).isocalendar()
    return (iso.year * 100 + iso.week).to_numpy().astype(int)


def week_bootstrap(d, week, keep, reps=10_000, seed=0):
    """Bootstrap means of d over the kept days, resampling all calendar weeks of the test period."""
    _, w = np.unique(week, return_inverse=True)
    n = w.max() + 1
    total = np.bincount(w, np.where(keep, d, 0), n)
    count = np.bincount(w, keep.astype(float), n)
    draw = np.random.default_rng(seed).integers(0, n, (reps, n))
    c = count[draw].sum(1)
    return total[draw].sum(1)[c > 0] / c[c > 0]


def compare(Y, preds, days, stress, reps=10_000, seed=0, margin=0.01):
    """One country. preds: configuration -> (n, 24) seed-ensemble forecast."""
    mae, wk, rows = {k: daily_mae(Y, p) for k, p in preds.items()}, weeks(days), []
    for k in PRIMARY:
        d = mae["real"] - mae[k]
        for name, keep in (("stress", np.asarray(stress, bool)), ("all", np.ones(len(d), bool))):
            b = week_bootstrap(d, wk, keep, reps, seed)
            limit = 0.0 if name == "stress" else margin * mae[k].mean()
            up = np.quantile(b, 0.95)
            rows.append(dict(control=k, days=name, n=int(keep.sum()), mae_real=mae["real"][keep].mean(),
                             mae_control=mae[k][keep].mean(), mean_d=d[keep].mean(), upper95=up, limit=limit,
                             effect_pct=100 * (1 - mae["real"][keep].mean() / mae[k][keep].mean()),
                             passed=bool(up < limit)))
    return pd.DataFrame(rows)


def supported(results):
    """Every comparison must pass in every country."""
    return all(r.passed.all() and len(r) == 2 * len(PRIMARY) for r in results.values())
