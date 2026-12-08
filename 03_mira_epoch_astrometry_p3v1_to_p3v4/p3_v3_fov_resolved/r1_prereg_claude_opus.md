# P3-v3 R1 pre-unblinding review

**Verdict: major revision. Don't freeze the SHA-256 yet.** The nesting and bootstrap machinery are mostly sound. But I found one structural flaw in the `K_vfov` kernel, several cliff-edge thresholds, and a brightness/colour confound that none of the current G2 sub-gates can rule out. All of them can be fixed before unblinding.

I used 2 of the 3 allowed inspections: `00_dev_calibrate_kvfov_model.py` and `03_p3v3_pre_unblinding_balance_power.json`. I didn't look at the production fresh-cohort script, so anything below about B=100 or the 62-point profile is about the spec text, not code.

---

## 1. Model and code audit

**1a. `build_kvfov_matrix` means different things in different visits (most important code flaw).** Line 65 sets `K[vi,vi] = outer(u,u)`.
- In a visit with both FOVs, it models an equal-size, opposite-sign effect: correlation −1 between PFOV and FFOV.
- In a visit with only one FOV, `u` is all +1 or all −1, so `outer(u,u)` is all ones. That makes it a same-sign shared visit offset.

So `sfov` fits two different physical effects, and the mix depends on how each star happens to be scanned. It also forces the PFOV/FFOV correlation to exactly −1, while your own diagnostic measured −0.487. The leftover shared visit component has nowhere to go except jitter, A1, or A2.

**Fix:** model each visit as a bivariate random effect (b_P, b_F) with its own σ_P, σ_F and ρ ∈ [−1, 1]. This is still PSD and nests the current kernel at ρ = −1, σ_P = σ_F. A cheaper version is to add a separate `σ_vc² · K_visit_common` term, with a 1 in every same-visit block. Either way, check it on the dev set before locking.

**1b. The FOV decode accepts values it shouldn't** (lines 318 and 333). `1 - 2*(field==1)` turns field values 2 and 3 into +1 without any warning. Add `assert set(field) <= {0,1}` and log any failures per star.

**1c. `cf_c` can make the fixed-effect design rank-deficient** (line 77). At BP−RP ≈ 5.8, Gaia's colour calibration is probably clamped at its limit. If `colour_factor_al` comes out constant or nearly constant, `cf_c` is close to a zero column. Then `XtSiX` only factors after the 1e-12 jitter is added. That cancels in the LRT, but it makes `logdet_X` and the CV predictive variance unstable. The nuisance columns get an `sd > 1e-8` check; `X_fix` does not. Add the same rule to `X_fix`, drop the column when it fails, and log it per star.

**The clamping is also a physics confound.** If the chromatic correction stops at a fixed colour, chromatic error left in the residuals grows with redness. FRESH_LARGE_MIRA is the reddest group (5.77, vs 4.73 for SMALL_MIRA and 1.93 for the Cepheids).

**1d. CV folds split visits** (line 216). Folds are contiguous blocks of the time-sorted transit index, so a boundary visit can end up with its PFOV transit in training and its FFOV transit in test. Assign folds by visit instead.

**1e. Visit-gap sensitivity: yes, pre-register it.** The chaining at line 57 is anchored on the first transit of each visit. Lock 2.0 d as the primary, plus a sensitivity run at {1.0, 4.0} d. Pre-register that G1 must keep its direction and `emp_p_z < 0.01` at both.

**1f. The gate prior is probably too tight.** Gate indicators get the 0.5 mas Gaussian prior on a standardised column. For bright-star window classes, real offsets can be bigger than that, and whatever the prior can't absorb goes into the GP terms. Pre-register gate and window-class offsets as flat fixed effects in `X_fix`, or give them a prior σ of 2 mas. Also lock the rule that decides which hardware-gate columns are "active" now (for example, at least 5 transits in each class), so the design can't be chosen after unblinding.

**1g. The profile CI sits on a boundary.** A2 = 0 is on the edge of the parameter space, so the likelihood-ratio statistic follows a chi-bar-square distribution (a 50:50 mix of χ²₀ and χ²₁). The 95% one-sided threshold is 2.71, not 3.84. State this in the lock. The same applies to how "UNBRACKETED" is defined.

**The nesting itself is correct.** `fit_sum_fov` starts at `best_ll = ll_1d` with A2 = 0.0 exactly, the `if a2 > 0` branch skips that term, and the line-209 assertion checks consistency. That guarantees LRT ≥ 0.

**1h. `p_8p_accel` is not outcome-independent.** A Matérn GP with ℓ up to 600 d over the DR4 baseline puts a lot of power at low frequencies, and that looks like acceleration. If `p_accel` is computed against formal errors, real convective noise makes it significant. The "outcome-independent" exclusion would then remove exactly the stars carrying the signal.

**Fix:** compute `p_accel` under the M3_1D_FOV covariance (the null model), or flag binaries with external information.

**1i. Period aliasing.** Miras with P ≈ 1 yr can alias photocentre variability into parallax. Pre-register a sensitivity run excluding |P − 365 d| < 40 d.

---

## 2. Confounding and balance (critical)

The balance JSON shows that the "matched" arms aren't matched:

| Covariate | Arm A SMD | Arm B SMD |
|---|---|---|
| `med_G_ep` | −2.41 | −1.57 |
| `min_G_ep` | −2.57 | −3.75 |
| `frac_g_lt_8p8` | +2.56 | +1.70 |
| `med_bprp_ep` | +2.06 | +3.82 |
| `n_gate_crossings` | — | +2.49 |

A star with G ≈ 8 and BP−RP ≈ 5.8 is almost always a nearby, large-angular-size AGB star. That means a compact control matched on both brightness and colour basically doesn't exist. Between-group contrasts can't separate θ_R from brightness, gate class and colour. In particular, the G2 Mann-Whitney test of LARGE vs the Cepheids is expected to pass under both the physical and the instrumental hypothesis, so it tells you nothing.

Ways to get real leverage:

1. **Within-star gate stratification (strongest).** Miras swing 2–2.5 mag in G, so most LARGE stars have transits on both sides of 8.8 and across hardware gate classes. Pre-register a refit using only the transits in each star's dominant hardware gate class, or only those with G ≥ 8.8. Add `gate × sin ψ` and `gate × cos ψ` nuisances so any gate-dependent 2D offset is absorbed. G1 must keep its direction there (for example `emp_p_z < 0.01` and CV Hodges-Lehmann estimate > 0).
2. **Use FRESH_MED_MIRA as the brightness-near comparator.** Its median G is 8.70, compared with 8.21 for LARGE and 9.95 for SMALL. Add a dose-response sub-gate: at fixed G, σ_2D for LARGE > MED > SMALL, tested with Jonckheere-Terpstra or ordinal regression, controlling for `med_G_ep` and `frac_hw_gated`. Instrumental effects should follow G; θ_R scaling should split LARGE from MED even where their G ranges overlap.
3. **Count the restricted-brightness subset now.** You already have the photometry, so compute how many LARGE stars have `med_G_ep ≥ 8.8` and the synthetic power for that subset before locking. If N is around 15–20, the sub-gate will fail from low power, and the result gets labelled "confounded" when it's really "underpowered". Pre-register what happens if that subset has power below 0.8.
4. **Colour.** Add a colour-restricted sensitivity run: LARGE vs SMALL/MED over the overlapping BP−RP range (about 4.8–5.5). Also add an indicator for "cf_al clamped" to the G3 covariates.
5. **2MASS saturation.** 58 of the 65 LARGE stars have K_s quality flag D or E. Add that flag as a G3 covariate, pre-register an errors-in-variables (SIMEX) estimate of γ, and keep van Belle as the second θ_R proxy. Both must agree in sign with p < 0.01.
6. **Collinearity in G3.** Across the 140 Miras, θ_R sits in three gapped clusters (≤0.65, 0.85–1.45, ≥2.0) that line up with G and colour. Pre-register a check: if the VIF of log θ_R is above 5, γ is declared not identifiable, which leads to INCONCLUSIVE rather than PASS.
7. **H2 is weak as designed.** If R_PL comes from P alone, b_R is just the log P effect. plx_PL comes from saturated K. And b_d > 0 doesn't separate physics from instrumentals, because closer stars are also brighter. A sharper test uses angular scaling: σ_2D ∝ θ means slope ≈ 1 in log–log, and b_R ≈ b_d. Make H2 secondary. For CONFIRMED, require b_d > 0 (p < 0.05) and b_R's 95% CI to include b_d. Report b_R's significance, but only gate on it if its synthetic power is ≥ 0.8.
8. **Golden-Sample selection.** Check DR4 documentation for whether `EpochAstrometryGoldenSample` membership depends on astrometric quality. If it does, "0 astrometry cols in selection" isn't strictly true. Document it either way.

---

## 3. Thresholds and power

- **G1.1 is redundant and fragile.** The Stouffer z_mid, the sum of LRTs and the binomial count are highly correlated. Of the three, only the Stouffer is bounded per star: with B = 100, z_mid ≤ about 2.58. `emp_p_sum_lrt` is the statistic a single outlier star can drive, which is what happened with RED_CEPHEID (p_z = 0.857 but p_lrt = 0.0002). Make the Stouffer z_mid the only primary statistic. Make sum-LRT secondary, and add a leave-one-star-out rule: the gate must hold with any single star removed.
- **The `p_boot < 0.01` cliff (G2).** With B = 100, the smallest possible value is 1/101 = 0.0099, so the gate only passes with zero exceedances, and with B = 99 it could never pass. Define it explicitly as `n_exceed + n_ties == 0`, or switch to p_boot ≤ 0.05 with the exact discrete null rate as the binomial reference.
- **CV thresholds are poorly calibrated.** Under the synthetic null, median CV = −0.67 (p = 4.9e-5). So "median CV ≤ 0" in G2 passes too easily: a contaminated control at −0.2 would still pass. And "median CV > 0" in G1 has the same cliff as P3-v2's −0.0001. Replace both with null-calibrated rules: compare the Hodges-Lehmann shift to the simulated null CV distribution for the same stars. Require HL CI lower bound > 0 for G1. For G2 require HL ≤ the null 90th percentile.
- **The G1.3 window [0.03, 0.25] can't discriminate.** The known instrumental effect (0.15–0.30 mas) at θ = 2.47 mas works out to 6–12%, inside the window. The dev "signal" (15.3%) is also inside. Reaching 0.25 is defensible, since G-band Mira diameters exceed K-band diameters through TiO opacity. But first define θ_R explicitly as radius or diameter, because that's a factor of 2. Then make the window a plausibility check that leads to INCONCLUSIVE if violated, not something that supports CONFIRMED.
- **G3.2 compares point estimates.** "ρ(σ_2D) strictly exceeds ρ(jit), ρ(sfov), ρ(A1)" is a cliff. Use a star-level bootstrap of each Δρ and require the 95% lower bound > 0.
- **Power hasn't been tested under realistic misspecification.** The synthetics use a correctly specified model with perfect −1 FOV anticorrelation, no gate offsets, no chromatic residuals and no outliers. Size under those conditions hasn't been measured.

---

## 4. Amendments to fold into `P3_V3_FOV_RESOLVED_PREREG_LOCK.json` before freezing

1. **Kernel and code fixes.**
   - Replace `K_vfov` with the bivariate per-visit (σ_P, σ_F, ρ) effect, or add a `K_visit_common` term.
   - Assert the FOV field is in {0,1}; check the rank of `cf_c` in `X_fix`; assign CV folds by visit.
   - Lock the 1/2/4-day visit-gap sensitivity.
   - Lock the hardware-gate column rule, with gate offsets as flat fixed effects or a 2 mas prior.
   - Re-run dev calibration on the 381 dev stars and confirm null calibration still holds.
2. **End-to-end adversarial synthetics before the lock.** Simulate all 200 stars through the full G1/G2/G3 decision table under:
   - (a) a pure null;
   - (b) an instrumental-only null: ρ_FOV = −0.5 plus a shared visit term, G-dependent gate offsets with ψ interactions, a nonlinear chromatic 2D shift scaling with BP−RP, and 1–2 heavy-tail outlier stars;
   - (c) a Chiavassa signal at c = 0.10.

   Lock the estimated P(CONFIRMED | b) (target ≤ 0.01) and P(CONFIRMED | c) in the JSON.
3. **Primary statistic and robustness.** Use the Stouffer z_mid as the sole primary G1 statistic, with the leave-one-star-out rule and a pre-registered outlier rule (for example, transits with |M2 residual| > 5σ flagged blind to A2). Make sum-LRT and the binomial count secondary. Replace every CV and `p_boot` cliff with the null-calibrated or explicit-count definitions above.
4. **Within-star brightness/gate sub-gate (required for CONFIRMED).** Refit on dominant-hardware-gate-class or G ≥ 8.8 transits with gate × ψ nuisances, plus the LARGE > MED > SMALL dose-response at matched G. Put the subset sizes and their pre-computed power in the lock, and pre-specify that power < 0.8 leads to INCONCLUSIVE_UNDERPOWERED rather than CONFOUNDED.
5. **Rewrite G3 and H2.**
   - Add the K_s quality flag, cf_al-clamp flag and log P (with the P ≈ 1 yr sensitivity run) as covariates.
   - Use a SIMEX γ estimate.
   - Require γ's 95% CI to exclude 0 and to be consistent with slope 1 (angular scaling).
   - VIF > 5 leads to INCONCLUSIVE.
   - Use the Δρ bootstrap for component specificity.
   - H2 as in item 7 of section 2: b_d > 0 plus b_R consistent with b_d. b_R's significance only gates if its pre-computed power is ≥ 0.8.
   - Compute `p_8p_accel` under the M3_1D_FOV covariance.
6. **Close the decision table.**
   - Define θ_R as radius or diameter.
   - Turn the G1.3 window into an INCONCLUSIVE trigger.
   - Pre-specify the agreement criterion for the visit-averaged W-projection cross-check (same sign, ratio in [0.5, 2]); disagreement leads to INCONCLUSIVE.
   - Add explicit outcomes for G1-fail/G3-pass and G1-pass/G3-fail.
   - Record the production B, seeds and code hashes (`00_…` uses B = 30; the spec says B = 100) inside the SHA-locked file.

Item 2 is the most important amendment. The draft only reports power under a correctly specified model, and P3-v1 and P3-v2 failed on instrumentals, not on power.
