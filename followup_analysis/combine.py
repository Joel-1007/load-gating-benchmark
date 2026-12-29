"""Joins the per-dataset tables of analyses.py into one CSV per part."""
from pathlib import Path
import pandas as pd
R = Path("followup_analysis/results")
for p in sorted({f.name.rsplit("_", 1)[0] for f in (R / "by_dataset").glob("*.csv") if not f.name.startswith("daily_")}):
    parts = [pd.read_csv(f) for f in sorted((R / "by_dataset").glob(f"{p}_*.csv"))]
    df = pd.concat(parts)
    df[["dataset"] + [c for c in df.columns if c != "dataset"]].to_csv(R / f"{p}.csv", index=False)
    print(p, len(df))
