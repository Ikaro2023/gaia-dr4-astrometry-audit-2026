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