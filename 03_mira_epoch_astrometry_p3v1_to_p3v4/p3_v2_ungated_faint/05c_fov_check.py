import os, sys, json, math
import numpy as np, pandas as pd
from scipy import stats
from scipy.linalg import cho_solve

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
sys.path.insert(0, OUT)
import importlib.util
spec = importlib.util.spec_from_file_location("p3v2", os.path.join(OUT, "05_run_locked_p3v2_ungated_analysis.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

df = pd.read_parquet(os.path.join(OUT, "05_per_star_ungated.parquet"))
trans = pd.read_parquet(os.path.join(OUT, "04_ungated_merged_transits.parquet"))
lock = json.loads(open(os.path.join(OUT, "P3_V2_UNGATED_PREREG_LOCK.json")).read())
prim_ids = set(int(s) for s in lock["cohorts"]["primary_zero_gate_unsat_A_sids"])

# Check exact dt sub-day structure: 106.5 min (0.074 d = PFOV->FFOV), 253.5 min (0.176 d = FFOV->PFOV), 360 min (0.250 d = same FOV 1 spin)!
sub_bins = [
    ("PFOV->FFOV (0.05-0.10 d, 106m)", 0.05, 0.10),
    ("FFOV->PFOV (0.14-0.21 d, 253m)", 0.14, 0.21),
    ("SAME-FOV 1-spin (0.22-0.28 d, 6h)", 0.22, 0.28),
    ("DIFF-FOV 1.3-spin (0.29-0.46 d)", 0.29, 0.46),
    ("SAME-FOV 2-spin (0.47-0.54 d, 12h)", 0.47, 0.54),
    ("Multi-spin (0.55-2.0 d)", 0.55, 2.0),
]
res_bins = {lbl: [] for lbl, _, _ in sub_bins}
for sid in prim_ids:
    grp = trans[trans["source_id"] == sid].sort_values("t_days_2010")
    td = grp["t_days_2010"].to_numpy(float); ty = grp["t_yr_2017_5"].to_numpy(float); psi = grp["psi_rad"].to_numpy(float)
    pf = grp["pf"].to_numpy(float); y = grp["y"].to_numpy(float); sig = grp["sig"].to_numpy(float)
    g_ep = grp["g_ep"].to_numpy(float); bprp_ep = grp["bprp_ep"].to_numpy(float); cf_al = grp["colour_factor_al"].to_numpy(float)
    X_fix, X_nuis, _ = m.build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al)
    jm2 = float(df.loc[df["source_id"] == sid, "jit_m2_mas"].iloc[0])
    S_m2 = np.diag(sig**2 + jm2**2) + (m.NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T) if X_nuis.shape[1] > 0 else 0.0)
    det = m.reml_details(y, X_fix, S_m2)
    r = y - X_fix @ det[1]
    if X_nuis.shape[1] > 0:
        r = r - X_nuis @ (m.NUIS_PRIOR_VAR * (X_nuis.T @ cho_solve(det[2], r, check_finite=False)))
    # Standardize r by per-star RMS so every star has equal weight!
    r_std = r / max(float(np.std(r)), 1e-6)
    ii, jj = np.triu_indices(len(r), k=1)
    dts = np.abs(td[ii] - td[jj])
    prods = r_std[ii] * r_std[jj]
    for lbl, lo, hi in sub_bins:
        mk = (dts >= lo) & (dts < hi)
        if np.any(mk):
            res_bins[lbl].extend(prods[mk].tolist())

print("=== SUB-DAY GAIA FOV-PAIR AUTOCORRELATION ON PRIMARY 130 ZERO-GATE MIRAS ===", flush=True)
for lbl, _, _ in sub_bins:
    a = np.array(res_bins[lbl])
    se = float(np.std(a, ddof=1) / math.sqrt(len(a))) if len(a) > 1 else np.nan
    print(f"  {lbl:36s}: N={len(a):5d} | mean(r_i*r_j/var)={np.mean(a):+.4f} ± {se:.4f} (z={np.mean(a)/se:+.2f})", flush=True)

# Also check if 2D_c1 negative slope in [20, 700] d disappears on synthetic white noise with the EXACT same 7p projection!
rng = np.random.default_rng(42)
pr_s, cp_s = [], []
for sid in prim_ids:
    grp = trans[trans["source_id"] == sid].sort_values("t_days_2010")
    td = grp["t_days_2010"].to_numpy(float); ty = grp["t_yr_2017_5"].to_numpy(float); psi = grp["psi_rad"].to_numpy(float)
    pf = grp["pf"].to_numpy(float); sig = grp["sig"].to_numpy(float)
    g_ep = grp["g_ep"].to_numpy(float); bprp_ep = grp["bprp_ep"].to_numpy(float); cf_al = grp["colour_factor_al"].to_numpy(float)
    X_fix, X_nuis, _ = m.build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al)
    jm2 = float(df.loc[df["source_id"] == sid, "jit_m2_mas"].iloc[0])
    S_m2 = np.diag(sig**2 + jm2**2) + (m.NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T) if X_nuis.shape[1] > 0 else 0.0)
    y_w = np.linalg.cholesky(S_m2 + 1e-10*np.eye(len(td))) @ rng.standard_normal(len(td))
    det = m.reml_details(y_w, X_fix, S_m2)
    r = y_w - X_fix @ det[1]
    if X_nuis.shape[1] > 0:
        r = r - X_nuis @ (m.NUIS_PRIOR_VAR * (X_nuis.T @ cho_solve(det[2], r, check_finite=False)))
    ii, jj = np.triu_indices(len(r), k=1)
    dts = np.abs(td[ii] - td[jj]); mk = (dts >= 20.0) & (dts < 700.0)
    pr_s.extend((r[ii][mk] * r[jj][mk]).tolist()); cp_s.extend(np.cos(psi[ii][mk] - psi[jj][mk]).tolist())
pr_s = np.array(pr_s); cp_s = np.array(cp_s)
Xc = np.column_stack([np.ones(len(pr_s)), cp_s]); b = np.linalg.lstsq(Xc, pr_s, rcond=None)[0]
se = np.sqrt(np.diag((np.sum((pr_s-Xc@b)**2)/(len(pr_s)-2))*np.linalg.inv(Xc.T@Xc)))
print(f"\n  WHITE-NOISE PROJECTION CONTROL [20,700)d: 1D_c0={b[0]:+.4f}±{se[0]:.4f} | 2D_c1={b[1]:+.4f}±{se[1]:.4f} (z={b[1]/se[1]:+.2f})", flush=True)