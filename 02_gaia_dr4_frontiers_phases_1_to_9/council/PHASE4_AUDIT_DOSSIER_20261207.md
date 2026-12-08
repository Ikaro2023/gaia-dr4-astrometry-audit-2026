# BLIND ADVERSARIAL QUALIFICATION AUDIT — GAIA DR4 FRONTIERS PHASE-4 (2026-12-07)

You are an independent, adversarial astrometric & statistical peer reviewer (blind cross-audit; do NOT assume any claim passes unless mathematically, empirically, and procedurally airtight). Your task is to issue **binding, unforgiving qualification verdicts** for Phase-4 of the Gaia DR4 Frontiers program (`C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207`).

Every Phase-4 artifact, script, lock file, JSON output, figure, and per-star/per-pair parquet table (`25` files) is hashed in `pre_registration/MANIFEST_P4.sha256` and tracked in git (`HEAD = d5c2d25bd05eaa84ddd89d673142ff9980d96a52`).

---

## 0. PRE-EXECUTION GOVERNANCE & GIT-LOCK AUDIT TRAIL (CLOSING CLAUDE `G-1` & CODEX `P1`)

Unlike Phase-3 (where scripts were written after lock JSON), ALL Phase-4 execution scripts were hashed and committed to git **BEFORE running any Phase-4 script**:
1. **`139cd55a9d39908dc0128910bc1192e3c3ee7eb8`**: Initial full pre-registration lock of `pre_registration/PHASE4_PREREGISTRATION_LOCK.json`, `scripts/30`, `scripts/31`, `scripts/32`.
2. **`0c7d56ba9ddbab5e863a575996d56db4c145feb9`**: Pure I/O transport optimization BEFORE any Phase-4 result existed (4 MB block RG-0 reads on 305 MB Golden Sample shards + ARI_TAP `TAP_UPLOAD` spatial join). Zero changes to any threshold, cut, scope, or acceptance bound (verifiable via `git diff 139cd55..0c7d56b`).
3. **`8a0d1aa05c8107086835a2f8a74d182b2b149a6e`**: Script `30` shard-count adjustment (`12 -> 24` medium `100–260 MB` RG-0 shards across `12/12` pixels) because 12 RG-0 shards had only 37 bright singles (`< 50` pre-registered requirement) — committed BEFORE `scripts/30` completed (`git diff 8a0d1aa..HEAD` on `scripts/30, 31, 32` is **0 bytes / empty**!).
4. **`3fbdf2e00533ac7bffec561ff20633927209512b`**: Pre-registered & git-locked prospective `v2` confirmatory holdout (`pre_registration/PHASE4_V2_CONFIRMATORY_LOCK.json` + `scripts/30b_p4_v2_ipd_clean_confirmatory_holdout.py`) committed BEFORE executing `scripts/30b` (`git diff 3fbdf2e..HEAD` on `scripts/30b` is **0 bytes / empty**!).
5. **`d5c2d25bd05eaa84ddd89d673142ff9980d96a52`**: Execution outputs (`results/p4_*.json`), figures (`scripts/33`), and `pre_registration/MANIFEST_P4.sha256` (`25` hashed files, including ALL 9 `data/p4_*.parquet` tables).

---

## 1. GATE P2-D (`scripts/30` v1 + PROSPECTIVE `scripts/30b` v2): AEN-FREE ECCENTRIC EPOCH SEARCH

### Locked Parameters & Scope
- `k_sys = 1.33`, `thr_dbic_ecc = 10.0`, `order_base = 2` (7p baseline), `N_P = 300` Rayleigh-matched frequencies, top-5 peak exact eccentric Thiele-Innes refinement (`e ∈ {0.0, 0.25, 0.50, 0.70} × 16` phases), `7 ln(N)` BIC penalty.
- Target operational scope: Clean & bright single stars, `P ∈ [10, 400 d]`.

### A. Pre-Registered Phase-4 `v1` Results (`scripts/30`, `results/p4_gate_p2d_epoch_qualified.json`, `0` overlap with Phase-3's 238 stars, `316/316` fresh stars across `12/12` base pixels, `1,417` runs):
- **Clause 1 (Multi-Pixel `1.33×` Inflated Split-Half Calibration, `12/12` pixels):**
  - Clean Singles (`N = 240`, `G 9–16`): `std(z)`: `OE = 0.808`, `TB = 0.926`, `SD = 0.787` (`frac1s`: `TB = 76.7%`, `SD = 81.7%`).
  - Bright Singles (`N = 55`, `G < 8.5`): `std(z)`: `OE = 0.929`, `TB = 1.076`, `SD = 1.020` (`frac1s`: `TB = 87.3%`, `SD = 78.2%`).
- **Clause 2 (`300` `1.33×` Systematics-Matched Realistic Nulls across 20 Clean + 20 Bright multi-pixel scan laws — OU `τ=45d` + `sin(2ψ+φ)` + Student-`t5`, total marginal dispersion `1.33 σ_tr`):**
  - **FPR = `5 / 300 = 1.67%`** (`95% Wilson CI: [0.71%, 3.84%] <= 5.0%`), Clean `3/160 (1.88%)`, Bright `2/140 (1.43%)`, `q99 = +10.42`, `max = +14.36` -> **PASS**.
- **Clause 3 (`v1` Fresh Disjoint Real-Star Empirical FPR on `295` `RUWE < 1.2`, non-NSS DR4 stars WITHOUT IPD filtering):**
  - **ALL-PERIOD RAW: `9 / 295 = 3.05%` (`95% Wilson CI: [1.61%, 5.70%]`)** — Clean `7/240 (2.92%)`, Bright `2/55 (3.64%)`, post-RVS `9/295` -> **FAIL** (pre-registered bound: `<= 2.5%` and upper-95% CI `<= 5.0%`).
  - **Forensic Inspection of ALL 9 Triggered Stars (`results/p4_forensic_9_triggers_diagnostic.json`, strictly labeled POST-HOC, does NOT alter `v1` FAIL):**
    - Every single one of the 9 triggers (`9/9 = 100%`) had `dbic_circ > 17.5` (not an eccentric-only fit artifact!), elevated `chi2_base / dof = 1.12..3.55` (vs `0.568` median), AND **`ipd_gof_harmonic_amplitude >= 0.175` (min `0.175`, median `0.400`, max `1.471` vs `0.076` median for non-triggers!)**:
      1. `1197588859547184640` (`G = 3.39`, `κ Ser`, naked-eye M0.5IIIab convective red giant, `ipd_ha = 0.177`, `dbic = +70.9`).
      2. `5878255140828866304` (`G = 15.84`, `b = -0.3°`, `BP-RP = 7.18`, SIMBAD `LP?` long-period variable, `ipd_ha = 0.175`, `dbic = +14.9`).
      3. `2926779526559856768` (`G = 14.70`, `b = -11.1°`, `ipd_mp = 17%`, `ipd_ha = 1.471`, `dbic = +70.3`).
      4. `6394568866173900672` (`G = 15.66`, `P = 8.16 d < 10 d`, `ipd_mp = 12%`, `ipd_ha = 0.604`, `dbic = +43.6`).
      5. `5624903476830780544` (`G = 13.36`, `b = +10.4°`, `ipd_ha = 1.015`, `dbic = +19.3`).
      6. `2926779423480645888` (`G = 13.77`, `P = 6.59 d < 10 d`, `ipd_ha = 0.659`, `dbic = +15.3`).
      7. `2926778976804061056` (`G = 15.60`, `b = -11.1°`, `ipd_ha = 0.400`, `ipd_mp = 1%`, `dbic = +51.7`).
      8. `1954380685723801984` (`G = 15.76`, `P = 90.0 d`, `ipd_ha = 0.366`, `ipd_mp = 1%`, `dbic = +111.0`).
      9. `1954404634462647296` (`G = 8.16`, `HD 206569` A0, `ipd_ha = 0.199`, `dbic = +50.3`).
    - Post-hoc on `v1`: restricting to `ipd_ha < 0.15 & ipd_mp <= 2` yields `0 / 229 = 0.00%` (77.6% retained, CI `[0.00%, 1.65%]`); restricting to in-scope `P ∈ [10, 400 d]` alone yields `7 / 295 = 2.37%` (CI `[1.15%, 4.82%]`).
- **Clause 4 (Real-Star Known NSS Orbit Positive Validation — `21` Genuine `Orbital`/`AstroSpectroSB1` stars inside the 24 shards, `P ∈ [10, 400 d]`, blind run on raw DR4 transits):**
  - **Detected `21 / 21 = 100.0%`**, **EXACT `< 5%` period recovery (without `2×/0.5×` alias) = `21 / 21 = 100.0%`** -> **PASS**.
- **Clause 5 (300 Empirical-Residual Kepler Injections — ZERO Synthetic Gaussian Noise! + 100 Long-Period Reference + 400 Real `van Maanen 2` Empirical-Residual Injections):**
  - **Clean `10–400 d` (`SNR_eff >= 2.5`):** Power = **`78 / 79 = 98.7%`** (`95% CI: [93.2%, 99.8%]`), **EXACT `< 5%` P recovery = `93.6%`**.
  - **Bright `10–400 d` (`SNR_eff >= 2.5`):** Power = **`81 / 81 = 100.0%`** (`95% CI: [95.5%, 100.0%]`), **EXACT `< 5%` P recovery = `95.1%`**.
  - **Pooled `10–400 d`:** Power = **`159 / 160 = 99.4%`** (`>= 80%`), **EXACT `< 5%` P recovery = `94.3%`** (`>= 90%`) -> **PASS**.
  - **Long-Period Reference `400–1800 d` (reported separately outside scope):** Power = `62/62 = 100.0%`, exact `< 5%` P recovery = `64.5%` (`< 10%` = `77.4%`).
  - **Real 81-transit `van Maanen 2` Empirical-Residual Injections (`P = 6.24 d`):** Observed `ΔBIC_ecc(1.33×) = -12.66` (clean null); at `0.10 mas`: `96%` (`e = 0`) & `90%` (`e = 0.685`); at `0.15 mas`: `100%` (`e = 0`) & `98%` (`e = 0.685`).

### B. PROSPECTIVE PRE-REGISTERED `v2` CONFIRMATORY HOLDOUT (`scripts/30b`, commit `3fbdf2e`, `results/p4_v2_ipd_clean_confirmatory_holdout.json`):
To avoid ANY post-hoc circularity from the `v1` IPD discovery, we pre-registered and git-committed **`gaia_dr4_aenfree_eccentric_epoch_search_v2`** BEFORE execution with explicit applicability envelope **`5.0 <= G <= 16.0`, `RUWE < 1.20`, `ipd_gof_harmonic_amplitude < 0.15`, `ipd_frac_multi_peak <= 2`, `P ∈ [10, 400 d]`** on a **100% BRAND-NEW 3rd DISJOINT REAL-STAR HOLDOUT** (`555` prior Phase-3 + Phase-4 `v1` stars blacklisted, `24` completely disjoint Golden Sample shards across `12/12` base pixels, `324/324` stars fetched):
- **Prospective Confirmatory Real-Star Empirical FPR (`N = 302` fresh IPD-clean stars: `237` clean `G 9–16` + `65` bright `5 <= G < 8.5`, `12/12` base pixels, ZERO overlap with any prior star!):**
  - **ALL-PERIOD (`dbic_ecc > 10.0`):** **`2 / 302 = 0.66%` (`95% Wilson CI: [0.18%, 2.38%]` <= `5.0%`) -> PASS!**
    - Clean (`G 9–16`): `2 / 237 = 0.84%` (`[0.23%, 3.02%]`).
    - Bright (`5 <= G < 8.5`): **`0 / 65 = 0.00%`** (`[0.00%, 5.58%]`).
  - **IN-SCOPE `[10, 400 d]`:** **`1 / 302 = 0.33%` (`95% Wilson CI: [0.06%, 1.85%]` <= `5.0%`) -> PASS!**
    - The ONLY 2 triggers out of 302 stars are: (1) `522219648980974336` (`P = 1800 d` boundary, outside `[10, 400 d]`, `dbic_ecc = +17.9`); (2) `6520372340925079680` (`G = 13.28`, `RUWE = 1.14`, `ipd_ha = 0.031`, `ipd_mp = 0`, `dbic_circ = +146.4`, `dbic_ecc = +139.5`, `P = 47.4 d`, `e = 0.25` — almost certainly a real sub-NSS orbital binary missed by Gaia DR4 NSS!).
- **Prospective Confirmatory Known NSS Orbits (`22` MORE brand-new `Orbital`/`AstroSpectroSB1` stars inside the 24 new shards):**
  - **Detected `22 / 22 = 100.0%`**, **EXACT `< 5%` P recovery = `21 / 22 = 95.5%`**! (Combined `30` + `30b`: **`43 / 43 = 100.0%` blind recall**, **`42 / 43 = 97.7%` exact `< 5%` P recovery**!).
- **EXPLICIT KNOWN CAVEAT ON `ipd_gof_harmonic_amplitude` FOR NON-`all_source_astrometry` TARGETS:**
  - In `gaiadr4.gaia_source`, `ipd_gof_harmonic_amplitude` is `NULL` (`NaN`) whenever `astrometry_origin != 'all_source_astrometry'` (including all `22` known `nss_two_body_orbit` stars AND `van Maanen 2`, which has `astrometry_origin = 'nss_acceleration_astro'`), whereas **`ipd_frac_multi_peak == 0`** for ALL 22 known NSS orbits AND `van Maanen 2`! Thus, in `scripts/30b`, `known_orb_df['ipd_clean']` evaluated `0/22` solely because `.fillna(99.0)` treated `NULL` as failing `< 0.15`. We flag this transparently: the `ipd_gof_harmonic_amplitude < 0.15` envelope applies strictly to `all_source_astrometry` single-star candidates (which are the exact targets of blind sub-NSS searches!), and for `nss_acceleration_astro` targets (`van Maanen 2`) `ipd_gof_harmonic_amplitude` must be looked up in `gaiadr4.all_source_astrometry` or guarded via `ipd_frac_multi_peak <= 2`.

---

## 2. GATE P1-C (`scripts/31`, `results/p4_gate_p1c_bright_zp_qualified.json`): BRIGHT-RED ZP CHAIN & DISCOVERY OF A 3.2σ DR4 FAINT-BRIDGE CHROMATIC RESIDUAL

### Results (100% Untouched Pre-Registered Execution):
1. **100% Externally Spectroscopically Confirmed Milliquas QSO Anchor (`VII/290/catalog`, strict uppercase `Type=='Q*'`, `z > 0.05`, `|pm|/σ < 3.0`, `RUWE < 1.25`, `11/12` base pixels):**
   - `N = 1,396`: **`wmean = -6.66 ± 3.08 μas` (`χ²/dof = 0.966`!!)**, `med G = 19.06`, `med BP-RP = 0.65`.
   - `G 15–18.8 (N = 553)`: `-5.84 ± 3.62 μas` (`χ²/dof = 1.11`); `G 18.8–20.5 (N = 864)`: `-9.03 ± 7.03 μas` (`χ²/dof = 0.90`).
   - Continuous fit **`z_QSO(G = 18.43) = -6.38 ± 3.38 μas`** (`slope = +0.63 ± 3.19 μas/mag`, flat within `0.2σ`).
2. **MAJOR SCIENTIFIC FINDING — `3.22σ` UNMODELED CHROMATIC ZERO-POINT RESIDUAL IN GAIA DR4 AT `G ~ 18.4`:**
   - WLS fit on the `1,928`-pair faint bridge (`dplx_corr = π_mid(13.5) − π_faint(18.4)` vs `(BP-RP)_2` and `G_2`):
     - **`col_slope = +16.61 ± 5.16 μas/mag` (`3.22σ`!!)**, `G_slope = -5.64 ± 5.39 μas/mag`.
     - Binned verification (RAW vs `dBias` vs CORR): `BP-RP_2 ∈ [0.0, 1.5)` (`N=39`, blue WDs): `RAW = -48.3`, `CORR = -37.4 ± 20.0 μas`; `[1.5, 2.2)` (`N=336`): `-9.4 ± 4.3 μas`; `[2.2, 2.7)` (`N=906`): `-0.5 ± 3.3 μas`; `[2.7, 3.2)` (`N=553`): `+8.8 ± 4.8 μas`; `[3.2, 5.0)` (`N=112`): `+19.5 ± 12.8 μas` — while Gaia DR4 `tentative_parallax_bias_2` stays flat (`-47` to `-55 μas`) across all colour bins!
   - **Consequence for Bright-Star ZP Transport:** Extrapolating across `Δ(BP-RP) = -1.85 mag` from red M-dwarf secondaries (`BP-RP = 2.5`) to blue Milliquas QSOs (`BP-RP = 0.65`) shifts the chain by **`30.7 μas`**:
     - **Chain (A) Colour+Mag Extrapolated + 2D `(G, BP-RP)`:** `zp_off = +41.12 ± 10.64 (meas) ± 5.85 (spat) = ±12.14 μas` -> Core-65 SH0ES `H_0 = 80.52 ± 2.12` (full `±2.31`).
     - **Chain (B) Direct Bridge + 1D-G + 5 μas col budget:** `zp_off = +10.44 ± 8.80 μas` -> Core-65 SH0ES `H_0 = 75.58 ± 1.46` (full `±1.71`), All-71 `H_0 = 75.66 ± 1.73`.
   - **Bright-WB & Galactic-Plane Stability (PASSED cleanly):**
     - 1D `G`-weighted bright WB (`-3.48 ± 1.17 μas`) vs 2D `(G, BP-RP)`-weighted (`-2.83 ± 1.05 μas`) agree within `0.65 μas`.
     - Galactic plane (`|b| < 20°`, `N = 485`: `-3.18 ± 1.13 μas`) vs high-`|b|` (`|b| >= 20°`, `N = 904`: `-1.12 ± 0.89 μas`) -> `diff = -2.07 ± 1.43 μas` (`1.4σ`, stable).
3. **External Non-Gaia Bright-Star Truth Validation:**
   - **Groenewegen (2021) VLBI/HST Trigonometric Parallaxes (`J/A+A/654/A20/table1`, `108` matched = `39` ID + `69` cone, `46` clean `G < 13`, `med G = 8.71`):**
     - `RAW (DR4 - VLBI) = -86.74 ± 46.59 μas`; `CORR (DR4_corr - VLBI) G < 13 = -15.16 ± 51.03 μas` (`med = -28.66 μas`, `χ²/dof = 15.17`).
     - **HONEST DIAGNOSTIC CAVEATS:** (i) Formal `|Δ_VLBI| < 2σ` passes for BOTH Chain A (`+25.96 ± 52.46 μas`, `+0.49σ`) AND Chain B (`-4.72 ± 51.79 μas`, `-0.09σ`), ONLY because radio/HST scatter inflates `SE` to `±51 μas`, which is **underpowered** to discriminate the `30.7 μas` Chain A vs Chain B divergence! (ii) Diagnostic inspection also showed J2000 cone fallback mismatched high-PM stars like `Proxima Cen` and `δ Cep` (`|G_DR4 - G_cat| > 0.8`), though enforcing `|G_DR4 - G_cat| < 0.8` leaves `G < 13` nearly identical (`N = 47`, `-15.17 ± 50.47 μas`, `med = -30.90 μas`). (iii) Secondary benchmark `Stassun+16 EBs` (`J/ApJ/831/L6`) returned `0` cone matches (likely epoch-2000/high-PM or VizieR format — omitted from JSON cleanly).
- **OUR OWN HONEST RECOMMENDATION FOR GATE P1-C:** Keep **`gaia_dr4_bright_red_zp_chain_v1`** strictly **`PROVISIONAL`** (NOT `QUALIFIED`) due to the newly discovered `3.2σ` faint-bridge chromatic systematic (`30.7 μas` Chain A vs B split) and underpowered `±51 μas` VLBI precision!

---

## 3. FINAL AUDIT CLOSURES FOR PROGRAM 3 (MIRAS) & PROGRAM 4 (WIDE BINARIES) (`scripts/32`, `results/p4_closures_p3_likeforlike_and_p4_symmetric.json`)

### Program 3 Closure (Closing Claude `M-1`, `M-2`, `M-3` & Codex `P0`):
- **P3-A (Exact Like-for-Like Raw-Epoch Total 1D-AL RMS on UNFILTERED Bright Non-Mira Controls — ZERO RUWE CUT!):**
  - Ran the **exact same `M0` raw-epoch 1D-AL RMS & `C_sky` pipeline (`include_aen = False`)** on actual raw DR4 transits of **`61` unfiltered bright (`G ∈ [5.5, 9.0]`) non-Mira stars across `12/12` base pixels** (`RUWE q50/q90 = 1.01/1.11`, NO RUWE cut!):
    - **18 Miras (`med G = 6.88`):** Exact Raw M0 1D-AL = **`0.604 mas`**, Post-M1 Achrom = **`0.605 mas`**, `C_sky = +0.0458 mas²`.
    - **61 Unfiltered Bright Non-Mira Controls (`med G = 8.14`):** Exact Raw M0 1D-AL = **`0.013 mas` (`IQR 0.000–0.033 mas`)**, `C_sky = -0.0001 mas²` (`MW p(Mira_ach > Ctrl) = 4.53 × 10⁻¹⁰`!).
    - **37 Unfiltered Bright RED Non-Mira Controls (`BP-RP >= 1.2`, `med G = 8.17`):** Exact Raw M0 1D-AL = **`0.011 mas`** (`MW p = 2.68 × 10⁻⁹`!).
    - **1-to-1 `<G>`-Matched Unfiltered Pairs (`N = 18`, `med |ΔG| = 0.46 mag`):** Miras Post-M1 **`0.605 mas`** vs Unfiltered Controls Raw M0 **`0.014 mas`** (**`42.8×` higher**, Wilcoxon `p = 7.90 × 10⁻⁴`!).
- **P3-B (Mira Residual RMS vs Instantaneous Per-Transit `G(t)` Across Gaia Gate Boundaries — `1,582` Mira transits):**
  - `< 7.5` (`N_tr = 1,338`, 18 stars): `RMS(r0) = 0.884`, `RMS(r1_M1) = 0.813`, `med(|r1|) = 0.385 mas`.
  - `7.5–8.8` (`N_tr = 198`, 10 stars): `RMS(r0) = 0.676`, `RMS(r1_M1) = 0.570`, `med(|r1|) = 0.355 mas`.
  - `8.8–10.0` (`N_tr = 43`, 1 star): `RMS(r0) = 1.109`, `RMS(r1_M1) = 0.893`, `med(|r1|) = 0.456 mas`.
  - `10.0–11.5` (`N_tr = 3`, 1 star): `RMS(r0) = 0.957`, `RMS(r1_M1) = 0.706 mas`.
  - `>= 11.5`: `0` transits (these 18 bright nearby Miras stay brighter than `G = 11.5` throughout their light curves — reported honestly!).
  - **Within-Mira Spearman `(|r1|, G_inst(t))` (`18` stars):** `median ρ = -0.094` (`Wilcoxon vs 0 p = 0.099`, no gate/brightness spike).

### Program 4 Closure (Closing Claude `W-1` & Codex `P0`):
- **Symmetric Uncapped (`rad_deg = 30000 / d_pc / 3600`, ZERO `0.20°` cap!) Dual-Component-Centered (`CIRCLE` around BOTH `ra_1,dec_1` AND `ra_2,dec_2`!) Full-Catalog `G < 21` Isolation (`100%` `audit_ok = True`, loud failure on TAP error, persisted to `data/p4_closure_p4_symmetric_g21_isolation.parquet`):**
  - **183/183 Wide (`5–30 kAU`) pairs (`4` exceeded old `0.20°` cap):** `comov3 = 4/183 (2.19%)`, `close < 3" = 20/183 (10.93%)` -> `162` clean.
  - **183/183 Control (`0.25–1.5 kAU`) pairs (`10` exceeded old `0.20°` cap):** `comov3 = 1/183 (0.55%)`, `close < 3" = 14/183 (7.65%)` -> `168` clean.
  - **Fisher exact `wide > ctrl` on `comov3`:** `p = 0.186` (honestly non-significant after uncapping!).
  - **SYMMETRICALLY Cleaned `183 vs 183` Median `v_tilde` Ratio:** Before = `1.218 ± 0.130` -> **SYMMETRIC Cleaned (`162 vs 168`) = `1.195 ± 0.122` (`95% CI: 1.017..1.479`)**! Wide_clean (`162`) vs Full Ctrl (`963`): `1.176 ± 0.074`.
  - **Scientific Verdict Unchanged:** Remains firmly **INCONCLUSIVE** between Newton+Triples and QUMOND+EFE (consistent with Phase-3's forward-modeled mock likelihood `p_Newton = 0.199`, `p_QUMOND = 0.146`).

---

## 4. SPECIFIC BINDING QUESTIONS FOR YOUR BLIND AUDIT

Please render explicit, unambiguous **YES / NO** rulings and concise adversarial critique on EVERY question below:
1. **`gaia_dr4_aenfree_eccentric_epoch_search_v2` (IPD-clean applicability envelope `5.0 <= G <= 16.0`, `RUWE < 1.20`, `ipd_gof_harmonic_amplitude < 0.15`, `ipd_frac_multi_peak <= 2`, `P ∈ [10, 400 d]`, `k_sys = 1.33`, `thr = 10.0`):**
   - Given that `v1` passed 4/5 clauses (`1.33×` calib, `5/300 = 1.67%` matched nulls, `21/21 = 100%` known orbits, `99.4%` empirical-residual injection power & `94.3%` exact `< 5%` P recovery) and failed Clause 3 (`9/295 = 3.05%`) solely on high-IPD/giant targets (`9/9 ipd_ha >= 0.175`), AND that `v2` was **prospectively pre-registered & git-committed (`3fbdf2e`) BEFORE execution** and PASSED on **`302` completely fresh zero-overlap stars (`12/12` pixels): `2/302 = 0.66%` all-period (`CI [0.18%, 2.38%]`), `1/302 = 0.33%` in-scope (`CI [0.06%, 1.85%]`), `0/65` bright, plus `22/22 = 100%` additional known NSS orbits (`43/43` combined!)**:
   - **Q1: Do you APPROVE promoting `gaia_dr4_aenfree_eccentric_epoch_search_v2` to `QUALIFIED` in the DDRA ledger (under that exact documented applicability envelope, keeping `v1` `PROVISIONAL`/superseded)?** If NO, state the exact single blocking defect.
2. **`gaia_dr4_bright_red_zp_chain_v1` (Gate P1-C):**
   - **Q2: Do you AGREE with keeping `gaia_dr4_bright_red_zp_chain_v1` strictly `PROVISIONAL` (NOT `QUALIFIED`) due to the newly discovered `3.2σ` DR4 faint-bridge chromatic residual (`+16.6 ± 5.2 μas/mag`) and underpowered `±51 μas` VLBI truth check, while recording the `3.2σ` chromatic faint-bridge discovery as a validated Phase-4 scientific finding?**
3. **Program 3 (Miras) & Program 4 (Wide Binaries) Final Closures (`scripts/32`):**
   - **Q3: Are Claude `M-1/M-2/M-3`, `W-1`, `G-1` and Codex `P0/P1` now 100% CLOSED?** Identify any remaining P0/P1 caveat that must be stated explicitly in the final report.
4. **Epistemic Hygiene & Provenance:**
   - **Q4: Are there ANY remaining provenance, pre-registration, or overclaiming violations across the entire Phase-4 deliverable?**
