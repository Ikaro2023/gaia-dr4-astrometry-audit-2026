I made 4 checks: `fit_hierarchical_profile` (lines 561–665), the `06b` p-value and Stouffer code, and the H1/H2 blocks of `06_locked_p3_results.json`. I did not open any `*r2_audit*` file or the parquet. Anything marked "not verified" below is an inference I did not check.

---

## Q1. Protocol integrity and bug-fix audit

**The Cholesky fix (06b) is legitimate.**
- `cho_factor(..., lower=True)[0]` returns a matrix with leftover values in the upper triangle. Using it as `L` gives the wrong covariance, so the fix is a real software bug fix and not a change to the analysis.
- The replacement `np.linalg.cholesky(S_1d + 1e-10 I)` is correct, and the script checks it with an assertion (`06b:49-51`).
- The null bootstrap now behaves as theory predicts. When the extra component sits on the boundary, the test statistic should be zero about half the time (48.7–50.8% observed) with a 95th percentile near 2.71 or lower (1.57–1.70 observed).
- Hypotheses, cohorts and real-data fits were not changed, and the old buggy columns are kept in the parquet.
- **Pre-registration validity survives the fix.** One caveat: the fixed bootstrap was run after unblinding. That is acceptable only because the fix is fully determined by the bug and the verdict did not move toward the hypothesis (it stayed INCONCLUSIVE).

**Bugs and problems found:**

1. **H2 is a degenerate fit and cannot be interpreted.**
   - Every H2 fit I saw has `tau_dex = 0.02`, which is exactly the lower bound `log(0.02)` (JSON lines 578, 725, 862). The H1 fits have τ ≈ 0.10–0.11.
   - Cause: in the errors-in-variables (EIV) branch, `tot_sd = sqrt(tau² + (b_eiv·sd_post)²)` (`06:608`). This lets the optimizer use a steep `b_R` to supply variance instead of τ. Slope and scatter are mixed together, which inflates `b_R`. A value of +2.45, i.e. σ ∝ R^2.4, is physically implausible.
2. **The S4b `b_R` p-value of 1.0 shows the optimizer failed.**
   - A p of 1.0 means the LRT was clipped to 0 (`06:635`, `max(0, …)`), so the null fit (b_R = 0) had a log-likelihood ≥ the "full" fit.
   - That can only happen if `res_full` stopped at a local optimum.
   - It also contradicts the reported estimate of +0.605 with CI [−0.67, 1.95]. Those numbers imply p ≈ 0.35, not 1.0.
   - The CI bisection uses that same faulty `ll_full` as its reference (`06:638`), so **every H2 CI and p-value is suspect**, including the headline p = 6.35e-7.
   - There are no multi-start fits and no check that `ll_full ≥ ll_null`.
3. **The profile grid cuts off its lower tail.** The 61-point grid integrates only within its range. Stars whose profile is flat down to the grid floor (see "7 ties at lower bound" in G-MATCH) are treated as having zero likelihood below the floor. That censoring bias affects τ and γ in a direction that depends on the data. It needs a sensitivity check that extends the grid floor.
4. **The EIV shrinkage factor κ** is computed from the marginal variance of one covariate and floored at 0.25. With correlated covariates (`R_PL` and `plx_PL`, or `col_span` and `G_span`) the correct κ is conditional. This is minor for H1 and matters for H2.
5. **Stouffer combination of mid-p z-scores (logic checked).**
   - Under the null, about 50% of stars have LRT ties at 0, giving p_mid ≈ 0.75 and z ≈ −0.674. Then E[z] ≈ +0.06 and Var ≈ 0.72, not 0 and 1.
   - Recalibrated, the result is (3.90 − 0.62)/0.85 ≈ **3.9**, so the effect is negligible. The gate statistic is fine.
   - **One risk I could not verify:** tie detection uses a ±1e-9 tolerance. If a real-data boundary fit returns a tiny positive LRT (e.g. 1e-6) instead of exactly 0, the bootstrap zeros stop counting as ties. That star then gets z ≈ 0 instead of −0.67, which inflates Stouffer z. Check how many real-data stars have `0 < lrt_obs < 1e-4`.
6. **The p_boot formula is correct.** It is (1 + #{≥}) / (B + 1), and the tie windows are consistent.

---

## Q2. Scientific interpretation

**Established:**
- A pre-registered, zero-overlap, deterministic pipeline.
- An excess astrometric-scatter amplitude that rises with `theta_R` across Miras: H1 γ ≈ +0.8 to +1.5, robust to colour covariates, O-rich-only, excluding binaries and the van Belle proxy.
- Specificity against red Cepheids.
- The locked verdict is **INCONCLUSIVE**, and that is binding.

**Not established:**
- That the excess is a **distinct two-dimensional sky-plane (geometric) component**:
  - CV ΔLPD(M3_SUM − M3_1D_AL) median is −0.002.
  - The permutation-null median LRT (0.208) is larger than the observed one (0.122).
  - Excluding binaries gives Stouffer z = 1.92.
- Any mechanistic radius scaling (H2): it is broken, see Q1 items 1–2.
- Scaling among unsaturated stars: γ = +0.46, p = 0.098. **This is the decisive control and it is null-ish.**

**Is the `col_span` artifact hypothesis refuted?** Only partly. It is refuted as a *linear colour-span confound*: the partial coefficient is −0.17 (p = 0.10) and γ survives. It is **not** refuted as a general chromatic or bright-star calibration artifact:
- The G-MATCH colour matching failed (col_span 2.10 vs 2.48).
- The effect is weakest in the unsaturated 2MASS subsample.
- Larger `theta_R` means brighter and nearer stars, which also means Gaia bright-star gating and window-class systematics.

**Why the population fit is strong while per-star nested CV is null:** they test different things.
- H1 and NEAR-vs-FAR regress the *total excess amplitude* on size.
- The nested M3_SUM vs M3_1D_AL comparison asks whether that excess has *2D structure beyond along-scan jitter*.
- `jit_sum` correlates with `theta_R` (ρ = 0.555) almost exactly as strongly as `sigma_2D_sky` does (ρ = 0.564), and `A1_al` correlates too.
- So `sigma_2D_sky` is mostly another measure of overall excess noise, and that noise scales with size and brightness.
- Classical explanations predict this without any new 2D component: convection-driven photocentre jitter (expected at a few to ~10% of R for AGB stars) and/or bright-star calibration errors.
- The `b_R` collapse in S4b: the 32 binary-like stars supply the radius leverage, and the fit itself is broken (τ pinned at its floor, LRT clipped to 0).

**DDRA ledger status:** **INCONCLUSIVE / PROVISIONAL — the size-scaled 2D-component claim is not supported.** It is not CONFIRMED (Gate 1 failed and the nested CV is null). It is not yet DEAD-END, because H1 survives several cuts. Promote it only if the unsaturated or faint subsample reproduces γ > 0 at a pre-registered threshold **and** nested CV favours 2D. The most likely classical reading is size- and brightness-correlated excess noise (photocentre convection and/or bright-star systematics).

---

## Q3. Mandatory verbatim caveats

1. "The locked intersection–union verdict is INCONCLUSIVE; Gate 1 (G-GEOM) and Gate 2 (G-MATCH) failed, and no post-hoc subset, slice, or binary exclusion may be used to override this."
2. "The bootstrap Cholesky correction (06b) was applied after unblinding; it altered only null simulation and not any real-data fit, but all per-star p-values and Stouffer statistics derive from the post-unblinding corrected run."
3. "All H2 radius-scaling results (b_R, b_d) are unreliable: the population scatter τ is pinned at its lower optimizer bound (0.02 dex) and the S4b fit returned LRT = 0 (p = 1.0) inconsistent with its own point estimate, indicating non-convergence of the full model."
4. "The θ_R scaling of σ_2D is matched in strength by total along-scan jitter (ρ = 0.555 vs 0.564), per-star nested cross-validation shows no preference for a 2D sky-plane component (median ΔLPD = −0.002), and the visit-block permutation null exceeds the observed median LRT; the result is therefore consistent with size/brightness-correlated excess noise rather than a distinct geometric 2D signal."
5. "In the unsaturated 2MASS subsample (N = 75) the scaling weakens to γ = +0.46 (95% CI [−0.01, +1.03], p = 0.098), so bright-star calibration systematics have not been excluded."
6. "Linear colour-span confounding is disfavoured but chromatic artifacts in general are not refuted, because the colour-matched G-MATCH arm did not achieve colour balance (col_span 2.10 vs 2.48) and was pre-declared underpowered (8–28%)."

**Before anyone cites H2 again:**
- Rerun `fit_hierarchical_profile` from several starting points, with the τ floor lowered (or reparameterised).
- Assert `ll_full ≥ ll_null` for every coefficient.
- Extend the grid floor.
- Recount the near-zero real-data LRT values.
