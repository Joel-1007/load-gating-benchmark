"""Monthly refits for one country. Refuses real data until training is authorised."""
from pathlib import Path

import numpy as np
import pandas as pd

from .dataset import training_rows
from .network import CONFIGS, fit_predict

AUTHORISATION = Path(__file__).parent.parent / "docs/decisions/TRAINING_AUTHORISED.md"


def require_authorisation():
    if not AUTHORISATION.exists():
        raise PermissionError("Training on the real data is not authorised: the project lead has to approve it first.")


def run(data, z, months, epochs, seeds=range(10), configs=CONFIGS, synthetic=False):
    """Forecast each month with models refitted on the days complete before it.

    Returns (days, {configuration: array (seed, day, 24)}). The primary forecast is the mean over seeds.
    """
    if not synthetic:
        require_authorisation()
    z = np.asarray(z)
    if np.isnan(z).any():
        raise ValueError("days without a gate signal must be dropped before training")
    out, days = {c: [] for c in configs}, []
    for m in pd.PeriodIndex(months, freq="M"):
        tr = training_rows(data.days, m.start_time)
        te = np.asarray(data.days.to_period("M") == m)
        days.append(data.days[te])
        for c in configs:
            out[c].append(np.stack([fit_predict(data.X[tr], data.Y[tr], z[tr], data.X[te], z[te], c, s, epochs)
                                    for s in seeds]))
    return days[0].append(days[1:]), {c: np.concatenate(v, axis=1) for c, v in out.items()}
