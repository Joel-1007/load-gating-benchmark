# Decision note DN-5: model details and a later robustness check

**Date:** 15 December 2026
**Status:** approved by the project lead (Joel John), before any model was fitted to the real data.

## A. Nine details the protocol left open

| # | Detail | Decision |
|---|---|---|
| 1 | Number of epochs | Try 1 to 200 per country; take the one with the lowest 2023 MAE averaged over the real gate and the three primary controls; use it for every configuration |
| 2 | Architecture and learning rate | Not tuned: 64 and 32 units, learning rate 0.001, as already written |
| 3 | Last day before a refit month | Left out of training; its load is not complete at 10:00 on that day |
| 4 | Scaling | Each input by its training-window mean and standard deviation; load by one mean and one standard deviation |
| 5 | Starting values | Same trunk and output weights for all configurations per seed; gate w and c start at 0 |
| 6 | Calendar inputs | Weekday, one yearly sine and cosine, national public holiday on day D |
| 7 | Temperature on clock-change days | Absent hour interpolated, repeated hour averaged |
| 8 | Bootstrap for stress days | Resample all test weeks; average over the stress days drawn |
| 9 | Training loss | Mean absolute error over the existing hours in the batch |

## B. Robustness check with original load versions

If ENTSO-E later provides the original versions for the earlier years, the analysis is repeated with them and reported as a
secondary robustness check. **It cannot change the main result**, which uses final revised load. If they are not
provided, the paper says so.

**Unchanged:** hypothesis, countries, periods, controls, margin, 40-day minimum, seeds and success rule.
