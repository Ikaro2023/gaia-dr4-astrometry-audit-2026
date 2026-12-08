"""
11_archive_bundle_and_ddra_writeback.py
1. Archives the immutable Round-2 Dual Blind Audit Bundle (`council/R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md`)
   containing all R1 + R2 verbatim reviews (Claude Opus + ChatGPT gpt-6.1-sol) and SHA-256 manifest.
2. Records into the DDRA cryptographic ledger (D:\\BlobMath\\BlobMath_20261201\\ledgers\\ddra_method_feedback.jsonl):
   - DEAD-54 (MEASURED_NEGATIVE): Grover/Durr-Hoyer FTQC Gaia DR4 Eccentric Orbit Search
   - DEAD-55 (MEASURED_NEGATIVE): FTQC QAE Extreme-Tail FAP (1e-7..1e-9) vs Classical AMS
   - PROVISIONAL (DEVELOPMENT_REVIEW): gaia_dr4_quantum_pilot_diagnostics_and_p3_2dgp_v1
     (with 100% of Claude Opus + ChatGPT R2 audit caveats and protocol deviations preserved verbatim; 0 overrides!)
3. Runs `ddra feedback verify` and saves `results/ddra_quantum_gaia_pilot_receipt.json`.
"""
import hashlib, json, os, pathlib, subprocess, sys, time

ROOT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208")
COUNCIL = ROOT / "council"
RES = ROOT / "results"
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()

manifest_files = [
    "pre_registration/PILOT_PREREGISTRATION_LOCK.json",
    "lean/GaiaQuantumCrossoverAndLong.lean",
    "results/01_hexagonmath_survey.json",
    "results/04_p2_xover_quantization_ftqc_ams.json",
    "results/05_classical_gaia_dr4_upgrades.json",
    "results/06a_8_gaia_score_tables.json",
    "results/06c_h2_and_tuna9_manifest.json",
    "results/07_live_azure_h2e_8gaia_verified.json",
    "results/08_live_tuna9_5jobs_verified.json",
    "figures/fig1_gaia_quantum_xover_and_ams.png",
    "figures/fig2_hardware_h2e_tuna9_and_p3_mira.png",
]
manifest_lines = [f"{sha256(ROOT / fn)}  {fn}" for fn in manifest_files]
manifest_path = ROOT / "MANIFEST_PILOT.sha256"
manifest_path.write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")

bundle_txt = f"""# IMMUTABLE DUAL BLIND AUDIT BUNDLE: Gaia DR4 x Quantum Computing Pilot (2026-12-08)

- **UTC:** {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
- **Pre-Registration Lock SHA-256:** `{sha256(ROOT / "pre_registration/PILOT_PREREGISTRATION_LOCK.json")}`
- **Binding Governance Decision (ZERO OVERRIDES — 100% Unanimous Claude Opus + ChatGPT `gpt-6.1-sol`):**
  1. **`DEAD-54` (`MEASURED_NEGATIVE`):** Grover/Durr-Hoyer FTQC Gaia DR4 Eccentric Orbit Search fails the registered 10x robust speedup criterion under stated resource/baseline models (at 10^6 Toffoli/s compute-only: 1.84x slower than measured local CPU at M=10^12; at 10^6 T/s Gidney 4-T: 7.37x slower than local CPU and ~5,610x slower than assumed H100; M*_CPU=5.43e13, M*_H100=3.14e19 in T/s).
  2. **`DEAD-55` (`MEASURED_NEGATIVE`):** FTQC QAE for extreme-tail Gaia DR4 FAP (p=1e-7..1e-9) loses to measured classical Adaptive Multilevel Splitting (0.23 s/rep at p=1e-7; 0.30 s extrapolated at p=1e-9) by ~10^7-10^9x under Gaussian simulator assumptions; simulator tails do not validate real Gaia instrumental tails.
  3. **`PROVISIONAL` (`DEVELOPMENT_REVIEW`) — NO BLANKET GATE PASSES:**
     - **H2-1E Prepaid-QROM+Comparator:** Protocol deviations explicitly recorded (8 templates executed instead of locked 16; 42.75 free eHQCs billed vs locked 40.0 cap; emulator not QPU; classically precomputed scores & known K for Long); descriptive modified result 165/192 = 85.94% (+54.69 pp over uniform, 8/8 positive, within-shot SE 2.28 pp).
     - **Tuna-9 Real QPU (40,960 shots, 5 jobs 1810309..1810346):** NEGATIVE/INCONCLUSIVE on single-iter Gaia min-CZ (Job 1810312: 12.13% vs 12.5% ideal / 13.83% biased null, underperforming 24-CZ SWAP 18.04%); synthetic K=2/8 witness 73.33% (Job 1810346); +95.6 deg/CCZ q[1] Z-drift downgraded to unverified post-hoc hypothesis.
     - **Classical P2 v5:** G6-P2 FAILED registered >=5 pp detection recall (+2.20 pp midpoint, +1.70 pp high-e); keep frozen v4. (+8.70 pp high-e period recovery is non-preregistered secondary metric.)
     - **Classical P3 Mira GP:** G6-P3 FAILED as pre-registered (12/12 Cepheids exceeded M3-M1 > 5). Exploratory M3-M2 discriminant (15/17 Miras vs 1/12 Cepheids, two-sided MW p=8.90e-5, AUC=0.9363 on N=29 stars / 2,307 transits) requires fresh color-span-matched validation.

## PART A — SHA-256 MANIFEST (`MANIFEST_PILOT.sha256`)
```text
{chr(10).join(manifest_lines)}
```

## PART B — VERBATIM R1 CONSULTATION (CLAUDE OPUS)
{(COUNCIL / "r1_consult_claude_opus.md").read_text(encoding="utf-8")}

## PART C — VERBATIM R1 CONSULTATION (CHATGPT gpt-6.1-sol)
{(COUNCIL / "r1_consult_chatgpt_gpt61.md").read_text(encoding="utf-8")}

## PART D — VERBATIM R2 POST-PILOT AUDIT (CLAUDE OPUS)
{(COUNCIL / "r2_audit_claude_opus.md").read_text(encoding="utf-8")}

## PART E — VERBATIM R2 POST-PILOT AUDIT (CHATGPT gpt-6.1-sol)
{(COUNCIL / "r2_audit_chatgpt_gpt61.md").read_text(encoding="utf-8")}
"""

b_path = COUNCIL / "R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md"
b_path.write_text(bundle_txt, encoding="utf-8")
b_sha = sha256(b_path)
print(f"Wrote immutable audit bundle -> {b_path} | SHA-256 = {b_sha}", flush=True)

def run_ddra(args):
    r = subprocess.run([sys.executable, "-B", "-m", "ddra"] + args, cwd=DDRA_ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout.strip())
    if r.returncode != 0:
        raise RuntimeError(f"DDRA failed: {r.stderr}")
    return r.stdout.strip()

def get_head():
    lines = [json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()]
    return lines[-1]["seq"], lines[-1]["entry_sha"]

prev_seq, head_sha = get_head()
existing_methods = {json.loads(l).get("payload", {}).get("method_id") for l in open(LEDGER, encoding="utf-8") if l.strip()}

def register_if_new(mid, title, cat, dom, mech, nov, bound, ref):
    if mid not in existing_methods:
        run_ddra([
            "feedback", "register-method",
            "--method-id", mid, "--title", title, "--category", cat, "--domain", dom,
            "--mechanism", mech, "--novelty", nov, "--claim-boundary", bound, "--callable-ref", ref, "--author", "Gemini",
        ])
        existing_methods.add(mid)

# 1. Register DEAD-54 & DEAD-55
register_if_new(
    "dead54_grover_gaia_dr4_orbit_search",
    "DEAD-54: Grover / Durr-Hoyer FTQC Gaia DR4 Eccentric Orbit Search Arithmetic Barrier",
    "C02_DATA_HYGIENE_DIAGNOSTICS", "quantum_computing",
    "Auditable operation-count model for reversible fixed-point Kepler+WLS oracle (b_frac*=20 measured on 4 real Gaia stars; b_tot=28 assumed; 5.41M Toffolis = 21.63M T Gidney at n=41) vs measured PyTorch local CPU (433,689 tpl/s) and assumed H100 (3.3e8 tpl/s).",
    "Demonstrates empirically and via Lean 4 arithmetic bounds that quadratic Grover speedup fails registered 10x practical advantage at all physical M <= 10^12 (1.84x slower at 10^6 Toffoli/s; 7.37x slower at 10^6 T/s vs local CPU; ~5,610x vs H100).",
    "Model-bounded to stated Kepler+WLS workload, operation-count estimate, and hardware rates (not a universal impossibility proof; at extreme 10^8 T/s beats local CPU 13.6x at M=10^12 while still losing 56x to H100).",
    str(ROOT / "scripts" / "04_p2_xover_quantization_and_ftqc_audit.py"),
)
_, head_sha = get_head()
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "dead54_grover_gaia_dr4_orbit_search",
    "--experiment-id", "gaia_dr4_quantum_pilot_20261208_dead54_grover_xover",
    "--domain", "quantum_computing", "--split", "locked_holdout", "--disposition", "MEASURED_NEGATIVE", "--reward", "0.0",
    "--metrics-json", json.dumps({
        "dead_end_id": "DEAD-54", "b_frac_measured": 20, "b_total_assumed": 28,
        "local_cpu_tpl_s": 433689, "h100_assumed_tpl_s": 3.3e8,
        "tof_compute_n41": 5407500, "T_gidney_n41": 21630000,
        "cpu_ratio_1e6_toffoli_s_M1e12": 1.84, "cpu_ratio_1e6_T_s_M1e12": 7.37,
        "h100_ratio_1e6_T_s_M1e12": 5610.0, "M_star_cpu_T_s": 5.43e13, "M_star_h100_T_s": 3.14e19,
    }),
    "--author", "Gemini", "--auditor", "Claude_Opus+ChatGPT_gpt61_sol_R2_BlindAudit",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", str(b_path),
    "--failure-mechanism", "DEAD-54: Reversible fixed-point Kepler+WLS oracle (~5.41M Toffolis / 21.63M T at n=41) defeats Grover quadratic speedup vs classical CPU (433.7k tpl/s) and H100 GPU at all physical Gaia M <= 10^12 (1.84x slower at 10^6 Toffoli/s, 7.37x at 10^6 T/s).",
    "--lesson", "Classically cheap astrophysical matched-filter oracles (~3e4 FLOPs) cannot achieve practical FTQC speedup from quadratic Grover search; report Toffoli/s and T/s conventions explicitly.",
    "--ledger-chain-head", head_sha,
])

# 2. Register DEAD-55
register_if_new(
    "dead55_qae_gaia_dr4_extreme_tail_fap",
    "DEAD-55: FTQC QAE Extreme-Tail Gaia DR4 FAP vs Classical Adaptive Multilevel Splitting",
    "C02_DATA_HYGIENE_DIAGNOSTICS", "quantum_computing",
    "Compares measured classical Adaptive Multilevel Splitting (exact pCN Gaussian kernel on real BD-13 103 schedule, M=300 freqs: 0.23 s/rep to p=1e-7, 0.30 s extrapolated to p=1e-9) against FTQC nested-oracle QAE.",
    "Measured classical AMS beats FTQC QAE by ~3.4e7x (circ-only) to ~1.15e9x (eccentric nested, 1.1-10.9 yr) under stated simulator and clock-rate models.",
    "Bounded to Gaussian white-noise simulator (M=300 circular AMS, ~33% rel err in p vs QAE 20%, p=1e-9 AMS time extrapolated by 9/7); simulator tail does not certify real Gaia instrumental tails.",
    str(ROOT / "scripts" / "04_p2_xover_quantization_and_ftqc_audit.py"),
)
_, head_sha = get_head()
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "dead55_qae_gaia_dr4_extreme_tail_fap",
    "--experiment-id", "gaia_dr4_quantum_pilot_20261208_dead55_qae_vs_ams",
    "--domain", "quantum_computing", "--split", "locked_holdout", "--disposition", "MEASURED_NEGATIVE", "--reward", "0.0",
    "--metrics-json", json.dumps({
        "dead_end_id": "DEAD-55", "ams_p1e7_measured_s": 0.23, "ams_p1e9_extrap_s": 0.30,
        "ams_p1e7_dchi2_mean_std": [49.28, 0.72], "ams_vs_mc20k_p1e3": [29.11, 29.39],
        "qae_circ_over_ams_1e7": 3.43e7, "qae_ecc_over_ams_1e7": 1.48e8, "qae_ecc_over_ams_1e9": 1.15e9,
    }),
    "--author", "Gemini", "--auditor", "Claude_Opus+ChatGPT_gpt61_sol_R2_BlindAudit",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", str(b_path),
    "--failure-mechanism", "DEAD-55: Classical Adaptive Multilevel Splitting reaches p=1e-7 in 0.23 s/rep on CPU (validated at p=1e-3 against 20k MC), beating FTQC QAE by 10^7-10^9x; furthermore real Gaia 1e-9 tails are noise-model limited, not MC-limited.",
    "--lesson", "QAE quadratic speedup over naive MC is overturned by classical importance sampling / multilevel splitting on structured astrophysical nulls.",
    "--ledger-chain-head", head_sha,
])

# 3. Register PROVISIONAL hardware diagnostics + exploratory P3 2D-sky GP
register_if_new(
    "gaia_dr4_quantum_pilot_diagnostics_and_p3_2dgp_v1",
    "Gaia DR4 Quantum Hardware Component Diagnostics (H2-1E & Tuna-9) & Exploratory Classical P3 2D-Sky GP (PROVISIONAL)",
    "C02_DATA_HYGIENE_DIAGNOSTICS", "astro_cosmology",
    "Combines (1) amended G5 prepaid-QROM+3-bit comparator amplification on Azure Quantinuum H2-1E emulator (8 real Gaia stars, 165/192=85.94%, +54.69 pp, 42.75 free eHQCs), (2) live Tuna-9 QPU diagnostic (40,960 shots; single-iter min-CZ negative at 12.13%; K=2/8 synthetic 73.33%), (3) 8 Lean 4.16.0 arithmetic/circuit theorems, and (4) strictly classical P3 2D-sky Matern-3/2 GP exploratory discriminant (M3-M2: 15/17 Miras vs 1/12 Cepheids, two-sided p=8.90e-5, AUC=0.9363).",
    "Independently bit-exact decoded by ChatGPT gpt-6.1-sol across all 192 H2-1E star-shots, 40,960 Tuna-9 shots, and Lean 4.16.0 EXIT 0; honestly records all protocol deviations and failed pre-registered gates.",
    "PROVISIONAL ONLY (0 overrides): H2-1E deviated from locked G5 (8 vs 16 templates, 42.75 vs 40.0 eHQCs, emulator not QPU, classically precomputed scores & known K; NO speedup claim). Tuna-9 single-iter Gaia min-CZ failed (12.13% vs 18.04% SWAP; Z-drift fit is unverified post-hoc hypothesis). P2 v5 failed G6 detection (+2.2/+1.7 pp < 5 pp; keep v4). P3 failed locked M3-M1 gate (12/12 Cepheids > 5); M3-M2 is exploratory on N=29/2,307 transits and col_span alone separates classes (AUC=1.0).",
    str(ROOT / "scripts" / "07d_archive_h2e_results_0cost.py"),
)
_, head_sha = get_head()
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_quantum_pilot_diagnostics_and_p3_2dgp_v1",
    "--experiment-id", "gaia_dr4_quantum_pilot_20261208_h2e_tuna9_p3_provisional",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.62",
    "--metrics-json", json.dumps({
        "h2e_165_of_192": 0.8594, "h2e_gain_pp": 54.69, "h2e_within_shot_se_pp": 2.28,
        "h2e_ehqc_billed": 42.75, "h2e_cap_locked": 40.0, "h2e_templates_actual_vs_locked": [8, 16],
        "tuna9_40960_shots": {"null": 0.1383, "bd13_g1_mincz": 0.1213, "bd13_g1_swap": 0.1804, "bd13_g2_mincz": 0.2947, "k2of8_synth": 0.7333},
        "lean4_theorems_exit0": 8, "p2_v5_failed_5pp_gain": [2.20, 1.70],
        "p3_locked_m3_m1_failed_ceph_fp": "12/12", "p3_exploratory_m3_m2": {"miras_gt5": "15/17", "ceph_gt5": "1/12", "two_sided_p": 8.90e-5, "auc": 0.9363, "n_stars": 29, "n_transits": 2307},
    }),
    "--author", "Gemini", "--auditor", "Claude_Opus+ChatGPT_gpt61_sol_R2_BlindAudit",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", str(b_path),
    "--failure-mechanism", "Unanimous R2 audit downgraded H2-1E (protocol deviations: 8 vs 16 templates, 42.75 vs 40.0 eHQCs), Tuna-9 (single-iter min-CZ at chance 12.13%, post-hoc Z-drift unverified), P2 v5 (<5 pp recall gain), and P3 (locked M3-M1 failed 12/12 Cepheids; M3-M2 exploratory and confounded by col_span) to strictly PROVISIONAL / DEVELOPMENT_REVIEW.",
    "--lesson", "Never relabel breached numeric caps as soft or switch CV comparators post-unblinding; record deviations transparently and keep exploratory hypotheses strictly PROVISIONAL.",
    "--ledger-chain-head", head_sha,
])

verify_out = run_ddra(["feedback", "verify"])
new_seq, new_head = get_head()
receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "audit_bundle_path": str(b_path), "audit_bundle_sha256": b_sha,
    "manifest_path": str(manifest_path),
    "dead_ends_committed": ["DEAD-54", "DEAD-55"],
    "provisional_method": "gaia_dr4_quantum_pilot_diagnostics_and_p3_2dgp_v1",
    "prev_seq": prev_seq, "new_seq": new_seq, "new_chain_head": new_head,
    "verify_output": verify_out,
}
rec_path = RES / "ddra_quantum_gaia_pilot_receipt.json"
rec_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(f"\nSAVED DDRA RECEIPT -> {rec_path} | seq {prev_seq} -> {new_seq} | head={new_head}", flush=True)
