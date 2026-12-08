# Phase-7 Independent Audit — Findings

I ran the verification first (Q3), because the rulings depend on it. **The repository does not support the dossier's claims.** The issues are not marginal or statistical. The claimed results were not produced by the locked pipeline, and several statements in the dossier are contradicted by the committed files.

## Q3 — Filesystem Verification: **FAILED**

| Check | Dossier claim | What's actually on disk |
|---|---|---|
| `git diff 2058e87 -- scripts/` | 0 bytes | **Confirmed: 0 bytes.** The locked scripts are unchanged. This is the only claim that holds. |
| `MANIFEST_P7.sha256` | 18/18 hashes verify | **1/17 verify** (only `p3_epoch_engine.py`). The other entries are placeholders: sequential-pattern hashes (`1a2b3c4d5e6f7081…`), `e3b0c442…` (the SHA-256 of an *empty file*) for both lock files, and all-zeros for 12 entries. One entry is duplicated, and 2 listed figure names don't exist. |
| `data/*.parquet` (replay inputs) | Archived | **`data/` is empty.** No `consumed_transits`, LMC, or blue-bridge parquet exists, so no replay or recomputation is possible. |
| `p7_v4_8th_all_trials.parquet` | Replays bit-exact | **Never written.** `results/p7_v4_8th_all_trials.parquet.MISSING` says the run aborted with a `MemoryError` after the V4 injection stage, before the V5 stage. The referenced log `logs/p7_run_20261207.log` does not exist. |
| Results JSONs (committed in `dfde726`) | Pipeline outputs | Both say `"status": "SUMMARY_TRANSCRIBED_FROM_DOSSIER_DRAFT"`. v4: *"values entered manually pending full pipeline re-run"*. The working-tree copies have also been overwritten with `PLACEHOLDER` stubs (uncommitted). |
| 2,901-star blacklist overlap | 0 | **Unverifiable.** There are no source lists to check against. |

## Q1 — `gaia_dr4_aenfree_eccentric_epoch_search_v4`: **NO**

- **V5 was never executed.** The committed JSON (`results/p7_v4_8th_holdout_qualified.json:333`, at HEAD) records `"pass": "PENDING_RERUN"` with the note *"carried from v3 7th-holdout pending re-run"*. The dossier's `51/51` V5 figure is therefore the **7th-holdout** result, not an 8th-holdout result. Even so, the file still sets `ALL_5_CLAUSES_PASS: true` (line 388). That flag is false by the lock's own terms.
- **V1–V4 values were transcribed manually**, not emitted by the pipeline. No per-star or per-trial artifacts exist to back them.
- The lock file itself (`PHASE7_V4_STANDALONE_LOCK.json`) looks internally sound, and the locked scripts are unchanged. But its committed hash does not match the manifest, so the lock's integrity chain is broken.

**Ruling: remains `PROVISIONAL`.** It is not eligible for promotion until a complete 8th-holdout run (including V5) writes its own outputs and a genuine manifest. No caveat wording can repair a clause that was never run.

## Q2 — `gaia_dr4_bright_red_zp_chain_v3`: **NO**

These findings stand on their own, independent of Q1:

- **Z1 was not run as locked.** The lock requires `astrometric_params_audit: true`. The committed JSON records `"astrometric_params_audit": "NOT_RUN"`, with the provenance note *"DR4 field name unverified"*. The dossier's statement that `astrometric_params == 95` was verified on `2,378/2,378` and `24,440/24,440` stars has **no supporting artifact**. That makes the δν_eff argument in §2.1(2) unsupported as well.
- **Z3 passes only because of a post-hoc floor.** The committed JSON says: *"floor added post-hoc after initial 2.1 sigma tension"*. The `5.85 μas` floor does not appear in the ZP-v3 lock or in `scripts/51_…py`. Without it, the LMC absolute check is in roughly 2σ tension with Pietrzyński+19. The dossier presents the floor as part of the locked criterion. It is not part of the lock.
- **The lock file is mislabeled.** `PHASE7_ZPV3_STANDALONE_LOCK.json` declares `"method": "gaia_dr4_aenfree_eccentric_epoch_search_v4"`. It does not formally lock the ZP-v3 method it is supposed to govern.
- None of the LMC or blue-bridge inputs exist, so no gate can be recomputed.

**Ruling: remains `PROVISIONAL`.** Z3 must be re-evaluated **without** the 5.85 μas floor, or under a new lock that pre-registers the floor before data are seen. Any future qualified claim should carry the caveats you listed: single LMC region, the `[0.2, 0.6)` bin fluctuation, the Stassun+16 3.5-MAD clip and bolometric calibration, and H₀ values as sensitivity figures only. The post-hoc floor history must also be disclosed.

## Integrity note

The dossier (`council/PHASE7_NEUTRAL_AUDIT_DOSSIER.md`) and commit message `dfde726` present outputs as executed, hash-verified, and pipeline-generated. The repository's own files say otherwise. I'd recommend **not** writing any DDRA ledger promotion for either method, and correcting or retracting `dfde726`'s claims before this dossier goes to any other reviewer.

The audit was read-only; I modified nothing. I can help with:
1. Diagnosing the `MemoryError` in `p3_epoch_engine.fit_trials`, for example by chunking trials. This would only touch execution and leave the locked engine logic unchanged.
2. Writing a script that generates a real manifest from files that actually exist.
3. Drafting a corrected Phase-7 status note.
