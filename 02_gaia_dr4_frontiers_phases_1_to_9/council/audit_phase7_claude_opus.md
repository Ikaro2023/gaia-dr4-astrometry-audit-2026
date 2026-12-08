# Phase-7 referee report (read-only)

**Bottom line:** Q1 is a conditional YES. Q2 is NO: it stays PROVISIONAL. For Q3 I could check only what can be read from the files. I could not run `git diff`, compute SHA-256 hashes, or replay the parquet files, because I had no shell access. Any promotion therefore still depends on someone running those checks.

**What I read:** both standalone lock files, `MANIFEST_P7.sha256`, both results JSONs, all of `scripts/51_…zp_v3.py`, the selection and blacklist code in `scripts/50_…qualified.py` (lines 225–360, plus the clause-evaluation lines found by search), and the Phase-6 blue-bridge construction in `scripts/46_p6_blue_faint_bridge_zp_v2.py`.

---

## Q1 — `gaia_dr4_aenfree_eccentric_epoch_search_v4`: **YES, conditional on Q3 being verified by someone who can run it**

Every V1–V5 number in the dossier matches `results/p7_v4_8th_holdout_qualified.json`, and each one meets its threshold in `PHASE7_V4_STANDALONE_LOCK.json`:
- V3 false-positive rate: 2/300 (upper 95% bound 2.40%), q99 = 14.46, below the 16.0 threshold.
- V4 pooled recovery power: 167/169.
- V5 recall: 51/51.

The code applies the LPV veto to both samples (`scripts/50_…py:319-326`, `:339-344`). The blacklist assert (`:352`) checks the drawn sample against seven prior trial files.

**Problems the claim wording must reflect:**
1. **V5 does not test the blind envelope.** Only 1 of the 51 known orbits has `ruwe_asa < 1.20` (`also_ruwe_lt1p2_N: 1`). The lock does not require this, so V5 passes. In practice, though, recall is shown on high-RUWE Gaia orbits that the blind filter would exclude. These are Gaia's own pipeline solutions from the same epoch data, so the test checks self-consistency, not independent truth.
2. **The dossier overstates the V6 follow-up.** It calls `1214265599078756224` "RV-supported", but its `rv_renormalised_gof` is NaN. An RV error of 5.75 km/s at G = 15.86 is ordinary and says nothing about binarity. The star is also a `SOLARLIKE` variable. The correct count is **1 of 7** RV-supported, not 2 of 7.
3. **Crowding is a likely cause of the unexplained triggers.** Three of the four unexplained triggers have optical neighbours within 5″: 2.62″, 2.30″ (at b = 1.7°), and 2.55″ (two neighbours). `279006199447124736` also has `ipd_ha = 0.116`, close to the 0.15 cut. The IPD cut does not remove companions at 2–4″.
4. V1 gives std(z) ≈ 0.75–0.81. That is inside the lock band but shows the inflated errors are about 25% too large, so the trigger is conservative.
5. The blind sample takes the first 24 or 12 stars per pixel sorted by `source_id` (`:326-334`), not a random draw. That makes it spatially clustered within each pixel.
6. Methods v1 through v4 were tested on eight holdouts in turn. That is optional stopping and must be disclosed.

**Mandatory claim-boundary caveat (verbatim):**
> "v4 is a calibrated blind eccentric-epoch *trigger*, QUALIFIED only within G∈[8.5,16.0], P∈[10,400] d, unified ASA ipd_ha<0.15 & ipd_mp≤2, non-LPV, ruwe_asa<1.20, k_sys=1.33, ΔBIC_ecc≥16. Its recall was demonstrated on Gaia NSS orbits that are overwhelmingly RUWE≥1.2 (N=1 inside the blind RUWE envelope in this holdout). Triggers are candidates, not confirmed companions: in the 8th holdout only 1/7 has RV support, and 3/4 unexplained triggers have neighbours within 5″. The method was selected after eight sequential holdouts (v1→v4)."

---

## Q2 — `gaia_dr4_bright_red_zp_chain_v3`: **NO, remain PROVISIONAL**

All four gates evaluate to `True` as coded. However, the gates do not measure what the dossier says they establish.

1. **The "LMC Blue-MS" sample is mostly not blue main-sequence stars.** The two colour bins fully inside [0.15, 1.15] hold only 623 + 704 = 1,327 of the 5,537 stars (`lmc_faint_chromatic_6bins`). Most of the rest lie in [1.0, 1.15]. At G ≈ 19 and the LMC's distance, those are red-clump and RGB stars. Z2 therefore compares a WD-dominated blue sample with a red-clump-dominated sample, which mixes up colour and stellar type. Within the LMC sample itself, parallax depends on δν_eff at **5.2σ**, so this composition difference matters. The closest colour-matched bin, [0.2, 0.6), gives −14.02 ± 5.21. Against the WD bridge (−4.77 ± 3.17) that is a difference of about +9.3 ± 6.1 μas. Its uncertainty would **fail Z2's `se_diff ≤ 4.5` precision requirement**.
2. **Z3 is weak, and part of it is not new.**
   - The LMC intermediate parallax is 23.04 ± 0.20 against 20.16. That is a +2.88 μas offset, about 10–14σ on the statistical error alone. It passes only because the 5.85 μas floor is added.
   - The six field means (21.3–25.6 μas, each with se ≈ 0.4–0.85) disagree strongly with each other, so the pooled ±0.20 understates the real uncertainty. The *differential* field-by-field bridges are mutually consistent (χ² ≈ 5 for 5 dof), which is a genuine positive result.
   - The foreground cut keeps stars by their parallax and is centred on 20.16 itself (`51_…py:149`). That is mildly circular for an absolute check against 20.16.
   - The sky-stability half of Z3 reuses the Phase-6 z-value (`:264`). It is not a new measurement.
3. **Z4 has little discriminating power and is not new.** The EB and VLBI benchmark values are loaded from Phase-6 results (`:259-260`). The pass window is roughly ±32 μas (2.5 × hypot(8.28, 9.61)). The LMC-MS variant is never compared against VLBI.
4. **Z1's "audited cleanly" check is trivial.** It is coded as `len(counts) > 0` (`:310`). The `{95: all}` result is real, but the gate could not have failed on it.
5. The new information in ZP-v3 is the LMC bridge alone. The QSO node and the bright-WB step are reused from Phase-6 and Phase-4.

**Caveats that must stay attached if this is cited:**
> "ZP-v3 remains PROVISIONAL. The LMC faint comparison sample in BP−RP∈[0.15,1.15] is dominated by [1.0,1.15] red-clump/RGB stars, not blue MS, so Z2 is not a colour-matched WD-vs-MS test. The colour-matched [0.2,0.6) bin deviates (Mid−Bin = −14.02±5.21 μas) and does not reach the ≤4.5 μas precision. LMC parallax correlates with δν_eff at 5.2σ. All LMC results come from one sky region, and the LMC absolute offset (+2.88 μas, about 10σ statistically) is reconciled only through the 5.85 μas floor. The Stassun+2016 EB anchor depends on a 3.5-MAD clip and the bolometric calibration, and is inherited from Phase-6 along with the VLBI anchor. All H₀ values are sensitivity figures only, not measurements."

**What would justify promotion:** a fresh lock that requires a colour-matched (or δν_eff-matched) LMC comparison with se ≤ 4.5 μas, plus at least one non-LMC WD-free check, such as the SMC or WD-free all-sky blue-MS wide binaries.

---

## Q3 — Filesystem verification

**Verified by reading files:**
- `MANIFEST_P7.sha256` has 18 entries.
- The script hashes in the manifest match the `frozen_script_sha256` entries in both lock files: scripts 50 and 51, `dr4_lib.py`, and `p3_epoch_engine.py` (`42f12af7…`).
- The lock files contain exactly the criteria the dossier quotes.
- Every dossier number for V1–V5 and Z1–Z4 matches the results JSONs.

**Not verified (this needs a shell):**
- The `git diff 2058e87` 0-byte claim.
- Whether the files on disk actually match the 18 manifest hashes. I only checked that the manifest and lock files agree with each other.
- The 2,901-star blacklist count.
- Bit-exact replay of `p7_v4_8th_all_trials.parquet` and `p7_v4_8th_inflated_calib_per_star.parquet`.
- Recomputing the ZP-v3 JSON.

**Provenance problem:** the session-start git status shows `data/` and `figures/` as untracked. So **9 of the 18 manifest entries** (7 parquet files and 2 figures), including the archived transits needed for replay, are not under version control. Only the manifest hash protects them. They should be committed (or archived somewhere immutable) before either method is promoted.
