# Pilot report: can the data support the gating study?

14 December 2026. Covers the data-feasibility pilot for `gating_protocol_v3.tex`. No forecasting model was trained.

## Conclusion

**The data sources work as the protocol needs, and both countries have enough stress days.** France has 85 and
Italy 56 in 2024-2025, against a minimum of 40. Modelling cannot start yet, for three reasons:

1. Weather for 2015 to January 2016 and for 2023 has not been downloaded. The protocol uses both periods.
2. Only two months of ENTSO-E load have been checked, not the full series.
3. Co-authors have not yet approved the protocol, and the proposals in section 6 need an answer.

The main risk to the study is Italy's small number of separate stress periods: its 56 days fall in 18 calendar
weeks, and only 11 of them are cold days.

## 1. Checks

| Check | Result | Finding | Evidence |
|---|---|---|---|
| Self-test of `pilot.py` | Pass | Includes clock-change days and incomplete-day cases | `python pilot.py selftest` |
| GEFCom2014 load to December 2011 | Pass | 61,344 hours, 1 Jan 2005 01:00 to 1 Jan 2012 00:00 (hour-ending). None missing or duplicated. December 2011 is only in `Solution to Task 15/solution15_L.csv` | `reports/gefcom_audit_output.txt` |
| ENTSO-E area codes | Pass | All nine codes work. Calabria returns no data for January 2020, as expected for a zone created in 2021 | `reports/entsoe_report.csv` |
| ENTSO-E completeness, Jan 2020 and Jul 2025 | Pass | France and Italy: 0 of 744 hours missing in each month, for actual load and day-ahead forecast | `reports/entsoe_report.csv` |
| ENTSO-E completeness, all other months | **Unknown** | Not downloaded | - |
| Italy national load against the sum of its zones | Pass | Equal in every hour. The national series therefore appears to be the zone sum, so this is not an independent check | `reports/entsoe_output.txt` |
| ENTSO-E load vintages | **Unknown** | Not yet asked | - |
| GFS sample days | Pass | All 8 days loaded, including the 23 h and 25 h days. Values are plausible: January means 6-10 C, July 20-29 C. Two 2015 dates also read correctly | `reports/gfs_sample.csv`, `reports/gfs_2015_spotcheck.txt` |
| GFS published before the 10:00 issue time, Apr 2021 to Dec 2025 | Pass | One run per month, 57 runs: uploaded 3.7 to 4.1 h after 00 UTC | `reports/gfs_publication.csv` |
| GFS publication time, 2015 to Mar 2021 | **Unknown** | No upload times exist in the source used | - |
| City populations | Pass | Eurostat functional urban areas, 2022, one definition for all ten cities | `data_manifest.csv` |
| GFS for training and test periods | Pass, 4 days excluded | 3,253 of 3,257 days usable | `reports/eligible_days.csv` |
| At least 40 stress days per country | Pass | France 85, Italy 56 | `reports/stress_days.csv` |

ENTSO-E load is in 60-minute steps in January 2020 and 15-minute steps in July 2025; both are averaged to hours.
ENTSO-E leaves out repeated values in some series, and its format defines these as equal to the previous value.
They were restored on that rule, not interpolated. This affected at most 44 of 2,976 quarter-hours in any
France or Italy national series.

## 2. Stress days

Thresholds come from eligible training days (Feb 2016 to Dec 2022); counts from eligible test days (2024-2025).

| | Cold threshold | Hot threshold | Training days | Test days | Stress days | Cold | Hot | Separate weeks |
|---|---|---|---|---|---|---|---|---|
| France | 1.4 C | 28.8 C | 2,523 of 2,526 | 730 of 731 | **85** | 32 | 53 | 30 |
| Italy | 4.2 C | 32.1 C | 2,523 of 2,526 | 730 of 731 | **56** | 11 | 45 | 18 |

A separate calculation that does not use `pilot.py` gives the same thresholds and counts.

**The result is not sensitive to the missing days.** Setting the three missing training days to impossible extremes
gives at least 83 stress days for France and 55 for Italy (`reports/stress_threshold_sensitivity.csv`).

**Stress days are clustered.** The protocol's bootstrap resamples whole weeks, so the number of separate weeks matters
more for precision than the number of days. Italy's cold days fall in only 6 weeks. The study can say little about
cold stress in Italy, and its Italian result will mostly describe heat.

## 3. Missing weather data

Five days failed to download, each because of one damaged file in the NCAR archive. Each file was downloaded and read
directly. Full evidence: `reports/failure_audit/FAILURE_AUDIT.md`.

| Day | Period | Finding | Decision |
|---|---|---|---|
| 2016-02-21, 2016-02-23, 2016-09-27 | Training | 2 m temperature is not in the archive file | Excluded |
| 2024-09-16 | Test | 2 m temperature is not in the archive file | Excluded |
| 2022-12-02 | Training | File is cut off, but its 2 m temperature field is complete | Recovered from the same file |

No value was filled in, and no other archive was used. NOAA holds a full-size copy of the 2024 file; it was left
out to keep one source throughout. Temporary server refusals were retried and cost no days.

The eligible-day list was frozen on 14 December 2026, before any modelling (`reports/eligible_days.csv`;
verify with `python freeze_eligible_days.py --check`). **It covers weather only, so the final modelling list will be
shorter:**
- The protocol drops a day when fewer than 144 of the previous 168 baseline errors exist. The two February 2016 gaps
  will therefore also remove 24 to 29 February 2016, six training days.
- Days with missing load will be dropped once the full series is checked.

## 4. Code fixes

**`pilot.py`: one fix, commit `e659d86`.** When a city's temperature was missing, the old `stress()` averaged over
the remaining cities or treated the value as 0 C. It now excludes the whole country-day unless all five cities have a
valid temperature at every local hour. This makes the check stricter. On the 185 days saved when it was tested, no day
was excluded and no value changed. The final counts all use the fixed code.

**Added scripts.** None changes the rules in `pilot.py`.

| Script | Purpose |
|---|---|
| `annotate_gfs.py` | Source file, run, lead time and eligibility for every temperature |
| `diagnose_gfs_vars.py`, `audit_gfs_files.py` | Inspect the damaged archive files |
| `recover_gfs_day.py` | Recover 2022-12-02 |
| `freeze_eligible_days.py` | Write and verify the frozen day list |
| `list_stress_days.py`, `stress_sensitivity.py` | Stress-day list, and the sensitivity results above |

## 5. Limitations

- **Temperature is a five-city proxy, not a national average.** Paris alone carries 64.6% of the French weight.
- **Publication time before April 2021 is unverified.** It affects most of the training period but not the test period.
- **Load may be revised data.** Without vintages, the protocol already requires the study to be called retrospective.
- **Two machines were used** for the GFS download (676 days on one, 2,576 on the other). One day was fetched on both
  and was identical. The list records which machine fetched each day.

ENTSO-E's website carried a notice from Terna on 10 December 2026 about Italian reports 15.1.A and 16.1.A. The study
uses 6.1.A and 6.1.B, so no effect is expected.

## 6. Proposed protocol changes (none applied)

1. **State the missing-weather rule.** The protocol covers missing load but not missing weather. Proposed: exclude the
   whole country-day if any city lacks a valid temperature at any hour, with no substitute archive.
2. **Give the exact start of the first baseline fit.** The archive begins on 15 January 2015 and forecasts use the
   previous day's run, so the first possible target day is 16 January 2015, not 1 January.
3. **Report hot and cold stress days separately, as description only.** The success rule would not change.
4. **Report the number of separate stress weeks** beside the number of stress days, and discuss Italy's precision.
5. **Use the wording "population-weighted five-city temperature proxy"** and state the Paris weight.
6. **State that publication time is verified only from April 2021.**

The exploratory GARCH signal has its own approved note (`docs/decisions/2026-12-11_garch_exploratory_signal.md`). It is
not implemented and does not affect the success rule.

## 7. Before modelling

| Action | Who |
|---|---|
| Approve countries, splits, the three primary controls, the 1% margin and the 40-day minimum | Co-authors |
| Accept or reject the proposals in section 6, then commit the final dated protocol | Co-authors |
| Download GFS for 16 Jan 2015 to 31 Jan 2016 and for 2023 (746 days), with the same checks | Data work |
| Download the full ENTSO-E load series, check completeness and count dropped days | Data work |
| Ask ENTSO-E whether load vintages exist for France and Italy | Data work |

Raw data are not in this repository. The protocol, thresholds rule, dates, countries and success rule are unchanged.
