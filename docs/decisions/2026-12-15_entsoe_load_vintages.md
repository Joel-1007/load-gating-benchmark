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
- The migration date of item 6.1.A was not given, so it is not known how much of 2015-2025 the folder covers.
- The operator's day-ahead forecast stays a descriptive reference only, as the protocol already says.

## Open point for the protocol

The protocol says to use dated vintages if they can be obtained, and otherwise to use final revised load for all models.
It does not say what to do if they exist for only part of the period.
