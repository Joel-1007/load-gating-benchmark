import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))
import run_experiment as run  # noqa: E402
from gating import evaluate  # noqa: E402

OUT = Path("exploratory/results")
OUT.mkdir(exist_ok=True)
NAMES = ("FR", "IT", "GEFCOM")


def saved(name):
    """Assembled data of the test days, daily MAE table, z, and the saved per-seed forecasts."""
    *_, data, period, cold, hot, _ = run.load(name)
    te = period == "test"
    daily = pd.read_csv(f"results/{name}/daily_mae.csv", index_col=0, parse_dates=True)
    z = pd.read_csv(f"results/{name}/gate_signal.csv", index_col=0, parse_dates=True).z
    parts = [np.load(f"results/{name}/months/{m}.npz") for m in run.SETUP[name][3]]
    preds = {c: np.concatenate([p[c] for p in parts], axis=1) for c in run.experiment.CONFIGS}
    assert list(daily.index) == list(data.days[te])
    return data, te, daily, z, preds


def week_draws(days, reps=4000, seed=0):
    """Row numbers of each bootstrap sample of whole calendar weeks."""
    _, w = np.unique(evaluate.weeks(days), return_inverse=True)
    rows = [np.flatnonzero(w == k) for k in range(w.max() + 1)]
    r = np.random.default_rng(seed)
    return [np.concatenate([rows[k] for k in r.integers(0, len(rows), len(rows))]) for _ in range(reps)]


def ci(values, lo=.05, hi=.95):
    return np.nanquantile(values, lo), np.nanquantile(values, hi)
