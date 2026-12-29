# Plan for the follow-up analyses (Study 2: diagnosis)

**Written:** 29 December 2026, before any analysis in this plan was run. Some numbers were already seen: see "What has already been seen".
**Why:** the co-author review of 21 December 2026 asked for standard measures and a diagnosis of why the gate did not help. Joel John and the co-author agreed on 21 December to do these analyses for the current paper. New signals, countries and probabilistic forecasts are left for a second study with its own freeze.
**Status of everything here: exploratory.** The test period has been seen. Nothing here replaces or changes the confirmatory result (`results-1`, hypothesis not supported). Every output listed below is reported, whatever it shows.

## Rules

- No model is trained. Everything uses saved files: `results/*/months/` (forecasts of every seed), `results/*/daily_mae.csv`, `results/*/gate_signal.csv`, `results/*/validation_mae_by_epoch.csv`, the baseline errors that `run_experiment.py` already computes, and the loaded actual load and stress days.
- Frozen files and `results/` are not changed. New code and outputs go in `followup_analysis/` only.
- The forecast of a configuration is the mean of its ten seeds, as in the confirmatory run.
- Days and groups are those of the confirmatory run: all test days, stress days, cold days, hot days, other days.
- Intervals are 90% intervals from 4,000 bootstrap samples of whole calendar weeks, unless stated otherwise. They are not adjusted for the number of tests, and the report says so.
- France and Italy are reported first. The US (GEFCom2014) stays secondary.
- Settings below are not changed after seeing results. If something cannot be computed as written, the report says so and gives the reason.

## What has already been seen

On 21 December 2026, quick checks were run while reading the co-author review (not saved in the repository). They showed, among other things:
- mean z on stress, cold and hot days;
- holiday shares among high-z days;
- the onset-day differences;
- the constant-gate splits;
- MAPE;
- signed bias;
- Diebold-Mariano values;
- an approximate power.

The definitions below were written afterwards, so they are not blind to those numbers. They follow the review's requests and standard practice, and are not chosen to give a particular answer. All results are recomputed here with these exact definitions.

## 1. Scale-free accuracy

For every model (the five networks, LightGBM, the regression baseline, the weekly repeat and, for France and Italy, the operator's forecast), on all, stress, cold and hot days:

- **MAPE:** mean over days of the mean over hours of |actual - forecast| / actual, in %.
- **nMAE:** MAE divided by the mean actual load of the same days, in %.
- **Skill against the weekly repeat:** 1 - MAE / MAE of the weekly repeat.
- **Peak error:** mean absolute error at the hour with the highest actual load of each day.

The hours scored are those scored in the confirmatory run. The repeated hour of a clock change counts twice, as before.

## 2. Diebold-Mariano tests

For the real gate against each of the three primary controls and the constant gate, on all days and on stress days:

- **Loss:** daily MAE.
- **Statistic:** mean of the daily differences divided by its Newey-West standard error, with lag 7 and Bartlett weights. On stress days the differences are taken in date order, ignoring the gaps between them.
- **Reported:** the statistic and a two-sided p-value from the normal distribution, next to the confirmatory bootstrap bound.

These tests are secondary. They cannot change the frozen verdict.

## 3. Signed bias on stress days

For every network configuration, on all, cold and hot days: the mean of actual - forecast, over all scored hours, with a 90% interval. A positive value means the model forecasts too low.

## 4. Splitting the gate's effect

Using the confirmatory comparison code (`gating.evaluate.compare`, 10,000 week bootstrap samples, one-sided 95% bound), on all days and on stress days:

- **Cost of the gate structure:** constant gate - no gate.
- **Effect of the signal:** real gate - constant gate.

Reported: the mean difference, the change in %, the 90% interval and the one-sided bound.

## 5. Signal diagnostics

The signal window of day D runs from 08:00 on D-8 to 08:00 on D-1, local time.

1. **Level by group:** the mean and median of z on stress, cold, hot and other test days, with 90% intervals for the means.
2. **Detecting difficult days:** the AUC of z for the 10% of test days with the highest MAE of the no-gate network. Computed on all days and, separately, within stress days.
3. **Holidays:** a day counts as having a holiday in its window if a national public holiday (the same `holidays` lists the models use) falls on any date from D-8 to D-1. Reported:
   - the share of all days, and of the 10% of days with the highest z, that have one;
   - mean z with and without one;
   - R² of a regression of z on this indicator, and on the indicator plus month dummies;
   - the MAE of the regression baseline on all days, and without holidays.
4. **Following a baseline failure:** the share of the 10% highest-z days that lie 1 to 7 days after one of the baseline's worst 5% of test days, compared with the same share among all test days.
5. **Onset of stress spells:** a spell is a run of consecutive stress days. Its first day is the onset, and the other days are later days. Reported:
   - the number of onsets and later days, by cold and hot;
   - the mean real-gate minus no-gate difference on each, with a 90% interval for onset minus later;
   - mean z on each.

## 6. Power of the confirmatory design

**Question:** how large a true benefit could the frozen rule have detected?

1. For each of the 12 comparisons, take the observed daily differences, subtract their mean, then add a true effect of -delta x the control's MAE on the days concerned (stress or all).
2. Resample whole calendar weeks 2,000 times. France and Italy use the same draw of calendar weeks, because they share 13 stress weeks.
3. In each resample, compute each comparison's mean and its one-sided 95% bound. The bound uses the bootstrap standard error computed once from the observed data, with the same limits as the rule.
4. Compute delta from 0% to 10% in steps of 0.5%.
5. Report, for each comparison and for the full rule (all 12 pass), the share of resamples that pass, and the smallest delta that gives at least 80%.

The same is done for the six US comparisons, separately.

## 7. Epoch choice

The validation curves of the four configurations used in the epoch choice are already saved. Reported for each configuration:
- its own best epoch and validation MAE;
- its validation MAE at the shared epoch;
- the difference between the two.

The constant gate was not part of the epoch choice and has no saved curve.

## 8. Two values reviewers may question

1. **US R² falling from 0.077 to 0.001 when z is added** (exploratory part B). In the US test period z has a mean of 0.56 and a standard deviation of 2.26, against 0 and 1 in training. The part B regression is refitted with z clipped to [-3, 3], and with z replaced by its rank within each year.
2. **The US baseline is more accurate on stress days than on all days.** Its MAE is compared on:
   - hot stress days against other June-August days;
   - cold stress days against other December-February days.

## 9. Already available, to be reported

- Sensitivity of the stress-day counts to the treatment of missing training days (`reports/stress_threshold_sensitivity.csv`).
- The share of the training and test periods covered by the checks of weather-forecast publication time (`reports/gfs_publication.csv`).

## Figures

1. z by group (stress, cold, hot, other) for each dataset, with intervals.
2. z over the test period, with holidays and stress days marked.
3. Power of each comparison and of the full rule against the true effect.

## Not done here, and why

- **Forecast temperature against observed temperature:** needs new data (for example ERA5).
- **New signals, new countries, a stronger base network, probabilistic forecasts:** second study, with its own frozen protocol. Its test period must be one that nobody has looked at, such as 2026. The French and Italian data for 2024-2025 have already been seen.

## Outputs

- `followup_analysis/results/`: tables as CSV.
- `followup_analysis/figures/`
- `followup_analysis/RESULTS.md`: every output above, labelled exploratory.

In the manuscript these become "Study 2 (exploratory diagnosis)", after the unchanged confirmatory study.
