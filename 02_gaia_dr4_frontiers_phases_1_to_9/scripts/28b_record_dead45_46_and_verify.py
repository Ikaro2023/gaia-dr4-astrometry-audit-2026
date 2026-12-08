"""
Step 28B: Record unanimously warranted, narrowed DEAD-45 & DEAD-46 (<580 chars each),
verify the full DDRA SHA-256 chain (`seq 88`, `issues: []`), and save
`results/ddra_phase3_writeback_receipt.json`.
"""
import hashlib, json, os, subprocess, sys, time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
RES = os.path.join(BASE, "results")
PRE = os.path.join(BASE, "pre_registration")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

bundle_path = os.path.join(COUNCIL, "PHASE3_DUAL_AUDIT_BUNDLE_20261207.md")
bundle_sha = hashlib.sha256(open(bundle_path, "rb").read()).hexdigest()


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


de45_mech = (
    "Frozen PAIR_M1 Dyn_OR (Kepler_2x_MC 100k p<0.00135 OR Geom_Angle) failed pre-registered general "
    "triple classification on 710 unseen DR4 PAIR_M1 pairs across 12 pixels (413 fresh + 297 reused from "
    "Phase-2, zero dev overlap): recall on Tokovinin MSC(Nc>=3)+SB9 triples is 4/40=10.0% (95% CI [4.0, "
    "23.1]%; 3/18 fresh-only), AUROC(Gamma_K)=0.463, OR=0.41 vs 14 quiet-RV controls (3/14=21.4% FPR) and "
    "0.54 [0.19, 1.55] vs 670 non-lit pairs. RVS-flag adjudication is uninformative due to slit blending."
)
de46_mech = (
    "Frozen 4-harmonic scan-law period-window filter ([63.0, 91.3, 126.0, 182.6 d] +/-5%) failed registered "
    "enrichment on bulk DR4 NssTwoBodyOrbit solutions in P=[35, 250] d across 48 shards (10 pixels, N=10,968 "
    "unseen orbits, zero dev overlap): Low-SNR Orbital (sig<10) 696/3787=18.38% (OR=0.876 [0.765, 1.004]) "
    "and OrbitalAlternative 64/305=20.98% (OR=1.033 [0.769, 1.389]) vs true SB1+SB2+EB 415/2030=20.44%, both "
    "excluding OR>=1.5 while rejecting ~20% of true orbits. Dark-tail enrichment is dev-only (holdout N=3)."
)
assert len(de45_mech) < 580 and len(de46_mech) < 580

run_ddra([
    "feedback", "record-dead-end",
    "--dead-end-id", "DEAD-45",
    "--title", "Frozen PAIR_M1 Dyn_OR as a General Hierarchical-Triple Classifier on Gaia DR4 Resolved Pairs",
    "--domain", "astro_cosmology",
    "--failure-mechanism", de45_mech,
    "--evidence", (
        "gaia_dr4_frontiers_20261207/scripts/22 + 22b (p3_gate2c_external_truth_pairm1_holdout.parquet, N=710 "
        "unseen pairs, 40 MSC+SB9 positives, git lock f9fe21c6); unanimously warranted & scoped by Claude Opus + Codex."
    ),
    "--firewall", (
        "Do NOT deploy PAIR_M1 Kepler_2x_MC or Geom_Angle as a general hierarchical-triple classifier or claim "
        "high triple recall from endogenous PAIR_M1 m2 splits; do not use tight-pair Gaia RVS flags as unblended truth."
    ),
    "--related-method", "gaia_dr4_kepler_closure_and_epoch_veto_v1",
])

run_ddra([
    "feedback", "record-dead-end",
    "--dead-end-id", "DEAD-46",
    "--title", "Frozen 4-Harmonic Scan-Law Period-Window Filter as a Bulk Gaia DR4 NssTwoBodyOrbit Veto",
    "--domain", "astro_cosmology",
    "--failure-mechanism", de46_mech,
    "--evidence", (
        "gaia_dr4_frontiers_20261207/scripts/23 (p3_gate1b_alias_holdout_orbits.parquet, N=10,968 orbits in "
        "P=[35, 250] d, git lock f9fe21c6); unanimously warranted & scoped by Claude Opus + Codex."
    ),
    "--firewall", (
        "Do NOT apply the 4-harmonic +/-5% period-window veto as a bulk contamination filter on general Gaia DR4 "
        "Orbital or OrbitalAlternative catalogs (it rejects ~20% of genuine orbits with no bulk enrichment)."
    ),
    "--related-method", "gaia_dr4_parallax_bias_and_alias_veto_v1",
])

verify_out = run_ddra(["feedback", "verify"])

with open(LEDGER, "r", encoding="utf-8") as f:
    final_lines = [json.loads(l) for l in f if l.strip()]

receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "git_lock_commit": "f9fe21c69004b932cdf8c2d37a72d6b4e0441dc3",
    "git_exec_commit": "66b17f30df3583a0e666be156f4260661c0e0a02",
    "manifest_path": os.path.join(PRE, "MANIFEST_P3.sha256"),
    "audit_bundle_path": bundle_path,
    "audit_bundle_sha256": bundle_sha,
    "prev_ledger_seq": 82,
    "prev_ledger_head": "ef8be1d52bab1039cb262c844577dfe6b8644862ffe3639b3ef75a9d8d4a6eb3",
    "new_ledger_seq": final_lines[-1]["seq"],
    "new_ledger_head": final_lines[-1]["entry_sha"],
    "total_entries": len(final_lines),
    "entries_added_seq": [e["seq"] for e in final_lines if e["seq"] > 82],
    "methods_registered_provisional": ["gaia_dr4_aenfree_eccentric_epoch_search_v1"],
    "dead_ends_added": ["DEAD-45", "DEAD-46"],
    "verify_output": verify_out,
}
rec_path = os.path.join(RES, "ddra_phase3_writeback_receipt.json")
with open(rec_path, "w", encoding="utf-8") as f:
    json.dump(receipt, f, indent=2)

print(f"\nSAVED PHASE-3 CRYPTOGRAPHIC RECEIPT -> {rec_path}")
print(f"NEW LEDGER HEAD: seq={receipt['new_ledger_seq']}, sha={receipt['new_ledger_head']}")
