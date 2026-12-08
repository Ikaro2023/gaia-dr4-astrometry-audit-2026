# P3-v4 Round-1 referee report (before locking)

I made exactly three inspections, all read-only: `05_run_locked_p3v4_analysis.py`, `p3v4_engine.py` and `01_build_p3v4_blind_sample.py`. I did not open `P3_V4_PREREG_LOCK.json`, the parquets or any astrometry. I ran nothing; every finding below comes from reading the code.

## 1. Code and lock parity audit

**Integrity and leakage**
- **The NSS cleaning step silently turns off if its input file is missing.** At `05_run_locked_p3v4_analysis.py:234`, if `04b_p3v4_official_nss_flags.json` is absent, `nss_set` becomes an empty set. The `nss_clean` sensitivity slice then contains all 50 Large Miras and passes trivially, so one gate in T1 means nothing.
- **The files that carry the astrometry are not hashed.** The runner checks hashes on the engine, the runner and the two blind photometry parquets (`:216-223`). It does not check `04_p3v4_merged_transits.parquet`, the NSS JSON, or the 02–04 scripts that build `y`, `sig` and `hw_gate`. Those are the steps where astrometry enters, and none of them is under the lock.
- **The thresholds live only in the runner.** The decision thresholds are hard-coded at `:418-466` and never read from or checked against the lock JSON. Hashing the runner freezes them, but nothing at runtime confirms that the lock text and the code agree.
- **Two exclusions in the lock text are not implemented.** The lock promises "Official Gaia DR4 NSS/VIM/Resolved-Pair exclusion", but the runner contains no VIM or resolved-pair handling at all. NSS also appears only as a sensitivity slice, not as an exclusion.

**Mismatches between the decision table and the code**
- **The `med_G ≥ 6.0` sensitivity is computed but never used.** It is evaluated at `:344` but left out of `t1_pass` (`:418-428`). This is the test that covers the `min G = 4.52` Large-Mira tail, so it is the one that matters most.
- **T4a has two conditions the decision table doesn't list.** The code (`:445-451`) also requires `cv_hl_ci95[0] > 0` and `med_sig2d > 0.15`. Either add them to the lock text or remove them.
- **T5 tests different components for each group.** `t5_mira_ok` checks jit, sfov and A1; `t5_quiet_ok` checks only sfov and A1; svcom is computed but no gate uses it. This needs to be stated explicitly in the lock.
- **The non-1-yr slice drops Miras with no period.** At `:343`, `np.abs(NaN-365) >= 40` evaluates to False, so any star with a missing period is removed without notice.
- **The W-operator ratio compares two different sets of stars.** At `:305-306`, the median over `w_valid` stars is divided by the median over all stars in the arm.

**Crash and edge cases**
- **The run crashes after all the expensive fitting if a T1 slice is small.** If a slice has N < 5, `eval_slice` returns `emp=None` (`:334`), and `t1_pass` then indexes `None[...]` (`:422-426`). That raises a `TypeError`.
- **A degenerate fit crashes the worker.** If `reml_details` returns `None` (`:102`), the tuple unpacking fails inside the worker process.
- **Arm sizes are never checked after the `<25` transit drop** (`:239`, `:250`). An arm or matched cell could shrink without anyone noticing. Separately, in `mw_one_sided` an underpowered cell returns `p = 1.0`. In T3 that counts as "does not exceed", which tilts the result toward the PSF verdict. In T4 the same case counts as a failure.

**Numerics (no defects found)**
- The SVD partial Spearman uses correct degrees of freedom (`N − rk − 1`).
- The acceleration Wald test uses the right columns (indices 5–6 of X7 are the acceleration terms).
- The single-gate assertion, the Cholesky bootstrap, the nesting assertion and the empirical-bootstrap leave-one-out denominators are all consistent.

## 2. Design and confounder gaps

1. **The mid-IR radius is not calibrated for these stars.** `theta_R_midir = C_MIDIR·√F9` uses a constant fitted on P3-v3 Miras (`01_build...:37,46`). Dusty Miras have more 9 µm dust excess, so at the same `th_midIR` a Mira's photosphere is smaller than a quiet giant's. The T4b "matched-radius" cell is therefore not matched on physical radius, and the `sig2D/th` statistic is biased.
2. **T4b doesn't match on brightness.** It requires th ≥ 1.70, BP-RP ≥ 4.8 and Gate 4 but sets no G window. The Large Miras have median G 7.67; the Large Quiet arm has 6.75 and reaches below G = 6.
3. **Being a Mira is fully separable from photometric amplitude.** Colour span is about 2.0 for Miras and about 0.4 for quiet giants, and G span is about 2.4 versus 0.45, with no overlap. A positive T4b therefore can't tell Mira-specific physics apart from mis-modelled chromatic or brightness-dependent PSF shifts in high-amplitude stars. For the same reason the `is_mira` coefficient in the all-180 hierarchical model is effectively unidentifiable next to `col_span_95_5`.
4. **`frac_gate4` is nearly collinear with radius in `mira_80`.** Small Miras have `frac_gate4 ≈ 0` (G ≈ 10.6) and Large Miras ≈ 1, so in `fit_hier_working_profile` (which has no rank or VIF check) the T5 radius slope is mostly the contrast between the two arms. A related point: the T2 "small-Mira null" is confounded by gate, because those stars are not Gate 4 at all.

## Required amendments (apply all four, then lock)

1. **Integrity.** Make the NSS JSON mandatory (`assert os.path.exists`). Add the 02–04 scripts to `frozen_sha256` now. Have 04 write the SHA-256 of the merged transits and NSS JSON to an append-only manifest, and have 05 assert against it. Either implement the VIM and resolved-pair exclusions or delete them from the lock text. Assert that the lock's thresholds equal the runner's constants.
2. **Decision-table parity.** Add a `min_G_ep ≥ 6.0` slice to `t1_pass` (p < 0.005 and CV > 0); use `min_G_ep` rather than the median. Treat `emp is None` as a failed slice instead of crashing. Write T4a's extra conditions and the T5 component sets into the lock text verbatim. Pre-register minimum sizes after the drop: each arm ≥ 40 (≥ 25 for Small Mira), each matched or overlap cell ≥ 8 per side, otherwise the verdict is `INCONCLUSIVE`, including inside T3. Make NaN periods an explicit exclusion and compute the W ratio on the same stars.
3. **Matched cell for T4b.** Add `med_G_ep ∈ [6.0, 8.7]` and a common `r25_12` range (the overlap of the 10–90th percentiles of both arms) to the matched cell, as a second requirement for T4b (MW p < 0.01). Re-count the cell blind before locking.
4. **Amplitude confound.** `CONFIRMED_MIRA_SPECIFIC` should additionally require that, within the Large Miras, the SVD partial ρ(sig2D, col_span | log θ, G, n_tr) is ≤ 0 or has p ≥ 0.05. If it fails, the outcome is a new label, `MIRA_ASSOCIATED_AMPLITUDE_CONFOUNDED`. Also run the T5 hierarchical test on Large-Mira-only (N = 50, no `frac_gate4`) and log the design's condition number; T5 passes only if both versions pass.

## 3. Verdict before locking

**MINOR REVISION. Apply the four items, re-hash, then lock and unblind.** The engine numerics hold up. The problems are lock-parity and integrity gaps (the silent NSS fallback, unhashed astrometry inputs, the ungated G ≥ 6 test, and exclusions promised but not coded) plus two confounders that can be fixed with tests added before unblinding. If item 3 or 4 is declined, I would move to MAJOR REVISION, because without them a positive T4b can't support a "Mira-specific" interpretation.