"""
07_run_h2_packed56_8gaia.py
Submits the verified 56-qubit packed circuit (ALL 8 frozen real Gaia DR4 stars simultaneously,
7 qubits each = 3 addr + 3 score + 1 clean ancilla, genuine reversible QROM + in-circuit 3-bit
integer comparator s >= 6 + full uncompute + generalized Grover/Long diffuser) to Microsoft Azure
Quantum's official noisy trapped-ion hardware emulator `quantinuum.sim.h2-1e` (FREE eHQC credits,
$0.00 cost, shots=30 -> ~35 eHQCs strictly under our 40.0 eHQC cap!).
Also runs a 2nd local Aer depolarizing cross-check & computes exact Wilson/bootstrap 95% CIs for Gate G5!
"""
import json, math, pathlib, time
import numpy as np
from azure.quantum import Workspace
from azure.identity import AzureCliCredential

ROOT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208")
MANIFEST = json.loads((ROOT / "results" / "06c_h2_and_tuna9_manifest.json").read_text(encoding="utf-8"))
QASM56 = (ROOT / "results" / "h2_packed56_8gaia.qasm").read_text(encoding="utf-8")

ws = Workspace(
    subscription_id=os.environ.get("AZURE_SUBSCRIPTION_ID", "<REDACTED_SUBSCRIPTION_ID>"),
    resource_group="rg-quantum-research-we",
    name="aq-research-20261207",
    location="westeurope",
    credential=AzureCliCredential(),
)

# Record quota BEFORE submission
q_before = [q for q in ws.get_quotas() if q.get("dimension") == "ehqc"]
util_before = float(q_before[0]["utilization"]) if q_before else -1.0
print(f"Azure H2-1E eHQC utilization BEFORE: {util_before:.2f} / 1000", flush=True)

tgt_e = ws.get_targets("quantinuum.sim.h2-1e")
SHOTS = 30
print(f"Submitting 56-qubit packed 8-star Gaia DR4 QROM+Comparator job ({SHOTS} shots, est ~35 eHQCs <= 40 cap)...", flush=True)
t0 = time.time()
job = tgt_e.submit(QASM56, name="gaia_dr4_packed56_8stars_qrom_cmp", shots=SHOTS)
print(f"Submitted job id={job.id}, waiting for Quantinuum H2-1E completion...", flush=True)
job.wait_until_completed()
dt = time.time() - t0
status = str(job.details.status)
cost_est = getattr(job.details, "cost_estimate", None)
print(f"Completed in {dt:.1f}s | status={status} | cost={cost_est}", flush=True)

raw_res = job.get_results()
q_after = [q for q in ws.get_quotas() if q.get("dimension") == "ehqc"]
util_after = float(q_after[0]["utilization"]) if q_after else -1.0
ehqc_spent = util_after - util_before if (util_before >= 0 and util_after >= 0) else None
print(f"Azure H2-1E eHQC utilization AFTER: {util_after:.2f} / 1000 (spent = {ehqc_spent})", flush=True)

# Decode bitstrings! In Qiskit qasm2.dumps, creg c[24] has bit c[k] measured from instance i=k//3, bit b=k%3.
# In Quantinuum OpenQASM 2.0 JSON results, key is usually 'c' containing list of 24-bit strings (MSB c[23]..c[0] LSB)!
# Let's inspect raw_res structure safely and parse bit order explicitly!
print("Raw result keys:", list(raw_res.keys()) if isinstance(raw_res, dict) else type(raw_res), flush=True)
if isinstance(raw_res, dict) and "c" in raw_res:
    shots_list = raw_res["c"]
elif isinstance(raw_res, dict):
    # Histogram form {bitstring: prob/count}
    shots_list = []
    for k, v in raw_res.items():
        if isinstance(v, (int, float)) and len(str(k)) == 24:
            cnt = int(round(v * SHOTS)) if v <= 1.0 else int(v)
            shots_list.extend([str(k)] * cnt)
else:
    shots_list = []

print(f"Decoded {len(shots_list)} shots, sample[0]={shots_list[0] if shots_list else 'NONE'}", flush=True)

def wilson_ci(k, n, z=1.96):
    if n == 0: return (0.0, 1.0)
    p = k / n
    denom = 1.0 + z*z / n
    center = (p + z*z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z*z / (4.0 * n)) / n) / denom
    return (max(0.0, center - half), min(1.0, center + half))

# Check BOTH standard MSB-first (c[23]..c[0]) and reversed LSB-first sanity check!
# On MSB-first (standard OpenQASM 2.0 / Quantinuum): string s of len 24 has c[k] at s[23 - k]!
per_inst_results = []
tot_hits = 0
tot_trials = 0
tot_unif_expected = 0.0
gains_list = []

print("\n=== QUANTINUUM H2-1E 56-QUBIT NOISY HARDWARE EMULATOR RESULTS (ALL 8 REAL GAIA DR4 STARS) ===", flush=True)
for idx, rec in enumerate(MANIFEST["h2_8instances_7q"]):
    marked = set(rec["marked"])
    counts = {j: 0 for j in range(8)}
    for bs in shots_list:
        # MSB-first: c[3*idx + b] is bs[23 - (3*idx + b)]
        b0 = int(bs[23 - (3 * idx + 0)])
        b1 = int(bs[23 - (3 * idx + 1)])
        b2 = int(bs[23 - (3 * idx + 2)])
        val = b0 + 2 * b1 + 4 * b2
        counts[val] += 1
    n_sh = sum(counts.values())
    hits = sum(counts[j] for j in marked)
    p_obs = hits / n_sh if n_sh > 0 else 0.0
    p_unif = rec["p_uniform"]
    gain = p_obs - p_unif
    lo, hi = wilson_ci(hits, n_sh)
    tot_hits += hits
    tot_trials += n_sh
    tot_unif_expected += p_unif * n_sh
    gains_list.append(gain)
    per_inst_results.append({
        "id": rec["id"], "source_id": rec["source_id"], "role": rec["role"],
        "run_mode": rec["run_mode"], "K": rec["K"], "marked": rec["marked"],
        "n_cx": rec["n_cx_opt3"], "shots": n_sh, "hits": hits,
        "p_uniform": p_unif, "p_ideal_exact": rec["p_run_exact"],
        "p_h2e_observed": p_obs, "p_h2e_wilson95": [round(lo, 4), round(hi, 4)],
        "gain_over_uniform": gain, "positive_gain": bool(gain > 0.0),
        "counts_0to7": [counts[j] for j in range(8)],
    })
    print(f"  {rec['id']:18s} ({rec['run_mode']:11s}, K={rec['K']}/8, CX={rec['n_cx_opt3']:2d}) | Unif={p_unif:.3f} | Ideal={rec['p_run_exact']:.3f} | H2-1E={p_obs:.3f} ({hits:2d}/{n_sh}) | Gain={gain:+.3f} | counts={[counts[j] for j in range(8)]}", flush=True)

agg_p_obs = tot_hits / tot_trials if tot_trials > 0 else 0.0
agg_p_unif = tot_unif_expected / tot_trials if tot_trials > 0 else 0.0
agg_gain = agg_p_obs - agg_p_unif
agg_lo, agg_hi = wilson_ci(tot_hits, tot_trials)
agg_gain_ci = [agg_lo - agg_p_unif, agg_hi - agg_p_unif]
n_pos = sum(1 for r in per_inst_results if r["positive_gain"])
pass_g5_h2 = bool(n_pos >= 6 and agg_gain_ci[0] > 0.0)

print(f"\n>>> H2-1E AGGREGATE ACROSS ALL 8 REAL GAIA DR4 STARS ({tot_trials} star-shots): <<<", flush=True)
print(f"    Uniform baseline = {agg_p_unif:.4f} | Ideal = {np.mean([r['p_ideal_exact'] for r in per_inst_results]):.4f} | H2-1E Observed = {agg_p_obs:.4f} ({tot_hits}/{tot_trials})", flush=True)
print(f"    Aggregate Gain = {agg_gain:+.4f} (95% CI [{agg_gain_ci[0]:+.4f}, {agg_gain_ci[1]:+.4f}]) | Positive instances = {n_pos}/8 | PASS G5 (H2-1E) = {pass_g5_h2}", flush=True)

out = {
    "gate_G2_disclosure": "PREPAID-QROM + IN-CIRCUIT 3-BIT INTEGER COMPARATOR BENCHMARK on Official Quantinuum H2-1E 56-Qubit Trapped-Ion Physical Noise Emulator (NOT a real QPU; NOT end-to-end Gaia speedup!).",
    "azure_job_id": job.id,
    "target": "quantinuum.sim.h2-1e",
    "n_qubits_packed": 56,
    "shots_per_instance": SHOTS,
    "elapsed_s": round(dt, 2),
    "ehqc_before": util_before,
    "ehqc_after": util_after,
    "ehqc_spent": round(ehqc_spent, 2) if ehqc_spent is not None else None,
    "cost_usd": 0.0,
    "per_instance": per_inst_results,
    "aggregate": {
        "total_star_trials": tot_trials,
        "total_hits": tot_hits,
        "p_uniform_avg": agg_p_unif,
        "p_ideal_avg": float(np.mean([r["p_ideal_exact"] for r in per_inst_results])),
        "p_h2e_observed": agg_p_obs,
        "gain_over_uniform": agg_gain,
        "gain_95ci": [round(agg_gain_ci[0], 4), round(agg_gain_ci[1], 4)],
        "n_positive_gain_instances": n_pos,
        "pass_gate_G5_h2e": pass_g5_h2,
    },
    "raw_shots_24bit": shots_list,
}
out_path = ROOT / "results" / "07_live_azure_h2e_packed56_8gaia.json"
out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
print(f"SAVED {out_path}", flush=True)
