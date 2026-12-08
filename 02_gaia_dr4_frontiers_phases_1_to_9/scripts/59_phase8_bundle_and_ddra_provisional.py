"""
Step 59: Archive immutable Phase-8 Dual-Audit Bundle (`council/PHASE8_DUAL_AUDIT_BUNDLE_20261207.md`)
and record `gaia_dr4_bright_red_zp_chain_v4` STRICTLY AS `PROVISIONAL` (`DEVELOPMENT_REVIEW`) in DDRA
following unanimous NO from strictly blind dual audit (Claude Opus NO + OpenAI Codex NO; zero overrides!).
"""
import hashlib
import json
import os
import subprocess
import sys
import time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
RES = os.path.join(BASE, "results")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

d_txt = open(os.path.join(COUNCIL, "PHASE8_NEUTRAL_AUDIT_DOSSIER.md"), encoding="utf-8").read()
c_txt = open(os.path.join(COUNCIL, "audit_phase8_claude_opus.md"), encoding="utf-8").read()
x_txt = open(os.path.join(COUNCIL, "audit_phase8_codex_gpt61.md"), encoding="utf-8").read()
m_txt = open(os.path.join(BASE, "MANIFEST_P8.sha256"), encoding="utf-8").read()

bundle = f"""# PHASE-8 IMMUTABLE DUAL BLIND AUDIT BUNDLE (`gaia_dr4_bright_red_zp_chain_v4`, 2026-12-07)

- **UTC:** {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
- **Pre-Execution Standalone Lock Commit:** `6abffdcbad8936a717c74112241f1f5d78a2632d` (parent `aa3137f3a67500a9333f58898364c3483bc74067`)
- **Audited Execution Commit (16/16 manifest files git-tracked):** `5e4c1d0448ab1686fc776c1ec04850c13c848d2d`
- **Independent Verification (OpenAI Codex `gpt-6.1-sol`, high, read-only sandbox):**
  - `0-byte` diff against `6abffdc` on all locked assets; `8/8` frozen lock hashes match; `16/16` manifest hashes & git-tracking verified (`14/16` match LF git blobs directly, `2/16` CRLF JSONs).
  - **802/802 numeric scalars and 15/15 Booleans matched bit-identically on offline replay** (`0.28–0.63 s`, zero prior JSON reads).
- **BINDING GOVERNANCE DECISION (ZERO OVERRIDES):**
  - **UNANIMOUS `NO` (Claude Opus: `NO` + OpenAI Codex: `NO`) → RETAINED STRICTLY AS `PROVISIONAL` (`DEVELOPMENT_REVIEW`)**
  - Substantive scientific blockers surfaced independently by the two referees:
    1. **OpenAI Codex:** `78.41%` (`6,744/8,601`) of SMC `[0.15, 0.90]` faint stars lie at `BP-RP >= 0.65` (`med BP-RP = 0.854, med G = 19.14 -> M_G = +0.16`), representing the blue-shifted metal-poor SMC red clump rather than a pure main-sequence sample (invalidating the "100% red-clump-free MS" claim); plus omitted shared-Mid covariance (`0.01 uas`), pre-audit row filtering defect, centroid offset (`0.04–0.08 deg`), and CRLF manifest portability issue.
    2. **Claude Opus:** Reused Phase-7 LMC field centres (not blind); unreconciled Phase-7↔8 LMC `[0.2, 0.6)` bin shift (`-14.02` vs `+1.23/-1.20`); SQL-filtered `unreliable_astrometry == False` trivial by construction; untested `7.4–9.7 uas` gap between `(QSO + bridge)` and direct LMC/SMC geometric EB Mid parallaxes (untested Mid-tier foreground vs local Magellanic regional ZP patch); `chi2/dof = 2.2–2.7` inter-group dispersion.

---

## PART A — SHA-256 MANIFEST (`MANIFEST_P8.sha256`, 16/16 Git-Tracked)

```text
{m_txt.strip()}
```

---

## PART B — NEUTRAL AUDIT DOSSIER (`council/PHASE8_NEUTRAL_AUDIT_DOSSIER.md`)

{d_txt}

---

## PART C — VERBATIM STRICTLY BLIND AUDIT: CLAUDE OPUS (Read-Only `Read,Glob,Grep`)

{c_txt}

---

## PART D — VERBATIM STRICTLY BLIND AUDIT: OPENAI CODEX (`gpt-6.1-sol`, high, Read-Only Sandbox)

{x_txt}
"""

b_path = os.path.join(COUNCIL, "PHASE8_DUAL_AUDIT_BUNDLE_20261207.md")
with open(b_path, "w", encoding="utf-8") as f:
    f.write(bundle)
b_sha = hashlib.sha256(open(b_path, "rb").read()).hexdigest()
print(f"Wrote immutable Phase-8 audit bundle -> {b_path} | SHA-256 = {b_sha}")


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


with open(LEDGER, "r", encoding="utf-8") as f:
    prev_lines = [json.loads(l) for l in f if l.strip()]
prev_seq = prev_lines[-1]["seq"]
head_sha = prev_lines[-1]["entry_sha"]
print(f"Live DDRA head before Phase-8 writeback: seq={prev_seq}, sha={head_sha}")

run_ddra([
    "feedback", "register-method",
    "--method-id", "gaia_dr4_bright_red_zp_chain_v4",
    "--title", "Gaia DR4 Multi-Hemisphere 7-GC + LMC + SMC Blue Bridge & 6p Covariance ZP Chain (v4, PROVISIONAL)",
    "--category", "C02_DATA_HYGIENE_DIAGNOSTICS",
    "--domain", "astro_cosmology",
    "--mechanism", (
        "100% self-contained raw-Parquet Gaia DR4 bright-star ZP chain combining Milliquas QSO z_QSO(G_eff), "
        "3 non-WD matched-aperture bridges (7 multi-hemisphere GCs [0.40,0.95] N=46,304; 6 LMC fields [0.15,0.90] "
        "N=21,416; 4 SMC fields [0.15,0.90] N=8,601) cross-checked vs All-Sky Blue WB (N=1,243), plus 2D-(G,BP-RP) "
        "bright-WB step (-2.83+-1.05), DR4 parallax_pseudocolour_corr covariance audit, and 5.85 uas spatial floor."
    ),
    "--novelty", (
        "Passed 5/5 locked mechanical gates (Z1-Z5=True) and verified 802/802 bit-exact offline replay by Codex: "
        "7-GC (-1.25+-0.90, North-South +0.09s), LMC (+1.42+-0.89), SMC (+0.32+-1.91), Joint All-MS (+0.12+-0.90), "
        "explaining +7.95s/+7.07s/+3.12s delta_nu_eff slopes via formal 6p covariance (+0.25s/-1.05s/+0.12s residual)."
    ),
    "--claim-boundary", (
        "PROVISIONAL ONLY (unanimous NO from Claude Opus + OpenAI Codex; zero overrides). SMC [0.15,0.90] contains "
        "78.4% metal-poor red-clump candidates (med BP-RP=0.854, M_G=+0.16), falsifying pure-MS red-clump-free claim; "
        "LMC reused Phase-7 centres; Phase-7<->8 bin shift and 7.4-9.7 uas QSO+bridge vs Magellanic EB gap require "
        "explicit reconciliation. All H0 values are fixed-ZP sensitivity figures only; 5.85 uas floor conditional."
    ),
    "--callable-ref", "gaia_dr4_frontiers_20261207/scripts/56_p8_zp_v4_multihemisphere_qualified.py",
    "--author", "Gemini",
])
head_sha = refresh_head()

m_zp4 = {
    "standalone_lock_commit": "6abffdcbad8936a717c74112241f1f5d78a2632d",
    "execution_commit": "5e4c1d0448ab1686fc776c1ec04850c13c848d2d",
    "post_lock_diff_bytes": 0, "manifest_verified": [16, 16],
    "codex_bit_exact_scalars": [802, 802], "gates_Z1_Z5": [True, True, True, True, True],
    "bridge_7gc_uas": [-1.25, 0.90], "bridge_lmc_uas": [1.42, 0.89], "bridge_smc_uas": [0.32, 1.91],
    "bridge_allms_uas": [0.12, 0.90], "bridge_wb90_uas": [-4.96, 3.34],
    "dnu_cov_excess_sigma": {"7GC": 0.25, "LMC": -1.05, "SMC": 0.12, "BlueWB": 2.50},
    "smc_frac_bprp_ge_0p65": 0.7841,
    "zp_off_allms": [9.05, 6.94], "zp_off_wb": [14.19, 7.42],
    "auditors_verdict": "UNANIMOUS_NO_KEPT_PROVISIONAL_ZERO_OVERRIDES",
}
fm_zp4 = (
    "Retained strictly PROVISIONAL under unanimous blind NO (Claude Opus NO + OpenAI Codex NO; zero override). "
    "Codex showed 78.4% of SMC [0.15,0.90] sits at med BP-RP=0.854, M_G=+0.16 (metal-poor SMC red clump), "
    "falsifying pure-MS red-clump-free claim. Opus noted reused Phase-7 LMC centres, unreconciled P7-P8 bin jump, "
    "SQL-trivial unreliable_astrometry check, and untested 7.4-9.7 uas QSO+bridge vs Magellanic geometric EB gap."
)
assert len(fm_zp4) < 580

run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_bright_red_zp_chain_v4",
    "--experiment-id", "gaia_dr4_frontiers_p8_20261207_zp_v4_multihemisphere",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.86",
    "--metrics-json", json.dumps(m_zp4), "--beats-baseline",
    "--author", "Gemini", "--auditor", "Claude_Opus_high+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", b_path,
    "--failure-mechanism", fm_zp4,
    "--lesson", (
        "Metal-poor SMC red clump shifts blueward to BP-RP~0.85 (M_G~+0.16), invalidating fixed colour cuts as "
        "pure-MS claims; qualification requires extinction-aware CMD population audit, genuinely new blind sky fields, "
        "direct local-QSO vs geometric-EB Magellanic patch test, and Mid-tier foreground ablation."
    ),
    "--ledger-chain-head", head_sha,
])
verify_out = run_ddra(["feedback", "verify"])

with open(LEDGER, "r", encoding="utf-8") as f:
    final_lines = [json.loads(l) for l in f if l.strip()]

receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "method_id": "gaia_dr4_bright_red_zp_chain_v4",
    "disposition": "PROVISIONAL",
    "auditors_verdict": {"claude_opus": "NO", "openai_codex": "NO"},
    "audit_bundle_path": b_path,
    "audit_bundle_sha256": b_sha,
    "prev_ledger_seq": prev_seq,
    "new_ledger_seq": final_lines[-1]["seq"],
    "new_ledger_head": final_lines[-1]["entry_sha"],
    "entries_added_seq": [e["seq"] for e in final_lines if e["seq"] > prev_seq],
    "verify_output": verify_out,
}
rec_path = os.path.join(RES, "ddra_phase8_provisional_receipt.json")
with open(rec_path, "w", encoding="utf-8") as f:
    json.dump(receipt, f, indent=2)
print(f"\nSAVED PHASE-8 PROVISIONAL RECEIPT -> {rec_path} | NEW HEAD seq={receipt['new_ledger_seq']}")
