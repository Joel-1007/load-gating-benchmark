# Final eligibility report

**Date:** 15 December 2026
**Status:** approved by the project lead (Joel John) on 15 December 2026. Nothing in this report is frozen yet, and no model has been trained.

## Summary

- The final sample is almost complete. The test period keeps **727 of 731 days for France and 730 of 731 for Italy**.
- The recalculated stress-day counts are **85 for France and 56 for Italy**, both above the protocol's minimum of 40. They are the same days as in the pilot.
- Every stress day has all 168 baseline-error hours available.
- Italy's 56 stress days fall in only 18 separate weeks, so its results will be less precise than the day count suggests.
- The thresholds use all training days with valid weather, approved on 15 December 2026 (section 7).

## 1. Rules applied

A day counts for a country only if it passes all three rules of the protocol.

1. **Weather:** all five cities have a valid temperature at every local hour.
2. **Load:** no hour of the day itself is missing, and none of its load inputs touches a gap longer than two hours. The inputs are D-2, D-7 and 00:00-08:00 on D-1.
3. **Baseline errors:** at least 144 of the 168 hours ending at 08:00 on D-1 can have a baseline error.

No baseline was fitted. Rule 3 counts the hours for which an error *could* be computed: the hour has observed load, its day has valid weather, and it falls in 2016 or later. Interpolated load is not counted as observed.

## 2. Final sample

| Country | Period | Dates | Days | Eligible | Excluded |
|---|---|---|---|---|---|
| France | Baseline first fit | 16 Jan - 31 Dec 2015 | 350 | 348 | 2 |
| France | Baseline errors only | January 2016 | 31 | 30 | 1 |
| France | **Training** | 1 Feb 2016 - 31 Dec 2022 | 2,526 | **2,462** | 64 |
| France | **Validation** | 2023 | 365 | **362** | 3 |
| France | **Test** | 2024 - 2025 | 731 | **727** | 4 |
| Italy | Baseline first fit | 16 Jan - 31 Dec 2015 | 350 | 349 | 1 |
| Italy | Baseline errors only | January 2016 | 31 | 31 | 0 |
| Italy | **Training** | 1 Feb 2016 - 31 Dec 2022 | 2,526 | **2,517** | 9 |
| Italy | **Validation** | 2023 | 365 | **365** | 0 |
| Italy | **Test** | 2024 - 2025 | 731 | **730** | 1 |

The two earliest periods serve only the baseline, so they are checked for weather and for missing load hours, not for network inputs.

## 3. Why days are excluded

Training, validation and test together. Each day appears once.

| Reason | France | Italy |
|---|---|---|
| Missing weather | 4 | 4 |
| Fewer than 144 baseline errors | 6 | 6 |
| Missing load on the day itself | 42 | 0 |
| Load gap over two hours in an input only | 19 | 0 |
| **Total** | **71** | **10** |

Two of the 42 French days (12 and 17 January 2022) also have a long gap in an input. Appendix A lists every excluded day.

**Patterns in the French exclusions**

- They are spread over all ten years, with the most in 2018 (15) and the fewest in 2024 (1).
- 17 of the 71 are Sundays, against about 10 expected. Seven of these are clock-change days: the autumn change in each year from 2016 to 2021, and the spring change in 2023. The training set therefore holds only one autumn clock-change day, in 2022.
- Excluded training days were slightly colder than kept ones: the mean daily minimum was 9.1 °C against 10.2 °C.

## 4. Baseline-error coverage

| Country | Period | Days with all 168 hours | Lowest count | Days under 144 |
|---|---|---|---|---|
| France | Training | 2,265 of 2,526 | 120 | 6 |
| France | Validation | 344 of 365 | 166 | 0 |
| France | Test | 716 of 731 | 144 | 0 |
| Italy | Training | 2,508 of 2,526 | 120 | 6 |
| Italy | Validation | 365 of 365 | 168 | 0 |
| Italy | Test | 723 of 731 | 144 | 0 |

The six days under 144 are 24-29 February 2016 in both countries. They follow the missing weather of 21 and 23 February 2016.

## 5. Stress days

| | Cold threshold | Hot threshold | Stress days | Cold | Hot | 2024 | 2025 |
|---|---|---|---|---|---|---|---|
| France | 1.408 °C | 28.819 °C | **85** | 32 | 53 | 31 | 54 |
| Italy | 4.209 °C | 32.133 °C | **56** | 11 | 45 | 31 | 25 |

No stress day is lost to any of the three rules.

**Separate calendar weeks containing stress days**

| | All | Cold | Hot | Weeks with only one stress day |
|---|---|---|---|---|
| France | 30 | 12 | 18 | 11 |
| Italy | 18 | 6 | 12 | 5 |

The test period has 105 calendar weeks. The protocol's bootstrap resamples whole weeks, so these counts matter more for precision than the day counts. The two countries share 13 stress weeks, so they are not fully independent evidence. With 11 cold days in 6 weeks, the study can say little about cold stress in Italy.

## 6. The two load concerns

### France: 93 missing or incomplete hours

They fall in 46 gaps. The longest is 13 hours, from 20:00 on 5 February 2017 to 08:00 the next morning. Two of the 93 hours, both on 10 December 2025, have some of their 15-minute values but not all, and are treated as missing.

The load rule was applied to every gap in the same way, and no value was filled. Of the eligible days, 68 training and 7 validation days have a gap of one or two hours in an input, which the protocol interpolates. No eligible test day needs this. Appendix B lists every gap.

### Italy: 85 hours where the zones do not add up to the national figure

| Local day | Hours | Zones minus national, MW |
|---|---|---|
| 2 January 2017 | All 24 | -95 to +890 |
| 14 September 2020 | All 24 | -220 to +480 |
| 26 September 2025 | First 14 | -160 to +731 |
| 27 October 2025 | 23 of 24 | -44 to +52 |

All other 96,347 hours agree within 1 MW.

**What the data show.** Each block starts exactly at local midnight, and three of the four cover the whole day. The fourth, 26 September 2025, stops at 14:00. The largest difference is 2.7% of national load. In these hours the national series has no gap and stays close to the published day-ahead forecast.

**Likely explanation.** Load appears to be submitted or revised in daily blocks, and on these dates only one of the two series was updated. This is an inference: the downloaded files carry no revision history that could confirm it.

**Treatment.** The national series is kept unchanged, as the protocol specifies, and the zone sum is not used. The four days stay eligible: two are in training and two in the test period. None is a stress day. ENTSO-E can be asked about these dates.

## 7. Decision taken: which days set the thresholds

The protocol removes days with missing weather from the thresholds. It does not say whether training days dropped for load reasons should also be removed. This changes the French count slightly.

| Thresholds based on | France | Italy |
|---|---|---|
| All training days with valid weather (2,523 each) | **85** | **56** |
| Only fully eligible training days (2,462 and 2,517) | 87 | 56 |

The two extra French days are 14 July and 19 August 2025, both within 0.01 °C of the hot threshold.

**Decision (approved 15 December 2026, note DN-3):** use all training days with valid weather. It follows the protocol's wording, it was the method used in the pilot, and it keeps the definition of temperature stress independent of load data. This report uses it throughout. It is a clarification, not a new rule, but both counts were known when it was written, so it should be recorded that way.

## 8. Limitations to carry into the paper

- **Load vintages.** The load values are the latest revised ones. ENTSO-E replied on 15 December 2026 (ticket 9484061) that original versions can be downloaded only for the period after a platform migration. Its help page lists 10 November 2025 for this item, which would cover at most the last 52 of the 731 test days. It later said that earlier ones are unlikely before the 22 December 2026 cut-off, and more likely by the end of March 2027, unconfirmed. See `docs/decisions/2026-12-15_entsoe_load_vintages.md`.
- **Repeated values.** ENTSO-E's file format leaves out a value that equals the previous one. A real gap could therefore look like constant load. The French national load has one run of three equal hours, on 29 April 2022, and the Italian has none, so long hidden gaps are unlikely.
- **Source correctness.** Matching checksums show that the files were copied correctly, not that the source values are right.
- **Forecast publication.** That the weather forecasts were published before the issue time is verified only from April 2021.

## 9. How this was checked

- A second script, sharing no code with the first, recalculated everything from the raw files. It agrees on all 7,244 country-days for eligibility, error count and stress flag, and gives the same thresholds and week counts.
- The raw files on the server and the Mac have matching checksums.
- The pilot's frozen day list is unchanged.

## 10. Files

All are in `reports/final_eligibility/`.

| File | Contents |
|---|---|
| `training_dates.csv`, `validation_dates.csv`, `test_dates.csv` | Eligible dates by country |
| `exclusion_register.csv` | Every excluded day, with reasons |
| `all_days.csv` | Every day, with error count, temperatures and flags |
| `stress_days.csv` | The 141 stress days |
| `missing_load_hours.csv` | Exact French gaps, in UTC and local time |
| `output.txt`, `verification.txt` | Output of the audit and of the second calculation |

Scripts: `final_eligibility.py` and `verify_final_eligibility.py`.

## 11. Before the freeze

1. ~~Review this report.~~ Approved by the project lead on 15 December 2026.
2. ~~Decide the threshold question in section 7.~~ Done, note DN-3.
3. ~~Approve the protocol.~~ Approved by the project lead on 15 December 2026; co-authors review the manuscript.
4. Record ENTSO-E's reply on the earlier years. The cut-off is 22 December 2026: if the earlier years have not been provided by then, final revised load is used (note DN-3).

Model training needs separate authorisation.

## Appendix A. Every excluded day

| Day | Period | Country | Reason |
|---|---|---|---|
| 2015-04-02 | baseline first fit | France and Italy | weather |
| 2015-05-12 | baseline first fit | France | missing target load (1 h) |
| 2016-01-31 | baseline errors only | France | missing target load (1 h) |
| 2016-02-21 | training | France and Italy | weather |
| 2016-02-23 | training | France and Italy | weather |
| 2016-02-24 | training | France and Italy | fewer than 144 errors (136 of 168) |
| 2016-02-25 | training | France and Italy | fewer than 144 errors (120 of 168) |
| 2016-02-26 | training | France and Italy | fewer than 144 errors (120 of 168) |
| 2016-02-27 | training | France and Italy | fewer than 144 errors (120 of 168) |
| 2016-02-28 | training | France and Italy | fewer than 144 errors (120 of 168) |
| 2016-02-29 | training | France and Italy | fewer than 144 errors (128 of 168) |
| 2016-08-01 | training | France | missing target load (2 h) |
| 2016-09-19 | training | France | missing target load (1 h) |
| 2016-09-27 | training | France and Italy | weather |
| 2016-10-30 | training | France | missing target load (2 h) |
| 2017-02-05 | training | France | missing target load (4 h) |
| 2017-02-06 | training | France | missing target load (9 h) |
| 2017-02-07 | training | France | load gap over 2 h in inputs (D-1, D-2) |
| 2017-02-08 | training | France | load gap over 2 h in inputs (D-2) |
| 2017-02-12 | training | France | load gap over 2 h in inputs (D-7) |
| 2017-02-13 | training | France | load gap over 2 h in inputs (D-7) |
| 2017-03-30 | training | France | missing target load (2 h) |
| 2017-10-03 | training | France | missing target load (2 h) |
| 2017-10-29 | training | France | missing target load (1 h) |
| 2017-11-17 | training | France | missing target load (1 h) |
| 2018-04-26 | training | France | missing target load (1 h) |
| 2018-06-13 | training | France | missing target load (1 h) |
| 2018-08-12 | training | France | missing target load (5 h) |
| 2018-08-14 | training | France | load gap over 2 h in inputs (D-2) |
| 2018-08-19 | training | France | load gap over 2 h in inputs (D-7) |
| 2018-10-04 | training | France | missing target load (5 h) |
| 2018-10-05 | training | France | load gap over 2 h in inputs (D-1) |
| 2018-10-06 | training | France | load gap over 2 h in inputs (D-2) |
| 2018-10-11 | training | France | load gap over 2 h in inputs (D-7) |
| 2018-10-15 | training | France | missing target load (1 h) |
| 2018-10-28 | training | France | missing target load (1 h) |
| 2018-12-14 | training | France | missing target load (3 h) |
| 2018-12-15 | training | France | load gap over 2 h in inputs (D-1) |
| 2018-12-16 | training | France | load gap over 2 h in inputs (D-2) |
| 2018-12-21 | training | France | load gap over 2 h in inputs (D-7) |
| 2019-04-15 | training | France | missing target load (2 h) |
| 2019-07-25 | training | France | missing target load (5 h) |
| 2019-07-26 | training | France | load gap over 2 h in inputs (D-1) |
| 2019-07-27 | training | France | load gap over 2 h in inputs (D-2) |
| 2019-08-01 | training | France | load gap over 2 h in inputs (D-7) |
| 2019-10-27 | training | France | missing target load (1 h) |
| 2020-10-25 | training | France | missing target load (1 h) |
| 2020-12-07 | training | France | missing target load (1 h) |
| 2021-01-03 | training | France | missing target load (1 h) |
| 2021-02-24 | training | France | missing target load (1 h) |
| 2021-05-12 | training | France | missing target load (1 h) |
| 2021-05-19 | training | France | missing target load (1 h) |
| 2021-06-03 | training | France | missing target load (1 h) |
| 2021-10-31 | training | France | missing target load (2 h) |
| 2021-11-17 | training | France | missing target load (1 h) |
| 2021-11-18 | training | France | missing target load (1 h) |
| 2022-01-10 | training | France | missing target load (6 h) |
| 2022-01-12 | training | France | missing target load; load gap over 2 h in inputs (1 h) (D-2) |
| 2022-01-17 | training | France | missing target load; load gap over 2 h in inputs (1 h) (D-7) |
| 2022-01-19 | training | France | missing target load (2 h) |
| 2022-01-27 | training | France | missing target load (1 h) |
| 2022-01-28 | training | France | missing target load (4 h) |
| 2022-02-20 | training | France | missing target load (1 h) |
| 2022-08-05 | training | France | missing target load (3 h) |
| 2022-08-07 | training | France | load gap over 2 h in inputs (D-2) |
| 2022-08-12 | training | France | load gap over 2 h in inputs (D-7) |
| 2022-09-29 | training | France | missing target load (2 h) |
| 2023-01-12 | validation | France | missing target load (2 h) |
| 2023-03-26 | validation | France | missing target load (1 h) |
| 2023-04-17 | validation | France | missing target load (2 h) |
| 2024-09-16 | test | France and Italy | weather |
| 2025-12-10 | test | France | missing target load (5 h) |
| 2025-12-12 | test | France | load gap over 2 h in inputs (D-2) |
| 2025-12-17 | test | France | load gap over 2 h in inputs (D-7) |

## Appendix B. Every missing or incomplete hour in the French load series

Local time (Europe/Paris), first and last missing hour. Italy has none.

| First hour | Last hour | Hours |
|---|---|---|
| 2015-05-12 17:00 (UTC+02:00) | 17:00 | 1 |
| 2016-01-31 02:00 (UTC+01:00) | 02:00 | 1 |
| 2016-08-01 12:00 (UTC+02:00) | 13:00 | 2 |
| 2016-09-19 12:00 (UTC+02:00) | 12:00 | 1 |
| 2016-10-30 01:00 (UTC+02:00) | 02:00 | 2 |
| 2017-02-05 20:00 (UTC+01:00) | 2017-02-06 08:00 | 13 |
| 2017-03-30 04:00 (UTC+02:00) | 05:00 | 2 |
| 2017-10-03 17:00 (UTC+02:00) | 18:00 | 2 |
| 2017-10-29 02:00 (UTC+02:00) | 02:00 | 1 |
| 2017-11-17 15:00 (UTC+01:00) | 15:00 | 1 |
| 2018-04-26 10:00 (UTC+02:00) | 10:00 | 1 |
| 2018-06-13 09:00 (UTC+02:00) | 09:00 | 1 |
| 2018-08-12 09:00 (UTC+02:00) | 13:00 | 5 |
| 2018-10-04 03:00 (UTC+02:00) | 05:00 | 3 |
| 2018-10-04 07:00 (UTC+02:00) | 08:00 | 2 |
| 2018-10-15 11:00 (UTC+02:00) | 11:00 | 1 |
| 2018-10-28 02:00 (UTC+02:00) | 02:00 | 1 |
| 2018-12-14 05:00 (UTC+01:00) | 07:00 | 3 |
| 2019-04-15 11:00 (UTC+02:00) | 12:00 | 2 |
| 2019-07-25 02:00 (UTC+02:00) | 06:00 | 5 |
| 2019-10-27 02:00 (UTC+02:00) | 02:00 | 1 |
| 2020-10-25 02:00 (UTC+02:00) | 02:00 | 1 |
| 2020-12-07 12:00 (UTC+01:00) | 12:00 | 1 |
| 2021-01-03 23:00 (UTC+01:00) | 23:00 | 1 |
| 2021-02-24 09:00 (UTC+01:00) | 09:00 | 1 |
| 2021-05-12 10:00 (UTC+02:00) | 10:00 | 1 |
| 2021-05-19 06:00 (UTC+02:00) | 06:00 | 1 |
| 2021-06-03 18:00 (UTC+02:00) | 18:00 | 1 |
| 2021-10-31 02:00 (UTC+02:00) | 02:00 | 2 |
| 2021-11-17 11:00 (UTC+01:00) | 11:00 | 1 |
| 2021-11-18 11:00 (UTC+01:00) | 11:00 | 1 |
| 2022-01-10 11:00 (UTC+01:00) | 16:00 | 6 |
| 2022-01-12 09:00 (UTC+01:00) | 09:00 | 1 |
| 2022-01-17 13:00 (UTC+01:00) | 13:00 | 1 |
| 2022-01-19 08:00 (UTC+01:00) | 09:00 | 2 |
| 2022-01-27 21:00 (UTC+01:00) | 21:00 | 1 |
| 2022-01-28 01:00 (UTC+01:00) | 01:00 | 1 |
| 2022-01-28 09:00 (UTC+01:00) | 09:00 | 1 |
| 2022-01-28 14:00 (UTC+01:00) | 15:00 | 2 |
| 2022-02-20 23:00 (UTC+01:00) | 23:00 | 1 |
| 2022-08-05 21:00 (UTC+02:00) | 23:00 | 3 |
| 2022-09-29 17:00 (UTC+02:00) | 18:00 | 2 |
| 2023-01-12 10:00 (UTC+01:00) | 11:00 | 2 |
| 2023-03-26 01:00 (UTC+01:00) | 01:00 | 1 |
| 2023-04-17 14:00 (UTC+02:00) | 15:00 | 2 |
| 2025-12-10 15:00 (UTC+01:00) | 19:00 | 5 |
