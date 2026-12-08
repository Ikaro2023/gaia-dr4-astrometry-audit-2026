# Phase-6 Independent Audit: Rulings

**Scope note:** I ran no commands in this review. These rulings rest only on the numbers in the dossier. Question 3 is therefore **not verified** by me; the commands to verify it are below.

---

## Question 1: `gaia_dr4_aenfree_eccentric_epoch_search_v3`

**Ruling: YES, promote to `QUALIFIED`, only within the exact locked envelope and with the mandatory caveat below.**

**Why YES:**
- The 7th holdout was pre-registered before execution and the locked scripts show a 0-byte post-lock diff.
- The sample is disjoint from all prior stars, covers 12 of 12 pixels, and passed all 5 locked clauses.
- The non-confirmatory pooled result across the 5th, 6th and 7th holdouts (17/1,379 = 1.23%, u95 1.97%; nulls 12/900 = 1.33%) supports a calibrated false-alarm rate. It does not depend on any single holdout.

**Concerns that must be carried in the caveat, not dropped:**
1. **Optional stopping.** This is the third confirmatory attempt. The 5th passed, the 6th failed, the 7th passed. Repeating confirmation after a failure raises the chance that a pass happens by luck. The pooled 3-holdout numbers reduce this concern but do not remove it.
2. **The failure from the 6th holdout recurred; it was not resolved.** Option B returned to the two coarse strata. In the 7th holdout, the diagnostic `[11.0, 12.5)` sub-band again gave 3/126 (u95 6.77%). Combining 6th and 7th gives 6/252 = 2.38%, with Wilson u95 ≈ **5.10%**. That still exceeds the 5.0% per-band bar. The locked criteria passed because the stratification is coarser, not because this band became clean.
3. **Few triggers are companions.** Of 17 triggers, only 3 are supported binaries; 11 are LPV/Mira/AGB stars. The pipeline is qualified as a **calibrated blind trigger with a bounded false-alarm rate**. It is not qualified as a companion detector.

**Mandatory verbatim caveat:**

> "`v3` is QUALIFIED solely as a blind eccentric-epoch trigger with a calibrated false-alarm rate within its exact locked envelope (`G ∈ [8.5, 16.0]`, `P ∈ [10, 400] d`, unified non-NULL ASA IPD `ipd_ha < 0.15` & `ipd_mp ≤ 2`, `ruwe_asa < 1.20`, `n_tr ≥ 30`, `k_sys = 1.33`, `thr = 16.0`, frozen `p3_epoch_engine.py` SHA `42f12af7…`). Qualification follows a third confirmatory attempt: the 6th holdout FAILED its locked 3-way per-sub-band V2 criterion, and the `[11.0, 12.5)` sub-band re-exhibited 3/126 (u95 6.77%) in the 7th holdout, combined 6/252 (u95 ≈ 5.1%), above the 5% per-band bar. Between-holdout homogeneity is marginal (χ² p = 0.066). Of 17 blind triggers across 1,379 stars, 11 are LPV/Mira/AGB stars, 3 are non-LPV spectroscopic binaries, 1 is a 180 d scan-law alias, and 2 are unexplained. Triggers MUST NOT be reported as companion detections without external confirmation, and the trigger set is LPV-dominated at `G ≈ 8.5–12.5`. The 7th-holdout matched-null sample `q99(ΔBIC_ecc) = +18.23` exceeds the threshold of 16.0, so the threshold does not correspond to a 1% per-star false-alarm rate. V3 passed on FPR = 2.00% (u95 4.29%). V5 known-orbit `P_ex<5%` was 87.0%, just above the 85% gate and below the 5th (95.1%) and 6th (96.1%) holdouts."

**Recommendation:** Before any population-level use, pre-register an LPV veto (`phot_variable_best_class == 'LPV'`) as a future locked clause. Do not apply it retroactively.

---

## Question 2: `gaia_dr4_bright_red_zp_chain_v2`

**Ruling: CONFIRMED. It MUST remain strictly `PROVISIONAL`.**

Reasons:
- Z1 failed (69 < 80), so `ALL_4_GATES_PASS = False`.
- The pre-registered 5p/6p split was never performed because of the `pseudocolour` flag bug (2,378/2,378 flagged 6p). That is an unexecuted locked analysis, not a minor deviation.
- 92.6% of secondaries are white dwarfs. The Blue-MS cross-check (±29.4 μas) cannot detect a WD-specific offset of about 10–25 μas.

**(a) Claim boundary on the Phase-4 Chain A (+41.1 μas) artifact:**

> "A direct, zero-colour-extrapolation blue bridge at QSO colour gives `zp_off = +13.06 ± 8.28 μas`. This is consistent with Phase-4 Chain B (+0.30σ) and in 2.31σ tension with Chain A. It is **evidence**, not proof, that Chain A's offset arose from linearly extrapolating the red M-dwarf bridge to QSO colour. The result is **conditional on WD-dominated secondaries sharing the parallax zero-point of main-sequence stars and QSOs at that colour**, which remains untested at the required precision (Blue-MS overlap N = 42, ±29.4 μas)."

Do not say "eliminated". The colour extrapolation was replaced by a change of population, and that change has not been validated.

Two further limits on the chromatic profile:
- The `[1.5, 2.0)` bin (−20.07 ± 5.77) and the hinge model (Δχ² = 4.80, p = 0.028) appear to be post hoc. They must be labelled exploratory and must not be used to set the zero-point.
- The H₀ values are sensitivity figures only, not H₀ determinations.

**(b) Claim boundary on the Stassun+2016 EB validation:**

> "45 IPD-clean detached EBs (median `G = 9.04`, the Cepheid magnitude range) give `DR4_corr − plx_EB = −3.58 ± 9.61 μas`. This is consistent with the v2 primary (0.75σ), with Chain B, and with zero. It disfavours Chain A at about 2.4σ, an independent non-Gaia result. It **cannot distinguish v2 from Chain B** (they differ by 2.6 μas against a 9.6 μas error). EB parallaxes depend on surface-brightness and bolometric calibrations, and the 3.5-MAD clip (54 → 45) must be disclosed. Groenewegen (2021) VLBI/HST (±51 μas) is uninformative."

---

## Question 3: Filesystem verification

**Status: NOT PERFORMED.** I executed no commands in this review, so I cannot attest to the diff, hashes, overlap or replay.

**One finding from the workspace snapshot:** `data/`, `figures/` and `manuscript/` are **untracked** in git. That means `data/p6_v3_7th_consumed_transits.parquet` is not git-committed. Its integrity rests entirely on whether it appears in `MANIFEST_P6.sha256`, so confirm that first.

Commands to run (Bash):

```bash
# 1. Post-lock diff on locked scripts (expect empty output)
git diff 6d0e670 -- scripts/45_* scripts/46_* scripts/p3_epoch_engine.py scripts/dr4_lib.py | wc -c
sha256sum scripts/p3_epoch_engine.py   # expect 42f12af7…e7e2

# 2. Manifest (expect 17/17 OK); confirm the consumed-transits parquet is listed
sha256sum -c pre_registration/MANIFEST_P6.sha256
grep -c . pre_registration/MANIFEST_P6.sha256
grep consumed_transits pre_registration/MANIFEST_P6.sha256

# 3. Blacklist overlap, then 4. offline replay from the transit archive
#    (point to the actual blacklist file and the replay entry point in scripts/45_*)
```

I can run these and report actual outputs (pass or fail) if you want. Q3 should not be signed off until that is done.
