# Blind Adversarial Cross-Audit: `gaia_dr4_frontiers_20261207`

**Scope:** This audit uses only the dossier as submitted. No scripts or data were inspected. Arithmetic I re-derived from the quoted numbers (H0 scaling, a0→m2 for ASOI-02222, θ_E estimates, binomial null fraction) is marked ✔ where it checks out.

---

## 0. Cross-Cutting Findings

| ID | Sev | Finding | Required remediation |
|---|---|---|---|
| X-1 | **P0** | **ψ deg/rad bug propagation.** `dr4_lib.py` mis-handled 10/91 AW Per transits. Every result that used raw epochs before the fix is tainted until rerun: the van Maanen 2 BIC "refutation" (4B), the 6A anisotropy permutation tests, earlier AW Per numbers, and any Kepler-veto runs from the prior R2 round. The dossier never says which results predate the fix. | Rerun all of them with the fixed library. Record the code hash and run timestamp for every number in the ledger. |
| X-2 | **P1** | **Forking paths and moving thresholds.** The Track 3 mass split moves from 1.30/1.75 to 1.35. The 5A alias harmonic set and ±5% window look post hoc. The 5f cuts (`X>3`, `eff>0.25`, `ipd_mp<5`) were tuned on 20 survivors. 4A excludes CD-32 5613 after seeing the fit. | Pre-register cuts before any QUALIFIED promotion. Report results across the whole threshold grid, not at a single point. |
| X-3 | **P1** | **σ-inflation rhetoric.** `sqrt(2ΔlogL)` is quoted as a significance for two non-nested simple hypotheses with nuisance parameters at boundaries. Single p-values are quoted without trial factors. "11σ above zero" tests a hypothesis nobody holds. | Calibrate every significance by injection/null simulation, or report raw ΔlogL / Bayes factors with no σ language. |
| X-4 | **P1** | **Asymmetric scrutiny.** "Catalog corruption" hunting (4A) and alias hunting (5A) were applied only to outliers and to inconvenient objects. | Apply the identical forensic protocol to inliers and controls, and report how many changes it triggers there. |

---

## 1. P0 Findings (Fatal)

### Track 2
- **P0-2a: "Calibration" is actually reproduction.**
  - 100/100 within 1σ with median |z| = 0.14 is impossible for an independent estimate. The expected values are 68% within 1σ and median |z| = 0.674.
  - The fit reuses AGIS's own transits, weights and selection. So Δ(fit−cat) measures estimator agreement, not error calibration.
  - The R2 mandate (an epoch-astrometry validation of the Kepler closure/veto) is **not closed**. The dossier admits that no injection–recovery FP/FN or `PAIR_M1` holdout was run, and that injection test *is* the mandate.
- **P0-2b: The noise model is internally inconsistent.**
  - Transit χ²/dof median is 0.878 with `sig = max(e_formal, e_emp)`. So errors are inflated about 6%, which depresses the power of every BIC veto built on this engine.
  - AW Per's refit σ is 0.0323 mas against the catalog's 0.0154 (2.1× larger), which contradicts the "100% within 1σ" calibration narrative.
  - **Fix:** report the σ_fit/σ_cat distribution. Run the error calibration on independent truth: QSOs (plx = 0), cluster members (common plx), and odd/even transit split-halves.

### Track 3
- **P0-3a: The headline "Resolution of the Chae vs Banik paradox" and "Newton favored at 3.04σ" cannot stand.**
  - **Model inconsistency.** In the pooled sample the same forward model prefers α = 0.5 by ΔlogL = +9.14 (about 4.3σ by your own conversion). You attribute that to triples the `f_triple` nuisance failed to absorb. But if the triple model is misspecified badly enough to fake +9 in the pooled sample, it cannot be trusted to deliver −4.62 in the low-mass subset. Accept both or neither.
  - **Unphysical optimum.** α = 0.5 is not a physical theory; it is a misspecification signal.
  - **Jacobian and boundary problems.** `m_scale` running to 1.14–1.22 is the symptom you'd expect from either (i) a **sign error in the `+ln√m_scale` Jacobian** or (ii) a Jacobian applied once instead of ×N. The sign flips depending on whether `m_scale` multiplies the true mass or the observable, and a wrong sign rewards large `m_scale`. `f_chance ≈ 0` sits on a boundary, so Wilks' theorem does not apply.
  - **No injection–recovery.** Nobody has shown that a Newtonian mock with this selection, eccentricity law and triple fraction returns ΔlogL ≈ 0, or that a QUMOND+EFE mock returns α ≈ 1.
  - **Fix:** retract the headline. Verify the Jacobian sign analytically and by injection. Profile over the eccentricity distribution (Hwang+22 γ(s)), which is currently fixed even though it alone moves the result by ~0.8σ (2.86 → 3.63σ). Calibrate the ΔlogL distribution with ≥200 mocks per hypothesis.
- **P0-3b: The stratified and matched tests have no discriminating power.**
  - Low-mass ratio 1.032 ± 0.071 is about 1σ from *both* 1.0 and the expected QUMOND+EFE boost (roughly 1.1–1.2).
  - Matched ratio 1.037 ± 0.039 has a 95% CI of [0.967, 1.121] that contains Newton, MOND, *and* the original pooled 1.119.
  - "Completely collapses" and "pure Newton!" are false. The defensible claim is "non-diagnostic".
  - **Mislabelled regime.** g_N/a₀ = 0.75 is the transition regime, not "deepest MOND". The bins span only g_N/a₀ 0.75 → 1.12, a factor of 1.5, so there is essentially no lever arm in the predicted MOND boost between them. The "reverse-sign kill test" therefore tests contamination versus mass, not gravity.

### Track 4B
- **P0-4B: The flagship fails the filter that killed its rivals.**
  - ASOI-02222 has a_init ≈ 0.85 AU and e = 0.69, so its pre-AGB periastron is ≈ 0.26 AU. That lies deep inside the AGB tidal-engulfment radius (≈1–3 AU for 2–3 M☉ progenitors).
  - You killed EGGR 246, VVV J1411 and van Maanen on exactly this AGB/tidal logic, then crowned a candidate that violates it.
  - Separately, `a_init = a·(m1/2.0)` hard-codes a 2.0 M☉ progenitor. By IFMR, a 0.65 M☉ WD has a ≈2.5–3 M☉ progenitor, so a_init is overstated, not understated.
  - **Fix:** retract "post-AGB exoplanet". At most report "astrometric companion candidate requiring post-AGB dynamical delivery (scattering/Kozai)".
  - (The a0→m2 arithmetic itself checks out: a0 = 0.0109 AU, M_tot ≈ 0.653 M☉, m2 ≈ 2.86 M_J ✔.)

### Track 5C
- **P0-5C-a: The centroid-shift formula is invalid inside θ_E.**
  - For vB 10, θ_E ≈ √(8.144·0.08·169) ≈ 10.5 mas, while b_min = 2.1 mas, so u ≈ 0.2. The unresolved centroid shift is ≤ θ_E/√8 ≈ 3.7 mas and ≈1 mas at u = 0.2. It is not 11.2 mas.
  - With ΔG = 5.08 the lens contributes ~99% of the blended light. The observable blended shift is therefore ~1% of the source shift unless the pair is resolved.
  - **Fix:** recompute every event using the finite-u centroid formula plus lens-light dilution and resolution regime. The "Direct-GR-Mass flagship" labels are void until then.
- **P0-5C-b: Luhman 16A ignores binary orbital motion.**
  - Luhman 16AB has P ≈ 27 yr and a ≈ 3.5 AU at 2 pc, so A's barycentric reflex is about 0.8″ semi-amplitude.
  - A linear PM+plx extrapolation over 17 yr to 2034.47 cannot produce b_min = 0.131″. The error is of order the prediction itself.
  - The lens is also a binary, so the deflection model must be binary.
  - **Fix:** recompute with the published AB orbit, or retract the event.

### Track 6B
- **P0-6B: The H0 error budget is wrong.**
  - `H0 = 74.05 ± 0.37` (0.5%) fixes the parallax zero-point residual at 0 after `tentative_parallax_bias`.
  - Your own QSO check leaves a −8.9 μas residual, about 15% of the correction. QSOs (faint, blue) also do not calibrate the bright, red Cepheid regime (G = 6–11, gate/window transitions). Riess+21 had to fit an extra offset for exactly this reason.
  - A 9 μas residual on 0.3–0.5 mas parallaxes is 2–3% in parallax, ~0.05 mag, and **~2% in H0**. That is about 4× your quoted error.
  - On top of that, χ²/dof = 1.55–2.61 with fixed σ_int = 0.07, so the statistical errors are under-inflated.
  - **Fix:** fit the zero-point offset jointly with M_W (or marginalize it with an informative prior from bright-star calibrators). Fit σ_int freely. Restate H0 as an "MW-anchor rescaling with all other ladder terms fixed" (that is what the 73.24·10^{0.2(M+5.93)} formula is). Retract the ±0.37.
  - Arithmetic and sign conventions check out (73.74 / 65.95 / 74.05 ✔).

### Track 6C
- **P0-6C-a: θ_R is a deterministic function of (G, BP−RP).**
  - θ_R ∝ √F_bol/T_eff², so distance cancels. That means log θ_R ≡ f(G, BC(c), T_eff(c)).
  - "Controlling for (G, BP−RP)" leaves only the color-curvature of BC/T_eff as leverage. The slope 1.239 ± 0.204 (t = 6.07) is a collinearity artifact.
  - The bivariate slope 0.617 is equivalent to "AEN depends on brightness and color". Instrumental chromaticity and saturation produce exactly that.
- **P0-6C-b: The core control failed.**
  - The matched-slice LPV vs control AEN comparison gives p = 0.74, a null.
  - Everything after that point selects on the dependent variable (AEN > 1.5·floor). That truncation corrupts the regression slopes.
  - The Mira-vs-SRV contrast (p = 5.85e-10) is confounded with amplitude-driven instrumental effects: colour excursions of ~1 mag across the cycle under a fixed ν_eff in AGIS, gate/window switching as G sweeps 8–11, and saturation. These predict AEN ∝ amplitude without any convection.
  - **Fix:** run an amplitude-matched compact-variable control (Cepheids, RR Lyrae, eclipsing binaries with ΔG ≳ 1 but θ_R ≪ 0.5 mas). If they show comparable AEN, the effect is instrumental.
- **P0-6C-c: The "distance-invariance ICP" is algebra, not physics.**
  - σ_c = σ_θ·d and H_p ∝ (θ_R d)²/M, so d sits on both sides by construction.
  - β(dist) ≈ 0 says nothing about physical distance invariance. "Zero d-tautology" is false for this regression.

---

## 2. P1 Findings (Major)

### Track 2
- **AW Per uses the wrong comparison model.**
  - 6B says AW Per is a VIM solution (dD/dt = 0.59 mas/yr). Comparing a 5p refit to the "official 0.9269" mixes model classes.
  - Split-half (0.9587 ± 0.0654, 0.9535 ± 0.0403) vs full 5p (0.9311 ± 0.0323) differ by 0.4–0.6σ. No curvature-induced shift is demonstrated.
  - The significance of |a| = 0.1066 mas/yr² is not reported.
  - Transit counts conflict: 69 vs 91.
  - **Fix:** fit 5p+VIM and 7p+VIM. Report correlated-error Δ significances.
- **The sample is selected for easy stars.** "Unbiased" stars drawn from `EpochAstrometryGoldenSample` are selected for good behaviour. Add RUWE 1.2–2, crowded fields and G < 8 gated stars.
- **10 JerkColour controls is tiny.** r = 0.9999 is trivially driven by the dynamic range. Report the residual distribution normalized by σ.

### Track 3
- **The isolation veto is probably incomplete.** Was the 3rd-neighbour search run only against the 273,933 RV stars? If so, faint tertiaries are invisible. It must run against full `gaia_source` down to G ≈ 21.
- **Triple-veto efficiency depends on separation.**
  - In the 0.25–1.5 kAU control bin (1–6″ at 250 pc), the visual companion itself triggers the ipd/RUWE/RVS cuts. Wide pairs are not affected the same way.
  - So hidden-triple removal efficiency differs between bins, which is the exact confound you invoke. Quantify veto efficiency vs s with injected triples.
- **The f_triple = 3.2% fit is implausible.** Wide-binary inner-companion fractions are tens of percent. Either the cuts are extraordinarily efficient (demonstrate it) or `f_triple` is mis-defined.
- **RV systematics dwarf 5–20 kAU orbital velocities.**
  - Gravitational-redshift and convective-blueshift differences between unequal components are ~0.1–0.5 km/s, while v_c is ~0.2–0.4 km/s.
  - The `|dRV| < 3√(e² + v_c²)` cut uses a Newtonian v_c (a prior-dependent truncation) and preferentially removes unequal-mass bright pairs at large s.
  - State whether ṽ is 2D or 3D. If 3D: **P0**.
- **Perspective (projection) effects are not mentioned.** At 20 kAU they are ~0.01–0.02 km/s, a few % of v_c. They must be corrected using systemic RVs.
- **The mass calibration is not dynamical.** NSD masses are themselves M–L-relation masses, so this is circular. The bright-end N is unreported, yet the +12.2% correction drives the high-mass bin (v_tilde ∝ M^{-1/2}).
- **Edge selection depends on separation.** The BP 0/4/8 region has an outer boundary. Wide nearby pairs and their third neighbours are lost or falsely "isolated" near it. Apply an s-scaled edge buffer.
- **The Proxima test is non-diagnostic.** Bound in Newton implies bound in MOND, so P_bound = 100% discriminates nothing. The RV-difference convention for α Cen AB barycentre vs Proxima (GR redshift, convective blueshift, ~100 m/s) must be documented. Remove it from the gravity-test framing.

### Track 4A
- **The tension is not resolved.**
  - χ²(GR=1) = 13.33/5 gives p = 0.021. The scatter exceeds the errors, so β's ±0.117 must be inflated by √(χ²/dof) ≈ 1.6. Check scipy.odr `sd_beta` vs `cov_beta` scaling.
  - "Resolving prior 2.9σ tension" is false; the residual is ~2.3σ excess scatter.
- **Two inputs are contaminated by line-shift systematics.**
  - van Maanen 2 (DZ) has Ca II He-pressure shifts of order 5–20 km/s, comparable to the claimed agreement. Choosing the 1972 value after rejecting SIMBAD is a post-hoc data choice.
  - LAWD 96 is listed as "pure SPY DA" here but as a **DAP magnetic WD** in 5C. Zeeman shifts bias v_app. That is a cross-track inconsistency.
- **CD-32 5613 is a known DD candidate.** It must be excluded *a priori*, not tested both ways.
- **Selection and robustness.** Document all 19 NSD WDs with an inclusion/exclusion reason. Show `rv_astrom` is robust where DR4 reports `OrbitalAlternativeJerk` (van Maanen 2).
- **The follow-up targets are the wrong kind.** DQ, DZ and DQP (polarized/magnetic) atmospheres have the worst line-centroid systematics. HL 4 and EGGR 372 carry σ(rv_astrom) ≈ 16–17 km/s, comparable to the GR signal. Prioritize DA targets.

### Track 4B
- **Photocentre-cancellation applies to the flagship too.** An equal-luminosity double WD at P = 5.19 yr shrinks a0 arbitrarily, so the apparent 2.87 M_J is a lower-bound artefact. Test for over-luminosity (≈0.75 mag above the GF21 cooling track at fixed mass) and check SED/spectral composite signatures.
- **P ≈ 0.94× baseline with e = 0.69 is the classic regime for spurious high-e solutions.** It needs a raw-epoch posterior (MCMC/bootstrap) on P, e and a0, and a phase-coverage map.
- **The van Maanen refutation is overstated.** "REFUTED" by ΔBIC = 9.9 rests on an engine with uncalibrated detection power (Track 2) and the ψ bug (X-1). Downgrade to "not supported".
- **The mass inputs are wrong for WDs.** `nss_masses.m1 = 0.65` is an isochrone default and invalid for WDs. Use GF21 masses with uncertainty.
- **Two failure modes are conflated.** PG 0945+246 and LP 939-74 are *known* double WDs. Labelling them "scan-law aliases" mixes real binaries with alias artefacts. Separate them.

### Track 5A/5e/5f
- **The novelty claim fails.** Spurious Gaia orbits near scan-law/precession harmonics are documented in the DR3 literature (validation and spurious-orbit studies). "MAJOR CATALOG DISCOVERY" is retracted. The statistic is valid as a veto heuristic (null 17.4% ✔).
- **The alias control is wrong.** Confirmed BHs (1/26) have a completely different period distribution, and Gaia BH1's 185.6 d is your one hit. Use luminous `ORBITAL` solutions matched in P, G and significance as the control.
- **The alias rate implies low purity overall.** About 52% of short-P dark survivors are alias artefacts, and aliases at unlisted harmonics (121.75, 45.7, 31.5 d…) are untested. So the 48-survivor census likely has purity ≲ 50% across the board. Validate the long-P survivors with raw epochs before naming anything.
- **The recall metric is uninformative.** 11/11 recall on confirmed BHs is circular because they are selected as massive dark companions. Report the false-positive rate. Reconcile 11 vs 26 `conf=1` objects.
- **The look-elsewhere effect is uncorrected.** With ~1,026 candidates, Gaussian expectations are ~6 at ≥2.5σ (the Tier-2 objects are at the chance level) and ~0.2–0.6 at ≥3.2–3.6σ. Orbital-solution errors at sig ≈ 15 at G ≈ 18–19 are non-Gaussian, so the Gaussian X_free_twin is unreliable.
- **"Dormant NS" and "lower-mass-gap" labels ignore alternatives.** The twin-MS test does not exclude a **double-WD or WD+faint-MS inner binary** (e.g., 1.0+0.94 M☉ is dark). Retract the labels.
- **The stellar parameters are weak.** m1 and A_G come from GSP-Phot at G ≈ 18–19, which is degenerate. The M0V m1 = 0.46 looks low. Get spectroscopy.
- **Phase coverage is missing.** `largest_gap_in_phase = NaN`. Raw-epoch refits (DR4 epoch astrometry) are mandatory.

### Track 5B/5C
- **5B contradicts 6A.** 6A cites Kervella's N = 62 *single accelerating* exoplanet candidates, while 5B finds *zero* singles with m2_min(10 AU) > 9 M_J. Reconcile. The likely cause is that the "single + valid rv_spect" definition excludes exactly the stars a dark companion would flag. The "clean null" must be stated as an occurrence-rate upper limit with a completeness map in (m2, a, phase).
- **No b_min uncertainties.** At G ≈ 19–21, background σ_μ ≈ 0.3–0.5 mas/yr extrapolates to mas-level errors by 2026–2035, comparable to the 2.1 mas b_min. Two-parameter background sources are unpredictable. Propagate full covariances.
- **The 5C self-audit is sound.** The catalog-level retroactive RUWE/AEN dead-end is correctly diagnosed. Note that the retroactive-vs-future comparison is confounded by design, since lens proximity during DR4 differs.

### Track 6A
- **The study has no power.**
  - With N = 56, the 80%-power detectable |ρ| ≈ 0.37.
  - Restricting to `vari_rotation_modulation` stars truncates the activity range.
  - Expected spot jitter (≲ few μas) is far below per-transit noise.
  - "NOT driven by population-level magnetic bias" is an unjustified inference from an underpowered null.
- **The anisotropy tests need rerunning** after X-1. Shuffling breaks temporal correlation, and "2D" residuals require AC data that are only available for bright windows. Specify.

### Track 6B
- **Core definition is inconsistent.** "All N = 74 non-outlier" conflicts with core N = 65. Define outlier rejection once, a priori.
- **AW Per's parallax choice is undocumented.** 5p, 7p and VIM differ by ~3%. State which one enters "Final".

### Track 6C
- **The convection comparison is mis-scaled.** Chiavassa+18 predicts a 2D photocentre rms; Gaia AEN is a 1D-AL excess absorbing all model error. There is a √2 projection factor plus additive instrumental terms, so the "5.50% matches 5–11%" is not a confirmation.
- **The BC_G extrapolation biases radius.** It extrapolates to BP−RP = 6–7.3, and the R_au ∈ [0.3, 12] cut is applied on this biased quantity. Mira parallaxes are themselves photocentre-biased.
- **The control sample mismatches the targets.** Controls are <250 pc and LPVs <500 pc, with differing G distributions. The admitted caveat is itself disqualifying.

---

## 3. P2 Findings (Minor)

- **T2:** state the AGIS-used vs total transit counts for each control. Rename "calibration" to "forward-model reproduction".
- **T3:** list all 5 vetoed NSS/RVS tables with hit counts per s-bin. Quote chance-alignment contamination for the control bin too. Report whether matching was with replacement (if so, the bootstrap must resample pairs).
- **T4A:** the "11.0σ above 0" headline is uninformative. Remove it.
- **T4B:** the "complete all-sky census" covers only `GaiaExoplanetCandidates`. Rename it. EC 09395-1518 at sig = 3.71 should not be called a survivor.
- **T5A:** the `nss_masses.flag` decoding must cite DR4 documentation, not inference.
- **T5C:** state the deflection metric behind the "≥30 μas" event threshold. The LAWD 37 timing (2020.06 vs McGill+23's ~2019.9) is worth a precise comparison.
- **T6B:** the "−10.9% cosmology trap" is just a ~59 μas offset on sub-mas parallaxes. It is a procedural note, not a finding. The binary-vs-clean "opposite direction" remark is at 1.5σ and irrelevant to the tension.
- **T6C:** state the SIMBAD-type heterogeneity and the saturation regime (G < 8).

---

## 4. Track-by-Track Verdicts

| Track | Verdict | Exact remediation |
|---|---|---|
| **2** | **PROVISIONAL / NARROW** | Narrow claim "5p/7p engine reproduces AGIS" is acceptable. R2 mandate **NOT closed**. Required: injection–recovery FP/FN for 7p+Kep vs 6p/7p (≥1,000 injections across P, e, a0, G); `PAIR_M1` locked holdout; independent-truth error calibration (QSOs, clusters, split-half); AW Per with VIM term. |
| **3** | **RETRACT / FAIL** (headline); residual **PROVISIONAL / NARROW** | Retract "paradox resolved" and "Newton 3.04σ". Admissible claim: "pooled raw boost is mass-dependent, contamination-dominated, and the current sample cannot discriminate Newton from QUMOND+EFE." Required: Jacobian sign proof plus mock injection; eccentricity-law profiling; full-catalog isolation; separation-dependent triple-veto efficiency; perspective correction; pre-registered mass split; ΔlogL null distributions. |
| **4A** | **PROVISIONAL / NARROW** | Retract "tension resolved". Report β with χ²-inflated errors. Exclude DZ, magnetic and DD objects a priori. Report a DA-only fit. Reconcile LAWD 96 (DA vs DAP). Retarget follow-up toward DA WDs. |
| **4B** | **PROVISIONAL / NARROW** (vetoes); flagship interpretation **RETRACT** | Keep the forensic veto catalogue. Retract "post-AGB exoplanet" for ASOI-02222 (fails your own AGB criterion). Require a raw-epoch posterior, an over-luminosity/DWD test, GF21 m1, and van Maanen rerun post-fix. |
| **5A/5e/5f** | **PROVISIONAL / NARROW** | Retract "major discovery" novelty, "dormant NS" and "mass-gap" labels. Required: matched luminous control for the alias rate; extended harmonic list; FP-rate estimate; LEE-corrected X statistics; raw-epoch refits and phase coverage; spectroscopy (RV semi-amplitude check: K₁ ≈ tens of km/s expected); double-WD alternative addressed. |
| **5B/5C** | **PROVISIONAL / NARROW** | 5B: reconcile with the N = 62 accelerators; restate as completeness-limited rate bounds. 5C: recompute all events with finite-u centroid plus blending; **recompute Luhman 16A with AB orbit**; propagate b_min covariances. Catalog-level retroactive detection dead-end is VALIDATED. |
| **6A** | **RETRACT / FAIL** (as an inference) | Recast as "underpowered null; no constraint." Rerun anisotropy post-fix. |
| **6B** | **PROVISIONAL / NARROW** | Sign convention `plx − tentative_parallax_bias` is VALIDATED. H0 values must be refit with a free zero-point offset and free σ_int, labelled as an MW-anchor rescaling. Retract the ±0.37 precision. |
| **6C** | **RETRACT / FAIL** | Collinear θ_R regression, d-tautological ICP, failed control, amplitude/chromaticity confound. Revival requires the amplitude-matched compact-variable control plus raw-epoch per-transit colour-dependent residual modelling. |

---

## 5. DDRA Ledger Governance

**Promote to `QUALIFIED`** (methods or facts only, no physics claims):
1. **`gaia_dr4_parallax_bias_convention`**: `plx_corr = plx_dr4 − tentative_parallax_bias`, sign verified on QSOs. Attach the caveat that the residual is −8.9 μas faint/blue and unvalidated for bright/red sources.
2. **`dr4_lib_psi_unit_fix`** as an **erratum entry** with a mandatory rerun list (X-1). It qualifies the fix, not the downstream results.
3. **`epoch_engine_5p7p_forward_reproduction`**, qualified *only* as "reproduces AGIS 5p/7p astrometric parameters on golden-sample stars". Explicitly **not** a detection/veto calibration.
4. **`nss_scanlaw_alias_veto`** as a conservative *veto rule*, with the harmonic list and ±5% window frozen in advance. Novelty is not claimed.

**Keep `PROVISIONAL`:**
- `gaia_dr4_kepler_closure_and_epoch_veto_v1` (the R2 mandate is unmet)
- Track 3 wide-binary likelihood
- 4A β fit
- 4B flagship plus BD-mass survivors
- 5f dark remnant candidates (2 primary + 4 Tier-2)
- 5C event list (after recompute)
- 6B H0 numbers
- `nss_masses.flag` decoding (pending documentation)

**Record as new `DEAD-END`:**
- **DEAD-new-1:** "Catalog-level DR4 RUWE/AEN detection of retroactive astrometric microlensing on faint backgrounds" (lens-halo contamination dominates; median 8.9× the predicted signal).
- **DEAD-new-2:** "Pooled (unstratified, unmatched) median-ṽ ratio as a wide-binary gravity test" (contamination-dominated, mass-dependent).
- **DEAD-new-3:** "Catalog-level activity-index vs astrometric-jitter correlation on <10 pc stars" (no physical power at Gaia per-transit precision).
- **Extend DEAD-24:** "Catalog AEN as a Mira/AGB convection-cell photocentre proxy, absent an amplitude-matched compact-variable control" (6C fails the same control logic DEAD-24 recorded).

**Rejected from the ledger outright:** "paradox resolved", "GR tension resolved", "post-AGB exoplanet", "dormant NS / mass-gap", "major catalog discovery", "H0 = 74.05 ± 0.37".
