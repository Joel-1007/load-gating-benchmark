# Experiment code

Implements `gating_protocol_v3.tex`. Frozen as `freeze-1` on 15 December 2026 and used once for the confirmatory
run the same day. `experiment.run()` refuses real data unless `docs/decisions/TRAINING_AUTHORISED.md` exists.

| File | Does |
|---|---|
| `dataset.py` | Inputs and targets per day, clock changes, short gaps, what is known at 10:00 on D-1 |
| `baseline.py` | Regression baseline, stored errors, gate signal |
| `network.py` | The network, its five configurations, training on one window |
| `experiment.py` | Choice of epochs; monthly refits over seeds and configurations |
| `references.py` | Seasonal naive and LightGBM; the baseline's and the operator's errors in the same layout |
| `evaluate.py` | Daily MAE, whole-week bootstrap, success rule, result tables |
| `real.py` | Loads the audited French and Italian data; fits nothing |
| `gefcom.py` | Loads GEFCom2014-L for the secondary replication, and lists its stress days; fits nothing |

Run the tests: `.venv-model/bin/python -m pytest tests` (packages in `requirements-model.txt`), or on lidcns
in the image built from `Dockerfile.model`. The LightGBM test runs only on lidcns, because the Mac has no OpenMP library.

## Details settled while coding

Approved on 15 December 2026 (note DN-5) and added to the protocol.

| # | Question | Setting |
|---|---|---|
| 1 | How is the number of epochs chosen on 2023, and is it shared? | Try 1 to 200, take the one with the lowest 2023 MAE averaged over the real gate and the three primary controls, per country. Same number for every configuration |
| 2 | Are architecture and learning rate tuned? | No. The protocol already gives 64/32 units and 0.001, so only epochs are chosen |
| 3 | Last day of the month before a refit | Left out of training: its load is not complete at 10:00 on that day, when the first forecast of the month is issued |
| 4 | Scaling | Each input by its training-window mean and standard deviation; load by one mean and one standard deviation for all hours |
| 5 | Starting values | All configurations share the same trunk and output weights per seed; gate w and c start at 0 |
| 6 | Calendar inputs | Weekday (7 columns), one yearly sine and cosine, national public holiday on day D |
| 7 | Temperature on clock-change days | Same rule as lagged load: absent hour interpolated, repeated hour averaged |
| 8 | Bootstrap for stress days | Resample all calendar weeks of the test period and average over the stress days drawn |
| 9 | Training loss | Mean absolute error over all hours in the batch that exist |

Epochs are compared on the seed-ensemble forecast, which is the protocol's primary forecast.

LightGBM follows note DN-6: one model per clock hour, untuned, same inputs and refit days as the networks plus the gate
signal. It is a reference only.

## Not written

- **GARCH signal:** not implemented, as decided (exploratory, note DN-1).
- **Run script** for the real data: to be written after the freeze.
