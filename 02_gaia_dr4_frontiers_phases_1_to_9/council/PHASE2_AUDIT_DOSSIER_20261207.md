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
