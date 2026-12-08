# Round-2 Independent Adversarial Audit & Remediation Bundle (`kervella_gaia_dr4_r1_20261206`)

- **Date (UTC):** 2026-12-06
- **Independent Auditors:** Claude Opus (`--model opus --effort high`, 22,162 bytes, blind via stdin) and OpenAI Codex (`gpt-6.1-sol`, `model_reasoning_effort=high`, 36,146 bytes, blind via stdin).
- **Unanimous Method Verdict:** `PROVISIONAL` (`DEVELOPMENT_REVIEW` on `dev` split — NOT promoted to `QUALIFIED` / `V4_INDEPENDENT_REPLICATED` until 50-control epoch validation, injection-recovery false-positive calibration, and locked holdout).
- **Unanimous Dead-End Verdicts:** `REVISE` on `DEAD-22`, `DEAD-23`, `DEAD-24`, `DEAD-25` — all four revised verbatim to the narrowed empirical scope mandated by both auditors.

---

## PART A — POST-AUDIT P0/P1 REMEDIATION & RETRACTIONS EXECUTED

1. **Firewall (`Claude P0-1`, `Codex G7/G8/G9`):** Dropped `E4_Microlens_PiE_Underflow` (deterministic catalog defect, no stochastic null) and deleted the `POPPER` product `2.17e267` completely (overlapping DACE tests + circular `E1` + invalid `E4`). Firewall outputs are kept strictly per-claim and exploratory (not confirmatory pre-registered FWER).
2. **Track 1A — DACE & `NearestStarsDynamics` (`Claude P0-5/P0-7`, `Codex A4/A5/A6/A7`):**
   - Retracted HARPS-2015 attribution (`Theil-Sen` without Barnard's Star and with no y-cut gives `slope = -0.011 [-0.326, +0.283]`, `intercept = +0.186 m/s/yr`, ruling out both HARPS-only and uniform uncorrected secular acceleration; mechanism deferred to epoch-level DACE refit).
   - Retracted "6/6 northern M dwarfs completely flat" after exact `D/sqrt(12)` + empirical noise Monte Carlo check: only 3/6 (`GJ 1151`, `G 144-25`, `G 111-47`) show strong Gaia RVS tension (`GJ 1151` `D=2.50 km/s`, `Abbe=1.245`, `P<2e-4`), while `G 203-42`, `Ross 64`, and `Ross 1015` lie within Gaia per-transit scatter.
   - Replaced "4,300x geometric impossibility" on Tabit with exact isotropic LOS fine-tuning probability `P(|sin psi| < 2.3e-4) ~ 2.7e-8` (plus short-period aliasing caveat).
3. **Track 1B — `van Maanen's Star` & `DEAD-22` (`Claude P1-4/P1-5/P1-8/P2-1/P2-2`, `Codex B4/B6/B7/B10`):**
   - Collapsed 711 CCDs into **81 independent transit-averaged points** (`max(e_formal, e_empirical)`): `6p` (1D PM-parallel perspective) wins `BIC = 134.17` (`rv_astrom = -15.17 +/- 3.71 km/s`) vs `5p` (`146.46`), `7p` (`134.85`), `9p` (`143.51`), `7p+Kep(P=6.238d, e=0.685, k=11/12)` (`144.09/148.49`), and official NSS accel `(+0.615, -1.180)` yields `chi2 = 63,998 (chi2/dof = 842.1)`!
   - Interleaved 5-fold transit CV still favors `7p` (`1.439`) over `5p` (`1.749`) and `9p` (`1.520`).
   - Free-period circular scan (`2–1000 d`, 2,000 trials) peaks at `P = 10.39 d` (marginal after look-elsewhere, distinct from `6.238 d`).
   - Verified raw-epoch 5p reproduces `AW Per` (`0.9247 +/- 0.0127` vs official `0.9269 +/- 0.0154 mas`, `2.2 uas`!).
   - Stratified `OrbitalAlternativeJerk` (`N=4,534` across 400 shards) into Top-50 `mu*plx` (`0.5616 +/- 0.0505`) and Top-50 `mu^2*plx` (`0.6001 +/- 0.0497`) vs isotropic `0.6366` — zero excess even in the extreme high-PM tail.
4. **Track 1E — WD Gravitational Redshift (`Claude P0-6`, `Codex E2/E3`):** Downgraded strictly to an open future spectroscopy collaboration idea; explicitly acknowledge `beta = 1.372 +/- 0.129` is in `2.9 sigma` tension with GR (`chi2 = 12.4`, 2 dof).
5. **Track 2 — `PAIR_M1` & `vari_microlensing` (`Claude P0-2/P1-10/P1-13/P1-14/P1-17`, `Codex M1/M3/M7/M9/L1`):**
   - Verified `total_mass_from_separation_au / our M_tot_min == 1.000000` (IQR `[1.000000, 1.000000]`), proving exact `acceleration_diff` vector identity.
   - **Added model-free, non-circular central-force alignment test (`Claude P1-13`):** Heavy `med radius_vector_acceleration_angle = 51.71 deg` (`69.1% > 30 deg`) vs Control `2.81 deg` (`5.0% > 30 deg`, **`MW p = 8.71e-15`**), and `accelerations_angle = 154.9 deg` vs `174.8 deg` (`MW p = 2.05e-12`).
   - Joint 5,000-draw MC with exact cubic `1/plx^3` coupling + 2x error inflation (`Claude P1-14`): **`58/68 (85.3%)`** Heavy still violate `Gamma_K <= 1` at one-sided 3-sigma (vs `3/60 = 5.0%` Control). Reconciled all 10 non-strict-violated rows (`1550495567656818560` is `0.269"`, `ipd_mp = 57%`, `blend = 26%`).
   - `BD+67 381` transit-level split-half PA rotation with `sqrt(chi2/dof)` covariance scaling: **`-50.2 +/- 7.7 deg (6.5 sigma)`**.
   - `vari_microlensing`: verified `600` rows have **nonzero** `paczynski2_parallax_east != 0` with literal `error == 0.0`, plus `320` rows with `0 < err_tot < 1e-4` down to `2.17e-19` (`1.74e-18` 5th pct) — singular-covariance / boundary-clamping error collapse (not unfitted `pi_e == 0`). Downgraded the 7 filtered rows to "clean candidates pending lens-luminosity bounds" and dropped the `1e242` e-value.
6. **Track 3 — VIM Cepheids & DCEP Population (`Claude P0-3/P1-19/P1-20`, `Codex C1/C4/C6/C7`):**
   - **Withdrew VIM flux-dilution causal claim:** `Spearman(peak_to_peak_g, sigma_D) = -0.691 (p = 1.18e-5)` and `SNR |D|/sigma_D` shows NO correlation (`rho = -0.223, p = 0.220`), confirming Claude `P0-3` / Codex `C1`!
   - Resolved `AW Per` 5p raw-epoch offset (`0.9247 +/- 0.0127` vs `0.9269 +/- 0.0154 mas`), computed exact combined sigma vs `1.092 +/- 0.029 mas` (`comb_err = 0.0465, +0.26s`, noting `1.092 mas` provenance must be authenticated directly in Evans/Gallenne/Kervella before citing to Kervella).
   - Withdrew broad Galactic `H0 > 1%` exclusion and degenerate bootstrap CI; report strictly as `2/59 (3.4%)` NSS/VIM-replaced in a 75-shard non-calibrator DCEP sample.
7. **Track 4 — Wide Binaries (`Claude P0-4/P1-21/P1-22`, `Codex W1/W2/W6/W8`):**
   - **Retracted "40% hidden SB1 smoking gun":** Observed `|dRV| >= 2 km/s` is `27/69 (39.1%)` vs **pure Gaia RVS noise expectation `25.6/69 (37.1%)`** (`med drv_err = 2.30 km/s`; `0/69` exceed `3 sigma` above noise+orbital velocity!).
   - Verified forward Newtonian MC simulation (`N=100,000`) shows `|dRV|<2 km/s` differential bias between `5–20 kAU` and `0.2–1 kAU` is only `-0.54%`.
   - Verified scale-invariant & quality-only cuts with sky-region cluster bootstrap: `drv_err < 1.5` alone (`0.988 +/- 0.135`, CI `[0.75, 1.31]`), separation-dependent `|dRV|<3*sqrt(err^2+vc^2)` (`0.973 +/- 0.130`, CI `[0.74, 1.28]`), Gold (`0.999 +/- 0.099`, CI `[0.87, 1.27]`) — all null, Newton/MOND inconclusive in 36 regions.
8. **Track 5 — AGB/Mira (`Claude P1-24`, `Codex AGB1`):** Removed misused ICP causal-parent interpretation (`l_ph = AEN*d` depends deterministically on environment `d`); narrowed `DEAD-24` strictly to raw AEN floor dominance on distant high-latitude LPVs.

---

## PART B — VERBATIM ROUND-2 AUDIT #1: CLAUDE OPUS (`--model opus --effort high`)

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


---

## PART C — VERBATIM ROUND-2 AUDIT #2: OPENAI CODEX (`gpt-6.1-sol`, `high`)

**The dossier contains useful anomaly leads, but its strongest conclusions are not ready for DDRA QUALIFIED promotion or scientific communication as established results.** Several central problems are invalid inference, rather than merely missing documentation: non-rejection is treated as confirmation, projected accelerations are misinterpreted, observational cuts are treated as causal decomposition, and the statistical firewall lacks the conditions needed for its advertised guarantees.

This is an audit of the supplied dossier only. I have not authenticated the paper, correspondence, archive schemas, literature, data, code, or ledger. A finding below identifies a defect in the argument as presented; it does not establish that an unseen implementation contains the same defect.

## 1. Severity-tagged findings

### Provenance and statistical firewall

| ID | Severity | Finding and required correction |
|---|---|---|
| G1 | **P1** | **Provenance is asserted rather than demonstrated.** The archive origin, release/schema version, complete file inventory, query predicates, row counts, source-ID joins, units, and downloaded-object hashes need a reproducible manifest. Official hosting alone does not validate field interpretation or custom extraction. |
| G2 | **P1** | **The custom CDN reader is an unvalidated measurement instrument.** HEALPix routing, row-group pruning, nested/null columns, source-ID integer precision, retries, and duplicate handling need comparison with an independent retrieval route or complete known shards. “Complete set” and population denominators depend on this. |
| G3 | **P1** | **The ledger hash is not scientific authentication.** A hash chain can demonstrate internal continuity against a trusted checkpoint. It does not establish truthful inputs, correct calculations, original timestamps, or independently verified provenance. |
| G4 | **P0** | **Romano–Wolf validity is not established by naming the procedure.** These tests involve different samples, selected objects, correlations, and null distributions. Supply the joint resampling construction, dependence unit, null centering, sidedness, and justification for strong FWER control. Independently shuffling heterogeneous statistics and taking their maximum is not automatically valid. |
| G5 | **P0** | **The declared testing family omits extensive adaptive exploration.** Alternative cuts, survivor investigations, correlations, selected stars, model variants, and discarded hypotheses all matter. Adjustment over nine final tests does not retrospectively control the entire discovery process. Freeze a confirmatory family and validate on unused data, or label these exploratory results. |
| G6 | **P1** | **`B = 5000` gives a Monte Carlo resolution floor.** With the usual plus-one estimator, `0.0002` is approximately the smallest reportable adjusted p-value. Report exceedance counts, Monte Carlo uncertainty, and seeds; do not treat that number as a precisely resolved tail probability. |
| G7 | **P0** | **The e-values are not auditable.** Each requires its precise null, payoff/betting function, filtration, predictable tuning, ordering, selection treatment, and proof that its null expectation is at most one. “Never `1/p`” is necessary housekeeping, not evidence of validity. |
| G8 | **P0** | **The POPPER product has an apparent dependence failure.** The five reported values E1–E5 multiply to approximately `2.16 × 10^267`, matching the claimed combined value. E2 and E5 concern overlapping DACE investigations. Multiplying individually valid e-values is generally invalid under arbitrary dependence. Independence or a valid joint conditional construction must be demonstrated. |
| G9 | **P0** | **A global combined rejection would not falsify all five claims individually.** Even a valid product against the intersection of five nulls establishes that at least one is false. It does not establish five separate falsifications. State the logical null and report claim-specific decisions. |
| G10 | **P1** | **e-BH does permit arbitrary dependence among valid input e-values.** Dependence alone is therefore not a reason to reject the e-BH procedure. The blocking issue is the validity of the individual inputs. Its four reported rejections are arithmetically plausible conditional on that validity. |
| G11 | **P0** | **ICP outputs are repeatedly overinterpreted.** Accepted subsets do not prove an identified causal mechanism; rejected invariance does not identify triples; an intersection containing only `G_mag` does not prove that brightness is the sole causal parent. The causal graph, environment construction, selection mechanism, model assumptions, and power must support those interpretations. |
| G12 | **P1** | **The firewalls are not independent replications.** Romano–Wolf, e-values, correlations, and catalog flags often reuse the same measurements. Agreement among them does not multiply the underlying empirical evidence. |

### Track 1A — DACE acceleration and missing-RV white dwarfs

| ID | Severity | Finding and required correction |
|---|---|---|
| A1 | **P1** | **The sign excess is a selected-sample result.** Specify whether inclusion required a DACE acceleration, a significance threshold, particular instruments, or a pipeline quality decision. Independent Bernoulli signs with probability one-half are not guaranteed when stars share instrumental calibration errors. Distinguish the overall sign excess from the separate `>5σ` tail counts. |
| A2 | **P1** | **The “hemispheres” are declination strata divided at `+15°`.** They are neither celestial hemispheres nor exclusive instrument samples. Agreement across these strata does not isolate a HARPS mechanism or establish independent replication. |
| A3 | **P1** | **The quiet-star WLS regression is selected on its response and another fitted statistic.** Truncating `|accel_spect|` and selecting low tangential SNR can alter slopes, intercepts, and uncertainty calibration. Account for measurement error in the predictor, shared systematics, intrinsic scatter, and outcome-dependent selection. The quoted `>120σ` excludes a particular fitted linear model under its assumptions, not every perspective-correction failure. |
| A4 | **P1** | **HARPS-2015 is a hypothesis, not an identified root cause.** A step’s fitted slope depends on actual observing times, weights, instrument mixtures, stellar properties, and fitted offsets. Hemisphere, amplitude, and approximate baseline consistency are insufficient. Fit epoch RVs with instrument-specific offsets and a dated step, and compare against competing models. |
| A5 | **P0** | **Large constant-RV p-values do not demonstrate flatness or rule out DACE slopes.** They can reflect low power, inflated uncertainties, clipping, or the tested model’s calibration. Test each proposed DACE slope against the actual Gaia times and uncertainties, with injection–recovery and overlapping-epoch checks. “6/6 completely flat” and the corresponding decisive kill test are unsupported. |
| A6 | **P0** | **The drift-versus-scatter comparison uses incompatible quantities.** A uniformly sampled linear drift with end-to-end range \(D\) has standard deviation \(D/\sqrt{12}\). For G 111-47, `1.48 km/s` corresponds to approximately `0.427 km/s`, close to the reported robust scatter `0.365 km/s`, rather than a fourfold contradiction. Actual sampling and the robust estimator still require simulation. |
| A7 | **P0** | **The Tabit “geometric impossibility” is false without an orientation constraint.** A companion’s acceleration may lie almost along the line of sight, producing large RV acceleration and arbitrarily small sky-plane acceleration. Converting the radial acceleration into an equivalent angular scale does not impose a minimum tangential acceleration. Long-period configurations are not excluded by the stated ratio alone. |
| A8 | **P1** | **Exact perpendicularity suggests an implementation convention; it does not uniquely prove its origin.** Establish the definitions of coordinate acceleration, covariant tangential acceleration, and spherical connection terms. Inspect the missing-RV prescription before attributing an explicit `v_r = 0` substitution. |
| A9 | **P0** | **The missing-RV WD argument includes circular corroboration.** If `vr_from_atan` and `rv_astrom` are transformations of the same acceleration estimate, their agreement is not an independent check. PM alignment supports a perspective explanation but does not prove that every selected residual is unsubtracted perspective acceleration. |
| A10 | **P1** | **EV Lac’s negative uncertainty needs schema interpretation.** It is a useful quality-control report. Establish whether `−0.001` is a documented sentinel, an undocumented encoding, or a numerical error, and whether downstream software incorrectly treats it as an uncertainty. |

### Track 1B — White-dwarf candidates and van Maanen’s Star

| ID | Severity | Finding and required correction |
|---|---|---|
| B1 | **P1** | **The eightfold candidate enrichment needs comparable denominators.** WD and non-WD populations may have different eligibility, historical carry-over, detectability, and classification behavior. Give an exact contingency-table analysis and uncertainty interval, but do not interpret enrichment as a false-positive rate. |
| B2 | **P0** | **“4/4 fail forensic verification” exceeds the evidence.** A missing current orbit, low RUWE/AEN, a period near the baseline, a short circular orbit, or a scan-angle statistic does not individually falsify a planet. Separate retracted identification, weak support, plausible contamination, and a quantitatively rejected orbital solution. |
| B3 | **P1** | **Candidate probabilities and scan-angle fields need their documented semantics.** `exoplanet_candidate_hrd_proba` cannot be assumed to be a calibrated probability that a planet exists, especially for WDs. `phot_g_scanangle_sig24 = 4.27` is uninterpretable without its definition, calibration, and relevant multiplicity correction. |
| B4 | **P0** | **The raw-epoch likelihood may overcount independent observations.** The 711 CCD observations occur in only 81 transits and can share attitude/calibration errors. Diagonal WLS, `sqrt(reduced χ²)` inflation, CCD-based BIC, and formal RV significance do not handle that correlation. Use transit-level or block-correlated inference and show sensitivity. |
| B5 | **P1** | **The published and local models must be shown to represent the same observable.** Verify reference epochs, AL conventions, parallax factors, parameter transformations, calibration, and whether `OrbitalAlternativeJerk` fields describe additive or alternative models. Establish what “7p perspective acceleration” means: unrestricted two-component acceleration is not the same model as a single kinematic radial-velocity parameter. |
| B6 | **P0** | **The Keplerian BIC penalty is internally unexplained.** The reported numbers imply approximately 14 total parameters despite fixed `P` and `e`. A conventional fixed-`P,e` orbit adds five parameters to 7p, giving approximately `ΔBIC = +23.4`, not `+36.5`, from the reported χ² values. A fixed phase would change it again. Supply the actual parameter count; the qualitative preference may survive the correction. |
| B7 | **P0** | **A fixed-period/eccentricity fit does not falsify the free-orbit model class.** It can test that restricted candidate, subject to phase, orientation, and nuisance fitting. Test the actual published prediction, then explore its uncertainty region and relevant free-orbit alternatives before claiming orbit falsification. |
| B8 | **P1** | **AGIS-used selection can favor an AGIS-like solution.** Establish which observations and rejection rules NSS actually used. Excluded large residuals are a plausible diagnostic lead, but “NSS ingested uncleaned transits” is speculation until the processing masks and fits are compared. |
| B9 | **P1** | **The CV and agreement claims need dependence-aware interpretation.** Contiguous folds are useful, but acceleration/jerk fits extrapolate strongly at endpoints; fold losses are dependent. Published orbital parameters estimated from the full dataset also compromise a strict held-out interpretation. The local and NSD RVs share Gaia data, so their quoted “1.2σ agreement” cannot assume zero covariance. |
| B10 | **P0** | **The population null does not establish absence of a global bug.** Non-significant mean collinearity and correlation tests can miss a rare high-PM failure, opposing subgroup effects, or spatial dependence. The sampled shards also need representativeness checks. Report bounds on specified effect sizes and analyze the high-PM regime explicitly. |

### Track 1E — Gravitational-redshift pilot

| ID | Severity | Finding and required correction |
|---|---|---|
| E1 | **P1** | **The spectroscopic quantities need measurement-level provenance.** Primary-table presence alone does not establish that a value is an uncorrected line-of-sight spectroscopic shift. Verify barycentric conventions, prior gravitational-redshift corrections, line species, pressure/convective shifts, and realistic systematic errors. The two secondary values remain unsuitable for a quantitative promoted result. |
| E2 | **P0** | **The fitted slope is not a clean GR test.** A zero intercept, exact predicted redshifts, independent errors, and uncontaminated kinematic RVs are assumed without demonstration. Include mass–radius prediction uncertainty, line offsets, companion acceleration, and covariance. Rejecting `β = 0` does not uniquely attribute the signal to gravitational redshift. |
| E3 | **P1** | **The supplied pilot is in tension with its nominal GR prediction.** `β = 1.372 ± 0.129` is about `2.9σ` above one under the quoted model. `χ²(β=1)=12.4` for three fixed predictions is also poor nominal agreement. Do not frame the large reduction from `β=0` as successful quantitative GR validation. |
| E4 | **P1** | **The pilot depends materially on fit choice and exclusion.** Using the local RV for van Maanen’s Star gives `39 − (−18.25) = 57.25 km/s`, rather than `51.03`. Resolve the differing astrometric estimates and audit the GOF exclusion rule. A weighted mean across intrinsically different expected redshifts is descriptive, not a universal GR parameter. |

### Track 2 — PAIR_M1 and microlensing

| ID | Severity | Finding and required correction |
|---|---|---|
| M1 | **P0** | **The Kepler inequality is valid only for the correctly constructed physical relative acceleration.** `|a1−a2|` must be the norm of a vector difference in a common frame and epoch, with perspective and coordinate terms handled. It is not `||a1|−|a2||`, nor automatically a catalog field named `acceleration_diff`. A mismatch invalidates the central closure calculation. |
| M2 | **P0** | **Finite-baseline fitted coefficients are not automatically instantaneous Newtonian accelerations.** Jerk solutions, reference epochs, unresolved photocenters, and independent polynomial fits can break that identification. The inequality cannot be applied strictly to such coefficients without demonstrating the mapping and its approximation error. |
| M3 | **P1** | **“Simultaneous conservative 3σ” is not a demonstrated simultaneous confidence bound.** Include vector-acceleration covariance, cross-component/source covariance, parallax–separation dependence, mass-ratio covariance, separation uncertainty, non-Gaussianity, and the 68-object family. Marginal ±3σ endpoints do not automatically provide joint 3σ coverage. |
| M4 | **P0** | **The advertised correlations are partly constructed by definition.** If `m2 = m1 |a1|/|a2|`, the strong correlation between `m2` and `a1/a2` is not independent root-cause evidence. Heavy-versus-control comparisons are additionally confounded by their very different distances, separations, and solution types. |
| M5 | **P1** | **Catalog fields do not establish an omitted pipeline check.** Decode `'G'`, `physical_flags[2]`, and `total_mass_from_separation_au` from the exact schema and mass-estimation documentation. The latter may reuse the same acceleration information and therefore be a useful consistency check rather than independent corroboration. |
| M6 | **P0** | **Inner companions are a plausible explanation, not a uniquely identified physical root cause.** Alternatives include source/parameter mismatches, perspective residuals, photocenter effects, polynomial approximation errors, and other multiplicity configurations. Wider separations and a lower median blending statistic do not eliminate scan-dependent contamination. |
| M7 | **P0** | **The claimed exhaustive survivor audit has a denominator mismatch.** Nine objects with `ΓK < 2` are not the complement of 58 strict violations: that complement contains ten. Nor are they the complement of 61 astrometric violations or 63 point violations. Reconcile all memberships and inspect every object not excluded by the chosen uncertainty-aware rule. |
| M8 | **P0** | **The individual forensics do not establish `0/68` genuine BHs.** A known triple can contain a compact object; poor astrometry makes a mass unreliable rather than proving absence; slow projected PA motion does not uniquely determine orbital period or mass. WDS arcs require orbital inference, not uniform circular extrapolation. |
| M9 | **P1** | **The flagship triple evidence needs narrower interpretation.** A `55.6°` acceleration-PA change does not uniquely imply an 18-year orbit; projection and eccentricity matter. Give angle uncertainties and split-fit covariance. Validate the MSC association, and treat ROSAT as a positional/activity clue rather than a unique counterpart or multiplicity diagnosis. The AL-separation cut also changes scan-angle/time sampling. |
| L1 | **P0** | **“Numerical underflow” is not established.** Errors below `10⁻⁴` are nowhere near ordinary floating-point underflow. Zeros may represent missing/unfitted parameters, covariance failure, serialization, or sentinels. Establish the parameter state and schema before calling these underflowed measurements. |
| L2 | **P0** | **The microlensing e-value lacks a scientific null.** A prevalence of zero errors has no meaningful betting significance without a justified null probability and valid observation/selection model. This may be a deterministic catalog-quality problem that needs no hypothesis test. |
| L3 | **P0** | **The seven events are not established “genuine direct-mass” measurements.** Derive vector-parallax uncertainty with its east–north covariance, and mass uncertainty with θE–πE covariance and degeneracies. Check solution status, multimodality, θE provenance, and sensitivity to the arbitrary error floor. Zero errors can corrupt selection without themselves creating a large central mass. |
| L4 | **P0** | **`fs_g ≈ 1` does not identify a dark lens or remnant.** It limits fitted blended light under a model. Lens luminosity constraints require distance, extinction, photometry, crowding, and their uncertainties. The listed masses do not independently establish BHs, neutron stars, or even compact remnants. |

### Track 3 — Cepheids

| ID | Severity | Finding and required correction |
|---|---|---|
| C1 | **P0** | **The amplitude–VIM correlation does not uniquely identify dilution or falsify chromaticity.** The fitted VIM coefficient may be algebraically or statistically coupled to variability amplitude. Detection thresholds can favor large displacement coefficients at low amplitudes. Model those effects alongside color, period, distance, scanning, and genuine binaries. |
| C2 | **P1** | **The scan-angle correlation flags sensitivity, not an identified causal contribution.** Both quantities derive from related astrometric data. Supply null simulations, uncertainty treatment, and controls for common measurement/selection effects. |
| C3 | **P0** | **The AW Per Hausman significance needs the covariance of the two estimates.** Both fits use related Gaia data. The classic variance-difference formula requires specific efficiency and covariance assumptions; dividing by the 5p error alone is not a valid difference test. Use a joint covariance calculation or paired transit/block bootstrap. |
| C4 | **P1** | **The raw split halves do not reproduce the stated official 5p parallax.** Their average is approximately `0.9477 mas`, about `20.8 µas` above `0.9269 mas`. Agreement between the halves demonstrates repeatability of that reconstruction, not accuracy of the official value. Explain the offset and quote uncertainties. |
| C5 | **P1** | **AW Per’s external agreement is promising but conditional.** Authenticate the cited estimate and its independence, including Gaia priors and shared orbital inputs. The stated `0.26σ` requires an unstated combined uncertainty; it cannot be checked from `1.092 ± 0.029 mas` alone. One successful benchmark does not establish general VIM distance recovery. |
| C6 | **P0** | **The 75-shard statistic is not a Galactic H0 bound.** Representativeness, positive-parallax selection, distance-ladder membership, weighting, shared systematics, and the calibration fit matter. A weighted mean parallax replacement is not automatically the response of the full distance ladder. The broad `>1%` exclusion must be withdrawn. |
| C7 | **P0** | **The bootstrap interval is structurally suspect for population inference.** With only two nonzero replacements among 59 objects, ordinary resampling omits both in roughly 13% of replicates. A zero lower endpoint can therefore arise mechanically. It does not incorporate missed replacements, parallax/model uncertainty, sampling design, or uncertainty in population prevalence. |
| C8 | **P1** | **Non-significant period-group RUWE/AEN comparisons do not constrain hidden companions without power analysis.** Specify the detectable contamination difference and its interval. These diagnostics are neither complete nor direct tests of parallax bias. |

### Track 4 — Wide binaries

| ID | Severity | Finding and required correction |
|---|---|---|
| W1 | **P0** | **The RV cut is part of the selection function, not a neutral purification step.** RV availability, precision, binarity, orientation, and orbital velocity affect inclusion. Forward-model the same `|ΔRV| < 2 km/s` requirement under Newtonian and MOND alternatives before interpreting the surviving velocity distribution. |
| W2 | **P0** | **A fixed RV cut affects separation bins differently.** For a one-solar-mass pair, projected escape-speed scales are about `3.0 km/s` at 200 AU and `0.60 km/s` at 5000 AU. The cut can truncate genuine control systems differently from wide systems. Its direction of bias is not automatically downward; it must be measured. |
| W3 | **P0** | **The four-stage sequence is not a complete causal decomposition.** The samples change, cuts interact, and the CMD stage actually increases the reported wide-bin boost. Empirical mass detrending can also absorb a physical separation-dependent signal. Sequential changes in a statistic cannot uniquely allocate causation among four mechanisms. |
| W4 | **P1** | **“Exact 3D perspective” needs an explicit estimator and error model.** Distinguish projected versus true separation, transport velocities into a common frame, account for geometric RV differences, and propagate distance/RV uncertainties. A measured 5.1% processing change is not automatically a precisely known bias correction. |
| W5 | **P1** | **The remaining contamination controls are incomplete.** `degree == 1` only describes the detected candidate graph. It does not exclude undetected companions. One shifted-sky null realization does not establish contamination in the final Gold sample, especially for moving groups, spatial structure, and selection-dependent completeness. |
| W6 | **P0** | **The Gold null does not validate Newton or falsify MOND.** `p = 0.949` is failure to reject a particular distributional comparison, not equivalence evidence. Newtonian and MOND predictions require eccentricity, mass, external-field, projection, disruption, and selection modeling. Equal medians across separation bins are not themselves a gravity-law prediction. |
| W7 | **P1** | **The MOND comparison and scaling forecast are underspecified.** A universal `~1.19` boost is not established for these systems. The reported interval includes it. `SE ≈ 0.03` follows only from ideal square-root scaling with tenfold effective sample size, fixed selection, and negligible systematic floor. |
| W8 | **P1** | **Uncertainty and test targets need reconciliation.** Specify whether p-values test ranks, distributions, means, or median ratios; they need not match a ratio divided by its bootstrap SE. Resample appropriate spatial/system units, propagate measurement and mass errors, and validate the many adaptively chosen cuts on fresh regions. The hidden-RV result also fails the dossier’s own FWER threshold. |

### Track 5 — AGB/Mira

| ID | Severity | Finding and required correction |
|---|---|---|
| AGB1 | **P0** | **Distance correlation does not uniquely identify the mechanism.** Converting an angular astrometric-noise proxy into a physical length already introduces distance dependence. That is a strong warning against the proxy, but not proof of brightness as the sole cause or falsification of convection physics. |
| AGB2 | **P1** | **The matched analysis needs its effective sample and observation model.** State whether 64 means objects or matched pairs, use the matching in inference, and address color, variability phase, crowding, noise-floor censoring, distance errors, and radius provenance. Weak radius correlation at this sample size is not evidence that no physical scaling exists. |

### The Kepler diagnostic: what is mathematically sound

**P1 — Retain the inequality, but correct its scope.**

For two physical point masses interacting through Newtonian gravity, at an instantaneous epoch,

\[
\mathbf a_{\rm rel}=-\frac{GM}{r^3}\mathbf r.
\]

Writing \(s=r\sin\psi\) for projected separation gives

\[
a_{{\rm rel},\perp}=\frac{GM}{r^2}\sin\psi,
\qquad
\Gamma_K=\frac{a_{{\rm rel},\perp}s^2}{GM}
=\sin^3\psi\leq1.
\]

This condition holds for **unbound as well as bound Newtonian two-body motion**. It is not a binding test. A violation indicates incompatible measurements, masses, or two-body assumptions; it does not identify which failed.

For compatible angular units, angular relative acceleration \(a_\theta\), angular separation \(\theta\), and common parallax \(\varpi\),

\[
\Gamma_K
=
\frac{a_\theta\,\theta^2}
{G_{\rm AU}M\varpi^3},
\qquad
G_{\rm AU}\simeq4\pi^2
\]

when using AU, years, and solar masses. Thus:

- **P0:** parallax enters cubically when separation is inferred from that same parallax. A bound that varies only the acceleration conversion while leaving inferred separation fixed is incorrect.
- **P0:** independently fitted photocenter accelerations cannot simply be substituted for physical component accelerations.
- **P1:** large violations can remain valuable anomaly flags even when their exact significance and cause are unresolved.

## 2. Track-by-track verdicts

Here, **FAIL means the track’s central conclusion is unsupported as written**, not that its observations have no value.

| Track | Verdict | Defensible result at present |
|---|---|---|
| **1A — DACE and missing-RV WDs** | **FAIL** | A reported positive-sign imbalance, a plausible instrumental-offset hypothesis, and potentially important missing-RV conventions. Gaia constancy, the Tabit impossibility, and universal perspective identification are not established. |
| **1B — WD candidates/raw epochs** | **FAIL** | A promising conditional local-fit discrepancy for van Maanen’s Star and several candidate-quality concerns. Neither `4/4` planet falsification nor a global-bug exclusion follows. |
| **1E — GR pilot** | **PASS_WITH_CAVEATS** | Suitable as a measurement-development proposal. No quantitative GR validation or promoted slope result; spectroscopy, astrometric systematics, and model tension remain unresolved. |
| **2 — PAIR_M1 + microlensing** | **FAIL** | Potentially substantial catalog-consistency anomalies. Neither a demonstrated universal pipeline omission, `0/68` genuine BHs, numerical underflow mechanism, nor seven genuine direct-mass events is established. |
| **3 — VIM Cepheids + population** | **FAIL** | AW Per is a useful validation target. The causal dilution claim and Galactic H0 exclusion exceed the evidence. |
| **4 — Wide binaries** | **FAIL** | Strong sensitivity of the measured contrast to sample construction, with no detected Gold-sample excess. Complete confounder decomposition and gravity-law conclusions are unsupported. |
| **5 — AGB proxy dead-end** | **PASS_WITH_CAVEATS** | The current physical-length proxy fails validation and should not support a convection claim. The sole-cause ICP interpretation must be removed. |

## 3. DDRA ledger write-back verdicts

### Method: `gaia_dr4_kepler_closure_and_epoch_veto_v1`

**Verdict: PROVISIONAL.**

The method combines a sound physical consistency inequality with potentially useful epoch-level diagnostics. Its present mechanism statement overclaims both causal identification and statistical calibration.

Promotion to **QUALIFIED** requires all of the following:

1. **Validate the physical inputs.** Document field semantics, units, common-frame transformations, reference epochs, perspective terms, photocenter assumptions, and the distinction between vector difference and difference of magnitudes.

2. **Validate coefficient-to-physics mapping.** Demonstrate when finite-baseline acceleration/jerk parameters approximate instantaneous acceleration sufficiently for the test.

3. **Calibrate uncertainty jointly.** Propagate the full relevant covariance and nonlinear transformations. State source-level and family-level coverage separately.

4. **Validate against known cases and injections.** Recover clean two-body examples and injected triples, blends, wrong identities, perspective errors, and orbital curvature. Quantify false alarms and missed failures.

5. **Repair epoch-model comparison.** Resolve parameter counts, reconstruct the published observable, compare observation masks, model transit correlations, and distinguish restricted-candidate rejection from free-orbit rejection.

6. **Lock confirmatory evaluation.** Use unused objects or regions after choosing cuts and model variants. Establish valid multiple-testing and e-value constructions.

7. **Narrow the advertised function.** Use “flags two-body inconsistency and investigates possible causes,” rather than “rejects unresolved hierarchical triples.” Use “tests specified pipeline solutions,” rather than universally “falsifies spurious orbits.”

### Proposed dead-ends

| Item | Verdict | Acceptable revised ledger statement |
|---|---|---|
| **DEAD-22** | **REVISE** | “The specified aggregate PM-collinearity tests did not detect a population-level excess in the examined samples. Rare high-PM, spatial, or model-specific failures remain unresolved.” Include effect-size intervals and sampled coverage. |
| **DEAD-23** | **REVISE** | “The reported heavy PAIR_M1 masses have substantial unresolved consistency and multiplicity concerns and cannot currently substantiate a clean BH population.” Remove `0/68` as an established astrophysical exclusion and reconcile survivor sets. |
| **DEAD-24** | **REVISE** | “The present AEN-derived physical-length estimator failed distance/measurement-floor validation and is unsuitable for establishing convection scaling.” Remove “sole causal parent” and any rejection of convection itself. |
| **DEAD-25** | **REVISE** | “The raw wide-binary contrast is not robust to major changes in selection and velocity treatment. The selected Gold sample shows no detected excess, but selection-corrected Newton/MOND discrimination remains inconclusive.” Remove “complete decomposition” and “MOND illusion explained.” |

**P1 — Preserve the evidence history.** Revised entries should retain the original hypotheses, failed arguments, corrected calculations, selection changes, and uncertainty ceilings. A dead-end should close an unsupported inference or implementation route, not overrule an unresolved physical hypothesis.

## 4. Communication audit for Prof. Kervella

The follow-up should lead with a **small, reproducible catalog-consistency report**, separating observed fields from interpretations. Do not lead with the statistical firewall, BH-population collapse, or MOND result.

### Put front-and-center

1. **Missing-RV WD handling — P1.**  
   Provide source IDs, relevant catalog fields, coordinate definitions, and the reported directional pattern. Ask whether missing spectroscopic RV intentionally removes the radial perspective term and how users should interpret the resulting acceleration.

   Suggested wording:

   > “For several white dwarfs lacking `rv_spect`, we find a perspective-term pattern consistent with omission of the radial contribution. Could you confirm the missing-RV convention and whether the residual tangential acceleration should be interpreted accordingly?”

2. **EV Lac uncertainty encoding — P1.**  
   Report the exact source, field, value, and associated flags. Ask whether it is an intended sentinel. This is concrete and readily checkable.

3. **van Maanen’s Star as a conditional reproducibility discrepancy — P1.**  
   Present the observation mask, model equations, epochs, parameter counts, and residual diagnostics. Resolve the BIC accounting before sending numerical model-selection claims.

   Suggested wording:

   > “Our diagonal-WLS reconstruction on the AGIS-used CCD subset favors an acceleration model over the jerk and restricted orbital models we tested. We have not yet reproduced the NSS observation selection, covariance treatment, or full free-orbit search, so we regard this as a reproducibility discrepancy requiring comparison.”

4. **DACE sign imbalance — P1.**  
   Report the exact selection and sign counts. Identify the HARPS upgrade as one hypothesis requiring epoch-level testing. Do not describe the six Gaia RV summaries as decisive refutations.

5. **AW Per as a collaboration benchmark — P1.**  
   Present the catalog parallax difference and potential external agreement, conditional on verifying independence and uncertainties. Resolve the raw-reconstruction offset and correlated-estimator significance first.

### Caveat-tag or send separately

- **PAIR_M1 — P1:** Present as a resolved-pair mass-consistency question after validating field semantics and vector construction. Request clarification of quality flags and physical assumptions. Avoid “Newton’s law violation” as a description of the stars.
- **WD gravitational redshift — P1:** Present as a proposal to obtain reliable spectroscopic shifts and compare kinematic models. Include the current slope tension.
- **Microlensing zero errors — P1:** Report parameter states and examples as a schema/covariance-quality question. This may belong with a separate Gaia processing team.

### Hold back as scientific conclusions

- **P0:** “All six northern M dwarfs are completely flat.”
- **P0:** “Tabit is geometrically impossible for a long-period companion.”
- **P0:** “All four WD planet candidates are falsified.”
- **P0:** “All 68 heavy systems are false BHs.”
- **P0:** “Seven genuine direct-mass microlensing events.”
- **P0:** “Flux dilution is confirmed and chromaticity falsified.”
- **P0:** “A Galactic H0 shift above 1% is ruled out.”
- **P0:** “The MOND illusion is completely decomposed.”
- **P0:** `combined_e = 2.17e267` as validated evidence.

The strongest email would communicate **two or three precisely documented discrepancies and a request to compare processing conventions**. The dossier supports that approach; it does not yet support a broad corrigendum or discovery package.
