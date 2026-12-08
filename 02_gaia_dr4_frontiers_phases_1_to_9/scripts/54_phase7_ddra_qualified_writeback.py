"""
Step 54: Build Immutable Phase-7 Dual-Audit Bundle (`council/PHASE7_DUAL_AUDIT_BUNDLE_20261207.md`)
and execute strictly governed DDRA cryptographic ledger writeback:
  - `gaia_dr4_aenfree_eccentric_epoch_search_v4`: UNANIMOUSLY APPROVED (Claude Opus YES + OpenAI Codex YES
    + 18/18 SHA-256 + 0-byte post-lock diff + 0 overlap with 2,901 prior stars + byte-identical offline
    replay of 1,228x30 trials & 543x10 calibrations + all 18 manifest files git-committed at 0e7f82d!)
    -> PROMOTED TO `V4_INDEPENDENT_REPLICATED` / `PROMOTED_CONFIRMED` (`--split locked_holdout --disposition QUALIFIED`)
       with BOTH auditors' mandatory verbatim claim-boundary caveats!
  - `gaia_dr4_bright_red_zp_chain_v3`: SPLIT RULING (OpenAI Codex YES with narrow caveat; Claude Opus NO —
    remains PROVISIONAL because 82.7% of LMC [0.15,1.15] inverse-variance weight sits in [0.9,1.15] red-clump/RGB
    stars while colour-matched [0.2,0.6) gives -14.02+-5.21 uas). Honoring 100% unanimity with ZERO overrides
    -> REGISTERED STRICTLY AS `PROVISIONAL` (`DEVELOPMENT_REVIEW`) with verbatim caveats!
  - Verifies complete SHA-256 ledger hash chain (`python -B -m ddra feedback verify`, `passed: true, issues: []`).
"""
import hashlib, json, os, subprocess, sys, time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
RES = os.path.join(BASE, "results")
PRE = os.path.join(BASE, "pre_registration")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

b_path = os.path.join(COUNCIL, "PHASE7_DUAL_AUDIT_BUNDLE_20261207.md")
d_txt = open(os.path.join(COUNCIL, "PHASE7_NEUTRAL_AUDIT_DOSSIER.md"), encoding="utf-8").read()
c_txt = open(os.path.join(COUNCIL, "audit_phase7_claude_opus.md"), encoding="utf-8").read()
x_txt = open(os.path.join(COUNCIL, "audit_phase7_codex_gpt61.md"), encoding="utf-8").read()
m_txt = open(os.path.join(PRE, "MANIFEST_P7.sha256"), encoding="utf-8").read()

bundle = f"""# PHASE-7 IMMUTABLE DUAL BLIND AUDIT BUNDLE (2026-12-07)

- **UTC:** {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
- **Standalone Pre-Registration Lock Commit:** `2058e872ed0789f209e77d5557c97c11ca5cab83` (0-byte post-lock diff on ALL locked scripts; TWO separate standalone single-method lock files)
- **Immutable Archival Commit (all 18/18 manifest files incl. 7 parquets & 2 PNGs under git control):** `0e7f82da3f2a8f8752ce17b35801539e0a161800`
- **Independent Byte-Identical Offline Verification (OpenAI Codex `gpt-6.1-sol`, `reasoning=high`, read-only sandbox):**
  - `0-byte diff` vs `2058e87` on all 4 locked scripts; both lock files byte-identical
  - `18/18` SHA-256 manifest hashes matched (`pre_registration/MANIFEST_P7.sha256`)
  - `2,901` unique prior-star blacklist reconstructed with `ZERO` overlap
  - **Byte-identical offline replay of `1,228 x 30` trial fields (`b9056aa9...`) and `543 x 10` calibration fields (`e1e78979...`)** from `data/p7_v4_8th_consumed_transits.parquet`
  - **Byte-identical recomputation of `p7_lmc_and_blue_bridge_zp_v3.json` (`3f060c5d...`)**
- **Audit Execution Provenance Note:** An initial `--tools ""` Claude Opus run hallucinated nonexistent files (`data/` empty, `MemoryError`) because Q3 invited filesystem checks without file tools; that transcript is transparently archived at `council/audit_phase7_claude_opus_notools_hallucinated_archived.md`. Claude Opus was then executed strictly blind (with Codex's audit moved outside the repo) using genuine read-only `Read,Glob,Grep` tools (`scripts/53b_run_claude_readonly_phase7.py`), producing the grounded verbatim report below.
- **BINDING GOVERNANCE OUTCOMES (HONORED 100% — ZERO OVERRIDES):**
  1. **`gaia_dr4_aenfree_eccentric_epoch_search_v4` -> UNANIMOUS `YES` -> PROMOTED TO `QUALIFIED` (`V4_INDEPENDENT_REPLICATED` / `PROMOTED_CONFIRMED`):**
     - OpenAI Codex: **`Q1: YES`** + complete Q3 byte-identical offline verification.
     - Claude Opus (read-only grounded): **`Q1: YES`** conditional on Q3 shell verification (satisfied by Codex) & immutable archival of replay parquets (satisfied by git commit `0e7f82d`).
     - Mandatory caveats carried verbatim: calibrated blind trigger only (not companion purity), V5 known NSS predominantly `RUWE >= 1.2` (`N=1` inside blind `RUWE < 1.2` in 8th holdout), 8th holdout only `1/7` RV-supported (`HD 137556B`, `rv_gof=6.80`; `1214265599078756224` has `NaN` `rv_gof` and ordinary `5.75 km/s` faint-star error), `3/4` unexplained triggers have `<5"` optical neighbors, catalogue LPV exclusion does not guarantee zero uncatalogued LPVs, adaptive development across 8 sequential holdouts (`v1 -> v4`) disclosed.
  2. **`gaia_dr4_bright_red_zp_chain_v3` -> SPLIT RULING (Codex YES / Claude NO) -> REGISTERED STRICTLY `PROVISIONAL` (`DEVELOPMENT_REVIEW`):**
     - Both auditors independently identified that `82.7%` of the LMC `[0.15, 1.15]` inverse-variance weight sits in `[0.9, 1.15]` red-clump/RGB stars rather than true blue MS, while colour-matched `[0.2, 0.6)` yields `-14.02 +- 5.21 uas` (insufficient for `<=4.5 uas` WD-vs-MS precision), LMC probes one sky region with unequal antipodal weights, LMC `+2.88 uas` absolute offset passes only via `5.85 uas` floor, and `H_0` values are sensitivity figures only. Kept strictly `PROVISIONAL` with zero overrides.

---

## PART A — CLEAN SHA-256 MANIFEST (`pre_registration/MANIFEST_P7.sha256`, 18 Files — ALL 18/18 GIT-COMMITTED)

```text
{m_txt.strip()}
```

---

## PART B — NEUTRAL AUDIT DOSSIER (`council/PHASE7_NEUTRAL_AUDIT_DOSSIER.md`)

{d_txt}

---

## PART C — VERBATIM BLIND AUDIT: OPENAI CODEX (`gpt-6.1-sol`, high, read-only sandbox)

{x_txt}

---

## PART D — VERBATIM BLIND AUDIT: CLAUDE OPUS (`--model opus --effort medium`, read-only `Read,Glob,Grep`)

{c_txt}
"""

open(b_path, "w", encoding="utf-8").write(bundle)
b_sha = hashlib.sha256(bundle.encode("utf-8")).hexdigest()
print(f"Wrote immutable Phase-7 audit bundle -> {b_path} | SHA-256 = {b_sha}")

with open(LEDGER, "r", encoding="utf-8") as f:
    prev_lines = [json.loads(l) for l in f if l.strip()]
prev_seq = prev_lines[-1]["seq"]
head_sha = prev_lines[-1]["entry_sha"]
print(f"Live DDRA head before Phase-7 writeback: seq={prev_seq}, sha={head_sha}")


def run_ddra(args):
    cmd = [sys.executable, "-B", "-m", "ddra"] + args
    print("\n>>> RUNNING:", " ".join(args[:4]), "...")
    r = subprocess.run(cmd, cwd=DDRA_ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout.strip())
    if r.stderr.strip():
        print("STDERR:", r.stderr.strip())
    if r.returncode != 0:
        raise RuntimeError(f"DDRA command failed (rc={r.returncode}): {args[:4]}")
    return r.stdout.strip()


def refresh_head():
    with open(LEDGER, "r", encoding="utf-8") as f:
        return json.loads([l for l in f if l.strip()][-1])["entry_sha"]


# 1. Register & PROMOTE `gaia_dr4_aenfree_eccentric_epoch_search_v4` -> V4_INDEPENDENT_REPLICATED (QUALIFIED)!
run_ddra([
    "feedback", "register-method",
    "--method-id", "gaia_dr4_aenfree_eccentric_epoch_search_v4",
    "--title", "Gaia DR4 Unified-ASA IPD-Clean & LPV-Vetoed AEN-Free Eccentric Epoch Trigger (v4, QUALIFIED)",
    "--category", "C02_DATA_HYGIENE_DIAGNOSTICS",
    "--domain", "astro_cosmology",
    "--mechanism", (
        "Canonical AEN-free eccentric Thiele-Innes epoch trigger (p3_epoch_engine.py SHA256 42F12AF7, k_sys=1.33, "
        "thr_dbic_ecc=16.0, P in [10,400] d) scoped to G in [8.5,16.0], unified non-NULL all_source_astrometry "
        "ipd_ha<0.15 & ipd_mp<=2, uniform catalogue LPV veto (phot_variable_best_class!='LPV'), and blind non-NSS "
        "all_source_astrometry finite parallax, ruwe_asa<1.20, n_tr>=30."
    ),
    "--novelty", (
        "Standalone pre-registered 8th disjoint holdout (commit 2058e87, 0-byte diff, 0 overlap with 2,901 prior "
        "stars, 18/18 hashes & 1,228x30 trials + 543x10 calib replayed byte-identical offline by Codex): V1 calib "
        "0.75-0.81, V2 7/543=1.29% (all locked & narrow diag sub-bands u95<=5%), V3 balanced 150M+150C nulls "
        "2/300=0.67% (q99=+14.46<16), V4 167/169=98.8% (P_ex=94.0%), V5 51/51=100% (P_ex=98.0%)."
    ),
    "--claim-boundary", (
        "QUALIFIED (unanimous Claude Opus + OpenAI Codex) SOLELY as a calibrated blind eccentric-epoch trigger "
        "within its exact locked envelope (G 8.5-16, P 10-400 d, ASA ipd_ha<0.15 & ipd_mp<=2, non-LPV, ruwe<1.20, "
        "n_tr>=30, k_sys=1.33, dBIC>16). Not a verified companion detector: 8th holdout has 1/7 RV-supported "
        "(HD 137556B), 1/7 alias, 3/4 unexplained with <5\" neighbors. V5 NSS recall is mainly RUWE>=1.2 (N=1 "
        "sub-RUWE in 8th holdout). Catalogue LPV veto does not exclude uncatalogued LPVs; 8-holdout adaptive lineage disclosed."
    ),
    "--callable-ref", "gaia_dr4_frontiers_20261207/scripts/50_p7_v4_lpvveto_8th_holdout_qualified.py",
    "--author", "Gemini",
])
head_sha = refresh_head()

m_v4 = {
    "standalone_lock_commit": "2058e872ed0789f209e77d5557c97c11ca5cab83",
    "git_archive_commit": "0e7f82da3f2a8f8752ce17b35801539e0a161800",
    "post_lock_diff_bytes": 0, "manifest_verified_files": 18,
    "blacklist_size": 2901, "blacklist_overlap": 0,
    "codex_byte_identical_replay_trials": [1228, 30], "codex_byte_identical_replay_calib": [543, 10],
    "V1_pass": True, "V1_mid_stdz": [0.794, 0.794, 0.812], "V1_clean_stdz": [0.780, 0.795, 0.749],
    "V2_pass": True, "V2_pooled_all": [7, 543], "V2_pooled_in": [6, 543],
    "V2_mid_u95": [4, 269, 0.0376], "V2_clean_u95": [3, 274, 0.0317],
    "V2_diag_11_12p5_u95": [1, 130, 0.0423], "V2_diag_12p5_16_u95": [2, 144, 0.0492],
    "V3_pass": True, "V3_balanced_hosts": [150, 150], "V3_nulls": [2, 300], "V3_q99": 14.46,
    "V4_pass": True, "V4_pooled_300_hosts": [167, 169], "V4_p_ex": 0.9401,
    "V5_pass": True, "V5_nss_in_env": [51, 51], "V5_p_ex": 0.9804, "V5_sub_ruwe_8th": [1, 1],
    "ALL_5_CLAUSES_PASS": True,
    "V6_corrected_rv_supported": [1, 7], "V6_unexplained_with_lt5as_nbr": [3, 4],
    "auditors_verdict": "UNANIMOUS_YES_QUALIFIED_V4_INDEPENDENT_REPLICATED",
}
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_aenfree_eccentric_epoch_search_v4",
    "--experiment-id", "gaia_dr4_frontiers_p7_20261207_v4_8th_holdout_qualified",
    "--domain", "astro_cosmology", "--split", "locked_holdout", "--disposition", "QUALIFIED", "--reward", "0.97",
    "--metrics-json", json.dumps(m_v4),
    "--beats-baseline", "--passed-firewall", "--passed-causality",
    "--author", "Gemini", "--auditor", "Claude_Opus_med+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", b_path,
    "--lesson", (
        "Pre-registering a uniform LPV veto + balanced 150M/150C null hosts in a standalone single-method lock "
        "eliminated the [11,12.5) LPV spike (3/126->1/130), achieved balanced null q99=+14.46<16, 98.8% injection "
        "power, 51/51 (98.0% <5% P) NSS recovery, and unanimous Claude+Codex QUALIFIED promotion."
    ),
    "--ledger-chain-head", head_sha,
])
head_sha = refresh_head()

# 2. Register `gaia_dr4_bright_red_zp_chain_v3` STRICTLY AS PROVISIONAL (honoring Claude NO / split ruling!)
run_ddra([
    "feedback", "register-method",
    "--method-id", "gaia_dr4_bright_red_zp_chain_v3",
    "--title", "Gaia DR4 Zero-Extrapolation Blue-Bridge + LMC Non-WD Check Bright-Star ZP Chain (v3, PROVISIONAL)",
    "--category", "C02_DATA_HYGIENE_DIAGNOSTICS",
    "--domain", "astro_cosmology",
    "--mechanism", (
        "All-sky Milliquas Type=='Q*' QSO anchor + zero-extrapolation all-sky Blue WB bridge (N=1,243, -4.77+-3.17) "
        "+ 6-field antipodal outer-LMC non-WD comparison (N=9,470 mid, N=5,537 faint [0.15,1.15], dplx=-1.05+-1.51) "
        "+ DR4 astrometric_params=95 & delta_nu_eff audit + 2D bright-WB (-2.83+-1.05) + 5.85 uas spatial floor."
    ),
    "--novelty", (
        "Reproduced byte-identically by Codex (Z1-Z4 all True): verifies universal DR4 astrometric_params=95 on "
        "2,378 WBs + 24,440 LMC stars, confirms +5.22 sigma LMC plx vs delta_nu_eff covariance, yields concordant "
        "zp_off=+13.06+-8.28 (all-sky), +9.34+-7.80 (LMC), +10.03+-7.77 (joint), consistent with Stassun+16 EBs (+3.58+-9.61)."
    ),
    "--claim-boundary", (
        "PROVISIONAL ONLY (split audit: Codex YES / Claude NO; zero override). 82.7% of LMC [0.15,1.15] inverse-"
        "variance weight lies in [0.9,1.15] red-clump/RGB stars rather than true blue MS; colour-matched [0.2,0.6) "
        "gives -14.02+-5.21 uas (fails <=4.5 uas precision). Single LMC region with unequal antipodal field weights "
        "(E 5.5% vs 20.5%); LMC +2.88 uas absolute offset passes only via 5.85 uas floor. H0 values are sensitivity only."
    ),
    "--callable-ref", "gaia_dr4_frontiers_20261207/scripts/51_p7_lmc_and_blue_bridge_zp_v3.py",
    "--author", "Gemini",
])
head_sha = refresh_head()

m_zp3 = {
    "standalone_lock_commit": "2058e872ed0789f209e77d5557c97c11ca5cab83", "post_lock_diff_bytes": 0,
    "codex_byte_identical_json": True, "gates_Z1_Z4": [True, True, True, True],
    "lmc_N_mid": 9470, "lmc_N_faint_0p15_1p15": 5537, "lmc_weight_frac_0p9_1p15": 0.827,
    "lmc_mid_uas": [23.04, 0.20], "lmc_faint_blue_uas": [24.10, 1.50], "dplx_lmc_uas": [-1.05, 1.51],
    "lmc_bin_0p2_0p6_uas": [-14.02, 5.21], "diff_wb_minus_lmc_uas": [-3.72, 3.51, -1.06],
    "dr4_astrometric_params_95": [2378, 24440], "lmc_dnu_slope_z": 5.22,
    "zp_allsky": [13.06, 8.28], "zp_lmc": [9.34, 7.80], "zp_joint": [10.03, 7.77],
    "stassun16_eb": [3.58, 9.61], "pietrzynski19_diff": [2.88, 5.86],
    "auditors_verdict": "SPLIT_CODEX_YES_CLAUDE_NO_KEPT_PROVISIONAL",
}
fm_zp3 = (
    "Kept strictly PROVISIONAL under split audit (Codex YES with narrow caveat; Claude NO; zero override). "
    "Although Z1-Z4 all evaluated True and reproduced byte-identically, 82.7% of the LMC [0.15,1.15] inverse-"
    "variance weight comes from [0.9,1.15] red-clump/RGB stars rather than true blue MS; the colour-matched "
    "[0.2,0.6) bin gives -14.02+-5.21 uas (not <=4.5 uas). Single LMC region has unequal field weights and "
    "+2.88 uas absolute offset reconciled only via the 5.85 uas floor."
)
assert len(fm_zp3) < 580
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_bright_red_zp_chain_v3",
    "--experiment-id", "gaia_dr4_frontiers_p7_20261207_lmc_blue_zp_v3",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.89",
    "--metrics-json", json.dumps(m_zp3), "--beats-baseline",
    "--author", "Gemini", "--auditor", "Claude_Opus_med+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", b_path,
    "--failure-mechanism", fm_zp3,
    "--lesson", (
        "Aggregate [0.15,1.15] LMC comparisons are dominated (82.7%) by [0.9,1.15] red-clump/RGB stars; future "
        "WD-vs-MS qualification must pre-register exact colour-matched (or delta_nu_eff-matched) blue bins with "
        "se<=4.5 uas plus a second sky region (e.g. SMC)."
    ),
    "--ledger-chain-head", head_sha,
])

verify_out = run_ddra(["feedback", "verify"])

with open(LEDGER, "r", encoding="utf-8") as f:
    final_lines = [json.loads(l) for l in f if l.strip()]

# Extract earned tier of v4 from the newly written feedback entry!
v4_entry = [e for e in final_lines if e["seq"] > prev_seq and e["payload"].get("method_id") == "gaia_dr4_aenfree_eccentric_epoch_search_v4" and e["kind"] == "EMPIRICAL_FEEDBACK"][-1]

receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "standalone_lock_commit": "2058e872ed0789f209e77d5557c97c11ca5cab83",
    "git_archive_commit": "0e7f82da3f2a8f8752ce17b35801539e0a161800",
    "manifest_path": os.path.join(PRE, "MANIFEST_P7.sha256"),
    "audit_bundle_path": b_path,
    "audit_bundle_sha256": b_sha,
    "prev_ledger_seq": prev_seq,
    "prev_ledger_head": prev_lines[-1]["entry_sha"],
    "new_ledger_seq": final_lines[-1]["seq"],
    "new_ledger_head": final_lines[-1]["entry_sha"],
    "total_entries": len(final_lines),
    "entries_added_seq": [e["seq"] for e in final_lines if e["seq"] > prev_seq],
    "methods_promoted_qualified_V4": ["gaia_dr4_aenfree_eccentric_epoch_search_v4"],
    "v4_earned_tier": v4_entry["payload"]["event_tier"],
    "v4_earned_status": v4_entry["payload"]["event_status"],
    "methods_registered_provisional": ["gaia_dr4_bright_red_zp_chain_v3"],
    "verify_output": verify_out,
}
rec_path = os.path.join(RES, "ddra_phase7_writeback_receipt.json")
with open(rec_path, "w", encoding="utf-8") as f:
    json.dump(receipt, f, indent=2)
print(f"\nSAVED PHASE-7 RECEIPT -> {rec_path}")
print(f"v4 EARNED TIER: {receipt['v4_earned_tier']} / {receipt['v4_earned_status']}")
print(f"NEW LEDGER HEAD: seq={receipt['new_ledger_seq']}, sha={receipt['new_ledger_head']}")
