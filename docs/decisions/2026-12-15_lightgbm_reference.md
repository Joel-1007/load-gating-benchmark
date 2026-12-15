# Decision note DN-6: LightGBM reference forecast

**Date:** 15 December 2026
**Status:** approved by the project lead (Joel John), with five reproducibility conditions. No model had been fitted to the real data.

**Settings:** 24 independent models, one per clock hour; absolute-error objective (`regression_l1`); 100 trees; every other
modelling setting at the library default; no tuning. It is a reference only and does not enter the success rule.

| Condition | How it is met |
|---|---|
| 1. Pinned version | LightGBM 4.7.0 in `requirements-model.txt`; a test compares it with the version that ran |
| 2. Fixed seed | Seed 0, deterministic mode; a test runs it twice and requires identical forecasts |
| 3. All effective parameters saved | 121 parameters in `reports/lightgbm_parameters.json`, read back from the trained model. This copy comes from made-up data; the real run must save its own |
| 4. Same information boundary | Same input table and same refit cut-off as the networks, plus the gate signal, which the proposed network also sees. A test changes later targets and requires unchanged forecasts |
| 5. Same evaluation dates | Same eligible days; a test compares the dates with the networks' |

Computation is limited to two cores.

**For the paper:** LightGBM here is 24 separate models, one per hour, while the network forecasts the whole day jointly.

**Freeze and training:** the script for the real run is written only after the freeze. Passing software tests does not
authorise training, which needs a separate decision.
