# PHASE-7 NEUTRAL INDEPENDENT AUDIT DOSSIER (2026-12-07)

**Audit Protocol:** Strictly blind, independent technical review of **TWO SEPARATE, INDEPENDENTLY LOCKED** Phase-7 methods committed BEFORE execution at `2058e872ed0789f209e77d5557c97c11ca5cab83` (`0`-byte post-lock diff on all locked scripts). Each method is governed EXCLUSIVELY by its own standalone pre-registration lock file (`pre_registration/PHASE7_V4_STANDALONE_LOCK.json` and `pre_registration/PHASE7_ZPV3_STANDALONE_LOCK.json`) with ZERO cross-method coupling. Read-only sandbox evaluators should verify `git diff 2058e87`, `18/18` SHA-256 hashes in `pre_registration/MANIFEST_P7.sha256`, zero overlap with the `2,901`-star blacklist, bit-exact offline replay of `p7_v4_8th_all_trials.parquet` & `p7_v4_8th_inflated_calib_per_star.parquet` from `data/p7_v4_8th_consumed_transits.parquet`, and exact recomputation of `p7_lmc_and_blue_bridge_zp_v3.json` from `data/p7_lmc_6fields_nonwd_dr4.parquet` & `data/p7_blue_bridge_dr4_params_audited.parquet`.

---

## PART 1 — STANDALONE METHOD 1: `gaia_dr4_aenfree_eccentric_epoch_search_v4`
**Standalone Lock:** `pre_registration/PHASE7_V4_STANDALONE_LOCK.json` | **Script:** `scripts/50_p7_v4_lpvveto_8th_holdout_qualified.py` | **Commit:** `2058e87` (`0`-byte post-lock diff)

### 1.1 Exact Locked Changes from `v3` & Disjoint 8th-Holdout Design
- **Engine & thresholds unchanged:** Frozen `scripts/p3_epoch_engine.py` (`SHA256 42f12af788ed56a78df231500619519f8f5d0369846c2fbff5b80d7429b7e7e2`), `k_sys = 1.33`, `thr_dbic_ecc = 16.0`, `P_scope = [10.0, 400.0] d`, `G ∈ [8.5, 16.0]`, unified non-NULL `gaiadr4.all_source_astrometry` `ipd_ha < 0.15` & `ipd_mp <= 2`, blind non-NSS `astrometry_origin == 'all_source_astrometry'`, finite parallax, `ruwe_asa < 1.20`, `n_tr >= 30`.
- **Two pre-registered Phase-7 upgrades addressing Phase-6 auditor findings:**
  1. **Pre-registered uniform LPV veto** (recommended by Claude Opus): `phot_variable_best_class IS NULL OR phot_variable_best_class != 'LPV'`, applied identically to BOTH blind stars (`75` LPVs vetoed from candidate pool) AND V5 known NSS orbits (`0` IPD-clean NSS orbits lost).
  2. **Balanced V3 null-host stratification** (fixing OpenAI Codex's Phase-6 finding of `288 Mid / 12 Clean`): `150` distinct `mid_8p5_11` hosts + `150` distinct `clean_11_16` hosts = `300` balanced distinct 8th-holdout hosts.
- **Disjointness & Provenance:** Blacklist of all `2,901` unique prior `source_id`s across Phases 3–6 (`0` overlap asserted). Uses `36` brand-new Golden Sample shards (`pool[14:17]`, `3/pix × 12/12` base pixels), archiving `52,861` collapsed transits in `data/p7_v4_8th_consumed_transits.parquet`.

### 1.2 Exact 8th-Holdout Numerical Results (`results/p7_v4_8th_holdout_qualified.json`)

| Clause | Locked Pre-Registered Criterion (`PHASE7_V4_STANDALONE_LOCK.json`) | Observed 8th-Holdout Result | Pass |
|---|---|---|---|
| **V1 Calib** | `std(z)` (`OE, TB, SD`) at `k_sys=1.33` in `[0.60, 1.25]` for BOTH `mid_8p5_11` and `clean_11_16` | `Mid` (`N=269`, 12/12 pix): `OE=0.794, TB=0.794, SD=0.812`; `Clean` (`N=274`, 12/12 pix): `OE=0.780, TB=0.795, SD=0.749` | **TRUE** |
| **V2 Blind Trigger Rate** | Each locked stratum `N>=240`; pooled all-P & in-scope `<=2.5%` & `u95<=5.0%`; BOTH locked strata all-P & in-scope `u95<=5.0%` | **Pooled (`N=543`, 12/12 pix, `max_gap=0.317 mag`):** All-P **`7/543 = 1.29%`** (`u95=2.64%`), In-Scope **`6/543 = 1.10%`** (`u95=2.39%`). **`Mid` (`N=269`):** All-P `4/269 = 1.49%` (`u95=3.76%`), In-Scope `4/269` (`u95=3.76%`). **`Clean` (`N=274`):** All-P `3/274 = 1.09%` (`u95=3.17%`), In-Scope `2/274 = 0.73%` (`u95=2.62%`). *(Non-locked narrow diag sub-bands BOTH `u95<=5%` too: `[11.0,12.5)` `1/130 = 0.77%` `u95=4.23%`; `[12.5,16.0]` `2/144 = 1.39%` `u95=4.92%`, in-scope `1/144` `u95=3.83%`.)* | **TRUE** |
| **V3 Balanced Nulls** | `300` `1.33×` nulls across balanced `150 Mid + 150 Clean` distinct hosts: `FPR <= 2.5%` & `u95 <= 5.0%` | **`2/300 = 0.67%`** (`95% CI [0.18%, 2.40%]`), `1` Mid + `1` Clean, **`q99(dbic_ecc) = +14.46 < 16.0`** | **TRUE** |
| **V4 Empirical Injections** | `300` distinct hosts (`150 Mid + 150 Clean`): pooled `SNR>=2.5` power `>=85%` & `P_ex<5% >=90%`; per stratum `>=80%` & `>=88%` | **Pooled (`300` hosts):** **`167/169 = 98.8%`** (`[95.8%, 99.7%]`), `P_ex = 94.0%`. **`Mid`:** `77/79 = 97.5%`, `P_ex = 96.1%`. **`Clean`:** `90/90 = 100.0%`, `P_ex = 92.2%`. | **TRUE** |
| **V5 Known NSS Orbits** | In-envelope (`G 8.5–16`, `P 10–400 d`, ASA IPD-clean & non-LPV): `N>=15`, recall `>=90%`, `P_ex<5% >=85%` | **`51/51 = 100.0%`** (`[93.0%, 100%]`), **`P_ex = 50/51 = 98.0%`**; sub-RUWE (`<1.20`): `1/1` (`1/1` `<5%` P; note `N_subruwe = 1` in 8th holdout alone, `17/17` combined across holdouts 5–8) | **TRUE** |
| **Standalone Overall** | `ALL_5_CLAUSES_PASS` | **`True`** | **TRUE** |

### 1.3 Diagnostic V6 External Follow-Up of the 7 Triggered 8th-Holdout Blind Stars (0 LPVs!)
- `2 / 7` RV-supported non-LPV binary candidates: `1214378505178811264` (`HD 137556B`, `NON_VARIABLE`, `ruwe=1.097`, `rv_renormalised_gof=6.80` over 27 transits, `ΔBIC=69.1, P=42.9 d`) and `1214265599078756224` (`SOLARLIKE`, `ruwe=1.109`, `rv_err=5.75 km/s` over 38 transits, `ΔBIC=46.3, P=173.1 d`).
- `1 / 7` scan-law quarter-year alias candidate: `4662189615453643904` (`HD 268716`, `P=92.8 d`, `ΔBIC=20.2`).
- `4 / 7` unexplained candidates: `2019827225636969856` (out-of-scope `P=2000 d`, `ruwe=1.198`, `ΔBIC=117.9`, `2` neighbors `<5"`), plus `3` in-scope unexplained (`279006199447124736` `TYC 3745-903-1` with neighbor at `2.62"`, `5327647072289850368` `HD 79473`, `5593414494614101632` `TYC 7104-236-1` = `3/543 = 0.55%` in-scope unexplained).
- **Important nuance disclosed:** Removing LPVs cleanly eliminated the `[11.0, 12.5)` spike (`3/126 -> 1/130`) and kept all 7 triggered stars free of catalogued LPVs, while `4/7` triggers remain without external RV confirmation — reinforcing that `v4` is a **calibrated blind eccentric-epoch trigger** (not a verified pure companion catalog without external follow-up). Also note optional-stopping history across the lineage (`v1 -> v2 -> v2.1 -> v3[5th/6th/7th] -> v4[8th]`).

---

## PART 2 — STANDALONE METHOD 2: `gaia_dr4_bright_red_zp_chain_v3`
**Standalone Lock:** `pre_registration/PHASE7_ZPV3_STANDALONE_LOCK.json` | **Script:** `scripts/51_p7_lmc_and_blue_bridge_zp_v3.py` | **Commit:** `2058e87` (`0`-byte post-lock diff)

### 2.1 Resolution of Both Phase-6 `ZP-v2` Failures (WD-Dominance & DR4 5p/6p Bug)
1. **100% WD-Free LMC Pure-MS Faint-to-Intermediate Bridge (`N = 24,440` clean ASA stars across 6 symmetric antipodal outer-LMC rings `N/S/E/W/NE/SW` at `r ~ 3.5°` from `(80.89, -69.76)`, avoiding the crowded bar & cancelling LMC disk plane inclination tilt):**
   - At `d_LMC = 49.59 kpc` (`DM = 18.48 mag`), all `G < 19.5` stars have `M_G < +1.0` -> **0% white dwarfs** (100% luminous B/A/F MS, red clump, and RGB stars!).
   - **LMC Intermediate `G 14.0–16.5` (`N = 9,470`):** `plx_corr = +23.04 ± 0.20 μas` (`χ²/dof = 1.11`), within **`+2.88 ± 5.86 μas` (`+0.49σ`)** of Pietrzyński+2019 geometric detached-EB parallax `20.16 ± 0.22 μas` (including `5.85 μas` regional spatial covariance floor).
   - **LMC Faint Blue MS `BP-RP ∈ [0.15, 1.15]`, `G 17.5–19.5` (`N = 5,537`, `med G = 19.00`):** `plx_corr = +24.10 ± 1.50 μas` (`χ²/dof = 1.14`).
   - **100% WD-Free LMC Pure-MS Bridge (`Mid − FaintBlue`):** **`dplx_LMC_MS = -1.05 ± 1.51 μas`** (`G 18.0–19.5` sub-cut `N = 5,390`: `-1.08 ± 1.60 μas`).
   - **Direct WD-vs-Non-WD-MS Equivalence Test (8.4× sharper than Phase-6 `±29.4 μas`):**
     - All-sky Blue WB (`93%` WD, `N = 1,243`, `12/12` pix): `-4.77 ± 3.17 μas`
     - LMC Pure Blue-MS (`0%` WD, `N = 5,537`): `-1.05 ± 1.51 μas`
     - **Difference (`WD_WB − LMC_MS`):** **`-3.72 ± 3.51 μas` (`-1.06σ`, `se_diff = 3.51 <= 4.5 μas`)** (`G 18–19.5` sub: `-3.69 ± 3.55 μas`, `-1.04σ`).
   - **Disclosed nuances on LMC sample:** (a) Within `[0.15, 1.15]`, LMC faint blue stars have a local bin fluctuation in `[0.2, 0.6)` (`N=623`, `Mid − Bin = -14.02 ± 5.21 μas`) vs `[0.6, 1.0)` (`N=704`, `+3.47 ± 4.38 μas`) and `[1.0, 1.4)` (`N=9,896`, `-0.57 ± 1.03 μas`, so the `[0.15, 1.15]` aggregate is weighted toward `[0.9, 1.15]`); (b) LMC probes one sky region (`~3.5°` rings), though the differential `Mid − Faint` bridge is co-located on the sky (cancelling regional spatial covariance) and `N/S/E/W/NE/SW` antipodal pairing cancels the `~2–3 μas` LMC disk tilt.
2. **Proper Gaia DR4 `astrometric_params` & `δν_eff = pseudocolour − nu_eff_used_in_astrometry` Audit:**
   - Verified `astrometric_params == 95` (`5p + pseudocolour`) on **`2,378/2,378`** all-sky blue WBs AND **`24,440/24,440`** LMC stars — demonstrating that Gaia DR4 applies 6-parameter `code 95` universally across full-astrometry sources (no separate 5p-vs-6p population split exists as in DR3).
   - `med(δν_eff)` in `[0.15, 1.15]` is `+0.0199 μm⁻¹` (Blue WB / WD) vs `+0.0108 μm⁻¹` (LMC Blue-MS), a tiny `+0.0091 μm⁻¹` shift. LMC `plx_corr` correlates at `+5.22σ` (`+233.1 ± 44.6 μas/μm⁻¹`) with `δν_eff` (reflecting `parallax_pseudocolour_corr`), predicting `~2.1 μas` WD-vs-MS shift — physically consistent with the observed `-3.72 ± 3.51 μas`.

### 2.2 Exact Gate Outcomes & Bright-Star ZP-v3 Summary (`results/p7_lmc_and_blue_bridge_zp_v3.json`)

| Gate | Locked Criterion (`PHASE7_ZPV3_STANDALONE_LOCK.json`) | Observed Result | Pass |
|---|---|---|---|
| **Z1** | LMC faint blue MS `N>=1500` & `se<=3.0`, LMC mid `N>=1500` & `se<=2.5`, `astrometric_params` audited cleanly | Faint Blue `N=5,537` (`se=1.50`), Mid `N=9,470` (`se=0.20`), `astrometric_params={95}` on both (`2,378` & `24,440`) | **TRUE** |
| **Z2** | Direct WD-vs-MS equivalence `|diff| < 2.5σ` & `se_diff <= 4.5 μas` | `-3.72 ± 3.51 μas` (`-1.06σ`, `se_diff = 3.51 <= 4.5`) | **TRUE** |
| **Z3** | All-sky blue-bridge sky stability `<2.5σ` & LMC abs check vs Pietrzyński+19 (`20.16`) `<2.5σ` (with `5.85` floor) | Sky `|b|` diff `-0.91σ`; LMC abs `+2.88 ± 5.86 μas` (`+0.49σ`) | **TRUE** |
| **Z4** | Primary `zp_off_v3` consistent `<2.5σ` with `Stassun+2016` clean EBs (`N=45`) & `Groenewegen+2021` VLBI (`N=46`) | All-sky Primary `+13.06 ± 8.28` (`+0.75σ` vs EB `+3.58±9.61`, `-0.04σ` vs VLBI); 100% WD-free LMC-MS `+9.34 ± 7.80` (`+0.47σ` vs EB); Joint `+10.03 ± 7.77` (`H_0` sens `75.52 ± 1.58`, sensitivity figure only!) | **TRUE** |
| **Standalone Overall** | `ALL_4_GATES_PASS` | **`True`** | **TRUE** |

---

## BINDING INDEPENDENT AUDIT QUESTIONS (EVALUATE Q1 AND Q2 COMPLETELY INDEPENDENTLY!)

1. **Question 1 — Standalone Promotion Ruling for `gaia_dr4_aenfree_eccentric_epoch_search_v4`:** Under its standalone single-method lock (`PHASE7_V4_STANDALONE_LOCK.json`, `0`-byte post-lock diff, `ALL_5_CLAUSES_PASS = True`), does **`gaia_dr4_aenfree_eccentric_epoch_search_v4`** merit promotion to **`QUALIFIED` (`V4_INDEPENDENT_REPLICATED`)** in the DDRA ledger within its exact locked envelope (`G ∈ [8.5, 16.0]`, `P ∈ [10, 400] d`, unified ASA IPD `<0.15` & `<=2`, locked uniform `LPV` veto, blind `ruwe_asa < 1.20`, `k_sys = 1.33`, `thr = 16.0`)? Answer **YES** or **NO**, and specify any mandatory verbatim claim-boundary caveat.
2. **Question 2 — Standalone Promotion Ruling for `gaia_dr4_bright_red_zp_chain_v3`:** Under its standalone single-method lock (`PHASE7_ZPV3_STANDALONE_LOCK.json`, `0`-byte post-lock diff, `ALL_4_GATES_PASS = True`), does **`gaia_dr4_bright_red_zp_chain_v3`** merit promotion to **`QUALIFIED` (`V4_INDEPENDENT_REPLICATED`)** in the DDRA ledger (or remain `PROVISIONAL`)? Answer **YES** or **NO**, and specify any mandatory verbatim claim-boundary caveat (including LMC single-region scope, `[0.2, 0.6)` local bin fluctuation, `Stassun+2016` EB 3.5-MAD clip/bolometric calibration, and that `H_0` values are sensitivity figures only).
3. **Question 3 — Independent Filesystem Verification (Read-Only Sandbox Evaluators):** Verify `git diff 2058e87` (`0`-byte diff on all locked scripts), `18/18` SHA-256 hashes in `pre_registration/MANIFEST_P7.sha256`, `0` overlap with the `2,901`-star blacklist, bit-exact offline replay of `p7_v4_8th_all_trials.parquet` & `p7_v4_8th_inflated_calib_per_star.parquet` from `data/p7_v4_8th_consumed_transits.parquet`, and independent recomputation of `p7_lmc_and_blue_bridge_zp_v3.json` from `data/p7_lmc_6fields_nonwd_dr4.parquet` & `data/p7_blue_bridge_dr4_params_audited.parquet`.
