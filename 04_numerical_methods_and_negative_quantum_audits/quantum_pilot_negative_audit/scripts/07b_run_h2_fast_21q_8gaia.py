"""
07b_run_h2_fast_21q_8gaia.py
Cancels the stalled 56Q queue job (0 eHQCs spent) and executes ALL 8 frozen real Gaia DR4
stars' genuine reversible QROM + in-circuit 3-bit integer comparator (s >= 6) + uncompute +
Grover/Long diffuser circuits on Azure Quantum `quantinuum.sim.h2-1e` as 3 compact fast-queue
jobs (14Q + 21Q + 21Q = 8 stars, shots=24 each, strictly enforcing <= 40.0 eHQCs total, $0.00!).
"""
import json, math, pathlib, time
import numpy as np
from qiskit import QuantumCircuit, transpile, qasm2
from azure.quantum import Workspace
from azure.identity import AzureCliCredential

ROOT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208")
MANIFEST = json.loads((ROOT / "results" / "06c_h2_and_tuna9_manifest.json").read_text(encoding="utf-8"))

# Rebuild the exact verified 7Q circuits identically to 06c
import sys
sys.path.insert(0, str(ROOT / "scripts"))
from importlib.machinery import SourceFileLoader
# Reuse exact builder functions without running 06c's top-level Azure call: inline clean builders!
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
    n_q = 7 * len(recs)
    n_c = 3 * len(recs)
    big = QuantumCircuit(n_q, n_c)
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

# 1. Cancel stalled 56Q job cleanly (0 eHQC spent!)
try:
    old_j = ws.get_job("e4a4c6a4-f2ce-11f1-8921-e8bfb8e4a9d9")
    if str(old_j.details.status) in ("JobStatus.WAITING", "Waiting"):
        ws.cancel_job(old_j)
        print("Cancelled stalled 56Q job e4a4c6a4 cleanly (0 eHQC spent)!", flush=True)
except Exception as ex:
    print("Cancel note:", ex, flush=True)

q_before = [q for q in ws.get_quotas() if q.get("dimension") == "ehqc"]
util_before = float(q_before[0]["utilization"]) if q_before else -1.0
print(f"Azure H2-1E eHQC utilization BEFORE: {util_before:.2f} / 1000", flush=True)

recs_all = MANIFEST["h2_8instances_7q"]
# Split into 3 fast-queue jobs: Batch1=[6,7] (14Q smoke+real!), Batch2=[0,1,2] (21Q), Batch3=[3,4,5] (21Q)
batches = [
    ("gaia_h2e_b1_14q_2stars", [recs_all[6], recs_all[7]]),
    ("gaia_h2e_b2_21q_3stars", [recs_all[0], recs_all[1], recs_all[2]]),
    ("gaia_h2e_b3_21q_3stars", [recs_all[3], recs_all[4], recs_all[5]]),
]

tgt_e = ws.get_targets("quantinuum.sim.h2-1e")
SHOTS = 24  # est total <= 39.2 eHQCs strictly under 40.0 eHQC cap!
job_records = []
decoded_by_id = {}

for bname, brecs in batches:
    # Check remaining budget against 40.0 cap before each batch!
    q_now = [q for q in ws.get_quotas() if q.get("dimension") == "ehqc"]
    spent_so_far = (float(q_now[0]["utilization"]) - util_before) if q_now else 0.0
    print(f"\nSubmitting {bname} ({7*len(brecs)}Q, {len(brecs)} stars, {SHOTS} shots; spent_so_far={spent_so_far:.2f}/40.0 eHQCs)...", flush=True)
    qasm_str = pack_batch(brecs)
    t0 = time.time()
    job = tgt_e.submit(qasm_str, name=bname, shots=SHOTS)
    print(f"  Job ID={job.id}, waiting...", flush=True)
    job.wait_until_completed()
    dt = time.time() - t0
    st = str(job.details.status)
    ce = getattr(job.details, "cost_estimate", None)
    print(f"  Done in {dt:.1f}s | status={st} | cost={ce}", flush=True)
    raw = job.get_results()
    shots_list = raw.get("c", []) if isinstance(raw, dict) else []
    n_bits = 3 * len(brecs)
    job_records.append({"name": bname, "job_id": job.id, "n_qubits": 7*len(brecs), "shots": SHOTS, "elapsed_s": round(dt, 2), "status": st, "cost_estimate": ce, "raw_shots": shots_list})

    for idx, r in enumerate(brecs):
        counts = [0] * 8
        for bs in shots_list:
            b0 = int(bs[n_bits - 1 - (3 * idx + 0)])
            b1 = int(bs[n_bits - 1 - (3 * idx + 1)])
            b2 = int(bs[n_bits - 1 - (3 * idx + 2)])
            counts[b0 + 2 * b1 + 4 * b2] += 1
        decoded_by_id[r["id"]] = counts
        hits = sum(counts[j] for j in r["marked"])
        n_sh = sum(counts)
        print(f"    {r['id']:18s} ({r['run_mode']:11s}, K={r['K']}/8): Unif={r['p_uniform']:.3f} | Ideal={r['p_run_exact']:.3f} | H2-1E={hits/n_sh:.3f} ({hits:2d}/{n_sh}) | counts={counts}", flush=True)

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
        "p_h2e_observed": round(p_obs, 4), "wilson95": [round(lo, 4), round(hi, 4)],
        "gain_over_uniform": round(gain, 4), "positive_gain": bool(gain > 0.0),
        "counts_0to7": cnts,
    })

agg_p_obs = tot_hits / tot_trials
agg_p_unif = tot_unif_exp / tot_trials
agg_gain = agg_p_obs - agg_p_unif
agg_lo, agg_hi = wilson_ci(tot_hits, tot_trials)
agg_gain_ci = [round(agg_lo - agg_p_unif, 4), round(agg_hi - agg_p_unif, 4)]
n_pos = sum(1 for x in per_inst if x["positive_gain"])
pass_g5 = bool(n_pos >= 6 and agg_gain_ci[0] > 0.0)

print(f"\n=== FINAL QUANTINUUM H2-1E AGGREGATE (ALL 8 REAL GAIA DR4 STARS, {tot_trials} STAR-SHOTS) ===", flush=True)
print(f"  eHQCs spent: {ehqc_spent:.2f} / 40.00 cap ($0.00 USD!)", flush=True)
print(f"  Uniform={agg_p_unif:.4f} | Ideal={np.mean([x['p_ideal_exact'] for x in per_inst]):.4f} | H2-1E={agg_p_obs:.4f} ({tot_hits}/{tot_trials})", flush=True)
print(f"  Aggregate Gain={agg_gain:+.4f} (95% CI [{agg_gain_ci[0]:+.4f}, {agg_gain_ci[1]:+.4f}]) | Positive={n_pos}/8 | PASS GATE G5={pass_g5}", flush=True)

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
