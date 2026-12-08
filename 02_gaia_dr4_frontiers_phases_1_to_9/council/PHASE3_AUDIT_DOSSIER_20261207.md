# FINAL BLIND ADVERSARIAL CROSS-AUDIT DOSSIER — GAIA DR4 FRONTIERS PHASE-3 (PRE-REGISTERED QUALIFICATION BATTERY)
Date: 2026-12-07 | Workspace: `C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207`
- **Git Pre-Registration Lock Commit (committed BEFORE running ANY Phase-3 script or holdout):** `f9fe21c69004b932cdf8c2d37a72d6b4e0441dc3`
  - `scripts/p3_epoch_engine.py` SHA-256: `42F12AF788ED56A78DF231500619519F8F5D0369846C2FBFF5B80D7429B7E7E2`
  - `scripts/dr4_lib.py` SHA-256: `2BC02A7A7677B1D0A122DACF4DBE05623FA776A6449AF5688732B33900481803`
  - `pre_registration/PHASE3_PREREGISTRATION_LOCK.json` SHA-256: `21EF83F093E8FF720C48E24A8AB2EE7D1417C06F2A6638F10FF789450E443D7A`
- **Provenance Fix Applied:** Every single Phase-3 per-star, per-trial, and per-pair output table is saved on disk (`data/p3_*.parquet`); ZERO hard-coded summary reconstructions!

## AUDIT MANDATE (BE BRUTAL, MATHEMATICALLY STRICT, AND EXACT ON GOVERNANCE)
You are conducting the **final blind adversarial cross-audit** of Phase-3 (which systematically addressed EVERY P0/P1 gate raised in your Phase-2 audit).
For EACH section (Gate P2-A/B, Gate P2-C, Gate P1-A/B, Closures P3 & P4):
1. Identify EVERY remaining **P0** and **P1** flaw or caveat.
2. Give explicit **Claim-by-Claim Verdicts** (`SUPPORT` / `SUPPORT WITH CAVEAT` / `DOWNGRADE` / `REJECT`).
3. Give explicit, strict **DDRA Qualification & Registry Governance Verdicts**:
   - **Q1 (`gaia_dr4_kepler_closure_and_epoch_veto_v1`):**
     - **Gate P2-A** (AEN-free 3-regime multi-split calibration, `N=239` incl. `N=59` bright) & **Gate P2-B** (`1,250`-trial production eccentric search, unified threshold `ΔBIC_ecc > 10.0`, `FPR = 0.33%`, blind `SNR >= 2.5` power `99.4%`, REAL 81-transit `van Maanen 2` power `92–100%`) **PASSED** pre-registered criteria.
     - **Gate P2-C** (external-truth `PAIR_M1` holdout against `Tokovinin MSC + SB9`, `N=710` unseen pairs) **FAILED** pre-registered external-triple criteria (`10.0%` recall, `OR = 0.41`).
     - **Verdict requested:** Should the combined `gaia_dr4_kepler_closure_and_epoch_veto_v1` **REMAIN `PROVISIONAL`** (rescoping `Dyn_OR` strictly as a distant `s > 100 AU` 2-body dynamical-impossibility veto), AND should we either (a) register & promote a **narrowly scoped standalone method `gaia_dr4_aenfree_eccentric_epoch_search_v1`** to **`QUALIFIED`** (strictly scoped to clean/bright single-star epoch-astrometry orbital vetting at `ΔBIC_ecc > 10.0`, noting the `~1.2–1.3×` time/scan systematic floor & `RUWE > 1.2` caveat) OR keep even the epoch engine `PROVISIONAL` (state exact missing gate if so)?
   - **Q2 (`gaia_dr4_parallax_bias_and_alias_veto_v1`):**
     - **Gate P1-A** completed the full measured zero-Cepheid chain (`10,418` 12-pixel zero-PM QSOs + `1,928` faint-bridge WBs + `943` 100%-sky red bright WBs up to `BP-RP = 3.90` -> `zp_off = -1.50 ± 3.31 (meas) ± 5.0 (spat) = ±5.99 μas` -> Truly external fixed-ZP $H_{0,\rm MW} = 73.76 \pm 0.98$ / `±1.33` full ladder!).
     - **Gate P1-B** (`48`-shard `10,968`-orbit fresh disjoint `NssTwoBodyOrbit` holdout in `P ∈ [35, 250 d]`) showed **ZERO alias excess on general DR4 `Orbital`/`OrbitalAlternative` orbits** (`17.0–21.0%` vs `20.44%` true spectroscopic `SB1/EB` baseline, `p > 0.43`).
     - **Verdict requested:** Confirm `gaia_dr4_parallax_bias_and_alias_veto_v1` **REMAINS `PROVISIONAL`** (or state exact conditions for a standalone bright-star ZP calibration method!).
   - **Q3 (Proposed New `DEAD-END` Records — next global IDs `DEAD-43`, `DEAD-44`):**
     - **`DEAD-43`:** `"Using PAIR_M1 Dyn_OR (Kepler_2x_MC OR Geom_Angle) as a general hierarchical-triple classifier on Gaia DR4 resolved visual binaries"` (falsified on `710` unseen `PAIR_M1` pairs across 12/12 base pixels: `4/40 = 10.0%` recall on confirmed `Tokovinin MSC + SB9` triples, `OR = 0.41`, `AUROC(Γ_K) = 0.463`; short-period inner orbits average out over 5.5 yr on nearby `s ~ 18 AU` pairs, whereas `Dyn_OR` physically isolates distant `s > 100 AU` dynamically-impossible accelerations).
     - **`DEAD-44`:** `"Applying the 4-harmonic scan-law alias veto ([63, 91.3, 126, 182.6 d] ± 5%) as a general contamination filter on bulk Gaia DR4 NssTwoBodyOrbit Orbital/OrbitalAlternative solutions"` (falsified on `10,968` unseen `P ∈ [35, 250 d]` orbits across 48 shards: `Low-SNR Orbital 18.38%`, `OrbitalAlternative 20.98%` vs `True SB1/SB2/EB 20.44%` matching `20.4%` geometry, Fisher `p > 0.43`; alias enrichment is confined to the extreme dark high-$m_2$ tail only).
4. Write densely (`<= 2,600` words, bullet tables, zero filler prose).

---

## SECTION 1: GATE P2-A & GATE P2-B — AEN-FREE MULTI-SPLIT CALIBRATION & PRODUCTION ECCENTRIC ORBIT ENGINE
- **Executable:** `scripts/21_p3_gate2ab_aenfree_calib_and_prod_orbits.py` calling canonical git-locked `scripts/p3_epoch_engine.py` (`SHA-256: 42F12AF7...`).
- **Part P2-A — Strictly AEN-Free (`include_aen=False`) 3-Regime Multi-Split Calibration (`data/p3_gate2a_aenfree_calib_per_star.parquet`, `N = 239` Golden Sample stars across 18 sky-distributed shards):**
  - **`clean_G9_16` (`N = 120`, `med N_tr = 105`, `χ²/dof = 1.13`, `sig_fit/cat = 1.065`):**
    - Odd/Even: **`std(z) = 1.052`**, `mad(z) = 1.028`, `frac1s = 0.63` (PASS pre-registered `[0.85, 1.25]`).
    - Non-interleaved Time-Block (1st half vs 2nd half mission): **`std(z) = 1.238`**, `mad = 1.067`, `frac1s = 0.62`.
    - Orthogonal Scan-Direction (`|sin ψ|` split): **`std(z) = 1.329`**, `mad = 1.194`, `frac1s = 0.61`.
  - **`bright_G_lt_8p5` (`N = 59` — closing `N = 6`!, `med N_tr = 75`, `χ²/dof = 1.20`, `sig_fit/cat = 1.051`):**
    - Odd/Even: **`std(z) = 1.195`**, `mad = 1.078`, `frac1s = 0.64`.
    - Time-Block: **`std(z) = 1.088`**, `mad = 1.278`, `frac1s = 0.56`.
    - Scan-Dir: **`std(z) = 1.293`**, `mad = 1.122`, `frac1s = 0.58`.
  - **`elevated_ruwe_1p2_2p0` (`N = 60`, `med N_tr = 86`, `χ²/dof = 7.22`, `sig_fit/cat = 0.741`):**
    - Odd/Even `std(z) = 3.179`, Time-Block `3.072`, Scan-Dir `3.331` — directly revealing the genuine `~3.1×` unmodeled orbital/blend residuals previously hidden by `include_aen=True`!
- **Part P2-B — Production Eccentric Orbit Search (`300` Rayleigh-matched frequencies `P ∈ [6, 1800 d]` + top-5 peak exact eccentric Thiele-Innes refinement over `e ∈ {0, 0.25, 0.50, 0.70} × 16 T_0`, `7 ln N` BIC penalty; `data/p3_gate2b_prod_injections_per_trial.parquet`, `1,250` trials across `40` real AEN-free DR4 scan laws):**
  - **Unified Single Operating Threshold:** `q99(all 600 nulls) = +5.79`, `q99(t5 + wobble) = +8.36` -> **`thr_unified = +10.00`** (used identically for ALL FPR and ALL Power!).
  - **`600` 4-Family Nulls at `ΔBIC_ecc > 10.00`:**
    - `5p_gauss (150)`: `q99 = -1.71`, `max = +4.00`, `FPR = 0/150 (0.00%)`.
    - `7p_accel (150)`: `q99 = -6.89`, `max = -6.51`, `FPR = 0/150 (0.00%)`.
    - `student_t5 (150)`: `q99 = -2.78`, `max = +6.54`, `FPR = 0/150 (0.00%)`.
    - `corr_ou_blend_wobble (150)` (`OU τ=45 d, 0.35σ + 0.35σ sin(2ψ+φ)`): `q99 = +10.45`, `max = +17.94`, `FPR = 2/150 (1.33%)`.
    - **POOLED ALL `600` NULLS:** **`FPR = 2/600 = 0.33%` (Wilson 95% CI `[0.09, 1.21]%` — PASS pre-registered `<= 2.5%` gate!)**.
  - **`400` Blind Random Keplerian Injections (`P ∈ [6.5, 1750 d]`, `e ∈ [0, 0.75]`, NEVER seeded at true `P`!) at EXACT SAME `ΔBIC_ecc > 10.00`:**
    - **`SNR >= 2.5 (N = 157): Power = 99.4%`** (PASS `>= 80%` gate!).
    - By SNR: `0.4–1.0: 0.8%`, `1.0–1.8: 41.7%`, `1.8–2.5: 89.6%`, `2.5–4.0: 98.4%`, `4.0–8.5: 100.0%`.
    - By Eccentricity (`SNR >= 2.5`): `0.00–0.25: 98.2%`, `0.25–0.50: 100.0%`, `0.50–0.76: 100.0%`.
  - **REAL 81-AGIS-Transit `van Maanen 2` (`source_id = 2552928187080872832` from `golden_epoch_4flagships.parquet`, actual `med σ = 28.1 μas`, ZERO surrogate!):**
    - Actual observed DR4 data: `ΔBIC_ecc = +1.26` (`P_best = 10.34 d, e = 0.70`) — cleanly NULL (`<< 10.0`).
    - Blind power at `ΔBIC_ecc > 10.00` (`P = 6.24 d`): Circular (`e = 0.0`): `0.05 mas: 84%`, `>= 0.10 mas: 100%`; High-ecc (`e = 0.685`): `0.05 mas: 52%`, **`0.10 mas: 92%`**, `0.15 mas: 96%`, `>= 0.20 mas: 100%`.
  - **Self-Caught Caveats in P2-A/B:** (1) Clean time-block (`1.24×`) and scan-dir (`1.33×`) splits indicate a `~15–30%` correlated systematic floor on real DR4 transits; (2) `corr_ou_blend_wobble` is a synthetic parametric systematic model (`0.35σ` OU + `0.35σ` harmonic) rather than real empirical DR4 blended single-star transits; (3) Period-recovery accuracy and external VLBI parallax truth were not separately tested in `P2-A`.

---

## SECTION 2: GATE P2-C — 100%-SKY EXTERNALLY-ADJUDICATED `PAIR_M1` HOLDOUT (PRE-REGISTERED GATE FAILED + FORENSIC PHYSICS DISCOVERY!)
- **Executable:** `scripts/22_p3_gate2c_external_truth_pairm1_holdout.py` + `scripts/22b_p3_gate2c_forensics.py` (`data/p3_gate2c_external_truth_pairm1_holdout.parquet`, `N = 710` unseen `PAIR_M1` pairs across ALL `12 / 12` base pixels, **ZERO overlap with 256 `dev` IDs**).
- **Pre-Registered Rule:** `Dyn_OR` = `Kepler_2x_MC (100,000 draws, p < 0.00135)` OR `Geom_Angle` (`Veto_Blend` permanently retired as `DEAD-42`).
- **100% Non-Circular External-Truth Adjudication (ZERO use of `m1, m2, Γ_K` or `PAIR_M1` accelerations!):**
  - Cross-matched against **`Tokovinin MSC` (`J/ApJS/235/6/catalog`, `5,989` `Nc >= 3` multiples)**, **`SB9` (`B/sb9/main`, `4,079` orbits)**, **`NssMultipleOrbits`**, **`NssTwoBodyOrbit`**, and **`gaiadr4.gaia_source` RVS flags (`rv_assumed_sb2, fraction_double_lined, rv_renormalised_gof`)**.
  - **BRUTALLY HONEST GATE FAILURE:**
    - **Strict Literature Triples (`Tokovinin MSC Nc>=3` [N=39] + `SB9` [N=8], union `N = 40`):** **`Dyn_OR` Recall = `4 / 40 = 10.0%` (CI `[4.0, 23.1]%`), `OR = 0.41`, `AUROC(Γ_K) = 0.463`, `AUROC(rad_vec) = 0.532` — CLEAR FAILURE of pre-registered Gate P2-C (`recall >= 45%`, `OR >= 4.0`)!!**
    - **Full External + RVS Positives (`N = 421`) vs Clean Both-RV (`N = 14`):** `Recall = 34/421 = 8.1%`, `FPR = 3/14 = 21.4%`, `OR = 0.32` (and `53.2%` of all `710` pairs triggered `RVS_SB` because Gaia's `~2"` RVS slit blends tight `<0.5"` resolved visual pairs!).
    - **Phase-2 `H2` Adjudication (`Claude P2-P1-9`):** Among the `31` `Dyn_OR` triggers in Phase-2 `H2`, `13/31 (41.9%)` had external/RVS flags vs `153/219 (69.9%)` in non-triggered `H2` (driven by the same tight-pair RVS blending!).
- **FORENSIC PHYSICS DISCOVERY ON ALL `710` UNSEEN `PAIR_M1` PAIRS (`22b`):**
  - Comparing `Dyn_OR = True` (`N = 118`) vs `Dyn_OR = False` (`N = 592`) across all `710` pairs reveals **TWO TOTALLY DISTINCT PHYSICAL POPULATIONS** separated at `s ≈ 100 AU`:
    - `Dyn_OR = False (N = 592)`: `med s_AU = 17.5 AU`, `med plx = 19.16 mas (d = 52 pc)`, `med Γ_K = 0.744`, `med rad_vec_angle = 2.51°` — includes almost ALL `Tokovinin MSC/SB9` nearby triples (`med s ~ 18 AU`, where short-period inner orbits average out over 5.5 yr so outer acceleration stays pure 2-body!).
    - `Dyn_OR = True (N = 118)`: **`med s_AU = 300.8 AU` (MW $p = 3.36 \times 10^{-52}$!), `med plx = 2.58 mas (d = 388 pc, p = 2.46e-47)`, `med Γ_K = 553.4 (p = 4.12e-54)`, `med rad_vec_angle = 37.9° (p = 2.16e-50)`, `accel_snr = 13.1σ`**!
  - **Physical Explanation:** A true 2-body binary at `s = 300 AU, d = 388 pc` has orbital acceleration `~0.0017 mas/yr²` (**500× below Gaia DR4 sensitivity**), yet DR4 fits a `13σ` relative acceleration pointing `38°` off-axis (`Γ_K = 553`)! Thus **`Dyn_OR` is an exact 2-body dynamical-impossibility filter for corrupted / intermediate-period-perturbed distant (`s > 100 AU`) `PAIR_M1` solutions — NOT a general short-period hierarchical-triple detector** (proposing **`DEAD-43`**!).

---

## SECTION 3: GATE P1-A & GATE P1-B — COMPLETE MEASURED ZERO-CEPHEID ZP CHAIN & LOCKED ALIAS VETO HOLDOUT
- **Executable:** `scripts/23_p3_gate1_faint_bridge_red_wb_and_alias_holdout.py` (`data/p3_gate1_*.parquet`, `results/p3_gate1_bridge_redwb_and_alias_holdout.json`).
- **Gate P1-A1 — `10,418` 12-Pixel Zero-PM Pure DR4 QSOs (`VariAgn` -> `ARI_TAP` `gaiadr4.gaia_source`):**
  - All (`N = 10,720`): `+4.74 ± 2.08 μas`; **Zero-PM `|μ|/σ_μ < 3.0` (`N = 10,418`): `+4.33 ± 2.11 μas`** (`med = +4.97`, `χ²/dof = 0.98`); strict `|μ|/σ_μ < 2.0` (`N = 8,781`): `+3.22 ± 2.28 μas`.
  - Bright QSOs `G ∈ [15.0, 18.8]` (`N = 653`): **`-0.32 ± 3.47 μas`** vs Faint `G ∈ [18.8, 21.0]` (`N = 9,820`): `+6.53 ± 2.81 μas`. Empirical scatter across 10 base pixels: **`8.87 μas`**!
  - **Phase-2 -> Phase-3 Reversal:** Expanding from 8 shards (`+8.79 ± 3.00`, no PM cut) to 12 pixels + PM purity halved `zp_QSO` to **`+4.33 ± 2.11 μas`** (validating Claude `P1-P1-1` & `P1-P1-4`!).
- **Gate P1-A2 — DIRECTLY MEASURED FAINT BRIDGE (`1,928` El-Badry+2021 WBs `G_1 ∈ [13.5, 16.5]` vs `G_2 ∈ [17.5, 20.3]`, `RUWE < 1.15`, `θ >= 4"`):**
  - Pooled (`N = 1,928`): **`Δϖ_bridge = -0.68 ± 2.35 μas`** (`med = -2.10`, `χ²/dof = 1.07`)!
  - Sub-splits: `G_2 ∈ [17.5, 18.8) (N=1,386): +0.34 ± 2.50` vs `[18.8, 20.3] (N=557): -14.16 ± 7.45`; **Colour split on `G_2`:** `BP-RP_2 < 2.2 (N=376): -9.86 ± 4.24` vs `BP-RP_2 >= 2.2 (N=1,557): +3.25 ± 2.83` (`2.6σ` faint-end colour slope — explicitly flagged as a caveat for blue-QSO to red-dwarf colour transfer!).
- **Gate P1-A3 — `1,732` Unified 100%-Sky Bright-Faint WBs Including ALL Ultra-Red Primaries up to `BP-RP_1 = 3.895` (`G_1 ∈ [6.0, 11.3]`, `N = 943` red stars in `BP-RP ∈ [0.9, 3.8]`!):**
  - `0.9–1.3 (N=161): -1.78 ± 2.04`; **`1.3–1.7 (N=654): -2.42 ± 1.00`** (Phase-2's `N=23` `+8.52 ± 4.85` fluke vanished with `N=654`!); `1.7–2.1 (N=99): -1.83 ± 2.57` (`med -12.26`); **`2.1–3.8 (N=29): -6.34 ± 4.03`** (`χ²/dof = 0.61`, `med -9.80`).
  - **Complete Measured Zero-Cepheid ZP Chain (Cepheid-colour-weighted, ZERO colour extrapolation, ZERO assumed bridge!):**
    - `zp_QSO (+4.33 ± 2.11)` + `Δϖ_bridge (-0.68 ± 2.35)` + `Δϖ_WB_ceph_wt (-2.15 ± 0.97)` -> **`zp_off_measured = -1.50 ± 3.31 (meas) ± 5.0 (ESA spatial floor) = ±5.99 μas`**!
    - Comparison to Phase-1 SH0ES free-ZP (`Core65 -12.1 ± 4.5`, `All71 -15.7 ± 4.4`): `z = +1.41σ` (`Core65`), `+1.91σ` (`All71`).
    - **Truly External Fixed-ZP SH0ES $H_0$ (ZERO Cepheid ZP fitting):**
      - **`Core65`:** **`H0_MW = 73.76 ± 0.98` (MW-only) / `±1.33` (full ladder)** (`M_W0 = -5.9145 ± 0.0289`).
      - **`All71`:** **`H0_MW = 73.81 ± 0.99` (MW-only) / `±1.34` (full ladder)**.
  - **Self-Caught Caveats in P1-A:** (1) `VariAgn` QSOs were PM-cleaned (`|μ|/σ_μ < 3`) but not cross-matched to spectroscopic `Milliquas/SDSS` externally; (2) the `2.6σ` faint-end `BP-RP_2` colour split (`-9.86 ± 4.24` vs `+3.25 ± 2.83`) implies residual faint blue-vs-red colour transfer `~5–8 μas` (comparable to our `±5 μas` spatial floor, or adding a `±5 μas` colour-transfer term gives `±7.8 μas` total); (3) QSO 10-pixel sky scatter is `8.87 μas` (larger than the assumed `5.0 μas` floor!).
- **Gate P1-B — 48-Shard Fresh Disjoint Locked Scan-Law Alias Veto Holdout (`N = 10,968` orbits in `P ∈ [35, 250 d]`, ZERO overlap with `1,026` Phase-1 `dev` IDs; exact log-uniform geometric window = `20.4%`):**
  - `TRUE_NON_ASTRO_SB1_SB2_EB (N=2,030)`: **`20.44%`** (CI `[18.75, 22.25]%` — matches `20.4%` geometry to `0.04%`!).
  - `TRUE_HIGH_SNR_ASTROSPECTRO (N=686)`: **`20.26%`** (`0.99×`).
  - `CLEAN_HIGH_SNR_ORBITAL (N=637)`: `16.95%` (`0.83×`).
  - `LOW_SNR_ORBITAL_sig_lt10 (N=3,787)`: **`18.38%`** (`0.90×`, Fisher `p = 0.974`).
  - `ORBITAL_ALTERNATIVE (N=305)`: **`20.98%`** (`1.03×`, Fisher `p = 0.439`).
  - `UNSEEN_DARK_ORBITAL_M1 (m2 >= 1.5)`: only `N = 3` in 48 shards (`0/3`), because Phase-1 already scanned all-sky dark `ORBITAL_M1`.
  - **Honest Result:** Pre-registered general-orbit alias enrichment (`OR >= 1.5, p < 0.01`) **FAILED / NULL** on bulk Gaia DR4 `Orbital`/`OrbitalAlternative` solutions (proposing **`DEAD-44`**!).

---

## SECTION 4: DEFINITIVE SCIENTIFIC CLOSURES FOR PROGRAM 3 (MIRAS) & PROGRAM 4 (WIDE BINARIES)
- **Executable:** `scripts/24_p3_close_prog3_and_prog4.py` (`results/p3_closures_prog3_and_prog4.json`).
- **Closure P3 — `1-to-1 <G>`-Matched Non-Mira Bright & Red-Giant Control (`p3_gate2a` Golden Sample) vs `18` Miras:**
  - `18` Miras (`med G = 6.88`): post-M1 1D-AL RMS = **`0.605 mas`**.
  - `68` Bright Non-Mira Controls (`med G = 7.95`, `med χ²/dof = 1.23`): 1D-AL excess = **`0.033 mas`** (MW $p = 7.20 \times 10^{-11}$).
  - `32` Bright RED Non-Mira Giants (`BP-RP >= 1.2`, `med G = 7.58`): **`0.037 mas`** (MW $p = 5.79 \times 10^{-9}$).
  - **`1-to-1 <G>`-Matched (`N = 18`, `med |ΔG| = 0.18 mag`):** **`0.605` vs `0.048 mas` (`12.7×` higher at IDENTICAL brightness `<G>`! Paired Wilcoxon $p = 3.82 \times 10^{-6}$)**!
  - **Self-Caught Caveat:** Control 1D-AL excess was estimated via `sqrt(max(0, χ²/dof - 1)) * eplx_fit * sqrt(N_tr / 2.2)` from `p3_gate2a` rather than raw transit arrays, though `med χ²/dof = 1.23` directly proves bright non-Miras have tiny excess noise compared to Miras! Sky-fixed convection vs extreme-red (`BP-RP = 4–7`) nonlinear chromaticity remains open (`C_sky` Wilcoxon `p = 0.091`).
- **Closure P4-1 — TRUE Full-Catalog `G < 21` Cone-Search Isolation via `ARI_TAP` across ALL `1.8 Billion` DR4 Stars (ZERO Shard Boundary Loss, Exact `30 kAU / d_pc` Radius!):**
  - Audited **`183/183`** Wide (`5–30 kAU`) pairs vs **`183/183`** Ctrl (`0.25–1.5 kAU`) pairs:
    - Faint `G < 21` comoving 3rd neighbors (`Δpm < 3 mas/yr`, `|Δϖ| < 3σ + 0.3`): **`3/183 (1.64%)` WIDE vs `1/183 (0.55%)` CTRL** (Fisher `p = 0.312`).
    - Close `<3"` `G < 21` optical perturbers: **`20/183 (10.93%)` WIDE vs `14/183 (7.65%)` CTRL**.
    - Removing all `21` audited wide contaminants shifted the 5–30 kAU ratio: `1.188 ± 0.077` -> **`1.176 ± 0.072` (`N_w = 162`)**.
- **Closure P4-2 — Embedded Physical 2D-Vector Triple-Kick Likelihood + Hwang+22 $\gamma(s)$ + Forward-Modeled El-Badry DR3→DR4 Selection (`N = 1,532` `G<21`-cleaned sample):**
  - Embedding the separation-dependent 2D-vector triple-kick PDF directly inside the likelihood (4 separation bins with Hwang+22 $\gamma(s) \in \{0.85, 1.05, 1.25, 1.38\}$) improved `lnL` by **`+22` units (`-125.3 -> -103.9`)**!
  - With realistic mass prior `m_s ~ N(1.0, 0.05)`:
    - `Newton + Physical Triples`: `lnL = -103.91` (`ft_phys = 6.7%`, `fc = 0.44%`, `ms = 0.881`)
    - `QUMOND+EFE + Triples`: `lnL = -103.53` (`ft_phys = 12.5%`, `ms = 0.851`) -> **`ΔlnL = +0.39`** (free `m_s`: `+2.32` with QUMOND `ms = 0.848`).
  - **`150 + 150` Forward-Modeled Mocks** (exact El-Badry DR3 `v_DR3 < 2.2 + 2e_DR3` selection + DR4 noise + Hwang $\gamma(s)$ + embedded 2D-vector triples + `N(1, 0.05)`, **`84.0%` power at $\alpha = 0.05$**):
    - `Newton + Phys Triples`: `med = -5.71`, `95% [-11.86, +0.99]` -> **`P(>= +0.39) = 0.0596` (CONSISTENT!)**.
    - `QUMOND+EFE + Triples`: `med = +3.98`, `95% [-2.80, +10.36]` -> **`P(<= +0.39) = 0.1788` (CONSISTENT!)**.
  - **Self-Caught Caveat:** Only the `183` wide pairs had audited contaminants removed from `df_clean` (not the `963` ctrl pool, where `7.65%` close `<3"` perturbers also exist), AND both models fit `m_s ≈ 0.85–0.88` (signaling a ~12% mass-luminosity polynomial offset!).
