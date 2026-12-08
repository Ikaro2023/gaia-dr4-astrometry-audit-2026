# Referee ruling: Phase-9 `gaia_dr4_bright_red_zp_chain_v5`

The method must stay `PROVISIONAL`. Gate Z2 failed (−2.66σ against the locked 2.5σ limit), and I recomputed that failure from the results file. Of the three findings, (a) and (b) can be reported with the narrower claims set out below. Finding (c) is real as a tension (about 3.1σ, not "3.1–3.4σ") but cannot be called chromatic or population-driven. On Q2, I could not run git, SHA-256 or Python. What I could check by reading files is consistent with the dossier, but it does not replace the shell checks. I also found a portability defect and several places where the dossier says more than the files support.

**How I checked.** I used only Read, Glob and Grep. I did not run `git diff`, `sha256sum`, `git cat-file`, or Python. Every "verified" below means checked by reading or searching files. Anything that needs a shell is marked **NOT VERIFIED**.

---

## Q1 — Governance and scientific validity

### Governance: `PROVISIONAL` is required
I recomputed every gate from `results/p9_zp_v5_blind_replication_qualified.json` using the logic in `scripts/60_p9_zp_v5_blind_replication_qualified.py:945-977`:
- **Z1:** all numeric thresholds are met. The smallest QSO pixel has N=1,936.
- **Z2:** fails on exactly one of its four tests. 8-New-GC − LMC_New = −3.188 − 2.910 = −6.098 ± √(1.998² + 1.123²) = −6.10 ± 2.29, so |z| = 2.661 ≥ 2.5. The other three tests give z = −0.45, −2.23 and +0.91.
- **Z3, Z4, Z5:** pass with the values the dossier quotes.

The lock (`PHASE9_ZPV5_STANDALONE_LOCK.json:5`) requires all five gates to pass. The method therefore stays `PROVISIONAL`, with no discretion.

### (a) DR4-QSO zero-point (+1.03 ± 0.57 μas) vs Milliquas (−6.59 ± 3.10 μas)
**What holds up:**
- The base-pixel split is correct. `step = 1<<59` matches Gaia's source_id encoding (HEALPix level 12 sits in the bits above 2³⁵, so the base pixel is source_id >> 59).
- The `MOD(source_id,10)=0` thinning is effectively random.
- The pooled mean (+0.99), the pixel-weighted mean (+1.03) and the equal-weight mean (+1.14 ± 0.68) agree, and χ²/dof ≈ 1.

**Limits on the claim:**
1. **Contamination.** The DR4 sample is selected by Gaia's own classifier (P > 0.99, `flags_qsoc=0`), not by spectroscopy. Any leftover stars have positive parallax, so they push z_QSO upward. That is the same direction as the DR4 − Milliquas difference. Nothing in the script measures purity.
2. **The northern-skew explanation is untested.** At G = 18.11 the difference is 7.69 ± 3.16 μas (2.4σ); at G = 18.78 it is 1.8σ. The script never restricts the DR4 sample to the Milliquas footprint, so "Milliquas northern skew" is a hypothesis, not a finding.
3. **"Balanced" overstates it.** Every pixel is populated, but the IVW combination still weights pixels by N. Only the equal-weight mean is sky-balanced.
4. **Wrong pixel range in the dossier.** The dossier gives "1,936–8,469 per pixel", but the JSON's largest per-pixel N is **8,174** (pix 2, after clipping). The 8,469 figure appears nowhere in the results.

### (b) Floor-free Magellanic closure (LMC +0.14σ, SMC +0.93σ) and Mid-tier foreground stability
**What holds up:** the arithmetic matches the JSON exactly (gaps +0.31 ± 2.21 and +3.69 ± 3.98).

**Limits on the claim:**
1. **The closure doesn't test the bridge.** The gap equals (Mid − EB) − (z_QSO + Mid − Faint), so the Mid term nearly cancels and the gap ≈ Faint − EB − z_QSO. It is a direct check of the faint tier against the eclipsing-binary (EB) distance and local QSOs.
   - The cancellation is imperfect: Mid uses an equal-weight field mean (`:695`), while the bridge is weighted by inverse variance and dominated by LMC-NNW.
   - The shared Mid covariance is ignored (`:783`, `:791`). This slightly overstates the SE, most for the SMC (Mid inter-field SE = 1.60).
2. **Low precision.** The LMC result is consistent within about ±4.4 μas (2σ) and the SMC within about ±8 μas. It is not evidence of zero spatial systematics below ~1°.
3. **"Local" patches are wide and overlap.** They are 12° in radius (~450 deg²). The LMC and SMC centres are ~20.7° apart, so the two patches overlap and can share QSOs (the deduplication is per patch).
4. **Geometry.** The EB distances refer to the cloud centres, while the fields lie on rings at 4.8° (LMC) and 2.3° (SMC). LMC inclination and the SMC's depth along the line of sight are not modelled. The equal-weight field average cancels these only to first order.
5. **The foreground ablation is weak.**
   - The "< 0.15 μas" figure is an aggregate. Individual GC shifts reach +1.96 (M71), +1.15 (M10) and +1.04 (NGC6541) μas.
   - The tight-PM sample is a subset of the base sample, and the 3.5×MAD clip already removes obvious foreground stars.
   - **Most importantly, only the Mid tier is ablated. The faint tier, where field contamination is most likely, is never tested.**

### (c) Replicated split between LMC blue MS and GC dwarfs (−3.48 ± 1.11 μas)
- I confirmed the Phase-8 inputs in `results/p8_zp_v4_multihemisphere_qualified.json`: 7GC −1.2505 ± 0.8972 and LMC +1.4160 ± 0.8885, giving −2.67 ± 1.26.
- The combined inverse-variance result is **−3.48 ± 1.11, z = −3.13. "3.4σ" is not supported by any stored number.**

**Limits on the claim:**
1. **The combination was chosen after the fact.** Neither the P8+P9 combination nor a discovery threshold was pre-registered. Z2 contains four tests, so the chance of the largest |z| reaching ≥ 2.66 under the null is roughly 3%.
2. **The two phases aren't like-for-like.**
   - P8 LMC used observed BP-RP [0.15, 0.90] (median 0.269) and P8 GC used turnoff MS.
   - P9 uses dereddened pure blue MS and M_G0 > 3.8 dwarfs.
3. **The tension points to LMC_New, not to colour.** WB − 8GC is −0.45σ, while both comparisons that involve LMC_New are at −2.2σ or beyond. The SMC blue MS (same colour as the LMC sample) cannot tell the hypotheses apart (±3.26).
4. **It is a difference of differences with several confounders.**
   - Faint colour.
   - Faint G, about 0.3–0.5 mag apart.
   - Mid-tier colour and magnitude windows.
   - Crowding: GC annuli vs the outer LMC disk.
   - Scan-law geometry: the LMC sits near the south ecliptic pole.
   - The colour terms in `tentative_parallax_bias`.
5. **The GC average is uncertain.**
   - χ²/dof = 2.38 with k = 8, driven by M22 (−10.5 ± 2.9) against NGC3201 and M55 (≈ +1.2).
   - Inflating the SE by √χ² with 7 degrees of freedom understates the tail: a Student-t₇ gives p ≈ 0.03 for |t| = 2.66, against 0.008 under a normal.
   - The two lowest-latitude clusters (M71, M22) give the two most negative values. That fits faint-tier disk-dwarf contamination, though it does not prove it, and Z3 does not test the faint tier.

### Other points
- **The primary ZP-v5 chain is built on bridges that Z2 rejected.** It combines three bridges with χ²/dof = 3.66. Its zp_off (+0.61) should not be quoted as a v5 result. Across the four chains, zp_off ranges from +0.61 to +14.16 μas, so the choice of chain matters more than the measurement errors.
- **Z5 has little power.** The EB benchmark has SE ≈ 10–12 μas and VLBI ≈ 20 μas, so roughly any zp from −20 to +30 μas passes.
- **The P7↔P8 "sampling fluctuation" isn't one.** An ADQL `TOP` without `ORDER BY` does not return a random subsample; it is likely ordered by storage or source_id, which means spatially clustered. The 2.78σ difference may be real spatial structure. The code also never checks the "excluded by PM/odd_win" reason; it only tests membership (`:535-536`).
- **Parts of the "pre-execution" script were already run before the lock.** `scripts/60:554` contains result values hard-coded as literals ("601/625", "+2.78s", "+58.9+-25.4", "−0.78 uas"). They match the output exactly, so that section ran before the script was locked. It uses only non-blind P7/P8 data, so this doesn't break blindness, but "pre-execution" should be worded as "before execution on the Phase-9 blind data".
- **One docstring claim isn't implemented.** The docstring (`:41`) promises "exact shared-Mid covariance propagation in colour-reweighted estimators", but P9 has no such code.
- "0% red clump" holds by construction of the colour cut; it is not a measured fraction.

### Caveats that must appear verbatim if any of this is reported
1. "`gaia_dr4_bright_red_zp_chain_v5` failed pre-registered gate Z2 (8-New-GC − LMC-New = −6.10 ± 2.29 μas, −2.66σ vs. locked |z| < 2.5) and is PROVISIONAL; no ZP-v5 chain value is a qualified zero-point."
2. "The primary ZP-v5 chain combines bridge estimates that the pre-registered compatibility gate rejected (χ²/dof = 3.66); the four chain variants span +0.6 to +14.2 μas and the chain-choice systematic exceeds the quoted measurement error."
3. "The Gaia DR4 QSO zero-point (+1.03 ± 0.57 μas) uses Gaia-internal QSO classification without spectroscopic purity validation; residual stellar contamination would bias it positive. The 2.4σ difference from the Milliquas sample is not attributed to any specific cause."
4. "The floor-free Magellanic closure is effectively a faint-tier-vs-EB-vs-local-QSO consistency check at ±2.2 μas (LMC) and ±4.0 μas (SMC) precision over 12°-radius QSO patches; it does not constrain sub-degree spatial systematics and does not model LMC inclination or SMC line-of-sight depth."
5. "Foreground ablation was applied to the Mid tier only; faint-tier field contamination was not tested."
7. "The −3.48 ± 1.11 μas (3.1σ) GC-dwarf vs LMC-blue-MS bridge difference is a post hoc combination of two non-identically defined measurements; it is an unexplained inter-bridge tension, not a demonstrated chromatic or population-dependent parallax bias."
8. "All SH0ES H0 numbers are fixed-ZP sensitivity figures only, never standalone H0 measurements." (from the lock)
9. "Quoted absolute ZP uncertainties remain conditional on the adopted 5.85 μas ESA DR4 spatial covariance floor." (from the lock)
9. "Adaptive development history (ZP-v1 → ZP-v5) remains explicitly disclosed; external EB/VLBI benchmarks (σ ≈ 10–20 μas) have negligible power at the few-μas level." (combined from the lock and this audit)

---

## Q2 — Provenance

| Claim | Status | Basis |
|---|---|---|
| `git diff 5f5151b` = 0 bytes on the 12 locked assets | **NOT VERIFIED** (needs a shell) | Partial evidence only. The 12 hashes frozen in the lock are identical, string for string, to the 12 matching `MANIFEST_P9.sha256` entries (checked by eye, all 64 hex characters each). The session-start git status shows no modified tracked files. Neither proves that HEAD matches 5f5151b. |
| 21/21 working-tree SHA-256 | **NOT VERIFIED** | The manifest is written by `scripts/61:199-203` as SHA-256 of working-tree bytes. I cannot recompute the hashes. |
| 21/21 "Git blob SHA-256" | **NOT VERIFIED; not produced by any committed script** | No committed script computes blob hashes. `scripts/62` (untracked) only *asks* auditors to do it. |
| 21/21 git-tracked | **Verified by file read (indirectly)** | All 21 paths appear as plaintext in `.git/index`. Status showed only `??` entries, so they are committed. Note that `.gitignore:2` ignores `data/*.parquet`, so the 15 parquets must have been force-added. |
| LF line endings | **Verified for the 6 text files** | Grep for `\r$` over the lock, scripts 60/61, `dr4_lib.py`, the results JSON and the manifest found 0 matches. Not applicable to the parquet/PNG files. |
| Overlap = 0 against 127,495 prior stars | **Logic verified; count NOT re-executed** | `scripts/60:495-513` compares against the 4 P7/P8 parquets. Caveat: this checks source_id against *stored samples*, which were partly TOP-capped. It is not sky-area disjointness. |
| Zero reads of prior JSON | **Verified** | The script calls `read_parquet` only; `dr4_lib` reads only TAP cache text files. |
| Deterministic offline replay | **NOT VERIFIED (not executed)** | The code path (`:1067-1072`) is deterministic by inspection (Nelder–Mead, no random number generator). The script does **not** check the input hashes at run time. |
| Lock committed before data fetch | **Weak supporting evidence** | Sorted by modification time, the files run: script 60 → lock → the 5 P9 parquets in fetch order → results → figure → manifest. Modification times can be changed, so this is not proof. |

**Portability defect: "OS-portable" is overstated.** `scripts/dr4_lib.py:12-19` hard-codes `BASE_DIR` and `CACHE_DIR` as absolute paths under `C:\Users\OFFICE3\...`, and creates directories, including one in a sibling project, at import. On another machine the offline replay fails. On *this* machine, a replay from a fresh clone in a temp directory would silently read the **original** working-tree parquets rather than the clone's. Any "clean-clone replay" claim needs this fixed, for example by deriving `BASE_DIR` from `__file__`, before it can mean anything.

**Q2 verdict:** what I could check by reading files is consistent and found no tampering. The four shell-level checks (lock diff, hash recomputation, blob hashes, offline replay) are still unverified by this referee and need a shell-capable auditor. The audit should also run that replay from a clone with `dr4_lib` paths made relative.
