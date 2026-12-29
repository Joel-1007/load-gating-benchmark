"""Writes followup_analysis/RESULTS.md: the text below plus every table, generated from followup_analysis/results."""
from pathlib import Path

import pandas as pd

R = Path("followup_analysis/results")


def md(df, digits=3):
    df = df.copy()
    for c in df.columns:
        if df[c].dtype.kind == "f":
            df[c] = df[c].map(lambda v: "" if pd.isna(v) else f"{v:,.{digits}f}")
    head = "| " + " | ".join(map(str, df.columns)) + " |\n|" + "---|" * len(df.columns) + "\n"
    return head + "".join("| " + " | ".join(map(str, r)) + " |\n" for r in df.astype(str).to_numpy())


t = lambda f: pd.read_csv(R / f"{f}.csv")
sf = t("1_scale_free").drop(columns=["note"])
power = t("6_power_rule")
TEXT = Path("followup_analysis/RESULTS_text.md").read_text()
parts = [TEXT,
         "\n## Tables\n\nAll values are exploratory. Intervals are 90% week-bootstrap intervals, unadjusted for the "
         "number of tests. Units: MW for France and Italy, the GEFCom2014 units for the US.\n",
         "\n### 1. Scale-free accuracy (all models)\n\nLightGBM: MAPE and peak-hour error are empty because only its "
         "daily MAE was saved; recovering its hourly forecasts would need retraining.\n\n", md(sf),
         "\n### 2. Diebold-Mariano tests (real gate minus control, daily MAE, Newey-West lag 7)\n\n",
         md(t("2_diebold_mariano")),
         "\n### 3. Signed bias: mean of actual minus forecast (negative = forecast too high)\n\n", md(t("3_bias")),
         "\n### 4. Gate structure and signal\n\n", md(t("4_gate_split")),
         "\n### 5a. Signal z by group of test days\n\n", md(t("5a_z_by_group")),
         "\n### 5b. AUC of z for the 10% of days with the highest no-gate MAE\n\n", md(t("5b_auc")),
         "\n### 5c. Holidays in the signal window (dates D-8 to D-1)\n\n", md(t("5c_holidays").T.reset_index()
                                                                        .rename(columns={"index": "measure"})),
         "\n### 5d. High z after a baseline failure (1-7 days after one of the baseline's worst 5% of days)\n\n",
         md(t("5d_after_failure")),
         "\n### 5e. Onset of stress spells (d = real gate minus no gate)\n\n", md(t("5e_onset")),
         "\n### 6. Power of the frozen rule\n\nSmallest true improvement (% of the control's MAE) giving at least "
         "80% power:\n\n", md(t("6_power_summary"), 1),
         "\nPower of the full rule:\n\n", md(power[power.delta_pct.isin([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10])]),
         "\nPer comparison and per step: `results/6_power_by_comparison.csv`.\n",
         "\n### 7. Epochs (validation MAE)\n\n", md(t("7_epochs")),
         "\n### 8a. US: R² on the second test year, with z in different forms\n\n", md(t("8a_us_r2")),
         "\n### 8b. US: MAE on stress days and on other days of the same season\n\n", md(t("8b_us_baseline")),
         "\n### 9. Weather-forecast publication check and stress-threshold sensitivity\n\n",
         md(t("9_gfs_publication_coverage")), "\n", md(t("9_stress_threshold_sensitivity"))]
Path("followup_analysis/RESULTS.md").write_text("".join(parts))
