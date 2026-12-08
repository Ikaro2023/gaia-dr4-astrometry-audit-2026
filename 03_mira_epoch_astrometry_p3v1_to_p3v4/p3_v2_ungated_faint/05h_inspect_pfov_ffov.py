import os, sys, math
import numpy as np, pandas as pd
from scipy import stats
from scipy.linalg import cho_solve

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
sys.path.insert(0, OUT)
import importlib.util
spec = importlib.util.spec_from_file_location("p3v2", os.path.join(OUT, "05_run_locked_p3v2_ungated_analysis.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

trans = pd.read_parquet(os.path.join(OUT, "04_ungated_merged_transits.parquet"))
# Inspect 5 stars' consecutive PFOV-FFOV pairs directly!
p_dr, p_dpf, p_dcf, p_dg, p_dc, p_dpsi, p_rpf, p_rff = [], [], [], [], [], [], [], []
for sid, grp in list(trans.groupby("source_id"))[:60]:
    grp = grp.sort_values("t_days_2010").reset_index(drop=True)
    td = grp["t_days_2010"].to_numpy(float); ty = grp["t_yr_2017_5"].to_numpy(float); psi = grp["psi_rad"].to_numpy(float)
    pf = grp["pf"].to_numpy(float); y = grp["y"].to_numpy(float); sig = grp["sig"].to_numpy(float)
    g_ep = grp["g_ep"].to_numpy(float); bprp_ep = grp["bprp_ep"].to_numpy(float); cf_al = grp["colour_factor_al"].to_numpy(float)
    fov = ((grp["transit_id"].to_numpy(np.int64) >> 15) & 1)
    X_f, X_n, _ = m.build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al)
    S0 = np.diag(sig**2 + 0.25**2) + (m.NUIS_PRIOR_VAR * (X_n @ X_n.T) if X_n.shape[1] > 0 else 0.0)
    d0 = m.reml_details(y, X_f, S0)
    r = y - X_f @ d0[1]
    if X_n.shape[1] > 0:
        r = r - X_n @ (m.NUIS_PRIOR_VAR * (X_n.T @ cho_solve(d0[2], r, check_finite=False)))
    for i in range(len(td) - 1):
        if 0.05 <= td[i+1] - td[i] <= 0.10 and fov[i] == 0 and fov[i+1] == 1:
            p_dr.append(r[i] - r[i+1])
            p_dpf.append(pf[i] - pf[i+1])
            p_dcf.append(cf_al[i] - cf_al[i+1])
            p_dg.append(g_ep[i] - g_ep[i+1])
            p_dc.append(bprp_ep[i] - bprp_ep[i+1])
            p_dpsi.append(psi[i] - psi[i+1])
            p_rpf.append(r[i]); p_rff.append(r[i+1])

p_dr = np.array(p_dr); p_dpf = np.array(p_dpf); p_dcf = np.array(p_dcf)
print(f"N_pairs={len(p_dr)} | mean(r_PFOV)={np.mean(p_rpf):+.4f}, mean(r_FFOV)={np.mean(p_rff):+.4f} | corr(r_PFOV, r_FFOV)={stats.pearsonr(p_rpf, p_rff).statistic:+.4f}", flush=True)
print(f"  pf_PFOV - pf_FFOV: med={np.median(p_dpf):+.4f}, std={np.std(p_dpf):.4f} | corr(dr, dpf)={stats.pearsonr(p_dr, p_dpf).statistic:+.4f}", flush=True)
print(f"  cf_PFOV - cf_FFOV: med={np.median(p_dcf):+.4f}, std={np.std(p_dcf):.4f} | corr(dr, dcf)={stats.pearsonr(p_dr, p_dcf).statistic:+.4f}", flush=True)
print(f"  dg std={np.std(p_dg):.4f}, corr(dr, dg)={stats.pearsonr(p_dr, p_dg).statistic:+.4f}", flush=True)
print(f"  dc std={np.std(p_dc):.4f}, corr(dr, dc)={stats.pearsonr(p_dr, p_dc).statistic:+.4f}", flush=True)
print(f"  dpsi std={np.std(p_dpsi):.4f}, corr(dr, dpsi)={stats.pearsonr(p_dr, p_dpsi).statistic:+.4f}", flush=True)
# Check raw y[i] vs y[i+1] and check ONE star's raw transit table!
sid0 = sorted(trans["source_id"].unique())[0]
g0 = trans[trans["source_id"] == sid0].sort_values("t_days_2010").head(12)
g0["fov"] = ((g0["transit_id"].to_numpy(np.int64) >> 15) & 1)
print("\nSample 12 transits of 1 star:")
print(g0[["t_days_2010", "fov", "psi_rad", "pf", "y", "sig_formal", "sig", "colour_factor_al", "g_ep", "bprp_ep"]].to_string(index=False))