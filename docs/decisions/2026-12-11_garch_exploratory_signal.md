# Decision note DN-1: exploratory GARCH(1,1) gate signal

**Date:** 11 December 2026
**Status:** approved by co-author review (r1); not implemented
**Revisions:**
- r0, 11 December 2026: first draft.
- r1, 11 December 2026: after co-author review, Section 2 now states the recursion across missing blocks exactly, Section 4 defines the duration-weighted conditional variance $V_D$ explicitly and keeps the gate as $\sqrt{V_D}$, and Section 6 flags any fit with $\alpha + \beta \ge 1$ as non-stationary. All five choices were approved. Nothing else changed, and no data or results had been examined at either revision.
**Clarifies:** `gating_protocol_v3.tex`, Section "Networks", the sentence "A GARCH(1,1) volatility of $e_t$ as an alternative signal is exploratory."

This note does not change the primary design, the primary comparisons, the success rule or any frozen protocol element, and it does not create Draft 4. The primary gate remains $z_D$, the standardised standard deviation of the 168 hourly baseline errors ending at 08:00 on $D-1$. GARCH is not implemented during the data-feasibility pilot.

When this note was written, no baseline had been fitted and no baseline errors, validation results or 2024–2025 results existed.

## 1. Error series

- **Sign convention:** as in the protocol, $e_t = y_t - \hat y^{B}_{t \mid \tau(t)}$. A positive error means the load was above the baseline forecast (an under-forecast). The GARCH analysis uses the same stored hourly errors as the primary gate. They are never recomputed.
- **Daily blocks:** block $k$ covers the local-time hours in $(08{:}00$ on day $k-1$, $08{:}00$ on day $k]$. It has 23, 24 or 25 hours on clock-change days. The block ends at the same 08:00 cut-off as the primary window, so the GARCH input uses exactly the information the primary gate uses.
- **Daily mean error:** $\bar e_k$ is the mean of the available hourly errors in block $k$. A block is valid if at least 21 of its hours have an error, about the same share as the primary rule of 144 out of 168. Otherwise $\bar e_k$ is missing and is never imputed.
- **Why daily means:** hourly errors have strong within-day autocorrelation that a GARCH(1,1) model is not designed for. Daily means give one observation per issue day, which matches one gate value per delivery day.

## 2. Estimation (training data only)

- **Model:** constant mean and GARCH(1,1) variance, with Gaussian quasi-maximum likelihood and robust standard errors:
  $\bar e_k = \mu + \varepsilon_k$, and $\sigma_k^2 = \omega + \alpha\,\varepsilon_{k-1}^2 + \beta\,\sigma_{k-1}^2$.
  The constraints are $\omega > 0$, $\alpha, \beta \ge 0$ and $\alpha + \beta < 1$. There is no specification search: no other orders, no other distributions and no EGARCH or GJR variants.
- **Estimation sample:** all blocks ending from 1 January 2016 to 31 December 2022, which is every error before the validation year. For GEFCom2014 the sample runs from 1 January 2006 to 31 December 2008.
- **Separate fits:** France, Italy and GEFCom2014 are each fitted independently.
- **Frozen parameters:** $(\mu, \omega, \alpha, \beta)$ are estimated once and frozen through validation and test. The monthly network refits do not re-estimate them. After 2022 the variance recursion only takes in new valid blocks as they become available.
- **Invalid blocks.** No error is invented, interpolated or used as a residual for an invalid block. The same rules apply in estimation and in filtering:
  - **Normal update:** if block $k$ is valid, $\sigma_{k+1}^2 = \omega + \alpha\,\varepsilon_k^2 + \beta\,\sigma_k^2$, with $\varepsilon_k = \bar e_k - \mu$.
  - **Missing block:** if block $k$ is invalid, the variance advances by the model's expected-variance recursion, $\sigma_{k+1}^2 = \omega + (\alpha+\beta)\,\sigma_k^2$. This uses $\mathrm{E}[\varepsilon_k^2 \mid \mathcal F_{k-1}] = \sigma_k^2$ and involves no residual.
  - **Runs of missing blocks:** for $m$ consecutive invalid blocks, the expected-variance step is applied $m$ times, one block at a time.
  - **Resuming:** normal updating resumes from the first valid block after the gap.
  - **Likelihood:** an invalid block contributes no term to the likelihood.
  - **Logging:** every propagation is recorded with the block's end date, the country and the length of the run. Totals are reported for the estimation, validation and test periods.
- **Software:** Python `arch`, with the version pinned in `requirements.txt` when it is implemented.

## 3. Information available at issue time

At the issue time, 10:00 on $D-1$, the latest block available is $k^* = D-1$, which ends at 08:00 on $D-1$. The signal for day $D$ uses only $\bar e_j$ for $j \le k^*$, the frozen training parameters, and the frozen training mean and standard deviation from Section 4. No load observed after 08:00 on $D-1$ is used, which is the same cut-off as the primary gate.

## 4. Volatility estimate for delivery day $D$

The delivery day's local hours fall in two blocks:
- 00:00–08:00 on $D$ is in block $k^*+1$;
- 08:00–24:00 on $D$ is in block $k^*+2$.

Their variances are forecast from the information at issue time:

$\sigma^2_{k^*+1 \mid k^*} = \omega + \alpha\,\varepsilon_{k^*}^2 + \beta\,\sigma_{k^*}^2$ (one step ahead)

$\sigma^2_{k^*+2 \mid k^*} = \omega + (\alpha+\beta)\,\sigma^2_{k^*+1 \mid k^*}$ (two steps ahead)

Write $\hat h_{D,1} = \sigma^2_{k^*+1 \mid k^*}$ and $\hat h_{D,2} = \sigma^2_{k^*+2 \mid k^*}$. The **duration-weighted conditional variance signal** is

$V_D = \dfrac{n_1\,\hat h_{D,1} + n_2\,\hat h_{D,2}}{n_1 + n_2}$

Here $n_1$ and $n_2$ are the actual numbers of hours of day $D$ in each block. On a normal day $n_1 = 8$ and $n_2 = 16$, so $V_D = (8\,\hat h_{D,1} + 16\,\hat h_{D,2})/24$. On a clock-change day $n_2$ is 15 or 17.

$V_D$ is a weighted combination of the conditional variances of the daily-mean error blocks. It is not a direct forecast of the variance of the hourly errors.

The gate uses its square root, $v^{G}_D = \sqrt{V_D}$, so that it is on the same standard-deviation scale as the primary signal $v_D$.

The signal is standardised as in the protocol: $z^{G}_D = (v^{G}_D - \mu^{G}_{\mathrm{train}}) / \sigma^{G}_{\mathrm{train}}$. The mean and standard deviation are taken over network-training days (February 2016 to December 2022) and frozen.

**Eligible days:** a day is eligible if it is eligible in the primary analysis and block $k^*$ is valid. All GARCH comparisons use these common days.

## 5. Use in the network (exploratory configuration)

- **Configuration:** "GARCH gate", with $s_D = z^{G}_D$. Everything else is identical to the primary "Real gate": architecture, hyperparameters, number of epochs (as frozen on the 2023 validation year for the primary analysis), the same 10 seeds, monthly refits and a seed-ensemble mean.
- **No separate tuning:** nothing is tuned for the GARCH configuration.
- **What is reported:** MAE and RMSE on stress days and on all test days, and $\Delta_k$ against the ungated network and against the primary real gate, with week-block bootstrap intervals.
- **How it is labelled:** the results are labelled exploratory and kept out of the success rule. They cannot support or rescue the confirmatory hypothesis, and no exploratory result is described as confirmatory.

## 6. Failure handling and reporting

For every fit, all of the following are recorded:
- the optimiser status and message, and the number of iterations;
- the log-likelihood;
- the parameters with robust standard errors;
- $\alpha + \beta$;
- the starting values used.

**Procedure:**
1. **Fit** with the package's default starting values.
2. **If the fit does not converge,** retry with this fixed set of starting values, $(\alpha, \beta) \in \{0.05, 0.10\} \times \{0.80, 0.90\}$, and keep the converged fit with the highest likelihood. Every attempt is reported.
3. **If no fit converges,** the GARCH analysis for that series is reported as *not estimable*. There is no fallback to another specification.

**Problems that are flagged and reported, never fixed silently:**
- **A parameter at its bound,** meaning within $10^{-6}$ of zero, or $\alpha + \beta > 0.999$ (near-integrated).
- **$\alpha + \beta \ge 1$,** whether because the optimiser returns a value on the constraint or because the constraint is not enforced. Such a fit does not meet the usual covariance-stationarity condition, so it has no finite unconditional variance and its multi-step variance forecasts do not revert to a mean. It is flagged as **non-stationary**, kept, and reported. It is not dropped, refitted under a different specification or rescaled.
- **$\alpha \approx 0$:** this makes $z^{G}$ nearly constant, so the configuration behaves like the constant-gate check. That is stated if it happens.
- **Non-positive variance** at any step of the recursion.

**Diagnostics** are reported as description only and are never used to change the specification. They are Ljung–Box tests on $\varepsilon/\sigma$ and $(\varepsilon/\sigma)^2$ at lags 7 and 14, and the training-period correlation between $z^{G}_D$ and $z_D$.

All series (France, Italy, GEFCom2014) are reported whatever their outcome. No fit, country or seed is left out because of its result.

## 7. Choices for reviewers to confirm

1. **Blocks ending at 08:00** rather than calendar days. This keeps the same information cut-off as the primary gate. Calendar days would leave the last 8 hours unused. *Approved (r1).*
2. **A minimum of 21 of 24 hours** for a valid block, with the number of excluded blocks recorded. *Approved (r1).*
3. **Constant mean with Gaussian quasi-likelihood,** and no other distributions. *Approved (r1).*
4. **The duration-weighted conditional variance $V_D$** (Section 4) rather than the one-step forecast alone. After standardisation the two give nearly the same ranking of days, because the two-step forecast is a monotone function of the one-step forecast. *Approved with clarification (r1); the clarification is applied in Section 4.*
5. **Missing blocks:** the variance advances by the expected-variance recursion, with no residual invented, normal updating resumes at the next valid block, and every propagation is logged (Section 2). *Revised in r1; approved (r1).*
