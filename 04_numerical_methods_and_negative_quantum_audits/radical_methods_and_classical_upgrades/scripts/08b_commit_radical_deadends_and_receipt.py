"""
Step 8b: Commit the 3 audited dead-end entries (using required `dead_<slug>` ID prefix)
continuing cleanly from seq=147 (after classical methods seq=144..147 committed cleanly),
verify cryptographic SHA-256 hash-chain integrity, and save the unified receipt JSON.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

BASE = Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_radical_methods_20261208")
COUNCIL = BASE / "council"
RES = BASE / "results"
DDRA_ROOT = Path(r"D:\BlobMath\BlobMath_20261201")
LEDGER = DDRA_ROOT / "ledgers" / "ddra_method_feedback.jsonl"

bundle_path = COUNCIL / "RADICAL_METHODS_DUAL_AUDIT_AND_REMEDIATION_BUNDLE_20261208.md"
b_sha = hashlib.sha256(bundle_path.read_bytes()).hexdigest()


def run_ddra(args: list[str]) -> str:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(DDRA_ROOT)
    cmd = [sys.executable, "-B", "-m", "ddra"] + args
    print(f"\n>>> DDRA: {' '.join(args[:4])} ...", flush=True)
    r = subprocess.run(cmd, cwd=str(DDRA_ROOT), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.stdout.strip():
        print(r.stdout.strip())
    if r.stderr.strip():
        print("STDERR:", r.stderr.strip())
    if r.returncode != 0:
        raise RuntimeError(f"DDRA command failed rc={r.returncode}: {args[:4]}")
    return r.stdout.strip()


def ledger_head() -> tuple[int, str]:
    lines = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    return int(lines[-1]["seq"]), str(lines[-1]["entry_sha"])


cur_seq, cur_head = ledger_head()
print(f"Resuming DDRA commit after seq={cur_seq} (sha={cur_head})")

# (seq 148 already committed: dead_gaia_dr4_quantum_phase_compiled_lcu_qsp_astrometry)

# 4. DEAD-END #2: ASTROMETRICALLY-CONSTRAINED SQD (AC-SQD) ADVANTAGE (failure_mechanism < 580 chars)
fm2 = (
    "(1) Physical category error: M and log g do NOT enter electronic H(B), and 0/19 real DR4 <10 pc WDs beat "
    "0.05 dex log g via perspective-accel v_gr (van Maanen 2: 0.086 dex; LAWD 96: 0.313 dex; LAWD 37: 0.136 dex). "
    "(2) Complex-Hermitian London-GIAO physics passes (|dE_GIAO|=1.78e-14 Ha, Brent B_c=683.93 MG, <S^2>=0 & 2, "
    "pre-sym herm<=5.83e-14 Ha), yet exact-FCI-seeded Aer SQD with FCI-informed recovery still loses to deterministic "
    "Epstein-Nesbet Selected-CI at 10% subspace on 16q D=784 (1.72x p=0, 2.3x p=1e-3, 3.9x p=1e-2)."
)
assert len(fm2) < 580, f"len={len(fm2)}"
run_ddra([
    "feedback", "record-dead-end",
    "--dead-end-id", "dead_gaia_dr4_ac_sqd_magnetic_wd_advantage",
    "--title", "Astrometrically-Constrained SQD (AC-SQD) Advantage for Magnetic White Dwarfs (Tested Proposal Dead-End)",
    "--domain", "astro_cosmology",
    "--failure-mechanism", fm2,
    "--evidence", (
        f"Verified in 05a_method2_wd_ac_bounds.json, 05_method2_ac_sqd_vs_hci.json (12q D=225/120 & 16q D=784, "
        f"20/5/3 seeds), and 05c_method2_remediation.json (B_c=683.926 MG, exact <S^2>; bundle SHA {b_sha[:16]})."
    ),
    "--firewall", (
        "Never claim Gaia astrometric mass enters electronic H(B) or that NISQ/Aer complex-SQD outperforms classical Selected-CI "
        "on small magnetic active spaces (D<=784). Scope: empirical non-advantage on tested 2D D<=784 benchmarks, not an impossibility "
        "proof for larger strongly correlated molecules beyond classical CI reach."
    ),
])

# 5. DEAD-END #3: 110D AP_XP QTDA SPEEDUP (LITERATURE-BASED)
run_ddra([
    "feedback", "record-dead-end",
    "--dead-end-id", "dead_gaia_dr4_apxp_110d_qtda_speedup",
    "--title", "110D Gaia BP/RP (ap_xp) Quantum Topological Data Analysis (QTDA) Speedup (Literature-Based Dead-End)",
    "--domain", "astro_cosmology",
    "--failure-mechanism", (
        "Literature-based workload dead-end (quantum advantage not demonstrated; no empirical QPU run performed): "
        "QTDA estimates normalized Betti numbers beta_k/|S_k| to additive error and faces O(N^2) pairwise-distance / boundary-oracle "
        "loading overhead for archived tabular point clouds without exponentially large sparse clique structure "
        "(Berry et al., PRX Quantum 5, 010319, 2024; unanimous blind R1/R2 council assessment)."
    ),
    "--evidence", (
        f"Literature-based assessment documented in R1/R2 dual audits (Claude Opus + ChatGPT gpt-6.1-sol) and "
        f"04_method3_astroqec_and_qso_vtheta.json (bundle SHA {b_sha[:16]})."
    ),
    "--firewall", (
        "Do NOT propose QTDA as a practical speedup for archived Gaia DR4 110D BP/RP spectra without an explicit "
        "end-to-end oracle-loading and Betti-density resource analysis proving advantage over classical Ripser/Gudhi."
    ),
    "--related-method", "gaia_dr4_hodge_l1_calibration_graph_audit",
])

# Verify cryptographic SHA-256 hash chain!
verify_out = run_ddra(["feedback", "verify"])
verify_json = json.loads(verify_out)
assert verify_json.get("passed") is True and verify_json.get("issues") == [], f"DDRA VERIFY FAILED: {verify_out}"

new_seq, new_head = ledger_head()
lines = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
added_seqs = [int(e["seq"]) for e in lines if int(e["seq"]) > 143]

receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "bundle_path": str(bundle_path),
    "bundle_sha256": b_sha,
    "prev_ledger_seq": 143,
    "prev_ledger_head": "71097108d7671b7d597259c5fc3542b3f6137abed8720bb6b36a75a7221a21c6",
    "new_ledger_seq": new_seq,
    "new_ledger_head": new_head,
    "entries_added_seq": added_seqs,
    "entries_committed": [
        "seq 144-145: gaia_dr4_exact_schur_nufft_1d_astrometric_periodogram (PROVISIONAL classical)",
        "seq 146-147: gaia_dr4_hodge_l1_calibration_graph_audit (PROVISIONAL classical diagnostic)",
        "seq 148: dead_gaia_dr4_quantum_phase_compiled_lcu_qsp_astrometry (DEAD-END)",
        "seq 149: dead_gaia_dr4_ac_sqd_magnetic_wd_advantage (DEAD-END)",
        "seq 150: dead_gaia_dr4_apxp_110d_qtda_speedup (DEAD-END literature-based)",
    ],
    "verify": verify_json,
}
rec_path = RES / "08_ddra_radical_methods_receipt.json"
rec_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8", newline="\n")
print(f"\n=== DDRA COMMIT VERIFIED ===\n  prev_seq=143 -> new_seq={new_seq} (added {added_seqs})\n  passed={verify_json['passed']}, issues={verify_json['issues']}\n  SAVED {rec_path}")
