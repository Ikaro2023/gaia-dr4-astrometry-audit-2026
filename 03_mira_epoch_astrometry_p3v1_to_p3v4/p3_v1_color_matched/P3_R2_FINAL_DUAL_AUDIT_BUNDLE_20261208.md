# IMMUTABLE DUAL BLIND AUDIT BUNDLE: Gaia DR4 P3 Color-Matched & Nested-REML Mira Study (2026-12-08)

- **UTC:** 2026-12-08T11:55:35Z
- **Strictly Classical:** Yes (zero quantum framing).
- **Pre-Unblinding Lock SHA-256:** `43e7e4763a7d584b6101dc17750b1232232d69b0a1fbb0645a14199dff9b5ae9`
- **Binding Governance Decision (ZERO OVERRIDES — 100% Unanimous Claude Opus + ChatGPT `gpt-6.1-sol`):**
  - **Locked Verdict:** **`INCONCLUSIVE`**
  - **DDRA Status:** **`PROVISIONAL / INCONCLUSIVE` (`DEVELOPMENT_REVIEW`)** — neither `CONFIRMED` nor `DEAD-END`.
  - **Key Audited Findings:**
    - `266/266` independent Gaia DR4 Golden-Sample stars (`20,611` matched transits, `>=31` transits/star, zero overlap with 42 old pilot stars).
    - **Gate 1 (`G-GEOM`, `NEAR_MIRA`, N=99):** `FAIL` (binomial `p<0.05` count = `12/99`, `p=0.00394 > 0.001`; recalibrated Stouffer `z=+3.87`, `p=5.5e-5`; excl-binary-like `N=78`: recal `z=+1.62`, `p=0.0526`, `5/78`; median nested CV `dLPD(M3_SUM - M3_1D_AL) = -0.002`; visit-block permutation null median LRT `0.208 > 0.122`).
    - **Gate 2 (`G-MATCH`, `Arm A1-Primary`, N=15 O-rich pairs, pre-declared underpowered at 8–28%):** `FAIL` (`HL dlog10(sig)=+0.641`, Wx `p=0.161`; `q25=0.000`; `HL dz=+0.534`, Wx `p=0.0555`; residual SMDs in `G`, `BP-RP`, `col_span`, `G-K`). Compact control specificity on `61 RED_CEPHEID` PASSED (`2/61`, CP95 upper `0.100 <= 0.20`).
    - **Gate 3 (`G-SCALE`, N=163 Miras):** Original single-start hierarchical fits had proven optimizer non-convergence (`S4b` null beat full fit; `tau` pinned at `0.02` floor; `S4a p=4.88e-8` broke to `0.0373` under ChatGPT's counterexample). Post-audit analytic-gradient multi-start extended-tail diagnostic (`08_post_audit_repaired_diagnostic.json`, asserting `ll_full >= ll_null`) yields interior `tau = 0.191 dex`: `H1 gamma(log10 theta_R) = +1.309` (`[0.709, 1.999]`, `p = 6.10e-5`), `S1a (+spans) = +1.282` (`p = 3.23e-4`, `col_span = -0.071`, `p = 0.62`), `S4a (excl bin) = +1.144` (`p = 2.56e-3`), `S3 (unsat 2MASS, N=75) = +0.526` (`[-0.218, +1.606]`, `p = 0.179`), `H2 b_R = +2.136` (`p = 6.06e-4`), `S4b (excl bin) b_R = +1.286` (`[0.107, 2.796]`, `p = 0.0353`).
    - **Honest Scientific Ceiling:** Linear `col_span`-only confounding is disfavored (`rho = -0.174`, `p = 0.027`), and total astrometric excess amplitude increases strongly with `theta_R` (`rho(sigma_2D)=0.564`, `rho(jit)=0.555`, `rho(A1_AL)=0.343`), but a distinct 2D sky-plane geometric convective signal beyond 1D along-scan/bright-star excess noise is NOT established (per-star nested CV null, unsaturated 2MASS `p = 0.179`).

## PART A — SHA-256 MANIFEST (`MANIFEST_P3_COLOR_MATCHED.sha256`)
```text
43e7e4763a7d584b6101dc17750b1232232d69b0a1fbb0645a14199dff9b5ae9  P3_COLOR_MATCHED_PREREG_LOCK.json
4ff46e5d35ef9d022b356df116e8fda2a33fa6488bfcb9d68ee08b8f5c8ebaff  02b_blind_enriched_metadata.parquet
e7573d7cba523ee2024c3653ef86cd5ba0cadca7132a9f5ebbac085dd0c55f3d  05_locked_merged_transits.parquet
0a397bf652be37f4c642835a3b413600dbcef451a7bf507d1cf8fece14520dd1  06_run_locked_color_matched_p3_analysis.py
26a1d2926b7a4a3b8c3b2565651c4368e8997aed43fa2b23287f9e42e188927a  06b_fix_bootstrap_cholesky_bug_and_recompute.py
ec68bc580ed1ca5a11ebd8e65ed3dec67e333c12f872a4cf73eefb73ea800d89  06_per_star_reml_cv_bootstrap.parquet
9a3e2ae35495260ad39e612f9a0cccb72f3cdac24d5a9e7ba526bd1798653dc6  06_profile_reml_curves_61pt.npz
22ab15220a26abe6171391740640d6d533d8bea5c3f0be7a977c4a5380c46a38  06_locked_p3_results.json
f56fe65139d1a6b5239c7785de037510f8d355e0c0d9ac9da6c01c593379d836  08_post_audit_repaired_diagnostic.json
ccb2157e2ec628cdddaebc6e638afe37e8e6bed7cca47752835fee39180a168e  fig_p3_color_matched_reml_audit.png
```

## PART B — VERBATIM R1 PRE-UNBLINDING REVIEW (CLAUDE OPUS)
# Blind Pre-Unblinding Review: Gaia DR4 P3 Mira Convection Test

**Verdict:** Not ready to lock. The design is much improved, but six issues would each invalidate a PASS:

1. Arm definitions leak astrometry through the parallax cuts.
2. 1D vs 2D is a non-nested horse race.
3. `M3_SHUFFLE` is a strawman null.
4. ΔLPD confounds detection SNR with amplitude.
5. Binaries and convection have the same 1/d scaling.
6. Unresolved-neighbour photocentre motion (variability-induced mover, VIM) is unmodelled.

Fixes are below.

---

## Q1. Remaining confounds in Arm A1 and Arm C

**Q1a. Can gates fake G-GEOM directly?** Not by themselves.
- Gate, window-class, CTI and chromatic-LSF errors are scalar shifts in the instrument AL frame. They project as `+δ` regardless of ψ, so they favour `M3_1D_AL`.
- They can fake `cos Δψ` structure in two ways.
  - **Aliasing.** With 25–70 transits, a Mira's G(t) period can beat against the star's scanning-law ψ(t) pattern (precession harmonics near 63 d, 1 yr). A G(t)-driven scalar offset can then correlate with `cos(ψ_i − ψ_j)` by chance. Only a per-star calibrated null fixes this (see Q2c).
  - **VIM / blending.** A constant neighbour plus a 2.4-mag variable gives a photocentre moving along a sky-fixed line in step with G(t). That is genuinely 2D and sky-fixed, and fakes G-GEOM outright.
- Lock fix: add VIM terms to the mean of every model from `M2_full` up:
  `dG·sinψ, dG·cosψ, dcol·sinψ, dcol·cosψ`
  These also absorb pulsation-locked envelope asymmetry, which is not convection and should be separated anyway.

**Q1b. Can brightness fake G-MATCH?** Yes, through SNR.
- NEAR is 0.68 mag brighter, so it has smaller per-transit σ_AL. ΔLPD is a detection statistic, so an identical true σ_sky yields a larger ΔLPD for NEAR. The ΔLPD endpoint in G-MATCH is confounded by construction.
- Fixes:
  - Make the primary endpoints amplitude-based (see Q4).
  - Replace `med_G` as a covariate with a precision covariate: `log σ_AL,pred`, the median over transits of the published Gaia per-CCD AL precision curve evaluated at G(t). This is photometry-only.
  - Add gate-exposure covariates and require balance (|SMD| < 0.25) before lock: `frac(G(t) < 11)`, `frac(G(t) < 8)`, and `n_gate_crossings`.

**Q1c. The bigger hidden confound: Mira subtype.**
- At matched G, a 2.43× θ_R ratio means K is about 1.9 mag brighter for NEAR. So G−K is roughly 1.2–1.9 mag redder for NEAR, more if FAR is more extincted. `med_bprp` 5.36 vs 4.81 confirms this.
- Matched NEAR Miras are therefore systematically longer-period, dustier, higher mass-loss, and possibly C-rich. Those properties plausibly change envelope asymmetry, dust photocentre, and Gaia LSF mismatch (BP−RP > ~3 is outside the chromaticity calibration, so both arms are extrapolated, NEAR further).
- Lock:
  - Report balance on `log P` (Gaia LPV period), `G−Ks`, and the C-star flag.
  - Add `log P` and the C/O flag to the Arm A2 regression and to Arm C.
  - Run a sensitivity analysis restricted to O-rich stars only.
- In Arm C, `log θ_R ≈ const + 0.2755(J−K) − 0.2K`. With `med_G` controlled, β(log θ_R) is identified almost entirely from G−K, which tracks dust and extinction rather than size. This is a second reason to swap `med_G` for `log σ_AL,pred`.
- Never include both G and G−K alongside θ_R; they are near-collinear.

**Q1d. Blindness leak in arm definitions (critical).**
- `plx ≥ 0.65` and `plx ≤ 0.40` are astrometric outputs. Any Gaia parallax (DR3 data are a subset of DR4) is noisier for stars with large photocentre jitter, which is exactly the outcome being tested. The selection is therefore correlated with the outcome.
- Lock fix:
  - Define NEAR/FAR from a non-astrometric distance, e.g. the Whitelock+2008 K-band PL relation with the Gaia photometric period: `M_K = −3.51(log P − 2.38) − 7.25`.
  - Keep θ_R as the size variable.
  - Re-run the Hungarian matching on this basis.
- Document `ipd_frac_multi_peak` and `astrometry_origin` as outcome-adjacent selection, applied identically to all arms.

**Q1e. θ_R quality.**
- NEAR Miras with θ_R ≳ 1 mas have Ks ≈ 2–3, which is in the 2MASS saturated regime (ph_qual typically D/E, σ ~ 0.2–0.3 mag).
- Single-epoch K also varies by 0.4–1 mag over the pulsation cycle.
- Kervella+2004 is a dwarf/subgiant SBCR, and the J−K clip at 2.5 truncates dusty Miras.
- Lock:
  - Propagate `σ_logθ ≥ 0.10 dex` per star.
  - Pre-register a giant/Mira SBCR sensitivity analysis (e.g. van Belle-type V−K relation).
  - Use errors-in-variables in G-SCALE. Otherwise attenuation will push the slope below your 0.5–1.2 window even if the hypothesis is true.

---

## Q2. Modelling traps

**Q2a. 5p degeneracy and the 1D/2D asymmetry.** Both concerns are real, in opposite directions.
- The 2D kernel is AL = sinψ·x(t) + cosψ·y(t) with x, y independent Matérn processes.
  - At long ℓ, x and y become constant plus linear, which is exactly the position and proper-motion columns.
  - At ℓ ≈ 100–400 d they partially absorb the parallax ellipse.
- The 1D long-ℓ component is a scalar AL offset or trend, which is not in the 5p span. So 1D buys real new freedom at long ℓ, while 2D buys redundant freedom plus parallax leakage.
- Fixes, all locked:
  1. **Use REML for hyperparameters**, with 5p plus acceleration as flat fixed effects. Here Σ = K + j²I + diag(s²) + X_n S_n X_nᵀ, with nuisance columns marginalised under Gaussian priors:
     `log L_R = −½[rᵀΣ⁻¹r + log|Σ| + log|XᵀΣ⁻¹X|]`
     This equals evaluating the GP in the space orthogonal to the fixed effects, which removes the asymmetry.
  2. **Add acceleration terms** `½(t−t₀)²·sinψ, ½(t−t₀)²·cosψ` to every model's mean.
  3. **Cap ℓ**: primary ℓ ∈ [20, 600] d (about baseline/3.3); sensitivity ℓ ≤ 1200 d.
  4. **Report the parallax shift** `Δϖ(M3 − M2)/σ_ϖ` per star. Flag stars where |Δϖ|/σ_ϖ > 2 as degenerate.
  5. **Replace the weak ridge (λ = 1e-4)** with physical Gaussian priors on nuisance terms, e.g. N(0, 0.5 mas²) per standardised column, marginalised analytically.
     - This also fixes a fold pathology: a gate indicator that is constant within the training folds but varies in the test fold.
     - Under the current scheme it gets an essentially arbitrary coefficient and a garbage prediction.

**Q2b. Non-nested comparison (most important structural fix).**
- 2D-only vs 1D-only is a horse race. A star with both instrumental scalar noise and real sky jitter can go either way.
- Lock the nested model:
  `M3_SUM: K = A₁²·k₃/₂(Δt; ℓ₁) + A₂²·k₃/₂(Δt; ℓ₂)·cos Δψ + j²I`
- The sky endpoint is then `ΔLPD(M3_SUM − M3_1D_AL)`, and the sky amplitude is `σ_sky = √2·A₂` from `M3_SUM`. With A₁ estimated, the sky term must explain variance beyond any scalar AL process.
- Keep `M3_2D_SKY` vs `M3_1D_AL` as a secondary analysis.

**Q2c. `M3_SHUFFLE`.**
- PSD: yes. The Gram matrix of unit vectors (cos a, sin a) is PSD, and Schur's product theorem gives PSD for the Hadamard product with k(Δt).
- Fairness: no. Gaia visits are clusters of transits with nearly identical ψ (FoV pairs ~106 min apart, consecutive spins). A global permutation assigns random angles within visits, destroying short-lag coherence.
  - Any short-lag-correlated residual, including purely 1D instrumental noise, is then fit better by the unshuffled 2D kernel, which keeps cos Δψ ≈ 1 within visits.
  - So "2D > SHUFFLE" is near-guaranteed and carries no information.
- Note that cos Δψ is invariant to global rotation and reflection, so no rotation-type null exists.
- Replacement (primary null) is a **per-star parametric bootstrap**:
  1. Fit `M3_1D_AL`, with the full mean including VIM and acceleration, on all data.
  2. Simulate B = 200 datasets `y* ~ N(Xβ̂, K̂_1D)` on the real t, ψ and s.
  3. Rerun the entire pipeline on each, including multi-start and CV.
  4. Compute `p_i = (1 + #{ΔLPD* ≥ ΔLPD_obs})/(B + 1)` and `z_i = Φ⁻¹(1 − p_i)`.
- This calibrates aliasing, gate-driven structure and per-star SNR in one step.
- Secondary null: **visit-block permutation**. Define visits as transits within 4 d, assign each visit a common ψ, and permute ψ at the visit level. This preserves within-visit coherence.
- If any shuffle is kept, lock the seed aggregation rule (mean of ΔLPD across seeds, not log-mean-exp, or vice versa).

**Q2d. Arm A1 primary endpoint.**
- `ΔLPD(M3_2D − M2_full)` is non-specific: any correlated residual wins it. Demote it to secondary.
- Primary: paired difference in `log σ_sky` from the hierarchical model (Q4).
- Co-primary: paired difference in the bootstrap-calibrated `z_i` for `M3_SUM − M3_1D`.

**Q2e. Determinism.**
- Bit-reproducibility is not optimality; the 12.36 LPD drift indicates multimodality.
- Lock:
  - Grid of 4(log A) × 8(log ℓ, log-spaced over [20, 600]) × 3(log j), with L-BFGS-B from the top 5.
  - Log the top-2 optima. Flag a star if they are within 1 nat but A differs by more than 2×.
  - Fix `log A ≥ log(0.003 mas)`.
  - Set `OMP_NUM_THREADS = MKL_NUM_THREADS = OPENBLAS_NUM_THREADS = 1` and `MKL_CBWR=COMPATIBLE`, use float64, and pin and hash library versions. Threaded MKL on Windows is not bit-reproducible.
- CV LPD: lock it as the **joint** block predictive density `log N(y_test | μ*, Σ*)`, with full conditional covariance and hyperparameters re-fit per training fold. Do not use a sum of pointwise terms.

---

## Q3. Binary vs convection

Distance scaling cannot discriminate. Binary photocentre amplitude is `α = ϖ·a·(B − β)`; convection is `σ ≈ c·R·ϖ`. Both scale as 1/d, so a NEAR/FAR difference alone is uninformative about mechanism. What does discriminate:

1. **Timescale (physics-forced).**
   - R_Mira ≈ 1.5–3 au, so a_min ≳ 2.5R ≈ 4–7 au, so P_orb ≳ 5–12 yr (M_tot ≈ 2.5 M☉).
   - That is at or beyond the DR4 baseline, so Mira binaries appear as acceleration or jerk, not as ℓ ≲ 1 yr Matérn power.
   - Convection timescales (3D RHD, e.g. Chiavassa+2018) are months to about a year.
   - With acceleration terms in all means and ℓ ≤ 600 d, binaries are largely absorbed by the mean.
   - Sensitivity runs: add jerk terms, and use ℓ ≤ 1200 d.
2. **Amplitude ratio.**
   - Convection predicts `σ_sky/θ_R ≈ 0.03–0.12` (3D RHD photocentre scatter of a few to ~10% of R).
   - Binaries give `α/θ_R ≈ (a/R)(B − β) ≳ 0.5`, e.g. 1.5 mas at 1 kpc.
   - Pre-register: stars with `σ̂_sky/θ_R > 0.3` or a significant acceleration (calibrated p < 0.01) are binary-like. All primary tests must pass both including and excluding them.
3. **Shape.**
   - Binaries (~10–30%) move the tail; convection (>80% of Miras) moves the bulk.
   - Primary paired statistic: Hodges–Lehmann shift.
   - Additional locked condition: the paired difference at the lower quartile must be > 0, with a bootstrap CI excluding 0.
4. **R vs d separation (Arm C).** Fit `log σ = b_R·log R + b_d·log ϖ_PL + …`, with `R = θ_R/ϖ_PL` and errors-in-variables.
   - Convection predicts `b_R ≈ 1`, `b_d ≈ 1`.
   - Binaries predict `b_R ≈ 0`, `b_d ≈ 1`.
   - Instrumental effects predict both ≈ 0.
   - Lock "b_R > 0 with p < 0.005" as a G-SCALE condition. This is the only test that separates convection from binarity.
5. **Specificity caveat.**
   - Classical Cepheids have >50% binary fraction, and BP−RP ≥ 2.2 implies heavily reddened, crowded disk fields, which raises VIM risk. Specificity can fail for reasons unrelated to Miras.
   - Apply the same VIM, acceleration and calibrated-z machinery.
   - Make the criterion one-sided: flagged if p_i < 0.01. Pass if at most 6 of 61 are flagged (Clopper–Pearson 95% upper bound ≈ 0.20).
   - Calling this test "two-sided" is incoherent, so drop that label.
6. **`M1_kepler`.**
   - Fitting a Keplerian per CV fold is ill-posed.
   - Replace it with a full-data diagnostic: a Keplerian restricted to P ∈ [P_min(R), 3×baseline], compared by REML evidence against acceleration-only.
   - Use it for flagging only, not as a gate.
   - DR4 NSS solutions and Hipparcos–Gaia proper-motion anomaly are outcome-correlated (convective noise inflates them too). Allow them only as post-lock secondary diagnostics.

---

## Q4. Lock adjustments

**Gate redefinitions**

- **G-GEOM (NEAR_MIRA)**
  - Pass if either: the Stouffer combination of the per-star `z_i` for `M3_SUM − M3_1D_AL` gives p < 0.001, or the count of stars with p_i < 0.05 exceeds the Binomial(N, 0.05) critical value at α = 0.001.
  - Also required: the median of `σ̂_sky/θ_R` must fall in [0.02, 0.15].
  - Delete the ad hoc "median ΔLPD > 2" and "≥ 70% positive" rules. They are uncalibrated and unpowered.
- **G-MATCH (A1-Primary, one arm only)**
  - Primary: paired Hodges–Lehmann shift in `log σ_sky` > 0, Wilcoxon p < 0.01, using the precision-adjusted estimate.
  - Co-primary: paired `z_i`, Wilcoxon p < 0.01.
  - A1-Tight: same sign only. A2 and Arm B are descriptive. N(NEAR_SRV) = 11 cannot carry a gate.
  - Exactly one primary arm. Multiple arms are forking paths unless ranked now.
- **G-SCALE (Arm C, all N, no ΔLPD > 0 subset, no +0.01 floor)**
  - Hierarchical model:
    1. Per star, compute the REML profile `ℓ_i(log A₂)` on 61 grid points over [0.003, 3] mas, maximising the other hyperparameters.
    2. Population model: `log A₂,i ~ N(x_iᵀγ, τ²)`, with x_i = [1, log θ_R (EIV), log σ_AL,pred, med_bprp, log P, C-flag, log n_tr].
    3. Integrate each star on the grid and estimate γ by maximum likelihood, with profile-likelihood CIs.
  - This handles non-detections properly.
  - Pass: `γ_logθ > 0` with p < 0.005 and 95% CI overlapping [0.5, 1.5], and `b_R > 0` from Q3.4.
  - Move `G_span` and `col_span` to sensitivity: amplitude scales with size and period, so controlling for it over-controls.
- **Alpha levels.**
  - The three gates are ANDed, which is an intersection-union test: family-wise error ≤ the per-gate α. No correction is needed.
  - Replace p < 1e-4 with 0.005. It currently buys false-negative risk, not rigour.

**Decision table: three outcomes, not two**

- **PASS:** all gates pass, robust to inclusion or exclusion of binary-like stars.
- **FAIL (evidence against):** G-GEOM fails, and an equivalence test shows the upper 95% bound of the population `σ_sky/θ_R` is below 0.03 (the convective prediction floor).
- **INCONCLUSIVE:** everything else, including the case where the power analysis below shows < 80% power.

**Power analysis before lock, with zero data access**

- Use the public Gaia scanning law (GOST / commanded scanning law) for t_i and ψ_i, and `σ_AL,pred(G(t))` for noise.
- Inject 2D Matérn signals at `c = σ_sky/θ_R ∈ {0.03, 0.06, 0.10}` and `ℓ ∈ {60, 200}` d, plus 1D instrumental noise and a 15% binary population.
- Run the full pipeline and gates, then lock the resulting power table.
- If power at c = 0.06 is below 80% for G-MATCH, either redesign now or pre-declare that a non-pass is INCONCLUSIVE.

**Data-handling rules**
- Lock the DR4 release and table identifiers.
- Minimum transits after fetch: ≥ 25. If either star in a pair fails, drop both.
- Numerical failure: if Cholesky fails after diagonal jitter up to 1e-8, set z_i = 0. Do not drop the star.
- No re-matching after fetch.
- Lock the exclusion list (the 42 pilot stars) and its hash.

**Hash manifest**

The SHA-256 should cover:
- source_id lists per arm and pair
- pipeline code and pinned environment (`pip freeze`, BLAS configuration)
- grid definitions and bootstrap B and seeds
- priors
- this decision table
- input photometry file hashes

A locally stored hash proves nothing to a third party. Externally timestamp it, e.g. an OSF registration, an RFC-3161 timestamp, or a public git tag, before fetching anything. That is your call, since it publishes the plan.

With these changes, a PASS cannot be attributed to the main identified alternatives (gating/aliasing, VIM, SNR, binaries, 5p leakage, null strawmanning). A FAIL is interpretable because power was fixed in advance, and an equivalence bound separates "no effect" from "can't see it".


## PART C — VERBATIM R1 PRE-UNBLINDING REVIEW (CHATGPT gpt-6.1-sol)
**I would not sign this lock yet.** It is a useful test of angularly coherent photocenter variability, but it does not yet identify convection. Neither geometric preference nor angular-radius scaling uniquely excludes instrumental effects or binaries. No observational protocol is immune to criticism; a defensible lock must specify those limits.

**1. Remaining confounds: yes, they can fake both gates.**

Your premise that nonlinear chromaticity must favor a time-only AL GP is false. Calibration residuals can depend jointly on time, color, field of view, detector configuration and scan direction. They can therefore favor the sky kernel. Gaia’s image calibration explicitly involves color, attitude and geometric calibration. [Gaia mission paper](https://doi.org/10.1051/0004-6361/201629272)

Lock these changes:

- **Make A1-Tight the confirmatory matched arm**, conditional on adequate simulation-based power; otherwise declare the matched analysis underpowered. Freeze matching using standardized distances, deterministic tie-breaking and a published pair list. Require absolute standardized mean differences below **0.10** for each matching covariate; report distributions and overlap, not AUC alone.
- Use **actual gate/window/FoV metadata**, where available, rather than treating nominal magnitude thresholds as observed gate assignments. Freeze an instrument model containing configuration offsets and configuration-by-color terms. Include a prespecified sensitivity restricted to stars whose observations share a stable configuration; define eligibility without residuals or GP scores.
- Include pulsation period, sky position/scanning coverage, crowding and photometric uncertainty in the confounding assessment. A brightness regression cannot repair absent overlap.
- **Calibrate the complete decision rule through injections** at the actual observing times and angles: chromatic-only, configuration-dependent, binary-only and convection alternatives. Preserve time–angle coupling and refit every model. Lock the simulation generator before inspecting outcomes.

Two foundational corrections:

1. Your cohort uses `plx`; therefore “100% photometry and 2MASS only” and “zero astrometry” are inaccurate unless that variable has a non-astrometric provenance. State exactly which historical catalog astrometry was used. Historical-parallax selection can itself select on photocenter-contaminated estimates.
2. **The 2MASS quantity is a radius proxy, not an independently validated Mira radius.** Kervella’s cited 2004 calibration concerns dwarfs/subgiants, with restricted spectral validity; it does not establish applicability to these extreme Miras. Single-epoch phase, dust, extinction, saturation and color clipping require explicit treatment. Verify the exact coefficient source and photometric system before locking. Otherwise call the endpoint **scaling with an IR surface-brightness proxy**, and remove the asserted physical slope range. [Original calibration](https://arxiv.org/abs/astro-ph/0404180)

**2. Modeling traps: substantial, but fixable.**

**Mean fitting is not marginalization.** Substituting ridge-GLS coefficients into a Gaussian likelihood gives a penalized profile objective, not automatically a marginal likelihood. Choose and implement one precise treatment throughout.

For example, integrate nuisance coefficients under proper Gaussian priors. For flat-prior astrometric coefficients, use the corresponding restricted likelihood:

\[
\log L_R=-\tfrac12\left[
y^\top Py+\log|K|+\log|X^\top K^{-1}X|
+(n-p)\log(2\pi)
\right],
\]

\[
P=K^{-1}-K^{-1}X(X^\top K^{-1}X)^{-1}X^\top K^{-1}.
\]

Apply this after incorporating proper-prior nuisance terms into the covariance. Do not compare REML objectives across different fixed-effect spaces as model evidence; compare their held-out predictions.

**Predictive scores must include mean uncertainty.** With flat-prior mean coefficients, the held-out covariance includes

\[
V_* =K_{**}-K_{*T}K_{TT}^{-1}K_{T*}
+H(X_T^\top K_{TT}^{-1}X_T)^{-1}H^\top,
\quad
H=X_*-K_{*T}K_{TT}^{-1}X_T.
\]

Lock **joint held-out block log density**, including measurement noise, rather than an unspecified sum of marginal densities. Hyperparameter plug-in uncertainty remains; integrate it or calibrate its consequences through simulations.

**Long-timescale degeneracy is real.** Sky GPs overlap position/proper motion and can overlap annual parallax over finite sampling. Equal hyperparameter counts do not imply equal flexibility after fitting 5p. Lock:

- identical amplitude/timescale priors and bounds;
- injections containing parallax, proper motion, acceleration and annual instrumental terms;
- a sensitivity fitting common acceleration terms in both competing means;
- reporting of boundary hits, recovered parallax bias and amplitude–timescale uncertainty.

Do not “orthogonalize away” astrometry without acknowledging that this changes the astrophysical signal being tested.

**Shuffle:** your PSD argument is correct. Its inferential interpretation is not: unrestricted permutations destroy Gaia’s time–angle structure and are not an exchangeable null. Keep shuffle as a descriptive stress test. Use scan-preserving simulated nulls for confirmatory calibration.

**Primary A1 endpoint:** yes, use

\[
D_s=\mathrm{LPD}_{\rm SKY,s}-\mathrm{LPD}_{\rm AL,s},
\qquad
\delta_p=D_{\rm near,p}-D_{\rm far,p}.
\]

Keep SKY–M2 as secondary evidence for correlated variability.

Also lock training-only centering/scaling, nuisance-column construction, fold boundaries and rank-deficiency handling. Group observations belonging to the same transit. With 25 transits, your nuisance model can consume most training degrees of freedom.

Finally, define \(k=A^2r_\ell\) explicitly. Then \(\sqrt2 A\) is the RMS two-dimensional displacement for independent isotropic coordinate processes, **not** the AL RMS.

**3. Binaries: a decisive unresolved alternative.**

An orbit scales as \(a_{\rm photocenter}/d\); stellar angular radius scales as \(R/d\). Consequently, **radius scaling and sky geometry together still do not identify convection**. Convection-induced photocenter variability is physically plausible, but that does not make these signatures unique. [AGB photocenter simulations](https://arxiv.org/abs/1808.02548)

Add a common instrumental baseline \(B\) and compare:

\[
B+\mathrm{Kepler},\qquad
B+\mathrm{skyGP},\qquad
B+\mathrm{Kepler}+\mathrm{skyGP}.
\]

The relevant convection-compatible endpoint is the GP’s predictive gain **after allowing orbital motion**. Freeze orbital period/eccentricity priors, search completeness and physical regularization. A vague “mild Thiele–Innes ridge” is insufficient and can artificially handicap binaries.

For every simulation, include long-period orbital arcs and acceleration. If the observing baseline cannot distinguish them from stochastic motion, label the result **unresolved sky motion**.

Lock \(\ell/P_{\rm puls}\) as a secondary diagnostic with explicit predictive distributions. Neither a fitted timescale nor a broad population shift is mechanistic proof. The proposed “10–30% binaries versus >80% convection” discrimination has no established basis in this selected sample; remove those percentages as decision premises.

**4. Exact lock changes required for sign-off**

- **Separate outcomes:** protocol-valid positive, protocol-valid non-detection, and inconclusive/model failure. Failure of an ambitious conjunction does not establish absence of convection.
- Use one confirmatory geometric endpoint, the paired \(\delta_p\) endpoint, and an **all-star hierarchical amplitude-scaling model**. Treat successful conjunction as an intersection–union claim; apply Holm correction to any separately claimed discoveries. Tight/loose arms are overlapping sensitivities, not replications.
- Remove outcome-selected scaling as confirmatory. Remove the arbitrary \(\log(\hat\sigma+0.01)\) OLS endpoint. Propagate amplitude and radius-proxy uncertainty and amplitude boundary mass in the hierarchical model. Partial Spearman is sensitivity evidence, with its residualization and resampling algorithm explicitly frozen.
- Wilcoxon signed-rank does not generally test a median without symmetry assumptions. Specify that assumption or use an exact sign test for directional prevalence; report effect estimates and intervals. Resample stars/pairs, never folds as independent replicates. Address shared sky/calibration dependence through prespecified spatial clustering or simulation.
- Specificity needs uncertainty: for \(k\) exceedances among 61 Cepheids require
  \[
  U_{0.95}^{\rm CP}(k,61)\le0.10.
  \]
  State whether this is a one-sided 95% bound or use the upper endpoint of a two-sided 95% interval. “All two-sided” cannot describe an upper-bound criterion.
- Freeze source lists, exclusions, missing-data rules, model failures, fold eligibility, priors, amplitude/jitter bounds, numerical tolerances and score normalization. Distinguish reproducibility on a pinned environment from cross-platform bitwise identity.
- Before unblinding, run at least **10,000 complete null simulations per prespecified null family**, reporting Monte Carlo uncertainty for the overall false-positive rate, and power curves for physically specified alternatives.

**Sign-off ceiling:** with these amendments, PASS can support “size-associated, sky-coherent stochastic photocenter variability consistent with convection.” Calling it **geometric proof of convection** would remain unjustified.

No local directories or study data were accessed. The requested diary could not be written because this session permits read-only filesystem access.

## PART D — VERBATIM R2 POST-EXPERIMENT AUDIT (CLAUDE OPUS)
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


## PART E — VERBATIM R2 POST-EXPERIMENT AUDIT (CHATGPT gpt-6.1-sol)
**Verdict: retain `INCONCLUSIVE`; DDRA status should be `PROVISIONAL / INCONCLUSIVE — numerical audit unresolved`.** The study contains an interesting association, but its strongest significance claims are numerically unreliable. Neither `CONFIRMED` nor `DEAD-END` is justified.

No file matching `*r2_audit*` was opened. All checks were read-only.

**1. Protocol and numerical integrity**

The lock SHA-256 matches exactly. The parquet contains **266 unique stars, 20,611 transits, minimum 31 transits**, and all 15 primary pairs. Its stored LRTs and `sigma_2D = sqrt(2) A2` agree exactly with their component columns. The 42-star exclusion and pre-unblinding chronology cannot be independently established from these outputs and hashes alone.

The Cholesky repair is legitimate: `cho_factor(...)[0]` contains unspecified values outside its selected triangle and must not be multiplied directly by a random vector. The replacement reconstructs the intended covariance. [SciPy documents this explicitly](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.cho_factor.html).

However, **“fixed ONLY that software bug” overstates protocol fidelity**:

- Replacing conservative bootstrap z-scores with **mid-p z-scores changes the inferential statistic after unblinding**. It is a disclosed amendment, not merely a matrix repair.
- The lock specifies `B=100` for A1/cepheids and `B=60` for other LPVs; execution assigns **all NEAR_MIRA `B=100`**.
- The retained determinism result tests **three stars, B=20, using the original buggy bootstrap**. It does not validate the repaired bootstrap across the cohort.

The conservative exceedance arithmetic and stored mid-p arithmetic are internally consistent. But the claim **`E[z_mid]=0 under null` is false in general**. For a limiting null with half its probability at zero and a continuous positive remainder, the mid-p transformation gives:

\[
E[z]=0.06170,\qquad \operatorname{Var}(z)=0.72366,
\]

rather than zero and one. Consequently, `sum(z)/sqrt(N)` followed by a standard-normal tail is **not automatically calibrated**. Calibrate the complete combined statistic under the null; individual bootstrap quantiles do not accomplish this.

**The hierarchical optimizer has a demonstrated, substantive failure.** I reproduced the original full/null fits, then changed starting points while retaining the same objective, data, bounds, and profiles:

| Model | Stored p | Reported full log likelihood | Better null log likelihood found | Diagnostic p using unchanged full fit |
|---|---:|---:|---:|---:|
| H1, 163 Miras | 2.18×10⁻⁵ | −38.157314 | −43.520247 | **0.00106** |
| H2, 163 Miras: `b_R` | 6.35×10⁻⁷ | −37.650379 | −44.929103 | **0.000136** |
| H1, excluding binaries | 4.88×10⁻⁸ | −10.391605 | −12.560470 | **0.0373** |

These are **counterexamples to the reported optimization, not certified replacement p-values**. Global optimization and numerical convergence remain unproven.

S4b is worse: its original constrained `b_R=0` fit has log likelihood **−8.535274**, exceeding the supposedly unrestricted maximum **−10.237906**. The code hides this impossible ordering with `max(0, LRT)`, producing `p=1`. Starting the unrestricted fit from that null solution finds **log likelihood −8.499739 and `b_R≈+0.0152`**, rather than +0.605. The published S4b estimate, p-value, and interval cannot be accepted as a coherent likelihood analysis.

Further numerical/model limitations:

- The integration spacing is **0.05 dex**, while fitted intrinsic scatter repeatedly reaches its **0.02-dex lower bound**. Even an otherwise constant profile gives Gaussian normalization **1.0850 versus 0.9150**, depending on grid alignment. This can create artificial likelihood structure.
- The integration omits amplitude tails beyond the grid; no tail-convergence demonstration is supplied.
- The advertised nine-point EIV quadrature is unused. The implementation uses analytic Gaussian convolution with an estimated marginal shrinkage factor, including an arbitrary `kappa≥0.25` floor. This is not a general multivariate EIV treatment.
- `R_PL × plx_PL = theta_R` to **1.1×10⁻¹⁶ dex** in the table. H2’s predictors therefore share construction and measurement errors; perturbing only `R_PL` does not propagate their joint uncertainty.
- The saved profile grid beats the reported unrestricted per-star maximum by **0.180 log-likelihood units for one star**, independently demonstrating imperfect optimization.

**2. Scientific interpretation**

**The locked overall non-pass is correct.** G-GEOM has **12/99**, with binomial `p=0.003937`; it needs **14/99** (`13/99` still gives `p=0.001334`). G-MATCH also fails: amplitude Wilcoxon `p=0.161`, z-score `p=0.0555`, and the required lower-quartile shift is **exactly zero**. Underpower explains limited informativeness; it does not convert these into successful tests.

The full-cohort G-SCALE flag records the submitted calculation. **It should not be treated as an independently validated pass**, given the optimization and integration failures.

**The old `col_span` artifact hypothesis is weakened, not cleanly refuted.** The negative marginal correlation and persistence after span adjustment argue against a simple positive `col_span`-only explanation. They do not eliminate chromatic or brightness-dependent systematics. Despite its name, A1 has substantial predeclared imbalance: standardized differences are **−1.148 in G, +1.064 in mean BP−RP, −0.669 in `col_span`, and +1.673 in G−K**. The specificity control has median BP−RP **3.03**, versus **5.44** for NEAR_MIRA, limiting extrapolation to the reddest targets.

**There is no contradiction between the association tests and weak nested CV.**

- NEAR–FAR separates fitted amplitudes, including a large population at the optimization floor: **57/75 FAR_MIRA versus 37/99 NEAR_MIRA**. Its binary-excluded MW `p=8.14×10⁻¹⁰` is reproducible, but tests distributional separation, not the physical identity of the fitted component.
- H1 measures a conditional population association. Its claimed binary-excluded **`p≈4.9×10⁻⁸` does not survive the optimizer audit**.
- Nested CV asks whether adding sky covariance improves prediction beyond existing along-scan covariance. The median NEAR_MIRA improvement is **−0.00152**, with **40/99** positive. The total is positive (**+143.27**), so this is heterogeneous evidence, not universal absence.
- For large, binary-excluded stars, median **nested SUM−1D CV is −0.622**, with **10/25** positive. The quoted **+0.871** compares **2D-only against 1D-only**, a different question.
- Angular amplitudes can scale with distance under multiple stellar or instrumental explanations. That does not establish a physical-radius dependence or convection.

Binary-like exclusion is also **outcome-dependent**, partly using `sigma_2D/theta_R>0.30`; it is not an independently verified binary catalogue. Correlations of jitter and along-scan amplitude with the same size proxy further weaken component-specific interpretation.

**DDRA:** preserve the positive descriptive association, failed gates, and numerical failures. Require reliable likelihood optimization, converged integration, joint EIV treatment, and combined-statistic calibration before promotion.

**3. Six sentences to reproduce verbatim**

> “The preregistered overall verdict is INCONCLUSIVE, and the study does not establish convection-driven photocenter variability.”

> “The Cholesky covariance repair is justified, but the post-unblinding mid-p transformation changes the inferential statistic and its Stouffer calibration remains unvalidated.”

> “The reported hierarchical significance levels are unreliable because better constrained fits were found, and S4b’s reported unrestricted maximum is inferior to its own null fit.”

> “The results weaken a simple col_span-only explanation but do not exclude residual chromatic, brightness-dependent, or other instrumental systematics.”

> “Angular-size association and near–far amplitude separation do not by themselves establish sky-coherent predictive improvement or a physical-radius mechanism.”

> “The DDRA record remains PROVISIONAL / INCONCLUSIVE pending numerical repair and calibrated reanalysis; neither CONFIRMED nor DEAD-END is warranted.”

The report and audit trail are recorded in this conversation; filesystem restrictions prevented saving the requested project diary.
