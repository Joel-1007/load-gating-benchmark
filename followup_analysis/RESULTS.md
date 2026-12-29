# Results of the follow-up analyses (Study 2: diagnosis)

**Status: exploratory.** The analyses follow `PLAN.md` (committed 29 December 2026, before they were run). Rough versions of several numbers had been seen on 21 December. Nothing here changes the confirmatory result: **the hypothesis is not supported** (`results-1`).

**Run:** 29 December 2026, on the Mac. No model was trained. The frozen files are unchanged (`freeze.py --check`).

**How to reproduce:**
- `python followup_analysis/analyses.py FR|IT|GEFCOM` (about 4 minutes; the three datasets ran in parallel)
- `python followup_analysis/power.py`
- `python followup_analysis/combine.py`
- `python followup_analysis/figures.py`
- `python followup_analysis/write_results.py`

## Where this differs from the plan, or needs a note

1. **Regression baseline:** its hourly errors were not saved. They were recomputed with the frozen `gating.baseline` code, which is deterministic least squares. They reproduce the saved daily MAE of every test day to within 1e-9 (checked in the script).
2. **LightGBM:** its hourly forecasts were not saved. MAPE and peak-hour error cannot be computed without retraining, so those cells are empty. Its nMAE and skill come from the saved daily MAE.
3. **"Baseline MAE without holidays"** could mean two things, so both are reported:
   - without days that are holidays;
   - without days whose signal window contains a holiday.
4. **Power:** the bound in each resample is the resampled mean plus 1.645 times the bootstrap standard error of the observed data. This is how the plan specifies it. It approximates, rather than repeats, the protocol's 95th-percentile bound.
5. **The all-days part of the rule is a margin:** it is a non-inferiority margin (the bound must be below +1% of the control's MAE). So on all days a comparison can pass with no true improvement: 31-64% of resamples pass at an improvement of 0. The stress-day part passes 3-6% of the time at 0, as a 5% test should.
6. **Extra row:** Table 5a has an extra row for all days.
7. **Onset days:** these are defined on stress days of either kind. The plan says the publication check has 58 monthly rows, but the file has 57 (2021-04 to 2025-12).

## Main findings

**1. The base network is competitive.**
- France and Italy, all days: nMAE 2.13-2.16% for the no-gate network. LightGBM: 2.70-2.76%. The operators: France 1.93%, Italy 2.22%.
- Stress days: the operators are better than every network (France 1.89% against 2.07%; Italy 1.95% against 2.09%).
- Skill against repeating last week's load: 0.65-0.74.
- So the null result is not explained by a weak base model. The French operator is better throughout, and both operators are better on stress days.

**2. No test favours the gate; several favour the controls.**
- The real gate is worse than no gate in France on all days (DM p = 0.012) and on stress days (p = 0.004), and in Italy on stress days (p = 0.027).
- No comparison gives evidence for the gate. The three negative statistics (France against shuffled on stress days, Italy against shuffled on all days, US against signal-as-input on stress days) all have p > 0.16.

**3. The gate's structure costs accuracy; its signal adds nothing detectable.**
- The constant gate is worse than no gate in France (all days +1.3%, 90% interval 2.5 to 25.7 MW; stress +3.1%, 7.2 to 62.9 MW) and in Italy (all days +1.2%, 1.1 to 15.4 MW).
- Against the constant gate, the signal makes no detectable difference in France. In Italy on stress days it makes forecasts worse (+4.6%, interval 0.5 to 69.3 MW).
- In the US no difference is detectable.

**4. All models over-forecast in France and Italy.**
- France, all days: actual minus forecast is about -310 to -340 MW for every network.
- Italy: about -230 to -250 MW. On hot days the real gate (-573 MW) is further off than no gate (-410 MW), though the intervals overlap.
- US: small positive bias, larger on stress days (+3 to +4).

**5. What the signal measures.**
- **By season:** in France z is high on cold days (1.09) and low on hot days (-0.55). The two cancel, so the mean over stress days (0.06) looks like other days (0.04). In Italy z is near 0 on every kind of day. In the US it is raised on all stress days (0.86) and, less so, on other days (0.50).
- **Hard days:** z picks out the hardest 10% of days only moderately well. AUC: France 0.71, Italy 0.64, US 0.58. Within stress days it is 0.65, 0.74 and 0.47, but those top groups are only 6-13 days.
- **Holidays:**
  - Italy: every one of the 10% highest-z days has a holiday in its window. A holiday indicator alone explains R² = 0.58 of z.
  - France: 58% of the highest-z days, R² = 0.20. Month dummies alone explain 0.49, so in France z mostly follows the season.
  - US: 47% of the highest-z days, R² = 0.01.
  - Leaving out holiday days lowers the baseline's MAE from 1,930 to 1,828 MW (France) and from 1,740 to 1,556 MW (Italy).
- **An echo of past failures:**
  - Of the highest-z days, 86% (France), 95% (Italy) and 75% (US) fall 1-7 days after one of the baseline's worst 5% of days. Among all days the share is 22%, 18% and 25%.
  - The signal mostly repeats recent large baseline errors. Many of those are holidays: 10 and 17 of the 37 worst days in France and Italy.
- **Onset of stress spells:** no clear difference between first and later days. France, onset minus later: +20.9 MW (interval -34.6 to 79.8). Italy: -19.8 MW (-109.9 to 82.5). The intervals are wide.

**6. The design could detect only large effects.**
- The full rule (all 12 France/Italy comparisons pass) has almost no power up to a true improvement of 2% (≤ 0.2%). At 5% the power is 15%. It reaches 80% only at about 9.5%.
- A single stress-day comparison needs 3.5-8.5%.
- US: the full rule reaches 80% at about 6%.
- So the result rules out large benefits. It cannot exclude improvements of a few per cent.

**7. Epochs:** each configuration's own best epoch would change its validation MAE by at most 14 MW (France, signal as input, 1.1%). The shared epoch does not explain the result.

**8. The two US values reviewers may question.**
- **The R² drop** comes from one outlier. In the test period z reaches 21.6, on 30 August 2011, after the load collapse at the end of August. Clipping z to [-3, 3], or using its rank, gives R² = 0.061 instead of 0.001, still below the 0.077 without z.
- **Stress days are not harder for the US baseline**, even within a season. Hot stress days: 10.1, against 12.7 on other June-August days. Cold stress days: 9.7, against 10.6 on other December-February days. The no-gate network, by contrast, is less accurate on cold stress days (9.3) than on other winter days (7.6).

**9. Two checks reported as they stand.**
- The weather-forecast publication check covers 21 of 84 training months (from April 2021), and all validation and test months. Every month is ok, with a delay of 3.7-4.1 h.
- Stress-day counts change by at most 2 under the sensitivity cases.

## Figures

- `figures/z_by_group`: mean z by group, per dataset.
- `figures/z_timeline`: z over the test period, with holiday windows and stress days.
- `figures/power`: power of the full rule and of single stress-day comparisons.

## What this means, and does not mean

- The gate failed here for reasons these data show:
  - its structure costs accuracy;
  - the signal mostly echoes recent baseline failures and holidays, and in France the season;
  - the design could detect only large effects.
- None of this shows that gating cannot work in general, or that a different signal would work. Both are questions for the second study, with its own freeze and data nobody has seen.

## Tables

All values are exploratory. Intervals are 90% week-bootstrap intervals, unadjusted for the number of tests. Units: MW for France and Italy, the GEFCom2014 units for the US.

### 1. Scale-free accuracy (all models)

LightGBM: MAPE and peak-hour error are empty because only its daily MAE was saved; recovering its hourly forecasts would need retraining.

| dataset | model | days | n | mae | nmae_pct | skill_vs_weekly_repeat | mape_pct | peak_hour_mae |
|---|---|---|---|---|---|---|---|---|
| FR | real | all | 727 | 1,068.978 | 2.171 | 0.687 | 2.107 | 1,266.380 |
| FR | real | stress | 85 | 1,128.541 | 2.146 | 0.760 | 2.062 | 1,278.560 |
| FR | real | cold | 32 | 1,677.517 | 2.459 | 0.824 | 2.466 | 1,694.612 |
| FR | real | hot | 53 | 797.084 | 1.848 | 0.550 | 1.818 | 1,027.359 |
| FR | ungated | all | 727 | 1,049.893 | 2.132 | 0.692 | 2.070 | 1,244.543 |
| FR | ungated | stress | 85 | 1,089.143 | 2.071 | 0.768 | 1.995 | 1,225.679 |
| FR | ungated | cold | 32 | 1,608.934 | 2.358 | 0.832 | 2.368 | 1,600.533 |
| FR | ungated | hot | 53 | 775.307 | 1.798 | 0.562 | 1.770 | 999.353 |
| FR | shuffled | all | 727 | 1,065.739 | 2.164 | 0.688 | 2.103 | 1,262.854 |
| FR | shuffled | stress | 85 | 1,131.010 | 2.151 | 0.759 | 2.063 | 1,302.443 |
| FR | shuffled | cold | 32 | 1,685.176 | 2.470 | 0.824 | 2.475 | 1,741.698 |
| FR | shuffled | hot | 53 | 796.419 | 1.846 | 0.550 | 1.814 | 1,037.232 |
| FR | signal_input | all | 727 | 1,054.675 | 2.142 | 0.691 | 2.077 | 1,246.680 |
| FR | signal_input | stress | 85 | 1,076.707 | 2.048 | 0.771 | 1.975 | 1,189.765 |
| FR | signal_input | cold | 32 | 1,589.689 | 2.330 | 0.834 | 2.347 | 1,535.845 |
| FR | signal_input | hot | 53 | 766.982 | 1.778 | 0.567 | 1.750 | 980.812 |
| FR | constant | all | 727 | 1,064.003 | 2.161 | 0.688 | 2.098 | 1,266.587 |
| FR | constant | stress | 85 | 1,122.763 | 2.135 | 0.761 | 2.044 | 1,284.354 |
| FR | constant | cold | 32 | 1,685.436 | 2.471 | 0.824 | 2.478 | 1,687.037 |
| FR | constant | hot | 53 | 783.036 | 1.815 | 0.558 | 1.782 | 1,041.224 |
| FR | seasonal_naive | all | 727 | 3,412.170 | 6.929 | 0.000 | 6.520 | 3,604.008 |
| FR | seasonal_naive | stress | 85 | 4,701.800 | 8.943 | 0.000 | 7.684 | 5,164.162 |
| FR | seasonal_naive | cold | 32 | 9,557.872 | 14.010 | 0.000 | 13.827 | 10,094.280 |
| FR | seasonal_naive | hot | 53 | 1,769.832 | 4.103 | 0.000 | 3.975 | 2,187.486 |
| FR | regression_baseline | all | 727 | 1,930.440 | 3.920 | 0.434 | 3.919 | 1,945.086 |
| FR | regression_baseline | stress | 85 | 2,369.598 | 4.507 | 0.496 | 4.606 | 2,188.142 |
| FR | regression_baseline | cold | 32 | 3,174.395 | 4.653 | 0.668 | 4.769 | 3,232.082 |
| FR | regression_baseline | hot | 53 | 1,883.682 | 4.367 | -0.064 | 4.508 | 1,557.839 |
| FR | lightgbm | all | 727 | 1,331.050 | 2.703 | 0.610 |  |  |
| FR | lightgbm | stress | 85 | 1,447.382 | 2.753 | 0.692 |  |  |
| FR | lightgbm | cold | 32 | 2,488.005 | 3.647 | 0.740 |  |  |
| FR | lightgbm | hot | 53 | 819.082 | 1.899 | 0.537 |  |  |
| FR | operator_forecast | all | 727 | 949.704 | 1.929 | 0.722 | 1.912 | 1,006.303 |
| FR | operator_forecast | stress | 85 | 993.043 | 1.889 | 0.789 | 1.833 | 1,111.649 |
| FR | operator_forecast | cold | 32 | 1,408.688 | 2.065 | 0.853 | 2.039 | 1,571.891 |
| FR | operator_forecast | hot | 53 | 742.087 | 1.720 | 0.581 | 1.709 | 833.767 |
| GEFCOM | real | all | 730 | 7.242 | 4.689 | 0.733 | 5.385 | 8.899 |
| GEFCOM | real | stress | 128 | 8.756 | 4.148 | 0.753 | 4.205 | 9.480 |
| GEFCOM | real | cold | 64 | 9.458 | 4.493 | 0.775 | 4.511 | 7.769 |
| GEFCOM | real | hot | 64 | 8.054 | 3.804 | 0.721 | 3.899 | 11.190 |
| GEFCOM | ungated | all | 730 | 7.149 | 4.629 | 0.736 | 5.334 | 8.838 |
| GEFCOM | ungated | stress | 128 | 8.619 | 4.083 | 0.757 | 4.125 | 9.408 |
| GEFCOM | ungated | cold | 64 | 9.316 | 4.426 | 0.778 | 4.419 | 8.036 |
| GEFCOM | ungated | hot | 64 | 7.922 | 3.741 | 0.726 | 3.831 | 10.779 |
| GEFCOM | shuffled | all | 730 | 7.153 | 4.632 | 0.736 | 5.332 | 8.885 |
| GEFCOM | shuffled | stress | 128 | 8.590 | 4.069 | 0.758 | 4.112 | 9.433 |
| GEFCOM | shuffled | cold | 64 | 9.087 | 4.317 | 0.784 | 4.321 | 7.769 |
| GEFCOM | shuffled | hot | 64 | 8.094 | 3.823 | 0.720 | 3.904 | 11.096 |
| GEFCOM | signal_input | all | 730 | 7.218 | 4.674 | 0.734 | 5.379 | 8.874 |
| GEFCOM | signal_input | stress | 128 | 8.814 | 4.175 | 0.751 | 4.233 | 9.540 |
| GEFCOM | signal_input | cold | 64 | 9.400 | 4.466 | 0.776 | 4.500 | 7.726 |
| GEFCOM | signal_input | hot | 64 | 8.229 | 3.886 | 0.715 | 3.966 | 11.354 |
| GEFCOM | constant | all | 730 | 7.181 | 4.650 | 0.735 | 5.345 | 8.917 |
| GEFCOM | constant | stress | 128 | 8.691 | 4.116 | 0.755 | 4.146 | 9.691 |
| GEFCOM | constant | cold | 64 | 9.286 | 4.411 | 0.779 | 4.387 | 8.184 |
| GEFCOM | constant | hot | 64 | 8.095 | 3.823 | 0.720 | 3.904 | 11.197 |
| GEFCOM | seasonal_naive | all | 730 | 27.122 | 17.563 | 0.000 | 18.794 | 33.632 |
| GEFCOM | seasonal_naive | stress | 128 | 35.448 | 16.791 | 0.000 | 16.817 | 44.219 |
| GEFCOM | seasonal_naive | cold | 64 | 41.988 | 19.947 | 0.000 | 19.987 | 50.480 |
| GEFCOM | seasonal_naive | hot | 64 | 28.908 | 13.653 | 0.000 | 13.647 | 37.958 |
| GEFCOM | regression_baseline | all | 730 | 10.942 | 7.086 | 0.597 | 8.682 | 11.711 |
| GEFCOM | regression_baseline | stress | 128 | 9.896 | 4.687 | 0.721 | 4.864 | 11.369 |
| GEFCOM | regression_baseline | cold | 64 | 9.704 | 4.610 | 0.769 | 4.722 | 9.946 |
| GEFCOM | regression_baseline | hot | 64 | 10.088 | 4.764 | 0.651 | 5.006 | 12.793 |
| GEFCOM | lightgbm | all | 730 | 7.834 | 5.073 | 0.711 |  |  |
| GEFCOM | lightgbm | stress | 128 | 10.118 | 4.793 | 0.715 |  |  |
| GEFCOM | lightgbm | cold | 64 | 10.752 | 5.108 | 0.744 |  |  |
| GEFCOM | lightgbm | hot | 64 | 9.484 | 4.479 | 0.672 |  |  |
| IT | real | all | 730 | 693.135 | 2.186 | 0.652 | 2.180 | 757.790 |
| IT | real | stress | 56 | 776.166 | 2.217 | 0.706 | 2.253 | 790.620 |
| IT | real | cold | 11 | 452.508 | 1.364 | 0.834 | 1.398 | 359.865 |
| IT | real | hot | 45 | 855.282 | 2.413 | 0.674 | 2.462 | 895.915 |
| IT | ungated | all | 730 | 684.548 | 2.159 | 0.656 | 2.157 | 754.265 |
| IT | ungated | stress | 56 | 730.273 | 2.086 | 0.724 | 2.131 | 770.493 |
| IT | ungated | cold | 11 | 431.899 | 1.301 | 0.842 | 1.329 | 351.139 |
| IT | ungated | hot | 45 | 803.209 | 2.266 | 0.694 | 2.327 | 873.002 |
| IT | shuffled | all | 730 | 699.171 | 2.205 | 0.649 | 2.201 | 770.388 |
| IT | shuffled | stress | 56 | 758.756 | 2.168 | 0.713 | 2.218 | 797.197 |
| IT | shuffled | cold | 11 | 475.615 | 1.433 | 0.826 | 1.446 | 383.501 |
| IT | shuffled | hot | 45 | 827.968 | 2.336 | 0.684 | 2.407 | 898.323 |
| IT | signal_input | all | 730 | 686.003 | 2.164 | 0.656 | 2.161 | 747.683 |
| IT | signal_input | stress | 56 | 769.460 | 2.198 | 0.709 | 2.249 | 817.208 |
| IT | signal_input | cold | 11 | 473.842 | 1.428 | 0.827 | 1.444 | 376.077 |
| IT | signal_input | hot | 45 | 841.722 | 2.375 | 0.679 | 2.446 | 925.040 |
| IT | constant | all | 730 | 692.676 | 2.185 | 0.652 | 2.181 | 756.227 |
| IT | constant | stress | 56 | 741.893 | 2.119 | 0.719 | 2.170 | 775.943 |
| IT | constant | cold | 11 | 469.333 | 1.414 | 0.828 | 1.434 | 375.418 |
| IT | constant | hot | 45 | 808.519 | 2.281 | 0.692 | 2.350 | 873.849 |
| IT | seasonal_naive | all | 730 | 1,991.722 | 6.282 | 0.000 | 6.355 | 2,290.447 |
| IT | seasonal_naive | stress | 56 | 2,644.480 | 7.555 | 0.000 | 7.596 | 3,159.812 |
| IT | seasonal_naive | cold | 11 | 2,733.659 | 8.237 | 0.000 | 8.034 | 3,717.068 |
| IT | seasonal_naive | hot | 45 | 2,622.681 | 7.399 | 0.000 | 7.489 | 3,023.594 |
| IT | regression_baseline | all | 730 | 1,740.150 | 5.489 | 0.126 | 5.790 | 1,867.153 |
| IT | regression_baseline | stress | 56 | 2,175.045 | 6.214 | 0.178 | 6.499 | 2,010.899 |
| IT | regression_baseline | cold | 11 | 1,134.039 | 3.417 | 0.585 | 3.480 | 1,341.793 |
| IT | regression_baseline | hot | 45 | 2,429.514 | 6.854 | 0.074 | 7.238 | 2,174.458 |
| IT | lightgbm | all | 730 | 874.809 | 2.759 | 0.561 |  |  |
| IT | lightgbm | stress | 56 | 881.139 | 2.517 | 0.667 |  |  |
| IT | lightgbm | cold | 11 | 818.049 | 2.465 | 0.701 |  |  |
| IT | lightgbm | hot | 45 | 896.562 | 2.529 | 0.658 |  |  |
| IT | operator_forecast | all | 730 | 703.681 | 2.220 | 0.647 | 2.237 | 751.621 |
| IT | operator_forecast | stress | 56 | 682.323 | 1.949 | 0.742 | 1.997 | 861.812 |
| IT | operator_forecast | cold | 11 | 512.606 | 1.545 | 0.812 | 1.550 | 608.364 |
| IT | operator_forecast | hot | 45 | 723.810 | 2.042 | 0.724 | 2.106 | 923.767 |

### 2. Diebold-Mariano tests (real gate minus control, daily MAE, Newey-West lag 7)

| dataset | control | days | n | mean_d | nw_se | dm_stat | p_two_sided | protocol_upper95 | protocol_passed |
|---|---|---|---|---|---|---|---|---|---|
| FR | ungated | all | 727 | 19.085 | 7.553 | 2.527 | 0.012 | 31.407 | False |
| FR | ungated | stress | 85 | 39.398 | 13.781 | 2.859 | 0.004 | 66.672 | False |
| FR | shuffled | all | 727 | 3.238 | 5.089 | 0.636 | 0.525 | 12.094 | False |
| FR | shuffled | stress | 85 | -2.468 | 16.322 | -0.151 | 0.880 | 22.406 | False |
| FR | signal_input | all | 727 | 14.303 | 8.695 | 1.645 | 0.100 | 29.313 | False |
| FR | signal_input | stress | 85 | 51.834 | 30.825 | 1.682 | 0.093 | 108.598 | False |
| FR | constant | all | 727 | 4.974 | 4.782 | 1.040 | 0.298 |  | nan |
| FR | constant | stress | 85 | 5.778 | 11.726 | 0.493 | 0.622 |  | nan |
| GEFCOM | ungated | all | 730 | 0.093 | 0.051 | 1.834 | 0.067 | 0.172 | False |
| GEFCOM | ungated | stress | 128 | 0.138 | 0.153 | 0.902 | 0.367 | 0.391 | False |
| GEFCOM | shuffled | all | 730 | 0.088 | 0.045 | 1.957 | 0.050 | 0.165 | False |
| GEFCOM | shuffled | stress | 128 | 0.166 | 0.166 | 1.001 | 0.317 | 0.457 | False |
| GEFCOM | signal_input | all | 730 | 0.024 | 0.053 | 0.453 | 0.651 | 0.109 | False |
| GEFCOM | signal_input | stress | 128 | -0.058 | 0.168 | -0.344 | 0.731 | 0.211 | False |
| GEFCOM | constant | all | 730 | 0.060 | 0.047 | 1.298 | 0.194 |  | nan |
| GEFCOM | constant | stress | 128 | 0.066 | 0.144 | 0.457 | 0.648 |  | nan |
| IT | ungated | all | 730 | 8.586 | 5.001 | 1.717 | 0.086 | 17.711 | False |
| IT | ungated | stress | 56 | 45.893 | 20.807 | 2.206 | 0.027 | 84.298 | False |
| IT | shuffled | all | 730 | -6.036 | 4.367 | -1.382 | 0.167 | 1.818 | True |
| IT | shuffled | stress | 56 | 17.410 | 21.186 | 0.822 | 0.411 | 54.687 | False |
| IT | signal_input | all | 730 | 7.131 | 4.555 | 1.566 | 0.117 | 14.744 | False |
| IT | signal_input | stress | 56 | 6.707 | 18.888 | 0.355 | 0.723 | 39.500 | False |
| IT | constant | all | 730 | 0.459 | 4.403 | 0.104 | 0.917 |  | nan |
| IT | constant | stress | 56 | 34.273 | 19.751 | 1.735 | 0.083 |  | nan |

### 3. Signed bias: mean of actual minus forecast (negative = forecast too high)

| dataset | config | days | n | bias | lo90 | hi90 |
|---|---|---|---|---|---|---|
| FR | real | all | 727 | -338.726 | -461.421 | -215.273 |
| FR | real | cold | 32 | -352.479 | -1,229.429 | 419.949 |
| FR | real | hot | 53 | -182.010 | -396.244 | 24.800 |
| FR | ungated | all | 727 | -308.453 | -430.733 | -185.531 |
| FR | ungated | cold | 32 | -420.121 | -1,224.105 | 299.213 |
| FR | ungated | hot | 53 | -149.313 | -343.221 | 34.672 |
| FR | shuffled | all | 727 | -340.041 | -458.863 | -220.687 |
| FR | shuffled | cold | 32 | -280.617 | -1,158.115 | 485.341 |
| FR | shuffled | hot | 53 | -176.626 | -397.932 | 32.594 |
| FR | signal_input | all | 727 | -325.821 | -450.730 | -197.901 |
| FR | signal_input | cold | 32 | -461.785 | -1,307.334 | 303.738 |
| FR | signal_input | hot | 53 | -116.009 | -320.729 | 66.688 |
| FR | constant | all | 727 | -330.712 | -451.652 | -209.154 |
| FR | constant | cold | 32 | -285.744 | -1,177.711 | 499.442 |
| FR | constant | hot | 53 | -174.601 | -387.933 | 21.686 |
| GEFCOM | real | all | 730 | 0.595 | -0.259 | 1.387 |
| GEFCOM | real | cold | 64 | 3.723 | 1.107 | 6.664 |
| GEFCOM | real | hot | 64 | 2.695 | 0.468 | 4.750 |
| GEFCOM | ungated | all | 730 | 0.836 | -0.025 | 1.640 |
| GEFCOM | ungated | cold | 64 | 3.833 | 1.185 | 6.780 |
| GEFCOM | ungated | hot | 64 | 3.543 | 1.618 | 5.280 |
| GEFCOM | shuffled | all | 730 | 0.713 | -0.142 | 1.508 |
| GEFCOM | shuffled | cold | 64 | 3.273 | 0.832 | 6.075 |
| GEFCOM | shuffled | hot | 64 | 3.702 | 1.684 | 5.562 |
| GEFCOM | signal_input | all | 730 | 0.493 | -0.359 | 1.276 |
| GEFCOM | signal_input | cold | 64 | 2.955 | 0.465 | 5.828 |
| GEFCOM | signal_input | hot | 64 | 3.212 | 0.883 | 5.424 |
| GEFCOM | constant | all | 730 | 0.917 | 0.044 | 1.723 |
| GEFCOM | constant | cold | 64 | 4.177 | 1.638 | 7.085 |
| GEFCOM | constant | hot | 64 | 3.746 | 1.799 | 5.528 |
| IT | real | all | 730 | -253.060 | -320.775 | -187.250 |
| IT | real | cold | 11 | -13.078 | -128.062 | 208.184 |
| IT | real | hot | 45 | -573.394 | -836.988 | -317.815 |
| IT | ungated | all | 730 | -232.141 | -298.788 | -166.836 |
| IT | ungated | cold | 11 | 11.037 | -116.938 | 239.936 |
| IT | ungated | hot | 45 | -409.758 | -695.622 | -125.158 |
| IT | shuffled | all | 730 | -242.500 | -311.345 | -175.638 |
| IT | shuffled | cold | 11 | -78.941 | -218.404 | 180.119 |
| IT | shuffled | hot | 45 | -400.175 | -691.174 | -107.257 |
| IT | signal_input | all | 730 | -240.219 | -307.380 | -175.442 |
| IT | signal_input | cold | 11 | -27.704 | -166.072 | 226.457 |
| IT | signal_input | hot | 45 | -531.546 | -826.760 | -244.072 |
| IT | constant | all | 730 | -244.698 | -311.221 | -180.484 |
| IT | constant | cold | 11 | -52.020 | -185.345 | 189.561 |
| IT | constant | hot | 45 | -404.248 | -681.421 | -123.295 |

### 4. Gate structure and signal

| dataset | split | days | n | mean_d | change_pct | lo90 | hi90 | upper95 |
|---|---|---|---|---|---|---|---|---|
| FR | structure: constant - ungated | all | 727 | 14.110 | 1.344 | 2.474 | 25.677 | 25.677 |
| FR | structure: constant - ungated | stress | 85 | 33.620 | 3.087 | 7.230 | 62.909 | 62.909 |
| FR | signal: real - constant | all | 727 | 4.974 | 0.468 | -2.733 | 13.134 | 13.134 |
| FR | signal: real - constant | stress | 85 | 5.778 | 0.515 | -13.928 | 22.573 | 22.573 |
| GEFCOM | structure: constant - ungated | all | 730 | 0.032 | 0.451 | -0.021 | 0.084 | 0.084 |
| GEFCOM | structure: constant - ungated | stress | 128 | 0.072 | 0.831 | -0.088 | 0.228 | 0.228 |
| GEFCOM | signal: real - constant | all | 730 | 0.060 | 0.842 | -0.011 | 0.132 | 0.132 |
| GEFCOM | signal: real - constant | stress | 128 | 0.066 | 0.759 | -0.184 | 0.336 | 0.336 |
| IT | structure: constant - ungated | all | 730 | 8.128 | 1.187 | 1.131 | 15.412 | 15.412 |
| IT | structure: constant - ungated | stress | 56 | 11.620 | 1.591 | -4.128 | 26.636 | 26.636 |
| IT | signal: real - constant | all | 730 | 0.459 | 0.066 | -7.436 | 8.761 | 8.761 |
| IT | signal: real - constant | stress | 56 | 34.273 | 4.620 | 0.495 | 69.336 | 69.336 |

### 5a. Signal z by group of test days

| dataset | group | n | mean_z | median_z | lo90 | hi90 |
|---|---|---|---|---|---|---|
| FR | stress | 85 | 0.064 | -0.107 | -0.258 | 0.395 |
| FR | cold | 32 | 1.087 | 0.937 | 0.836 | 1.428 |
| FR | hot | 53 | -0.553 | -0.675 | -0.758 | -0.349 |
| FR | other | 642 | 0.044 | -0.090 | -0.090 | 0.183 |
| FR | all | 727 | 0.047 | -0.092 | -0.082 | 0.188 |
| GEFCOM | stress | 128 | 0.855 | 0.714 | 0.628 | 1.096 |
| GEFCOM | cold | 64 | 0.869 | 0.717 | 0.559 | 1.218 |
| GEFCOM | hot | 64 | 0.841 | 0.710 | 0.517 | 1.186 |
| GEFCOM | other | 602 | 0.495 | 0.104 | 0.150 | 0.956 |
| GEFCOM | all | 730 | 0.558 | 0.221 | 0.262 | 0.948 |
| IT | stress | 56 | -0.049 | -0.184 | -0.278 | 0.160 |
| IT | cold | 11 | -0.141 | -0.447 | -0.411 | 0.014 |
| IT | hot | 45 | -0.026 | -0.075 | -0.304 | 0.222 |
| IT | other | 674 | -0.033 | -0.411 | -0.165 | 0.111 |
| IT | all | 730 | -0.035 | -0.403 | -0.165 | 0.104 |

### 5b. AUC of z for the 10% of days with the highest no-gate MAE

| dataset | days | n | n_top | auc |
|---|---|---|---|---|
| FR | all | 727 | 73 | 0.707 |
| FR | stress | 85 | 9 | 0.649 |
| GEFCOM | all | 730 | 73 | 0.575 |
| GEFCOM | stress | 128 | 13 | 0.465 |
| IT | all | 730 | 73 | 0.636 |
| IT | stress | 56 | 6 | 0.740 |

### 5c. Holidays in the signal window (dates D-8 to D-1)

| measure | 0 | 1 | 2 |
|---|---|---|---|
| dataset | FR | GEFCOM | IT |
| days_with_holiday_in_window_pct | 22.696011004126547 | 21.91780821917808 | 20.410958904109588 |
| top_decile_z_with_holiday_in_window_pct | 57.534246575342465 | 46.57534246575342 | 100.0 |
| mean_z_with | 0.8016778942485064 | 0.88338363962035 | 1.3687891278309905 |
| mean_z_without | -0.1748923773760773 | 0.46683055277839464 | -0.3944024474686186 |
| r2_holiday | 0.19634520986645987 | 0.005802511297908319 | 0.5766423266789387 |
| r2_holiday_and_month | 0.6608125190801685 | 0.1594106973902648 | 0.6764176867967673 |
| r2_month_only | 0.4895328778102227 | 0.15468400430324858 | 0.28567315809501637 |
| baseline_mae_all | 1930.4400084349263 | 10.942140774179443 | 1740.1497806755208 |
| baseline_mae_without_holiday_days | 1827.8946592072202 | 10.878340152364686 | 1555.9744454717445 |
| baseline_mae_without_holiday_in_window | 1952.6243600227606 | 11.058475934775691 | 1529.5704581400855 |
| n_holiday_days | 22 | 24 | 26 |

### 5d. High z after a baseline failure (1-7 days after one of the baseline's worst 5% of days)

| dataset | n_worst_baseline_days | worst_days_that_are_holidays | share_top_decile_z_after_pct | share_all_days_after_pct |
|---|---|---|---|---|
| FR | 37 | 10 | 86.301 | 22.421 |
| GEFCOM | 37 | 2 | 75.342 | 25.205 |
| IT | 37 | 17 | 94.521 | 18.356 |

### 5e. Onset of stress spells (d = real gate minus no gate)

| dataset | group | n_onset | n_later | d_onset | d_later | onset_minus_later | lo90 | hi90 | z_onset | z_later |
|---|---|---|---|---|---|---|---|---|---|---|
| FR | stress | 31 | 54 | 52.659 | 31.786 | 20.873 | -34.617 | 79.800 | 0.138 | 0.022 |
| FR | cold | 12 | 20 | 126.207 | 34.007 | 92.200 | -27.708 | 222.990 | 1.252 | 0.987 |
| FR | hot | 19 | 34 | 6.208 | 30.479 | -24.271 | -67.594 | 14.990 | -0.566 | -0.546 |
| GEFCOM | stress | 40 | 88 | -0.016 | 0.208 | -0.224 | -0.908 | 0.472 | 1.102 | 0.743 |
| GEFCOM | cold | 19 | 45 | 0.361 | 0.050 | 0.310 | -0.784 | 1.412 | 1.054 | 0.790 |
| GEFCOM | hot | 21 | 43 | -0.357 | 0.372 | -0.729 | -1.468 | 0.047 | 1.146 | 0.693 |
| IT | stress | 15 | 41 | 31.390 | 51.199 | -19.809 | -109.852 | 82.492 | -0.139 | -0.016 |
| IT | cold | 5 | 6 | 31.672 | 11.391 | 20.281 | -9.411 | 53.983 | 0.080 | -0.324 |
| IT | hot | 10 | 35 | 31.249 | 58.023 | -26.774 | -151.658 | 112.394 | -0.248 | 0.037 |

### 6. Power of the frozen rule

Smallest true improvement (% of the control's MAE) giving at least 80% power:

| group | dataset | control | days | smallest_delta_pct_for_80pct_power |
|---|---|---|---|---|
| FR and IT (primary) | FR | shuffled | all | 0.5 |
| FR and IT (primary) | FR | shuffled | stress | 4.0 |
| FR and IT (primary) | FR | signal_input | all | 1.5 |
| FR and IT (primary) | FR | signal_input | stress | 8.0 |
| FR and IT (primary) | FR | ungated | all | 1.0 |
| FR and IT (primary) | FR | ungated | stress | 3.5 |
| FR and IT (primary) | IT | shuffled | all | 1.0 |
| FR and IT (primary) | IT | shuffled | stress | 7.5 |
| FR and IT (primary) | IT | signal_input | all | 1.0 |
| FR and IT (primary) | IT | signal_input | stress | 7.0 |
| FR and IT (primary) | IT | ungated | all | 1.0 |
| FR and IT (primary) | IT | ungated | stress | 8.5 |
| US (secondary) | GEFCOM | shuffled | all | 1.0 |
| US (secondary) | GEFCOM | shuffled | stress | 5.0 |
| US (secondary) | GEFCOM | signal_input | all | 1.0 |
| US (secondary) | GEFCOM | signal_input | stress | 5.0 |
| US (secondary) | GEFCOM | ungated | all | 1.0 |
| US (secondary) | GEFCOM | ungated | stress | 4.5 |
| FR and IT (primary) | rule | all | all | 9.5 |
| US (secondary) | rule | all | all | 6.0 |

Power of the full rule:

| group | delta_pct | power_all_pass | comparisons | weeks |
|---|---|---|---|---|
| FR and IT (primary) | 0.000 | 0.000 | 12 | 105 |
| FR and IT (primary) | 1.000 | 0.000 | 12 | 105 |
| FR and IT (primary) | 2.000 | 0.001 | 12 | 105 |
| FR and IT (primary) | 3.000 | 0.012 | 12 | 105 |
| FR and IT (primary) | 4.000 | 0.057 | 12 | 105 |
| FR and IT (primary) | 5.000 | 0.149 | 12 | 105 |
| FR and IT (primary) | 6.000 | 0.295 | 12 | 105 |
| FR and IT (primary) | 7.000 | 0.463 | 12 | 105 |
| FR and IT (primary) | 8.000 | 0.621 | 12 | 105 |
| FR and IT (primary) | 9.000 | 0.760 | 12 | 105 |
| FR and IT (primary) | 10.000 | 0.852 | 12 | 105 |
| US (secondary) | 0.000 | 0.004 | 6 | 105 |
| US (secondary) | 1.000 | 0.018 | 6 | 105 |
| US (secondary) | 2.000 | 0.069 | 6 | 105 |
| US (secondary) | 3.000 | 0.220 | 6 | 105 |
| US (secondary) | 4.000 | 0.454 | 6 | 105 |
| US (secondary) | 5.000 | 0.697 | 6 | 105 |
| US (secondary) | 6.000 | 0.860 | 6 | 105 |
| US (secondary) | 7.000 | 0.951 | 6 | 105 |
| US (secondary) | 8.000 | 0.984 | 6 | 105 |
| US (secondary) | 9.000 | 0.998 | 6 | 105 |
| US (secondary) | 10.000 | 1.000 | 6 | 105 |

Per comparison and per step: `results/6_power_by_comparison.csv`.

### 7. Epochs (validation MAE)

| dataset | config | shared_epoch | own_best_epoch | own_best_mae | mae_at_shared | difference |
|---|---|---|---|---|---|---|
| FR | real | 160 | 160 | 1,285.244 | 1,285.244 | 0.000 |
| FR | ungated | 160 | 160 | 1,297.493 | 1,297.493 | 0.000 |
| FR | shuffled | 160 | 144 | 1,295.813 | 1,298.080 | 2.268 |
| FR | signal_input | 160 | 111 | 1,294.965 | 1,309.369 | 14.405 |
| GEFCOM | real | 185 | 161 | 7.169 | 7.199 | 0.030 |
| GEFCOM | ungated | 185 | 185 | 7.291 | 7.291 | 0.000 |
| GEFCOM | shuffled | 185 | 161 | 7.317 | 7.351 | 0.034 |
| GEFCOM | signal_input | 185 | 185 | 7.180 | 7.180 | 0.000 |
| IT | real | 193 | 193 | 618.698 | 618.698 | 0.000 |
| IT | ungated | 193 | 162 | 620.791 | 626.977 | 6.187 |
| IT | shuffled | 193 | 193 | 624.993 | 624.993 | 0.000 |
| IT | signal_input | 193 | 196 | 630.572 | 636.042 | 5.470 |

### 8a. US: R² on the second test year, with z in different forms

| dataset | version | r2_year2 | mean | sd | min | max |
|---|---|---|---|---|---|---|
| GEFCOM | without z | 0.077 |  |  |  |  |
| GEFCOM | z as used | 0.001 |  |  |  |  |
| GEFCOM | z clipped to [-3, 3] | 0.061 |  |  |  |  |
| GEFCOM | z rank within year | 0.061 |  |  |  |  |
| GEFCOM | z in test period |  | 0.558 | 2.264 | -2.514 | 21.552 |

### 8b. US: MAE on stress days and on other days of the same season

| dataset | days | n | baseline_mae | ungated_mae |
|---|---|---|---|---|
| GEFCOM | hot stress | 64 | 10.088 | 7.922 |
| GEFCOM | other Jun-Aug | 126 | 12.725 | 9.704 |
| GEFCOM | cold stress | 64 | 9.704 | 9.316 |
| GEFCOM | other Dec-Feb | 117 | 10.621 | 7.598 |
| GEFCOM | all | 730 | 10.942 | 7.149 |

### 9. Weather-forecast publication check and stress-threshold sensitivity

| item | period | months | months_checked | all_ok | delay_h_min | delay_h_max |
|---|---|---|---|---|---|---|
| weather publication check | training | 84 | 21 | True | 3.703 | 4.074 |
| weather publication check | validation | 12 | 12 | True | 3.703 | 4.074 |
| weather publication check | test | 24 | 24 | True | 3.703 | 4.074 |

| country | case | type | train_days | cold_threshold_c | hot_threshold_c | test_days | cold | hot | stress_days |
|---|---|---|---|---|---|---|---|---|---|
| FR | primary | primary | 2523 | 1.408 | 28.819 | 730 | 32 | 53 | 85 |
| FR | without recovered 2022-12-02 | sensitivity | 2522 | 1.408 | 28.820 | 730 | 32 | 53 | 85 |
| FR | bound: 3 missing training days extremely cold | sensitivity | 2526 | 1.381 | 28.817 | 730 | 30 | 53 | 83 |
| FR | bound: 3 missing training days extremely hot | sensitivity | 2526 | 1.409 | 28.936 | 730 | 32 | 52 | 84 |
| IT | primary | primary | 2523 | 4.209 | 32.133 | 730 | 11 | 45 | 56 |
| IT | without recovered 2022-12-02 | sensitivity | 2522 | 4.209 | 32.133 | 730 | 11 | 45 | 56 |
| IT | bound: 3 missing training days extremely cold | sensitivity | 2526 | 4.149 | 32.132 | 730 | 10 | 46 | 56 |
| IT | bound: 3 missing training days extremely hot | sensitivity | 2526 | 4.209 | 32.169 | 730 | 11 | 44 | 55 |
