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


# Approved in DN-6. Everything not listed is the library default of the pinned version; nothing is tuned.
# The last four lines only make runs repeatable and cap the cores.
LIGHTGBM = {"objective": "regression_l1", "num_iterations": 100,
            "seed": 0, "deterministic": True, "force_row_wise": True, "num_threads": 2,
            "verbose": -1}


def lightgbm(data, z, months):
    """24 independent models, one per clock hour, refitted monthly on the same days as the networks.

    Inputs are the network's inputs plus the gate signal z, so it sees exactly what the proposed network sees.
    Returns (days, errors, record), where record holds the version and every effective parameter.
    """
    import lightgbm as lgb
    X, out, days, used = np.column_stack([data.X, np.asarray(z)]), [], [], set()
    for m in pd.PeriodIndex(months, freq="M"):
        tr, te = training_rows(data.days, m.start_time), np.asarray(data.days.to_period("M") == m)
        pred = np.empty((te.sum(), 24))
        for h in range(24):
            y = data.Y[tr][:, :, h]
            r, occ = np.nonzero(~np.isnan(y))
            model = lgb.train(dict(LIGHTGBM), lgb.Dataset(X[tr][r], y[r, occ]))
            used.add(model.model_to_string().split("\nparameters:\n")[1].split("\nend of parameters")[0])
            pred[:, h] = model.predict(X[te])
        out.append(data.Y[te] - pred[:, None, :])
        days.append(data.days[te])
    if len(used) != 1:
        raise RuntimeError("LightGBM parameters differed between models")
    effective = dict(line.strip("[]").split(": ", 1) if ": " in line else (line.strip("[]").rstrip(":"), "")
                     for line in used.pop().splitlines() if line.startswith("["))
    record = {"lightgbm_version": lgb.__version__, "models_per_refit": 24, "set_by_us": LIGHTGBM,
              "inputs": data.names + ["gate_signal_z"], "effective_parameters": effective}
    return days[0].append(days[1:]), np.concatenate(out), record
