# Blind Adversarial Cross-Audit: Gaia DR4 Frontiers Phase-2 (Programs 1–4)

**Basis:** I audited the dossier text only and did not open any workspace code or data. Items tagged **[CODE]** need file-level checks. Arithmetic I re-derived independently is marked ✓.

---

## PROGRAM 1: Bright-Star ZP Cross-Calibration and External H₀

**Arithmetic checks ✓**
- `−(8.79 − 0.14) = −8.65`; `√(3.00² + 1.97²) = 3.59`.
- z-scores: `3.45/5.76 = 0.60`; `7.05/5.68 = 1.24`.
- The H₀ error is `0.2·ln10·0.0169·73.24 = 0.57`.
- The sign chain is internally consistent.

### P0

| ID | Finding | Required fix |
|---|---|---|
| P1-P0-1 | **Colour-domain mismatch.** The "SH0ES box" `[0.9, 2.8]` has an effective colour ceiling of 2.0, since N=0 above it. About 151 of 174 stars (~87%) sit at 0.9–1.3. MW Cepheids span 1.5–3.2. The only red bin (1.3–2.0) gives `+8.52 ± 4.85`, which implies `zp_off_pred = −17.3 ± 5.7`, not `−8.65`. Depending on colour weighting, the prediction ranges from about −8.7 to −17.3. The kNN IQR `[−11.0, −6.6]` cannot be right for red Cepheids. It extrapolates beyond 2.0 using blue-dominated neighbours. | Reweight to the actual Cepheid (G, BP−RP) distribution. Obtain calibrators at BP−RP 2.0–3.2 (red-giant primaries, reddened-field WBs). Otherwise, restrict the claim to Cepheids with BP−RP ≤ 2.0. |
| P1-P0-2 | **Unbridged faint anchor in both G and colour.** The QSOs are blue and mostly G 19.5–21 (80%). The WB secondaries are red M dwarfs at G 13.5–17.8. `z_faint(red, G≈16) = z_QSO(blue, G≈20)` is assumed, not measured. The only overlapping QSO bin (17.5–18.5) has ±6.5 μas error. No systematic term is included in ±3.59. | Add a bridge term, realistically ±5–7 μas. Measure it directly: WBs with G₂ up to 20, or QSOs at G 17–18.5 with strict purity. |
| P1-P0-3 | **`astrometric_params == 95` for all 174 bright stars.** Under the DR3 bitmask, 95 means 6p, which is implausible for G<12.5 stars with good colours. Either DR4 changed the convention, or there is a join or broadcast bug. ZP behaviour is solution-type dependent. **[CODE]** | Histogram `astrometric_params_solved` versus G across all shard sources. Confirm the Cepheids share the same solution type. Blocking until resolved. |
| P1-P0-4 | **The "external, zero-Cepheid H₀" label is false.** The joint fit's posterior is exactly the inverse-variance blend of the internal Cepheid free-ZP (`−12.1 ± 4.5`) and the external prior (`−8.65 ± 3.59`). That blend gives `−9.99 ± 2.81`, i.e. `resid_dzp = −1.3 ± 2.8` ✓. The Cepheids are fitting their own ZP. | For a truly external H₀, fix zp at `−8.65` and propagate ±3.59 (plus the bridge term) as systematic. Relabel the current number as "joint/prior-informed." |

### P1

| ID | Finding |
|---|---|
| P1-P1-1 | **QSO purity.** VariAgn is a variability selection, so stellar contaminants have ϖ>0 and bias z_QSO **upward**. A 1% stellar fraction at ~0.3 mas adds about +3 μas, which is comparable to the 2.93σ signal. Fix: require PM consistent with zero (`|μ|/σ_μ < 3`) plus an external QSO cross-match. |
| P1-P1-2 | **The "bump" at G 18.5–19.5 is not significant.** The four QSO bins give χ² = 4.5 on 3 dof (p ≈ 0.21) ✓. The 18.5–19.5 vs 19.5–21 difference is 1.97σ. Treat it as noise or contamination, not structure. |
| P1-P1-3 | **WB G-bin structure.** `[9.5, 10.5) −3.66 ± 1.80` versus `[10.5, 11.5) +3.52 ± 1.85` is a 2.8σ step, likely at a gate or window transition. The box mean ≈ 0 hides ±3.5 μas structure, so it must be Cepheid-G-weighted. |
| P1-P1-4 | **Sky-footprint mismatch.** The QSOs are high-\|b\|, the 24 "richest" WB shards are likely low-\|b\|, and the Cepheids are in the plane. β-dependent ZP residuals are uncontrolled. |
| P1-P1-5 | **The OC probe (1C) is unusable.** χ²/dof is 13–78. The `[5.5, 8.0)` bin at `−14.8 ± 4.2` has formal errors, and the realistic error is about ×3.6. Drop `OC_red + QSO = −26.0` from any comparison. |
| P1-P1-6 | **H₀ scaling provenance.** The base 73.24 is R16's multi-anchor value, used with a reference `M_W0 = −5.93` from a different calibration. bW and ZW are fixed. ±0.57 is M_W0-only. Any quoted H₀ needs the full ladder error, roughly ±1.0 or more. |
| P1-P1-7 | **Low test power.** The combined σ is 5.7 μas, so "agreement at 0.6σ" only excludes differences above ~11 μas at 2σ. It is non-falsifying, not confirmatory. |

### Claim verdicts

| Claim | Verdict |
|---|---|
| `zp_QSO = +8.79 ± 3.00` | SUPPORT WITH CAVEAT (purity, sky) |
| `Δϖ_WB = −0.14 ± 1.97` (blue-weighted bright stars) | SUPPORT WITH CAVEAT. As "SH0ES-representative": DOWNGRADE |
| OC bright-minus-faint offsets | REJECT as a calibrator |
| `zp_off_pred = −8.65 ± 3.59` agrees with SH0ES | DOWNGRADE (σ understated; colour-weighting swing of ~9 μas) |
| `H₀_MW = 72.52 ± 0.57` "external" | DOWNGRADE (not external; partial error budget) |

---

## PROGRAM 2: DDRA R2 Qualification Mandate

### Look-elsewhere audit of the 20-frequency grid **[CODE]**

- **Independent frequencies for the production search.** With DR4 T ≈ 2,008 d over P ∈ [6, 1800] d: `N_eff ≈ T·Δf ≈ 2008·(1/6 − 1/1800) ≈ 334`. The e/T₀ search multiplies this by roughly 3–10, giving N_eff ~ 10³–3×10³.
- **Expected upward shift of the null max relative to a 20-point grid:** `2 ln(N_eff/20) ≈ +5.6` (N_eff = 334) to `+10` (N_eff = 3,000).
- **Projected production null:**
  - Gaussian q99: `−1.49 → ≈ +4 to +8.5`.
  - Student-t₅ max: `+7.32 → ≈ +13 to +17`.
  - Consequence: **`FPR(ΔBIC > 10) = 0/600` does not transfer.** A realistic value is ~1–3% under t₅.
- **If "refinement" is local around the 20 grid seeds:**
  - Off-grid null peaks are missed, so the FPR is understated.
  - If injections are seeded at the true P, power is overstated.
  - Check whether the recovery period is free or fixed to the injected P.

### P0

| ID | Finding | Required fix |
|---|---|---|
| P2-P0-1 | Null calibration is grid-specific (see above). The `−2.03` "1% threshold" is invalid for production. | Rerun the 600 nulls with the **exact production search**. Recalibrate the threshold and recompute all power numbers at it. |
| P2-P0-2 | **The 1% threshold excludes the most realistic null.** t₅ has q95 = −4.56 and q99 = +2.42, so FPR_t₅ at −2.03 is between 1% and 5%. Real Gaia residuals are heavy-tailed. | Calibrate on the pooled null set, or on the worst-case family. |
| P2-P0-3 | **Holdout labels are partly circular.** H1 is defined as `m2 ≥ 1.8`, and m2 is derived from the same acceleration/a₀/ϖ that drive Γ_K. The `80.9% vs 10.8%` result is partly tautological for `Kepler_2x_MC`. | Use externally labelled truth (ORB6 orbits, SB2 dynamical masses, HGCA PMa) and/or a trivial-baseline comparator. |
| P2-P0-4 | **The pre-registered composite failed on the holdout.** OR including Blend gave 73.6% FPR. Choosing `Dyn_OR` or `Dyn_AND` afterwards is a forked selection on the same data. Component measurements are legitimate; qualifying the *new composite* on that holdout is not. | Run a fresh, pre-registered evaluation (see governance section). |

### P1

| ID | Finding |
|---|---|
| P2-P1-1 | **"Independent-truth" split-half is a misnomer.** Odd/even interleaving puts FoV-pair and attitude-correlated errors into both halves, and they cancel in the difference. It tests random-error calibration only. Add a time-block or scan-direction split, plus an external-truth subset (VLBI parallaxes). |
| P2-P1-2 | **The bright regime has N = 6.** std(z) = 0.570 is uninterpretable. The regime is uncalibrated and needs N ≥ 30. |
| P2-P1-3 | **Elevated-RUWE regime: `σ_fit/σ_cat = 2.39` exceeds the fixed 2× inflation in `Kepler_2x_MC`.** Catalog-error-driven Γ_K will overflag this regime, which could be part of the H2 10.8%. |
| P2-P1-4 | **MC tail estimate is unstable.** A one-sided 3σ test (0.135% tail) with 2,000 draws puts about 2.7 draws in the tail, so the quantile is MC-noise-dominated. Use ≥ 10⁵ draws or analytic propagation. |
| P2-P1-5 | **Only 20 scan laws** are reused 60× each, so geometric diversity is N = 20. There is no blend/IPD or chromatic-wobble null, which is precisely the PAIR_M1 failure mode. |
| P2-P1-6 | **No trivial-baseline control.** Geom angles and m2 both degrade at low acceleration S/N. A plain S/N cut might reproduce the discrimination. Report the veto lift over an S/N-only baseline. |
| P2-P1-7 | **vMa2 power is targeted at a known period** and has no look-elsewhere correction. An e = 0.685 orbit at P = 6.24 d is a physically implausible prior. 98% power at 0.10 mas says nothing about the FPR of a claimed detection. |
| P2-P1-8 | **"Locked" is unverifiable.** The workspace is not a git repo, so there is no hash or timestamp proving the spec preceded the holdout run. |
| P2-P1-9 | **H2 FPR is unresolved.** `physical_flags` is non-zero in 90.8% of H2 and 87.2% of H1, so it is non-discriminating. The 27 H2 triggers need RV-trend, HGCA, or WDS-triple checks. Until then, treat 12.4% (Wilson CI [8.9, 17.1]%) as the FPR. Recall is 80.9% [67.5, 89.6]%. |

### Claim verdicts

| Claim | Verdict |
|---|---|
| Clean-5p error calibration (std z = 0.987) | SUPPORT WITH CAVEAT (random component only) |
| Elevated-RUWE calibration | SUPPORT WITH CAVEAT (catalog σ ×2.4 too small) |
| Bright-regime calibration | REJECT (N = 6) |
| FPR(ΔBIC > 10) = 0/600 | DOWNGRADE (grid-specific) |
| 1% threshold = −2.03 | REJECT for production |
| Power curves by SNR / e | SUPPORT WITH CAVEAT (relative only; must be redone at the corrected threshold) |
| vMa2 98% power at 0.10 mas | DOWNGRADE |
| H1/H2 separation (Γ_K, Geom angles) | SUPPORT WITH CAVEAT (circular labels; Geom is the less circular component) |
| Blend falsified | SUPPORT |
| 2-layer Dyn veto qualifies | DOWNGRADE |

---

## PROGRAM 3: Raw-Epoch Chromaticity and 180° Scan-Flip Test

### P0

| ID | Finding | Required fix |
|---|---|---|
| P3-P0-1 | **Mira chromatic removal is indistinguishable from overfitting.** M1 adds up to 9 regressors on ~86 dof. Under the null, E[R²] ≈ 9/86 ≈ 10.4%, and the observation is 11.6%. Mira "achromatic" residuals are model-defined, using linear+quadratic colour terms far outside Gaia's chromaticity calibration (ΔBP−RP ≈ 2 mag, very red). Chromatic leakage can masquerade as "achromatic." | Report adjusted R² and an F-test per star. Use non-parametric colour terms or a ν_eff-binned calibration. Do not interpret σ_achrom astrophysically until this is resolved. |
| P3-P0-2 | **Short-lag FoV-pair confound** **[CODE]**. If the `<75 d` bin includes Δt < 1 d pairs, those FoV-preceding/following transits are 106.5 min apart, all at cos Δψ ≈ +1, and share attitude/calibration errors. That loads instrumental covariance into C_sky. Lag-distribution differences between aligned and flipped bins are also uncontrolled. | Exclude Δt < 1 d. Match lag distributions across cos Δψ bins, or fit `C(Δt) + C_sky(Δt)·cosΔψ` jointly. |
| P3-P0-3 | **No detection.** Per-star p is 0.091 or 0.087, with ≥ 7 looks (lag bins, pre/post gate terms). The more principled model (with gates) *halved* C_sky (0.107 → 0.046). The Mira-vs-Cepheid comparison gives p = 0.626. The pooled-pair sign flip (+0.052 / −0.081) is pair-weighted and dominated by a few stars. | State plainly: **sky-fixed convective jitter is not detected.** |

### P1

| ID | Finding |
|---|---|
| P3-P1-1 | **The ACF "decay on a 40–100 d turnover" is a fit artefact.** A 5p least-squares fit removes low-frequency power, so residual covariance of any red process crosses zero at a lag set by the fit basis. Negative long-lag C_sky is the expected artefact. Simulate red noise through the same pipeline. |
| P3-P1-2 | **θ_K–σ correlation has a brightness confound.** θ_K ∝ 10^(−0.2Ks) tracks G, and brighter, more variable Miras hit more gates/saturation. Use partial Spearman controlling for ⟨G⟩, G-span, and N_tr. The "all 30 giants" ρ mixes Miras and Cepheids (between-group effect). 2MASS is saturated and single-epoch for bright Miras (ΔK ~ 0.5–1 mag), giving σ(θ) ~ 20%. |
| P3-P1-3 | **"6.01% squarely inside Chiavassa 5–11%"** rests on a C_sky whose CI includes 0. The authors also chose between 6.01% and 8.69%, which is non-confirmatory. |
| P3-P1-4 | **Cepheid R² is internally inconsistent.** An RMS change of 0.047 → 0.034 implies 48–53% variance removed, not 63.8%. Median-of-ratios versus ratio-of-medians, or the dof convention, needs reconciling. |
| P3-P1-5 | **Gate indicators use photometric G.** Gates trigger on onboard magnitude, which diverges strongly for very red Miras. Use per-transit gate/window flags if available. Gate terms are omitted when <5 transits fall on a side. |
| P3-P1-6 | **BIG_SRV has no photometry** (R² = 0). Its 9.75% ratio is not comparable and should be excluded from all contrasts. |
| P3-P1-7 | **Phase-1 contamination.** Any Phase-1 result that used constant `g_mag` as per-transit G must be flagged or retracted. |

### Claim verdicts

| Claim | Verdict |
|---|---|
| Per-transit `g_mag` bug fix | SUPPORT |
| Cepheid chromatic removal | SUPPORT WITH CAVEAT (reconcile 63.8%) |
| Cepheid C_sky ≈ 0 | SUPPORT (as a negative control; not brightness-matched to Miras) |
| Mira achromatic RMS 17.8× Cepheids | SUPPORT WITH CAVEAT ("achromatic" is model-defined) |
| Mira R²_inst = 11.6% | DOWNGRADE (consistent with overfitting) |
| 180° flip detects sky-fixed convection | DOWNGRADE (not detected) |
| C_sky decay = convective turnover | REJECT |
| Spearman(θ_K, σ_2D) | DOWNGRADE |
| σ_sky/θ = 6% matches 3D RHD | REJECT as confirmation |
| BRIGHT49 C_AL dominance | SUPPORT WITH CAVEAT (N_tr ≈ 23) |

---

## PROGRAM 4: Wide-Binary Gravity Test

**Arithmetic checks ✓**
- Mock p-values equal (k+1)/(n+1): 6/201, 10/101, 24/201.
- Newton-bin excess: 2.53σ above 1.0 and 1.86σ above QUMOND.
- 4B: Fisher one-sided p for 2/46 vs 0/163 is 0.048.

**Calibrated likelihood ratio (Gaussian approximation to the mock distributions):**
- At ΔlnL = +1.47, the density ratio QUMOND : Newton+6.5% triples ≈ **1.3 : 1**.
- QUMOND : pure Newton ≈ 5 : 1.
- **Under the realistic null, the data do not discriminate.**

### P0

| ID | Finding | Required fix |
|---|---|---|
| P4-P0-1 | **The mock statistic is not the observed statistic.** The observed fit profiles γ ∈ {0.6–1.6} and Newton lands on the **edge (1.6)**. The mocks profile only {0.8–1.4} but are generated from `pools[1.6]`. Newton mock fits are therefore mis-specified, which shifts the Newton null **upward** and inflates P(≥ +1.47 \| Newton). True Newton p-values are likely smaller, and the 0.099 could fall below 0.05. Conclusions in both directions are currently uncalibrated. | Use an identical grid for data and mocks, extended to γ ∈ [0.4, 2.2], or continuous profiling. Rerun all 500 mocks. |
| P4-P0-2 | **The base-catalogue selection function is not forward-modelled.** El-Badry+2021 used a DR3 Δμ-bound window with an error term. In ṽ units that window widens with s, admitting more high-ṽ pairs at wide separation. Selecting on DR3 and measuring with DR4 also causes regression-to-the-mean, which inflates DR4 Δμ near the cut and matters most at wide s. | Apply the El-Badry cuts, with DR3-like noise, to every mock. |
| P4-P0-3 | **The ladder is non-diagnostic.** The Newton regime (3–10 a₀) already shows 1.129 ± 0.051. The differential ratio DEEP/Newton = 1.082 ± 0.109, against Newton 1.000 and QUMOND 1.132, sits 0.75σ and 0.46σ from them. Any gravity reading must be differential against this bin. | Report the differential ladder as the primary statistic. |

### P1

| ID | Finding |
|---|---|
| P4-P1-1 | **m_scale is unconstrained.** QUMOND needs m_s = 0.877, a 12% mass deficit. The control median 0.487 versus template 0.540 is an 11% mismatch, not a "match." Newton absorbs it through edge-γ. Impose an external mass-scale prior (e.g. N(1, 0.05)). |
| P4-P1-2 | **γ is global and unconstrained.** Use a Hwang+2022 γ(s) prior, since eccentricity is measured from v–r angles largely independently of the gravity law. Note: γ rising with s *lowers* Newtonian ṽ at wide s (⟨v²r⟩/GM = 1 − ⟨e²⟩/2, about −1.5% between γ = 0.9 and 1.3), so γ(s) cannot explain the excess. |
| P4-P1-3 | **The likelihood's triple term `Exp(−ṽ/1.4)` is scale-invariant.** It cannot represent s-dependent kicks, which is why physical triples shift the null by +2.6. Put the physical kick model inside the likelihood. |
| P4-P1-4 | **4D assumes a constant 35% raw triple fraction.** Literature indicates higher-order multiplicity rises with outer separation, so surviving contamination should *increase* with s. 6.5% and Exp(0.35 km/s) are assumptions; propagate a prior range. |
| P4-P1-5 | **Isolation audit covers only 209/1,553 pairs (13%).** Removing contaminants *raised* the ratio (1.235 → 1.311), which is the opposite of the expected triple effect. The flag does not track velocity excess. |
| P4-P1-6 | **"93% power" is versus pure Newton.** Report power against Newton + triples (realistic null); it is substantially lower. |

### Claim verdicts

| Claim | Verdict |
|---|---|
| Perspective correction negligible (+0.0002) | SUPPORT |
| G<21 isolation audit result | DOWNGRADE |
| 5–30 kAU ratio 1.188 ± 0.077 (as a measurement) | SUPPORT WITH CAVEAT |
| Ratio as MOND evidence | DOWNGRADE |
| Acceleration ladder favours QUMOND | DOWNGRADE (non-diagnostic) |
| 4D veto efficiency | SUPPORT WITH CAVEAT |
| Exact 3D projection fix | SUPPORT |
| ΔlnL = +1.47 and mock p-values | DOWNGRADE (uncalibrated) |
| "Consistent with both Newton + triples and QUMOND" | SUPPORT. Any rejection of Newton: REJECT |

---

## DDRA GOVERNANCE

### `gaia_dr4_kepler_closure_and_epoch_veto_v1` → **REMAIN `PROVISIONAL`**

- **Retire `Veto_Blend` now.** Demotion after the holdout is legitimate.
- **Do not promote the 2-layer Dyn veto.** Blocking gates:

| Gate | Status | Exact requirement |
|---|---|---|
| **G-A: LEE-matched null** | **FAIL (blocking)** | Rerun nulls with the production P/e/T₀ search. Include t₅ and IPD/blend-wobble nulls. Recalibrate the 1% threshold on the pooled set and redo power at it. |
| **G-B: fresh pre-registered holdout** | **FAIL (blocking)** | Freeze *one* composite (Dyn_OR or Dyn_AND, chosen now). Record SHA-256 and timestamp, under git. Pre-declare acceptance bounds, e.g. upper-95% FPR ≤ 15% and lower-95% recall ≥ 65%. Labels must be externally determined (ORB6 / SB2 / HGCA), or come from simulated non-Keplerian PAIR_M1 solutions. The unused m2 bands may be used only if they are provably unexamined. Report lift over an acceleration-S/N baseline. |
| G-C: calibration completeness | FAIL (required for bright-star scope) | Bright regime N ≥ 30. Add non-interleaved (time/scan) splits. Use ≥ 10⁵ MC draws for the 3σ tail. |

### `gaia_dr4_parallax_bias_and_alias_veto_v1` → **REMAIN `PROVISIONAL`**

- **Missing gates:**
  1. Calibrators covering BP−RP 2.0–3.2.
  2. Solution-type (95 vs 31) identity confirmed and matched to the Cepheids.
  3. A measured faint bridge from G 17.8 to 19.5 in matched colour.
  4. A QSO purity cut.
  5. A Cepheid-weighted (G, colour, sky) prediction with a full systematic budget.
- **The alias-veto half received no Phase-2 test**, so promotion is impossible regardless.

### DEAD records

| Record | Verdict |
|---|---|
| **DEAD-38** (Blend veto) | **WARRANTED**, with narrower scope and a corrected reason. On *resolved-pair* solutions, `sep < 0.35″ ∧ ipd_mp > 10%` measures the pair itself, so it is structurally confounded, not merely "empirically falsified." Scope it to "as a PAIR_M1 anomaly veto." Do not ban IPD blend flags for unresolved-photocentre use. |
| **DEAD-39** (approximate template) | **NOT WARRANTED as a DEAD-END.** It is an implementation bug, not a falsified method or hypothesis. Log it as an erratum or known pitfall, with a regression test asserting that the template control median matches the analytic Keplerian projection. Putting bugs in DEAD records pollutes the registry. |

---

## TOP-PRIORITY ACTIONS

1. **Prog 2 [CODE]:** Diff the `13_prog2` grid and refinement against the production search, then rerun the nulls.
2. **Prog 4:** Unify the γ grid between data and mocks, forward-model the El-Badry selection in the mocks, add γ(s) and m_scale priors, and rerun the 500 mocks.
3. **Prog 1:** Histogram `astrometric_params_solved` versus G. Reweight the external ZP to the Cepheid colour distribution. Add the bridge systematic and recompute the z-tests.
4. **Prog 3 [CODE]:** Confirm that Δt < 1 d pairs are excluded from the `<75 d` bin. Report adjusted R² and partial-ρ on G.
5. **Governance:** Put the workspace under git before any further "locked" evaluation.
