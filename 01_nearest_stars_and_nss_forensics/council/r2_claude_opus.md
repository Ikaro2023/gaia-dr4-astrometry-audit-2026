# Round-2 Adversarial Audit: `kervella_gaia_dr4_r1_20261206`

**Scope.** I audited the dossier text only. I ran no tools, so I could not check catalog values, datamodel semantics, or external citations. I re-derived the arithmetic where the dossier gave enough numbers.

**Arithmetic that reproduces:**
- Track 1E: β = 1.372 ± 0.129, χ²(β=0) = 117.7, χ²(β=1) = 12.4.
- van Maanen BICs: 5p, 7p and 9p.
- Tabit: expected tangential acceleration ≈ 21.6 mas/yr².
- POPPER combined_e: E4 × E1 × E2 × E3 × E5 = 2.16e267.

**Physics checks that hold:**
- The derivation of Γ_K ≤ 1 is correct.
- Γ_K is conservative. An inflated m₂ sits in the denominator, so a violation is robust to a wrong catalog mass.
- The NSS van Maanen acceleration (1.331 mas/yr², collinear with proper motion) would need v_r ≈ −940 km/s if it were perspective acceleration. That is physically absurd and independently supports Track 1B. The 7p value of 0.030 mas/yr² corresponds to about 21 km/s, which is consistent.

---

## 1. Severity-Tagged Findings

### P0: Critical / Blocking

| ID | Track | Finding | Required action |
|---|---|---|---|
| **P0-1** | Firewall E4 + POPPER | **E4 (e = 1.63e242) has no stochastic null.** The fraction of zero error fields is a fixed property of a published table, and an e-value needs a null P with E_P[e] ≤ 1. The value means nothing. **POPPER combined_e = 2.17e267 is the product E4·E1·E2·E3·E5.** A product of e-values is valid only if they are independent or sequentially valid. E2 and E5 share the DACE/NSD inputs, E1 is circular (P0-2), and E4 is invalid. A global null spanning unrelated claims ("none of these anomalies is real") is also scientifically empty. | Drop E4 from the e-framework and report it as a count with a schema check. Delete the POPPER "FALSIFIED" verdict. If a combination is needed, use the arithmetic mean of e-values, which is valid under arbitrary dependence, or report per claim. |
| **P0-2** | Track 2 (T1/E1) | **The heavy-vs-control comparison is circular.** The groups are defined by m₂ = m₁\|a₁\|/\|a₂\|. Selecting large \|a₁\|/\|a₂\| mechanically selects large \|a₁−a₂\|, which is the numerator of Γ_K. So these are not independent evidence of a pipeline flaw: Mann-Whitney p = 4.2e-17, RW adj_p = 0.0002, e = 3.3e17, and Spearman(Γ_K, m₂). **Spearman(a₁/a₂, m₂) = 0.874 is a pure tautology**; ρ < 1 only because m₁ varies. The physical claim survives on the per-object one-sided 3σ tests. | Remove these statistics from headlines and from the firewall. The evidence is the per-object violation count with a false-positive rate calibrated on noise (see P1-14). |
| **P0-3** | Track 3 (T5) | **The \|D_VIM\| vs amplitude anti-correlation (ρ = −0.58) is predicted with no companion at all.** σ(D_VIM) scales as 1/amplitude, and the magnitude of a noisy vector has Rice bias. Low-amplitude Cepheids therefore show inflated \|D_VIM\|. The inference "confirms flux dilution, falsifies chromaticity" is invalid as stated. | Test D/σ_D or the debiased \|D\|² − σ_D² against amplitude, or simulate the null. Until then, withdraw the flux-dilution claim and the T5 rejection. |
| **P0-4** | Track 4 | **The "40% hidden SB1/unbound" smoking gun has no RV noise model.** Gaia RVS per-star errors for G_RVS ≈ 11–14 are about 1–6 km/s, so σ(ΔRV) often exceeds 2 km/s. A 40% rate of \|ΔRV\| ≥ 2 km/s can arise from noise alone. **The dossier also contradicts itself: the firewall did not reject T7 (adj_p = 0.117).** | Use \|ΔRV\|/σ_ΔRV together with a v_max(s) bound. Report the expected noise-only fraction. Remove "smoking gun" wording. |
| **P0-5** | Track 1A | **The HARPS-2015 attribution contradicts the data.** (a) The northern asymmetry (33/44 positive; 9 vs −4 above 5σ) cannot come from a HARPS-only mechanism. (b) DACE normally treats HARPS03 and HARPS15 as separate instruments with free offsets; this must be checked per series. (c) **The cited southern-star residuals (+0.12 to +0.71 m/s/yr) match each star's own secular acceleration μ²d.** My rough PM-based estimates are τ Cet ≈ 0.31, HD 192310 ≈ 0.3, HD 4628 ≈ 0.3, ζ Tuc ≈ 0.8 and δ Eri ≈ 0.12 m/s/yr. A positive monopole is the textbook signature of a *mixture* of corrected and uncorrected secular acceleration. The global slope (β ≈ −0.05) is pinned near zero by Barnard's Star's leverage at x = 4.54. | Remove the HARPS attribution. Using the table's own `persp_accel_rv`, regress residual against persp per subgroup, excluding Barnard and with a leverage-robust estimator. Pull DACE epoch RVs before naming any mechanism. Check other instrument upgrades too (SOPHIE 2011, HIRES 2004). |
| **P0-6** | Track 1E | **The pilot's own numbers reject GR.** β = 1.372 ± 0.129 is 2.9σ from 1. χ²(β=1) = 12.4 on 2 dof gives p ≈ 0.002. Using the raw-epoch rv_astrom (−18.25) instead of the NSD value moves van Maanen's v_gr to 57 km/s and makes the tension worse. Any "consistent with GR" framing is invalid. | Report the tension explicitly. Build an error budget that includes predicted-v_gr uncertainty from M and R, line-shift physics for 1970s Ca II RVs, and the choice of rv_astrom. |
| **P0-7** | Track 1A (T4/E5) | **The "decisive" RVS flatness test is mathematically mismatched and underpowered.** The dossier compares std_robust with the *total* predicted drift Δ. A linear drift has std = Δ/√12, which gives: G 111-47 predicted 0.43 vs observed **0.365**; G 144-25 0.49 vs **0.64**; Ross 1015 0.15 vs **0.417**. These values are consistent with the drift, not "4× smaller". χ² p ≈ 0.9997 means the RVS errors are overestimated, and an omnibus χ² test has little power against a linear trend. Abbe < 1 in 4 of 6 stars is weakly trend-like. "6/6 completely flat" is unsupported. | Fit a WLS slope ± σ per star with renormalized errors, overlapping the DACE time window. Compare each slope with the predicted one and report z-scores. Tabit (an astrometric argument) is unaffected. |

### P1: Major / Must-fix before promotion

| ID | Track | Finding | Required action |
|---|---|---|---|
| P1-1 | 1A | The quiet-sample regression selects on the dependent variable (\|accel_spect\| < 2). That truncation attenuates β. The WLS errors are not scaled by √(χ²/dof), and a few stars (Barnard, τ Cet) dominate. | Fit without the y-cut, using a robust/Huber estimator, scaled errors, and leave-one-out. |
| P1-2 | 1A | The binomial test assumes independent signs and no selection in which stars have a DACE trend. The sign convention of `accel_spect` is not cited. | Confirm the selection rule and sign convention from Kervella's column description. |
| P1-3 | 1A | The WD "unsubtracted perspective" finding may be a documented design choice, with accel_tan reported raw so that rv_astrom can be derived from it. Selecting accel_tan_snr > 2 makes \|cos\| ≈ 1 expected. The other 5 of 19 rv-NaN WDs are unexplained. | Read the column definitions. Frame this as "should be flagged so users don't read it as a companion signal", not as an error. |
| P1-4 | 1B | **van Maanen: the decisive test is missing.** Refitting with fixed P and e and a free amplitude is weaker than evaluating the χ² of the *full published* OrbitalAlternativeJerk solution (orbit + accel + jerk) on the 711 observations. A free-period periodogram near 6.24 d and its aliases is also missing. | Compute χ²_NSS − χ²_7p on identical data. |
| P1-5 | 1B / 3 | **The raw-epoch refit code is not validated.** The AW Per split halves (0.9478 and 0.9476 mas) agree to 0.2 µas, which is implausible given a per-half σ of 20 µas or more. They also *disagree* with the full-fit 0.9269 by 21 µas. This points to a refit bug or a shared constraint, and the same code produces the van Maanen results. | Reproduce the catalog 5p/7p solutions for at least 50 control sources within errors before relying on any raw-epoch result. |
| P1-6 | 1B | "139 non-AGIS observations likely triggered the NSS blow-up" is speculation. | Label it as a hypothesis, or refit with those observations included. |
| P1-7 | 1B | L 88-59: the DR4 candidate table may carry DR3 candidates on purpose, with a status column. | Check the status/provenance column before calling it "retained in error". |
| P1-8 | 1B / DEAD-22 | The isotropy test has almost no power. Perspective acceleration scales as μ·v_r·ϖ, which is negligible for nearly all of the 32,498 and 1,109 sources. Coverage is only 27% of shards. AGIS already applies perspective acceleration for some sources. | Stratify on the top μ²ϖ decile or top 50 sources. Rescope the conclusion to "not detectable at this power". |
| P1-9 | 1E | Only 2 of 4 RVs come from primary sources (already declared). The gof < 10 cut, which drops CD-32 5613, is post hoc. van Maanen's 1972 Ca II RV on a DZ has unmodeled pressure and line shifts. | Re-measure from SPY UVES spectra. Pre-specify the cut. |
| P1-10 | 2 | If `total_mass_from_separation_au` = \|a_rel\|s²/G, then **Γ_K ≡ M_sep/(m₁+m₂)**. The "method" would just be a ratio of existing columns, and the finding would reduce to "PAIR_M1 does not propagate NssResolvedPair physical_flags". Only 41/68 are flagged, against 61/68 3σ violators; this gap is unexplained. | Verify the identity numerically and reconcile 41 vs 61. |
| P1-11 | 2 | **The semantics of `flag = 'G'` and `physical_flags[2]` are unverified**: 0- vs 1-based indexing, and what the bit means. 'G' may not mean "good". | Cite the DR4 datamodel text for both. |
| P1-12 | 2 | σ(\|a₁−a₂\|) needs the full covariance of the joint resolved-pair solution, or the catalog's acceleration-difference column if one exists. The magnitude has Rice bias at low SNR. | Recompute the 3σ bounds with covariance. |
| P1-13 | 2 | A model-light control is missing. A bound two-body system requires a₁ antiparallel to a₂. The cos(a₁, a₂) distribution does not depend on masses or parallax. | Add the antiparallelism test for the heavy and control samples. |
| P1-14 | 2 | **The control has 3/60 (5%) violating at more than 3σ**, against 0.13% expected one-sided. Either the control contains real triples or the errors are underestimated by roughly ×1.5–2. | Calibrate the error inflation on the control (or on injection-recovery of simulated bound binaries) and recount the heavy violations. |
| P1-15 | 2 | "Complete set" coverage is not stated: all-sky or a shard subset. | State the coverage. Validate the CDN HEALPix pruning against an official query for a subset to rule out row loss. |
| P1-16 | 2 | The root cause (an inner companion) is shown only for BD+67 381. Selecting m₂ > 3 also selects \|a₂\| near the noise level, a ratio of noisy quantities. A pipeline-side cause (underestimated \|a₂\|) is not excluded. | Use "most consistent with" and list the alternatives. |
| P1-17 | 2 μlens | **The "numerical underflow" attribution is unverified.** Zero errors often mean the parameter was *fixed*, or that the model level has no parallax (DR3 microlensing used multiple model levels). Also unclear whether the "bogus BH masses" are published by the catalog or derived by us. | Check the model/level column and whether π_E itself is 0. If the masses are ours, retract "bogus catalog masses". |
| P1-18 | 2 μlens | The cuts for the 7 "genuine" events were chosen post hoc. fs_G ≈ 1 does not by itself prove a dark lens (a faint distant main-sequence lens is possible). | Call them candidates, with lens-luminosity limits. |
| P1-19 | 3 | AW Per Hausman test: it requires 5p to be efficient and consistent under H0 *and* VIM to be consistent under H1. AW Per is a binary with orbital motion that VIM does not model. The variance formula and shared-data covariance are unstated. AW Per was picked post hoc from 32, so "proves" from n = 1 is an overclaim. | State Var(VIM) − Var(5p). Downgrade to "consistent with". **Verify the Evans/Gallenne/Kervella (2024) value; Kervella will check it instantly.** |
| P1-20 | 3 | The 62-DCEP sample from 75 shards does not represent SH0ES Milky Way calibrators, which are bright, long-period and binary-rich, the same population as the 32 VIM Cepheids. The CI lower bound of exactly 0.0000% is bootstrap degeneracy from 57 exact zeros. | Rerun on the SH0ES MW calibrator list. Report "2/62 replaced" rather than a CI. |
| P1-21 | 4 | **The \|ΔRV\| < 2 km/s cut is asymmetric in separation.** For M ≈ 1.5 M☉, Newtonian relative speed is about 2.6 km/s at 200 AU and 1.15 km/s at 1 kAU, but only 0.5–0.26 km/s at 5–20 kAU. The cut truncates the *control* bin's velocity distribution and biases the boost, with a sign that depends on v_tilde's definition and the sky/radial correlation. | Use a separation-dependent cut: \|ΔRV\| < k·√(σ² + v_max(s)²). Simulate the bias. |
| P1-22 | 4 | **The "complete 4-stage decomposition" is order-dependent sequential attribution.** Stage-3 vs Gold: (1.210 − 0.997) / √(0.075² + 0.095²) ≈ 1.8σ. The sample shrinks from 3,279 to 244, so part of the change is sampling noise. | Describe it as "sequential, order-dependent", or use all-orderings (Shapley-style) attribution. |
| P1-23 | 4 | The chance-alignment rate is global (1 vs 3,496), not per separation bin. Contamination matters most at 5–20 kAU. The mass detrending is ad hoc. Gold requires RVS for both stars, which selects a bright subset. | Report the shifted-sky null per bin and specify the selection function. |
| P1-24 | 5 | **ICP is misused.** l_ph = AEN·d is a deterministic function of distance, which is the *environment* variable. That breaks the ICP assumption, so "causal parent = G_mag" cannot be interpreted. The test also has no power: distant high-latitude AGB stars sit below the AEN floor. The median of 3.8% R lies *inside* the convection-model predicted range of a few percent. | Narrow DEAD-24 (see below). Drop the ICP causal statement. The proper test is nearby Miras with epoch astrometry. |
| P1-25 | Firewall | Romano-Wolf needs joint resampling over shared data to exploit dependence. These hypotheses use disjoint datasets, so RW reduces to roughly Holm. The family mixes confirmatory corrigendum items with exploratory claims. | Say so explicitly, and split the families. |
| P1-26 | All | **Forking paths.** None of these were pre-registered: dec +15°, \|accel\| < 2, snr < 2, gof < 10, ΔRV < 2, 0.35″, shard choices. Multiplicity correction covers only the 9 final tests. | Disclose all analyst choices and run sensitivity sweeps on each cut. |

### P2: Minor / Polish

| ID | Finding |
|---|---|
| P2-1 | The van Maanen 7p+Kepler ΔBIC of +36.5 implies k = 14, so the fixed P and e were counted as free parameters. With k = 12, ΔBIC ≈ +23.4. The conclusion holds, but Δχ² = 9.4 for 5 parameters has p ≈ 0.09. |
| P2-2 | Contiguous time-block CV penalizes polynomial *extrapolation*: fold 5 is an edge block, so jerk models blowing up there is expected. Add interleaved folds. |
| P2-3 | The "~18-yr inner orbit" and "P ~ 800 yr, M_tot ~ 1.3" assume uniform circular motion. Present them as order-of-magnitude estimates. |
| P2-4 | EGGR 246 evidence is weak: RUWE 1.01 means no 5p excess. Call it "unsupported", not "falsified". |
| P2-5 | A likely mechanism for the 8× WD over-representation: `exoplanet_candidate_hrd_proba` conditions on HRD position, so any wobble on a faint, low-mass primary maps to substellar masses. |
| P2-6 | The +15° hemisphere split is arbitrary. Tabit (dec ≈ +7°) falls in "South". The meaning of "5-sigma" in the Track 1A header is ambiguous. |
| P2-7 | T8, T9 and DEAD-22 all show adj_p = 0.5567 exactly. Confirm this is a stepdown monotonicity tie and not a bug. |
| P2-8 | T4 is rejected by RW (adj_p 0.004) but E5 is not rejected (e = 4.21), and both rest on P0-7. Drop both. |
| P2-9 | The sign convention for Δln H0 is unstated. "Hubble tension" framing is overblown for an effect bounded well below 1%. |
| P2-10 | v_tilde (sky vs 3D) is not defined. ICP-2 does not test MOND and ICP-1 is uninformative; remove both. |
| P2-11 | The method category C08 "causal testing" is a mismatch. This is a consistency/falsification check. |
| P2-12 | Wording: replace "violates Newton's Law", "4,300× geometric impossibility", "smoking gun" and "kill test" with neutral phrasing. |

---

## 2. Track Verdicts

| Track | Verdict | Basis |
|---|---|---|
| **1A** | **PASS_WITH_CAVEATS** for corrigendum items; **FAIL** for mechanism claims | Tabit, EV Lac and the WD perspective observation (pending P1-3) are usable. The sign asymmetry is real as an observation. The HARPS attribution (P0-5) and RVS "flatness" (P0-7) fail. |
| **1B** | **PASS_WITH_CAVEATS** | The van Maanen case is strong (the implied v_r of about 940 km/s alone is damning) but needs P1-4 and P1-5. The DEAD-22 population null is underpowered. |
| **1E Pilot** | **FAIL** as a quantitative result | Usable only as a one-line collaboration idea. P0-6. |
| **2 PAIR_M1** | **PASS_WITH_CAVEATS** | The per-object physics is sound and conservative. The headline statistics are circular (P0-2), and the flag semantics and redundancy with existing columns are unresolved (P1-10 to P1-16). |
| **2 Microlens** | **PASS_WITH_CAVEATS** as an anomaly report; **FAIL** for the "underflow" mechanism | P1-17. |
| **3 VIM-32** | **FAIL** (flux dilution) / **PASS_WITH_CAVEATS** (AW Per, pending P1-5 and P1-19) | P0-3. |
| **3 DCEP pop** | **PASS_WITH_CAVEATS** | Rescope to a non-calibrator sample (P1-20). |
| **4 Wide binaries** | **PASS_WITH_CAVEATS** | The Gold null and the honest claim boundary are good. The confounder attribution fails (P0-4, P1-21, P1-22). |
| **5 AGB** | **PASS_WITH_CAVEATS** as a narrowed dead-end | P1-24. |

---

## 3. DDRA Ledger Write-Back Verdicts

### Method `gaia_dr4_kepler_closure_and_epoch_veto_v1`: **PROVISIONAL**

It becomes QUALIFIED only when all of these are done:
1. Γ_K is reconciled numerically against `total_mass_from_separation_au`, and the 41-vs-61 flag discrepancy is explained (P1-10).
2. Full a₁/a₂ covariance is in place, with the false-positive rate calibrated by injection-recovery of simulated bound binaries and hierarchical triples. The calibrated threshold must reproduce the control's violation rate (P1-12, P1-14).
3. The antiparallelism diagnostic is added as a second layer (P1-13).
4. The raw-epoch module reproduces catalog 5p/7p for at least 50 controls, the AW Per split-half inconsistency is resolved, the "published-NSS-solution χ²" test is added, and BIC counting and CV folds are fixed (P1-4, P1-5, P2-1, P2-2).
5. Datamodel citations exist for `physical_flags` and the NssMasses `flag` (P1-11).
6. The category is changed from C08 (P2-11).

The `claim_boundary` text should also state the calibrated false-positive rate.

### Dead-ends

| ID | Verdict | Required revision |
|---|---|---|
| **DEAD-22** | **REVISE** | Restate as "no population-level PM-collinearity detected at the stated power, in the tested shards". Before final logging, run the stratified high-μ²ϖ test. As written, an underpowered null is recorded as a dead-end. |
| **DEAD-23** | **REVISE** (substance approved) | Remove MW/RW/e/Spearman(a₁/a₂, m₂) as evidence. Reword to "heavy PAIR_M1 m₂ values are inconsistent with a bound two-body interpretation; 0/68 are credible dark-companion masses". Add the coverage statement and the flag-semantics caveat. |
| **DEAD-24** | **REVISE** | Narrow to "raw AEN for distant high-latitude LPVs is floor-dominated and unusable for photocentre-noise scaling". Remove the ICP causal-parent claim. Do not log convection-cell astrometry as dead in general. |
| **DEAD-25** | **REVISE** | Keep "the raw +27% boost is not MOND evidence; the Gold sample is null at ±10%". Remove the hidden-SB1 "smoking gun" and "complete decomposition" claims (P0-4, P1-22). |

---

## 4. Communication Audit: Prof. Kervella

**Purpose of the email.** He is collecting community checks for a `NearestStarsDynamics` corrigendum, so stay strictly within that paper's scope. Keep it short. Attach a CSV with source_id, column, value, and the query or script that reproduces each item.

### Front-and-center: within NSD scope and defensible now
1. **White dwarfs with `rv_spect = NaN`.** For 7 isolated WDs, accel_tan is collinear with proper motion (\|cos\| = 0.85–1.00), and the implied v_r matches rv_astrom. Pose this as a question: is it intended? If so, suggest a flag so users don't read it as a companion signal. (Read the column docs first, per P1-3.)
2. **EV Lac** `rv_astrom_error = −0.001`, a negative sentinel.
3. **Tabit `accel_spect`** (+826.6 m/s/yr) implies about 21.6 mas/yr² of tangential acceleration for any non-line-of-sight orientation, against 0.005 observed. This suggests an RV-input problem.
4. **The six northern M dwarfs.** Report them only after P0-7 is fixed, as per-star DR4 RVS slopes ± σ against the predicted slopes. Do not say "completely flat".
5. **Sign asymmetry**, as an observation only. Give the counts, and note that several bright southern residuals are comparable to each star's secular acceleration. Ask whether the DACE inputs differed in secular-acceleration treatment or instrument offsets. **Do not mention HARPS-2015.**

### Optional, flagged as outside his paper
6. **van Maanen's Star.** The NSS OrbitalAlternativeJerk acceleration is inconsistent with NSD and with raw epochs (it would imply about 940 km/s of perspective motion). Include it only after the full-NSS-solution χ² test (P1-4) and code validation (P1-5). He may forward it to the NSS team.

### Hold back
- **PAIR_M1 heavy masses and microlensing zero errors.** These are not his paper. After the datamodel checks, report them separately via the Gaia Helpdesk or DPAC. At most one sentence to him.
- **Gravitational-redshift pilot.** At most one sentence as a collaboration idea. **Do not send the β numbers** until the 2.9σ tension is understood.
- **AW Per.** Hold until the split-half inconsistency is resolved and the Evans et al. (2024) value is verified. He is likely a co-author and will check it immediately.
- **DCEP/H0, wide-binary MOND, AGB.** Leave them out entirely.

### Remove everywhere
Remove the DDRA jargon: Romano-Wolf, e-values like 1e242, POPPER, ICP, "kill test", "smoking gun", "geometric impossibility", "violates Newton's law". An external astronomer will judge the email by its reproducible tables, not by firewall statistics.
