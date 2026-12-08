"""
Step 19B: Record unanimously warranted, strictly scoped DEAD-42 (next free ledger ID after DEAD-41)
for the PAIR_M1 standalone IPD multi-peak blend veto, verify the full SHA-256 hash chain via
`python -B -m ddra feedback verify`, and write `results/ddra_phase2_writeback_receipt.json`.
"""
import hashlib, json, os, subprocess, sys, time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
RES = os.path.join(BASE, "results")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

bundle_path = os.path.join(COUNCIL, "PHASE2_DUAL_AUDIT_BUNDLE_20261207.md")
bundle_sha = hashlib.sha256(open(bundle_path, "rb").read()).hexdigest()
dr4_lib_sha = hashlib.sha256(open(os.path.join(BASE, "scripts", "dr4_lib.py"), "rb").read()).hexdigest()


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


de42_mech = (
    "Using sep < 0.35 arcsec AND ipd_frac_multi_peak > 10% as a standalone contamination/anomaly veto on "
    "resolved Gaia DR4 PAIR_M1 visual binaries is structurally confounded because normal resolved close pairs "
    "naturally produce multi-peak IPD signals. On 297 unseen 100%-sky PAIR_M1 pairs (zero dev overlap), it "
    "triggered on 160/250 (64.0%) of normal-mass proxy controls (H2: 0.5-1.5 M_sun) vs only 16/47 (34.0%) of "
    "high-mass anomalous proxy pairs (H1: m2>=1.8 M_sun; reverse Fisher p=1.33e-4), inflating OR-composite H2 rate to 73.6%."
)
assert len(de42_mech) < 590

run_ddra([
    "feedback", "record-dead-end",
    "--dead-end-id", "DEAD-42",
    "--title", "Standalone IPD Multi-Peak (>10%) + sep < 0.35 arcsec Blend Veto on Resolved PAIR_M1 Pairs",
    "--domain", "astro_cosmology",
    "--failure-mechanism", de42_mech,
    "--evidence", (
        "gaia_dr4_frontiers_20261207/scripts/13b + 15b + 18b (prog2c_pairm1_holdout_h1/h2.parquet, N=47 H1 vs "
        "N=250 H2, zero overlap with 256 dev IDs); unanimously warranted & scoped by Claude Opus + Codex (proposed as DEAD-38, assigned global ID DEAD-42)."
    ),
    "--firewall", (
        "Do NOT apply sep<0.35 arcsec & ipd_frac_multi_peak>10% as a contamination veto on resolved PAIR_M1 "
        "visual binaries (keep IPD blend checks strictly for unresolved single-source photocenter solutions)."
    ),
    "--related-method", "gaia_dr4_kepler_closure_and_epoch_veto_v1",
])

verify_out = run_ddra(["feedback", "verify"])

with open(LEDGER, "r", encoding="utf-8") as f:
    final_lines = [json.loads(l) for l in f if l.strip()]

receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "dr4_lib_sha256": dr4_lib_sha,
    "audit_bundle_path": bundle_path,
    "audit_bundle_sha256": bundle_sha,
    "prev_ledger_seq": 74,
    "prev_ledger_head": "97dc7e4737b3a0e9300087a6b25d755547b74b1384ec7d133c803b25c59e1818",
    "new_ledger_seq": final_lines[-1]["seq"],
    "new_ledger_head": final_lines[-1]["entry_sha"],
    "total_entries": len(final_lines),
    "entries_added_seq": [75, 76, 77],
    "dead_ends_added": ["DEAD-42"],
    "errata_documented_not_dead_end": ["approx_wide_binary_vtilde_omitting_sqrt_s_over_a"],
    "verify_output": verify_out,
}
rec_path = os.path.join(RES, "ddra_phase2_writeback_receipt.json")
with open(rec_path, "w", encoding="utf-8") as f:
    json.dump(receipt, f, indent=2)

print(f"\nSAVED PHASE-2 CRYPTOGRAPHIC RECEIPT -> {rec_path}")
print(f"NEW LEDGER HEAD: seq={receipt['new_ledger_seq']}, sha={receipt['new_ledger_head']}")
