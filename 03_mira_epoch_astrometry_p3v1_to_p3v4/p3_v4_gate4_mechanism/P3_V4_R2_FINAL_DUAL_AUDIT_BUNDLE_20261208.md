# IMMUTABLE DUAL AUDIT BUNDLE: Gaia DR4 Study P3-v4 — Gate-4 Ultra-Red Control & Mechanism Test (2026-12-08)

- **UTC:** 2026-12-08T19:42:02Z
- **Strictly Classical:** Yes (`quantum_claims = 0`; clean classical archive directory `gaia_dr4_mira_p3v4_20261208`).
- **Independent Lock SHA-256 (`P3_V4_LOCK_SHA256.txt`):** `8fa407fb9e4d1562986df2e89d17c923146fa47075e167dae60f1c4a683a5d42`
- **Frozen Engine SHA-256 (`p3v4_engine.py`):** `49ae6359e4b6a48aad99b70bce54a28cb31f7b40e0bd5a5b867ffaded9bd8559`
- **Frozen Runner SHA-256 (`05_run_locked_p3v4_analysis.py`):** `c3bd6a932644083ce9f7485882af6c7b5d2d369f21a4b7bc635ff6a96bf51ba0`
- **Binding Governance Decision (100% UNANIMOUS — ZERO OVERRIDES):**
  - **Locked Software Verdict:** `INCONCLUSIVE_OR_CONFOUNDED` (`T1=False`, `T2=True`, `T3_PSF_TRIGGER=False`, `T3_QUIET_SMALL_OK=True`, `T4a=False`, `T4b=False`, `T5_MIRA_OK=False`, `T5_QUIET_OK=False`, `AMP_CONFOUNDED=False`).
  - **Blind R2 Referee 1 (Claude Opus):** `ACCEPT LOCKED VERDICT: INCONCLUSIVE_OR_CONFOUNDED` (`REPLICATION_NOT_ACHIEVED`, `MECHANISM_UNRESOLVED`, no change to evidence tier).
  - **Blind R2 Referee 2 (ChatGPT `gpt-6.1-sol`):** `ACCEPT LOCKED VERDICT: INCONCLUSIVE_OR_CONFOUNDED` (completed preregistered study; confirmatory criteria failed; supporting model-dependent observational associations).

## MANDATORY VERBATIM CAVEATS (ALL 10 FROM BOTH BLIND R2 REFEREES)

### Claude Opus R2 Mandatory Verbatim Caveats
- "The locked replication test (T1) failed on five separate cross-validation sub-conditions; in-sample significance has no out-of-sample predictive support."
- "The between-star scatter in all hierarchical fits sits at its floor (τ = 0.005 dex), so the reported γ p-values are likely overstated; five stars have unresolved profile-over-optimum gaps of up to 0.96 in log-likelihood."
- "The σ2D excess is not component-specific against along-scan jitter or A1, and quiet Gate-4 giants with large radius proxies show a nominal excess of their own (p = 0.0033), so instrumental contributions are not excluded."
- "G_span is nominally positive within large Miras (p = 0.040) and was not gated; an amplitude or bright-star calibration confound remains open."
- "The θ_R ≥ 2.0 mas split was done after unblinding and can only generate hypotheses; it does not change the locked verdict."

### ChatGPT `gpt-6.1-sol` R2 Mandatory Verbatim Caveats
- “The locked confirmatory verdict is INCONCLUSIVE_OR_CONFOUNDED.”
- “The mid-IR predictor is a flux-derived radius proxy, not an independently measured photospheric radius.”
- “AMP_CONFOUNDED=False does not establish absence of amplitude-related calibration confounding.”
- “emp_Z is a standardized simulation statistic, not Gaussian discovery significance; p≈5×10⁻⁵ is the 20,000-draw Monte Carlo resolution floor.”
- “The post-unblinding radius split is exploratory and cannot amend the locked verdict.”

## PART A — SHA-256 MANIFEST (`MANIFEST_P3_V4_GATE4_MECHANISM.sha256`)
```text
8fa407fb9e4d1562986df2e89d17c923146fa47075e167dae60f1c4a683a5d42  P3_V4_PREREG_LOCK.json
514bb3a89dcc53873103b80152f051446c17112d5cc3411ece741a855a6e8b77  P3_V4_LOCK_SHA256.txt
49ae6359e4b6a48aad99b70bce54a28cb31f7b40e0bd5a5b867ffaded9bd8559  p3v4_engine.py
a8618f98eaaa6a00a4a74ce9c8ddc7559854e1046d3475819ff4dbb755067169  01_p3v4_blind_metadata.parquet
e32e440975617a382588eb93cab720f82b14c9dacbf3e23cd28ac9bd94129556  01_p3v4_blind_epoch_photometry_raw.parquet
34b9495ed14d082d3c2372f50ef62b6a5b54dda6cb6f4423b631bdd341a8c283  04_fetch_p3v4_epoch_astrometry.py
f4b44e3367aa26833f97f24bf1717e89e1a81e74e7a2d7849ce510b4fd330fff  04_p3v4_merged_transits.parquet
2c2e7ca1afe7001ef0c93b4ec0c33a4546e630620e19303b231726e2720ba344  04b_p3v4_official_nss_flags.json
408826c3d29148ecc39b742f61f647817c0f19e84780ad169374fe884e583d51  04_unblinded_data_manifest.sha256
c3bd6a932644083ce9f7485882af6c7b5d2d369f21a4b7bc635ff6a96bf51ba0  05_run_locked_p3v4_analysis.py
0036fa3a7ee90033e4b56787d0a0c60c2a6843107f4d7018e16f3a693c4bc215  05_per_star_p3v4.parquet
b323eb80cddab8ca2900dbcef191274b686f06ec3e1e9a6ac7101e308dd897b1  05_profiles_62pt.npz
b764a69143de901f3b419a7aba4bc3c9ad9731c4ce62639ee754f8cdb4d343cf  05_boot_lrts_180x100.npz
ab546198055fa50bb38aa7c0a0e569cf02fbae8194870ffa378041ec23ed47cb  05_locked_p3v4_results.json
7c3a6f324e343f06e6fa93d7a5e23e9fdda27b23ccd924a1eb0c51d63c06aeb1  r1_prereg_claude_opus.md
c07e860cf06f3ec5a20f616ac75946683f493c053ffd6cd70a4547f85acfa9d2  r1_prereg_chatgpt_gpt61.md
b17f4242cfdf0406b62c8c4b20742b24657211622e840c69dd117223710f14a8  r2_audit_claude_opus.md
eaf88c6435774d92c699497149e0b0b054d3463e36ebbc172c421732c926bb72  r2_audit_chatgpt_gpt61.md
73d55827a302d88f81d0403634f8083323012ab8741b9ba91b8ff62de93a5ad0  fig_p3v4_gate4_mechanism_audit.png
```

## PART B — VERBATIM R1 PRE-UNBLINDING REVIEW (CLAUDE OPUS)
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

## PART C — VERBATIM R1 PRE-UNBLINDING REVIEW (CHATGPT `gpt-6.1-sol`)
**Verdict: MAJOR REVISION. Do not lock or unblind yet.** The inspected source contains material implementation and identification gaps; the stated fixes are not sufficient for the five outcome labels.

Scope: static review of only the three permitted files. No astrometry, parquets, lock contents, or external dependencies were inspected or executed. Actual hashes, sample counts, and zero-overlap claims remain unverified.

Apply these **four amendments before locking**:

1. **Correct decision-table parity and make missing evidence fail closed.** In [the runner](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/05_run_locked_p3v4_analysis.py:368), T4b omits the advertised `med_G_ep <= 8.7` restriction. The `med_G_ge_6p0` sensitivity is calculated but absent from `t1_pass`. Missing NSS flags become an empty exclusion set (line 234). Small sensitivity slices return `emp=None`, which T1 can subsequently dereference. Underpowered MW tests return `p=1`, allowing the instrumental branch to pass through missing comparison evidence. **Add the missing cuts and T1 requirement; require complete NSS coverage; require explicit eligibility and valid results for every decision input. Otherwise return `INCONCLUSIVE_OR_CONFOUNDED`.** Publish the lock digest independently: calculating and printing its current hash does not authenticate the lock.

2. **Replace “matched” threshold boxes with a genuinely adjusted comparison.** Shared lower bounds on radius/color and a dominant gate do not match their distributions. Quiet-arm brightness differs substantially; small Miras occupy another brightness/gate regime. Thus this is an observational four-arm design, not an identified factorial experiment. **Freeze a common-support comparison adjusted for continuous `G`, color, log-radius and gate occupancy; apply the same brightness exclusion to both comparison arms. Require adequate support before any mechanism verdict.** Add actual brightness/color controls to T5: `log_sig_al_pred` is zero whenever all retained photometric epochs have `G <= 12`, so it cannot adjust bright-star systematics. Nonconstant `frac_gate4` across Mira80 does not establish within-arm identifiability. Report design rank and residual radius variation after adjustment.

3. **Repair numerical validity before using T5 or W as confirmation gates.** In [the engine](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/p3v4_engine.py:605), the hierarchical integration spacing is approximately **0.0149 dex**, almost three times `tau_min=0.005`; narrow distributions can produce grid-dependent likelihood peaks. Hierarchical fits lack rank handling, and T5 ignores `opt_success`. The W null’s exact `A1=0` face uses one fixed nuisance setting rather than optimizing that face (lines 460–466); `w_valid=True` does not certify successful fitting. **Use adaptive quadrature with a convergence check; remove constant/dependent hierarchical columns; require successful full/null/CI optimizations; optimize the W zero face.** Require sufficient valid CV/W coverage and compare W versus primary on identical stars. Profile improvements over the primary optimum must trigger reconciliation, rather than merely being logged.

4. **Remove causal and absence claims that these gates cannot establish.** `not T4a` does not establish Mira specificity; `not T4b` does not establish radius-only behavior. Neither nonsignificant MW comparisons nor a small-Mira nondetection establish equivalence. Quiet-small giants at approximately 1.15 mas remain physically extended, so their excess cannot uniquely identify a PSF mechanism. Moreover, [the builder](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/01_build_p3v4_blind_sample.py) defines radius as `C√F_mid`, mixing AKARI and scaled IRAS fluxes without validating equal photospheric calibration across quiet giants and Miras. **Rename outcomes as model-conditional observational patterns; reserve specificity/“only” claims for prespecified equivalence tests. Label the predictor a mid-IR flux-derived radius proxy and require an AKARI-only, dust-color-adjusted sensitivity.**

The SVD partial-correlation implementation and explicit primary/profile pure-2D faces are substantive improvements. They do not resolve these remaining blockers.

No files were changed; the read-only restriction also prevented saving the requested project diary.

## PART D — VERBATIM R2 POST-EXPERIMENT AUDIT (CLAUDE OPUS)
# Round-2 referee audit of Study P3-v4

**What I inspected:** I made the four allowed reads: the lock file, the independent lock hash file, the locked results JSON and the runner script. I re-derived every gate from the code and the stored numbers. I could only read the files, not run code, so I did not recompute any SHA-256 hashes. I checked that the hashes match each other across the files, not that they match the bytes on disk. `p3v4_engine.py`, the per-star table and the post-unblinding manifest were outside my four reads and are not audited.

---

## 1. Protocol, integrity and R1-fix compliance

**Integrity (consistent wherever I could check):**
- The lock hash in `P3_V4_LOCK_SHA256.txt` (`8fa407fb…5d42`) matches `verified_sha256.lock` in the results. All five frozen hashes in the lock match the results byte for byte.
- The runner checks the lock first, then the five frozen files, then the post-unblinding manifest, and stops on any mismatch (`05_run_locked_p3v4_analysis.py:225-250`). It also requires all four NSS tables to be present (`:255-256`).
- Counts add up. The arms total 50+50+30+49 = 179. The one dropped star (`2735144236198245376`) is from the Large-Mira arm, which leaves N=49, still above `min_arm_N`=40. NSS flags per arm are 3+2+4+3 = 12.
- Every arm has 5/5 valid CV folds, `cf_dropped`=0, and zero SVD bootstrap rank loss. The determinism figures match the JSON.

**The verdict is honored:** `T1` is False, so the decision code (`:555-566`) can only return `INCONCLUSIVE_OR_CONFOUNDED`. The analysis did not move any thresholds after unblinding.

**Two errors in your summary that the locked logic contradicts:**
1. **T1 did not fail on CV alone.**
   - The full-arm criterion is the lower bound of the CV confidence interval, which must be above 0 (`:486`). The observed bound is −0.763.
   - `slice_ok(..., need_cv_gt0=True)` (`:479`) also requires each slice's CV median to be above 0. All four gated slices fail this: `min_G` −0.279, `accel` −0.296, `ell2` −0.033, `nss_clean` −0.035.
   - So T1 failed on **5 separate CV sub-conditions**. Only the emp_p part of each slice passed. "All 6 sensitivity slices passed" is false under the locked definition.
2. **"Narrow misses" in T4b.** The ratio test missed its threshold by 0.0015 and the common-support test by 0.0076. A miss is still a miss, and the "narrow miss" framing should be removed from the ledger. The AKARI-only test and `mira_akari_dust_adj` are not gate inputs, so calling them "passed" is irrelevant to the verdict.

**Numerical issues that remain:**
- **5 stars where the profile beats the fit (max 0.96 in log-likelihood):** For these stars the profile maximum exceeds the reported optimum of the sum model, even after reconciliation. Their LRT is understated by up to about 1.9. If, as you report, all five are in the Quiet arms (I could not check this without the per-star table), the bias **lowers the Quiet signal**. That favors the Mira-over-Quiet contrast and works against the PSF trigger and T4a. The matched-optimizer bootstrap only partly offsets it.
- **`tau_dex` stuck at its floor of 0.005 in all four hierarchical fits:** The extra between-star scatter has collapsed to the boundary. The γ p-values (around 1e-6) therefore come from a model with no extra heterogeneity, so they are probably **too optimistic**. Treat them as upper bounds on significance.
- **The "1-to-1 lock/code parity" claim is overstated.** Several cuts are written directly into the code rather than read from `lock["thresholds"]`. These are `tau_min`, `n_quad`, the hierarchical-fit quadrature tolerance of 0.05, the ≥25 transit and gate counts, and the overlap windows (G 6.0/7.0/8.7, BP−RP 4.8/4.6, θ ≥ 1.70). They are still frozen because the runner's hash is in the lock, so this is a labeling problem, not a breach.
- **Common-support pool uses a different color cut.** It uses BP−RP ≥ 4.6 (`:427`) while the T4b MW cells use 4.8. This was locked as written, but it is an inconsistency.
- **Minor:** the determinism self-test covers only 3 stars at B=20. The emp_p values hit the Monte Carlo floor of 5e-5, so Z values above about 4 are not well resolved.

## 2. What P3-v3 and P3-v4 together settle

**Settled, within stated limits:**
- **A uniform Gate-4 × extreme-red PSF floor at the Miras' level is disfavored.**
  - Quiet-Small has a median σ2D of 0.085 mas. QL vs QS shows no difference (p=0.18), while ML > QS is clear (p=1.4e-4).
  - However, Quiet-Large is **not a clean null**. Its emp_p is 0.0033 (summed-LRT p = 0.0011), which passes the T4a emp threshold, and its median σ2D is 0.143 mas.
  - So a smaller instrumental excess in bright Gate-4 giants is still plausible. Failing to trigger T3 (which needs a median of at least 0.25 mas) does not rule out PSF contributions in general.
- **Catalogued companions are not driving the excess.** The NSS-clean slice (N=46) gives Z=+6.12. This rules out only catalogued NSS, variability-induced-motion and resolved-pair sources.
- **Linearity in `col_span` is only partly cleared.** The SVD partial ρ is −0.002 (p=0.99). But in `large_mira_50_only`, `col_span` is −0.193 (p=0.044) and **`G_span` is +0.223 [+0.011, +0.486] (p=0.040)**. The amplitude-confound check only tested `col_span`. The photometric-amplitude covariate is nominally positive and was never gated.
- **Mira vs Quiet Gate-4 giants:** Miras are consistently higher in the median (0.52 vs 0.125 mas in the matched cell), but the effect **did not meet the locked criteria** (2 of 5 failed). The radius proxy holds up better than Mira status on common support (ρ = +0.31, p = 7e-4, vs ρ = +0.22, p = 0.018). Even so, the Quiet-only radius partial is not significant (ρ = +0.14, p = 0.17).

**Still unresolved:**
- **The main contradiction:** a strong in-sample excess (emp Z = 6.3) gives **no gain in whole-visit cross-validated prediction** for the full arm or for any slice. The test cannot tell apart an unpredictable stochastic photocenter, visit-level systematics, and overfitting.
- **The excess is not specific to σ2D.** Δρ does not separate it from along-scan jitter or from A1. σ2D could be general extra noise rather than sky-plane photocenter motion.
- **No mechanism can be chosen.** Convection boosted by pulsation, asymmetric dust scattering, uncatalogued companions, and bright-star calibration tied to `G_span` are all still compatible with the data. The dust term (r25_12, p=0.69) is only a weak test, with N=71.
- **The small-Mira null (T2) does not separate radius from gate.** That arm has 1 of 30 stars dominated by Gate 4 and a median G of 10.6, so it confounds gate and magnitude with size.
- **The θ_R ≥ 2.0 mas split is post-hoc.** The 2.0 mas cut comes from P3-v3, which makes it more defensible. But its CV lower bound (+0.052) is marginal, and the Quiet comparison at θ ≥ 2.5 is not matched on G. It can generate hypotheses for a future study, nothing more.

## 3. Final verdict and ledger entry

**I accept the locked verdict: `INCONCLUSIVE_OR_CONFOUNDED`.**

- **Ledger classification:** `P3-v4 | INCONCLUSIVE_OR_CONFOUNDED | REPLICATION_NOT_ACHIEVED (T1 failed out-of-sample) | MECHANISM_UNRESOLVED | no change to evidence tier`.
- **Maximum claim allowed:** "In a fresh Gaia DR4 sample, large-angular-size Miras show in-sample excess epoch-astrometric residual variance over a 1D model. Its median is higher than in color- and magnitude-matched quiet Gate-4 red giants. The excess gives no out-of-sample predictive gain under whole-visit cross-validation, does not separate from along-scan jitter or A1, and is not attributed to any physical mechanism." Do not use the words "detected", "replicated", "photocenter wander" or "convection" as findings.

## 4. Required caveats (verbatim)

- *"The locked replication test (T1) failed on five separate cross-validation sub-conditions; in-sample significance has no out-of-sample predictive support."*
- *"The between-star scatter in all hierarchical fits sits at its floor (τ = 0.005 dex), so the reported γ p-values are likely overstated; five stars have unresolved profile-over-optimum gaps of up to 0.96 in log-likelihood."*
- *"The σ2D excess is not component-specific against along-scan jitter or A1, and quiet Gate-4 giants with large radius proxies show a nominal excess of their own (p = 0.0033), so instrumental contributions are not excluded."*
- *"G_span is nominally positive within large Miras (p = 0.040) and was not gated; an amplitude or bright-star calibration confound remains open."*
- *"The θ_R ≥ 2.0 mas split was done after unblinding and can only generate hypotheses; it does not change the locked verdict."*

**Quantum labeling check:** The lock and the results both declare `strictly_classical: true` and `quantum_claims: 0`. The only mention of "quantum" in the runner is the disclaimer "ZERO QUANTUM LABELING". I found **0 quantum claims** in the three text files I read. The engine was not inspected.

## PART E — VERBATIM R2 POST-EXPERIMENT AUDIT (CHATGPT `gpt-6.1-sol`)
**ACCEPT LOCKED VERDICT: `INCONCLUSIVE_OR_CONFOUNDED`.** P3-v4 contains substantial observational evidence, but fails its confirmatory decision rule. “Narrow misses” do not change that result.

1. **Protocol, integrity and R1 compliance**

The four permitted inspections support the recorded verdict. Independently recomputed SHA-256 values match the supplied lock digest and frozen runner digest. The results record successful verification of the remaining frozen inputs and unblinded manifest; those underlying files were outside this inspection scope. Hash agreement establishes consistency, not independent proof of pre-unblinding chronology or official-data provenance.

The R1 amendments are represented in the lock, runner and reported diagnostics. **I cannot certify “ALL amendments cleanly implemented”:** the engine, fetcher and underlying coverage evidence were not inspected, and profile reconciliation remains imperfect.

A material correction to the supplied narrative: **T1 fails more than aggregate CV.** The runner requires an aggregate CV confidence lower bound above zero, plus positive CV point estimates in four mandatory slices. All four fail: minimum-G, acceleration, timescale and NSS-clean. Their empirical-p gates pass; their CV gates do not. T4b and T5 also correctly remain false.

Numerical qualifications remain:

- Five residual `prof > ll` cases, maximum `0.961727`, are an unresolved optimization-consistency issue. Their reported confinement to Quiet arms matters because Quiet comparisons are central.
- All four hierarchical fits hit `tau=0.005`. Successful optimization and quadrature agreement do not establish robustness to this variance boundary; coefficient intervals and LRT p-values remain working-model results.
- Zero jitter, full CV-fold retention and zero reported SVD rank loss are favorable diagnostics. Repeatability does not establish statistical correctness.

The “all thresholds from lock” description is also broader than the implementation: several selection, CV and numerical constants remain literal in the runner. This does not demonstrate post-unblinding alteration.

2. **Scientific synthesis**

Relative to the supplied P3-v3 history, P3-v4 adds fresh-star evidence and directly relevant Quiet controls. It **weakens a uniform Gate-4 × extreme-redness artifact as the sole explanation**: Quiet-small amplitudes are low, while several restricted Mira–Quiet contrasts are substantial. It does **not** eliminate PSF/calibration effects, particularly effects interacting with variability, brightness or observing conditions.

The within-large-Mira `col_span` test finds no positive adjusted monotonic association (`rho≈−0.002`, CI approximately ±0.286). That weakens a simple colour-amplitude explanation. It establishes neither linearity nor absence of nonlinear, phase-dependent or measurement-error effects.

The NSS-clean result shows that **catalogued flagged sources do not solely drive the fitted excess**. It does not exclude uncatalogued companions or unrecognized multiplicity.

The Mira–Quiet Gate-4 giant contrast is meaningful supporting evidence: matched amplitudes are approximately `0.523` versus `0.125 mas`. Nevertheless, normalized-amplitude and common-support criteria fail their locked thresholds. Formal confirmation of the composite Mira-specific claim is therefore absent.

The supplied post-hoc radius split suggests heterogeneity and motivates a fresh preregistered test. It neither rescues T1 nor independently replicates a selected threshold. P3-v3 artifacts and that exploratory split were not independently inspected here.

**Mechanism remains unresolved:** pulsation-amplified convection, asymmetric dust scattering, uncatalogued companions and high-amplitude `G_span` calibration effects remain viable. Dust-colour adjustment does not measure scattering asymmetry; covariate adjustment does not remove every calibration interaction.

3. **DDRA disposition**

Recommended ledger classification: **`INCONCLUSIVE_OR_CONFOUNDED` — completed preregistered study; confirmatory criteria failed; supporting model-dependent observational associations.**

Claim ceiling: **fitted excess and radius-proxy associations in the sampled Miras, with suggestive matched Quiet contrasts.** No confirmed physical mechanism, clean Mira specificity, universal radius law or predictive replication.

4. **Mandatory caveats — retain verbatim**

- “The locked confirmatory verdict is INCONCLUSIVE_OR_CONFOUNDED.”
- “The mid-IR predictor is a flux-derived radius proxy, not an independently measured photospheric radius.”
- “AMP_CONFOUNDED=False does not establish absence of amplitude-related calibration confounding.”
- “emp_Z is a standardized simulation statistic, not Gaussian discovery significance; p≈5×10⁻⁵ is the 20,000-draw Monte Carlo resolution floor.”
- “The post-unblinding radius split is exploratory and cannot amend the locked verdict.”

**Quantum labeling check:** inspected lock and results declare `strictly_classical=true`, `quantum_claims=0`; no quantum claim was identified in the inspected material.

No files were modified. The requested project diary could not be persisted under read-only access.
