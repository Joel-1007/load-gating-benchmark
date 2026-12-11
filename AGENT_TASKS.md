# Task: run the data-feasibility pilot (no modelling yet)

## Context
We are testing whether error-variability gating helps day-ahead load forecasting on
temperature-stress days. The full design is in `gating_protocol_v3.tex`. This task only
checks that the data exist and can be used as that protocol says. `pilot.py` does the checks.

## Rules
1. Do not train any forecasting model.
2. Never invent, copy forward, or fill in missing data to make a check pass. Report gaps.
3. Do not change thresholds, dates, countries or the success rule. Propose changes in the report.
4. You may fix bugs in `pilot.py` (URLs, variable names, area codes, parsing). Verify each fix
   against the provider's documentation or a real response, commit it separately, and list it
   in the report. A fix must not weaken a check.
5. The ENTSO-E token lives only in the `ENTSOE_TOKEN` environment variable or an untracked
   `.env` file. Never print, log or commit it.
6. The GitHub repository is private. Do not commit raw datasets.
7. If a step is blocked, record the exact error, continue with the independent steps, and say
   what you need from me.

## Step 1: set up
- Create a private GitHub repository `load-gating-benchmark` (reuse it if it exists).
- Add `pilot.py`, `gating_protocol_v3.tex` and this file.
- Add a `.gitignore` containing: `.env`, `.venv/`, `data/`, `pilot_out/`
- Create a virtual environment and run:
  `pip install requests pandas numpy xarray netCDF4 scipy`
- Save exact versions with `pip freeze > requirements.txt`.
- Run `python pilot.py selftest`. It must print `selftest passed`.
- Commit and push.

## Step 2: GEFCom2014
- Download `GEFCom2014-L_V2.zip` (or the full GEFCom2014 archive that contains it) from the
  link on Tao Hong's page:
  https://blog.drhongtao.com/2017/03/gefcom2014-load-forecasting-data.html
- Unzip into `data/gefcom/`. Record the source URL and SHA-256 of the zip.
- Run `python pilot.py gefcom data/gefcom` (point it at the load folder).
- Answer: what are the first and last hours with load? Is December 2011 present, and in
  which file? Are there missing or duplicated hours?

## Step 3: ENTSO-E (needs my token)
- Run `python pilot.py entsoe`.
- If an area code fails, look up the correct code in the official API documentation.
- Answer: missing hours for France and Italy in each pilot month? Native resolution? Does the
  Italian national series match the sum of its zones?

## Step 4: GFS weather forecasts
- Run `python pilot.py gfs`. It reads NCAR dataset d084001 over OPeNDAP.
- Check a few values for plausibility (January colder than July, no constant series).
- Run `python pilot.py publication`.
- Answer: did every sample day load, including the two clock-change days? Were the f048 files
  uploaded within 8 hours of the 00 UTC run? Which years could not be checked?

## Step 5: city populations
- Run `python pilot.py stress` once. It writes `data_manifest.csv` and stops.
- Fill population, source and year from one official source with one definition for all ten
  cities (for example Eurostat). Record the URL. Do not estimate from memory.
- Show me the filled table and wait for my approval before Step 6.

## Step 6: count stress days
- Run `python pilot.py stress`. It makes about 30,000 requests, resumes if interrupted, and
  may take hours. Run it in the background and do not hammer the server with parallel calls.
- Rerun until all days are downloaded, or list the days that cannot be retrieved.
- Answer: thresholds and number of stress days for France and Italy. Is each at least 40?

## Step 7: report
Write `PILOT_REPORT.md` with:
- a table of every check: pass, fail or unknown, with the evidence file;
- every code fix you made and why;
- missing data and blocked steps;
- proposed protocol changes, if any, without applying them.

Commit the report, `data_manifest.csv`, `requirements.txt` and the small CSV reports (copy
them to `reports/`), push, and give me the repository link and a short summary.
Then stop. Modelling starts only after co-authors approve the protocol.
