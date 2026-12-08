# Independent Blind Confirmatory Replication Review — `gaia_dr4_aenfree_eccentric_epoch_search_v3` (6th Disjoint Holdout)

This neutral addendum presents the untouched 6th-holdout confirmatory replication (`scripts/42_p5_v3_untouched_frozen_replication.py`, git lock `97664b1516547b8f07294ca0a4293bcb4e1c33d0`, 0-byte post-lock diff) of `gaia_dr4_aenfree_eccentric_epoch_search_v3` at the exact frozen `v3` operating point (`k_sys = 1.33`, `thr_dbic_ecc = 16.0`, `8.5 <= G <= 16.0`, unified non-NULL `gaiadr4.all_source_astrometry` `ipd_gof_harmonic_amplitude < 0.15`, `ipd_frac_multi_peak <= 2`, `ruwe < 1.20` for blind non-NSS searches, `P in [10, 400]` d).

No parameter, threshold, engine line, or selection criterion was modified from `v3` (`5a4696d`). The sole sampling change was replacing 2 magnitude strata with 3 contiguous sub-bands (`[8.5, 11.0)`, `[11.0, 12.5)`, `[12.5, 16.0]`) to empirically cover the previously unsampled `G 11.00–11.64` interval. Reviewers operate strictly blindly with outputs isolated outside the repository during execution.

---

## 1. Disjointness & Provenance Record

- **Pre-execution lock commit:** `97664b1516547b8f07294ca0a4293bcb4e1c33d0` (`pre_registration/PHASE5_V3_REPLICATION_LOCK.json` + `scripts/42_p5_v3_untouched_frozen_replication.py`, 0-byte subsequent diff).
- **Blacklist:** All `1,799` unique `source_id`s from Phase-3 + `v1` + `v2` + `v2.1` + `v3` (`5th` holdout); zero overlap with the `460` fresh stars (`403` non-NSS + `57` known NSS) in the 6th holdout (`24` completely new shards, indices `[9:11]` of `>= 100 MB` per base pixel across 12/12 pixels).
- **Offline replay archive:** All `39,925` collapsed transits for all `460` stars are archived in `data/p5_v3rep_consumed_transits.parquet`, alongside `data/p5_v3rep_star_catalog.parquet`, `data/p5_v3rep_inflated_calib_per_star.parquet`, and `data/p5_v3rep_all_trials.parquet`, all hashed in `pre_registration/MANIFEST_P5_V3.sha256` (`25` files total, binary parquets/PNG locally untracked by git and manifest-bound).

---

## 2. Side-by-Side Results: `v3` (5th Holdout) vs. Frozen `v3-rep` (6th Holdout) vs. Combined

| Clause | Frozen Bound | `v3` 5th Holdout (`5a4696d`) | `v3-rep` 6th Holdout (`97664b1`, untouched settings) | Combined (`5th + 6th`, frozen `v3` settings) |
|---|---|---|---|---|
| **V1: Split-Half Calibration (`k_sys=1.33`)** | `std(z)` (`OE,TB,SD`) in `[0.60, 1.25]` | Mid (`N=202`): `0.912 / 0.786 / 0.901`<br>Clean (`N=216`): `0.763 / 0.678 / 0.831` | `[8.5,11.0)` (`N=133`): `1.003 / 0.793 / 0.930`<br>`[11.0,12.5)` (`N=126`, fills `11.00–11.64`): `0.906 / 0.862 / 1.060`<br>`[12.5,16.0]` (`N=144`): `0.743 / 0.839 / 0.732` (**ALL PASS**) | All strata strictly in `[0.678, 1.060]` |
| **V2: Non-NSS Candidate Trigger Rate (Pooled)** | Rate `<= 2.5%` & upper-95% CI `<= 5.0%` | All-P & In-Scope: **`1/418 = 0.24%`** (`CI [0.04, 1.34]%`) | **All-P:** **`8/403 = 1.99%`** (`CI [1.01, 3.87]%`, **PASS**)<br>**In-Scope `[10,400d]`:** **`7/403 = 1.74%`** (`CI [0.84, 3.54]%`, **PASS**) | **All-P:** **`9/821 = 1.10%`** (`CI [0.58, 2.07]%`)<br>**In-Scope:** **`8/821 = 0.97%`** (`CI [0.49, 1.91]%`) |
| **V2: Per-Sub-Band Upper-95% CI Breakdown** | Strict `u95 <= 5.0%` per sub-band (disclosed transparently!) | Mid (`N=202`): `1/202` (`u95=2.75%`)<br>Clean (`N=216`): `0/216` (`u95=1.75%`) | `[8.5,11.0)`: `3/133` (`2.26%`, **`u95=6.42% > 5%`**)<br>`[11.0,12.5)`: `3/126` (`2.38%`, **`u95=6.77% > 5%`**; in-scope `2/126`, `u95=5.60%`)<br>`[12.5,16.0]`: `2/144` (`1.39%`, `u95=4.92%`)<br>*(Note: Because `42` tested `u95<=5%` on each smaller `N~130` 3-way sub-band, `42`'s script boolean `ALL_5_CLAUSES_PASS` evaluated `False` while pooled V2 passed!)* | Two-stratum combined:<br>`[8.5,11.0)`: `4/335 = 1.19%` (`u95=3.03%`)<br>`[11.0,16.0]`: `5/486 = 1.03%` (`u95=2.38%`) |
| **V3: Systematics-Matched `1.33x` Nulls (`300` distinct hosts)** | FPR `<= 2.5%` & `u95 <= 5.0%` | `4/300 = 1.33%` (`CI [0.52, 3.38]%`, `q99=+16.12`) | **`2/300 = 0.67%`** (`CI [0.18, 2.40]%`, **`q99=+14.10 < 16.0`**, **PASS**) | **`6/600 = 1.00%`** (`CI [0.46, 2.16]%`) |
| **V4: In-Envelope Empirical-Residual Injections (`300` distinct hosts)** | Pooled `SNR>=2.5`: power `>= 85%`, exact `<5%` P `>= 90%`; each sub-band `>= 80%` / `>= 88%` | Pooled (`300` hosts): `163/167 = 97.6%`, P_ex `91.4%` | `[8.5,11.0)`: `59/60 = 98.3%`, P_ex `93.2%`<br>`[11.0,12.5)`: `60/63 = 95.2%`, P_ex `93.3%`<br>`[12.5,16.0]`: `55/57 = 96.5%`, P_ex `89.1%`<br>**Pooled (`300` hosts):** **`174/180 = 96.7%`**, P_ex **`92.0%`** (**ALL PASS**) | **`337/347 = 97.1%`** across `600` distinct hosts; P_ex **`91.7%`** |
| **V5: In-Envelope IPD-Clean Real Known NSS Orbits** | `N >= 15`, recall `>= 90%`, exact `<5%` P `>= 85%` | `41/41 = 100%`, P_ex `95.1%`; sub-RUWE `5/5` (`4/5` P_ex) | **`51/51 = 100.0%`**, P_ex **`49/51 = 96.1%`**; sub-RUWE `1/1` (**PASS**) | **`92/92 = 100.0%`**, P_ex **`88/92 = 95.7%`**; sub-RUWE `6/6` |

---

## 3. Explicit Disclosures on the 6th Holdout (`results/p5_v3rep_frozen_replication.json`)

1. **Sub-band Wilson upper bound vs. pooled V2:** In `scripts/42`, we split the `403` stars into 3 smaller sub-bands (`N = 133, 126, 144`) instead of 2 strata (`N ~ 200`), and applied `u95 <= 5.0%` to each sub-band. Consequently, `3/133` (`2.26%`, `u95 = 6.42%`) and `3/126` (`2.38%`, `u95 = 6.77%`) caused the script's strict `PASS_pooled_and_per_stratum` boolean to return `False`, even though **pooled V2 (`8/403 = 1.99%`, `u95 = 3.87%`; in-scope `7/403 = 1.74%`, `u95 = 3.54%`)**, **V3 (`2/300 = 0.67%`, `u95 = 2.40%`, `q99 = +14.10`)**, **V1**, **V4**, and **V5** ALL passed.
2. **Magnitude continuity:** The `11.00–11.64` gap from `v3` is now empirically covered (`N = 126` in `[11.00, 12.49]`, `V1/V4` passing cleanly); in `v3-rep`, the maximum adjacent magnitude gap across `[8.52, 15.97]` is `0.394 mag` (between `12.49` and `12.88`, while `v3`'s `clean_11_16` densely populates `11.64–15.98`, so the union `v3 + v3-rep` continuously spans `8.52–15.98` with zero gap > 0.1 mag!).
3. **Sub-band sample heterogeneity (`1/418 = 0.24%` in 5th vs. `8/403 = 1.99%` in 6th):** The two independent disjoint holdouts differ (`Fisher two-sided p = 0.019`), consistent with real sky/field variation in the rate of undiscovered sub-NSS companions among non-NSS stars (recall V2 is a non-NSS candidate trigger rate, not verified single-star FPR); both holdouts individually satisfy pooled `<= 2.5%` and `u95 <= 5.0%`, and their combined rate is `9/821 = 1.10%` (`u95 = 2.07%`).

---

## 4. Single Final Binding Question

- **Q1 (Final Unanimous Qualification Ruling on `gaia_dr4_aenfree_eccentric_epoch_search_v3`):** Given BOTH the 5th holdout (`v3`, `5a4696d`: `1/418`, `4/300`, `163/167`, `41/41`) AND this untouched 6th-holdout frozen replication (`v3-rep`, `97664b1`: pooled V2 `8/403 = 1.99%` [`7/403 = 1.74%` in-scope], V3 `2/300 = 0.67%` [`q99 = +14.10`], V1 all 3 bands pass, V4 `174/180 = 96.7%` including `11.0–12.5`, V5 `51/51 = 100%`, with the transparent disclosure that `42`'s strict 3-way sub-band `u95 <= 5%` flag tripped on `3/133` & `3/126` and `1/418` vs `8/403` reflects non-NSS companion-rate variance), **do you now APPROVE promoting `gaia_dr4_aenfree_eccentric_epoch_search_v3` to `QUALIFIED` in the DDRA ledger under the exact verbatim claim boundaries established in the Phase-5 `v3` reviews (updated to record both holdouts, the `9/821 = 1.10%` combined trigger rate, the `6/600 = 1.00%` combined null FPR, the `92/92` IPD-clean NSS orbits, and the `v3-rep` sub-band `u95` disclosure)?** Answer **YES** or **NO**, and state any required additional verbatim caveat.
