"""
05b_post_unblinding_diagnostics.py
STRICTLY POST-UNBLINDING DIAGNOSTICS (ZERO override of locked verdict NEGATIVE_NO_UNGATED_2D_SIGNAL!):
  1. Investigate WHY emp_p_z = 1.0000 (Z = -4.80): compare obs(fast=False) vs obs(fast=True) vs boot(fast=True),
     check exact frac(LRT == 0) in obs vs boot, check residual kurtosis/outliers!
  2. Investigate the 0.32 mas white jitter (jit_sum) scaling with theta_R (partial rho = +0.322, p = 2.65e-4):
     decompose vs R_PL, plx_PL, G-K, BP-RP, Kmag, med_G, min_G, sig_formal, blended_frac, multipeak_frac, |b|!
  3. Non-parametric residual pair-covariance check vs dt and cos(dpsi) across dt bins [0,2], [2,20], [20,150], [150,500] d!
  4. Post-unblinding sensitivity / upper-limit check on c = sigma_2D / theta_R at the ACTUAL observed ungated noise floor (jit=0.32 mas)!
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import json, math, sys
import numpy as np
import pandas as pd
from scipy import stats
from scipy.linalg import cho_solve

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
sys.path.insert(0, OUT)
import importlib.util
spec = importlib.util.spec_from_file_location("p3v2", os.path.join(OUT, "05_run_locked_p3v2_ungated_analysis.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

lock = json.loads(open(os.path.join(OUT, "P3_V2_UNGATED_PREREG_LOCK.json"), "r", encoding="utf-8").read())
df = pd.read_parquet(os.path.join(OUT, "05_per_star_ungated.parquet"))
meta = pd.read_parquet(os.path.join(OUT, "02_ungated_blind_metadata.parquet"))
trans = pd.read_parquet(os.path.join(OUT, "04_ungated_merged_transits.parquet"))
bnpz = np.load(os.path.join(OUT, "05_boot_lrts_155x100.npz"))
boot_by_sid = {int(s): bnpz["boot_lrts"][i] for i, s in enumerate(bnpz["source_ids"])}

prim_ids = set(int(s) for s in lock["cohorts"]["primary_zero_gate_unsat_A_sids"])
xl_ids = set(int(s) for s in lock["cohorts"]["ungated_XL_zero_gate_sids"])
df_prim = df[df["source_id"].isin(prim_ids)].copy().reset_index(drop=True)

# 1. WHY Z = -4.80?! Compare obs LRT distribution vs boot LRT distribution AND test fast=True on obs!
print("=== 1. DIAGNOSTIC A: WHY WAS emp_p_z = 1.0000 (Z = -4.80)? ===", flush=True)
obs_lrt_all = df["lrt_sum_vs_1d"].to_numpy()
boot_all = np.vstack([boot_by_sid[int(s)] for s in df["source_id"]])
print(f"  ALL 155 obs : frac(LRT==0)={100*np.mean(obs_lrt_all<=1e-9):.1f}% | med={np.median(obs_lrt_all):.4f} | mean={np.mean(obs_lrt_all):.4f} | q90={np.percentile(obs_lrt_all,90):.3f} | q95={np.percentile(obs_lrt_all,95):.3f} | max={np.max(obs_lrt_all):.3f}", flush=True)
print(f"  ALL 155 boot: frac(LRT==0)={100*np.mean(boot_all<=1e-9):.1f}% | med={np.median(boot_all):.4f} | mean={np.mean(boot_all):.4f} | q90={np.percentile(boot_all,90):.3f} | q95={np.percentile(boot_all,95):.3f} | max={np.max(boot_all):.3f}", flush=True)

# Check fast=True vs fast=False on 30 real stars!
fast_lrts, slow_lrts = [], []
kurts = []
for sid in df_prim["source_id"].iloc[:40]:
    grp = trans[trans["source_id"] == sid].sort_values("t_days_2010")
    td = grp["t_days_2010"].to_numpy(float); ty = grp["t_yr_2017_5"].to_numpy(float); psi = grp["psi_rad"].to_numpy(float)
    pf = grp["pf"].to_numpy(float); y = grp["y"].to_numpy(float); sig = grp["sig"].to_numpy(float)
    g_ep = grp["g_ep"].to_numpy(float); bprp_ep = grp["bprp_ep"].to_numpy(float); cf_al = grp["colour_factor_al"].to_numpy(float)
    X_fix, X_nuis, _ = m.build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al)
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig ** 2) + (m.NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T) if X_nuis.shape[1] > 0 else 0.0)
    ll1_f, p1_f = m.fit_gp_1comp(y, X_fix, dt, C_ang, base_S, mode="1d", ell_max=600.0, fast=True)
    ll2_f, _, _ = m.fit_m3_sum(y, X_fix, dt, C_ang, base_S, p1_f, ll1_f, ell_max=600.0, fast=True)
    fast_lrts.append(max(0.0, 2.0 * (ll2_f - ll1_f)))
    slow_lrts.append(float(df.loc[df["source_id"] == sid, "lrt_sum_vs_1d"].iloc[0]))
    # Compute 7p WLS residual kurtosis
    S_w = base_S + (float(df.loc[df["source_id"] == sid, "jit_m2_mas"].iloc[0]) ** 2) * np.eye(len(y))
    det = m.reml_details(y, X_fix, S_w)
    r = y - X_fix @ det[1]
    z_res = r / np.sqrt(np.diag(S_w))
    kurts.append(float(stats.kurtosis(z_res)))

fast_lrts = np.array(fast_lrts); slow_lrts = np.array(slow_lrts)
print(f"  40-star fast=True vs fast=False check:", flush=True)
print(f"    obs(fast=False): frac==0={100*np.mean(slow_lrts<=1e-9):.1f}%, mean={np.mean(slow_lrts):.4f}, max={np.max(slow_lrts):.3f}", flush=True)
print(f"    obs(fast=True) : frac==0={100*np.mean(fast_lrts<=1e-9):.1f}%, mean={np.mean(fast_lrts):.4f}, max={np.max(fast_lrts):.3f}", flush=True)
print(f"    max|fast - slow| = {np.max(np.abs(fast_lrts - slow_lrts)):.4f}, median(fast - slow) = {np.median(fast_lrts - slow_lrts):+.4f}", flush=True)
print(f"    standardized residual excess kurtosis: med={np.median(kurts):+.2f}, q75={np.percentile(kurts,75):+.2f}, q90={np.percentile(kurts,90):+.2f}", flush=True)

# 2. DIAGNOSTIC B: WHAT DRIVES THE 0.32 MAS WHITE JITTER (jit_sum_mas) IN STRICTLY UNGATED MIRAS?!
print("\n=== 2. DIAGNOSTIC B: WHAT DRIVES THE 0.22–0.38 MAS WHITE JITTER IN UNGATED MIRAS? ===", flush=True)
# Compute per-star blended_frac, multipeak_frac, sig_formal, sig_emp_excess from transits!
tr_agg = trans.groupby("source_id").agg(
    sig_formal_med=("sig_formal", "median"),
    sig_tr_med=("sig", "median"),
    n_ccd_med=("n_ccd", "median"),
    blended_mean=("blended_frac", "mean"),
    multipeak_mean=("multipeak_frac", "mean"),
).reset_index()
meta_cols = [c for c in ["source_id", "ra", "dec", "Jmag", "Hmag", "Kmag", "phot_g_mean_mag", "bp_rp", "amp_g"] if c in meta.columns]
d2 = df_prim.merge(tr_agg, on="source_id", how="left").merge(meta[[c for c in meta_cols if c not in df_prim.columns or c == "source_id"]], on="source_id", how="left")
# Compute Galactic latitude |b| if ra, dec exist
if "ra" in d2.columns and "dec" in d2.columns:
    ra_r = np.deg2rad(d2["ra"].to_numpy(float)); dec_r = np.deg2rad(d2["dec"].to_numpy(float))
    ra_g = np.deg2rad(192.85948); dec_g = np.deg2rad(27.12825)
    sin_b = np.sin(dec_r)*np.sin(dec_g) + np.cos(dec_r)*np.cos(dec_g)*np.cos(ra_r - ra_g)
    d2["abs_gal_b"] = np.abs(np.rad2deg(np.arcsin(np.clip(sin_b, -1, 1))))

for sp, sub in d2.groupby("subpool"):
    print(f"  [{sp:16s}] N={len(sub):2d} | sig_formal={sub['sig_formal_med'].median():.4f} | sig_tr={sub['sig_tr_med'].median():.4f} | jit_m2={sub['jit_m2_mas'].median():.4f} | jit_sum={sub['jit_sum_mas'].median():.4f} | A1={sub['A1_al_mas'].median():.4f} | sig2D={sub['sigma_2d_sky_mas'].median():.4f} | blend={sub['blended_mean'].mean():.3f} | mp={sub['multipeak_mean'].mean():.3f}", flush=True)

# Regress log10(jit_sum_mas) and log10(jit_m2_mas) on R_PL, plx_PL, G-K, med_bprp, col_span, G_span, med_G, Kmag, blended, multipeak, |b|!
print("\n  Pairwise Spearman with jit_sum_mas on PRIMARY_ZG_A (N=130):", flush=True)
cand_covs = ["theta_R_2mass", "theta_R_vb99_proxy", "R_au_PL", "plx_PL", "Kmag", "G_minus_K", "med_G_ep", "min_G_ep", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "logP", "sig_formal_med", "sig_tr_med", "blended_mean", "multipeak_mean"]
if "abs_gal_b" in d2.columns: cand_covs.append("abs_gal_b")
for c in cand_covs:
    r, p = stats.spearmanr(d2[c], d2["jit_sum_mas"])
    print(f"    {c:20s}: rho={r:+.3f} (p={p:.2e})", flush=True)

# Multiple OLS on log10(jit_sum_mas) decomposing R_PL vs plx_PL AND controlling for G_minus_K, med_bprp, med_G, sig_tr_med, blended, multipeak!
d2["log10_sig_tr_med"] = np.log10(np.maximum(d2["sig_tr_med"], 1e-4))
print("\n  Multiple OLS on log10(jit_sum_mas) (PRIMARY_ZG_A, N=130):", flush=True)
for mname, cols in [
    ("M_base_thetaR", ["log10_thetaR", "log_sig_al_pred", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "logP", "log10_ntr"]),
    ("M_R_vs_plx", ["log10_R_PL", "log10_plx_PL", "log_sig_al_pred", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "log10_ntr"]),
    ("M_with_sigtr_GK_galb", ["log10_thetaR", "log10_sig_tr_med", "G_minus_K", "abs_gal_b", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "logP"]),
    ("M_R_plx_sigtr_galb", ["log10_R_PL", "log10_plx_PL", "log10_sig_tr_med", "abs_gal_b", "med_bprp_ep", "col_span_95_5", "G_span_95_5"]),
]:
    res_o = m.ols_slope_se_p(d2, "jit_sum_mas", cols, log10_y=True)
    parts = [f"{k}={v['est']:+.3f}±{v['se']:.3f}(p={v['p']:.1e})" for k, v in list(res_o.items())[:5]]
    print(f"    [{mname:22s}] " + " | ".join(parts), flush=True)

# 3. NON-PARAMETRIC RESIDUAL PAIR-COVARIANCE VS DT AND COS(DPSI) (ZERO GP ASSUMPTIONS!)
print("\n=== 3. NON-PARAMETRIC RESIDUAL CORRELATION VS DT & COS(DPSI) (UNGATED_LARGE_A + XL, N=77) ===", flush=True)
big_ids = set(df_prim[df_prim["subpool"] == "UNGATED_LARGE_A"]["source_id"]) | xl_ids
bins = [(0.0, 2.0), (2.0, 20.0), (20.0, 100.0), (100.0, 300.0), (300.0, 700.0)]
bin_pairs = {b: ([], [], []) for b in bins}  # (r_i*r_j, cos_dpsi, abs_cos_dpsi)
for sid in big_ids:
    grp = trans[trans["source_id"] == sid].sort_values("t_days_2010")
    td = grp["t_days_2010"].to_numpy(float); ty = grp["t_yr_2017_5"].to_numpy(float); psi = grp["psi_rad"].to_numpy(float)
    pf = grp["pf"].to_numpy(float); y = grp["y"].to_numpy(float); sig = grp["sig"].to_numpy(float)
    g_ep = grp["g_ep"].to_numpy(float); bprp_ep = grp["bprp_ep"].to_numpy(float); cf_al = grp["colour_factor_al"].to_numpy(float)
    X_fix, X_nuis, _ = m.build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al)
    jm2 = float(df.loc[df["source_id"] == sid, "jit_m2_mas"].iloc[0])
    S_m2 = np.diag(sig ** 2 + jm2 ** 2) + (m.NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T) if X_nuis.shape[1] > 0 else 0.0)
    det = m.reml_details(y, X_fix, S_m2)
    r = y - X_fix @ det[1]
    # Also project out MAP nuisance effects so residuals are nuisance-cleaned!
    if X_nuis.shape[1] > 0:
        b_nuis = m.NUIS_PRIOR_VAR * (X_nuis.T @ cho_solve(det[2], r, check_finite=False))
        r = r - X_nuis @ b_nuis
    n = len(r)
    ii, jj = np.triu_indices(n, k=1)
    dts = np.abs(td[ii] - td[jj])
    cps = np.cos(psi[ii] - psi[jj])
    prods = r[ii] * r[jj]
    for b in bins:
        mk = (dts >= b[0]) & (dts < b[1])
        if np.any(mk):
            bin_pairs[b][0].extend(prods[mk].tolist())
            bin_pairs[b][1].extend(cps[mk].tolist())

for b in bins:
    pr = np.array(bin_pairs[b][0]); cp = np.array(bin_pairs[b][1])
    # Fit prods = c0 (1D-AL) + c1 * cos(dpsi) (2D-sky)!
    X_c = np.column_stack([np.ones(len(pr)), cp])
    beta = np.linalg.lstsq(X_c, pr, rcond=None)[0]
    res_c = pr - X_c @ beta
    se = np.sqrt(np.diag((np.sum(res_c**2)/(len(pr)-2)) * np.linalg.inv(X_c.T @ X_c)))
    # Also split into aligned (cos > 0.5) vs anti-aligned (cos < -0.5)
    pos_m = float(np.mean(pr[cp > 0.5])) if np.any(cp > 0.5) else np.nan
    neg_m = float(np.mean(pr[cp < -0.5])) if np.any(cp < -0.5) else np.nan
    sig_1d_est = math.sqrt(max(0.0, beta[0]))
    sig_2d_est = math.sqrt(max(0.0, 2.0 * beta[1]))
    print(f"  dt in [{b[0]:5.1f},{b[1]:5.1f}) d | N_pairs={len(pr):6d} | 1D_c0={beta[0]:+.4f}±{se[0]:.4f} (A1~{sig_1d_est:.3f}) | 2D_c1={beta[1]:+.4f}±{se[1]:.4f} (sig2D~{sig_2d_est:.3f}, z={beta[1]/se[1]:+.2f}) | mean(cos>.5)={pos_m:+.4f}, mean(cos<-.5)={neg_m:+.4f}", flush=True)

# 4. POST-UNBLINDING UPPER-LIMIT / POWER CHECK AT REAL OBSERVED WHITE JITTER (0.32 mas)!
print("\n=== 4. POST-UNBLINDING DETECTION POWER AT REAL OBSERVED NOISE FLOOR (jit_white=0.32 mas, A1_AL=0.14 mas) ===", flush=True)
# Take real cadences of 25 UNGATED_LARGE_A stars (theta_R ~ 0.90 mas) and inject true 2D sky GP at c = 0.00, 0.10, 0.25, 0.40, 0.50!
rng = np.random.default_rng(20261208)
sample_sids = df_prim[df_prim["subpool"] == "UNGATED_LARGE_A"]["source_id"].iloc[:25].tolist()
star_cads = []
for sid in sample_sids:
    grp = trans[trans["source_id"] == sid].sort_values("t_days_2010")
    td = grp["t_days_2010"].to_numpy(float); ty = grp["t_yr_2017_5"].to_numpy(float); psi = grp["psi_rad"].to_numpy(float)
    pf = grp["pf"].to_numpy(float); sig = grp["sig"].to_numpy(float)
    g_ep = grp["g_ep"].to_numpy(float); bprp_ep = grp["bprp_ep"].to_numpy(float); cf_al = grp["colour_factor_al"].to_numpy(float)
    X_fix, X_nuis, _ = m.build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al)
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig ** 2) + (m.NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T) if X_nuis.shape[1] > 0 else 0.0)
    row = df.loc[df["source_id"] == sid].iloc[0]
    star_cads.append((X_fix, dt, C_ang, base_S, float(row["theta_R_2mass"]), float(row["jit_sum_mas"]), float(row["A1_al_mas"])))

for c_inj in (0.00, 0.10, 0.20, 0.35, 0.50):
    lrts, sigs = [], []
    for X_fix, dt, C_ang, base_S, th_r, j_obs, a1_obs in star_cads:
        n = len(X_fix)
        a2_tr = c_inj * th_r / math.sqrt(2.0)
        K = base_S + (a1_obs ** 2) * m.matern32_corr(dt, 120.0) + (a2_tr ** 2) * m.matern32_corr(dt, 150.0) * C_ang + (j_obs ** 2) * np.eye(n)
        L = np.linalg.cholesky(K + 1e-10 * np.eye(n))
        y_s = L @ rng.standard_normal(n)
        ll1, p1 = m.fit_gp_1comp(y_s, X_fix, dt, C_ang, base_S, mode="1d", ell_max=600.0, fast=True)
        ll2, p2, _ = m.fit_m3_sum(y_s, X_fix, dt, C_ang, base_S, p1, ll1, ell_max=600.0, fast=True)
        lrts.append(max(0.0, 2.0 * (ll2 - ll1))); sigs.append(math.sqrt(2.0) * p2[2])
    lrts = np.array(lrts); sigs = np.array(sigs)
    print(f"  [c_inj={c_inj:.2f} (sig2D={c_inj*0.90:.3f} mas vs jit=0.32)] N=25 | frac(LRT==0)={100*np.mean(lrts<=1e-9):.0f}% | med_LRT={np.median(lrts):.3f} | mean_LRT={np.mean(lrts):.3f} | frac(LRT>2.7)={100*np.mean(lrts>2.7):.0f}% | med_sig2D={np.median(sigs):.4f}", flush=True)
