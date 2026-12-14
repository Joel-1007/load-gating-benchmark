# GFS failure audit (Step 6)

Date: 2026-12-14. Status: evidence only. No exclusion, recovery or protocol change has been applied here.

3,252 of 3,257 days were saved. Five days failed in the main run and again on retry. Each is caused by
one file in the NCAR d084001 archive; every other file those days need opens normally.

## 1. Confirmed missing archive data: 4 days

| Local day | Period | File | Bytes (neighbours) | Complete GRIB messages | 2 m temperature |
|---|---|---|---|---|---|
| 2016-02-21 | training | gfs.0p25.2016022000.f039.grib2 | 13,132,926 (214 MB) | 33 | absent |
| 2016-02-23 | training | gfs.0p25.2016022200.f027.grib2 | 104,353,560 (213-214 MB) | 182 | absent |
| 2016-09-27 | training | gfs.0p25.2016092600.f036.grib2 | 123,284,604 (236-239 MB) | 228 | absent |
| 2024-09-16 | test | gfs.0p25.2024091500.f039.grib2 | 251,945,463 (544 MB) | 333, then one cut off | absent |

The files are incomplete; the server index is not the cause. The three 2016 files end exactly at the end
of a message, so they look valid but lack later fields. The 2024 file stops inside message 334; NOAA's
inventory places 2 m temperature at message 581.

NOAA's public bucket lists a full-size copy of the 2024 file (540,827,964 bytes). It was not used:
it is a different archive, and the approved February decision ruled out a substitute archive.

## 2. Required field present but not served: 1 day

| Local day | Period | File | Finding |
|---|---|---|---|
| 2022-12-02 | training | gfs.0p25.2022120100.f036.grib2 | 495,369,921 of 552,169,527 bytes. Cut off inside the last message, but 2 m temperature (message 581, offset 427,521,729, 872,609 bytes) is complete |

The server rejects the whole file with "No records found". The field was read directly from NCAR's file:
- it decodes as 2 m temperature, 2022-12-01 00 UTC, step 36, 0.25 degree grid;
- it is byte-identical to the same message in NOAA's original (NOAA data used only for this check);
- on a healthy file, this decoding agrees with the pipeline within 0.00002 C at all ten cities.

It has not been added to the dataset. That needs a decision.

## 3. Temporary server failures that recovered

Logged connection refusals ("max connections reached: 20") were retried automatically. No day was lost to
them. They can only be counted by log line, not by day, and the start of the second log was overwritten,
so the counts are lower bounds: 82 lines in stress_run1.log (Mac), 243 in stress_run2.log (lidcns).

## 4. Unresolved failures: none

The cause of all five failures is known. Decisions are still open for 2016-09-27, 2022-12-02 and 2024-09-16.

## Evidence

Files in this folder; `audit_gfs_files.py` (message reader) and `diagnose_gfs_vars.py` (variable scan).
The GRIB files are kept read-only in `data/gfs_audit/` (not committed); checksums are in SHA256SUMS.txt.
Decoding used the ecCodes 2.50.2 library (Python package eccodes 2.50.1) in a separate environment; requirements.txt is unchanged.

## Decisions (approved 2026-12-14, after the evidence above)

- 2016-09-27 and 2024-09-16: excluded as `missing_required_forecast_input`, the rule approved for February 2016.
  The NOAA copy of the 2024 file is not used. See `reports/excluded_days.csv`.
- 2022-12-02: recovered by reading the complete field from NCAR's original file (`recover_gfs_day.py`),
  and marked in `reports/recovered_days.csv`.
- Protocol, thresholds rule and success rule unchanged.

Scope of the frozen list (`reports/eligible_days.csv`): weather-forecast eligibility for the training
(Feb 2016 - Dec 2022) and test (2024-2025) periods. It does not cover 2015 - Jan 2016 or 2023, which the
pilot does not download, nor the protocol's separate load-completeness rule.
