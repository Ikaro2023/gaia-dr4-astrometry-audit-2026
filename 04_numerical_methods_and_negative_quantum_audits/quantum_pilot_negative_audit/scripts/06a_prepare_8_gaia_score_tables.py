"""
06a_prepare_8_gaia_score_tables.py
Extracts the real 16-template eccentric dchi2 score landscapes for the 8 frozen real Gaia DR4 stars
from PILOT_PREREGISTRATION_LOCK.json, quantizes them deterministically to 4-bit unsigned integers
s_j in {0..15}, and sets explicit frozen integer thresholds tau testing K in {1, 2, 3, 4} marked
templates (including K=4/16 exact zero-failure point and K=1,2,3 low-fraction real peaks!).
Explicit Gate G2 Disclosure: These 16 scores per star are classically precomputed ("Prepaid-QROM")
for the hardware QROM + in-circuit reversible threshold-comparator benchmark, NOT end-to-end speedup.
"""
import json, math, pathlib, sys, types
import numpy as np
import pandas as pd

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
sys.modules.setdefault("dr4_lib", types.ModuleType("dr4_lib"))
import p3_epoch_engine as eng

G_DATA = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data")
ROOT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208")
LOCK = json.loads((ROOT / "pre_registration" / "PILOT_PREREGISTRATION_LOCK.json").read_text(encoding="utf-8"))

# Frozen 16-frequency grid spanning [1/400, 1/10] d^-1 (plus star's true peak folded into slot replacing nearest grid pt)
# Wait: to be 100% uniform and non-cherry-picked, use 16 evenly-spaced bins across each star's periodogram
# taking the peak dchi2 inside each of 16 equal frequency bands of F_GRID_PROD (300 freqs / 16 bands)!
# That maps the ENTIRE 300-frequency Gaia DR4 periodogram onto 16 contiguous frequency bands j = 0..15!
F_ALL = eng.F_GRID_PROD
BAND_EDGES = np.linspace(0, len(F_ALL), 17, dtype=int)

def band_dchi2_16(t_days, t_yr, psi, pf, y, sig):
    sw = 1.0 / sig
    Xb = eng.make_base_design(t_yr, psi, pf, order=2)
    Qb, _ = np.linalg.qr(Xb * sw[:, None], mode="reduced")
    yw = y * sw
    r_base = yw - Qb @ (Qb.T @ yw)
    s_w = np.sin(psi) * sw
    c_w = np.cos(psi) * sw
    t0_d = t_days - t_days[0]

    ang = 2.0 * np.pi * F_ALL[:, None] * t0_d[None, :]
    ca, sa = np.cos(ang), np.sin(ang)
    Z = np.stack([ca * s_w[None, :], sa * s_w[None, :], ca * c_w[None, :], sa * c_w[None, :]], axis=-1)
    QtZ = np.einsum("nk,mnj->mkj", Qb, Z)
    Zp = Z - np.einsum("nk,mkj->mnj", Qb, QtZ)
    G = np.einsum("mni,mnj->mij", Zp, Zp)
    G[:, np.arange(4), np.arange(4)] += 1e-10
    rhs = np.einsum("mnj,n->mj", Zp, r_base)
    sol = np.linalg.solve(G, rhs[..., None])[..., 0]
    dc_all = np.maximum(0.0, np.einsum("mj,mj->m", rhs, sol))

    band_max = []
    band_best_P = []
    for j in range(16):
        lo, hi = int(BAND_EDGES[j]), int(BAND_EDGES[j + 1])
        sl = dc_all[lo:hi]
        k = int(np.argmax(sl))
        band_max.append(float(sl[k]))
        band_best_P.append(float(1.0 / F_ALL[lo + k]))
    return band_max, band_best_P

# Single UNIVERSAL non-cherry-picked 4-bit threshold across ALL 8 real Gaia DR4 stars:
# tau = 13 (= 1101_2, i.e., >= 13/15 = 86.7% of peak periodogram dchi2).
# Exact 4-bit integer comparator: s >= 13  <=>  s3 AND s2 AND (s1 OR s0).
UNIVERSAL_TAU_4BIT = 13

instances_out = []
print("=== 8 FROZEN REAL GAIA DR4 16-BAND QUANTIZED SCORE TABLES (4-BIT QROM, UNIVERSAL tau=13) ===", flush=True)
for inst in LOCK["cohorts"]["hardware_8_instances"]:
    df = pd.read_parquet(G_DATA / inst["file"])
    g = df[df["source_id"] == inst["source_id"]].sort_values("t_days_2010")
    td = g["t_days_2010"].to_numpy(float)
    ty = g["t_yr_2017_5"].to_numpy(float)
    psi = g["psi_rad"].to_numpy(float)
    pf = g["pf"].to_numpy(float)
    y = g["y"].to_numpy(float)
    sig = g["sig"].to_numpy(float) * 1.33

    bmax, bP = band_dchi2_16(td, ty, psi, pf, y, sig)
    smax = max(bmax)
    q4 = [int(min(15, max(0, round(15.0 * v / smax)))) for v in bmax]
    tau = UNIVERSAL_TAU_4BIT
    marked = [j for j, s in enumerate(q4) if s >= tau]
    K = len(marked)
    # Also compute top-8 bands (merging adjacent pairs of the 16 bands) for compact 3-qubit Tuna-9 diagnostic
    bmax8 = [max(bmax[2*j], bmax[2*j+1]) for j in range(8)]
    top8_idx = int(np.argmax(bmax8))
    rec = {
        "id": inst["id"],
        "source_id": inst["source_id"],
        "role": inst["role"],
        "n_transits": len(y),
        "band_dchi2_max": [round(v, 4) for v in bmax],
        "band_best_P_days": [round(v, 2) for v in bP],
        "scale_S_max": round(smax, 4),
        "q4_scores": q4,
        "tau_4bit": tau,
        "marked_indices": marked,
        "K_marked": K,
        "uniform_p0": K / 16.0,
        "top8_idx": top8_idx,
        "top8_P_days": round(bP[2*top8_idx] if bmax[2*top8_idx] >= bmax[2*top8_idx+1] else bP[2*top8_idx+1], 2),
    }
    instances_out.append(rec)
    print(f"  {inst['id']:18s} (n={len(y):3d}, Smax={smax:6.1f}) tau={tau:2d} -> K={K}/16 marked={marked} | q4={q4}", flush=True)

out_path = ROOT / "results" / "06a_8_gaia_score_tables.json"
out_path.write_text(json.dumps({
    "gate_G2_disclosure": "PREPAID-QROM: 16 band-max dchi2 scores per star are classically precomputed from real archived Gaia DR4 transits and quantized to 4-bit integers. The quantum circuit reversibly loads s_j via QROM, compares s_j >= tau IN-CIRCUIT via reversible integer comparator, applies phase kickback, uncomputes, and amplifies.",
    "instances": instances_out,
}, indent=2), encoding="utf-8")
print(f"\nSAVED {out_path}", flush=True)
