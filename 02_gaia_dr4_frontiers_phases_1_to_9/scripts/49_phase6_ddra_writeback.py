"""
Step 49: Build Immutable Phase-6 Dual-Audit Bundle (`council/PHASE6_DUAL_AUDIT_BUNDLE_20261207.md`),
execute strictly governed DDRA ledger writeback honoring 100% of Claude Opus + OpenAI Codex rulings
(ZERO overrides — including strict literal enforcement of the joint lock wording in PHASE6_PREREGISTRATION_LOCK.json!):
  - `gaia_dr4_aenfree_eccentric_epoch_search_v3`: records verified 7th-holdout 5/5 TECHNICAL PASS (1,242/1,242 trials
    & 1,674/1,674 z-scores replayed bit-exact offline by Codex; Claude=YES, Codex=technical PASS / literal joint-lock NO)
    strictly as `DEVELOPMENT_REVIEW` (PROVISIONAL, NOT QUALIFIED) with full verbatim caveats!
  - `gaia_dr4_bright_red_zp_chain_v2`: registers & records strictly as `PROVISIONAL` (`DEVELOPMENT_REVIEW`), honoring
    unanimous Claude + Codex ruling (`ALL_4_GATES_PASS=False`, Z1 69<80, WD dominance, DR4 pseudocolour flag bug).
  - Verifies entire DDRA SHA-256 chain (`python -B -m ddra feedback verify`, `passed: true, issues: []`).
"""
import hashlib, json, os, subprocess, sys, time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
RES = os.path.join(BASE, "results")
PRE = os.path.join(BASE, "pre_registration")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

# 1. Assemble immutable Phase-6 dual-audit bundle
b_path = os.path.join(COUNCIL, "PHASE6_DUAL_AUDIT_BUNDLE_20261207.md")
d_txt = open(os.path.join(COUNCIL, "PHASE6_NEUTRAL_AUDIT_DOSSIER.md"), encoding="utf-8").read()
c_txt = open(os.path.join(COUNCIL, "audit_phase6_claude_opus.md"), encoding="utf-8").read()
x_txt = open(os.path.join(COUNCIL, "audit_phase6_codex_gpt61.md"), encoding="utf-8").read()
m_txt = open(os.path.join(PRE, "MANIFEST_P6.sha256"), encoding="utf-8").read()

bundle = f"""# PHASE-6 IMMUTABLE DUAL BLIND AUDIT BUNDLE (2026-12-07)

- **UTC:** {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
- **Pre-Registration Lock Commit:** `6d0e67079f2d841165ac28bd9fb7be7aecea9618` (0-byte post-lock diff on all 4 locked scripts)
- **Independent Offline Verification (OpenAI Codex `gpt-6.1-sol`, `reasoning=high`, read-only sandbox):**
  - `0-byte diff` against `6d0e670` on all 4 frozen scripts (`dr4_lib.py`, `p3_epoch_engine.py`, `45`, `46`)
  - `17/17` SHA-256 manifest hashes matched (`pre_registration/MANIFEST_P6.sha256`)
  - `2,259` unique blacklisted IDs reconstructed with `ZERO` overlap in 7th-holdout catalog, trials, calibration, or consumed transits
  - **Bit-exact offline replay of `1,242/1,242` trials** (including seeded nulls & injections, `0` numerical mismatches), **`1,674/1,674` split-half `z` values**, and **`558/558` `chi2` values** from `data/p6_v3_7th_consumed_transits.parquet`!
- **BINDING GOVERNANCE OUTCOMES (HONORED 100% — ZERO OVERRIDE):**
  1. **`gaia_dr4_aenfree_eccentric_epoch_search_v3` → TECHNICAL 5/5 PASS ON 7TH HOLDOUT, KEPT `PROVISIONAL` IN DDRA LEDGER:**
     - Claude Opus ruled **`YES` (`QUALIFIED` within exact locked envelope + mandatory caveat)**.
     - OpenAI Codex confirmed **`v3` technically passed all 5 method-specific gates** (`ALL_5_CLAUSES_PASS=True`) and that a per-method interpretation would support technical approval, **BUT ruled `NO` to ledger promotion under the literal joint wording** of line 4 of `PHASE6_PREREGISTRATION_LOCK.json` (*"BOTH locked pass booleans == True"*, where Milestone 2 was `False`).
     - Honoring strict governance with ZERO silent reinterpretation, `v3` is NOT promoted to `QUALIFIED` in this writeback; its verified 5/5 technical pass & complete verbatim caveats (11/17 LPV/Mira dominance, `[11.0,12.5)` diagnostic 3/126, 288 Mid / 12 Clean null-host imbalance, V3 `q99=+18.23`, V5 `P_ex=87.0%`) are recorded under `DEVELOPMENT_REVIEW` (`PROVISIONAL`).
  2. **`gaia_dr4_bright_red_zp_chain_v2` → REGISTERED STRICTLY AS `PROVISIONAL` (UNANIMOUS CLAUDE + CODEX):**
     - `ALL_4_GATES_PASS=False` (`Z1` failed `N_blue_ms=69 < 80`), 92.6% WD dominance (`Blue_MS` overlap `N=42, ±29.4 uas`), ineffective DR4 `pseudocolour` 5p/6p flag (`2,378/2,378` flagged 6p).
     - Direct zero-colour-extrapolation blue bridge (`+13.06 ± 8.28 uas`) and clipped 45-EB `Stassun+2016` check (`+3.58 ± 9.61 uas`, `0.75 sigma`) provide evidence favoring Chain B over red-branch extrapolation (`-2.31 sigma`), conditional on WD-to-MS ZP equivalence and EB calibration.

---

## PART A — CLEAN SHA-256 MANIFEST (`pre_registration/MANIFEST_P6.sha256`, 17 Files)

```text
{m_txt.strip()}
```

---

## PART B — NEUTRAL AUDIT DOSSIER (`council/PHASE6_NEUTRAL_AUDIT_DOSSIER.md`)

{d_txt}

---

## PART C — VERBATIM BLIND AUDIT: OPENAI CODEX (`gpt-6.1-sol`, high, read-only sandbox)

{x_txt}

---

## PART D — VERBATIM BLIND AUDIT: CLAUDE OPUS (`--model opus --effort medium`, blind)

{c_txt}
"""

open(b_path, "w", encoding="utf-8").write(bundle)
b_sha = hashlib.sha256(bundle.encode("utf-8")).hexdigest()
print(f"Wrote immutable Phase-6 audit bundle -> {b_path} | SHA-256 = {b_sha}")

# 2. Check live DDRA ledger head RIGHT BEFORE writeback!
with open(LEDGER, "r", encoding="utf-8") as f:
    prev_lines = [json.loads(l) for l in f if l.strip()]
prev_seq = prev_lines[-1]["seq"]
head_sha = prev_lines[-1]["entry_sha"]
print(f"Live DDRA head before Phase-6 writeback: seq={prev_seq}, sha={head_sha}")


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


# 3. Record verified 7th-holdout 5/5 TECHNICAL PASS on `gaia_dr4_aenfree_eccentric_epoch_search_v3`
#    STRICTLY as DEVELOPMENT_REVIEW (PROVISIONAL, NOT QUALIFIED) honoring Codex's literal joint-lock ruling!
m_v3_p6 = {
    "git_lock_commit": "6d0e67079f2d841165ac28bd9fb7be7aecea9618",
    "post_lock_diff_bytes": 0, "manifest_verified_files": 17,
    "blacklist_size": 2259, "blacklist_overlap": 0,
    "codex_offline_replay_trials": [1242, 1242],
    "codex_offline_replay_z": [1674, 1674], "codex_offline_replay_chi2": [558, 558],
    "V1_pass": True, "V1_mid_stdz": [0.855, 0.803, 0.865], "V1_clean_stdz": [0.744, 0.731, 0.814],
    "V2_pass": True, "V2_pooled_all": [8, 558], "V2_pooled_in": [6, 558],
    "V2_mid_all_u95": [5, 288, 0.0400], "V2_clean_all_u95": [3, 270, 0.0322],
    "V2_diag_clean_11_12p5": [3, 126, 0.0677], "V2_diag_clean_12p5_16": [0, 144, 0.0260],
    "V3_pass": True, "V3_nulls": [6, 300], "V3_q99": 18.23, "V3_host_split_mid_clean": [288, 12],
    "V4_pass": True, "V4_pooled_300_hosts": [174, 178], "V4_p_ex": 0.9195,
    "V5_pass": True, "V5_ipd_clean_nss": [69, 69], "V5_p_ex": 0.8696, "V5_sub_ruwe": [10, 10],
    "ALL_5_CLAUSES_PASS": True,
    "V6_17_triggers_composition": {"lpv_mira_agb": 11, "nonlpv_rv_simbad_sb": 3, "alias_183d": 1, "unexplained": 2},
    "combined_3_holdouts_N_max_G_gap": [1379, 0.08496],
    "homogeneity_3x2_p": 0.0656,
    "auditors_verdict": "TECHNICAL_5_OF_5_PASS_CLAUDE_YES_CODEX_LITERAL_JOINT_LOCK_NO_KEPT_PROVISIONAL",
}
fm_v3_p6 = (
    "7th disjoint holdout (commit 6d0e670, 0-byte diff, N=558, 12/12 pix, 0 overlap with 2,259 prior stars, "
    "1,242/1,242 trials & 1,674/1,674 z replayed bit-exact offline by Codex) PASSED 5/5 method clauses "
    "(Claude=YES; Codex=technical PASS, NO to ledger promotion under literal joint-lock rule because Milestone 2 "
    "failed Z1). Kept PROVISIONAL (zero override). Caveats: 11/17 triggers across 1,379 stars are LPV/Mira/AGB "
    "(trigger, not binary detector), diag [11,12.5) 3/126 (u95=6.77%), V3 q99=+18.23 (288 Mid/12 Clean hosts), V5 P_ex=87.0%."
)
assert len(fm_v3_p6) < 580
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_aenfree_eccentric_epoch_search_v3",
    "--experiment-id", "gaia_dr4_frontiers_p6_20261207_v3_7th_holdout_5of5_techpass",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.94",
    "--metrics-json", json.dumps(m_v3_p6), "--beats-baseline",
    "--author", "Gemini", "--auditor", "Claude_Opus_med+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", b_path,
    "--failure-mechanism", fm_v3_p6,
    "--lesson", (
        "Pre-registered V6 follow-up proved 11/17 (65%) non-NSS blind triggers are LPV/Mira/AGB photocenter wobble "
        "and 3/17 are non-LPV spectroscopic binaries (incl. BD-13 103 SB*, ruwe=1.154); future population searches "
        "should pre-register an explicit LPV veto and separate single-method lock files."
    ),
    "--ledger-chain-head", head_sha,
])
head_sha = refresh_head()

# 4. Register `gaia_dr4_bright_red_zp_chain_v2` STRICTLY AS PROVISIONAL (unanimous Claude + Codex!)
run_ddra([
    "feedback", "register-method",
    "--method-id", "gaia_dr4_bright_red_zp_chain_v2",
    "--title", "Gaia DR4 Zero-Extrapolation Blue Faint-Bridge Bright-Star Parallax ZP Chain (v2, PROVISIONAL)",
    "--category", "C02_DATA_HYGIENE_DIAGNOSTICS",
    "--domain", "astro_cosmology",
    "--mechanism", (
        "Milliquas Type=='Q*' spectroscopic QSO anchor z_QSO(G=19.15)=-5.46+-4.82 uas bridged directly inside QSO "
        "colour window BP-RP_2 in [0.15,1.15] via N=1,243 all-sky (12/12 pix) clean ASA blue wide binaries "
        "(dplx=-4.77+-3.17 uas, chi2/dof=1.00) + 2D-(G,BP-RP) Cepheid-matched bright-WB step (-2.83+-1.05 uas) + "
        "5.85 uas spatial floor, cross-checked against 45 clean Stassun+2016 detached EBs (G~9.0)."
    ),
    "--novelty", (
        "Eliminates the 2-mag red-to-QSO linear colour extrapolation of v1, yielding zp_off=+13.06+-8.28 uas "
        "(H0 sensitivity 75.99+-1.66, agreeing +0.30 sigma with Chain B and -2.31 sigma from Chain A) and adding "
        "a 5x sharper non-Gaia bright check via Stassun+2016 EBs (+3.58+-9.61 uas, chi2/dof=0.79, +0.75 sigma)."
    ),
    "--claim-boundary", (
        "PROVISIONAL ONLY (unanimous Claude+Codex ruling; ALL_4_GATES_PASS=False: Z1 failed N_blue_ms=69<80). "
        "92.6% (2,203/2,378) of blue secondaries are white dwarfs; Blue-MS overlap (N=42, +-29.4 uas) cannot rule "
        "out a 10-25 uas WD-specific offset. Intended 5p/6p split failed (DR4 populates pseudocolour on all 2,378 "
        "sources). Chromatic hinge (p=0.028) is exploratory; H0 values are sensitivity figures only; Stassun+16 "
        "check is conditional on 3.5-MAD clip (54->45) and EB bolometric calibrations."
    ),
    "--callable-ref", "gaia_dr4_frontiers_20261207/scripts/46_p6_blue_faint_bridge_zp_v2.py",
    "--author", "Gemini",
])
head_sha = refresh_head()

m_zp_v2 = {
    "git_lock_commit": "6d0e67079f2d841165ac28bd9fb7be7aecea9618", "post_lock_diff_bytes": 0,
    "n_clean_blue_pairs": 2378, "n_pix": 12, "wd_fraction": 0.9264, "n_blue_ms_mad": 69,
    "direct_qso_window_N": 1243, "direct_qso_window_dplx_uas": [-4.77, 3.17], "chi2_dof": 1.00,
    "primary_zp_off_uas": [13.06, 5.86, 8.28], "wls3d_zp_off_uas": [11.91, 6.91, 9.05],
    "tension_vs_chainA_z": -2.31, "tension_vs_chainB_z": 0.30,
    "wd_vs_bluems_overlap_diff_uas": [-28.19, 29.59, -0.95],
    "hinge_1p5_exploratory_dchi2_p": [4.80, 0.0284],
    "stassun16_eb_clean_N": 45, "stassun16_eb_implied_zp_uas": [3.58, 9.61], "stassun16_vs_v2_z": 0.75,
    "groenewegen21_vlbi_implied_zp_uas": [15.16, 51.03],
    "shoes_h0_sensitivity_primary": [75.99, 1.66],
    "gates": {"Z1": False, "Z2": True, "Z3": True, "Z4": True, "ALL_4_GATES_PASS": False},
    "auditors_verdict": "UNANIMOUS_PROVISIONAL_Z1_FAILED_WD_DOMINANCE_5P6P_BUG",
}
fm_zp_v2 = (
    "Registered strictly PROVISIONAL per unanimous Claude Opus + OpenAI Codex ruling (ALL_4_GATES_PASS=False: "
    "Z1 failed N_blue_ms=69<80; Z2/Z3/Z4 passed). Direct QSO-window blue bridge (N=1,243, 12/12 pix, "
    "-4.77+-3.17 uas) gives zp_off=+13.06+-8.28 uas (agrees +0.30s with Chain B, -2.31s from Chain A; "
    "Stassun+16 EBs N=45 give +3.58+-9.61 uas, +0.75s), but 92.6% WD dominance (Blue-MS N=42 +-29.4 uas) "
    "and the DR4 pseudocolour 5p/6p flag bug (2,378/2,378 flagged 6p) leave WD-to-MS transfer unverified."
)
assert len(fm_zp_v2) < 580
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_bright_red_zp_chain_v2",
    "--experiment-id", "gaia_dr4_frontiers_p6_20261207_blue_bridge_zp_v2",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.84",
    "--metrics-json", json.dumps(m_zp_v2), "--beats-baseline",
    "--author", "Gemini", "--auditor", "Claude_Opus_med+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", b_path,
    "--failure-mechanism", fm_zp_v2,
    "--lesson", (
        "Replacing a red M-dwarf colour extrapolation with a blue WD+MS bridge removes linear extrapolation error "
        "but swaps it for a population shift (93% WDs); additionally, Gaia DR4 populates pseudocolour on all "
        "sources, so 5p vs 6p astrometry must be separated using astrometric_params_solved rather than pseudocolour.notna()."
    ),
    "--ledger-chain-head", head_sha,
])

# 5. Verify complete DDRA SHA-256 hash chain!
verify_out = run_ddra(["feedback", "verify"])

with open(LEDGER, "r", encoding="utf-8") as f:
    final_lines = [json.loads(l) for l in f if l.strip()]

receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "git_lock_commit": "6d0e67079f2d841165ac28bd9fb7be7aecea9618",
    "manifest_path": os.path.join(PRE, "MANIFEST_P6.sha256"),
    "audit_bundle_path": b_path,
    "audit_bundle_sha256": b_sha,
    "prev_ledger_seq": prev_seq,
    "prev_ledger_head": prev_lines[-1]["entry_sha"],
    "new_ledger_seq": final_lines[-1]["seq"],
    "new_ledger_head": final_lines[-1]["entry_sha"],
    "total_entries": len(final_lines),
    "entries_added_seq": [e["seq"] for e in final_lines if e["seq"] > prev_seq],
    "methods_registered_provisional": ["gaia_dr4_bright_red_zp_chain_v2"],
    "methods_updated_provisional_with_5of5_techpass": ["gaia_dr4_aenfree_eccentric_epoch_search_v3"],
    "methods_promoted_qualified": [],
    "governance_note": "Zero overrides across all 6 phases: v3 passed 5/5 technically (Claude YES, Codex technical PASS + 1,242/1,242 bit-exact replay) but stayed PROVISIONAL under Codex's literal enforcement of the joint lock wording in PHASE6_PREREGISTRATION_LOCK.json.",
    "verify_output": verify_out,
}
rec_path = os.path.join(RES, "ddra_phase6_writeback_receipt.json")
with open(rec_path, "w", encoding="utf-8") as f:
    json.dump(receipt, f, indent=2)
print(f"\nSAVED PHASE-6 RECEIPT -> {rec_path}")
print(f"NEW LEDGER HEAD: seq={receipt['new_ledger_seq']}, sha={receipt['new_ledger_head']}")
