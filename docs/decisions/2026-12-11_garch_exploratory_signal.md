# Decision note DN-1: exploratory GARCH(1,1) gate signal

**Date:** 11 December 2026
**Status:** draft for co-author review; not implemented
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
- **Invalid blocks:** in both estimation and filtering, a missing $\bar e_k$ contributes no likelihood term. The variance is carried forward as $\sigma_{k+1}^2 = \omega + (\alpha+\beta)\,\sigma_k^2$, its expected value. No error value is filled in. The number of invalid blocks is reported.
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

The delivery-day volatility is the hour-weighted mean:

$v^{G}_D = \sqrt{\big(n_1\,\sigma^2_{k^*+1 \mid k^*} + n_2\,\sigma^2_{k^*+2 \mid k^*}\big) / (n_1 + n_2)}$

Here $n_1$ and $n_2$ are the actual numbers of hours of day $D$ in each block. On a normal day these are 8 and 16; on a clock-change day they are 8 and 15, or 8 and 17, depending on the change.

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
- **$\alpha \approx 0$:** this makes $z^{G}$ nearly constant, so the configuration behaves like the constant-gate check. That is stated if it happens.
- **Non-positive variance** at any step of the recursion.

**Diagnostics** are reported as description only and are never used to change the specification. They are Ljung–Box tests on $\varepsilon/\sigma$ and $(\varepsilon/\sigma)^2$ at lags 7 and 14, and the training-period correlation between $z^{G}_D$ and $z_D$.

All series (France, Italy, GEFCom2014) are reported whatever their outcome. No fit, country or seed is left out because of its result.

## 7. Choices for reviewers to confirm

1. **Blocks ending at 08:00** rather than calendar days. This keeps the same information cut-off as the primary gate. Calendar days would leave the last 8 hours unused.
2. **A minimum of 21 of 24 hours** for a valid block.
3. **Constant mean with Gaussian quasi-likelihood,** and no other distributions.
4. **The hour-weighted delivery-day variance** (Section 4) rather than the one-step forecast alone. After standardisation the two give nearly the same ranking of days, because the two-step forecast is a monotone function of the one-step forecast.
5. **Missing blocks carried forward** by the expected variance, not imputed.
