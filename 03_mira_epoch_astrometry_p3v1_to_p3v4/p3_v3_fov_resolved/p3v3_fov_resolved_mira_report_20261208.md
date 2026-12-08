# Study P3-v3: Bivariate FOV-Resolved 2D Sky-Frame Astrometric Excess in Fresh Unseen Gaia DR4 O-Rich Miras (Strictly Classical)

> [!IMPORTANT]
> **Strictly Classical Study (`0` quantum claims).** Following the P3-v2 diagnosis of a visit-specific opposite-sign `PFOV − FFOV` instrumental barrier (`seq 159–160`), Study P3-v3 was independently pre-registered on **`200` completely fresh, unseen Gaia DR4 Golden-Sample stars** (`0 / 463` overlap with all prior stars, `0` astrometry columns used in selection) with immutable pre-unblinding SHA-256 hashes for both protocol (`61a1816293d3e495ae4c325aed76e74966712191fd9f0bf73c1a541f35e7711c`) and frozen engine (`dc28df8f0d536844e95a54861614d0f7f947428f2e4e324231193a267e0c3e3d`).
>
> **Audited Governance Disposition (Zero Referee Overrides):**
> - **Original Locked Software Verdict (preserved unchanged):** `CONFIRMED_2D_SKY_EXCESS` (`G1=True, G2=True, G3=True, plaus=True, sens_agree=True`).
> - **Strictly Blind Post-Experiment Dual R2 Audit — SPLIT:**
>   - **Claude Opus R2:** `ACCEPT CONFIRMED_2D_SKY_EXCESS (with mandatory caveats), conditional on lock-literal G2(3) Check 1` → **Check 1 PASSED** (`med_G_ep >= 8.8`: `LARGE N=10` median `0.7542 mas` vs `MED N=14` `0.1692 mas`, one-sided Mann–Whitney `p = 0.01388 < 0.05`).
>   - **ChatGPT `gpt-6.1-sol` R2:** **`DOWNGRADE TO INCONCLUSIVE_OR_CONFOUNDED`** (`evidence_status = POSITIVE_MODEL_CONDITIONAL_EXCESS_WITH_IMPLEMENTATION_FINDINGS`, `mechanism_status = UNIDENTIFIED`).
> - **Conservative DDRA Ledger Ceiling (`seq 163–164`, `chain_head = fd34043c...`, `verify: passed, issues: []`):** Honoring the stricter referee without overrides, P3-v3 is archived under `DEVELOPMENT_REVIEW` / `r2_audited_classification = INCONCLUSIVE_OR_CONFOUNDED` (phenomenological, model-conditional sky-projected 2D excess replicated on fresh stars; physical mechanism **UNIDENTIFIED**).

![Study P3-v3 4-Panel Audited Results](/C:/Users/OFFICE3/.gemini/antigravity/brain/d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3/fig5_p3v3_fov_resolved_audit.png)

---

## 1. Pre-Registered Architecture & Integrity Verification

All six Round-1 pre-unblinding amendments from Claude Opus and ChatGPT `gpt-6.1-sol` were frozen into [p3v3_engine.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/p3v3_engine.py) and [P3_V3_FOV_RESOLVED_PREREG_LOCK.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/P3_V3_FOV_RESOLVED_PREREG_LOCK.json) **prior to astrometry unblinding**:

- **Zero overlap & blind selection:** `200 / 200` fresh unseen Gaia DR4 Golden-Sample stars (`15,833` matched transits, `0` drops `< 25` transits, `200/200` stars `5/5` valid whole-visit CV folds, `0/200` dropped `colour_factor_al` columns).
- **Exact bit-level determinism self-test (`3` stars, `B=20`):** `max|dREML| = 0.000e+00`, `max|dCV| = 0.000e+00`, `max|dBoot| = 0.000e+00`, `max|L·Lᵀ − S| = 5.33e-15`.
- **Model upgrades over P3-v2:**
  1. Bivariate per-visit covariance $\sigma_{\mathrm{v,FOV}}^2 K_{\mathrm{vfov}} + \sigma_{\mathrm{v,com}}^2 K_{\mathrm{vcom}}$ (free $\rho_{\mathrm{FOV}} \in [-1, +1]$ with equal marginal FOV variances), chronological successive-gap visit assignment (`2.0 d`), strict ESA 2-bit FOV decoding `(transit_id >> 15) & 0x03 in {0, 1}`.
  2. Raw uncentered physical `colour_factor_al` in 8p `X_fix` (QR rank guard) plus physical Gaia DR4 hardware TDI `gates` indicators (`{0, 4, 7, 8, 9, 10, 11, 12}`) and `gate × sin/cos(ψ)` nuisances.
  3. Exact zero-amplitude nesting (`A2 == 0.0`), explicit `A1 = 0, A2 > 0` boundary face, whole-visit 5-fold chronologically blocked CV (zero visit leakage), matched-optimizer `B = 100` `np.linalg.cholesky` bootstrap (`20,000` MC draws), independent unsaturated `AKARI 9 μm / IRAS 12 μm` angular radii (`140 / 140` Miras, Spearman `+0.940` vs 2MASS), within-star single-hardware-gate refit, and exact linear-operator `W`-projected visit-averaged cross-check.

---

## 2. Locked Cohort Results (`N = 200` Fresh Unseen Stars)

| Fresh Subpool | $N$ | Med $G$ | Med $BP\!-\!RP$ | Med $\theta_{R,\mathrm{midIR}}$ (mas) | $\sigma_{\mathrm{v,FOV}}$ | $\sigma_{\mathrm{jit}}$ | $A_{1,\mathrm{AL}}$ | Med $\sigma_{\mathrm{2D}}$ (mas) | $\sigma_{\mathrm{2D}}/\theta_{R,\mathrm{midIR}}$ | $p_{\mathrm{boot}} \le 0.05$ | `emp_Z` (`emp_p_z`) | `emp_p_sum_lrt` | Whole-Visit CV HL `[95% CI]` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `FRESH_BRIGHT_CEPH` | 45 | 9.20 | 1.94 | 0.16 | 0.000 | 0.007 | 0.006 | **0.0004** | 0.002 | 4/45 (8.9%) | `+0.63` (`0.262`) | `1.0e-4`\* | **−0.269** `[-0.385, -0.135]` |
| `FRESH_BRIGHT_SRV` | 15 | 9.75 | 4.73 | 0.53 | 0.077 | 0.052 | 0.026 | **0.0005** | 0.001 | 1/15 (6.7%) | `−0.49` (`0.677`) | `0.735` | **−0.663** `[-1.398, -0.078]` |
| `FRESH_SMALL_MIRA` | 45 | 9.95 | 4.73 | 0.55 | 0.136 | 0.060 | 0.039 | **0.0000** | 0.000 | 2/45 (4.4%) | `−1.79` (`0.966`) | `0.475` | **−0.533** `[-0.949, -0.044]` |
| `FRESH_MED_MIRA` | 30 | 8.70 | 5.11 | 0.97 | 0.139 | 0.061 | 0.035 | **0.1457** | 0.156 | 6/30 (20.0%) | `+4.47` (`0.00010`) | `5.0e-5` | **+0.148** `[-0.332, +2.076]` |
| `FRESH_LARGE_MIRA` | 65 | 8.21 | 5.77 | 2.44 | 0.104 | 0.101 | 0.116 | **0.5051** | 0.187 | **34/65 (52.3%)** | **`+12.38`** (`5.0e-5`†) | `5.0e-5`† | **+3.132** `[+1.151, +6.294]` |

\* `FRESH_BRIGHT_CEPH` `emp_p_sum_lrt = 1.0e-4` is driven by two individual high-LRT binary-candidate Cepheids (`5884729035255064064`: `LRT = 15.28, CV = +27.3, p_accel = 0.0102`; `4096140001386430080`: `LRT = 14.36, CV = +48.6, p_accel = 0.0000`), while Stouffer `emp_Z = +0.63` and CV HL `= -0.269` remain calibrated nulls.  
† `5.0e-5` is the plus-one MC resolution floor `1 / 20,001` (`0` exceedances in `20,000` combinations; one-sided 95% upper bound `~1.5e-4` conditional on the finite `B = 100` bootstrap table). `emp_Z = +12.38` is a standardized distance from the simulated null mean, **not** a Gaussian tail discovery significance.

### Locked Gates, Sensitivities & Radius Scaling Summary
- **Gate G1 (`FRESH_LARGE_MIRA`, `N = 65`):**
  - `LOSO max emp_p_z` across all `65` drops = `5.0e-5` (MC floor).
  - Accel-filtered (`p_8p_accel >= 0.01`, `N = 60`): `emp_Z = +12.39 (p = 5.0e-5)`, `CV_HL = +3.417 [+1.365, +6.361]`.
  - Non-1-year period filter (`|P − 365| >= 40 d`, `N = 41`): `emp_Z = +10.48 (p = 5.0e-5)`, `CV_HL = +4.148 [+1.392, +10.109]`.
  - Visit-gap sensitivity: `1.0 d` → `emp_Z = +11.74, med σ_2D = 0.5051`; `4.0 d` → `emp_Z = +12.15, med σ_2D = 0.5051` (visit partition changed on `1/65` and `10/65` stars respectively).
  - Exact linear-operator `W`-projected visit-averaged cross-check (`N = 65/65`): `med w_σ_2D = 0.4495 mas` vs primary `0.5051 mas` (`ratio = 0.890`, `med w_LRT = 1.214`).
- **Gate G2 (Controls, Single-Gate & Dose-Response):**
  - Both compact controls pass null (`CEPH`, `SRV`).
  - Within-star single-hardware-gate refit (`N = 57/65`, `B = 50`): locked `emp_Z = +6.65 (p = 5.0e-5), med σ_2D = 0.3534 mas`.
  - Monotonic dose-response across `140` Miras: `0.5051 > 0.1457 > 0.0000 mas` (`Spearman ρ = +0.687, p = 6.86e-21`; full-pool `MW(LARGE > MED) p = 6.21e-7`, `MW(LARGE > SMALL) p = 1.28e-13`; overlapping `BP–RP [4.5, 5.8]` `N = 85`: `ρ = +0.635, p = 6.69e-11`).
- **Gate G3 (`N = 140` Miras — Working Hierarchical Profile-Likelihood Fit & Component Specificity):**
  - Independent mid-IR (`AKARI 9 μm / IRAS 12 μm`, 6 controls, `VIF = 5.54`): `γ_midIR = +1.542 [+1.108, +2.086]` (`p = 3.00e-12`, `τ = 0.055 dex`); excl. accel (`N = 131`): `+1.540` (`p = 4.54e-12`); collinear `+G + BP-RP` sensitivity: `+2.005` (`p = 1.17e-13`).
  - 2MASS `K_s` (`VIF = 4.34`, note `65/65` LARGE carry `K_rflg == '3'` saturation flag): `γ_2MASS = +0.962 [+0.484, +1.512]` (`p = 6.76e-5`, `τ = 0.160 dex`); excl. accel (`N = 131`): `+0.976` (`p = 6.68e-5`).
  - Secondary PL decomposition (`R_PL` vs `plx_PL`): `b_R = +3.458 [+2.209, +4.871]` (`p = 3.85e-8`), `b_d = +0.739 [+0.273, +1.249]` (`p = 1.97e-3`).
  - `5,000`-bootstrap component specificity (`ρ_2D = +0.473, p = 7.69e-9`): strictly exceeds `jit_sum` (`Δρ = +0.265 [+0.033, +0.500]`), `sfov_sum` (`+0.605 [+0.337, +0.849]`), `A1_al` (`+0.443 [+0.182, +0.700]`), and `svcom_sum` (`+0.477 [+0.225, +0.698]`).

---

## 3. Strictly Blind R2 Dual Audit & All 6 Post-Audit Verification Checks

Both blind R2 referees independently identified a **material protocol deviation** in [05_run_locked_p3v3_analysis.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/05_run_locked_p3v3_analysis.py): G2(3) was locked as *"LARGE > MED Mann-Whitney p < 0.05 in overlapping G regime"*, whereas lines 427–429 executed `mannwhitneyu` on the unrestricted full subpools. ChatGPT `gpt-6.1-sol` additionally flagged (i) a conditional rank defect in unpivoted QR inside `bootstrap_delta_partial_rho`, (ii) working profile-likelihood approximations in G3 (`tau` floor `0.05`, zero-coordinate `-3.6`), and (iii) `hw_gates=None` activating photometric fallback columns inside the single-gate refit. Claude Opus additionally flagged `ell2_sky_d` hitting the `600 d` bound and requested a Gate-4 confounder-adjusted partial correlation check.

All **6** diagnostic checks requested by both referees were executed on cached P3-v3 outputs in [07b_post_audit_verification.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/07b_post_audit_verification.py) ([07b_post_audit_verification.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/07b_post_audit_verification.json)) **without modifying any locked artifact**:

| # | Requested Post-Audit Check (Source Referee) | Exact Empirical Result on Cached P3-v3 Data |
|---|---|---|
| **1** | **Lock-literal G2(3) overlapping-G Mann–Whitney** + Gate-4 vs `med_G >= 8.8` reconciliation (Claude Opus & ChatGPT `gpt-6.1-sol`) | **Pre-registered lock subset `med_G_ep >= 8.8`:** `LARGE N=10` (med `0.7542 mas`, `7/10` `p≤.05`, `8/10` Gate 4, `BP–RP=6.10`) vs `MED N=14` (`0.1692 mas`, `3/14`, `5/14` Gate 4, `BP–RP=5.39`) → **one-sided MW `p = 0.01388 < 0.05` (PASS)**. Post-audit common observed `G [7.34, 9.87]`: `LARGE N=53` (`0.5120`) vs `MED N=29` (`0.1458`) → **`p = 1.01e-6`**. Raw transit reconciliation: physical `hw_gate == 4` spans `g_ep = [3.39, 9.80]` (med `7.87`) because onboard SM gating triggers near maximum light of `ΔG ~ 2.5 mag` Miras. |
| **2** | **`frac_hw_gated` rank audit & rank-aware SVD 5,000-bootstrap `Δρ`** (ChatGPT `gpt-6.1-sol`) | `19 / 140` Miras have `frac_hw_gated < 1.0` (`[0.8835, 0.9925]`), `obs_rank = 7/7`, smallest singular value `= 2.060`, **`boot_rank_loss = 0 / 5,000` (`0.0%`)**. Rank-aware SVD 6-ctrl CIs are **identical to 4 decimals** (`vs jit`: `+0.2651 [0.0327, 0.4995]`); dropping `frac_hw_gated` (5-ctrl) strengthens it (`+0.2772 [0.0405, 0.5041]`). |
| **3** | **G3 hierarchical numerical stress-test** (`300`-pt grid, zero-floors `-4.2 / -3.6 / -3.0`, `tau` floor `0.005`, cached profile > `ll_sum`) (ChatGPT `gpt-6.1-sol`) | **Numerically invariant:** `midIR` gives `γ = +1.541–1.542 [1.111, 2.086] (p = 3.00e-12)`, `τ = 0.0550–0.0553` (never hits `0.005` floor); `2MASS` gives `γ = +0.953–0.955 [0.485, 1.514] (p = 6.89e-5)`, `τ = 0.1609`. `2/140` stars had cached profile exceeding `ll_sum_bv` (max `0.1108`). |
| **4** | **Exclude `ell2 >= 570 d` bound-hitting stars & strict `p_8p_accel < 0.05`** on `LARGE_MIRA` (Claude Opus) | `14/65` stars hit `ell2 >= 570 d` and contribute only **`22.6%`** of total `Σ CV ΔLPD`. Excluding all `14` (`N = 51`): **`emp_Z = +10.30 (p = 5.0e-5)`, `CV_HL = +3.138 [+0.427, +8.455]`**, `med σ_2D/θ_IR = 0.176`. Excluding strict `p_accel < 0.05` (`N = 49`): **`emp_Z = +11.54 (p = 5.0e-5)`, `CV_HL = +3.825 [+1.554, +8.295]`**. |
| **5** | **Confounder-adjusted partial Spearman inside Gate-4 Miras (`N = 89`) & `LARGE_MIRA` (`N = 65`)** controlling `med_bprp, col_span, med_G, logP` (Claude Opus) | Within `dom_hw_gate == 4` Miras (`N = 89`): **`ρ = +0.5528 [0.3303, 0.7189] (p = 4.12e-8)`**. Within `LARGE_MIRA` alone (`N = 65`): **`ρ = +0.5884 [0.3358, 0.7637] (p = 6.14e-7)`**. |
| **6** | **Pure single-hardware-gate refit with ZERO gate-proxy columns** (`X_gt` empty, `N = 57`, `B = 50`) (ChatGPT `gpt-6.1-sol`) | Passing actual single-gate vector (`n_active_gates = 0`, zero photometric fallback columns): **`emp_Z = +6.65 (p = 5.0e-5)`, `med σ_2D = 0.3227 mas`** (matches locked single-gate `emp_Z = +6.65, med = 0.3534 mas`). |

---

## 4. Mandatory Verbatim Caveats (Both Blind R2 Referees)

> [!CAUTION]
> Every caveat below is printed **verbatim** as required by the independent blind R2 auditors (zero edits or omissions).

### Claude Opus R2 Mandatory Verbatim Caveats
- "The detected quantity is a phenomenological sky-plane astrometric excess; this study does not establish its physical mechanism, and convective photocentre motion, unresolved companions, asymmetric circumstellar dust scattering, and Gate-4 × extreme-colour PSF/LSF residuals remain viable contributors."
- "63/65 FRESH_LARGE_MIRA stars are dominated by hardware Gate 4, and no compact control exists in the Gate-4 × BP-RP > 5.5 regime; the within-star single-gate refit excludes gate-transition artefacts but not a gate-constant, colour-dependent calibration residual."
- "The median excess (σ_2D/θ_R ≈ 0.19 using a mid-IR radius proxy that includes 10 µm silicate dust emission) exceeds the 5–11% amplitude of 3D convection models by ~1.7–3.7×; the steep scaling (γ_midIR = 1.54, b_R = 3.46) and positive colour-span dependence are not predicted by photospheric convection alone."
- "Angular-radius dose-response cannot discriminate convection from any phenomenon whose angular amplitude scales as 1/distance; about 25% of significant stars have GP coherence times at the 600 d prior bound, compatible with unmodelled orbital curvature, and the p_accel ≥ 0.01 filter demonstrably retained a probable binary Cepheid."
- "Empirical significances are parametric-bootstrap calibrations under a Gaussian null model; the G2(3) dose-response criterion was evaluated on full subpools rather than the pre-registered overlapping-G subset, and the verdict is contingent on the lock-literal re-evaluation [result: PASS — med_G_ep >= 8.8: LARGE N=10 med=0.7542 mas vs MED N=14 med=0.1692 mas, one-sided Mann-Whitney p = 0.01388 < 0.05; common G [7.34, 9.87]: LARGE N=53 vs MED N=29, p = 1.01e-6]."

### ChatGPT `gpt-6.1-sol` R2 Mandatory Verbatim Caveats
- “The locked software reported CONFIRMED_2D_SKY_EXCESS, but independent R2 review classifies the evidence as INCONCLUSIVE_OR_CONFOUNDED because protocol and inference implementation issues remain unresolved.”
- “The excess is conditional on the adopted covariance model; residual Gate-4–colour systematics and shared calibration errors have not been excluded.”
- “The angular-radius predictors are photometric proxies, and their calibration, saturation, pulsation and circumstellar-emission uncertainties are not fully propagated.”
- “Neither the fitted sky-projected component nor its timescale establishes convective photocentric motion; unresolved binaries and asymmetric circumstellar emission remain viable alternatives.”
- “emp_Z is not a Gaussian discovery significance, and the reported Monte Carlo probability is limited by finite bootstrap calibration and simulation resolution.”

---

## 5. Archival Provenance & DDRA Cryptographic Receipt

- **Immutable Dual Audit Bundle (contains all 4 verbatim blind R1 + R2 reviews & `07b` JSON):** [P3_V3_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/P3_V3_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md) (`SHA-256 = 1ac9507205d9d9f73ff2ef0010d4efad12b4d46bd5d33d598893951511a79710`)
- **SHA-256 Artifact Manifest:** [MANIFEST_P3_V3_FOV_RESOLVED.sha256](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/MANIFEST_P3_V3_FOV_RESOLVED.sha256)
- **Locked Results & Per-Star Tables:** [05_locked_p3v3_results.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/05_locked_p3v3_results.json), [05_per_star_p3v3.parquet](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/05_per_star_p3v3.parquet), [07b_post_audit_verification.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/07b_post_audit_verification.json)
- **Blind R2 Referee Reports:** [r2_audit_claude_opus.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/r2_audit_claude_opus.md), [r2_audit_chatgpt_gpt61.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/r2_audit_chatgpt_gpt61.md)
- **DDRA Ledger Receipt:** [ddra_p3v3_fov_resolved_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/ddra_p3v3_fov_resolved_receipt.json) — `gaia_dr4_p3v3_fov_resolved_bivariate_mira_v1`, `seq 163–164`, `chain_head = fd34043c377cb6d8d20bf63ff6731fbbc80a1adafb93e3df2358df9b36a569ed`, `ddra feedback verify` → `passed: true, entries: 164, issues: []`.  
*(Archival note: the inherited parent folder name is purely historical from the earlier session and carries zero scientific or quantum interpretation.)*
