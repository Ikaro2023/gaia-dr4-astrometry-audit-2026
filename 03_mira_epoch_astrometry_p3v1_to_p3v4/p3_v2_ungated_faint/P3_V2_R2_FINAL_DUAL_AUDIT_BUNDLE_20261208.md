# IMMUTABLE DUAL AUDIT BUNDLE: Gaia DR4 P3-v2 Strictly Ungated & 2MASS-Unsaturated O-Rich Mira Study (2026-12-08)

- **UTC:** 2026-12-08T13:39:59Z
- **Strictly Classical:** Yes (zero quantum framing).
- **Pre-Unblinding Lock SHA-256:** `7ea2c016aff9c66b23c40bec5b1e478e955bea8ef0237559463a810a1576b589`
- **Binding Governance Decision (ZERO OVERRIDES — 100% Unanimous Claude Opus + ChatGPT `gpt-6.1-sol`):**
  - **Locked Protocol Verdict:** **`NEGATIVE_NO_UNGATED_2D_SIGNAL`** (narrowly scoped to the locked transit-level 7p+nuisance 2D sky-GP protocol on `G >= 11`, `K_qflg == 'A'`, `theta_R <= 1.35 mas` O-rich DR4 Miras; note XL median CV margin `-0.0001 <= 0` was effectively zero).
  - **DDRA Ledger Classification (Unanimous Option B):** **`NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED`** (`DEVELOPMENT_REVIEW` with explicit protocol closure for transit-level 7p 2D sky GP without FOV/chromatic handling; astrophysical AGB convection is NOT falsified because power at `5–11% theta_R` was ~4%).
  - **Key Audited Numbers & Post-Audit Corrections:**
    - `155/155` fresh O-rich Gaia DR4 Miras (`10,799` matched transits, `0` dropped, `0` overlap with `308` prior stars; determinism `max|dREML|=max|dCV|=max|dBoot|=0.000e+00`, `max|L@L.T-S|=5.33e-15`).
    - Locked gates ALL FAIL: `G1` (`LARGE_A N=61`: `sigma_2D=0.0042` floor, `LRT=0.000`, `p<.05=1/61`, `emp_p_z=1.0000 [Z=-3.92]`, `emp_p_lrt=0.9990`, `CV=-0.0682 [p=1.4e-5]`; note 20,000 MC draws used vs 10,000 locked); `G2` (`N=130`: hierarchical `gamma=+2.161, p=0.531`, `tau=0.050` floor, **CI UNBRACKETED in `[-5, +5]`** per ChatGPT audit `07b`; component specificity reversed `sigma_2D partial rho=-0.062` vs `jit_sum +0.322 [p=2.65e-4]`); `G3` (`34` matched pairs: `sigma_2D` `0.0042` vs `0.0042`, `HL=0.000, p=0.653`, `z_boot HL=+0.012, p=0.969`, vs `jit_sum HL=+0.133 dex, p<1e-4`; residual `BP-RP SMD=2.43`); `XL` zero-gate (`N=16`, `theta_R=1.352`: `sig2D=0.0042`, `p<.05=0/16`, `CV=-0.0001, p=0.744`).
    - **Post-Unblinding Mechanistic Discovery (Provisional, Star-Clustered Verified in `07b`):**
      - Official ESA 2-bit FOV field `(transit_id >> 15) & 0x03` takes ONLY `{0: 5399, 1: 5400}` across all `10,799` transits.
      - Star-clustered bootstrap (`10,000` star resamples across `N=130` zero-gate stars): `PFOV->FFOV (106.5m) = -0.4866 ± 0.0201 (Z_clust=-24.16; 129/130 stars < 0, sign p=1.92e-37)`, `FFOV->PFOV (253.5m) = -0.3703 ± 0.0252 (Z_clust=-14.69; 112/130 < 0)`, `Same-FOV 6h = +0.5022 ± 0.0355 (Z_clust=+14.14; 109/121 > 0, p=9.87e-21)`, `Same-FOV 12h = +0.4459 ± 0.0564 (Z_clust=+7.90; 68/80 > 0)`. Excess opposite-FOV variance above the 50% white-noise baseline is `~49%` (`rho = -0.49`), cross-visit corr `= -0.010`, and `corr(dr, dcf_al) = -0.506` (locked 7p design omitted bare `cf_al` and `dC x FOV`; adding bare `cf_al` alone still leaves `PFOV->FFOV = -0.567`).
      - Across `396` stars (`7` cohorts), visit-level `(PFOV-FFOV)/2` RMS rises strongly (non-monotonically at `5.4->6.5`) from `0.045 mas` (Cepheids `BP-RP=3.0`) to `0.302 mas` (`LARGE_A BP-RP=7.5`).
      - **Exploratory visit-collapsed (`PFOV+FFOV` cancelled) check is strictly NON-CONFIRMATORY:** `LARGE_A Z=+3.24 (p=0.0010, sig2D=0.140 ≈ rms_avg=0.144)` and `XL Z=+2.23 (p=0.0153, CV=+0.043 NS)`, yet `LARGE_A` nested CV remains negative (`-0.087, p=0.030`), hierarchical `gamma=+0.10 (p=0.89)` is flat, and white jitter collapses to the `0.003 mas` floor.

## PART A — SHA-256 MANIFEST (`MANIFEST_P3_V2_UNGATED.sha256`)
```text
7ea2c016aff9c66b23c40bec5b1e478e955bea8ef0237559463a810a1576b589  P3_V2_UNGATED_PREREG_LOCK.json
01818aff6ecbfae3e911fea05c7709860a0f674c3a7d5210b8318919a699f433  02_ungated_blind_metadata.parquet
ac1d1f410127722d1c80d466839ab2f46844eff066c75073c83be1122d544f58  04_ungated_merged_transits.parquet
d5889fdf7f76388df3eaab75bbaeafaa52e995f2110e0d8fd93415d4bc986e95  05_run_locked_p3v2_ungated_analysis.py
012d217d60e746beb519d8f4f46014924038bbf22ee35ad8255671766e150045  05_per_star_ungated.parquet
95b2fe143ba032f7b9cd75f16ddf883617933adba021ecdbb618acf297597122  05_profiles_61pt.npz
d3faef70159a30ddcf22220db4b72b88d3e568597a5c833161d329423a903ca4  05_boot_lrts_155x100.npz
49f96c3b4f8c83678936e61c743d78a4de2d45f24c692e7350ef24eb704d926d  05_locked_p3v2_results.json
52c1728f29c8c38410d0856036c5ee91068c89e074fb80371ae001b58391b06d  05h_post_unblinding_mechanistic_diagnostics.json
a36e225f43c40957c9f39fad439d3b66b95285e0af9d692a5e35b27523e08f2d  07b_post_audit_verification.json
15bf5bd6eb736ffe3ce95541081d00513c57f4f2760e58df4eb30fc0786269c4  fig_p3v2_ungated_audit.png
```

## PART B — POST-AUDIT VERIFICATION (`07b_post_audit_verification.json`)
```json
{
  "esa_2bit_fov_field_check": {
    "0": 5399,
    "1": 5400
  },
  "star_clustered_subday_autocorr_N130": {
    "PFOV->FFOV (106.5m)": {
      "n_stars_with_pairs": 130,
      "n_pairs_total": 2778,
      "pooled_est": -0.4866,
      "star_clustered_se": 0.0201,
      "star_clustered_z": -24.16,
      "star_clustered_ci95": [
        -0.5259,
        -0.4469
      ],
      "equal_star_mean": -0.4893,
      "equal_star_se": 0.0243,
      "equal_star_t": -20.13,
      "n_stars_pos": 1,
      "n_stars_neg": 129,
      "sign_test_p": 1.924871999471496e-37
    },
    "FFOV->PFOV (253.5m)": {
      "n_stars_with_pairs": 130,
      "n_pairs_total": 1479,
      "pooled_est": -0.3703,
      "star_clustered_se": 0.0252,
      "star_clustered_z": -14.69,
      "star_clustered_ci95": [
        -0.4191,
        -0.3213
      ],
      "equal_star_mean": -0.3566,
      "equal_star_se": 0.0305,
      "equal_star_t": -11.69,
      "n_stars_pos": 18,
      "n_stars_neg": 112,
      "sign_test_p": 8.921023429334677e-18
    },
    "Same-FOV 1-spin (6h)": {
      "n_stars_with_pairs": 121,
      "n_pairs_total": 1879,
      "pooled_est": 0.5022,
      "star_clustered_se": 0.0355,
      "star_clustered_z": 14.14,
      "star_clustered_ci95": [
        0.4307,
        0.5694
      ],
      "equal_star_mean": 0.5035,
      "equal_star_se": 0.0648,
      "equal_star_t": 7.77,
      "n_stars_pos": 109,
      "n_stars_neg": 12,
      "sign_test_p": 9.869698741898274e-21
    },
    "Diff-FOV (7-11h)": {
      "n_stars_with_pairs": 113,
      "n_pairs_total": 1198,
      "pooled_est": -0.3552,
      "star_clustered_se": 0.0388,
      "star_clustered_z": -9.16,
      "star_clustered_ci95": [
        -0.4301,
        -0.2763
      ],
      "equal_star_mean": -0.2786,
      "equal_star_se": 0.0475,
      "equal_star_t": -5.86,
      "n_stars_pos": 25,
      "n_stars_neg": 88,
      "sign_test_p": 2.061974595281033e-09
    },
    "Same-FOV 2-spin (12h)": {
      "n_stars_with_pairs": 80,
      "n_pairs_total": 826,
      "pooled_est": 0.4459,
      "star_clustered_se": 0.0564,
      "star_clustered_z": 7.9,
      "star_clustered_ci95": [
        0.3339,
        0.5547
      ],
      "equal_star_mean": 0.3867,
      "equal_star_se": 0.0439,
      "equal_star_t": 8.8,
      "n_stars_pos": 68,
      "n_stars_neg": 12,
      "sign_test_p": 1.201648635082027e-10
    }
  },
  "hierarchical_ci_bracketing_audit": {
    "H1_primary_130_thetaR": {
      "est": 2.1612,
      "ll_full": -11.1362,
      "thr": -13.057,
      "ll_0": -11.333,
      "ll_minus5": -11.969,
      "ll_plus5": -11.774,
      "lo_bracketed_in_m5_p5": false,
      "hi_bracketed_in_m5_p5": false
    },
    "H1_primary_130_vb99": {
      "est": -2.7809,
      "ll_full": -10.066,
      "thr": -11.987,
      "ll_0": -11.333,
      "ll_minus5": -13.052,
      "ll_plus5": -17.506,
      "lo_bracketed_in_m5_p5": true,
      "hi_bracketed_in_m5_p5": true
    },
    "H2_primary_130_R_PL": {
      "est": 5.0,
      "ll_full": -9.9898,
      "thr": -11.911,
      "ll_0": -11.407,
      "ll_minus5": -11.848,
      "ll_plus5": -9.99,
      "lo_bracketed_in_m5_p5": false,
      "hi_bracketed_in_m5_p5": false
    },
    "H2_primary_130_plx_PL": {
      "est": -1.9648,
      "ll_full": -9.9898,
      "thr": -11.911,
      "ll_0": -10.465,
      "ll_minus5": -10.692,
      "ll_plus5": -12.087,
      "lo_bracketed_in_m5_p5": false,
      "hi_bracketed_in_m5_p5": true
    }
  }
}
```

## PART C — VERBATIM R2 POST-EXPERIMENT AUDIT (CLAUDE OPUS)
# Referee audit: Study P3-v2 (Gaia DR4 ungated, 2MASS-unsaturated O-rich Miras)

**Scope.** I used the 4 allowed inspections on the analysis script (`05_run_locked_p3v2_ungated_analysis.py`, read in parts), the locked results file and the diagnostics file. I did not open `P3_V2_UNGATED_PREREG_LOCK.json`. The script checks its SHA-256 against a hard-coded value (`:705`), and the results file records `lock_sha256_verified = 7ea2c016…`. I have **not** independently confirmed that the lock came before unblinding, or that no astrometry columns were used in selection. Both rest on the timestamps and records alone.

---

## 1. Code and statistical integrity

**Sound:**
- **Cholesky bootstrap (`:393–410`).** Uses a lower-triangular `np.linalg.cholesky(S_1d + 1e-10 I)`, asserts the reconstruction error, and simulates `y_sim = L z` without fixed effects. That is valid because REML does not depend on the fixed-effect values. The mid-p handling of ties is correct.
- **Empirical combination over 20,000 Monte Carlo draws (`:490–540`).** It draws one null replicate per star and recomputes each p-value leaving out the replicate's own draw (n_eq − 1, denominator B, `:520–523`). That is correct. I recomputed the standardized Z values: LARGE_A gives (−2.806 − 0.467)/0.836 = **−3.92** ✓, and primary N=130 gives (−3.416 − 0.673)/0.849 = **−4.81** ✓. This −4.81 is the source of the "Z = −4.80" headline. The block at results `:326` standardizes to **−5.37**. Please label that cohort explicitly.
- **Hierarchical profile-REML (`:568–658`).** Multi-start, re-optimizes the full model whenever the null beats it, then makes a hard `assert ll_full >= ll_null − 1e-6`. Profile CIs use χ²₁. Correct as written.
- **Decision table (`:954–975`).** Evaluated exactly as locked.

**Subtle problems:**
1. **The verdict nearly flipped on one clause.** NEGATIVE requires the XL median CV ≤ 0, and the observed value is **−0.0001**. At +0.0001 the locked output would have been `INCONCLUSIVE_AMPLITUDE_ONLY`. The verdict is still legitimate, but the report must say this margin was effectively zero.
2. **tau = 0.05 (the lower bound) in every hierarchical fit.** The bound bites everywhere, so the between-star scatter model is degenerate. With 56–79% of stars at the A2 floor, the profiles are one-sided and nearly flat. The result, γ CI [−2.59, +6.25], includes the geometric expectation of about +1. **G2 failed for lack of power. It does not show that the scaling is absent.**
3. **G3 is degenerate.** Both matched arms have median σ₂D = 0.0042 mas, i.e. the floor (√2 × 0.003). HL = 0.000 is forced by ties, so the test carries almost no information.
4. **The bootstrap fits differently from the observed fit.** Replicates use `fast=True` (2 starts, a coarser grid; `:403–404`), the observed fit uses 5 starts. The bias could go either way. The 3-star determinism test does not cover this.
5. **Z < 0 means the null model is wrong, not that the data are "very null."** The observed LRTs are systematically *smaller* than the null predicts (emp_p = 1.0). The null simulates white noise plus a 1-D GP. The real residuals contain a PFOV/FFOV anti-correlation that a stationary positive-definite 2D sky kernel cannot absorb. The test is therefore over-conservative and has little power.
6. **Bare `cf_al` is missing.** The locked nuisance block (`:75–79`) has `dC·cf_al`, `dC`, `dC²·cf_al`, … but no bare `cf_al` term and **no `dC × FOV` term**. This is a model-specification gap that was locked in before unblinding, not a coding bug. It is the most likely cause of the inflated jitter.
7. **χ² profile CIs at a boundary** (tau and A2 near their floors) are approximate.

**I found no implementation bug that invalidates the locked numbers.**

## 2. The locked verdict

**I endorse `NEGATIVE_NO_UNGATED_2D_SIGNAL` as the correct output of the locked protocol, but only as a narrowly scoped statement.**

**(a) What P3-v2 rules out:**
- A detectable transit-level 2D sky-GP excess under the locked 7-parameter model plus nuisance terms, in zero-gate G ≥ 11, K_qflg = A, O-rich DR4 Miras with θ_R ≲ 1.35 mas.
- Large signals of roughly ≥ 0.35–0.5 θ_R (about ≥ 0.3 mas in LARGE_A). These would have stood out above the ~0.3 mas floor, and the CV result is significantly negative (p = 1.4e-5).
- The idea that this transit-level protocol can work as a route to resolving Miras.

**(b) What it does not rule out:**
- Convective photocentre jitter at the Chiavassa+2018 level of 5–11% θ_R (0.045–0.099 mas). The stated power is about 4%, so non-detection is expected whether or not the effect is real.
- Any θ_R scaling. The γ CI is about 9 dex wide.
- AGB convection in general. This is an instrumental and modeling barrier, not an astrophysical falsification.

## 3. The PFOV–FFOV discovery (post-unblinding)

**The direction of the effect is credible. Several numbers are overstated:**
- **The "21σ" figures treat transit pairs as independent.** The 3234 pairs come from about 130 stars. Simple Fisher-z on independent pairs would give about −30σ for r = −0.487, n = 3234. For r = +0.502 at n = 466 it gives about **11σ**, which does not match the reported +20.5σ. The sigma values need recomputing with a bootstrap that resamples whole stars or visits, and should be reported per star (e.g. a sign test over 130 stars).
- **"Accounts for 83% of variance" is wrong as stated.** (0.302/0.333)² = 0.826 is correct arithmetic, but pure independent white noise already gives var(half-difference) = σ²/2, i.e. 50%. The cleaner statistic is ρ ≈ −0.49: about half the transit variance is a common-amplitude term with opposite sign in the two FOVs.
- **"Monotonic in BP−RP" is false.** The 421-star ladder dips from 5.44 to 6.48 (rms_fov_hd 0.237 → 0.220; rms_tr 0.270 → 0.241). The ladder also mixes Cepheids and Miras, so colour is confounded with magnitude, amplitude and star class.
- **"Proves" the 40-second instrumental scatter is too strong.** jit_sum correlates with sig_tr at ρ = 0.756, but jit_sum also correlates with BP−RP at ρ = 0.725. The intra-transit excess is non-astrophysical (convection is frozen over 40 s). It could come from LSF chromaticity or simply from an underestimated formal-error floor.

**Likely mechanisms, most plausible first:**
1. **Epoch colour vs. calibration colour.** Chromatic calibration uses a single colour (ν_eff) per source, while the Mira's epoch BP−RP swings by more than 1 mag between visits. Each telescope has its own LSF chromaticity, so the residual error is roughly constant within a visit, opposite in sign between FOVs, and different from visit to visit. This matches all of: 6 h and 12 h same-FOV ρ > 0, cross-visit ρ ≈ 0, and the failure of a static `cf_al` / fov_sign term.
2. **Across-scan (CCD row / ζ) dependence of the chromatic LSF.** Each visit puts the star on a different row pair in the two FOVs.
3. **Window-class or gating transitions** near G ≈ 11–13 that differ between FOVs.
4. **Basic-angle or attitude residuals.** Less likely, because these would not scale with colour.

**Test:** add `dC × fov_sign` and `dG × fov_sign` per visit.

**The visit-collapsed check is strictly non-confirmatory.** It was post hoc, CV remains negative (−0.087, p = 0.03), γ stays flat (+0.10, p = 0.89), and the white jitter collapses to its 0.003 floor. Most tellingly, **σ₂D = 0.140 mas almost exactly equals rms_avg = 0.144 mas** in LARGE_A. The 2D GP is absorbing the whole residual variance left after the PFOV/FFOV average, i.e. it is acting as a white-noise substitute. LARGE_A is also redder than SMALL_A, so the Z = +3.24 split is confounded with colour. Treat it only as a hypothesis to test later.

## 4. Ledger classification

**Recommendation: Option B, `NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED`, with a hard closure clause added.**

Reasoning:
- The locked protocol is closed. Re-running transit-level 7-parameter 2D sky-GP on DR4 Miras without FOV handling should be barred as a dead end at the protocol level.
- `DEAD-56` would invite people to read this as a falsification of the science. The data cannot support that: power is about 4% at the target amplitude, the null is misspecified, and G2 and G3 have no power.
- The open question goes forward as a new, separately pre-registered visit-level or FOV-differenced study. It should run on fresh or held-out stars, use per-visit `dC × FOV` nuisance terms, and include an injection–recovery power target set before unblinding.

## 5. Mandatory verbatim caveats

1. "The locked verdict NEGATIVE_NO_UNGATED_2D_SIGNAL refers only to transit-level 2D sky-GP excess under the locked 7p+nuisance model; it is not evidence against AGB convective photocentre motion, for which the design had ~4% power at 5–11% θ_R."
2. "The negative verdict depended on the XL cross-validation criterion (median ΔLPD = −0.0001 ≤ 0); this margin is effectively zero."
3. "Standardized Z < 0 (emp_p ≈ 1.0) indicates bootstrap-null misspecification due to unmodelled PFOV/FFOV anticorrelated structure, not 'strong evidence of absence.' G2 (τ at its 0.05 floor in all fits, γ CI [−2.59, +6.25]) and G3 (medians at the A2 floor; HL forced to 0 by ties) are power-limited and non-informative."
4. "The PFOV–FFOV visit-specific oscillation was identified after unblinding; its quoted significances treat transit pairs as independent and must be recomputed with star/visit-clustered resampling. The '83% of variance' figure does not subtract the 50% white-noise baseline, and the BP−RP trend is not strictly monotonic."
5. "The visit-collapsed result (LARGE_A Z = +3.24) is exploratory and hypothesis-generating only: cross-validation is negative, γ is flat, white jitter collapses to the floor, and σ₂D ≈ residual rms indicates the 2D GP is absorbing white variance."
6. "The locked design matrix omitted bare colour_factor_al and any colour × FOV term; this pre-registered specification gap is the leading candidate cause of the ~0.3 mas instrumental floor."


## PART D — VERBATIM R2 POST-EXPERIMENT AUDIT (CHATGPT `gpt-6.1-sol`)
**I endorse `NEGATIVE_NO_UNGATED_2D_SIGNAL` as the locked protocol’s outcome. I do not endorse a bug-free statistical certification, definitive exclusion of large astrophysical signals, or a confirmed Gaia-wide instrumental discovery. My ledger recommendation is Option B: `NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED`, with the mechanism explicitly marked provisional.**

I completed four targeted local inspections and independently verified the preregistration SHA-256. This is an independent post-experiment review, not a strictly blind review: your prompt disclosed the results and proposed interpretation before inspection.

The inspection establishes code/report consistency where described below. It does not independently reproduce the experiment, establish archive provenance, or verify historical blinding. The workspace is read-only, so I could not save the requested project diary.

**1. Code and statistical integrity**

Several foundations are correct:

- **REML:** The restricted Gaussian likelihood has the correct covariance determinant, fixed-effect determinant and residual quadratic form. Comparing covariance models with the same seven fixed-effect columns is appropriate.
- **Projected sky covariance:** \(A_2^2 k(t,t')\cos(\psi-\psi')\) correctly represents two independent, isotropic sky-coordinate GPs projected along scan. Consequently, \(\sigma_{\mathrm{2D}}=\sqrt{2}A_2\) is internally consistent.
- **Cholesky simulation:** `np.linalg.cholesky(S)` followed by `L @ z` generates the intended Gaussian covariance. Omitting the fitted fixed-effect mean is legitimate because REML is invariant to adding a vector in the fixed-effect column space.
- **Predictive covariance:** The CV calculation includes the appropriate uncertainty in the flat-prior fixed effects. Nuisance centering and scaling use training observations.
- **Decision table:** The implemented Boolean conditions agree with the inspected locked table. The reported results select its negative branch.

However, **“mathematically sound and free of implementation bugs” is not an acceptable certification.** I found substantive qualifications.

**The claimed exact nesting is implemented using an inconsistent fallback.** At lines 190 and 212, `fit_m3_sum` associates the *null* likelihood with parameters having \(A_2=0.003\), rather than \(A_2=0\). Those parameters generally do not produce that likelihood. Returning this fallback makes the subsequent nesting assertion pass by construction.

This can produce exact zero LRTs while reporting a nonzero floor amplitude and using its covariance for prediction. The small floor may make the numerical discrepancy small, but the representation is incorrect. A proper implementation should retain an explicit zero-amplitude submodel, or evaluate the actual floor-model likelihood consistently. It also means the 70.3% zero-LRT frequency cannot be interpreted entirely independently of this implementation.

**The hierarchical confidence-interval search is defective.** At lines 648–656, the code stops expanding after roughly 4.5–4.75 coefficient units even if it has not bracketed the likelihood threshold. It then bisects anyway and returns a finite endpoint. It also evaluates fixed coefficients outside the full model’s \([-5,5]\) optimization bounds.

The results expose the problem: some coefficients estimated at \(+5\) have reported intervals starting at \(+0.25\), despite nonsignificant tests of zero; analogous inconsistencies occur at \(-5\). Such intervals cannot be accepted as ordinary 95% profile-likelihood intervals. **The reported hierarchical intervals require recomputation.** This does not establish that the primary gamma interval specifically failed to bracket; it establishes that the procedure cannot certify it.

**The “extended tail” is an approximation, not an extended likelihood calculation.** At lines 559–565, likelihood profiles below the original \(A_2=0.003\) grid are held constant using `np.interp(..., left=pi[0])`. No new stellar fits are calculated there. A flat continuation can approximate the small-amplitude limit, but the approximation and sensitivity to its lower endpoint must be demonstrated.

The hierarchical objective integrates *profiled* stellar likelihoods against a lognormal population distribution. It is not a full joint marginal likelihood over stellar nuisance hyperparameters, nor conventional population-level REML. Its analytic gradients appear correct for that objective; the terminology and uncertainty claims are stronger than warranted.

**Boundary behavior signals weak identification.** The repeated \(\tau=0.050\)-dex solutions do not establish intrinsically homogeneous stars. With most amplitudes at their floor, the data can provide little information about population scatter or slope. Hard coefficient bounds, finite integration limits, predictor collinearity and the assumed tail continuation can determine the solution. A nonsignificant gamma is not evidence that gamma equals zero.

**The empirical calibration is useful, but not exact.**

- Simulated stellar fits use `fast=True`; observed fits use the more extensive search. The 40-star diagnostic is reassuring but not a comprehensive convergence assessment.
- Observed ranks use \(B\) reference draws; simulated ranks use leave-one-out \(B-1\) references. These distributions are close, not identical.
- Twenty thousand combinations resample only **100 bootstrap realizations per star**. They do not create 20,000 independent fitted realizations per star.
- Independent resampling across stars omits shared attitude/calibration covariance.
- The procedure remains conditional on a fitted Gaussian null that the subsequent diagnostics suggest is misspecified.

The negative standardized Z is evidence that observed LRTs are unusually *smaller* than this fitted-null prediction. It is a model-adequacy warning, not extra-strength proof of absent convection.

There is also a minor protocol deviation: the inspected lock specifies **10,000** combined Monte Carlo draws; the execution uses **20,000**. Increasing precision is reasonable, but “exact execution verbatim” needs this disclosed.

**Other material limitations:**

- Bare `cf_al` is genuinely absent. `dC*cf_al` does not replace a constant effective-colour offset multiplying `cf_al`. Gaia documents this factor as a derivative with respect to effective wavenumber, not BP−RP, and says it contains PSF/LSF colour dependence only. Polynomial BP−RP nuisance terms therefore do not constitute a complete chromatic correction. [Gaia DR4 epoch-astrometry documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_astrometry/ssec_dm_epoch_astrometry.html)
- Optimizer success flags are not systematically enforced, and warnings are globally suppressed. Multistart and reproducibility do not prove convergence.
- These are training-refitted blocked CV scores. “Exact” describes the conditional Gaussian calculation, not integration over hyperparameter uncertainty; there is no separate inner CV loop.
- The 34 “matched” pairs remain badly imbalanced: the lock reports BP−RP SMD **2.43**, G−K SMD **2.76**, and G SMD **−0.91**. This is not a well-balanced causal comparison.
- Excluding “binary-like” stars partly excludes on the fitted outcome itself: \(\sigma_{\mathrm{2D}}/\theta_R>0.30\). That sensitivity analysis cannot independently validate amplitude scaling.
- Photometric \(G\ge11\) is an operational gate proxy, not direct verification of every observation’s hardware gate. Likewise, `K_qflg=='A'` alone should not be described as proof of completely saturation-free photometry.

The hash matches. It establishes current file identity, not when the file became immutable. Selection blinding, zero historical overlap and data provenance need the underlying timestamped records and inputs; they remain unverified within this inspection budget.

**2. What the verdict establishes—and does not**

The evidence supports this conclusion:

> In the inspected cohort, the locked transit-level model fails to establish an additional projected 2D GP component with predictive benefit, radius scaling and matched-cohort support.

All three gates fail. LARGE_A’s negative CV provides evidence against this model’s predictive usefulness under the specified scoring scheme. That is a meaningful negative method result.

I would reject **“definitively falsifies observability”** as a general statement. It establishes failure of the specified protocol on these data, not impossibility of detection with another valid model, kernel, calibration or sampling design.

I would also reject **definitive exclusion of every ≥0.35–0.50 \(\theta_R\) signal**. The inspected real-noise table reports:

| Injected fraction | Fraction with LRT > 2.7 |
|---|---:|
| 0.00 | 4% |
| 0.10 | 4% |
| 0.20 | 12% |
| 0.35 | 16% |
| 0.50 | 32% |

These are weak detection rates, and the diagnostic does not provide replication counts, uncertainty intervals or power for the complete three-gate decision rule. It therefore supplies neither a calibrated upper limit nor a definitive population exclusion. Large-signal exclusion would require inversion of validated tests or suitably calibrated upper confidence bounds.

Conversely, P3-v2 **does not rule out 5–11% radius-scale convection**. Its diagnostic reports essentially no discrimination at 10% injection. The conversion from published photocentre statistics to this model’s \(\sqrt{2}A_2\) must also be checked explicitly: radial displacement statistics, coordinate RMS and total vector RMS are not interchangeable.

The defensible interpretation is **a failed detection protocol with evidence of a substantial noise/modeling barrier**.

**3. PFOV–FFOV diagnosis and visit collapse**

The reported pattern is compelling: negative short-lag opposite-FOV association, positive same-FOV association, small cross-visit association, and larger amplitudes in redder cohorts. It deserves investigation.

But the inspected diagnostic is a summary JSON, not the generating code or residual data. **I cannot certify its −21.3σ significance or physical attribution.**

Three distinctions are essential.

First, the quoted \(z=\mathrm{mean}/\mathrm{SE}\) requires a valid SE. Pairs reuse stars, visits and potentially individual observations; global calibration errors can couple stars. Pair-count-based independence could substantially overstate significance. Validation needs clustering by star/visit and assessment of shared observing-time dependence, plus disclosure of the post-unblinding search over lags and statistics. The reported “autocorrelation” also needs its estimator defined.

Second, lag agreement verifies an alternating FOV partition more directly than its absolute labels. Official ESA software extracts a two-bit field with `(transit_id >> 15) & 0x03`. The study’s one-bit convention should be reconciled explicitly with the applicable encoding. Reversing labels would preserve the anticorrelation and cancellation result. [ESA transit-ID decoding implementation](https://esa.github.io/gaia-supdate/_modules/gaiasupdate/utils.html)

Third, the mechanism is **not uniquely identified**. Plausible candidates include:

- Colour-dependent centroid/LSF errors interacting with CCD row, across-scan position, window configuration and observing epoch.
- An omitted effective-colour term plus more complex FOV-dependent chromatic calibration.
- Differential FOV/basic-angle effects or time-dependent attitude/calibration residuals.
- Source structure, crowding, residual construction or aggregation effects.

Gaia calibration explicitly depends on FOV, CCD, across-scan position and time; basic-angle variations are also established astrometric concerns. These make the proposed mechanisms plausible, not demonstrated here. [Gaia astrometric calibration](https://doi.org/10.1051/0004-6361/201832727), [basic-angle analysis](https://doi.org/10.1051/0004-6361/201730781)

The 40-second scatter strongly disfavors convection as the origin of that rapid component, **provided deterministic CCD-to-CCD geometry and astrometric motion were removed correctly**. It does not uniquely prove extreme-red LSF error. Moreover, establish that 0.165 and 0.040 mas describe comparable quantities: individual-CCD scatter and uncertainty of a nine-CCD transit mean differ. Gaia’s formal epoch errors can include calibration noise as well as centroiding uncertainty. [Gaia uncertainty definitions](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_astrometry/ssec_dm_epoch_astrometry.html)

The “83% explained variance” is also too strong. Numerically,
\[
(0.3023/0.3326)^2\simeq0.826.
\]
A squared RMS ratio is not automatically causal explained variance. Even independent equal-variance paired noise places half the variance in the half-difference. Attribution needs a defined generative model, matched weighting and preferably held-out prediction.

The colour ladder is monotonic across **seven cohort summaries**, encompassing 396 prior stars? No: the listed cohorts total **396?** The inspected entries are 61, 20, 11, 75, 99, 69 and 61, which total **396**. Thus the JSON’s “421 stars” description is internally inconsistent with its displayed ladder. Regardless of that discrepancy, cohort-level monotonicity does not establish an individual-star colour relation independent of magnitude, population and sky location.

**The visit-collapsed result must remain strictly non-confirmatory.** It changes the data and analysis after discovering the pattern. LARGE_A has a positive in-sample combined statistic but negative CV and no supported radius slope.

One correction: the diagnostic JSON gives **XL median CV = +0.0432, p=0.8209**. That is nonsignificant, not negative.

A valid follow-up must propagate averaging through the observation model:
\[
y'=Wy,\qquad X'=WX,\qquad S'=WSW^\mathsf{T}.
\]
It must preserve unequal weights, missing FOVs, temporal separation and scan-direction changes. Averaging cannot be assumed to cancel only instrumental error while preserving the desired signal. The jitter floor is a warning about identification or covariance specification; alone, it does not prove over-parameterization.

**4. DDRA classification**

Recommend **Option B**, with this exact record:

> `NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED` — Locked P3-v2 transit-level protocol negative; FOV-dependent residual structure provisionally diagnosed; physical mechanism, significance calibration and visit-level recovery unconfirmed.

Option A overstates finality. The transit-level protocol can be marked **closed as unsuccessful**, while the astrophysical question remains open. Any visit-level follow-up needs a new preregistration and independent validation sample; the 421/396-star diagnostic population cannot become fresh confirmation data.

**5. Mandatory verbatim caveats**

1. “P3-v2 is a negative result for the specified locked transit-level analysis and does not demonstrate the absence of AGB convection.”
2. “The reported real-noise power checks do not establish definitive exclusion of signals at 0.35–0.50 times the stellar angular radius.”
3. “The hierarchical confidence intervals require recomputation because the implemented search can return finite endpoints without bracketing the likelihood threshold.”
4. “The PFOV–FFOV residual pattern is a post-unblinding finding; its quoted significance and instrumental attribution remain provisional pending dependence-aware validation.”
5. “All visit-collapsed results are exploratory and non-confirmatory and cannot replace or overturn the locked primary verdict.”
6. “Photometric gate and 2MASS quality cuts are operational selection criteria; physical gate status, saturation freedom, historical blinding and archive provenance require independent supporting evidence.”
