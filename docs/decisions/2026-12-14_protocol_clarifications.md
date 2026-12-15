# Decision note DN-2: six protocol clarifications

**Date:** 14 December 2026
**Status:** approved by the project lead (Joel John). Protocol approved by the project lead on 15 December 2026 (DN-4).
**Source:** section 6 of `PILOT_REPORT.md`. The original text is in Git at commit `49ee134`.

| # | Clarification | Where in `gating_protocol_v3.tex` |
|---|---|---|
| 1 | Missing weather excludes the whole country-day; no substitution | Weather forecasts |
| 2 | First baseline-fit target day is 16 January 2015 | Splits table; Weather forecasts |
| 3 | Hot and cold stress days are also reported separately, as description only | Evaluation and success rule |
| 4 | The number of separate stress weeks is reported | Stress days |
| 5 | Wording: "population-weighted five-city temperature proxy"; Paris weight stated | Weather forecasts |
| 6 | Publication time is verified only from April 2021 | Weather forecasts; Information available at forecast time |

**Unchanged:** hypothesis, France and Italy, test period, three primary controls, 1% margin, 40-day minimum, ten seeds,
weekly bootstrap and success rule.

**These were written after the stress days were counted, but before any model was run.** No further change will be made
because Italy has few separate stress weeks: that would alter the design in response to pilot results.

## How the three main risks will be handled

- **Italy's precision.** Italy stays in the confirmatory test. Confidence intervals and the number of contributing weeks
  are reported, the 56 days are not treated as 56 independent observations, and no strong claim is made about cold
  stress in Italy.
- **Forecast publication before April 2021.** The study is described as retrospective. It will not claim that every
  forecast was shown to be available at the issue time.
- **Load revisions.** ENTSO-E is to be asked about historical vintages. If none exist, the limitation is stated, and
  revised load is not presented as what an operator knew at the time.

## Status

Continued data acquisition is authorised. Model training is **not** authorised. The protocol and dataset are frozen only
after the full weather and load series pass the final eligibility audit.
