# Round-2 Blind Post-Experiment Adversarial Audit Dossier: Gaia DR4 P3 Color-Matched & Nested-REML Mira Study

**Strictly classical astrophysics study — ZERO quantum claims.**
You are auditing a completed, pre-registered, zero-overlap independent Gaia DR4 epoch-astrometry study (`N = 266` stars, `20,611` matched transits, zero overlap with the 42 old pilot stars).

## Key Files You Can Inspect (Read-Only)
- Pre-unblinding lock: `P3_COLOR_MATCHED_PREREG_LOCK.json` (SHA-256 = `43e7e4763a7d584b6101dc17750b1232232d69b0a1fbb0645a14199dff9b5ae9`)
- Pre-unblinding blind reviews: `r1_prereg_claude_opus.md`, `r1_prereg_chatgpt_gpt61.md`
- Execution & bug-fix scripts: `06_run_locked_color_matched_p3_analysis.py`, `06b_fix_bootstrap_cholesky_bug_and_recompute.py`
- Final results JSON: `06_locked_p3_results.json`
- Per-star table (`266` rows): `06_per_star_reml_cv_bootstrap.parquet`

## Transparent Summary of What Ran, One Objective Bug Fix, and Exact Locked Verdict

1. **Zero-overlap verification & determinism:** `266/266` locked stars fetched (`20,611` matched transits, `>=25` per star, `0` dropped pairs). Double-run determinism self-test passed with `max|dREML| = 0.00e+00`, `max|dCV| = 0.00e+00`, `max|dz_boot| = 0.00e+00` (pinned single-threaded float64 BLAS).
2. **Objective bug-fix disclosure (`06b`):** The first run of `06` used `scipy.linalg.cho_factor(S_1d, lower=True)[0]` without zeroing the upper triangle, corrupting simulated null datasets (`boot_lrt_q95 ~ 22-92`) and producing `z = -inf` at `LRT = 0`. Script `06b` fixed ONLY that Cholesky bug (`np.linalg.cholesky(S_1d + 1e-10*I)`) and added finite mid-p `z_mid` (while retaining exact `p_boot = (1 + #{>=})/(B+1)` for all exceedance counts), leaving ALL real-data REML fits, 61-pt profile curves, CV LPDs, and hierarchical models 100% untouched (old buggy columns are preserved alongside fixed columns in the parquet for auditability). After fixing Cholesky, null calibration across all three control pools is textbook-exact (`boot_lrt_q95 = 1.57–1.70`, `frac_zero = 48.7–50.8%`).
3. **EXACT LOCKED OVERALL VERDICT: `INCONCLUSIVE`** (we do NOT override the locked intersection–union rule!):
   - **Gate 1 (`G-GEOM`, `NEAR_MIRA`, `N=99`):** `PASS = False` (2 of 3 sub-criteria passed, 1 narrowly missed):
     - Stouffer `z_mid = +3.90` (`p = 4.74e-5 < 0.001` — PASS)
     - Population median `sigma_2D_sky / theta_R = 10.18%` (`95% CI [6.54%, 12.79%]` in `[2%, 15%]` — PASS)
     - Calibrated `p_boot < 0.05` count: `12/99 (12.1%)`, binomial `p = 0.00394` (`> 0.001` — FAIL; needs `>=14/99`)
     - Excluding `21` binary-like stars (`N=78`): Stouffer `z = +1.92` (`p = 0.0273`), `5/78 (6.4%)` at `p < 0.05`, `med sigma_2D/theta_R = 7.73%`.
     - Descriptive large-size slice (`theta_R >= 2.0 mas`): `N=37` all -> Stouffer `z = +6.05` (`p = 7.36e-10`), `9/37` (`p = 6.75e-5`), `med sig2D/thR = 13.41%`; excluding binary-like (`N=25`) -> Stouffer `z = +3.82` (`p = 6.69e-5`), `3/25`, `med sig2D/thR = 11.80%`.
     - Note also: visit-block permutation null median LRT (`0.208`) actually exceeded raw `NEAR_MIRA` median LRT (`0.122`), and 5-fold joint CV `dLPD(M3_SUM - M3_1D_AL)` median on all 99 `NEAR_MIRA` was `-0.002` (rising to `+0.87 / +1.51` on `CV(2D-1D)` only for `theta_R >= 2.0 mas`).
   - **Gate 2 (`G-MATCH`, `Arm A1-Primary`, `N=15` O-rich matched Mira pairs, pre-declared underpowered at `8–28%` power before unblinding):** `PASS = False`:
     - All 15 pairs (`col_span` = `2.10` Large vs `2.48` Small!): `7` Large > Small, `1` Small > Large, `7` ties at lower bound (`HL dlog10(sig2D) = +0.641`, Wx `p = 0.161`, sign `p = 0.070`; `HL dz = +0.534`, Wx `p = 0.0555`; `dLRT` Wx `p = 0.0687`).
     - Excluding binary-like pairs (`11` pairs): `6` vs `0` non-tied pairs, `HL dlog10(sig2D) = +0.836` (`Wx p = 0.03125`), `HL dz = +0.579` (`Wx p = 0.0195`).
     - **Compact Specificity (`61 RED_CEPHEID`, `med BP-RP = 3.03`):** `PASS = True` (`2/61 = 3.3%` at `p < 0.01`, CP95 upper `= 0.100 <= 0.20`; `4/61 = 6.6%` at `p < 0.05`).
   - **Gate 3 (`G-SCALE`, All-Star 61-pt Hierarchical Profile-REML, `N=163` Miras, ZERO outcome selection):** `PASS = True` on full cohort, **with a critical binary-exclusion sensitivity failure on `b_R`:**
     - `H1`: `gamma(log10 theta_R) = +1.151` (`95% CI [0.651, 1.635]`, `p = 2.18e-5`) — survives `col_span+G_span` (`+1.120`, `p = 2.93e-4`, while `col_span = -0.174`, `p = 0.10`), O-rich only (`+1.500`, `p = 1.03e-4`), excluding binary-like (`+0.790`, `p = 4.88e-8`), van Belle 99 proxy (`+0.846`, `p = 4.01e-5`), and all `205` LPVs (`+1.156`, `p = 2.58e-5`, `col_span = -0.227`, `p = 0.017`). In unsaturated 2MASS `Qflg in {A,B,C}` (`N=75`, removing large bright nearby Miras): `+0.464` (`95% CI [-0.008, +1.031]`, `p = 0.098`).
     - `H2` (mechanistic `R_PL` vs `plx_PL`): on all `163` Miras, `b_R = +2.447` (`p = 6.35e-7`) and `b_d = +0.878` (`p = 4.62e-3`). **HOWEVER**, excluding the `32` binary-like stars (`S4b`, `N=131`), `b_d` stays `+0.934` (`p = 0.018`), **while `b_R` collapses to `+0.605` (`95% CI [-0.670, +1.952]`, `p = 1.0`)!**
   - **Important sanity check disclosed transparently:** On the `163` Miras, not only `sigma_2D_sky` (`Spearman = +0.564`, `p = 4.8e-15`), also `jit_sum` (`+0.555`, `p = 1.6e-14`) and `A1_al` (`+0.343`, `p = 7.2e-6`) correlate positively with `theta_R` (whereas `col_span` correlates *negatively* with `sigma_2D_sky`, `rho = -0.174`, `p = 0.027`).

## Audit Questions (Be ruthless, concise, and independent — do NOT inspect any other referee's R2 output!)
1. **Protocol Integrity & Bug-Fix Audit:** Does the `06b` Cholesky bug fix preserve pre-registration validity? Check whether there are any hidden bugs in the hierarchical EIV likelihood (`fit_hierarchical_profile`), `p_mid` / Stouffer calculation, or `06_locked_p3_results.json`.
2. **Scientific Interpretation Audit:** What EXACTLY has been established vs. NOT established? Specifically:
   - Is the old pilot's `col_span` artifact hypothesis now cleanly refuted?
   - Why did `H1` (`gamma_theta = +0.79`, `p = 4.9e-8` excl binaries) and `NEAR vs FAR` (`MW p = 8.1e-10` excl binaries) show a huge effect while nested `M3_SUM vs M3_1D_AL` per-star CV (`-0.002`) and `S4b b_R` (`+0.605`, `p = 1.0`) did not?
   - What is the **honest, audit-safe DDRA ledger status** (`PROVISIONAL / INCONCLUSIVE` vs `DEAD-END` vs `CONFIRMED`)?
3. **Mandatory Verbatim Caveats:** Provide 4–6 concise verbatim caveat sentences that MUST appear in the final report and DDRA record.
