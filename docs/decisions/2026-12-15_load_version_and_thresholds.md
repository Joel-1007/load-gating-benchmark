# Decision note DN-3: load version and stress thresholds

**Date:** 15 December 2026
**Status:** approved by the project lead (Joel John). Protocol approved by the project lead on 15 December 2026 (DN-4).

| # | Decision | Where in `gating_protocol_v3.tex` |
|---|---|---|
| 1 | Final revised load is used for all models and all periods, unless ENTSO-E can provide original versions for the earlier years before the freeze. Original and revised values are not mixed. | Information available at forecast time |
| 2 | Stress thresholds use every training day with valid weather, including days dropped for load or baseline-error reasons. | Stress days |

**Reasons**

1. Original versions are downloadable only from the platform migration, listed as 10 November 2025. That is at most 52 of
   731 test days, and no training or validation day. See `2026-12-15_entsoe_load_vintages.md`.
2. It follows the protocol's wording, matches the pilot, and keeps load data out of the definition of temperature stress.

**What was known at the time.** No model had been run. The stress-day counts under both threshold readings were known:
85 for France under the approved reading and 87 under the alternative; 56 for Italy under both.

**Unchanged:** hypothesis, countries, periods, controls, margin, 40-day minimum, seeds, bootstrap and success rule.
Nothing is frozen by this note, and model training is not authorised.

**Cut-off for decision 1:** 22 December 2026, set by the project lead on 15 December 2026. If ENTSO-E has not provided
original versions for the earlier years by the end of that day, final revised load is used and later replies do not
reopen the choice.
