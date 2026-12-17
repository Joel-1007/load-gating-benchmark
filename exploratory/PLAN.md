# Exploratory analysis plan

**Written:** 17 December 2026, after the confirmatory results were known and before any analysis below was run.
**Status of everything here: exploratory.** The test periods have been seen. Nothing here replaces or revises the confirmatory result (`results-1`). All listed outputs are reported, whatever they show.

## A. Does the signal predict how hard the next day is?

- **Signal:** z as used in the confirmatory run. It uses only out-of-sample baseline errors up to 08:00 on D-1.
- **Outcome:** daily MAE on day D of (1) the ten-seed no-gate network, which is the model a gate would have to improve, and (2) the regression baseline.
- **Measures:** Pearson and Spearman correlation; mean MAE by quintile of z (quintiles within the test period of each dataset).
- **Groups:** all, stress and other days; France, Italy and US separately.
- **Uncertainty:** 90% intervals from 4,000 bootstrap samples of whole calendar weeks.
- **Outliers:** repeated without the 1% of days with the highest z and the 1% with the highest MAE.

## B. Does it add information the network does not already have?

Regression of the log daily MAE of the no-gate network on weekday, holiday, yearly sine and cosine, lowest and highest temperature and their squares, and mean load of D-2, D-7 and D-1 (00:00-08:00), with and without z. Reported: the coefficient of z with a 90% week-bootstrap interval, and R² on the second test year after fitting on the first.

## C. What did the trained gates do?

The gate weights were not saved, so the real-gate networks are retrained with the frozen code, data, seeds and epochs. Their forecasts must equal the saved ones. Reported: how far the gates move over the test days, and the mean change in the forecast, in load units, when z is replaced by its training mean (0).

## D. Seeds and ensemble

For every configuration: mean single-seed MAE, ensemble MAE, the gain from averaging, and the spread between seeds. Also the full validation curves.

## E. The US spike

The US comparisons repeated without 28 August to 6 September 2011, the days whose signal window can contain the load collapse.

## F. Positive control on semi-synthetic data

**Question:** can this gate use a regime signal when one really matters?

Real French temperature and calendar; simulated load. Load = mean weekday-by-hour profile of 2016-2022 + (1 + dR) x [1500 x max(0, 15-T) + 500 x max(0, T-22)] + AR(1) noise (hourly coefficient 0.95, standard deviation 700 x (1 + kR)), in MW and °C. R is a daily on/off regime, unrelated to the weather, with a mean spell of 21 days in each state.

| Condition | d (temperature response) | k (noise) | Meaning |
|---|---|---|---|
| null | 0 | 0 | No regime |
| noise only | 0 | 1 | Days get harder, but the best point forecast is the same |
| effect 0.25 | 0.25 | 0 | Weak change of the load response |
| effect 0.5 | 0.5 | 0 | Strong change |
| effect 0.5 + noise | 0.5 | 1 | Strong change and harder days |

- **Signals:** z computed exactly as in the study, and the true regime R of day D (an ideal signal that no forecaster has).
- **Models:** no gate; real gate, shuffled gate and signal as input for each signal. Same network and training, 160 epochs (the French value), five seeds. One fit on 2016-2022, test on 2024-2025, all days.
- **Replicates:** 10 simulated series per condition.
- **Reported:** z when R is on and off; change in MAE of the real gate against each control, per condition, with the mean and 95% t-interval over replicates. "Works" means the interval lies below zero against both no gate and the shuffled gate. A gain in the null or noise-only condition would point to an artefact.
- The settings above are not changed after seeing results.

## Expectation stated in advance

The signal measures the spread of past errors. Knowing that a day is harder does not by itself say whether load will be higher or lower, so a signal can predict difficulty and still not improve a point forecast. The noise-only condition tests this.
