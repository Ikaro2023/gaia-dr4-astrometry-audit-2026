"""
Step 44: Build Immutable Phase-5 Dual-Audit Bundle (`council/PHASE5_V3_DUAL_AUDIT_BUNDLE_20261207.md`),
execute strictly governed DDRA ledger writeback honoring 100% of unanimous Claude Opus + OpenAI Codex
rulings (ZERO override of failed pre-registered 6th-holdout sub-band boolean: `v3` registered strictly
PROVISIONAL with full verbatim caveats; `v2.1` preserved as completed failed pre-registered attempt),
verify full SHA-256 chain (`python -B -m ddra feedback verify`), and save receipt.
"""
import hashlib, json, os, subprocess, sys, time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
RES = os.path.join(BASE, "results")
PRE = os.path.join(BASE, "pre_registration")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

# 1. Assemble immutable Phase-5 dual-audit bundle (ALL 4 verbatim blind audits: v3 + v3-rep!)
b_path = os.path.join(COUNCIL, "PHASE5_V3_DUAL_AUDIT_BUNDLE_20261207.md")
d_v3   = open(os.path.join(COUNCIL, "PHASE5_V3_NEUTRAL_AUDIT_DOSSIER.md"), encoding="utf-8").read()
c_v3   = open(os.path.join(COUNCIL, "audit_phase5_v3_claude_opus.md"), encoding="utf-8").read()
x_v3   = open(os.path.join(COUNCIL, "audit_phase5_v3_codex_gpt61.md"), encoding="utf-8").read()
d_rep  = open(os.path.join(COUNCIL, "PHASE5_V3_REPLICATION_ADDENDUM_DOSSIER.md"), encoding="utf-8").read()
c_rep  = open(os.path.join(COUNCIL, "audit_phase5_v3rep_claude_opus.md"), encoding="utf-8").read()
x_rep  = open(os.path.join(COUNCIL, "audit_phase5_v3rep_codex_gpt61.md"), encoding="utf-8").read()
m_txt  = open(os.path.join(PRE, "MANIFEST_P5_V3.sha256"), encoding="utf-8").read()

bundle = f"""# PHASE-5 IMMUTABLE DUAL BLIND AUDIT BUNDLE — `gaia_dr4_aenfree_eccentric_epoch_search_v3` (2026-12-07)

- **UTC:** {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
- **Pre-Registration Commits:** `97b8589` (`v2.1`, 0-byte post-lock diff, FAIL V2/V3), `5a4696d` (`v3` 5th holdout, 0-byte post-lock diff, 5/5 PASS), `97664b1` (`v3-rep` untouched 6th holdout, 0-byte post-lock diff, pooled V1/V2/V3/V4/V5 PASS but locked 3-way sub-band V2 `u95<=5%` FAIL -> `ALL_5_CLAUSES_PASS=False`).
- **Independent Offline Verification (OpenAI Codex `gpt-6.1-sol` read-only sandbox):** `25/25` SHA-256 manifest hashes matched; `0`-byte post-lock diffs; `0` overlap with `1,799` blacklisted stars; `1,084/1,084` `v3` trials and `1,254/1,254` split-half `z` values replayed offline with bit-exact match from `data/p5_v3_consumed_transits.parquet`.
- **UNANIMOUS BINDING FINAL RULING (HONORED 100% — ZERO OVERRIDE):**
  - **`gaia_dr4_aenfree_eccentric_epoch_search_v3` → REGISTERED STRICTLY AS `PROVISIONAL`** (NOT `QUALIFIED`). While `v3` passed 5/5 on the 5th holdout (earning Codex `YES` on the 5th holdout alone) and `v3-rep` replicated V1, pooled V2 (`8/403=1.99%`, `u95=3.87%`), V3 (`2/300=0.67%`, `q99=+14.10`), V4 (`174/180=96.7%`, `P_ex=92.0%`), and V5 (`51/51=100%`, `P_ex=96.1%`), **BOTH auditors unanimously ruled `NO` on overriding `42`'s failed locked 3-way sub-band `u95<=5%` boolean (`3/133` `u95=6.42%`, `3/126` `u95=6.77%`, in-scope `2/126` `u95=5.60%`) and the unresolved holdout heterogeneity (`1/418` vs `8/403`, Fisher `p = 0.0188`).**
  - **`v2.1` → PRESERVED AS COMPLETED FAILED PRE-REGISTERED ATTEMPT** (`V2 10/372=2.69%` driven by `5/72=6.94%` bright `G<8.5`, `V3 8/300=2.67%` at `thr=10.0`).
  - **Coverage note (Codex check):** Combined `v3 + v3-rep` largest adjacent `G` gap is `0.114516 mag` (`13.161351` to `13.275867`).

---

## PART A — CLEAN SHA-256 MANIFEST (`pre_registration/MANIFEST_P5_V3.sha256`, 25 Files)

```text
{m_txt.strip()}
```

---

## PART B — ROUND 1 (`v3` 5th Holdout) NEUTRAL DOSSIER & VERBATIM BLIND AUDITS

### B1. Neutral Dossier (`council/PHASE5_V3_NEUTRAL_AUDIT_DOSSIER.md`)
{d_v3}

### B2. Verbatim Blind Audit — OpenAI Codex (`gpt-6.1-sol`, high, read-only sandbox)
{x_v3}

### B3. Verbatim Blind Audit — Claude Opus (`--model opus --effort medium`)
{c_v3}

---

## PART C — ROUND 2 (`v3-rep` Untouched 6th Holdout) ADDENDUM & VERBATIM FINAL BLIND AUDITS

### C1. Neutral Addendum (`council/PHASE5_V3_REPLICATION_ADDENDUM_DOSSIER.md`)
{d_rep}

### C2. Verbatim Final Audit — OpenAI Codex (`gpt-6.1-sol`, high, read-only sandbox)
{x_rep}

### C3. Verbatim Final Audit — Claude Opus (`--model opus --effort medium`)
{c_rep}
"""
open(b_path, "w", encoding="utf-8").write(bundle)
b_sha = hashlib.sha256(bundle.encode("utf-8")).hexdigest()
print(f"Wrote immutable Phase-5 bundle -> {b_path} | SHA-256 = {b_sha}")

with open(LEDGER, "r", encoding="utf-8") as f:
    prev_lines = [json.loads(l) for l in f if l.strip()]
prev_seq = prev_lines[-1]["seq"]
head_sha = prev_lines[-1]["entry_sha"]
print(f"Live DDRA head before Phase-5 writeback: seq={prev_seq}, sha={head_sha}")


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


# 2. Record honest completed failed pre-registered v2.1 attempt on parent v2
m_v21 = {
    "git_lock_commit": "97b85891b48adfc6f83f971403760ccaa139a586", "post_lock_diff_bytes": 0,
    "G_scope": [5.0, 16.0], "k_sys": 1.33, "thr_dbic_ecc": 10.0,
    "V1_calib_pass": True,
    "V2_all_period": [10, 372], "V2_in_scope": [8, 372], "V2_bright_5_8p5": [5, 72],
    "V3_matched_nulls": [8, 300], "V3_q99": 12.52,
    "V4_in_env_inj_366_hosts": [280, 282], "V4_p_exact_5pct": 0.9321,
    "V5_in_env_nss_asa": [54, 54], "V5_p_exact_5pct": 0.9259, "V5_sub_ruwe": [4, 4],
    "ALL_5_CLAUSES_PASS": False,
}
fm_v21 = (
    "Completed failed pre-registered v2.1 qualification attempt (commit 97b8589, 0-byte diff, unified non-NULL "
    "all_source_astrometry IPD cut, G in [5,16], thr=10.0). Passed V1 (calib), V4 (280/282=99.3% in-envelope "
    "injections across 366 hosts, 93.2% <5% P), and V5 (54/54=100% IPD-clean NSS, 4/4 sub-RUWE), but FAILED V2 "
    "(10/372=2.69% all-P, driven by 5/72=6.94% gated bright G<8.5) and V3 (8/300=2.67%, u95=5.17%, q99=+12.52). "
    "Motivated v3 scope (G in [8.5,16]) and thr=16.0."
)
assert len(fm_v21) < 580
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_aenfree_eccentric_epoch_search_v2",
    "--experiment-id", "gaia_dr4_frontiers_p5_20261207_v21_failed_attempt",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.70",
    "--metrics-json", json.dumps(m_v21),
    "--author", "Gemini", "--auditor", "Claude_Opus_med+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", b_path,
    "--failure-mechanism", fm_v21,
    "--lesson", (
        "Switching to unified non-NULL gaiadr4.all_source_astrometry proved 54/54=100% in-envelope NSS recall, "
        "while exposing two real operating limits at thr=10.0: bright gated G<8.5 stars trigger at 5/72=6.94% and "
        "1.33x matched-null q99 sits at +12.52 (requiring thr>=16.0 and G>=8.5)."
    ),
    "--ledger-chain-head", head_sha,
])
head_sha = refresh_head()

# 3. Register `gaia_dr4_aenfree_eccentric_epoch_search_v3` STRICTLY AS PROVISIONAL (honoring unanimous final ruling!)
run_ddra([
    "feedback", "register-method",
    "--method-id", "gaia_dr4_aenfree_eccentric_epoch_search_v3",
    "--title", "Gaia DR4 Unified-ASA IPD-Clean AEN-Free Eccentric Epoch Search (v3, G 8.5-16, thr=16)",
    "--category", "C02_DATA_HYGIENE_DIAGNOSTICS",
    "--domain", "astro_cosmology",
    "--mechanism", (
        "Canonical AEN-free eccentric Thiele-Innes epoch search (p3_epoch_engine.py SHA256 42F12AF7, k_sys=1.33, "
        "thr_dbic_ecc=16.0, P in [10,400] d) scoped to gaiadr4.all_source_astrometry non-NULL "
        "ipd_gof_harmonic_amplitude<0.15 & ipd_frac_multi_peak<=2, 8.5<=G<=16.0 (bright G<8.5 excluded); blind "
        "non-NSS searches require astrometry_origin='all_source_astrometry', finite parallax, ruwe<1.20, n_tr>=30."
    ),
    "--novelty", (
        "Validated across two consecutive disjoint holdouts (5th N=418 & 6th N=403, 0 overlap with 1,799 prior "
        "stars, 1,084/1,084 trials + 1,254/1,254 split-half z replayed offline by Codex): V1 calib, V3 nulls "
        "(4/300=1.33% & 2/300=0.67%, q99=+14.10), V4 injections (97.6% & 96.7%, 600 hosts), V5 IPD-clean NSS (92/92=100%)."
    ),
    "--claim-boundary", (
        "PROVISIONAL ONLY (unanimous Claude+Codex final ruling — ZERO override of failed 6th-holdout boolean). "
        "5th holdout (5a4696d) passed 5/5 (V2 1/418=0.24%); untouched 6th holdout (97664b1) passed V1, pooled V2 "
        "(8/403=1.99%, u95=3.87%), V3 (2/300=0.67%), V4 (174/180), V5 (51/51), but FAILED locked 3-way sub-band V2 "
        "u95<=5% (3/133 u95=6.42%, 3/126 u95=6.77%, in-scope 2/126 u95=5.60%) with holdout variance (1/418 vs 8/403, "
        "Fisher p=0.0188; cause unresolved). V2 is non-NSS candidate trigger rate, not single-star FPR; combined max G gap=0.1145 mag."
    ),
    "--callable-ref", "gaia_dr4_frontiers_20261207/scripts/39_p5_v3_final_qualified_holdout.py",
    "--author", "Gemini",
])
head_sha = refresh_head()

m_v3 = {
    "v3_5th_lock_commit": "5a4696de16188888fd0cfe35d0fb72c0f3b154e1",
    "v3_6th_rep_lock_commit": "97664b1516547b8f07294ca0a4293bcb4e1c33d0",
    "post_lock_diff_bytes": 0, "manifest_verified_files": 25,
    "codex_offline_replay_trials": [1084, 1084], "codex_offline_replay_z": [1254, 1254],
    "v3_5th_ALL_5_PASS": True,
    "v3_5th_V2_all_in": [1, 418], "v3_5th_V3_nulls": [4, 300], "v3_5th_V3_q99": 16.12,
    "v3_5th_V4_inj": [163, 167], "v3_5th_V4_p_ex": 0.9141, "v3_5th_V5_nss": [41, 41], "v3_5th_V5_sub_ruwe": [5, 5],
    "v3_6th_rep_ALL_5_PASS": False,
    "v3_6th_V2_pooled_all": [8, 403], "v3_6th_V2_pooled_in": [7, 403],
    "v3_6th_V2_subbands_u95": {"8.5_11": [3, 133, 0.0642], "11_12.5": [3, 126, 0.0677], "12.5_16": [2, 144, 0.0492]},
    "v3_6th_V3_nulls": [2, 300], "v3_6th_V3_q99": 14.10,
    "v3_6th_V4_inj": [174, 180], "v3_6th_V4_p_ex": 0.920, "v3_6th_V5_nss": [51, 51], "v3_6th_V5_sub_ruwe": [1, 1],
    "holdout_5th_vs_6th_fisher_p": 0.0188,
    "descriptive_combined_V2": [9, 821], "descriptive_combined_V3": [6, 600], "descriptive_combined_V5": [92, 92],
    "combined_max_adjacent_G_gap_mag": 0.114516,
    "auditors_verdict": "PROVISIONAL_6TH_HOLDOUT_SUBBAND_U95_FAILED_NO_OVERRIDE",
}
fm_v3 = (
    "Kept PROVISIONAL per unanimous Claude Opus + OpenAI Codex final ruling (ZERO override of locked boolean). "
    "5th holdout (5a4696d) passed 5/5 (Codex YES, 1084/1084 offline replay verified; Claude requested 6th "
    "replication). Untouched 6th holdout (97664b1) replicated V1, pooled V2 (8/403=1.99%, u95=3.87%), V3 "
    "(2/300=0.67%, q99=+14.10), V4 (174/180=96.7%), V5 (51/51=100%), but FAILED locked 3-way sub-band V2 "
    "u95<=5% (3/133 u95=6.42%, 3/126 u95=6.77%; in-scope 2/126 u95=5.60%) with holdout heterogeneity (1/418 vs "
    "8/403, Fisher p=0.0188; cause unresolved)."
)
assert len(fm_v3) < 580
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_aenfree_eccentric_epoch_search_v3",
    "--experiment-id", "gaia_dr4_frontiers_p5_20261207_v3_5th_and_6th_rep",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.88",
    "--metrics-json", json.dumps(m_v3), "--beats-baseline",
    "--author", "Gemini", "--auditor", "Claude_Opus_med+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", b_path,
    "--failure-mechanism", fm_v3,
    "--lesson", (
        "Pre-registered confirmatory per-stratum Wilson bounds require sizing each stratum to N>=250 so a true "
        "~1-2% non-NSS candidate rate can reliably achieve u95<=5%; real non-NSS trigger rates also exhibit "
        "holdout-to-holdout variance (1/418 vs 8/403, p=0.019) that must be vetted externally before QUALIFIED."
    ),
    "--ledger-chain-head", head_sha,
])

# 4. Verify entire SHA-256 hash chain!
verify_out = run_ddra(["feedback", "verify"])

with open(LEDGER, "r", encoding="utf-8") as f:
    final_lines = [json.loads(l) for l in f if l.strip()]

receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "git_lock_commits": {
        "v21_lock": "97b85891b48adfc6f83f971403760ccaa139a586",
        "v3_5th_lock": "5a4696de16188888fd0cfe35d0fb72c0f3b154e1",
        "v3_6th_rep_lock": "97664b1516547b8f07294ca0a4293bcb4e1c33d0",
    },
    "manifest_path": os.path.join(PRE, "MANIFEST_P5_V3.sha256"),
    "audit_bundle_path": b_path,
    "audit_bundle_sha256": b_sha,
    "prev_ledger_seq": prev_seq,
    "prev_ledger_head": prev_lines[-1]["entry_sha"],
    "new_ledger_seq": final_lines[-1]["seq"],
    "new_ledger_head": final_lines[-1]["entry_sha"],
    "total_entries": len(final_lines),
    "entries_added_seq": [e["seq"] for e in final_lines if e["seq"] > prev_seq],
    "methods_registered_provisional": ["gaia_dr4_aenfree_eccentric_epoch_search_v3"],
    "methods_promoted_qualified": [],
    "verify_output": verify_out,
}
rec_path = os.path.join(RES, "ddra_phase5_writeback_receipt.json")
with open(rec_path, "w", encoding="utf-8") as f:
    json.dump(receipt, f, indent=2)
print(f"\nSAVED PHASE-5 RECEIPT -> {rec_path}")
print(f"NEW LEDGER HEAD: seq={receipt['new_ledger_seq']}, sha={receipt['new_ledger_head']}")
