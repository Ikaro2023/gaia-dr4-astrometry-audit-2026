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
