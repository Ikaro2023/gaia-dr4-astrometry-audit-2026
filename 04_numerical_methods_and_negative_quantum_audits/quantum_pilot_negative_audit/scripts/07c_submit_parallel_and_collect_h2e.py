"""
07c_submit_parallel_and_collect_h2e.py
Submits Batch 2 (21Q, 3 stars) and Batch 3 (21Q, 3 stars) in PARALLEL alongside already-queued
Batch 1 (c7843ff4-f2d1-11f1-bed7-e8bfb8e4a9d9, 14Q, 2 stars) on `quantinuum.sim.h2-1e` (shots=24
each, <= 40.0 eHQCs total, $0.00 cost), waits for ALL 3 jobs in parallel, decodes all 8 frozen
real Gaia DR4 stars, and cross-checks against local 10,000-shot Aer H2-1 noise model!
"""
import json, math, pathlib, time
import numpy as np
from qiskit import QuantumCircuit, transpile, qasm2
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError
from azure.quantum import Workspace
from azure.identity import AzureCliCredential

ROOT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208")
MANIFEST = json.loads((ROOT / "results" / "06c_h2_and_tuna9_manifest.json").read_text(encoding="utf-8"))

def rccx(qc, c0, c1, t):
    qc.h(t); qc.t(t); qc.cx(c1, t); qc.tdg(t); qc.cx(c0, t); qc.t(t); qc.cx(c1, t); qc.tdg(t); qc.h(t)
def rccx_dg(qc, c0, c1, t):
    qc.h(t); qc.t(t); qc.cx(c1, t); qc.tdg(t); qc.cx(c0, t); qc.t(t); qc.cx(c1, t); qc.tdg(t); qc.h(t)
def anf_3bit(tt8):
    a = list(tt8)
    for bit in range(3):
        step = 1 << bit
        for i in range(8):
            if i & step: a[i] ^= a[i ^ step]
    return {m: a[m] for m in range(8) if a[m]}

def build_7q(q3_scores, phi):
    qc_qrom = QuantumCircuit(7)
    addr, score, anc = [0, 1, 2], [3, 4, 5], 6
    m2b = {}
    for b in range(3):
        tt = [(q3_scores[j] >> b) & 1 for j in range(8)]
        for m in anf_3bit(tt): m2b.setdefault(m, []).append(b)
    if (0b011 in m2b) or (0b111 in m2b):
        rccx(qc_qrom, addr[0], addr[1], anc)
        if 0b111 in m2b:
            for b in m2b[0b111]: qc_qrom.ccx(anc, addr[2], score[b])
        if 0b011 in m2b:
            for b in m2b[0b011]: qc_qrom.cx(anc, score[b])
        rccx_dg(qc_qrom, addr[0], addr[1], anc)
    if 0b101 in m2b:
        rccx(qc_qrom, addr[0], addr[2], anc)
        for b in m2b[0b101]: qc_qrom.cx(anc, score[b])
        rccx_dg(qc_qrom, addr[0], addr[2], anc)
    if 0b110 in m2b:
        rccx(qc_qrom, addr[1], addr[2], anc)
        for b in m2b[0b110]: qc_qrom.cx(anc, score[b])
        rccx_dg(qc_qrom, addr[1], addr[2], anc)
    for i in range(3):
        if (1 << i) in m2b:
            for b in m2b[1 << i]: qc_qrom.cx(addr[i], score[b])
    if 0 in m2b:
        for b in m2b[0]: qc_qrom.x(score[b])
    qc = QuantumCircuit(7)
    for q in [0, 1, 2]: qc.h(q)
    qc.compose(qc_qrom, inplace=True)
    qc.cp(phi, 4, 5)
    qc.compose(qc_qrom.inverse(), inplace=True)
    for q in [0, 1, 2]: qc.h(q); qc.x(q)
    rccx(qc, 0, 1, 6); qc.cp(phi, 6, 2); rccx_dg(qc, 0, 1, 6)
    for q in [0, 1, 2]: qc.x(q); qc.h(q)
    return transpile(qc, basis_gates=["cx", "rz", "rx", "ry", "h", "x", "t", "tdg", "s", "sdg"], optimization_level=3)

def pack_batch(recs):
    big = QuantumCircuit(7 * len(recs), 3 * len(recs))
    for idx, r in enumerate(recs):
        tc = build_7q(r["q3_scores"], r["run_phi"])
        q0 = 7 * idx; c0 = 3 * idx
        big.compose(tc, qubits=list(range(q0, q0 + 7)), inplace=True)
        for b in range(3): big.measure(q0 + b, c0 + b)
    return qasm2.dumps(big)

ws = Workspace(
    subscription_id=os.environ.get("AZURE_SUBSCRIPTION_ID", "<REDACTED_SUBSCRIPTION_ID>"),
    resource_group="rg-quantum-research-we",
    name="aq-research-20261207",
    location="westeurope",
    credential=AzureCliCredential(),
)
recs_all = MANIFEST["h2_8instances_7q"]
tgt_e = ws.get_targets("quantinuum.sim.h2-1e")
SHOTS = 24
util_before = 572.42

# Submit B2 and B3 right away so ALL 3 run in parallel in Quantinuum's queue!
j1 = ws.get_job("c7843ff4-f2d1-11f1-bed7-e8bfb8e4a9d9")
j2 = tgt_e.submit(pack_batch([recs_all[0], recs_all[1], recs_all[2]]), name="gaia_h2e_b2_21q_3stars", shots=SHOTS)
j3 = tgt_e.submit(pack_batch([recs_all[3], recs_all[4], recs_all[5]]), name="gaia_h2e_b3_21q_3stars", shots=SHOTS)
jobs_info = [
    ("gaia_h2e_b1_14q_2stars", j1, [recs_all[6], recs_all[7]]),
    ("gaia_h2e_b2_21q_3stars", j2, [recs_all[0], recs_all[1], recs_all[2]]),
    ("gaia_h2e_b3_21q_3stars", j3, [recs_all[3], recs_all[4], recs_all[5]]),
]
print(f"All 3 jobs queued in parallel: B1={j1.id}, B2={j2.id}, B3={j3.id}", flush=True)

# While H2-1E runs in the cloud, compute local 10,000-shot Aer H2-1 calibrated noise expectation for all 8 stars!
nm = NoiseModel()
nm.add_all_qubit_quantum_error(depolarizing_error(0.0002, 1), ["rz", "rx", "ry", "h", "x", "t", "tdg", "s", "sdg"])
nm.add_all_qubit_quantum_error(depolarizing_error(0.0015, 2), ["cx"])
nm.add_all_qubit_readout_error(ReadoutError([[0.998, 0.002], [0.002, 0.998]]))
sim = AerSimulator(noise_model=nm)
aer_h2_pred = {}
for r in recs_all:
    tc = build_7q(r["q3_scores"], r["run_phi"])
    tc_m = QuantumCircuit(7, 3)
    tc_m.compose(tc, inplace=True)
    tc_m.measure([0, 1, 2], [0, 1, 2])
    cnt = sim.run(tc_m, shots=10000, seed_simulator=42).result().get_counts()
    p_hit = sum(v for k, v in cnt.items() if int(k, 2) in r["marked"]) / 10000.0
    aer_h2_pred[r["id"]] = round(p_hit, 4)
print("Local Aer H2-1 noise cross-check (10k shots/star):", aer_h2_pred, flush=True)

# Now wait for all 3 Azure Quantinuum H2-1E jobs cleanly
t0 = time.time()
decoded_by_id = {}
job_records = []
for bname, job, brecs in jobs_info:
    job.wait_until_completed()
    st = str(job.details.status)
    ce = getattr(job.details, "cost_estimate", None)
    print(f"  COMPLETED {bname} ({job.id}) | status={st} | t={time.time()-t0:.1f}s | cost={ce}", flush=True)
    raw = job.get_results()
    shots_list = raw.get("c", []) if isinstance(raw, dict) else []
    n_bits = 3 * len(brecs)
    job_records.append({"name": bname, "job_id": job.id, "n_qubits": 7*len(brecs), "shots": SHOTS, "status": st, "cost_estimate": ce, "raw_shots": shots_list})
    for idx, r in enumerate(brecs):
        counts = [0] * 8
        for bs in shots_list:
            b0 = int(bs[n_bits - 1 - (3 * idx + 0)])
            b1 = int(bs[n_bits - 1 - (3 * idx + 1)])
            b2 = int(bs[n_bits - 1 - (3 * idx + 2)])
            counts[b0 + 2 * b1 + 4 * b2] += 1
        decoded_by_id[r["id"]] = counts

q_after = [q for q in ws.get_quotas() if q.get("dimension") == "ehqc"]
util_after = float(q_after[0]["utilization"]) if q_after else -1.0
ehqc_spent = util_after - util_before

def wilson_ci(k, n, z=1.96):
    if n == 0: return (0.0, 1.0)
    p = k / n; d = 1 + z*z/n
    c = (p + z*z/(2*n))/d; h = z*math.sqrt((p*(1-p) + z*z/(4*n))/n)/d
    return (max(0.0, c - h), min(1.0, c + h))

per_inst = []
tot_hits = tot_trials = 0
tot_unif_exp = 0.0
print("\n=== QUANTINUUM H2-1E TRAPPED-ION HARDWARE EMULATOR RESULTS (ALL 8 REAL GAIA DR4 STARS) ===", flush=True)
for r in recs_all:
    cnts = decoded_by_id[r["id"]]
    n_sh = sum(cnts)
    hits = sum(cnts[j] for j in r["marked"])
    p_obs = hits / n_sh
    gain = p_obs - r["p_uniform"]
    lo, hi = wilson_ci(hits, n_sh)
    tot_hits += hits; tot_trials += n_sh; tot_unif_exp += r["p_uniform"] * n_sh
    per_inst.append({
        "id": r["id"], "source_id": r["source_id"], "role": r["role"],
        "run_mode": r["run_mode"], "K": r["K"], "marked": r["marked"],
        "n_cx": r["n_cx_opt3"], "shots": n_sh, "hits": hits,
        "p_uniform": r["p_uniform"], "p_ideal_exact": r["p_run_exact"],
        "p_aer_h2_model": aer_h2_pred[r["id"]],
        "p_h2e_observed": round(p_obs, 4), "wilson95": [round(lo, 4), round(hi, 4)],
        "gain_over_uniform": round(gain, 4), "positive_gain": bool(gain > 0.0),
        "counts_0to7": cnts,
    })
    print(f"  {r['id']:18s} ({r['run_mode']:11s}, K={r['K']}/8, CX={r['n_cx_opt3']:2d}) | Unif={r['p_uniform']:.3f} | Ideal={r['p_run_exact']:.3f} | Aer={aer_h2_pred[r['id']]:.3f} | H2-1E={p_obs:.3f} ({hits:2d}/{n_sh}) | Gain={gain:+.3f}", flush=True)

agg_p_obs = tot_hits / tot_trials
agg_p_unif = tot_unif_exp / tot_trials
agg_gain = agg_p_obs - agg_p_unif
agg_lo, agg_hi = wilson_ci(tot_hits, tot_trials)
agg_gain_ci = [round(agg_lo - agg_p_unif, 4), round(agg_hi - agg_p_unif, 4)]
n_pos = sum(1 for x in per_inst if x["positive_gain"])
pass_g5 = bool(n_pos >= 6 and agg_gain_ci[0] > 0.0)

print(f"\n>>> H2-1E AGGREGATE ({tot_trials} star-shots, eHQCs spent={ehqc_spent:.2f}/40.0, $0.00): <<<", flush=True)
print(f"    Uniform={agg_p_unif:.4f} | Ideal={np.mean([x['p_ideal_exact'] for x in per_inst]):.4f} | Aer={np.mean([x['p_aer_h2_model'] for x in per_inst]):.4f} | H2-1E={agg_p_obs:.4f} ({tot_hits}/{tot_trials})", flush=True)
print(f"    Gain={agg_gain:+.4f} (95% CI [{agg_gain_ci[0]:+.4f}, {agg_gain_ci[1]:+.4f}]) | Positive={n_pos}/8 | PASS G5={pass_g5}", flush=True)

out = {
    "gate_G2_disclosure": "PREPAID-QROM + IN-CIRCUIT 3-BIT INTEGER COMPARATOR BENCHMARK on Official Quantinuum H2-1E Trapped-Ion Physical Noise Emulator (EMULATOR, NOT real QPU; NOT end-to-end Gaia speedup!).",
    "target": "quantinuum.sim.h2-1e",
    "ehqc_before": util_before, "ehqc_after": util_after, "ehqc_spent": round(ehqc_spent, 2),
    "cost_usd": 0.0,
    "jobs": job_records,
    "per_instance": per_inst,
    "aggregate": {
        "total_star_trials": tot_trials, "total_hits": tot_hits,
        "p_uniform_avg": round(agg_p_unif, 4),
        "p_ideal_avg": round(float(np.mean([x["p_ideal_exact"] for x in per_inst])), 4),
        "p_aer_avg": round(float(np.mean([x["p_aer_h2_model"] for x in per_inst])), 4),
        "p_h2e_observed": round(agg_p_obs, 4),
        "gain_over_uniform": round(agg_gain, 4),
        "gain_95ci": agg_gain_ci,
        "n_positive_gain_instances": n_pos,
        "pass_gate_G5_h2e": pass_g5,
    },
}
out_path = ROOT / "results" / "07_live_azure_h2e_8gaia_verified.json"
out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
print(f"SAVED {out_path}", flush=True)
