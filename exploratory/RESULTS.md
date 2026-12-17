# Exploratory results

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

| Data | Error of | Days | n | Pearson | Spearman |
|---|---|---|---|---|---|
| France | no-gate network | all | 727 | 0.34 [0.27, 0.42] | 0.42 [0.34, 0.48] |
| France | no-gate network | stress | 85 | 0.45 [0.29, 0.59] | 0.53 [0.30, 0.64] |
| France | no-gate network | other | 642 | 0.33 [0.25, 0.41] | 0.39 [0.31, 0.47] |
| France | no-gate network | all, no extremes | 711 | 0.38 [0.30, 0.46] | 0.41 [0.33, 0.48] |
| France | regression baseline | all | 727 | 0.33 [0.24, 0.41] | 0.38 [0.28, 0.47] |
| France | regression baseline | stress | 85 | 0.23 [0.07, 0.40] | 0.26 [0.04, 0.45] |
| France | regression baseline | other | 642 | 0.35 [0.26, 0.44] | 0.41 [0.30, 0.50] |
| France | regression baseline | all, no extremes | 711 | 0.35 [0.25, 0.45] | 0.38 [0.28, 0.47] |
| Italy | no-gate network | all | 730 | 0.15 [0.08, 0.24] | 0.18 [0.11, 0.25] |
| Italy | no-gate network | stress | 56 | 0.18 [0.06, 0.33] | 0.25 [0.02, 0.42] |
| Italy | no-gate network | other | 674 | 0.15 [0.07, 0.24] | 0.18 [0.10, 0.25] |
| Italy | no-gate network | all, no extremes | 714 | 0.16 [0.08, 0.23] | 0.18 [0.10, 0.25] |
| Italy | regression baseline | all | 730 | 0.38 [0.27, 0.48] | 0.36 [0.25, 0.44] |
| Italy | regression baseline | stress | 56 | 0.33 [0.10, 0.55] | 0.45 [0.19, 0.64] |
| Italy | regression baseline | other | 674 | 0.38 [0.27, 0.49] | 0.34 [0.24, 0.42] |
| Italy | regression baseline | all, no extremes | 715 | 0.33 [0.21, 0.44] | 0.34 [0.23, 0.43] |
| US | no-gate network | all | 730 | 0.09 [0.02, 0.22] | 0.21 [0.12, 0.28] |
| US | no-gate network | stress | 128 | -0.06 [-0.19, 0.06] | -0.12 [-0.26, 0.04] |
| US | no-gate network | other | 602 | 0.09 [0.01, 0.26] | 0.22 [0.13, 0.31] |
| US | no-gate network | all, no extremes | 714 | 0.17 [0.09, 0.25] | 0.19 [0.11, 0.27] |
| US | regression baseline | all | 730 | 0.21 [-0.08, 0.47] | -0.04 [-0.14, 0.05] |
| US | regression baseline | stress | 128 | -0.05 [-0.20, 0.08] | -0.16 [-0.35, 0.05] |
| US | regression baseline | other | 602 | 0.23 [-0.06, 0.50] | -0.02 [-0.11, 0.08] |
| US | regression baseline | all, no extremes | 717 | -0.05 [-0.13, 0.04] | -0.08 [-0.16, -0.00] |

Mean MAE in each fifth of the test days, ordered by z:

| Data | Error of | Lowest z | 2 | 3 | 4 | Highest z |
|---|---|---|---|---|---|---|
| France | no-gate network | 635 | 892 | 1,031 | 1,271 | 1,422 |
| France | regression baseline | 1,280 | 1,664 | 1,735 | 2,365 | 2,608 |
| Italy | no-gate network | 575 | 586 | 595 | 884 | 783 |
| Italy | regression baseline | 1,112 | 1,282 | 1,426 | 1,978 | 2,902 |
| US | no-gate network | 6.50 | 6.24 | 7.77 | 6.95 | 8.29 |
| US | regression baseline | 11.74 | 10.39 | 10.69 | 9.77 | 12.11 |

![MAE by fifth of z](figures/quintiles.png)

- For the no-gate network the rank correlation is positive in all three datasets and stays so without the extremes.
- In France the error more than doubles from the lowest to the highest fifth. In Italy the rise is not steady: the fourth fifth is worse than the highest.
- In the US the relation is weak. It is absent on stress days, and for the regression baseline.

## B. Does z add information?

Regression of the log MAE of the no-gate network on calendar, temperature and recent load, with and without z. R² is for the second test year, after fitting on the first.

| Data | Coefficient of z on log MAE | R², second test year, without z | with z |
|---|---|---|---|
| France | 0.057 [-0.010, 0.120] | 0.087 | 0.104 |
| Italy | 0.103 [0.040, 0.165] | 0.073 | 0.087 |
| US | 0.034 [-0.010, 0.044] | 0.077 | 0.001 |

The interval excludes zero only in Italy. In the second year z improves R² slightly in France and Italy and worsens it in the US.

## C. What did the trained gates do?

The gate weights had not been saved, so the networks were retrained. Their forecasts are identical to the saved ones.

| Data | Largest difference from saved forecasts | Mean gate | Lowest tenth of z | Highest tenth of z | Change in forecast if z = 0 | as % of MAE | same, highest tenth of z |
|---|---|---|---|---|---|---|---|
| France | 0 | 0.498 | 0.494 | 0.506 | 80 | 7.5% | 237 |
| Italy | 0 | 0.488 | 0.494 | 0.477 | 87 | 12.5% | 255 |
| US | 0 | 0.520 | 0.515 | 0.529 | 1.03 | 14.3% | 4.16 |

The average gate stays near 0.5 whatever z is, because some units open while others close. Setting z to its mean still changes the forecast, and more so when z is high. The gates are in use; they just do not help.

## D. Seeds and averaging

The primary forecast is the mean of ten seeds. "Gain" is the single-seed MAE minus the MAE of that mean.

| Data | Days | Configuration | Mean single-seed MAE (sd) | Ensemble MAE | Gain from averaging | Spread between seeds |
|---|---|---|---|---|---|---|
| France | all | Real gate | 1,158 (32) | 1,069 | 89 | 559 |
| France | all | No gate | 1,150 (32) | 1,050 | 100 | 592 |
| France | all | Shuffled gate | 1,153 (21) | 1,066 | 87 | 552 |
| France | all | Signal as input | 1,155 (27) | 1,055 | 100 | 587 |
| France | all | Constant gate | 1,152 (26) | 1,064 | 88 | 548 |
| France | stress | Real gate | 1,226 (61) | 1,129 | 98 | 612 |
| France | stress | No gate | 1,197 (68) | 1,089 | 107 | 631 |
| France | stress | Shuffled gate | 1,228 (39) | 1,131 | 97 | 602 |
| France | stress | Signal as input | 1,196 (69) | 1,077 | 119 | 644 |
| France | stress | Constant gate | 1,219 (60) | 1,123 | 96 | 597 |
| Italy | all | Real gate | 745 (11) | 693 | 52 | 335 |
| Italy | all | No gate | 744 (11) | 685 | 60 | 360 |
| Italy | all | Shuffled gate | 753 (12) | 699 | 54 | 346 |
| Italy | all | Signal as input | 747 (10) | 686 | 61 | 370 |
| Italy | all | Constant gate | 745 (17) | 693 | 52 | 339 |
| Italy | stress | Real gate | 845 (37) | 776 | 68 | 414 |
| Italy | stress | No gate | 837 (43) | 730 | 107 | 505 |
| Italy | stress | Shuffled gate | 852 (56) | 759 | 93 | 478 |
| Italy | stress | Signal as input | 879 (43) | 769 | 110 | 530 |
| Italy | stress | Constant gate | 825 (40) | 742 | 83 | 455 |
| US | all | Real gate | 7.92 (0.06) | 7.24 | 0.68 | 3.92 |
| US | all | No gate | 7.86 (0.18) | 7.15 | 0.71 | 4.03 |
| US | all | Shuffled gate | 7.84 (0.16) | 7.15 | 0.68 | 3.91 |
| US | all | Signal as input | 8.03 (0.13) | 7.22 | 0.81 | 4.29 |
| US | all | Constant gate | 7.82 (0.10) | 7.18 | 0.64 | 3.79 |
| US | stress | Real gate | 9.69 (0.37) | 8.76 | 0.93 | 5.20 |
| US | stress | No gate | 9.60 (0.53) | 8.62 | 0.98 | 5.31 |
| US | stress | Shuffled gate | 9.56 (0.36) | 8.59 | 0.97 | 5.19 |
| US | stress | Signal as input | 9.86 (0.39) | 8.81 | 1.04 | 5.50 |
| US | stress | Constant gate | 9.57 (0.39) | 8.69 | 0.88 | 4.97 |

On all days, a single network with the real gate and one without a gate are nearly level. In these data the no-gate networks differ more from each other, so averaging helps them more. Part of the no-gate network's advantage in the confirmatory comparison therefore comes from averaging. The single-seed figures do not replace the primary result, and they do not show a benefit of the gate either.

![Validation curves](figures/validation_curves.png)

Validation error flattens well before 200 epochs in every configuration. The vertical axis is cut during the first epochs; all values are in `../results/*/validation_mae_by_epoch.csv`.

## E. US results without the August 2011 load collapse

Ten days removed (28 August to 6 September 2011).

| Control | Days | n | Real gate | Control | Mean difference | Upper 95% bound | Limit | Passes |
|---|---|---|---|---|---|---|---|---|
| no gate | stress | 128 | 8.76 | 8.62 | 0.138 | 0.395 | 0.000 | no |
| no gate | all | 720 | 7.02 | 6.93 | 0.084 | 0.164 | 0.069 | no |
| shuffled gate | stress | 128 | 8.76 | 8.59 | 0.166 | 0.455 | 0.000 | no |
| shuffled gate | all | 720 | 7.02 | 6.93 | 0.087 | 0.165 | 0.069 | no |
| signal as input | stress | 128 | 8.76 | 8.81 | -0.058 | 0.206 | 0.000 | no |
| signal as input | all | 720 | 7.02 | 7.02 | 0.004 | 0.087 | 0.070 | no |

All six comparisons still fail, so the collapse does not explain the US result.

## F. Positive control

Real French temperature and calendar, simulated load with a hidden on/off regime. Networks are trained as in the study (160 epochs, five seeds). The **true regime** is an ideal signal that no forecaster has. Values are the change in MAE of the real gate in percent; below zero, the gate is better.

| Condition | Signal | vs no gate | vs shuffled gate | vs signal as input |
|---|---|---|---|---|
| No regime | study signal | +0.3 [-0.1, 0.7] | +0.4 [0.0, 0.8] | +0.3 [-0.2, 0.7] |
| No regime | true regime | +0.4 [0.1, 0.8] | +0.5 [0.4, 0.7] | -0.2 [-0.5, 0.2] |
| Harder days only | study signal | +0.1 [-0.4, 0.6] | +0.1 [-0.2, 0.4] | -0.7 [-1.3, -0.2] |
| Harder days only | true regime | +0.0 [-0.4, 0.4] | +0.1 [-0.3, 0.5] | -0.4 [-1.0, 0.1] |
| Response +25% | study signal | -0.3 [-1.1, 0.6] | +0.2 [-0.1, 0.6] | -0.2 [-1.2, 0.8] |
| Response +25% | true regime | -31.6 [-33.5, -29.8] | -31.3 [-33.3, -29.2] | -1.3 [-2.1, -0.5] |
| Response +50% | study signal | +0.7 [-0.6, 2.0] | +0.3 [-0.8, 1.4] | +0.7 [-0.7, 2.1] |
| Response +50% | true regime | -44.7 [-48.8, -40.6] | -44.7 [-48.5, -41.0] | -2.1 [-2.8, -1.5] |
| Response +50%, harder days | study signal | +0.1 [-0.7, 0.9] | -0.5 [-0.9, -0.0] | +1.9 [0.8, 2.9] |
| Response +50%, harder days | true regime | -33.8 [-35.3, -32.3] | -33.9 [-35.2, -32.6] | -1.9 [-2.8, -1.0] |

![Positive control](figures/positive_control.png)

Signal and error when the regime is on and off:

| Condition | z, regime on | z, regime off | MAE without gate, on | off |
|---|---|---|---|---|
| No regime | -0.10 | -0.18 | 623 | 609 |
| Harder days only | 0.51 | -0.56 | 1,182 | 647 |
| Response +25% | -0.18 | -0.25 | 1,009 | 847 |
| Response +50% | -0.13 | -0.26 | 1,339 | 952 |
| Response +50%, harder days | 0.11 | -0.34 | 1,856 | 965 |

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
