# Independent Blind Qualification Review — `gaia_dr4_aenfree_eccentric_epoch_search_v3`

This dossier presents the complete, unmodified pre-registered validation record for `gaia_dr4_aenfree_eccentric_epoch_search_v3` (and its preceding failed iteration `v2.1`) in repository `C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207`.

Reviewers operate independently; no other review output exists in the repository during evaluation. Please verify hashes, git diffs, and archived transit/trial tables where filesystem access is available, and issue binding **YES / NO** rulings on the qualification questions in Section 5.

---

## 1. Version History & Git Pre-Registration Trail

| Version | Pre-Execution Lock Commit | Post-Lock Diff on Locked Script | Outcome | Key Empirical Finding |
|---|---|---|---|---|
| `v1` (`scripts/30`) | `8a0d1aa` | 0 bytes | FAIL (Clause 3) | Real-star trigger rate without IPD cut: `9/295 = 3.05%` (95% CI `[1.61, 5.70]%`); all 9 triggers had `ipd_gof_harmonic_amplitude >= 0.175`. |
| `v2` (`scripts/30b`) | `3fbdf2e` | 0 bytes | PROVISIONAL | Prospective IPD-clean trigger rate `2/302 = 0.66%` (`1/302 = 0.33%` in-scope), but `0/22` NSS orbits passed `gaia_source` IPD cut due to `NULL` values; `G in (8.5, 11.0)` unpopulated. |
| `v2.1` (`scripts/38`) | `97b8589` | 0 bytes | FAIL (V2 & V3) | Unified non-NULL `gaiadr4.all_source_astrometry` IPD cut, continuous `G in [5.0, 16.0]`, `thr = 10.0`. Passed V1 (calib), V4 (`280/282 = 99.3%` in-envelope injections across 366 hosts), V5 (`54/54 = 100%` in-envelope IPD-clean NSS orbits; `4/4` sub-RUWE). Failed V2 (`10/372 = 2.69%`, driven by `5/72 = 6.94%` in bright gated `G < 8.5`) and V3 (`8/300 = 2.67%`, `q99 = +12.52` at `thr = 10.0`). |
| **`v3` (`scripts/39`)** | **`5a4696d`** | **0 bytes** | **5 / 5 Clauses Met** | Scoped to `G in [8.5, 16.0]` (excluding bright gated `G < 8.5`), threshold raised to `thr = 16.0` at locked `k_sys = 1.33`, tested on a 5th disjoint zero-overlap holdout (`N = 418` non-NSS + `66` NSS, 24 new shards, 12/12 base pixels). |

Provenance note: Scripts, lock JSONs, result JSONs, and `pre_registration/MANIFEST_P5_V3.sha256` (18 files) are committed in git. The 8 binary `.parquet` files (`data/p5_v21_*.parquet`, `data/p5_v3_*.parquet`, including the archived collapsed transit inputs `data/p5_v3_consumed_transits.parquet` containing all 38,473 transits for all 484 `v3` stars) and `figures/fig_p5_1_v3_full_qualification.png` are locally untracked by git and hash-bound in `pre_registration/MANIFEST_P5_V3.sha256`. Commit timestamps are local git commits without external timestamp authority.

---

## 2. Locked `v3` Specification (`pre_registration/PHASE5_V3_PREREGISTRATION_LOCK.json`, commit `5a4696d`)

- **Core engine:** `scripts/p3_epoch_engine.py` (`SHA-256: 42f12af788ed56a78df231500619519f8f5d0369846c2fbff5b80d7429b7e7e2`): strictly AEN-free transit collapse (`include_aen = False`, `only_agis = True`), 7p baseline QR orthogonalization, 300 Rayleigh-matched linear frequencies (`P in [6, 1800]` d), top-5 peak exact Thiele-Innes eccentric refinement (`e in {0, 0.25, 0.50, 0.70} x 16` phases), `7 ln(N)` BIC penalty.
- **Locked operating constants:** `k_sys = 1.33`, `thr_dbic_ecc = 16.0`, operational period scope `P in [10.0, 400.0]` d.
- **Unified non-NULL selection table (`gaiadr4.all_source_astrometry`):**
  - `8.5 <= phot_g_mean_mag <= 16.0` (bright `G < 8.5` explicitly excluded from scope).
  - `ipd_gof_harmonic_amplitude IS NOT NULL AND < 0.15`.
  - `ipd_frac_multi_peak IS NOT NULL AND <= 2`.
  - For blind single-star candidate searches: `astrometry_origin == 'all_source_astrometry'`, not present in `gaiadr4` NSS tables (`nss_two_body_orbit`, `nss_acceleration_astro`, `nss_multiple_orbits`), and `all_source_astrometry.ruwe < 1.20`.
- **Sample disjointness:** Blacklists all 1,315 unique `source_id`s from Phase-3, `v1`, `v2`, and `v2.1` (`assert len(need_sids & blacklist) == 0`). Uses 24 Golden Sample shards (indices `[7:9]` of the `>= 100 MB` sorted pool per base pixel, disjoint from `[:2]`, `[2:4]`, and `[4:7]`).

---

## 3. Observed `v3` Results (`results/p5_v3_final_qualified_holdout.json`)

| Clause | Pre-Registered Numerical Acceptance Bound (`5a4696d`) | Observed `v3` Measurement | Pre-Registered Check |
|---|---|---|---|
| **V1: Inflated `1.33x` Split-Half Calibration** | `std(z)` (`OE`, `TB`, `SD`) in `[0.60, 1.25]` for both strata | `Mid [8.5, 11.0)` (`N=202`, 12/12 pix, `G 8.52–11.00`): `OE=0.912, TB=0.786, SD=0.901`<br>`Clean [11.0, 16.0]` (`N=216`, 12/12 pix, `G 11.64–15.98`): `OE=0.763, TB=0.678, SD=0.831` | Met |
| **V2: Prospective Non-NSS Candidate Trigger Rate (`N=418`, 12/12 pix)** | Pooled all-period & in-scope `<= 2.5%` and upper-95% Wilson CI `<= 5.0%`; each stratum upper-95% CI `<= 5.0%` | **Pooled:** `1/418 = 0.24%` (95% CI `[0.04, 1.34]%`) both all-period and in-scope<br>**Mid `[8.5, 11.0)`:** `1/202 = 0.50%` (95% CI `[0.09, 2.75]%`)<br>**Clean `[11.0, 16.0]`:** `0/216 = 0.00%` (95% CI `[0.00, 1.75]%`) | Met |
| **V3: Systematics-Matched `1.33x` Nulls (`300` distinct hosts)** | FPR `<= 2.5%` and upper-95% Wilson CI `<= 5.0%` | `4/300 = 1.33%` (95% CI `[0.52, 3.38]%`, `q99 = +16.12`) across 300 distinct `v3` host scan laws | Met |
| **V4: In-Envelope Empirical-Residual Kepler Injections (`300` distinct `v3` hosts)** | Pooled `SNR_eff >= 2.5`: power `>= 85%`, exact `< 5%` P recovery `>= 90%`; each stratum: power `>= 80%`, exact `< 5%` P recovery `>= 88%` | **Mid (`150` distinct hosts):** `83/86 = 96.5%` (95% CI `[90.2, 98.8]%`), exact `< 5%` P = `92.8%`<br>**Clean (`150` distinct hosts):** `80/81 = 98.8%` (95% CI `[93.3, 99.8]%`), exact `< 5%` P = `90.0%`<br>**Pooled (`300` distinct hosts):** `163/167 = 97.6%` (95% CI `[94.0, 99.1]%`), exact `< 5%` P = `91.4%` | Met |
| **V5: In-Envelope Real Known NSS Orbits (`all_source_astrometry` IPD-clean, `G in [8.5, 16.0]`, `P in [10, 400]` d)** | `N >= 15`, recall `>= 90%`, exact `< 5%` P recovery `>= 85%` | **IPD-clean NSS:** `41/41 = 100.0%` (95% CI `[91.4, 100.0]%`), exact `< 5%` P = `39/41 = 95.1%`<br>**Subset also having `ruwe_asa < 1.20`:** `5/5 = 100.0%` | Met |

Single triggered candidate in V2: `source_id = 5941365600765264128` (`mid_8p5_11`, `G = 10.13`, `ruwe_asa = 1.046`, `ipd_ha_asa = 0.138`, `ipd_mp_asa = 0`, `n_tr = 84`, `dbic_circ = +124.63`, `dbic_ecc = +132.62`, `P_ecc_best = 360.0` d, `e_ecc_best = 0.25`). Treated as an unconfirmed candidate trigger (counted in the trigger rate).

---

## 4. Known Limitations & Disclosures

1. **Magnitude sub-gap inside `clean_11_16`:** In the 24 sampled Golden Sample shards, `mid_8p5_11` spans `G 8.52–11.00` and `clean_11_16` spans `G 11.64–15.98`, leaving a `0.64 mag` unpopulated interval (`G 11.00–11.64`) due to taking the first 45 unique IDs per shard in `[10.98, 16.02]`.
2. **Bright stars excluded:** `G < 8.5` is explicitly outside `v3` scope following the `v2.1` empirical finding (`5/72 = 6.94%` trigger rate at `thr = 10.0`).
3. **Candidate trigger rate vs. single-star FPR:** Non-NSS Gaia DR4 sources may contain undiscovered companions; V2 bounds the observed candidate trigger rate on non-NSS stars rather than verified single-star ground truth.
4. **Known NSS orbit selection bias:** The 41 IPD-clean NSS orbits in V5 have `significance > 15` (pre-selected by DR4 NSS; 36/41 have `ruwe_asa >= 1.20` and 5/41 have `ruwe_asa < 1.20`), so threshold-level sensitivity inside `ruwe_asa < 1.20` relies primarily on the 300 in-envelope empirical-residual injections in V4 (`163/167 = 97.6%` at `SNR_eff >= 2.5`) supplemented by the 5/5 sub-RUWE NSS orbits.
5. **Conservative `k_sys = 1.33` inflation on clean faint stars:** On IPD-clean `11.6–16.0` stars, split-half `std(z)` is `0.678–0.831` (within `[0.60, 1.25]`), indicating conservative error inflation rather than under-dispersion.
6. **Offline verification instructions (if filesystem access is available):**
   - Verify hashes: check `pre_registration/MANIFEST_P5_V3.sha256`.
   - Verify pre-registration lock: `git diff 5a4696d HEAD -- scripts/39_p5_v3_final_qualified_holdout.py pre_registration/PHASE5_V3_PREREGISTRATION_LOCK.json`.
   - Verify offline replay: load `data/p5_v3_consumed_transits.parquet` and run `p3_epoch_engine.production_eccentric_orbit_search` on selected `source_id`s (including `5941365600765264128` and any of the 5 sub-RUWE NSS orbits) to confirm exact reproduction of `data/p5_v3_all_trials.parquet`.

---

## 5. Binding Review Questions

Please provide concise, unambiguous **YES / NO** rulings and required claim-boundary conditions:

1. **Q1 (`QUALIFIED` Promotion):** Does `gaia_dr4_aenfree_eccentric_epoch_search_v3` now satisfy qualification requirements for **`QUALIFIED`** status in the DDRA ledger under the exact documented applicability envelope (`gaiadr4.all_source_astrometry` non-NULL `ipd_gof_harmonic_amplitude < 0.15` & `ipd_frac_multi_peak <= 2`, `ruwe < 1.20` for blind non-NSS searches, `8.5 <= G <= 16.0` [noting `11.00–11.64` sampling gap], `k_sys = 1.33`, `thr_dbic_ecc = 16.0`, `P in [10, 400]` d, bright `G < 8.5` explicitly excluded)? If **NO**, state the exact blocking defect.
2. **Q2 (`v2.1` Disposition):** Confirm that `v2.1` (`results/p5_v21_full_qualification_battery.json`) should be recorded accurately as a completed failed pre-registered qualification attempt (V2/V3 failed at `G < 8.5` and `thr = 10.0`, motivating `v3`) rather than promoted or omitted.
3. **Q3 (Required Ledger Claim Boundaries & Caveats):** List any mandatory claim-boundary wording, caveats, or provenance qualifications that must be recorded verbatim in the DDRA entry and final report.
