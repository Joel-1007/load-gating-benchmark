"""Writes exploratory/RESULTS.md. All table values come from the CSV files."""
import pandas as pd

from common import OUT

N = {"FR": "France", "IT": "Italy", "GEFCOM": "US"}
CTRL = {"ungated": "no gate", "shuffled": "shuffled gate", "signal_input": "signal as input"}
COND = {"null": "No regime", "noise_only": "Harder days only", "effect_025": "Response +25%", "effect_05": "Response +50%", "effect_05_noise": "Response +50%, harder days"}
CONF = {"real": "Real gate", "ungated": "No gate", "shuffled": "Shuffled gate", "signal_input": "Signal as input", "constant": "Constant gate"}


def rd(n):
    return pd.read_csv(OUT / f"{n}.csv", keep_default_na=False)


def tab(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|---" * len(head) + "|"] + ["| " + " | ".join(map(str, r)) + " |" for r in rows])


def num(n, x):
    return f"{x:,.0f}" if n != "GEFCOM" else f"{x:.2f}"


a, q, b, c, d, e, f, z = map(rd, ("A_correlation", "A_quintiles", "B_added_information", "C_summary", "D_seeds", "E_us_without_spike", "F_summary", "F_signal_by_regime"))
who = {"ungated": "no-gate network", "regression_baseline": "regression baseline"}
iv = lambda r, p=2: f"{r.value:.{p}f} [{r.lo90:.{p}f}, {r.hi90:.{p}f}]"  # noqa: E731
A1 = tab(["Data", "Error of", "Days", "n", "Pearson", "Spearman"], [
    (N[k[0]], who[k[1]], k[2], g.n.iloc[0], *(iv(g[g.measure == m].iloc[0]) for m in ("pearson", "spearman")))
    for k, g in a.groupby(["dataset", "error_of", "days"], sort=False)])
A2 = tab(["Data", "Error of", "Lowest z", "2", "3", "4", "Highest z"], [(N[k[0]], who[k[1]], *(num(k[0], x) for x in g.mae)) for k, g in q.groupby(["dataset", "error_of"], sort=False)])
B = tab(["Data", "Coefficient of z on log MAE", "R², second test year, without z", "with z"], [
    (N[r.dataset], f"{r.coef_z_on_log_mae:.3f} [{r.lo90:.3f}, {r.hi90:.3f}]", f"{r.r2_year2_without_z:.3f}", f"{r.r2_year2_with_z:.3f}") for r in b.itertuples()])
C = tab(["Data", "Largest difference from saved forecasts", "Mean gate", "Lowest tenth of z", "Highest tenth of z", "Change in forecast if z = 0", "as % of MAE", "same, highest tenth of z"], [
    (N[r.dataset], f"{r.max_diff_from_saved:g}", f"{r.mean_gate:.3f}", f"{r.mean_gate_low_z:.3f}", f"{r.mean_gate_high_z:.3f}", num(r.dataset, r.forecast_change), f"{r.change_pct_of_mae:.1f}%", num(r.dataset, r.change_high_z)) for r in c.itertuples()])
D = tab(["Data", "Days", "Configuration", "Mean single-seed MAE (sd)", "Ensemble MAE", "Gain from averaging", "Spread between seeds"], [
    (N[r.dataset], r.days, CONF[r.config], f"{num(r.dataset, r.mean_seed_mae)} ({num(r.dataset, r.sd_seed_mae)})", *(num(r.dataset, x) for x in (r.ensemble_mae, r.gain, r.seed_spread))) for r in d.itertuples()])
E = tab(["Control", "Days", "n", "Real gate", "Control", "Mean difference", "Upper 95% bound", "Limit", "Passes"], [
    (CTRL[r.control], r.days, r.n, f"{r.mae_real:.2f}", f"{r.mae_control:.2f}", f"{r.mean_d:.3f}", f"{r.upper95:.3f}", f"{r.limit:.3f}", "yes" if str(r.passed) == "True" else "no") for r in e.itertuples()])
F1 = tab(["Condition", "Signal", *(f"vs {x}" for x in CTRL.values())], [
    (COND[k], s, *("{0.change_pct:+.1f} [{0.lo95:.1f}, {0.hi95:.1f}]".format(f[(f.condition == k) & (f.signal == s) & (f.control == x) & (f.days == "mae")].iloc[0]) for x in CTRL))
    for k in COND for s in ("study signal", "true regime")])
z = z.set_index("condition")
F2 = tab(["Condition", "z, regime on", "z, regime off", "MAE without gate, on", "off"], [(COND[k], f"{z.z_on[k]:.2f}", f"{z.z_off[k]:.2f}", f"{z.mae_on[k]:,.0f}", f"{z.mae_off[k]:,.0f}") for k in COND])

(OUT.parent / "RESULTS.md").write_text(f"""# Exploratory results

**Status: exploratory.** These analyses were planned ([PLAN.md](PLAN.md)) and run on 17 December 2026, after the confirmatory result was known. They try to explain that result. They do not change it: the hypothesis is **not supported**. Every output in the plan is reported here or in `results/`.

Errors are MAE in MW for France and Italy and in dataset units for the US. Square brackets are 90% intervals from a bootstrap of whole weeks, except in part F, where they are 95% intervals over 10 simulated series.

## Summary

1. **The signal does predict how hard the next day is,** most clearly in France. On US stress days no such relation is visible.
2. **Part of that is already known from weather, calendar and recent load.** The extra information in z is small, and its size is uncertain.
3. **The trained gates do respond to the signal.** It changes the forecast by 7-14% of the MAE, but the forecast does not become more accurate.
4. **The gate can work when its signal identifies a real change in how load responds to temperature.** In simulated data with an ideal signal it cuts the error by 32-45%. Supplying that ideal signal as an ordinary input achieves nearly as much.
5. **With the study's own signal there is no gain over the network without a gate,** even in simulations where the load response really does change.

The likely reason: z says that a day will be harder, not whether load will be higher or lower. This explanation fits the results but is not proven for the real data.

## A. Does the signal predict how hard the next day is?

Correlation between z and the MAE of the next day. "No extremes" leaves out the 1% of days with the highest z and the 1% with the highest MAE.

{A1}

Mean MAE in each fifth of the test days, ordered by z:

{A2}

![MAE by fifth of z](figures/quintiles.png)

- For the no-gate network the rank correlation is positive in all three datasets and stays so without the extremes.
- In France the error more than doubles from the lowest to the highest fifth. In Italy the rise is not steady: the fourth fifth is worse than the highest.
- In the US the relation is weak. It is absent on stress days, and for the regression baseline.

## B. Does z add information?

Regression of the log MAE of the no-gate network on calendar, temperature and recent load, with and without z. R² is for the second test year, after fitting on the first.

{B}

The interval excludes zero only in Italy. In the second year z improves R² slightly in France and Italy and worsens it in the US.

## C. What did the trained gates do?

The gate weights had not been saved, so the networks were retrained. Their forecasts are identical to the saved ones.

{C}

The average gate stays near 0.5 whatever z is, because some units open while others close. Setting z to its mean still changes the forecast, and more so when z is high. The gates are in use; they just do not help.

## D. Seeds and averaging

The primary forecast is the mean of ten seeds. "Gain" is the single-seed MAE minus the MAE of that mean.

{D}

On all days, a single network with the real gate and one without a gate are nearly level. In these data the no-gate networks differ more from each other, so averaging helps them more. Part of the no-gate network's advantage in the confirmatory comparison therefore comes from averaging. The single-seed figures do not replace the primary result, and they do not show a benefit of the gate either.

![Validation curves](figures/validation_curves.png)

Validation error flattens well before 200 epochs in every configuration. The vertical axis is cut during the first epochs; all values are in `../results/*/validation_mae_by_epoch.csv`.

## E. US results without the August 2011 load collapse

Ten days removed (28 August to 6 September 2011).

{E}

All six comparisons still fail, so the collapse does not explain the US result.

## F. Positive control

Real French temperature and calendar, simulated load with a hidden on/off regime. Networks are trained as in the study (160 epochs, five seeds). The **true regime** is an ideal signal that no forecaster has. Values are the change in MAE of the real gate in percent; below zero, the gate is better.

{F1}

![Positive control](figures/positive_control.png)

Signal and error when the regime is on and off:

{F2}

- **True regime:** the gate works, as defined in the plan, in all three conditions where the load response changes. Its advantage over the same signal used as an input is only 1-2%.
- **Study signal:** it does not meet that definition in any condition. One interval against the shuffled gate lies just below zero (response +50% with harder days), but the comparison with no gate does not, and signal as input is better there.
- **Harder days only:** z rises clearly when the regime is on, yet the gate brings no gain over no gate. This is what the plan predicted.
- **No regime:** no false gain. The gate costs up to about 0.5%.
- When only the response changes, z barely differs between the two regimes. The study's signal hardly detects this kind of change.

Results for days with the regime on and off are in `results/F_summary.csv`.

**Limits.** The size of the gains depends on how the simulation was built and says nothing about the gain to expect on real load. The regime was made unrelated to weather, with spells of 21 days on average; other regimes might be easier or harder to detect.

## What these results do not show

- They do not show that gating in general fails. They concern one signal, one small network and three datasets.
- "No benefit found" is not proof of no effect.
- The test years have now been used. Any new idea that comes from this document needs new data for a confirmatory test.

## How to reproduce

`launch.sh` runs the computations on the server (parts C and F need the model container). Then, on saved files only: `summarise.py`, `figures.py`, `write_results.py`.

**Correction during the work.** The first summary of part F left out the "No regime" condition, because pandas read its name, `null`, as a missing value. This was found and fixed before anything was written up. The other conditions did not change.
""")
