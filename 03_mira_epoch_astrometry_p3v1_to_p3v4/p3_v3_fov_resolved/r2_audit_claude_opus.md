# R2 Post-Unblinding Referee Audit: Study P3-v3 (FOV-resolved, strictly classical)

I used all 4 allowed inspections: the full lock JSON, a targeted grep plus lines 78–497 of `p3v3_engine.py`, and a decision-logic grep of `05_run_locked_p3v3_analysis.py`. I did not open `05_locked_p3v3_results.json`. I took your quoted numbers as given and did not recompute anything.

---

## 1. Protocol and code compliance

**Matches the lock**
- **Nesting.** `fit_sum_bv` starts from `A2 = 0.0`, optimises the separate `A1 = 0, A2 > 0` face and the interior face, and asserts `|ll_chk − best_ll| < 1e-6` (`p3v3_engine.py:253-298`). The LRT is non-negative by construction.
- **Colour factor.** The raw uncentred `cf_al` goes through a QR orthogonal check with a clean 7p fallback and no ridge (`:90-103`).
- **CV is leakage-free.** Folds are assigned per visit (`:346-347`). Nuisance standardisation, the gate reference class and all hyperparameters are refit on the training mask in each fold (`:384-392`). The predictive density is the joint `V_s`, including fixed-effect uncertainty (`:366-367`). Failed folds return NaN, with no `-1e6` sentinel.
- **Empirical combination.** Observed p-values use `(B+1)`. The leave-one-out null uses `B` with `B−1` comparators, so the two are consistent (`:467, :478`). The MC uses a plus-one p and fixed seed `20261208`.
- **Decision table.** The code applies `CONFIRMED` only if all of `g1, g2, g3, plaus, sens_agree` pass (`05_run…:503`). G1 implements `p < 0.001`, LOSO `< 0.005` and CV lower bound `> 0` (`:468-470`). `sens_agree` uses `p < 0.01` on each sensitivity, which is stricter than the lock's "agree in sign".

**Protocol deviation that affects the verdict**
- **D1. G2(3) is not implemented as locked.** The lock requires "LARGE > MED Mann-Whitney p < 0.05 **in overlapping G regime**". The code runs Mann-Whitney on the full subpools (`05_run…:428`). The only overlap subset it computes is a BP-RP overlap, which is a different control. The lock itself pre-registers the overlapping-G subset as `medG_ge_8p8`: LARGE 10, MED 14. I did not inspect the line defining `g2_dose_ok`, but the reported `p = 6.21e-7` is the full-pool test. The G2(3) criterion as locked has therefore not been evaluated. If it fails, the lock's own table gives `INCONCLUSIVE_OR_CONFOUNDED`. This is the main reason the verdict below is conditional.

**Minor implementation issues (none of these change the verdict)**
- **CV folds are contiguous time blocks** (`floor(arange·5/n_vis)`, `:346`). Each test fold is about 1.1 yr of data that the model must extrapolate or bridge. This systematically rewards long-coherence structure (ell of 400 d or more) over stochastic structure on the scale of `P_puls`. A CV-HL of +3.13 should therefore be read partly as evidence of predictable long-timescale sky-plane wander, not specifically of convection. In the synthetic suite, the Chiavassa-level injection (`c = 0.10`) gave CV-HL < 0 and failed G1. The real signal behaves differently from the injected model.
- **Silent jitter on `S`.** `reml_details` silently adds `1e-10` or `1e-8·I` to `S` if Cholesky fails (`:163-168`). This is a covariance jitter, not a fixed-effect ridge, and is numerically negligible. Still, "zero silent regularisation" is not literally true.
- **The condition guard is mis-scaled.** It uses the ratio of the Cholesky diagonal (`:180`), which is about √cond, applied to unscaled columns (`ty²`, `pf`). It did not fire (0 `cf_dropped`, 200/200 with 5/5 folds), so this is latent only.
- **The profile is single-chain** with `maxiter = 60` (`:322`). It can under-maximise the profile at large `A2`. If anything that biases G3 slightly conservative.
- **The lower bound of `A1` in the profile is `1e-4`**, not exactly 0. This is negligible.

**Blindness.** Hashes are verified twice and there is zero overlap with the 463 prior stars. The Golden-Sample caveat is correctly disclosed. Membership may encode astrometric quality, which more likely biases against large-excess stars than towards them.

---

## 2. Adversarial critique of confounders and failure modes

**A. Gate 4 × extreme redness (the main unresolved confounder).**
- Pre-registered balance was already poor. `frac_g_lt_8p8` has SMD +2.56 (arm A) and +1.70 (arm B), and `med_bprp` has SMD +2.06 and +3.82.
- No compact control exists in the Gate-4 × `BP-RP ≳ 5.5` cell. The 6 Gate-4 Cepheids are blue. The 5 Gate-4 SMALL Miras have `BP-RP ≈ 4.1`. SRV has 0 Gate-4 stars.
- The single-hardware-gate refit removes gate transitions. It cannot remove a residual that is constant within Gate 4 and depends on colour or time, such as LSF/PSF chromaticity extrapolated beyond the calibrated colour range and modulated by the strong colour cycle of Miras. The smooth `dC·sin/cos` nuisance terms (prior sd 0.5 mas) absorb only the linear part.
- **Mitigating evidence:**
  - Within Gate-4 Miras, Spearman is +0.725.
  - Within the single-gate subset there is no brightness trend: 0.376 for `G ≥ 8.5` vs 0.350 for `G < 8.5`.
  - In the collinear G3 sensitivity, at fixed θ, redder stars give *smaller* excess (`bprp −0.21`). This is the opposite sign to a naive redness systematic, though VIF > 5 limits how much weight it can bear.
- **Weak counter-evidence:** the "non-Gate-4 LARGE = 0.924" figure rests on N = 2. The non-Gate-4 trend (ρ = +0.384) is carried by MED (N ≈ 9) against SMALL (N ≈ 40).
- **Inconsistency to reconcile.** 63/65 LARGE stars are Gate-4, which you describe as `G < 8.8`. Yet the lock counts 10 LARGE stars with median epoch `G ≥ 8.8`. That implies the onboard gating magnitude differs from epoch G for extreme-red sources. If so, "Gate 4" is partly a redness class, which reinforces confounder A.

**B. `frac_hw_gated` does not vary.** Its median is 1.00 in every subpool, so the G3 "hardware control" is nominal. G3 controls for nothing hardware-related. The hardware defence rests entirely on G2(2).

**C. γ_midIR = 1.54 against γ_2MASS = 0.96.**
- The AKARI 9 µm and IRAS 12 µm bands sit on the **10 µm silicate dust feature** of O-rich Miras. θ_midIR therefore carries a dust-emission and mass-loss component, so it is not a purely photospheric radius.
- A slope above 1 against a dust-inflated proxy points to the excess tracking circumstellar dust or mass-loss, or a correlate such as pulsation amplitude, more strongly than photospheric size.
- 2MASS is saturated for 65/65 LARGE stars, and single-epoch K for a Mira varies by about 1 mag. Errors-in-variables therefore attenuate γ_2MASS towards 0, so its agreement with 1.0 is partly fortuitous.
- The two radius proxies do not jointly pin down geometric (γ = 1) scaling.

**D. `col_span_95_5` is positive in the mid-IR model, and H2 gives `b_R = +3.46 [2.21, 4.87]`.**
- Excess grows with the colour-cycle amplitude.
- σ/R would scale roughly as R^2.5 at fixed distance. Because R_PL is a deterministic function of log P, this is really a steep **period** dependence. Simple photospheric convection with a constant fractional displacement does not predict that. Pulsation amplitude, mass-loss, dust asymmetry, or a colour-cycle-driven chromatic residual all would.
- `b_d = +0.74` is consistent with *any* phenomenon whose angular size scales as 1/d. That includes binary wobble and dust asymmetry, not only convection.
- **Key logical point:** angular radius scales as 1/d, so dose-response in θ cannot discriminate convection from any other angular-scale phenomenon.

**E. `log_sig_al_pred` = −1.28.** At fixed θ, the excess is larger where formal precision is better. This is either residual detection or estimation selection, or a bright-regime instrumental association. It does not support a purely astrophysical reading and should be reported.

**F. ell₂ hitting the 600 d bound (about 25% of the 34 significant stars).**
- These components have coherence comparable to a large fraction of the baseline. They are degenerate with jerk and orbital curvature that the quadratic 7p/8p motion model does not absorb, which is exactly what unresolved long-period companions produce.
- Combined with the contiguous-block CV, this subset probably contributes disproportionately to CV-HL.
- Median ell₂/P = 0.71 for the remaining stars is compatible with stellar-surface timescales. The bound-hitting subset is not.

**G. Cepheid `emp_p_sum_lrt = 1e-4` and the leaky acceleration filter.**
- The primary statistic (Stouffer) passes, and the sum-LRT is outlier-dominated, so the gate stands.
- However, this shows two things:
  1. The 2D-excess estimator responds to binarity.
  2. The `p_accel ≥ 0.01` filter **retained** a probable orbital binary, `5884729035255064064` (`p_accel = 0.0102`).
- The acceleration-filtered G1 result (N = 60) is therefore not a binary-free result. A binary rate of about 5–10% cannot produce 34/65 significant stars, but binaries can inflate both the amplitude and the CV gain.

**H. Amplitude.**
- The median σ_2D/θ_R of 0.187 sits inside the very wide locked window [0.03, 0.25]. It is about 1.7–3.7× the 5–11% Chiavassa+2018 convention that the lock itself cites, and the synthetic `c = 0.10` recovered 0.092.
- The observed excess is too large to be "Chiavassa-level convection" without an extra contribution, whether astrophysical or instrumental.

**I. Gaussian-null calibration.** The empirical p-values are parametric bootstraps from the fitted M3_1D_BV Gaussian null, and they are exact only under that model. Heavy-tailed epoch errors at very bright magnitudes would inflate significance. The LARGE median `min_G_ep` is 6.88, so some epochs approach the regime where gating is insufficient. The compact controls cannot test this, because they never reach that brightness.

---

## 3. Final verdict and DDRA disposition

**ACCEPT CONFIRMED_2D_SKY_EXCESS (with mandatory caveats), on condition that Check 1 passes.** If Check 1 fails, the lock's own table forces **DOWNGRADE TO INCONCLUSIVE_OR_CONFOUNDED**, and that must be applied without discretion.

The statistical detection holds up. It is significant at the MC floor, survives leave-one-star-out, has positive whole-visit CV, is robust to visit gaps, period aliasing, the W operator and the single-gate refit, and both separate controls are null. I found no leakage, no moved goal-posts in the code I inspected, and no numerical defect that would manufacture the signal. What the evidence does not support is any mechanistic reading.

**DDRA ledger classification:**
`CONFIRMED_2D_SKY_EXCESS — PHENOMENOLOGICAL; MECHANISM_UNRESOLVED; GATE4×EXTREME-RED INSTRUMENTAL RESIDUAL NOT EXCLUDED BY MATCHED CONTROL; CONDITIONAL ON G2(3) LOCK-LITERAL CHECK`

**What can be claimed:**
- A pre-registered, blind, confirmatory detection in Gaia DR4 epoch astrometry of a time-correlated, scan-angle-coherent (sky-plane) astrometric excess in large-angular-radius O-rich Miras.
- Median σ_2D ≈ 0.5 mas, about 0.19 θ_R(mid-IR proxy).
- The excess is monotonic in angular-radius proxies across 140 Miras.
- It is absent in bluer and fainter compact controls.
- It survives a within-star single-hardware-gate refit.

**What cannot be claimed:**
- Detection of convective or granulation photocentre motion.
- Agreement with Chiavassa+2018 amplitudes.
- Geometric γ ≈ 1 scaling.
- Exclusion of instrumental effects in the Gate-4 × BP-RP > 5.5 regime.
- Exclusion of unresolved companions or asymmetric dust scattering.
- Per-star mechanism attributions.
- Any non-classical interpretation.

---

## 4. Post-audit checks on cached data (3; none of them alter the locked pipeline)

1. **Lock-literal G2(3) (decisive).** Run one-sided Mann-Whitney(LARGE > MED) on `sigma_2d_sky`, restricted to the pre-registered overlapping-G subset `medG_ep ≥ 8.8` (LARGE N = 10, MED N = 14). Pass requires `p < 0.05`. Report it alongside the full-pool `6.21e-7`, and apply the lock table mechanically. Also reconcile why 10 LARGE stars with median `G ≥ 8.8` are classed as `dom_hw_gate == 4`.
2. **Long-coherence and binary subset.** On LARGE, recompute `emp_Z`/`emp_p`, CV-HL with 95% CI, and median σ_2D/θ_IR after excluding stars with `ell2_sky_d ≥ 570 d`. Separately, exclude stars with `p_8p_accel < 0.05`, a stricter threshold than 0.01. Report what fraction of the total CV gain comes from the `ell2 ≥ 570` subset.
3. **Confounder-adjusted dose-response inside Gate 4 and inside LARGE.** Among `dom_hw_gate == 4` Miras (N = 89), compute partial Spearman(log θ_IR, σ_2D | med_bprp_ep, col_span_95_5, med_G_ep, logP) with a 5,000-resample star-level bootstrap CI. Repeat within LARGE alone (N = 65). If the partial correlation within Gate 4 collapses to zero, the angular-scale interpretation cannot be separated from a Gate-4 × colour residual. That should be recorded as a caveat upgrade, not a verdict change.

---

## 5. Mandatory caveats (to be printed verbatim)

- "The detected quantity is a phenomenological sky-plane astrometric excess; this study does not establish its physical mechanism, and convective photocentre motion, unresolved companions, asymmetric circumstellar dust scattering, and Gate-4 × extreme-colour PSF/LSF residuals remain viable contributors."
- "63/65 FRESH_LARGE_MIRA stars are dominated by hardware Gate 4, and no compact control exists in the Gate-4 × BP-RP > 5.5 regime; the within-star single-gate refit excludes gate-transition artefacts but not a gate-constant, colour-dependent calibration residual."
- "The median excess (σ_2D/θ_R ≈ 0.19 using a mid-IR radius proxy that includes 10 µm silicate dust emission) exceeds the 5–11% amplitude of 3D convection models by ~1.7–3.7×; the steep scaling (γ_midIR = 1.54, b_R = 3.46) and positive colour-span dependence are not predicted by photospheric convection alone."
- "Angular-radius dose-response cannot discriminate convection from any phenomenon whose angular amplitude scales as 1/distance; about 25% of significant stars have GP coherence times at the 600 d prior bound, compatible with unmodelled orbital curvature, and the p_accel ≥ 0.01 filter demonstrably retained a probable binary Cepheid."
- "Empirical significances are parametric-bootstrap calibrations under a Gaussian null model; the G2(3) dose-response criterion was evaluated on full subpools rather than the pre-registered overlapping-G subset, and the verdict is contingent on the lock-literal re-evaluation [result: ____]."

---

## 6. Quantum labelling check

- The lock declares `"strictly_classical": true`.
- No quantum framing appears in the model specification, the gates, the decision table, or the engine and runner code I inspected.
- **Archival hazard:** the parent directory is named `gaia_dr4_quantum_pilot_20261208`. Make sure that path string does not end up in the report title, the DDRA ledger entry, or figure captions, where it could be read as framing.

**Confirmed: 0 quantum claims.**