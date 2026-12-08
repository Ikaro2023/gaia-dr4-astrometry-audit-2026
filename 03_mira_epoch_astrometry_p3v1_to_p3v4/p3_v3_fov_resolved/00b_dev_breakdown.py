import os, numpy as np, pandas as pd
from scipy import stats

P3V1 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched"
P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"

d_cal = pd.read_parquet(os.path.join(P3V3, "00_dev_kvfov_calibration.parquet"))
d1 = pd.read_parquet(os.path.join(P3V1, "06_per_star_reml_cv_bootstrap.parquet"))
m = d_cal[d_cal["cohort"] == "DEV_V1_NEAR_MIRA"].merge(d1[["source_id", "med_G_ep", "frac_g_lt_11", "frac_g_lt_8", "p_7p_accel", "K_qflg", "is_C_star", "col_span_95_5", "G_span_95_5"]], on="source_id")

print("=== DEV_V1_NEAR_MIRA (N=99) BREAKDOWN UNDER K_visit_FOV + 8p (cf_al) ===", flush=True)
for lbl, sub in [
    ("ALL NEAR_MIRA", m),
    ("Excl accel p<0.01 (outcome-indep!)", m[m["p_7p_accel"] >= 0.01]),
    ("O-rich only", m[m["is_C_star"] == 0]),
    ("O-rich & accel>=0.01", m[(m["is_C_star"] == 0) & (m["p_7p_accel"] >= 0.01)]),
    ("thR in [1.0, 1.5)", m[(m["theta_R"] >= 1.0) & (m["theta_R"] < 1.5)]),
    ("thR in [1.5, 2.0)", m[(m["theta_R"] >= 1.5) & (m["theta_R"] < 2.0)]),
    ("thR in [2.0, 3.0)", m[(m["theta_R"] >= 2.0) & (m["theta_R"] < 3.0)]),
    ("thR >= 3.0", m[m["theta_R"] >= 3.0]),
    ("thR >= 2.0 & accel>=0.01", m[(m["theta_R"] >= 2.0) & (m["p_7p_accel"] >= 0.01)]),
    ("med_G >= 9.0 (moderately bright)", m[m["med_G_ep"] >= 9.0]),
    ("med_G < 9.0 (very bright)", m[m["med_G_ep"] < 9.0]),
    ("med_G >= 9.0 & thR >= 1.8", m[(m["med_G_ep"] >= 9.0) & (m["theta_R"] >= 1.8)]),
    ("2MASS Qflg in {A,B,C} (unsat!)", m[m["K_qflg"].isin(["A", "B", "C"])]),
]:
    if len(sub) < 3: continue
    p_cv = float(stats.wilcoxon(sub["cv_sum_vs_1d"]).pvalue) if np.any(sub["cv_sum_vs_1d"] != 0) else 1.0
    print(f"  [{lbl:34s}] N={len(sub):2d} | medG={sub['med_G_ep'].median():.2f} thR={sub['theta_R'].median():.2f} | sig2D={sub['sigma_2d_sky'].median():.3f} (sig/th={(sub['sigma_2d_sky']/sub['theta_R']).median():.3f}) | jit={sub['jit_sum'].median():.3f} | p<.05={int((sub['p_boot']<0.05).sum()):2d}/{len(sub):2d} | CV={sub['cv_sum_vs_1d'].median():+.3f} (p={p_cv:.4f})", flush=True)