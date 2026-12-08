# Gaia DR4 Frontiers Phase-2 (Programs 1–4) — Immutable Dual-Auditor & Empirical Remediation Bundle

- **Date (UTC):** 2026-12-07T14:27:02Z
- **Workspace:** `C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207`
- **Current `dr4_lib.py` SHA-256:** `2bc02a7a7677b1d0a122dacf4dbe05623fa776a6449af5688732b33900481803` (I/O optimization only: `block_size=256KB`, `use_threads=False`; zero astrometric-math edits relative to Phase-1; version drift explicitly documented per Codex P1).
- **Blind Independent Auditors (Run in Parallel via `scripts/17_run_phase2_blind_council.py`):**
  1. **Claude Opus** (`--model opus --effort high --tools ""`, 20,504 bytes, 414.8 s, dossier-only blind review)
  2. **OpenAI Codex** (`gpt-6.1-sol`, `model_reasoning_effort=high`, 17,612 bytes, 337.5 s, read-only code+parquet+ESA-doc blind review)
- **Strict Unanimous Governance Applied:**
  - `gaia_dr4_kepler_closure_and_epoch_veto_v1`: **REMAINS `PROVISIONAL`** (both auditors unanimous). `Veto_Blend` retired immediately as **`DEAD-38`**.
  - `gaia_dr4_parallax_bias_and_alias_veto_v1`: **REMAINS `PROVISIONAL`** (both auditors unanimous).
  - **`DEAD-38`** (`IPD multi-peak >10% + sep < 0.35" standalone contamination veto on resolved PAIR_M1 visual binaries`): **RECORDED** (unanimously warranted, strictly scoped to resolved `PAIR_M1` pairs; does NOT ban IPD flags on unresolved photocenters).
  - **Technical Erratum (NOT added as `DEAD-39` per Claude's registry-hygiene ruling):** Omitting the joint position-velocity `sqrt(s/a)` factor in projected wide-binary templates biases control medians high by ~12% and drives `m_scale` into its lower bound; fixed via exact 3D projection `v_tilde = v_2D * sqrt(s_2D)`.

---

## PART A — COMPLETE PHASE-2 EMPIRICAL P0/P1 REMEDIATION LOG (`scripts/18` & `18b`)

### R1 (Program 1 — Bright-Star ZP & Truly External Fixed-ZP H0)
- **DR4 Bitmask `95` Resolved (Codex ESA doc check + local check):** All 896 WB primaries and secondaries have `astrometric_params = 95`, which is the standard Gaia DR4 6-parameter AGIS solution (DR4 drops the DR3 5p/6p split).
- **Colour-Domain Overlap Quantified:** WB SH0ES box (`N=182` untrimmed) has `med BP-RP = 1.139`, `max BP-RP = 1.811`. Core65 SH0ES Cepheids span `[0.92, 2.42]` (`med = 1.419`): **`89.2%` sit at `<= 1.81` and `95.4%` at `<= 2.00`** (only 3/65 exceed `2.00`).
- **QSO G-Bin Homogeneity:** `chi2 = 4.49` on `3 dof` (`p = 0.213`) — no significant bump at `G = 18.5–19.5`.
- **Open Clusters (Probe 1C) Dropped as Quantitative ZP Calibrator** (`chi2/dof = 13–78`).
- **Truly External (Fixed-ZP, ZERO Cepheid ZP Fitting!) MW-Anchor-Rescaled H0 (propagating `+-6.0 uas` unmeasured faint-anchor bridge systematic + `~0.90 km/s/Mpc` external ladder floor):**
  - Core65 Box (`zp = -8.65 +- 3.59 stat`, zero bridge): `H0_MW = 72.71 +- 0.65` (full ladder `+-1.11`).
  - Core65 Box **with `+-6.0 uas` faint-bridge systematic (`+-6.99 uas` total)**: **`H0_MW = 72.71 +- 1.09` (full ladder `+-1.41`)**.
  - **Colour-Domain-Restricted Core65 (`BP-RP <= 2.0`, `N=62`, ZERO extrapolation)**: **`H0_MW = 72.73 +- 1.08` (full ladder `+-1.41`)**.
  - **Red K-Giant WB Bin (`1.3–2.0`, `zp = -17.31 +- 8.28 uas` incl. bridge)**: **`H0_MW = 71.45 +- 1.28` (full ladder `+-1.56`)**.
  - Prior-informed joint fit (`72.52 +- 0.57` MW-only) explicitly relabeled from "External" to **"Prior-Informed Joint MW-Anchor Rescaling"**.
  - Agreement with SH0ES free-ZP including `+-6 uas` bridge: Box vs Core65 `z = +0.41s` (All71 `+0.85s`); K-giant red bin vs Core65 `z = -0.55s` (non-falsifying compatibility, conditional on unmeasured faint transfer `z_F - z_Q`).

### R2 (Program 2 — DDRA R2 Qualification Audit & 100k-MC / Baseline Lift)
- **Code Discrepancies Acknowledged (Codex P0 catches):** (1) `13_prog2:85` called `include_aen=True` on split-half calibration (so Part 2A does NOT yet qualify an AEN-free error model); (2) `fast_orbit_veto_scan` ran a 120-period circular scan with `5 ln(n)` and no eccentric refinement; (3) `van Maanen 2` power curve used a surrogate scan law rather than actual vMa2 transits; (4) `13b` carried hard-coded Part 2A/2B summaries rather than loading retained per-star/per-trial tables; (5) H2 covered `6/12` base pixels vs `12/12` in H1, and `H1` (`m2 >= 1.8`) vs `H2` (`0.5–1.5`) labels are endogenous to `PAIR_M1` accelerations (`parallax` alone gives `AUROC = 0.905`).
- **100,000-Draw MC Verification (`P2-P1-4`):** Recomputing `Kepler_2x_MC` with `N_MC = 100,000` draws gives **identical counts to the single star**: `H1 = 38/47 (80.9%)`, `H2 = 27/250 (10.8%)`, Fisher `p = 4.987e-22`.
- **Trivial Acceleration-S/N Baseline Lift (`P2-P1-6`):** `AUROC(gamma_K) = 0.812`, `AUROC(rad_vec_angle) = 0.798`, `AUROC(trivial_accel_SNR) = 0.760`. At matched `10.8%` H2 trigger rate, trivial accel-S/N triggers only `29.8%` of H1 vs `80.9%` for `Kepler_2x_MC` (`+51.1` pp lift!).
- **Wilson 95% CIs on Proxy-Group Trigger Rates:** `Dyn_OR`: H1 `[67.5, 89.6]%`, H2 `[8.9, 17.1]%`; `Dyn_AND`: H1 `[45.3, 72.4]%`, H2 `[4.9, 11.6]%`. `Blend` reverse-direction Fisher `p (H2 > H1) = 1.328e-4` (`64.0%` vs `34.0%`).
- **Governance Decision:** Unanimously keep `gaia_dr4_kepler_closure_and_epoch_veto_v1` at **`PROVISIONAL`**; retire `Veto_Blend` as **`DEAD-38`**.

### R3 (Program 3 — Mira Raw-Epoch Chromaticity, Partial Spearman Collapse, & `M K M^T` Forward Injections)
- **Minimum Lag Verified (`P3-P0-2`):** `min(dt) = 1.000 d` across all `<75 d` pairs — ZERO `106.5-min` FoV-pair contamination.
- **Nested F-Test & Adjusted R² (`P3-P0-1`):** `M1` vs `M0` is statistically significant, NOT pure overfitting:
  - `18 Miras`: weighted `med R^2_w = 21.9%`, **`med Adj-R^2 = 16.5%`**, `F`-test `p < 0.05` on `12/18` stars (`med p = 0.0163`).
  - `12 Cepheids`: `med R^2_w = 36.0%`, **`med Adj-R^2 = 33.1%`**, `F`-test `p < 0.05` on `12/12` stars (`med p = 3.01e-6`).
  - **63.8% Reconciliation (`P3-P1-4`):** Ratio-of-medians (`0.047 -> 0.034`) = `46.4%`, whereas median-of-per-star-ratios = `63.8%`.
- **Brightness-Confound Collapse of 2D Scaling (`P3-P1-2`):** Raw `Spearman(theta_K, sig_2D) = +0.507 (p = 0.032)` on 18 Miras **collapses to `rho = +0.104 (p = 0.690)` controlling for `<G>`** (`rho = +0.135, p = 0.632` controlling for `<G>, dG, N_tr`)! `BIG_SRV` (missing `EpochPhotometry`) dropped from all comparisons.
- **200-Trial `M K M^T` Forward Injections through Exact `M1 + 180-deg Scan-Flip`:**
  - White noise (`0.60 mas`): `mean med_C_sky(<75 d) = -0.0035`, `q95 = +0.0204 mas^2` (`0/200 >= 0.0458`); multi-lag bias near zero (`-0.0008..-0.0028`).
  - Red sky-fixed OU (`tau = 60 d, sigma_1D = 0.45 mas`, true `0.2025 mas^2`): heavily attenuated by `M1` to `+0.0283 mas^2`, reproducing the negative long-lag overshoot (`lag 1–40d: +0.0368, 40–100d: +0.0084, 100–220d: -0.0072, 220–500d: -0.0142, >500d: -0.0031`), proving the observed negative long-lag crossing is a `M K M^T` fit artefact!
- **Downgraded Honest Conclusion:** Sky-fixed convective jitter is **NOT statistically detected** (`p_Wilcoxon = 0.091`, Mira vs Cepheid `p = 0.626`), the `6.0%` ratio is NOT a calibrated Chiavassa+2018 confirmation, and the raw `theta_K` correlation is confounded by `<G>`.

### R4 (Program 4 — Bug-Free Identical-Grid Mocks, True 2D Vector Triple Kicks, & Mass-Prior Degeneracy Collapse)
- **Corrected Selected-Sample Triple Survivor Fraction (Codex P0):** `f_0 * s / (f_0 * s + 1 - f_0)` gives **`9.89%` (ctrl), `8.92%` (mid), `7.89%` (wide)** (not parent-population `7.14% / 6.36% / 5.57%`).
- **Audited Primary Differential Ladder vs `Newton (3–10 a_0)` (`P4-P0-3`):**
  - `DEEP (<0.30) / Newt(3–10) = 1.082 +- 0.099` (`+0.83s` vs Newton `1.000`, `-0.51s` vs QUMOND `1.132`).
  - `MOND Trans (0.3–1.0) / Newt(3–10) = 1.081 +- 0.134` (`+0.60s` / `-0.15s`). **100% non-diagnostic!**
- **Bug-Free 500 Mocks on Unified Grid (`gamma in {0.4..2.2}`, Identical Optimizer, Own QUMOND `gamma` Pool, Exact Chance Scaling, & TRUE 2D Vector Triple Kicks with Random Angle `phi ~ U(0, 2pi)` at `8.5%` Selected-Sample Fraction):**
  - Free `m_s` observed `dlnL = +3.26` (`Newton: gam=1.2, ms=0.951`; `QUMOND: gam=1.4, ms=0.877`).
  - `200` Pure Newton mocks: `med = -5.40` (`95% [-12.71, +0.95]`), `P(>= +3.26) = 0.0100`.
  - `100` Newton + `8.5%` True 2D-Vector-Triple mocks: `med = -2.94` (`95% [-10.17, +3.34]`), `P(>= +3.26) = 0.0396`.
  - `200` QUMOND+EFE mocks (own `gam=1.4`): `med = +7.00` (`95% [-1.57, +16.74]`), `P(<= +3.26) = 0.1940`.
  - Test power at `alpha = 0.05`: `95.0%` vs Pure Newton, `84.5%` vs Realistic Newton + Vector-Triples.
  - **CRITICAL MASS-PRIOR COLLAPSE (`P4-P1-1`):** Imposing a realistic Gaussian mass-scale prior `m_s ~ N(1.0, 0.05)` collapses `dlnL` from `+3.26` -> **`+0.67`** (`Newton: ms=0.950`, `QUMOND: ms=0.928`), well inside BOTH Newtonian+Triples and QUMOND nulls!
- **Honest Conclusion:** Neither Newton+Triples nor QUMOND+EFE is excluded; the `4B` single-shard `90"` isolation check does NOT establish full-catalog `G<21` isolation, and El-Badry DR3->DR4 selection + separation-dependent `gamma(s)` + mass calibration remain required for a decisive gravity test.

---

## PART B — FULL PHASE-2 AUDIT DOSSIER SUBMITTED BLINDLY

# BLIND ADVERSARIAL CROSS-AUDIT DOSSIER — GAIA DR4 FRONTIERS PHASE-2 (PROGRAMS 1–4)
Date: 2026-12-07 | Run Scope: Phase-2 deep empirical follow-ups to the Phase-1 Gaia DR4 Frontiers program (which was previously audited and remediated by Claude Opus + Codex).
Workspace: `C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207`

## AUDIT MANDATE (BE BRUTAL, SPECIFIC, AND MATHEMATICALLY STRICT)
You are conducting an **independent, blind adversarial review** of 4 completed Phase-2 Gaia DR4 empirical programs (all computed directly on live Gaia DR4 data via `ESA_CDN` Parquet streams + `Harvard VizieR`).
For EACH of Programs 1–4:
1. Identify EVERY **P0 (blocking / mathematical / inferential flaw)** and **P1 (material caveat / systematic / missing control)** — do NOT soften criticism!
2. Give an explicit **Claim-by-Claim Verdict** (`SUPPORT` / `SUPPORT WITH CAVEAT` / `DOWNGRADE` / `REJECT`).
3. Give an explicit **DDRA Governance Verdict** for the two methods under review:
   - `gaia_dr4_kepler_closure_and_epoch_veto_v1` (currently `PROVISIONAL` from Phase-1 with a strict R2 Qualification Mandate: independent-truth split-half error calibration across regimes + orbital injection-recovery FPR/power + locked disjoint `PAIR_M1` holdout). Should it NOW be promoted to **`QUALIFIED`** (with `Veto_Blend` retired and replaced by the pure 2-layer Dynamical Veto `Kepler_2x_MC + Model-Free Geom Angle`), OR remain **`PROVISIONAL`** (state exact missing gate if so)?
   - `gaia_dr4_parallax_bias_and_alias_veto_v1` (currently `PROVISIONAL`, updated with Phase-2 external bright-star ZP cross-calibration). Should it remain `PROVISIONAL` or promote to `QUALIFIED`?
   - Confirm whether our two proposed new `DEAD-END` records are warranted:
     - `DEAD-38`: `IPD multi-peak (>10%) + sep < 0.35" blend veto on PAIR_M1 resolved pairs` (falsified on locked holdout: 64.0% FPR on normal visual binaries vs 34.0% recall on anomalous `m2 >= 1.8`).
     - `DEAD-39`: `Approximate v_3D/v_c(a) wide-binary template omitting exact sqrt(s/a) projection factor` (biases template high ~12%, drives `m_scale` into lower bound `0.80`, flips `ΔlnL` by ~8 units).
4. Write densely (`<= 2,800` words total, bullet tables, zero filler prose).

---

## PROGRAM 1 (TRACK 6B): INDEPENDENT BRIGHT-STAR GAIA DR4 PARALLAX ZERO-POINT CROSS-CALIBRATION & EXTERNAL SH0ES H0
- **Goal:** Externally test the Phase-1 empirical SH0ES 74/74 bright-Cepheid free-ZP residual (`zp_off = -12.1 ± 4.5 μas` Core65, `-15.7 ± 4.4 μas` All71) using ZERO Cepheids, then compute externally ZP-calibrated MW-anchor-rescaled $H_0$.
- **Sign Convention (verified verbatim in `scripts/12b_prog1_finish_wb_and_h0.py`):**
  - Catalog-corrected parallax: $\varpi_{\rm corr} = \varpi_{\rm DR4} - \texttt{tentative\_parallax\_bias}$.
  - If $\varpi_{\rm corr}$ of a QSO ($\varpi_{\rm true} = 0$) has mean $z_{\rm QSO} > 0$, then $\varpi_{\rm corr}$ is TOO HIGH by $+z_{\rm QSO}$ (`tentative_parallax_bias` over-corrected).
  - Differential bright-minus-faint offset: $\Delta\varpi_{\rm WB} = \varpi_{\rm corr}({\rm bright}) - \varpi_{\rm corr}({\rm faint})$.
  - Total excess on bright star: $z_{\rm bright} = z_{\rm QSO} + \Delta\varpi_{\rm WB}$.
  - Additive correction applied to SH0ES Cepheids: $\texttt{zp\_off\_pred} = -z_{\rm bright} = -(z_{\rm QSO} + \Delta\varpi_{\rm WB})$, so $\varpi_{\rm cal} = \varpi_{\rm corr} + \texttt{zp\_off\_pred}$.
- **Probe 1A — 5,104 Clean Sky-Wide Gaia DR4 QSOs (`VariAgn` -> `GaiaSource`, 100% `ESA_CDN`):**
  - Raw QSO parallax (`N = 5,108`): `wmean = -39.20 ± 3.00 μas`, `med = -39.40 ± 5.16 μas`, `χ²/dof = 0.981`.
  - Bias-corrected (`N = 5,104` after 3.5σ MAD clip): **`zp_QSO = +8.79 ± 3.00 μas`** (`med = +6.60 ± 6.13`, `χ²/dof = 0.981`, `+2.93σ`).
  - Magnitude bins (corrected): `G 14.0–17.5 (N=19): +5.37 ± 7.73`; `17.5–18.5 (166): +6.86 ± 6.54`; **`18.5–19.5 (915): +17.89 ± 5.17`**; `19.5–21.0 (4,066): +2.83 ± 5.61`.
- **Probe 1B — 896 Strict-Single Bright-vs-Faint Physical Wide Binaries (El-Badry+2021 `R < 0.01`, `θ >= 4"`, `sepAU < 15,000`, `RUWE < 1.15`, `all_source_astrometry`, `G_1 ∈ [5.0, 12.5]` vs `G_2 ∈ [13.5, 17.8]`, 24 richest Gaia DR4 `GaiaSource` shards):**
  - Magnitude bins (`Δϖ_corr`, `emp SE = formal * sqrt(max(1, χ²/dof))`):
    - `[5.0, 7.5) (N=32): -0.98 ± 4.81` (`χ²/dof = 0.82`)
    - `[7.5, 8.5) (N=56): -3.54 ± 3.93` (`1.26`)
    - `[8.5, 9.5) (N=144): +1.09 ± 2.27` (`1.26`)
    - `[9.5, 10.5) (N=206): -3.66 ± 1.80` (`1.30`)
    - `[10.5, 11.5) (N=233): +3.52 ± 1.85` (`1.24`)
    - `[11.5, 12.5) (N=190): -1.20 ± 1.76` (`1.02`)
  - Color bins inside `G_1 ∈ [6.0, 11.3]`:
    - Blue/AF `<0.8 (N=374)`: `-0.04 ± 1.46` (`raw +5.71 ± 1.46`)
    - Solar/G-K `0.8–1.3 (N=227)`: `-1.61 ± 1.64` (`raw +2.60 ± 1.65`)
    - Cepheid/K-Giant `1.3–2.0 (N=23)`: **`+8.52 ± 4.85`** (`raw +11.09 ± 4.71`, `med +4.18 ± 7.09`)
    - **Red/Reddened `2.0–3.8`: `N = 0`!**
  - SH0ES-matched box (`G_1 ∈ [6.0, 11.3]`, `BP-RP_1 ∈ [0.9, 2.8]`, `N = 174`): **`Δϖ_WB = -0.14 ± 1.97 μas`** (`med = -0.66 ± 2.95`, `χ²/dof = 1.18`).
  - Faint-secondary stability split inside SH0ES box: `G_2 ∈ [13.5, 15.5) (N=70): +0.14 ± 2.64` vs `G_2 ∈ [15.5, 17.8] (N=109): -2.08 ± 3.79` (no `G_2` drift).
  - **Self-Caught Caveats in 1A–1B:**
    1. In the 24 WB shards, `astrometric_params_1 == 95` for ALL 174 SH0ES-box stars (`astrometric_params_1 == 31` had `N = 0`) — we must verify whether `95` is DR4's universal 5p/6p bitmask (different from DR3!) or all-6p.
    2. Zero wide binaries in `BP-RP_1 > 2.0` (`N = 0`), whereas many reddened MW SH0ES Cepheids have `BP-RP ∈ [1.5, 3.2]`!
    3. `zp_QSO` comes from `G ∈ [17.5, 21.0]` QSOs (with a bump `+17.89 ± 5.17` at `G = 18.5–19.5` vs `+2.83 ± 5.61` at `19.5–21.0`), whereas the wide-binary faint anchor `G_2` spans `[13.5, 17.8]` — bridging `G_2 ∈ [13.5, 17.8]` directly to `zp_QSO` at `G ~ 18.5–20.5` assumes zero ZP step between `G = 15.5` and `G = 19.5`!
    4. QSOs in `VariAgn` could be spatially or photometrically biased compared to a uniform all-sky QSO catalog, and 24 richest WB shards represent a subset of the sky.
- **Probe 1C — 1,261 Clean Single Members in 8 Nearby Open Clusters (Hunt+2023 `Prob > 0.8`, `RUWE < 1.15`):**
  - Mag bins (`plx_corr - cluster_faint_med`): `[5.5, 8.0) (N=47): -14.82 ± 4.20`; `[8.0, 9.5) (76): +0.32 ± 2.81`; `[9.5, 11.3) (183): +0.31 ± 2.55`; `[11.3, 13.0) (206): -3.88 ± 2.04`; `[13.5, 16.5) (491): -0.15 ± 1.57`.
  - Bright all (`N=300`): `-3.13 ± 1.70` (8-cluster jackknife `+0.30 ± 3.71`, `χ²/dof = 13.2` due to physical cluster depth/projection). Bright Red (`BP-RP >= 0.8, N=52`): `+17.23 ± 9.98` (`χ²/dof = 78.0`).
- **Probe 1D — Zero-Cepheid External Prediction & External MW-Anchor-Rescaled $H_0$:**
  - External prediction (`WB + QSO` box): **`zp_off_pred = -8.65 ± 3.59 μas`** (star-by-star kNN median `-8.26 μas`, IQR `[-10.99, -6.60]`; `OC_red + QSO`: `-26.02 ± 10.42`).
  - Comparison with Phase-1 empirical SH0ES Free-ZP fit (`-12.1 ± 4.5` Core65 / `-15.7 ± 4.4` All71): **`z = +0.60σ` (Core65) / `+1.24σ` (All71)**.
  - Bayesian-marginalized external SH0ES fit (`nll` includes Gaussian prior `dzp ~ N(0, zpe_sys^2)` on residual ZP + free `σ_int`, fixed SH0ES `bW = -3.26, ZW = -0.17`, scaling `H0_MW = 73.24 * 10^(0.2*(M_W0 + 5.93))` holding other distance-ladder rungs fixed):
    - `Core65 + External Box ZP`: `M_W0 = -5.9516 ± 0.0169`, `resid_dzp = -1.3 ± 2.8 μas`, `σ_int = 0.079 ± 0.012`, `χ²(0.07)/dof = 1.47` -> **`H0_MW = 72.52 ± 0.57`**.
    - `All71 + External Box ZP`: `M_W0 = -5.9569 ± 0.0168`, `resid_dzp = -2.8 ± 2.8 μas`, `σ_int = 0.080`, `χ²(0.07)/dof = 1.59` -> **`H0_MW = 72.34 ± 0.56`**.
    - `Core65 + Star-by-Star kNN(G, BP-RP)`: **`H0_MW = 72.54 ± 0.61`** (`resid_dzp = -0.6 ± 3.2 μas`); `All71`: **`72.29 ± 0.61`**.
  - **Self-Caught Caveat in 1D:** `H0_MW = 73.24 * 10^(0.2*(M_W0 + 5.93))` is a 1-rung MW-anchor rescaling (not a full 42-host SH0ES covariance re-fit, and `bW, ZW` are fixed), and `±0.57` reflects only the MW-anchor + external ZP error (not SN Ia / NGC4258 / LMC ladder errors).

---

## PROGRAM 2 (TRACK 2): DDRA R2 QUALIFICATION MANDATE — SPLIT-HALF CALIBRATION, 1,200-ORBIT INJECTION-RECOVERY, & LOCKED 100%-SKY DISJOINT `PAIR_M1` HOLDOUT
- **Code Provenance:** `dr4_lib.py` (`SHA-256: e5d52869a6d922fc6a327382675682b9209b5712862b8b0c9270be617471c922`; only HTTP block size `256 KB` and `use_threads=False` I/O fix changed from Phase-1 — ZERO astrometric math changed).
- **Part 2A — Independent-Truth Odd/Even Transit Split-Half Calibration across 3 Regimes (`EpochAstrometryGoldenSample`, `include_aen=False`):**
  - `clean_5p_G9_16 (N=100, med N_tr=102)`: `dplx_mad = 4.12 μas`, `sig_fit/cat = 1.079`, **`odd_even med(|z|) = 0.644` (ideal `0.674`), `std(z) = 0.987` (ideal `1.00`), `frac(|z|<1) = 0.63` (ideal `0.68`)**.
  - `elevated_ruwe_1p2_2p0 (N=39, med N_tr=93)`: `dplx_mad = 9.93 μas`, `sig_fit/cat = 2.390`, `med(|z|) = 0.744`, `std(z) = 1.026`, `frac(|z|<1) = 0.69`.
  - `bright_gated_G_lt_8p5 (N=6, med N_tr=77)`: `dplx_mad = 5.40 μas`, `sig_fit/cat = 1.255`, `med(|z|) = 0.611`, `std(z) = 0.570`, `frac(|z|<1) = 0.67`. (**Caveat:** small `N = 6` in this regime!)
- **Part 2B — `N = 1,200` Orbital Injection-Recovery Benchmark on 20 Real Gaia DR4 Golden Scan Laws (`P ∈ [6, 1800 d]`, `e ∈ [0, 0.75]`):**
  - `600` Nulls (`300` 5p Gaussian + `150` 7p quadratic acceleration + `150` Student-$t_5$ heavy-tailed noise):
    - `5p Gauss (300)`: `q95(ΔBIC) = -4.46`, `q99 = -1.49`, `max = +0.57`, `FPR(ΔBIC > 6) = 0.0%`, `FPR(ΔBIC > 10) = 0.0%`.
    - `7p Accel (150)`: `q95 = -4.62`, `q99 = -3.44`, `max = -2.47`, `FPR(>6) = 0.0%`, `FPR(>10) = 0.0%`.
    - `Student-t5 (150)`: `q95 = -4.56`, `q99 = +2.42`, `max = +7.32`, `FPR(>6) = 0.67%`, **`FPR(>10) = 0.00%`**.
    - Overall **`FPR(ΔBIC > 10) = 0 / 600` (`0.00%`, 95% UL `< 0.50%`)**. Calibrated 1% FPR threshold (Gauss+7p): `ΔBIC > -2.03`.
    - **Caveat:** Why is `q99(ΔBIC)` negative (`-1.49` / `-3.44`) under Gaussian/7p nulls? Because our fast injection-recovery fitted a **7p + fixed-period/grid Keplerian model** with `Δk = +7` parameters penalized by `7 ln(N_tr) ≈ 32` in BIC! Under a pure global period-search with `N_eff` independent frequencies (look-elsewhere), the null distribution of `max_P ΔBIC(P)` shifts upward by `~2 ln(N_eff)`. Please audit whether the `20`-frequency coarse grid + refinement used in `13_prog2` matches our production orbit-search look-elsewhere factor!
  - `600` Injected Keplerian Orbits (at calibrated 1% FPR threshold):
    - Power by transit-level `SNR = a_0 / σ_tr`: `[0.3, 0.7): 9.6%`; `[0.7, 1.2): 35.1%`; `[1.2, 2.0): 86.1%`; **`[2.0, 4.0): 100.0%`; `[4.0, 8.5): 100.0%`**.
    - High-eccentricity (`SNR >= 1.5`): `e ∈ [0.00, 0.25): 99.0%`; `[0.25, 0.50): 96.4%`; **`[0.50, 0.76): 99.1%`**.
  - Targeted `van Maanen 2` (`P = 6.24 d`, `e = 0.685`, `N_tr = 112`, `σ_tr = 50 μas`) Power Curve:
    - `a_0 = 0.05 mas: 76%`; **`0.10 mas: 98%`**; `>= 0.15 mas: 100%` (directly quantifying power for the claimed `~0.11 mas` short-period companion!).
- **Part 2C — 100%-Sky Locked Fresh Disjoint `PAIR_M1` Holdout (ALL `1,788` `NssMasses` shards = `1,123` total `PAIR_M1`; 256 `dev` `source_id`s strictly blacklisted -> ZERO overlap!):**
  - Frozen Spec: `Kepler_2x_MC` (`2,000` MC draws, `2×` error inflation, `Γ_K > 1` at `3σ` one-sided), `Geom_Angle` (`radius_vector_acceleration_angle > 30°` OR `accelerations_angle < 150°`, 100% model-free!), `Blend` (`sep < 0.35"` AND `ipd_gof_harmonic_amplitude` / `ipd_frac_multi_peak > 10%`).
  - **`Holdout H1` (`m2 >= 1.8 M_☉`, unseen `N = 47`, `med m2 = 2.20 M_☉`) vs `Holdout H2` (`0.5–1.5 M_☉` ctrl, unseen `N = 250`, `med m2 = 0.72 M_☉`):**
    - Median `Γ_K`: **`178.46` vs `0.80`** (MW $p = 1.10 \times 10^{-11}$).
    - Median model-free `radius_vector_acceleration_angle`: **`26.19°` vs `3.45°`** (MW $p = 9.27 \times 10^{-11}$); `accelerations_angle`: `168.5°` vs `175.2°` (MW $p = 7.30 \times 10^{-6}$).
    - **Component-by-Component Breakdown:**
      - `Kepler_2x_MC_only`: **`38/47 (80.9%)` vs `27/250 (10.8%)`** (Fisher $p = 4.99 \times 10^{-22}$).
      - `Geom_Angle_only` (100% model-free): **`28/47 (59.6%)` vs `23/250 (9.2%)`** (Fisher $p = 1.66 \times 10^{-13}$).
      - `Dyn_OR (Kep_2x OR Geom)`: **`38/47 (80.9%)` vs `31/250 (12.4%)`** (Fisher $p = 1.17 \times 10^{-20}$).
      - `Dyn_AND (Kep_2x AND Geom)`: **`28/47 (59.6%)` vs `19/250 (7.6%)`** (Fisher $p = 7.98 \times 10^{-15}$).
      - **`Blend_only (sep < 0.35" & ipd_mp > 10%)`:** **`16/47 (34.0%)` vs `160/250 (64.0%)`** (`p = 1.000` — **FALSIFIED!** Normal resolved visual binaries in `PAIR_M1` routinely sit at `<0.35"` with `ipd_mp > 10%`, so including `Blend` in `OR` inflated `H2` FPR to `73.6%`!). We **explicitly retire `Veto_Blend` as `DEAD-38`**!
    - Sub-band `H1 (m2 >= 2.2 M_☉, N = 23)`: `Kep_2x = 87.0%`, `Geom = 65.2%`, `med rad_ang = 27.09°`.
  - **Self-Caught Caveats in 2C:**
    1. `H2` (`0.5–1.5 M_☉`) still has `10.8%` (`27/250`) triggering `Kepler_2x_MC` and `9.2%` (`23/250`) triggering `Geom_Angle` (`7.6%` BOTH). Are those `27` `H2` pairs genuine hierarchical triples inside normal-mass `PAIR_M1` pairs (`physical_flags` is nonzero on `90.8%` of `H2` and `87.2%` of `H1`!), or genuine false positives?
    2. Dropping `Veto_Blend` AFTER seeing the holdout (`73.6% -> 12.4%` FPR) is a post-holdout component ablation (even though `Kepler_2x_MC` and `Geom_Angle` were frozen pre-specified components evaluated independently on `H1`/`H2`). Does that post-hoc pruning of `Blend` block `QUALIFIED` status or is the pre-registered 2-layer Dynamical Veto already clean?

---

## PROGRAM 3 (TRACK 6C): DIRECT RAW-EPOCH PER-TRANSIT CHROMATICITY & GATE-STEP REMOVAL + 180° SCAN-FLIP CONVECTION TEST ON MIRAS & BRIGHT CEPHEIDS
- **Goal:** Replace Phase-1 catalog-`AEN` proxy with direct raw-epoch transit modeling (`EpochAstrometryGoldenSample` + `EpochPhotometry` joined on `transit_id`, `include_aen=False`) and test the 180° scan-flip geometric signature separating sky-fixed astrophysical convection ($C_{\rm sky}\cos\Delta\psi$) from spacecraft-AL-fixed instrumental systematics ($C_{\rm AL}$).
- **Critical Bug Self-Caught & Fixed During Run:** `EpochAstrometryGoldenSample.g_mag` is the constant catalog mean $G$, NOT instantaneous per-transit $G(t)$! Merging `EpochPhotometry.g_mag` (`g_phot_tr`) and `bp_mag - rp_mag` (`bprp_tr`) unlocked true per-transit variations: Miras `med ΔG = 2.47 mag, Δ(BP-RP) = 2.06 mag`; Cepheids `med ΔG = 0.75 mag, Δ(BP-RP) = 0.44 mag`.
- **Sample Analyzed (`42` Golden-Sample Stars + `7` `BRIGHT49` stars with `N_tr >= 20`):**
  - `18` Miras (`med N_tr = 91.5`, `EpochPhotometry` matched for all 18).
  - `12` Bright Cepheids (`med N_tr = 90.5`, `EpochPhotometry` matched for all 12).
  - `12` Big SRVs (`med N_tr = 74.5`, **CAVEAT:** `EpochPhotometry` was NOT fetched/matched for `BIG_SRV` -> `med_g_span = 0.0`, `R²_inst = 0%`!).
  - `7` `BRIGHT49` (`med N_tr = 23`, no `EpochPhotometry`, `C_AL = +0.657 mas²` vs `C_sky = +0.005` — confirms spacecraft saturation/gate dominance on ultra-bright `G < 3` stars!).
- **Model M1 (Direct Per-Transit WLS):** `5p + dG + dG² + 5 Gaia gate-step indicators [7.5, 8.8, 10.0, 11.0, 12.0] (if >=5 transits each side) + dCol*colour_factor_al + dCol`.
- **Headline Results:**
  - **Chromatic + Gate Variance Removed (`R²_inst`):**
    - `12` Cepheids: raw 1D-AL RMS `0.047 mas` -> post-M1 **`0.034 mas` (`R²_inst = 63.8%` removed!!)**; multi-lag `C_sky` = **`-0.0001, -0.0001, -0.0002, -0.0001, -0.0000 mas²`** (dead zero across ALL 5 lag bins; lag 1–40 d Wilcoxon $p = 0.974$!).
    - `18` Miras: raw 1D-AL RMS `0.604 mas` -> post-M1 **`0.605 mas` (`R²_inst = 11.6%` only; dof-adjusted `n - p1` keeps median `sig_al_achrom` ~unchanged)** — **`17.8×` higher achromatic RMS than Cepheids (MW $p = 5.34 \times 10^{-6}$)**!
  - **180° Scan-Flip Test on 18 Miras:**
    - `<75 d` pairs: aligned scans (`cos Δψ > +0.5`) **`E[r_i r_j] = +0.0524 mas²`** vs 180°-flipped scans (`cos Δψ < -0.5`) **`-0.0809 mas²`** (flips sign!).
    - OLS decomposition `r_i r_j = C_AL + C_sky * cos(Δψ)` at `<75 d`: `med C_sky = +0.0458 mas²` (`55.6% > 0`, one-sided per-star Wilcoxon **`p = 0.0907`**; note before adding the 5 gate-step terms it was `+0.1067, p = 0.045`), `med C_AL = +0.0042 mas²` (`p = 0.367`), `p(C_sky > C_AL) = 0.152`. MW Mira vs Cepheid on `C_sky` `<75 d`: **`p = 0.626`** (because 8/18 Miras had noisy negative `<75 d` `C_sky`!).
    - Multi-lag decay of `med C_sky(Δt)` on Miras: **`1–40 d: +0.0528` (`64.7% > 0`, Wilcoxon `p = 0.087`)**, `40–100 d: +0.0228`, `100–220 d: -0.0179`, `220–500 d: -0.0187`, `>500 d: -0.0047 mas²` (decays smoothly on the `~40–100 d` convective turnover timescale!).
  - **Direct Raw-Epoch 2D Scaling vs Independent 2MASS $K_s$ Angular Radius $\theta_{R,K}$ (ZERO catalog AEN!):**
    - Miras ONLY (`N=18`): **`Spearman(θ_{R,K}, σ_{2D,achrom}) = +0.507 (p = 0.0319)`**; All 30 Giants: **`+0.414 (p = 0.0229)`**.
    - Sky-fixed 2D amplitude $\sigma_{\rm 2D,sky}/\theta_{R,K}$ = **`6.01%`** (post-gate) / **`8.69%`** (post-color) — squarely inside Chiavassa+2018's `5–11%` 3D RHD range; total achromatic 2D RMS $\sqrt{2}\sigma_{\rm AL,achrom}/\theta_{R,K} = 17.05\%$ (`IQR 15.7–20.9%`), whereas `BIG_SRV` is `9.75%` (`IQR 5.9–13.5%`).
- **Self-Caught Caveats in Program 3:**
  1. Per-star Wilcoxon $p$ for `C_sky > 0` on 18 Miras is only **borderline (`p = 0.091` at `<75 d`, `p = 0.087` at `1–40 d`)** and MW `C_sky` Mira vs Cepheid is `p = 0.626`! Why is `σ_2D,achrom / θ_R = 17.1%` ~2–3× larger than `σ_2D,sky / θ_R = 6.0%`? Either (a) high-frequency `<1 d` / transit-to-transit uncorrelated instrumental/windowing noise on bright variable Miras (which drops out of `Δt > 1 d` pair covariances!), (b) convective cells changing rapidly or Mira pulsation phase aliasing, or (c) low pair counts per star in the `<75 d` flipped-scan bin!
  2. `BIG_SRV` lacked `EpochPhotometry` (only Miras and Cepheids had per-transit `G(t)` and `(BP-RP)(t)`).
  3. Regressing `r_i r_j` on `cos(Δψ)` uses ALL pairs `(i, j)` of a star, which are correlated (though our Wilcoxon test is strictly across `N = 18` independent stars, so per-star $p$-values have zero pair-correlation inflation!).

---

## PROGRAM 4 (TRACK 3): 100%-SKY GAIA DR4 WIDE-BINARY GRAVITY TEST + TRUE `G < 21` ISOLATION + EXACT 3D KEPLERIAN PROJECTION & 500 MOCKS
- **Part 4A — Exact 3D Spherical Perspective Correction (ab-initio 25%-sky DR4, `N = 743`):**
  - Exact vector subtraction of radial-velocity perspective projection across sky separation `Δr`: `|Δv_persp|` median `0.78 m/s` (ctrl) vs `8.53 m/s` (wide `5–25 kAU`, `q95 = 53.7 m/s`).
  - Ratio shift: `1.2414 -> 1.2416` (`+0.0002`, negligible!).
- **Part 4B — True Full-Catalog `G < 21` Isolation Audit (directly against `19,679,571` Gaia DR4 stars in 28 `GaiaSource` shards across `209` audited ab-initio pairs):**
  - Faint `G < 21` comoving 3rd-neighbor rate (`<30 kAU`, `Δpm < 2 mas/yr`, `|Δϖ| < 3σ`): **`4.35%` (`2/46`) in WIDE vs `0.00%` (`0/163`) in CTRL**; close `<3"` optical perturbers: `2.17%` (`1/46`) vs `0.61%` (`1/163`).
  - Removing audited contaminants shifted the 209-pair ratio `1.235 ± 0.173 -> 1.311 ± 0.172` (tiny `N_w = 44`, noisy!).
  - **Caveat:** Only `209` pairs in the 28 ab-initio shards were `G < 21`-audited (NOT all `1,553` 100%-sky pairs!).
- **Part 4C — 100%-Sky Expansion across ALL `12 / 12` HEALPix Base Pixels (`d < 150 pc`, sourced from El-Badry+2021 cross-matched to DR4 `GaiaSource` + `GaiaSourceWithRv` + `Nss*`, `N = 1,553` clean perspective-corrected DR4 binaries, `ctrl = 963`, `wide 5–30 kAU = 183`):**
  - Pooled `5–30 kAU` vs ctrl (`0.25–1.5 kAU`): **`1.188 ± 0.077`** (`95% CI [1.051, 1.341]`).
  - Acceleration ladder (vs high-accel `g_N/a_0 > 10`, `N_c = 1,185`):
    - `DEEP MOND (<0.30, N=41)`: **`1.222 ± 0.110`** (`CI [0.986, 1.429]`, QUMOND+EFE `1.171`).
    - `MOND Trans (0.3–1.0, N=62)`: **`1.220 ± 0.144`** (`[0.837, 1.413]`, QUMOND `1.138`).
    - `Quasi-Newt (1–3, N=75)`: `1.101 ± 0.120` (`[0.828, 1.388]`, QUMOND `1.084`).
    - **`Newton (3–10, N=190)`: `1.129 ± 0.051`** (`[1.026, 1.228]`, QUMOND `1.034` — **`+9.5%` excess ALREADY in the Newtonian regime `3–10 a_0`!**).
  - Mass bins (`<1.2 / 1.2–1.6 / >1.6 M_☉`): `1.228 ± 0.189 (N_w=23)`, `1.117 ± 0.120 (70)`, `1.186 ± 0.118 (90)`.
- **Part 4D — `50,000`-Triple Separation-Dependent Veto Efficiency Simulation (`35%` raw Tokovinin triple rate):**
  - Simulated DR4 `RUWE + RVS + NSS + resolved >0.7"` veto efficiency rises modestly from `79.6%` (`ctrl`) -> `81.8%` (`mid`) -> `84.1%` (`wide`), leaving **`7.14% -> 6.36% -> 5.57%` surviving hidden triples** (`~5.5–7.1%` with kinematic kick `>0.15 km/s`, whose fractional perturbation `Δv_kick / v_c(s)` grows as `sqrt(s)`!).
- **Part 4E — Exact 3D Keplerian Projection (`ṽ = v_2D * sqrt(s_2D)`) + Profiled Hwang+2022 $\gamma$ + `500` Calibrated Mocks (`scripts/15b_prog4e_exact3d_kepler_refit.py`):**
  - **Self-Caught Bug Fixed (`DEAD-39`):** Initial script `15_prog4` omitted `sqrt(s/a)` in the Keplerian template, forcing `m_scale` into the `0.80` lower bound and giving a spurious `ΔlnL = -6.40` (`lnL = -204.9`). Replacing with exact 3D vector projection `ṽ = v_2D * sqrt(s_2D)` jumped `lnL` by **`+80` units (`-204.9 -> -125.3`)**, matched the observed control median (`0.487` vs template `0.540` at `γ=1.2`), and placed `m_scale` cleanly inside the interior (`0.955` Newton, `0.877` QUMOND).
  - **Observed 100%-Sky Fixed-Dataset `ΔlnL = lnL(QUMOND+EFE) - lnL(Newton)` (`N = 1,553`):**
    - All 1,553: **`+1.47`** (`Newton: γ=1.6, f_t=0.024, f_c=0, m_s=0.955`; `QUMOND: γ=1.2, f_t=0.016, f_c=0.013, m_s=0.877`).
    - Low-mass `<1.4 M_☉ (N=606)`: **`+2.37`**; Strict-RV `e_dRV < 1.5 (N=1,435)`: **`+2.33`**.
  - **`500` Calibrated Mocks (`93.0%` pure-model power at $\alpha=0.05$):**
    - `200` Pure Newton mocks: `med ΔlnL = -6.51` (`95% [-12.51, +1.48]`) -> `P(>= +1.47 | Pure Newton) = 0.0299`.
    - **`100` Newton + `6.5%` Physical $s$-Dependent Triple-Kick mocks (`dv_trip ~ Exp(0.35 km/s)`):** `med ΔlnL = -3.88` (`95% [-10.19, +3.17]`) -> **`P(>= +1.47 | Newton + 6.5% Phys Triples) = 0.0990` (CONSISTENT!)**.
    - **`200` QUMOND+EFE mocks:** `med ΔlnL = +6.70` (`95% [-2.98, +15.33]`) -> **`P(<= +1.47 | QUMOND+EFE) = 0.1194` (ALSO CONSISTENT!)**.
  - **Self-Caught Caveats in Program 4:**
    1. **Grid mismatch in `15b`:** `fit_profile_model` on observed data profiled `γ ∈ {0.6, 0.8, 1.0, 1.2, 1.4, 1.6}` and `Newton` hit the upper grid edge **`γ = 1.6`**, whereas `fast_dlnL_mock` during the 500 mocks only profiled `γ ∈ {0.8, 1.0, 1.2, 1.4}` (and drew mocks from `pool_k = pools[1.6]`)! That grid asymmetry could slightly bias the mock calibration!
    2. **Constant vs `s`-dependent eccentricity $\gamma(s)$:** Hwang+2022 showed eccentricity index $\gamma(s)$ rises with separation (`~0.8` at `<500 AU` to `~1.3` at `>5,000 AU`), whereas our likelihood fits ONE global $\gamma$ across all separations!
    3. **Constant vs `s`-dependent `f_t` inside the likelihood:** The likelihood fits a scale-invariant `h_trip = Exp(-ṽ/1.4)` rather than a physical `dv_kick / v_c(s)` triple likelihood term — which is WHY physical `6.5%` triples shift the Newtonian null upward by `+2.63` logL units!
    4. `Newton (3–10 a_0)` bin already sits at `1.129 ± 0.051` (`2.5σ` above `1.000` and `1.9σ` above QUMOND `1.034`), strongly reinforcing a separation-dependent systematic/triple or mass-scale gradient!
    5. The 100%-sky sample (`N = 1,553`) is cross-matched from El-Badry+2021 (rather than ab-initio DR4 clustering), and full `G < 21` isolation was only verified on `209` ab-initio pairs.


---

## PART C — VERBATIM BLIND AUDIT #1: CLAUDE OPUS (`--model opus --effort high`)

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


---

## PART D — VERBATIM BLIND AUDIT #2: OPENAI CODEX (`gpt-6.1-sol`, `high`)

**Neither DDRA method qualifies.** Phase-2 supports several descriptive results, but the qualification evidence contains implementation mismatches, dependent validation labels, and invalid simulation calibration.

Audit basis: inspected implementation and saved outputs; independently recomputed holdout counts, development overlap, sample coverage, and selected numerical checks. I did not read the other auditors’ conclusions or rerun the complete acquisition pipeline. P0 below means blocking the stated inference; P1 means a material limitation.

**Cross-program provenance**

- **P0 for reproducible qualification:** `13b` manually reconstructs Parts 2A/2B from hard-coded summary numbers rather than loading retained per-star/per-trial results. Those summaries cannot establish which executable generated them.
- **P1:** current `dr4_lib.py` hashes to `2bc02a7a7677b1d0a122dacf4dbe05623fa776a6449af5688732b33900481803`, whereas the result records `e5d528…471c922`. This establishes version drift, not an astrometric-math change. Preserve the actual run-version source and input/output manifests before claiming reproducibility.

**Program 1 — bright-star zero point and H₀**

- **P0 — unidentified absolute bridge.** Write \(z_F\) for the residual bias of WB faint secondaries and \(z_Q\) for that of QSOs. Then
  \[
  z_B=\Delta\varpi_{\rm WB}+z_F.
  \]
  Your prediction substitutes \(z_Q\) for \(z_F\). The unmeasured term \(z_F-z_Q\), spanning different magnitude, colour and sky distributions, is absent from the ±3.59 μas uncertainty. The secondary split tests differential stability within its range; it does not identify this missing absolute offset.
- **P0 — unsupported target extrapolation.** The untrimmed SH0ES box contains 182 pairs, with maximum primary colour only **BP−RP = 1.811**. A nominal box ending at 2.8 supplies no calibration there. kNN always returns neighbours, including outside supported colour space; that is extrapolation without an extrapolation-error model.
- **P1 — correlated calibration errors.** Eight selected QSO shards and 24 richest WB shards do not establish representative all-sky calibration. Spatial covariance, QSO purity, shared WB errors and selection-dependent clipping need explicit treatment. ESA documents substantial spatial astrometric systematics; \(\chi^2/\mathrm{dof}\approx1\) does not remove them. [ESA systematic-error documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Data_processing/chap_cu3ast/sec_cu3ast_results/sec_cu3ast_syst.html).
- **P1 — cluster implementation/report mismatch.** The cluster reference is an inverse-variance **mean**, not `cluster_faint_med`. Reference uncertainty induces within-cluster covariance. The reported “jackknife” is the standard error of eight cluster estimates, not a delete-one-cluster re-estimation of the pooled statistic. Depth, spatial segregation and membership selection remain confounders.
- **P1 — fit nomenclature and uncertainty.** `12b` performs penalized optimization plus inverse-Hessian uncertainty: a local Gaussian/Laplace approximation, not demonstrated posterior marginalization. Its printed \(\chi^2(0.07)\) omits fitted `resid_dzp`, fixes scatter to 0.07 and uses \(N-1\); it is not the fitted model’s goodness-of-fit statistic. kNN uncertainties are reduced to one common scalar, losing calibration covariance.
- **Resolved caveat:** `95` is the standard DR4 six-parameter AGIS solution; DR4 does not retain the DR3 five-/six-parameter population split. The absence of `31` is therefore expected. [ESA secondary-source processing](https://gea.esac.esa.int/archive/documentation/GDR4/Data_processing/chap_cu3ast/sec_cu3ast_proc/ssec_cu3ast_proc_secondary.html).

| Claim | Verdict | Strict interpretation |
|---|---|---|
| Parallax-correction sign | **SUPPORT** | Subtract catalog bias; a positive corrected residual requires a negative additive correction. |
| QSO and WB sample means | **SUPPORT WITH CAVEAT** | Selected, clipped sample estimates with incomplete systematic covariance. |
| No faint-secondary drift | **DOWNGRADE** | No detected difference; limited sensitivity and no QSO–secondary bridge. |
| Independent absolute prediction −8.65 ±3.59 μas | **DOWNGRADE** | Conditional prediction assuming the missing transfer offset is zero. |
| Agreement with Cepheid free-ZP fits | **SUPPORT WITH CAVEAT** | Numerical compatibility under that assumption; not equivalence or independent validation of transferability. |
| \(H_{0,\mathrm{MW}}\approx72.3–72.5\) | **SUPPORT WITH CAVEAT** | Conditional MW-anchor rescaling with fixed slopes and other ladder rungs. |
| External SH0ES \(H_0\) measured to ±0.6 | **REJECT** | Neither a full ladder uncertainty nor a calibrated transfer-systematic uncertainty. |

**Program 2 — R2 qualification**

- **P0 — claimed AEN-free calibration contradicts code.** At `13_prog2:85`, split-half calibration explicitly calls **`include_aen=True`**. Only scan-law extraction for injections uses `False`. Consequently, Part 2A does not qualify the advertised AEN-free error model.
- **P0 — split halves are not independent external truth.** Shared attitude/calibration errors and common biases can cancel in odd–even differences. Adjacent transits can remain correlated. Catalogue agreement also reuses the same observations. These tests assess internal repeatability, not absolute bias or acceleration-tail coverage.
- **P0 — injection executable differs materially from the dossier.** `fast_orbit_veto_scan` searches **120 circular periods**, returns immediately, and applies **\(5\ln n\)**. It performs no advertised eccentric refinement. The dossier’s explanation involving a 20-frequency eccentric search and \(7\ln n\) is incorrect for the inspected implementation.
- **P0 — operating thresholds differ.** Headline power uses \(\Delta\mathrm{BIC}>-2.03\), while headline low FPR uses \(>10\). They are different operating points. Detection by a circular harmonic also does not establish correct eccentric-orbit recovery.
- **P0 — target-specific power is not target-specific.** The van Maanen test uses the **largest-transit-count surrogate scan law**, fixed 50 μas errors, supplied \(P,e\), a 30-phase search and \(\Delta\mathrm{BIC}_{4\mathrm{TI}}>0\). The earlier production check uses actual target epochs and 60 phases. The quoted 98% cannot qualify the actual target’s exclusion power.
- **P0 — holdout labels are endogenous.** `PAIR_M1` secondary masses derive from the same fitted accelerations used by closure/angle diagnostics. Thus high-/normal-mass separation is not independent anomaly truth. “Recall” and “FPR” are **H1/H2 trigger rates**, not validated sensitivity/specificity. [ESA mass-processing definition](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_masses/ssec_cu4nss_masses_processing.html).
- **P0 — post-holdout selection.** The frozen combined executable includes Blend. Removing it after inspection defines a revised decision rule. Prespecified components retain descriptive value; they do not automatically qualify the newly selected combination.
- **P1 — regime and control coverage.** Six bright stars cannot establish regime-wide calibration. Twenty clean scan laws omit realistic correlated, chromatic and gate-dependent nulls. Gaussian and quadratic-acceleration nulls have essentially the same residual law because the fitted baseline contains the injected quadratic terms. H2 selection by descending source ID covers only **six** base pixels, versus twelve for H1.
- **P1 — MC significance is approximate.** Independent Gaussian draws discard acceleration/parallax/mass covariance and asymmetric mass distributions. Error doubling does not establish coverage. At 2,000 draws, the threshold permits at most two successes; Monte Carlo SE near \(p=0.00135\) is approximately **0.00082**.
- **P1 — geometry is not assumption-free.** It uses fitted polynomial accelerations, their precision, perspective treatment and finite-baseline approximations. Angular thresholds lack uncertainty-aware calibration.
- **Flag correction:** most nonzero flags are **CURV**, meaning significant relative curvature—not demonstrated triples. H2 has CURV in **223/250** systems. [ESA flag definitions](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_non--single_stars/ssec_dm_nss_resolved_pair.html).

| Claim | Verdict |
|---|---|
| Zero overlap with the specified 256 development IDs | **SUPPORT** — independently verified for both components. |
| Universal independent-truth error calibration | **REJECT**. |
| Negative null BIC quantiles are inherently suspicious | **REJECT** — penalization can legitimately produce them; the executable mismatch is the issue. |
| 0/600 implies FPR <0.50% | **SUPPORT WITH CAVEAT** — one-sided 95% bound is 0.498%, conditional on the simulated null ensemble and executable. |
| Production orbital-search FPR/power qualified | **REJECT**. |
| Strong H1/H2 diagnostic separation | **SUPPORT** descriptively; **REJECT** as independent anomaly-classification validation. |
| Dynamical OR/AND rates | **SUPPORT** — recomputed 38/47 versus 31/250, and 28/47 versus 19/250. |
| H2 triggers are genuine triples | **REJECT** as established fact; requires external adjudication. |

**Program 3 — chromaticity and convection**

- **P0 — residual covariance is not the original sky covariance.** With fitted residuals \(r=My\),
  \[
  \operatorname{Cov}(r)=MKM^\top.
  \]
  Astrometric and chromatic fits create/remove cross-transit covariance and can absorb astrophysical variability. The scan-flip estimator needs null and signal injections through the entire fitting procedure.
- **P0 — causal decomposition is underidentified.** \(C_{\rm sky}\cos\Delta\psi\) assumes isotropic sky covariance. Instrumental covariance need not be angle-independent, and lag, scan angle, colour and pulsation phase can be coupled. Sign reversal alone does not uniquely identify convection.
- **P0 — convection detection is unsupported.** The final star-level tests give approximately 0.09, with no Mira–Cepheid separation in \(C_{\rm sky}\). Gate-model revisions and multiple lag choices make these exploratory results.
- **P0 — 6.01% is not a calibrated convection amplitude.** `sqrt(2*max(0,C_sky))` truncates noisy negative estimates, then interprets finite-lag covariance as a variance amplitude. Uncertainty, attenuation and the zero-lag covariance are unmeasured.
- **P1 — “instrumental variance removed” overstates identification.** Brightness/colour correlate with astrophysical pulsation. Generic magnitude thresholds are not observed gate assignments. In-sample removal needs predictive controls. The noise subtraction uses mean transit variance rather than the fitted residual covariance.
- **P1 — unequal treatment and controls.** SRVs lack epoch photometry; BRIGHT49 lacks the same correction. Their residuals cannot support equivalent “achromatic” comparisons or confirm saturation causation.
- **P1 — inference and scaling.** Star-level Wilcoxon avoids treating all pairs as independent replicates, but does not cure biased, heteroscedastic per-star estimators or its symmetry assumptions. Require pair-angle conditioning, adequate flipped-pair counts, multiplicity control, matched stellar controls, and angular-radius uncertainties including 2MASS phase/saturation and surface-brightness calibration.

| Claim | Verdict |
|---|---|
| Per-transit photometry fixes the constant-G bug | **SUPPORT**. |
| Selected Miras retain much larger residual RMS | **SUPPORT WITH CAVEAT** — residual variability, not identified convection. |
| 63.8% instrumental removal / zero Cepheid convection | **DOWNGRADE** — median fitted removal / no detected positive covariance; no equivalence bound. |
| Scan-flip establishes convection and 40–100 d turnover | **REJECT**. |
| Radius–residual correlation | **SUPPORT WITH CAVEAT** — exploratory, selected and potentially confounded. |
| 6% validates Chiavassa’s 5–11% prediction | **REJECT** — uncalibrated estimator and unmatched statistic/population. The paper establishes simulated photocentre excursions, not validation of this estimator. [Chiavassa et al.](https://arxiv.org/abs/1808.02548). |
| 17% total versus 6% correlated amplitude identifies missing physics | **DOWNGRADE** — compatible with several noise/signal decompositions; none identified. |

**Program 4 — wide-binary gravity**

- **P0 — mock statistic differs from observed statistic.** Observations profile six eccentricity values, mocks four; optimizer iteration limits also differ. Newton hits the excluded \(\gamma=1.6\) edge. These are not exchangeable evaluations of one statistic.
- **P0 — alternative generation is wrong.** `pool_k` is fixed once from the **Newton fit**, then reused for QUMOND mocks despite QUMOND’s different fitted \(\gamma\). Chance-component scaling also differs between generator and likelihood. The reported calibrated probabilities and 93% power are therefore invalid.
- **P0 — “physical” triple kicks are not physical vector kicks.** `hypot(v_kep,kick)` always increases speed, omitting random vector cancellation. The likelihood’s scale-invariant exponential is inconsistent with separation-dependent contamination.
- **P0 — gravity model is an approximation.** A hard-coded scalar boost applied to Newtonian templates is not a full QUMOND+EFE orbital prediction, including external-field orientation, true separation and orbital evolution. Correct Newtonian projection does not make this alternative exact.
- **P0 — isolation claim contradicts implementation.** Searches use only the primary’s shard, without neighbouring-shard coverage; radius is capped at **90″**, insufficient for 30 kAU throughout this sample. The cut is **Δpm <6**, with \(|\Delta\varpi|<3\sigma_{\varpi,3}+0.6\) mas, not the stated cuts. There is no explicit \(G<21\) filter. Failed reads default to uncontaminated.
- **P0 — triple survivor denominator is wrong for the selected sample.** Multiplying raw fraction by survival gives a fraction of the parent population. Assuming singles survive, the corresponding selected fractions are approximately **9.9% and 7.9%**, not 7.1% and 5.6%. Moreover, `K1_in>0.15` tests RV amplitude, not photocentre proper-motion contamination.
- **P1 — sample characterization.** Fourteen richest shards per base pixel provide coverage across twelve pixels, not a complete or uniform 100%-sky sample. The inspected 1,553-pair selection contains no explicit NSS-table veto.
- **P1 — likelihood omissions.** Missing measurement-error convolution, selection reconstruction, separation-dependent eccentricity, calibrated mass/extinction/metallicity errors, and realistic contamination can change the result. An absolute-magnitude interval alone does not establish main-sequence membership. Histogram discontinuities, single-start optimization and boundary fits require stability checks.
- **P1 — acceleration labels.** \(GM/s_{\rm projected}^2\) is an upper bound on the true Newtonian acceleration. The 3–10 bin is not guaranteed Newtonian; its excess suggests a modelling problem but does not identify its cause. Shared controls also correlate ladder-bin ratios.

| Claim | Verdict |
|---|---|
| Perspective correction barely changes this statistic | **SUPPORT WITH CAVEAT** — observed sample/result. |
| 209 pairs establish full-catalog isolation | **REJECT**. |
| Selected-sample ratio 1.188 ±0.077 | **SUPPORT WITH CAVEAT** — descriptive bootstrap result, not a gravity measurement. |
| Exact Newtonian projected observable fixes the old normalization | **SUPPORT**. |
| \(\Delta\ln L=+1.47\) | **SUPPORT WITH CAVEAT** — output of the specified approximate likelihood. |
| Calibrated p=.0299/.0990/.1194 and 93% power | **REJECT** pending identical-statistic, corrected-generator reruns. |
| Newton-plus-triples and QUMOND both remain viable | **SUPPORT WITH CAVEAT** — neither excluded; quoted calibration cannot substantiate precise compatibility levels. |

**DDRA governance decisions**

| Record | Decision | Required gate |
|---|---|---|
| `gaia_dr4_kepler_closure_and_epoch_veto_v1` | **Remain PROVISIONAL** | Versioned executable; AEN-free regime/tail calibration; production-identical injection tests; externally adjudicated labels; fresh locked evaluation of the final OR/AND rule with declared acceptance limits. Retire Blend now. |
| `gaia_dr4_parallax_bias_and_alias_veto_v1` | **Remain PROVISIONAL** | Measure the QSO–secondary transfer, cover reddened Cepheids, propagate spatial/kNN covariance, and validate target-domain coverage. Phase-2 does not qualify alias-veto performance. |
| `DEAD-38` | **WARRANTED, scoped** | Reject this standalone contamination veto for resolved `PAIR_M1` pairs. H2/H1 trigger rates are 64.0%/34.0%; reverse-direction Fisher \(p=1.33\times10^{-4}\). Call them proxy-group rates, not truth-labelled FPR/recall. |
| `DEAD-39` | **WARRANTED, scoped** | Reject the mismatched projected-velocity template. \(\tilde v=(v_{\perp}/\sqrt{GM/a})\sqrt{s/a}\), with joint position–velocity projection. The ≈12% bias is implementation-dependent; the likelihood-sign reversal is not gravity evidence. |

Audit trail: inspected scripts 12–15b/library, reconciled saved parquet counts, checked ESA definitions, and retained failed inference paths above. **No diary or DDRA ledger was written because this session permits read-only filesystem access.**
