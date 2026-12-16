# Record: ENTSO-E's answer on historical load versions

**Ticket:** 9484061. Asked 14 December 2026; answered by the Transparency Platform team 15 December 2026.
**Status:** partly answered. ENTSO-E is still checking the earlier periods. No protocol change has been made.

## What ENTSO-E said (paraphrased)

| Question | Answer |
|---|---|
| Are earlier versions of actual load (6.1.A) kept? | Yes, the initial and the latest publication are kept. The REST API serves only the latest. |
| Can they be downloaded? | For periods after the data item moved to the platform's newer technology: yes, from the File Library folder `TP_Value_history`, which holds the initial publication, the publication at gate closure and the latest one. For earlier periods: not known yet. They are asking their IT provider and will reply. |
| Can archived day-ahead forecasts (6.1.B) include later updates? | Updates are technically possible. All versions can be viewed on the website but not downloaded. |

## What this means

- The load data downloaded by this project through the REST API are the **latest** versions.
- ENTSO-E's help page "Migration of Transparency Platform data items to a newer technology" (article 30195539966865,
  updated 16 January 2026, read 15 December 2026) lists **10 November 2025** for 6.1.A and 6.1.B. The column is headed
  "(Planned) Delivery date" and the page says dates may change, so the actual start in the folder still has to be checked.
- If that date holds, the folder covers at most the last 52 of the 731 test days, and no training or validation day.
- The operator's day-ahead forecast stays a descriptive reference only, as the protocol already says.

## Open point for the protocol

The protocol says to use dated vintages if they can be obtained, and otherwise to use final revised load for all models.
It does not say what to do if they exist for only part of the period.

## Second reply (recorded 15 December 2026)

ENTSO-E was told that the dataset has to be fixed on 22 December 2026. It answered (paraphrased) that extracting the
earlier versions by then is unlikely. The end of the first quarter of 2027 is more likely, and this is still to be
confirmed by its IT provider.

**Consequence under DN-3:** unless the files arrive by 22 December 2026, final revised load is used for all models, and a
later delivery does not reopen that choice.

**Wording for the paper:** original versions exist, but could not be provided before the dataset was fixed. The paper must
not say that no original versions exist.

## Third reply (16 December 2026)

ENTSO-E keeps the request open and will write once its IT provider has finished the technical investigation. No date was given.
This concerns only the secondary robustness check (DN-5, part B).
