# Results of the follow-up analyses (Study 2: diagnosis)

**Status: exploratory.** The analyses follow `PLAN.md` (committed 29 December 2026, before they were run). Rough versions of several numbers had been seen on 21 December. Nothing here changes the confirmatory result: **the hypothesis is not supported** (`results-1`).

**Run:** 29 December 2026, on the Mac. No model was trained. The frozen files are unchanged (`freeze.py --check`).

**How to reproduce:**
- `python followup_analysis/analyses.py FR|IT|GEFCOM` (about 4 minutes; the three datasets ran in parallel)
- `python followup_analysis/power.py`
- `python followup_analysis/combine.py`
- `python followup_analysis/figures.py`
- `python followup_analysis/write_results.py`

## Where this differs from the plan, or needs a note

1. **Regression baseline:** its hourly errors were not saved. They were recomputed with the frozen `gating.baseline` code, which is deterministic least squares. They reproduce the saved daily MAE of every test day to within 1e-9 (checked in the script).
2. **LightGBM:** its hourly forecasts were not saved. MAPE and peak-hour error cannot be computed without retraining, so those cells are empty. Its nMAE and skill come from the saved daily MAE.
3. **"Baseline MAE without holidays"** could mean two things, so both are reported:
   - without days that are holidays;
   - without days whose signal window contains a holiday.
4. **Power:** the bound in each resample is the resampled mean plus 1.645 times the bootstrap standard error of the observed data. This is how the plan specifies it. It approximates, rather than repeats, the protocol's 95th-percentile bound.
5. **The all-days part of the rule is a margin:** it is a non-inferiority margin (the bound must be below +1% of the control's MAE). So on all days a comparison can pass with no true improvement: 31-64% of resamples pass at an improvement of 0. The stress-day part passes 3-6% of the time at 0, as a 5% test should.
6. **Extra row:** Table 5a has an extra row for all days.
7. **Onset days:** these are defined on stress days of either kind. The plan says the publication check has 58 monthly rows, but the file has 57 (2021-04 to 2025-12).

## Main findings

**1. The base network is competitive.**
- France and Italy, all days: nMAE 2.13-2.16% for the no-gate network. LightGBM: 2.70-2.76%. The operators: France 1.93%, Italy 2.22%.
- Stress days: the operators are better than every network (France 1.89% against 2.07%; Italy 1.95% against 2.09%).
- Skill against repeating last week's load: 0.65-0.74.
- So the null result is not explained by a weak base model. The French operator is better throughout, and both operators are better on stress days.

**2. No test favours the gate; several favour the controls.**
- The real gate is worse than no gate in France on all days (DM p = 0.012) and on stress days (p = 0.004), and in Italy on stress days (p = 0.027).
- No comparison gives evidence for the gate. The three negative statistics (France against shuffled on stress days, Italy against shuffled on all days, US against signal-as-input on stress days) all have p > 0.16.

**3. The gate's structure costs accuracy; its signal adds nothing detectable.**
- The constant gate is worse than no gate in France (all days +1.3%, 90% interval 2.5 to 25.7 MW; stress +3.1%, 7.2 to 62.9 MW) and in Italy (all days +1.2%, 1.1 to 15.4 MW).
- Against the constant gate, the signal makes no detectable difference in France. In Italy on stress days it makes forecasts worse (+4.6%, interval 0.5 to 69.3 MW).
- In the US no difference is detectable.

**4. All models over-forecast in France and Italy.**
- France, all days: actual minus forecast is about -310 to -340 MW for every network.
- Italy: about -230 to -250 MW. On hot days the real gate (-573 MW) is further off than no gate (-410 MW), though the intervals overlap.
- US: small positive bias, larger on stress days (+3 to +4).

**5. What the signal measures.**
- **By season:** in France z is high on cold days (1.09) and low on hot days (-0.55). The two cancel, so the mean over stress days (0.06) looks like other days (0.04). In Italy z is near 0 on every kind of day. In the US it is raised on all stress days (0.86) and, less so, on other days (0.50).
- **Hard days:** z picks out the hardest 10% of days only moderately well. AUC: France 0.71, Italy 0.64, US 0.58. Within stress days it is 0.65, 0.74 and 0.47, but those top groups are only 6-13 days.
- **Holidays:**
  - Italy: every one of the 10% highest-z days has a holiday in its window. A holiday indicator alone explains R² = 0.58 of z.
  - France: 58% of the highest-z days, R² = 0.20. Month dummies alone explain 0.49, so in France z mostly follows the season.
  - US: 47% of the highest-z days, R² = 0.01.
  - Leaving out holiday days lowers the baseline's MAE from 1,930 to 1,828 MW (France) and from 1,740 to 1,556 MW (Italy).
- **An echo of past failures:**
  - Of the highest-z days, 86% (France), 95% (Italy) and 75% (US) fall 1-7 days after one of the baseline's worst 5% of days. Among all days the share is 22%, 18% and 25%.
  - The signal mostly repeats recent large baseline errors. Many of those are holidays: 10 and 17 of the 37 worst days in France and Italy.
- **Onset of stress spells:** no clear difference between first and later days. France, onset minus later: +20.9 MW (interval -34.6 to 79.8). Italy: -19.8 MW (-109.9 to 82.5). The intervals are wide.

**6. The design could detect only large effects.**
- The full rule (all 12 France/Italy comparisons pass) has almost no power up to a true improvement of 2% (≤ 0.2%). At 5% the power is 15%. It reaches 80% only at about 9.5%.
- A single stress-day comparison needs 3.5-8.5%.
- US: the full rule reaches 80% at about 6%.
- So the result rules out large benefits. It cannot exclude improvements of a few per cent.

**7. Epochs:** each configuration's own best epoch would change its validation MAE by at most 14 MW (France, signal as input, 1.1%). The shared epoch does not explain the result.

**8. The two US values reviewers may question.**
- **The R² drop** comes from one outlier. In the test period z reaches 21.6, on 30 August 2011, after the load collapse at the end of August. Clipping z to [-3, 3], or using its rank, gives R² = 0.061 instead of 0.001, still below the 0.077 without z.
- **Stress days are not harder for the US baseline**, even within a season. Hot stress days: 10.1, against 12.7 on other June-August days. Cold stress days: 9.7, against 10.6 on other December-February days. The no-gate network, by contrast, is less accurate on cold stress days (9.3) than on other winter days (7.6).

**9. Two checks reported as they stand.**
- The weather-forecast publication check covers 21 of 84 training months (from April 2021), and all validation and test months. Every month is ok, with a delay of 3.7-4.1 h.
- Stress-day counts change by at most 2 under the sensitivity cases.

## Figures

- `figures/z_by_group`: mean z by group, per dataset.
- `figures/z_timeline`: z over the test period, with holiday windows and stress days.
- `figures/power`: power of the full rule and of single stress-day comparisons.

## What this means, and does not mean

- The gate failed here for reasons these data show:
  - its structure costs accuracy;
  - the signal mostly echoes recent baseline failures and holidays, and in France the season;
  - the design could detect only large effects.
- None of this shows that gating cannot work in general, or that a different signal would work. Both are questions for the second study, with its own freeze and data nobody has seen.
