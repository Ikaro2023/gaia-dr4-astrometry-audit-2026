**R1 verdict: MAJOR REVISION — do not freeze the current lock.** The exact `A2=0` nesting is a real improvement, but the present design still permits a hardware/photometry confound to satisfy the proposed confirmation rules. Several implementation claims also exceed what the inspected code establishes.

I made exactly three workspace inspections: one targeted code search, one code excerpt, and one JSON read. I did not execute the analysis or fetch or inspect any fresh-star astrometry. The hierarchical profile implementation was not available in these inspections; my comments on it concern the specification.

**1. Model and code findings**

- **`K_visit_FOV` is PSD, but “exact” describes its algebra, not the physical visit assignment.** Its blocks are correctly constructed as \(uu^\top\). However, lines 56–60 group observations by elapsed time from the **first observation of the current block**, not by successive gaps. Those are different definitions. Input sorting is assumed without assertion; empty input fails; invalid FOV values are not checked here. Lock chronological sorting, duplicate handling, valid FOV decoding, time units, and the precise visit algorithm. Require prespecified 1-day and 2-day sensitivity results.

- **The bare `cf_al` centering changes the fixed-effect model.** Line 76 subtracts its mean, but `X_fix` has no constant column. Generally,
  \[
  \operatorname{span}(X,c)\ne\operatorname{span}(X,c-\bar c\,\mathbf1).
  \]
  Therefore this is not merely numerical conditioning. Use the documented physical design column unchanged, or demonstrate an explicitly equivalent transformation preserving the complete fixed-effect column space. This matters before describing the model as an “exact 8p” model.

- **Hardware gates are not implemented in the inspected design.** Lines 91–94 add photometric threshold indicators. There are no hardware gate inputs. Moreover, gate indicators model offsets; they do not automatically account for gate-dependent residual variances, FOV interactions, or visit effects. The fixed 0.5-mas prior can also shrink an instrumental correction enough to leave residual structure for `A2`.

- **The nuisance prior depends on encoding.** Standardizing each column and assigning independent equal priors makes duplicate or highly correlated columns consequential: adding another representation changes \(XX^\top\). Hardware class encoding, reference category, rare-class rules, scaling, and interactions must be frozen. Arbitrarily adding all dummy columns is not innocuous under this prior.

- **Exact null inclusion is verified; global optimization is not.** Lines 186–210 retain the null solution and recompute its likelihood correctly. That prevents the previous fallback inconsistency. It does not establish that the alternative maximum was found. There are three local optimization starts, no convergence-status requirement, and no separate optimized `A1=0, A2>0` face. The interior lower bound on `A1` is \(10^{-4}\), whereas the specification permits zero. Define and evaluate relevant boundary faces and record convergence failures and upper-bound hits.

- **The REML rank fallback is unsafe.** Lines 120–128 add a ridge to \(X^\top S^{-1}X\) if Cholesky fails, while retaining the original parameter count and interpreting the result as flat-prior REML. This is not a valid general repair for a rank-deficient fixed design. Use rank-revealing factorization with a locked policy; unidentified mandatory columns should produce a declared failure, not a silently regularized likelihood.

- **CV is blocked by row count, not by visit, and is not visibly nested.** Line 216 can split a visit across train and test. The Gaussian predictive equations correctly include covariance across the split and uncertainty in fitted fixed effects; training-only nuisance scaling is also appropriate. But the resulting estimand can include prediction using another observation from the same instrumental visit. For the proposed robustness claim, hold out whole visits. No inner model-selection loop appears here: call this five-fold blocked CV unless an actual inner procedure is specified. Also replace silent skipped folds and `-1e6` sentinels with explicit invalid-result handling.

- **The inspected bootstrap uses `B=30`, not 100.** Lines 277–286 give a minimum reported `p_boot` of \(1/31=0.03226\). Thus **`p_boot < 0.01` is impossible in this implementation**. With the proposed `B=100`, it becomes possible only when no bootstrap replicate reaches the observed statistic. Production code may differ, but that remains unverified. Observed and bootstrap fits do use the same fitting functions here.

Source: [inspected model code](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/00_dev_calibrate_kvfov_model.py:50).

**2. Confounding is presently a confirmation blocker**

The JSON shows substantial imbalance **after pairing**:

| Covariate | Arm A SMD | Arm B SMD |
|---|---:|---:|
| Median G | −2.406 | −1.573 |
| Median BP−RP | +2.062 | +3.822 |
| Fraction G<8.8 | +2.563 | +1.695 |
| Gate crossings | Not reported | +2.492 |

These are not credible balanced comparisons. Pair counts of 42 and 54 do not repair lack of common support. A regression coefficient controlling for brightness can still depend almost entirely on extrapolation.

Source: [balance and synthetic results](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/03_p3v3_pre_unblinding_balance_power.json).

**Yes: require a mandatory hardware/common-support sub-gate.** Put it in G2 and reference it from the final confirmation rule. Do not retain “restricted brightness **or** hardware controlled”: that creates an analyst-selectable escape route.

Median `G>=8.8` alone is insufficient. A variable star can satisfy it while repeatedly entering brighter gate regimes. Match or restrict on the actual distribution of gate classes, gate transitions, brightness range, colour, and observing geometry. `frac_hw_gated` and `n_hw_gate_classes` discard which classes occur and with what frequency.

Freeze the matching algorithm before access. If hardware metadata are needed to instantiate matches, use a separate metadata-only stage with outcomes inaccessible. Insufficient overlap must return `INCONCLUSIVE_OR_CONFOUNDED`, not permission to substitute a more favourable regression.

**The radius problem is separate and equally serious.** First, `Qflg D/E` should not itself be called a saturation flag. The 2MASS documentation distinguishes photometric quality from read mode and saturation handling; E includes poor fits, failed fits, and inadequate frame detections. Check the **Ks-specific** quality and read flags rather than treating a whole JHK quality string as Ks evidence. [2MASS catalogue documentation](https://www.ipac.caltech.edu/2mass/releases/allsky/doc/ancillary/pscformat.html).

If 58/65 large stars have unreliable Ks-derived radii, merely deleting them leaves seven stars. The remedy is an independently defensible radius source with uncertainties, or a narrower claim. A van Belle proxy sharing the same compromised photometry is not independent validation.

Radius errors affect cohort membership, the amplitude ratio, and the G3 predictor simultaneously. They require a frozen measurement-error and selection-sensitivity analysis. **Widening the physical window to accommodate unknown radius bias does not solve this.**

**3. Thresholds, hierarchy, and interpretation**

- **The synthetic results do not establish whole-protocol power.** They establish performance for selected summaries under a favourable simulator. There is no demonstrated probability of passing G1∧G2∧G3, especially the restricted hardware comparison, radius validation, binary exclusion, and H2. One null realization with 65 stars cannot establish “exact null calibration.”

- **`LRT>2.71` is not a universal 5% threshold here.** Under `A2=0`, `ell2` is unidentified. The usual simple boundary-mixture justification cannot simply be assumed. Calibrate the implemented search empirically.

- **The conjunction is not intrinsically a multiplicity loophole.** Requiring correlated tests all to pass is conservative relative to allowing any one to pass. Nevertheless, Stouffer, summed LRT, and exceedance counts are largely repeated summaries of the same evidence, not three independent confirmations.

- **Summed LRT needs an influence condition.** Your archived outlier example is precisely the warning. Prespecify leave-one-star-out analysis, recalibrated identically under the null. Do not remove whichever star looks inconvenient after inspection.

- **Independent per-star bootstraps do not reproduce shared Gaia systematics.** Cohort calibration must address cross-star dependence through an explicit shared-systematics simulation or defensible grouping model. Calling Cholesky draws “exact” establishes sampling from the fitted covariance, not exact composite-null p-values.

- **10,000 combined draws have limited tail precision.** At \(p=0.001\), approximately ten exceedances are expected, giving roughly 32% relative Monte Carlo standard error. Use plus-one probabilities and a prespecified Monte Carlo uncertainty rule; a zero exceedance count must never become `p=0`.

- **CV zero is an arbitrary practical boundary.** A positive median and two-sided Wilcoxon significance do not directly establish a positive population median without distributional assumptions. Freeze the unit of analysis, tie handling, direction, and a scientifically useful predictive margin. Calibrate that margin before fresh outcomes are accessible.

- **`log10(sigma_2D)` is undefined at the exact null.** Exact zero estimates are expected and scientifically meaningful. Use a prespecified statistic defined at zero; an opportunistic pseudocount would reintroduce discretion.

- **The `[0.03,0.25]` window is not strong mechanistic evidence.** It may be a broad plausibility screen, but `0.25` cannot be justified as compensation for unknown Ks bias. Confirm whether the cited theoretical percentage refers to per-axis RMS, radial RMS, radius, or diameter: the code reports `sqrt(2)*A2`.

- **Nonsignificant controls do not establish specificity.** `emp_p_z>=0.01` and median CV≤0 do not bound an undetected control effect. Pooling 45 Cepheids with 15 SRVs can hide failure specifically in the red controls. Prespecify a meaningful upper bound on control amplitude or predictive gain, report both classes separately, and state when the SRV sample cannot support equivalence.

- **The acceleration filter is outcome-derived.** It avoids directly selecting on `sigma_2D/theta_R`, but its p-value comes from the same astrometry and can respond to the putative signal. Describe it as a prespecified astrometry-derived sensitivity, not statistically independent binary ascertainment. Recompute the entire filter in relevant simulations.

For G3, a 62-point curve is **not itself an exact hierarchical likelihood**. Profiling each star over nuisance parameters and then combining profiles generally differs from integrating the star-level likelihood under a population model. Freeze the actual population likelihood, intrinsic scatter, treatment of zero amplitudes, radius uncertainty, and inference calibration.

The grid ending at 3 mas also does not cover the individual fit bound of 5 mas. Use adaptive refinement and endpoint extension under a fixed rule. `UNBRACKETED` must prevent a claimed finite bound or confirmatory interval.

Finally, **H2 cannot contain a post-result “underpowered” exception**. Since angular radius combines physical radius and inverse distance, `b_R` and `b_d` need their covariance, predictor construction, and shared input errors assessed together. My recommendation is to make H2 secondary and restrict the main claim to a radius-associated 2D excess. If physical-radius mechanism confirmation is essential, both coefficients must remain mandatory, with failed identification or insufficient precision returning inconclusive.

**4. Six amendments required before SHA-256 lock**

1. **Freeze executable model semantics.** Correct the `cf_al` column-space issue; implement documented hardware inputs and encoding; define visit construction and 1-/2-day sensitivity; handle fixed-design rank explicitly; optimize boundary faces; lock failure rules. Verify these with synthetic inputs before freezing code hashes.

2. **Replace current G2 matching with a mandatory common-support rule.** Freeze matching variables, calipers, class-specific contrasts, maximum imbalance, minimum retained information, and positive-direction criteria. A candidate balance ceiling is absolute SMD≤0.10 on prespecified confounders, assessed alongside distributional overlap. Require the hardware-restricted contrast; no fallback “OR” analysis. Failure of support means inconclusive.

3. **Resolve radius validity before making radius-dependent confirmation possible.** Freeze a provenance-ranked radius source, band-specific photometric quality rules, uncertainty propagation, and cohort-misclassification sensitivity. Require independent validated-radius support for G3. Shared-input proxies are sensitivity analyses only.

4. **Calibrate the complete inferential procedure.** Freeze bootstrap counts, ties, probability transforms, seeds, combined-statistic construction, cross-star dependence treatment, and Monte Carlo uncertainty. Choose per-star replication sufficient for the actual thresholds. Simulate the full decision table under nulls and alternatives, including gate-dependent variance, chromatic structure, outliers, radius errors, and acceleration filtering.

5. **Replace ambiguous predictive and population tests.** Use whole-visit CV with explicit invalid-fold handling; define a positive predictive margin; use zero-safe amplitude contrasts; specify the hierarchical likelihood and adaptive profile rules. Test differences between dependent partial correlations with uncertainty, rather than accepting a bare ordering of point estimates.

6. **Freeze a complete decision table and claim ceiling.** Require every mandatory gate to be evaluable and pass for confirmation; require prespecified influence robustness. Make H2 either always mandatory or always secondary. Rename the negative category to `NO_DETECTED_2D_EXCESS` unless a valid upper bound excludes a prespecified scientifically relevant signal. Missing telemetry, poor overlap, unreliable radii, unbracketed inference, and computational failures must map to inconclusive.

**The decisive issue is identification:** the current fresh cohort may detect a 2D covariance component, but it has not yet demonstrated that the design can distinguish radius dependence from brightness, colour, hardware regime, and radius-proxy error. That distinction must be secured before unblinding.

No files were modified. The required project diary could not be written because this session has read-only filesystem access.