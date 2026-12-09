# Gaia DR4 Astrometry & Catalog Forensics — Audited Empirical Archive (2026)

**Author:** Robert Kadlec (Masaryk University, Brno, Czech Republic; ORCID `0009-0003-9245-8130`)  
**Context:** Reproducible archive of LLM-assisted empirical analyses on public **ESA Gaia DR4** data, conducted as part of a broader study on human vs. LLM research competencies — testing what can be discovered, reproduced, and falsified from public archives under different input specifications.

Every study in this repository follows strict pre-registration locks, cryptographic SHA-256 manifests, and **independent blind dual-model auditing** (Claude Opus + OpenAI Codex `gpt-6.1-sol`) with **zero post-hoc overrides**. Negative, inconclusive, and confounded outcomes are preserved verbatim alongside surviving results.

---

## Repository Index & Audited Verdicts

| Directory | Topic | Key Deliverable(s) | Audited Status & Claim Ceiling |
| :--- | :--- | :--- | :--- |
| [`01_nearest_stars_and_nss_forensics/`](01_nearest_stars_and_nss_forensics/) | `NearestStarsDynamics` corrigendum items, `van Maanen's Star` transit refit, `NssMasses` (`PAIR_M1`) central-force / Kepler-closure violation, `vari_microlensing` error collapse | [`kervella_nsd_corrigendum_items.csv`](01_nearest_stars_and_nss_forensics/kervella_nsd_corrigendum_items.csv), [`REPORT_kervella_gaia_dr4_ddra_20261206.md`](01_nearest_stars_and_nss_forensics/REPORT_kervella_gaia_dr4_ddra_20261206.md), [`R2_INDEPENDENT_AUDIT_BUNDLE_20261206.md`](01_nearest_stars_and_nss_forensics/council/R2_INDEPENDENT_AUDIT_BUNDLE_20261206.md) | Reproducible catalog items & geometric `PAIR_M1` violation (`51.7°` vs `2.8°`, `58/68` even at `2×` error inflation); forensic method `PROVISIONAL`. |
| [`02_gaia_dr4_frontiers_phases_1_to_9/`](02_gaia_dr4_frontiers_phases_1_to_9/) | Nine-phase Gaia DR4 program: **P2** blind eccentric epoch-astrometry trigger (`v4`), **P1** multi-hemisphere parallax zero-point chain (`ZP-v2`→`ZP-v5`), **P4** symmetric wide binaries | [`gaia_dr4_frontiers_20261207.pdf`](02_gaia_dr4_frontiers_phases_1_to_9/manuscript/gaia_dr4_frontiers_20261207.pdf) (6 pp. + LaTeX), [`gaia_dr4_phase9_final_closure_report_20261207.md`](02_gaia_dr4_frontiers_phases_1_to_9/reports/gaia_dr4_phase9_final_closure_report_20261207.md) | **P2 (`v4`):** Unanimously `QUALIFIED` calibrated blind trigger (`51/51` NSS recall, blind sub-RUWE SB `BD-13 103`, `11/17` triggers LPV/Mira). **P1 (`ZP-v5`):** `PROVISIONAL` (`Z2` failed `-2.66σ`, variants `+0.61` to `+14.16 μas`). **P4:** `INCONCLUSIVE` (`1.195 ± 0.122`). |
| [`03_mira_epoch_astrometry_p3v1_to_p3v4/`](03_mira_epoch_astrometry_p3v1_to_p3v4/) | Progressive 4-stage Mira epoch-astrometry audit (`P3-v1` → `P3-v4`, `0` star overlap across unseen DR4 holdouts): color-matching, ungated `G ≥ 11`, FOV-resolved bivariate REML + TDI gates, Gate-4 quiet-giant mechanism test | [`p3v2_ungated_mira_resolution_report_20261208.md`](03_mira_epoch_astrometry_p3v1_to_p3v4/p3_v2_ungated_faint/p3v2_ungated_mira_resolution_report_20261208.md), [`p3v3_fov_resolved_mira_report_20261208.md`](03_mira_epoch_astrometry_p3v1_to_p3v4/p3_v3_fov_resolved/p3v3_fov_resolved_mira_report_20261208.md), [`p3v4_gate4_mechanism_report_20261208.md`](03_mira_epoch_astrometry_p3v1_to_p3v4/p3_v4_gate4_mechanism/p3v4_gate4_mechanism_report_20261208.md) | **P3-v2:** Diagnosed visit-specific opposite-sign `PFOV−FFOV` oscillation (`ρ = -0.487`, `129/130 < 0`, `p = 1.92e-37`). **P3-v3 & P3-v4:** Conservative / unanimous blind R2 verdict **`INCONCLUSIVE_OR_CONFOUNDED`** (`MECHANISM_UNRESOLVED`). Matched Gate-4 Mira excess persists over size/dust-matched quiet red giants (`0.523 vs 0.125 mas`, `p = 0.0082`), but locked whole-visit CV (`T1`) and `T4b/T5` failed replication on the full fresh arm. |
| [`04_numerical_methods_and_negative_quantum_audits/`](04_numerical_methods_and_negative_quantum_audits/) | Classical 19-channel Type-1 Schur-NUFFT for DR4 epoch astrometry, classical HodgeRank + `L1` LAD calibration-graph diagnostics + real 12-pix DR4 QSO `V(θ)` jackknife, Lean 4.16.0 module (`0 sorry`), and **negative quantum-computing audits** | [`gaia_dr4_radical_methods_verification_report.md`](04_numerical_methods_and_negative_quantum_audits/radical_methods_and_classical_upgrades/gaia_dr4_radical_methods_verification_report.md), [`gaia_dr4_quantum_pilot_report_20261208.md`](04_numerical_methods_and_negative_quantum_audits/quantum_pilot_negative_audit/gaia_dr4_quantum_pilot_report_20261208.md) | Classical Schur-NUFFT (`3.88×` faster at `M=2048`, rel. err. `~4e-13`) and HodgeRank+`L1` / QSO `V(θ)` (`<1.0°` 95% UL `27.8 μas²`): `PROVISIONAL`. All tested quantum proposals on Gaia DR4: explicitly falsified **`DEAD-END`** (`0` quantum advantage claims). |
| [`05_other_verified_discoveries/`](05_other_verified_discoveries/) | Selected verified manuscripts from other fields (DESI DR2 / Horndeski cosmology, QROM & superconducting QPU experiments with Lean 4 proofs, effective irrationality measures & combinatorics) | [`05_other_verified_discoveries/README.md`](05_other_verified_discoveries/README.md) + 15 compiled PDFs | Live Zenodo DOIs (`24871559`, `24887689`, `24887554`, `24945516`, `24997494`, `25000155`), Hexagon preprints, Lean 4 machine-checked proofs, and live IBM Heron r2 / QuTech Tuna-9 datasets. |

---

## Summary of Main Audited Findings

1. **`NearestStarsDynamics` Corrigendum Items (`01_nearest_stars_and_nss_forensics/kervella_nsd_corrigendum_items.csv`):**
   - `11` `model_type = 'acc'` sources with `rv_spect = NaN` and `accel_tan_snr > 2` (including Wolf 489, LAWD 37, CD-32 5613, van Maanen's Star, LAWD 26) have `cos(persp_accel, pm) = 0.00000` and `accel_tan` collinear with proper motion (`|cos| = 0.85–1.00`).
   - `EV Lac` (`1934263333784036736`, `lin`): `rv_astrom_error = -0.0010 km/s`.
   - `Tabit` (`3288921720025503360`): `accel_spect = +826.6 ± 39.8 m/s/yr` vs `accel_tan = 0.005 mas/yr²`.
   - `GJ 1151`, `G 144-25`, `G 111-47`: large positive DACE slopes (`+270` to `+474 m/s/yr`) in tension with Gaia DR4 `AllSourceRvs` variability metrics (`rv_chisq_pvalue ≥ 0.9997`).
   - DACE sign asymmetry among single `lin` stars: `91/126` (`72.2%`) positive `accel_spect` across both hemispheres.
2. **Gaia DR4 NSS / Catalog Diagnostics (`01_nearest_stars_and_nss_forensics/`):**
   - **van Maanen's Star (`2552928187080872832`):** Transit-averaged WLS refit of the 81 AGIS-used `EpochAstrometryGoldenSample` transits yields `rv_astrom = -15.2 ± 3.7 km/s` (matching Kervella's `-12.0 ± 3.4 km/s`), whereas DR4 `NssMultipleOrbits` (`OrbitalAlternativeJerk`) reports `|a| = 1.331 mas/yr²` along proper motion (`χ² = 63,998` against the 81 transits).
   - **`NssMasses` (`PAIR_M1`, `m2 > 3 M_sun`, `N = 68`):** Model-independent central-force geometry violation: median `radius_vector_acceleration_angle = 51.7°` vs `2.8°` in controls (`p = 8.71e-15`), with `58/68` violating Kepler closure `Γ_K ≤ 1` even under `2×` error inflation (remaining `10/68` are hierarchical triples or tight `0.21"–0.30"` blends).
   - **`vari_microlensing`:** `600/1,360` rows have nonzero `paczynski2_parallax_east` with exact `0.0` formal error (and `320` rows below `1e-4` down to `2.17e-19`).
3. **Blind Eccentric Epoch-Astrometry Trigger (`02_gaia_dr4_frontiers_phases_1_to_9/`, `P2 v4`, `QUALIFIED`):**
   - Calibrated AEN-free epoch-astrometry search in locked envelope (`G ∈ [8.5, 16.0]`, `ruwe < 1.20`, IPD-clean, `P ∈ [10, 400 d]`): `51/51` NSS recall (`98.0%` period within `5%`), `98.8%` empirical Keplerian injection recovery, `7/543` (`1.29%`) blind triggers (`nulls 2/300`). External follow-up across `1,379` unseen stars traced `11/17` triggers to LPV/Mira/AGB photocenter motion and `3/17` to non-NSS spectroscopic binaries (including blind sub-RUWE detection of `BD-13 103`, `P = 134.3 d`, `e = 0.25`, `ΔBIC = +88.8`).
4. **Parallax Zero-Point Chain (`02_gaia_dr4_frontiers_phases_1_to_9/`, `P1 ZP-v5`, `PROVISIONAL`):**
   - Disjoint multi-hemisphere blind replication (`8` new GCs + `6` LMC + `4` SMC + `56,284` Gaia DR4 QSOs across 12 HEALPix pixels; QSO residual `+1.03 ± 0.57 μas` after `tentative_parallax_bias`). Locked bridge-compatibility gate `Z2` honestly failed (`8-GC − LMC = -6.10 ± 2.29 μas`, `-2.66σ`), and four chain variants span `+0.61` to `+14.16 μas` — demonstrating that chain-choice systematics exceed formal errors.
5. **Mira Epoch-Astrometry Resolution (`03_mira_epoch_astrometry_p3v1_to_p3v4/`, `P3-v1`–`P3-v4`):**
   - `P3-v2` uncovered a strong visit-specific opposite-sign `PFOV − FFOV` astrometric oscillation (`(transit_id >> 15) & 0x03`, star-clustered `ρ = -0.487`, `129/130` stars `< 0`, `p = 1.92e-37`), establishing an essential instrumental diagnostic before claiming 2D sky photocenter motion.
   - `P3-v3` and `P3-v4` (FOV-resolved bivariate REML with hardware TDI gates, AKARI/IRAS radii, and full 4-table DR4 NSS/VIM/Resolved-Pair coverage on `N = 200` and `N = 179` fresh unseen stars) show a persistent matched Gate-4 excess in Miras over size- and dust-matched quiet red giants (`0.523 vs 0.125 mas`, `p = 0.0082`; dust-matched `0.425 vs 0.123 mas`, `p = 0.019`) and larger scatter in large vs. small quiet red giants (`0.143 vs 0.085 mas`, `emp_p = 0.0033`), **but** locked whole-visit cross-validation (`T1`) and `T4b/T5` failed replication on the full fresh arm (`INCONCLUSIVE_OR_CONFOUNDED`, `MECHANISM_UNRESOLVED`).
6. **Classical Numerical Upgrades & Negative Quantum Audits (`04_numerical_methods_and_negative_quantum_audits/`):**
   - 19-channel Type-1 Schur-NUFFT accelerates Gaia DR4 epoch-astrometry periodograms (`3.88×` at `M = 2048`, `308k–404k freqs/s` CPU, median rel. error `3.6e-13–5.4e-13`).
   - HodgeRank + `L1` LAD graph diagnostics pinpoint bottleneck edges in `ZP-v5`, paired with a proper 12-pixel delete-region jackknife of `58,371` Gaia DR4 QSO spatial covariances (`<1.0°` 95% UL `27.80 μas²`, `√V = 5.27 μas`; `<0.5°` 95% UL `173.30 μas²`).
   - All tested quantum-computing algorithms for Gaia DR4 (LCU/QSP, magnetic-WD SQD, QAOA/Tuna-9 pilot) were falsified against classical baselines (`DEAD-END`).

---

## Reproducibility & Data Policy

- Large raw Gaia DR4 `.parquet` / `.fits` caches are intentionally excluded from Git (`.gitignore`). All scripts query or load public ESA Gaia DR4 archive/CDN files directly.
- Every study directory preserves its pre-registration lock files, scripts, summary JSON/CSV outputs, figures, and verbatim blind R1/R2 audit bundles.
- File integrity checksums are recorded in [`SHA256SUMS.txt`](SHA256SUMS.txt).

## License

Code is released under the MIT License; reports, figures, and manuscript materials are released under CC-BY-4.0.
