# Error-variability gating for day-ahead load forecasting

Code, frozen protocol and results for the paper *Recent Forecast Errors Predict Hard Days but Do Not Improve Day-Ahead Load Forecasts: A Placebo-Controlled Test of Error-Variability Gating* (in preparation).

**Result.** The confirmatory hypothesis is **not supported**: the gate passed 1 of 12 pre-specified comparisons, and none on temperature-stress days.

**Start with [`paper/results_only.pdf`](paper/results_only.pdf):** a short background and the results of Studies 1 and 2, for co-authors.

| Read | For |
|---|---|
| `paper/manuscript.pdf` | The paper (draft) |
| `gating_protocol_v3.tex` | The protocol, including the success rule |
| `results/`, `revision1results.md` | Confirmatory results. `results/*/months/` holds the forecasts of every seed |
| `exploratory/PLAN.md`, `exploratory/RESULTS.md` | Exploratory analyses, planned after the confirmatory result was known (Study 2, part 1) |
| `followup_analysis/PLAN.md`, `followup_analysis/RESULTS.md` | Follow-up exploratory analyses without retraining (Study 2, part 2) |
| `docs/decisions/` | Dated decisions |
| `FINAL_ELIGIBILITY_REPORT.md` | Which days are used, and why others are not |

## Versions

- Tag `freeze-1`: data checksums, protocol and modelling code before the confirmatory run. Check with `python freeze.py --check` (needs the raw data).
- Tag `results-1`: the confirmatory results.

## Data

Raw data (1.6 GB) are not in this repository, because they belong to their providers. `FREEZE_MANIFEST.csv` holds their SHA-256 checksums.

| Data | Source | Script |
|---|---|---|
| Load, France and Italy | ENTSO-E Transparency Platform (free API token, read from `ENTSOE_TOKEN`) | `fetch_entsoe_full.py` |
| Weather forecasts | NSF NCAR dataset d084001 | `pilot.py`, `fetch_gfs_remaining.py`, `recover_gfs_day.py` |
| US load and temperature | [GEFCom2014, load track](https://blog.drhongtao.com/2017/03/gefcom2014-load-forecasting-data.html) | downloaded by hand into `data/` |

ENTSO-E serves the latest published values. A new download can therefore differ from the one used here; the checksums will show this.

## Running

1. Build the environment: `docker build -f Dockerfile.model -t lgb-model:1 .`
2. Run the tests: `docker run --rm -v "$PWD":/work lgb-model:1 python -m pytest tests`
3. Confirmatory run: `./launch.sh`, then `python run_experiment.py --verdict` in the container. It uses up to 48 CPU cores.
4. Independent recalculation: `verify_results.py`
5. Exploratory analyses: `exploratory/launch.sh` and `exploratory/signal_analysis.py`, then `summarise.py`, `figures.py` and `write_results.py` in the same folder.
