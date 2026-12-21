# Checklist before the repository becomes public

Checked on 17 December 2026, and scanned again for secrets on 21 December 2026. Joel John decided on 21 December 2026 to make the repository public, so that the co-authors can use it. Item 5 is done; the other items are still open.

## Already in order

- The ENTSO-E token does not appear in any commit, and no `.env` file was ever committed.
- The raw load, weather and GEFCom files are not committed, only checksums and derived tables.
- The frozen files match their checksums.

## To decide or do

| # | Item | Suggestion |
|---|---|---|
| 1 | No licence. Without one, others may read the code but not reuse it. | MIT for code, CC BY 4.0 for text and results |
| 2 | Every commit shows the author's private e-mail address. | Publish a clean copy without the history, or accept it |
| 3 | `AGENT_TASKS.md`, `docs/decisions/` and the pilot reports are working notes. They name the server, the ENTSO-E ticket, and state that the co-authors did not approve the protocol before the run. | Keep the decision notes, since the paper refers to dated decisions; co-authors should read them first. Remove the rest from the public copy. |
| 4 | ENTSO-E's replies to us are paraphrased in `docs/decisions/`. | Ask ENTSO-E, or shorten to what the paper says |
| 5 | The saved forecasts per seed (`results/*/months`, 19 MB) are not committed, but `verify_results.py` and part of the exploratory analysis need them. | Add them to the public archive |
| 6 | Small excerpts of provider data are included, for example gaps and flat runs of load in `reports/load_audit/`. | Check the terms of ENTSO-E and GEFCom2014 |
| 7 | A GitHub link can change or disappear. | Archive the release at Zenodo and cite its DOI in the paper |
| 8 | The tags `freeze-1` and `results-1` are evidence of the order of events. A clean copy loses them. | Keep the private repository; offer it to editors and reviewers on request |

Then replace the Data Availability Statement in `paper/manuscript.tex`.
