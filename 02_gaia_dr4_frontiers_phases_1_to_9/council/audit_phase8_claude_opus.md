# Referee report: `gaia_dr4_bright_red_zp_chain_v4` (Phase-8)

**What I did:** I only read files, using Read, Glob and Grep. I did not run any shell command. That means I did not run `git diff`, compute any SHA-256 hash, or run the offline replay. Anything below that needs one of those is marked as unverified. The arithmetic in point 6 is my own, done by hand from the numbers in the results JSON and the dossier; no code was run.

---

## Q1 — Promote to `QUALIFIED (V4_INDEPENDENT_REPLICATED)`? **NO.** Keep it PROVISIONAL.

**Mandatory claim-boundary caveat (copied verbatim from `PHASE8_ZPV4_STANDALONE_LOCK.json:30-35`):**
> - "All SH0ES H0 numbers are fixed-ZP sensitivity figures only, never standalone H0 measurements."
> - "Quoted absolute ZP uncertainties remain conditional on the adopted 5.85 uas ESA DR4 spatial covariance floor."
> - "Stassun+2016 comparison remains conditional on detached-EB bolometric calibration (with unclipped and MAD-clipped sensitivity reported side-by-side)."
> - "Adaptive development history (ZP-v1 -> ZP-v2 -> ZP-v3 -> ZP-v4) remains explicitly disclosed."

All five gates are recorded as `True` (`results/p8_zp_v4_multihemisphere_qualified.json:1132-1137`), and the 7-GC and SMC bridges are real progress. Promotion still fails on the issues below. Points 1 and 6 are the ones that block it.

1. **The LMC bridge is not fresh data, so "independent replication" overstates it.** Phase-8 uses the same LMC field centres as Phase-7: for example `(80.89, -66.26)` and `(80.89, -73.26)` at `scripts/56_…py:108-109`, matching `scripts/51_p7_…py:101-102`.
   - Phase-7's colour-binned and absolute results for these fields (`results/p7_lmc_and_blue_bridge_zp_v3.json:108-174`, including Pietrzyński diff `+2.88`) were seen before the ZP-v4 lock was written.
   - The lock's own "phase7_audit_resolutions" says the design was built in response to those results.
   - So the LMC half of Z2, Z3 and Z4 is not a blind test. Only the 7-GC and SMC data are new.

2. **Phase-7's colour-matched failure was never reconciled.** Phase-7 measured the LMC `[0.2,0.6)` bin at **−14.02 ± 5.21 µas** with N=623 (`p7_…json:126`, and the reason given at `scripts/54_…py:213-214`). Phase-8 gives `[0.15,0.40]` = +1.23 ± 1.25 with N=15,430, and `[0.40,0.65]` = −1.20 ± 2.42.
   - The sample is about 25× larger and the answer moved by about 2.5σ, in the same fields.
   - The cause is probably the removal of TOP truncation and the new matched apertures, but the dossier never shows this.
   - Needed: run the Phase-8 estimator on Phase-7's rows, or the reverse, so the change is explained rather than assumed.

3. **One Z1 check passes by construction.** Every fresh query already has `AND unreliable_astrometry = 'false'` in its SQL (`56_…py:273, 304, 335`). So "100% `unreliable_astrometry == False`, 0 violations" cannot fail.
   - `astrometric_params == 95` probably cannot fail either: Phase-7 also found 100% (`54_…py:205`).
   - The lock calls these checks "non-trivial". They are not.
   - Minor: the 3 Blue-WB stars flagged unreliable are kept in the WB statistics, and only star 2 of each pair is checked.

4. **Z4 and Z5 are too weak to test a ±6.9 µas claim.**
   - With the 5.85 µas floor, the LMC/SMC absolute checks pass for any offset below about **14.7 µas**.
   - Z5's bright VLBI check (±51 µas) passes anything below about 128 µas. The Stassun EBs (±9.6 to ±11.8) and the precise VLBI (±19.6) are also wider than the chain's own error.
   - Passing these gates means the data did not reject the chain. It does not confirm it.

5. **Z2 also only shows non-rejection, not equivalence.** The dossier admits this. WB−LMC is −1.84σ, and the white-dwarf δν_eff slope is +2.50σ above what the formal covariance predicts. That second result is a genuine sign of a white-dwarf-specific pseudocolour problem in the primary (All-Sky Blue WB) chain.

6. **The chain disagrees with its own geometric anchors (my hand calculation).** Combining the QSO zero-point with each cloud's bridge predicts a Mid-tier bias of about **−4.9 µas (LMC)** and **−6.0 µas (SMC)**. The geometric eclipsing-binary distances in this same run show **+2.55** and **+3.77 µas**.

   | | Predicted (QSO + bridge) | Observed vs geometric EB | Gap | Tension without the floor |
   |---|---:|---:|---:|---:|
   | LMC | −6.27 + 1.42 = −4.85 | +2.55 | 7.4 µas | ≈ 2.0σ |
   | SMC | −6.27 + 0.32 = −5.95 | +3.77 | 9.7 µas | ≈ 2.4σ |

   - The two rows share the same QSO term, so they are not independent.
   - The +9 µas headline zp_off therefore comes from the QSO anchor, and the 5.85 µas floor is what hides this disagreement.
   - An unstated alternative also fits: there is no parallax cut and membership uses proper motion only. Milky Way foreground stars in the Mid tier (G 14–16.5) would push both the absolute Mid parallaxes and the Mid−Faint bridge upward.
   - The GC Mid tier also has no colour cut, while the Faint tier does.

7. **The data disagree more than the error bars allow, and these are the fourth adaptive iteration.** χ²/dof is 2.2–2.7 across only 3–7 groups, and the errors are simply scaled up to cover it. That is on top of v1→v4 adaptive development.

**What would change my vote to YES:**
- Independent confirmation of Q2's shell checks.
- A truly blind second sky region in place of the reused LMC fields.
- The Phase-7↔8 bin reconciliation from point 2.
- A pre-registered test of the QSO vs LMC/SMC anchor disagreement in point 6.
- A foreground-contamination test for the Mid tiers.

---

## Q2 — Filesystem, hash, lock-diff and replay checks

| Check | Status | How I checked |
|---|---|---|
| Lock's frozen hashes match the manifest | ✅ Verified | All 8 frozen entries (script 56, `dr4_lib.py`, 6 parquets) are character-identical between `PHASE8_ZPV4_STANDALONE_LOCK.json:14-21` and `MANIFEST_P8.sha256`. The manifest has 16 entries. |
| On-disk SHA-256 of all 16 files | ❌ **Not verified** | Needs `sha256sum` / `Get-FileHash` |
| All 16 files tracked by git | ✅ Indirectly | All 16 paths appear in `.git/index`. None are in the session-start untracked list, and that status showed no modified tracked files. `data/*.parquet` is gitignored, so these were force-added. |
| 0-byte diff against `6abffdc` | ❌ **Not verified** | Needs `git diff`. **Your command is also incomplete:** it leaves out `scripts/dr4_lib.py` and `data/p7_blue_bridge_dr4_params_audited.parquet`, both of which are frozen in the lock. |
| Order of events | ✅ Consistent | From `.git/logs/HEAD`: lock commit `aa3137f` at 22:41:22Z, addendum `6abffdc` at 22:41:28Z, results `run_utc` 22:44:37Z, execution commit `5e4c1d0` at 22:47:38Z. This cannot rule out exploratory queries run before the lock. |
| Offline replay reproduces the JSON | ❌ **Not executed** | Read only: `--offline` reads just the 4 Phase-8 parquets (`:1015-1018`) plus 5 upstream parquets. I found no reads of Phase-4/6/7 JSON in script 56. `dr4_lib.py:259` opens an index text file, which I did not trace. |

**Replay caveats:**
- The replay only checks that the analysis is deterministic. It cannot check where the data came from, because the 4 Phase-8 parquets came from live TAP queries and can't be regenerated offline.
- `meta.run_utc` changes on every run, so compare everything except that field.
- Running without `--offline` overwrites the committed parquets (`:293, 324, 355, 380`).
- Running without `--out` overwrites the results JSON (`:1006`).

**Minor bugs:**
- `g_eff_lmc_smc` is a plain average (`:824`), while the bridges are combined with inverse-variance weights.
- The bright-WB cells use `between` with both ends inclusive, while the Cepheid weights use half-open bins (`:841-843`), so stars at exactly 9.5 mag can fall in two WB cells.
- The 3 unreliable WB stars are not excluded.

None of these would change a gate result.
