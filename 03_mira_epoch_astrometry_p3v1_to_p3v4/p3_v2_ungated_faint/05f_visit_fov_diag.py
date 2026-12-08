import os, sys, json, math
import numpy as np, pandas as pd
from scipy import stats
from scipy.linalg import cho_solve

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
sys.path.insert(0, OUT)
import importlib.util
spec = importlib.util.spec_from_file_location("p3v2", os.path.join(OUT, "05_run_locked_p3v2_ungated_analysis.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

lock = json.loads(open(os.path.join(OUT, "P3_V2_UNGATED_PREREG_LOCK.json")).read())
df = pd.read_parquet(os.path.join(OUT, "05_per_star_ungated.parquet"))
trans = pd.read_parquet(os.path.join(OUT, "04_ungated_merged_transits.parquet"))
prim_ids = set(int(s) for s in lock["cohorts"]["primary_zero_gate_unsat_A_sids"])

# Check 1: Within-visit PFOV vs FFOV difference RMS, cross-visit correlation of (PFOV - FFOV), and visit-averaged residual RMS!
rows = []
diff_cross_visit = []
for sid in sorted(prim_ids):
    grp = trans[trans["source_id"] == sid].sort_values("t_days_2010")
    td = grp["t_days_2010"].to_numpy(float); ty = grp["t_yr_2017_5"].to_numpy(float); psi = grp["psi_rad"].to_numpy(float)
    pf = grp["pf"].to_numpy(float); y = grp["y"].to_numpy(float); sig = grp["sig"].to_numpy(float)
    g_ep = grp["g_ep"].to_numpy(float); bprp_ep = grp["bprp_ep"].to_numpy(float); cf_al = grp["colour_factor_al"].to_numpy(float)
    fov = ((grp["transit_id"].to_numpy(np.int64) >> 15) & 1)  # 0=PFOV, 1=FFOV

    X_f, X_n, _ = m.build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al)
    jm2 = float(df.loc[df["source_id"] == sid, "jit_m2_mas"].iloc[0])
    S0 = np.diag(sig**2 + jm2**2) + (m.NUIS_PRIOR_VAR * (X_n @ X_n.T) if X_n.shape[1] > 0 else 0.0)
    d0 = m.reml_details(y, X_f, S0)
    r = y - X_f @ d0[1]
    if X_n.shape[1] > 0:
        r = r - X_n @ (m.NUIS_PRIOR_VAR * (X_n.T @ cho_solve(d0[2], r, check_finite=False)))

    # Group into 2-day visits
    vis_list = []; cur = [0]
    for i in range(1, len(td)):
        if td[i] - td[cur[0]] <= 2.0: cur.append(i)
        else: vis_list.append(cur); cur = [i]
    vis_list.append(cur)

    d_pf_ff, v_means, v_both_means = [], [], []
    for v in vis_list:
        vi = np.array(v)
        p_idx = vi[fov[vi] == 0]; f_idx = vi[fov[vi] == 1]
        v_means.append(float(np.mean(r[vi])))
        if len(p_idx) > 0 and len(f_idx) > 0:
            d_pf_ff.append(0.5 * (float(np.mean(r[p_idx])) - float(np.mean(r[f_idx]))))
            v_both_means.append(0.5 * (float(np.mean(r[p_idx])) + float(np.mean(r[f_idx]))))
    for i in range(len(d_pf_ff)):
        for j in range(i+1, len(d_pf_ff)):
            diff_cross_visit.append(d_pf_ff[i] * d_pf_ff[j] / max(float(np.var(r)), 1e-8))
    rows.append({
        "source_id": sid,
        "rms_transit": float(np.std(r)),
        "rms_fov_halfdiff": float(np.sqrt(np.mean(np.array(d_pf_ff)**2))) if d_pf_ff else np.nan,
        "rms_visit_both_avg": float(np.std(v_both_means)) if len(v_both_means) >= 5 else np.nan,
        "n_visits": len(vis_list), "n_both_visits": len(v_both_means),
    })

dv = df[df["source_id"].isin(prim_ids)].merge(pd.DataFrame(rows), on="source_id")
print("=== VISIT-LEVEL PFOV-FFOV OSCILLATION DIAGNOSTIC (PRIMARY 130 ZERO-GATE MIRAS) ===", flush=True)
for sp, sub in dv.groupby("subpool"):
    print(f"  [{sp:16s}] N={len(sub):2d} | rms_transit={sub['rms_transit'].median():.4f} | rms_FOV_halfdiff={sub['rms_fov_halfdiff'].median():.4f} | rms_PFOV+FFOV_avg={sub['rms_visit_both_avg'].median():.4f} | n_vis={sub['n_visits'].median():.0f} (both={sub['n_both_visits'].median():.0f})", flush=True)
a_cv = np.array(diff_cross_visit)
print(f"  Cross-visit correlation of visit-level (PFOV-FFOV)/2: mean={np.mean(a_cv):+.4f} ± {np.std(a_cv)/math.sqrt(len(a_cv)):.4f} (N={len(a_cv)})", flush=True)
print(f"  Spearman(rms_FOV_halfdiff, theta_R) = {stats.spearmanr(dv['rms_fov_halfdiff'].dropna(), dv.loc[dv['rms_fov_halfdiff'].notna(),'theta_R_2mass']).statistic:+.3f}", flush=True)
print(f"  Spearman(rms_FOV_halfdiff, BP-RP)   = {stats.spearmanr(dv['rms_fov_halfdiff'].dropna(), dv.loc[dv['rms_fov_halfdiff'].notna(),'med_bprp_ep']).statistic:+.3f}", flush=True)
print(f"  Spearman(rms_PFOV+FFOV_avg, theta_R)= {stats.spearmanr(dv['rms_visit_both_avg'].dropna(), dv.loc[dv['rms_visit_both_avg'].notna(),'theta_R_2mass']).statistic:+.3f}", flush=True)
print(f"  Spearman(rms_PFOV+FFOV_avg, BP-RP)  = {stats.spearmanr(dv['rms_visit_both_avg'].dropna(), dv.loc[dv['rms_visit_both_avg'].notna(),'med_bprp_ep']).statistic:+.3f}", flush=True)