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
