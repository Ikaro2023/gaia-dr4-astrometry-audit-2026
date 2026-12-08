"""
05e_post_unblinding_fov_diagnostic.py
STRICTLY POST-UNBLINDING EXPLORATORY MECHANISTIC DIAGNOSTIC — DOES NOT MODIFY OR OVERRIDE
LOCKED P3-V2 VERDICT (NEGATIVE_NO_UNGATED_2D_SIGNAL)!

1. Measures exact Gaia DR4 PFOV vs FFOV (bit 15 of transit_id: 0=PFOV, 1=FFOV) chromatic astrometric
   offset across BOTH P3-v2 (155 ungated O-rich Miras) AND P3-v1 (266 stars incl. RED_CEPHEID, SRVs, Miras)!
2. Tests what happens to white jitter (jit_sum), frac(LRT==0), 5-fold CV dLPD(M3_SUM - M3_1D_AL),
   and hierarchical theta_R scaling on the 155 ungated Miras when (fov_sign, fov_sign*dcol, fov_sign*dG)
   are added as nuisance terms to remove the 21-sigma Gaia PFOV-FFOV chromatic offset!
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import json, math, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
from scipy import stats
from scipy.linalg import cho_solve

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
P3V1 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched"
sys.path.insert(0, OUT)
import importlib.util
spec = importlib.util.spec_from_file_location("p3v2", os.path.join(OUT, "05_run_locked_p3v2_ungated_analysis.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


def build_design_with_fov(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_sign, tr_mask=None):
    X_fix, X_nuis, n_g = m.build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al, tr_mask=tr_mask)
    if tr_mask is None:
        tr_mask = np.ones(len(td), dtype=bool)
    dG = g_ep - float(np.median(g_ep[tr_mask]))
    dC = bprp_ep - float(np.median(bprp_ep[tr_mask]))
    extra = [fov_sign, fov_sign * dC, fov_sign * dG]
    cols = []
    for col in extra:
        mu = float(np.mean(col[tr_mask])); sd = float(np.std(col[tr_mask]))
        if sd > 1e-8:
            cols.append((col - mu) / sd)
    if cols:
        X_nuis = np.column_stack([X_nuis] + cols) if X_nuis.shape[1] > 0 else np.column_stack(cols)
    return X_fix, X_nuis, n_g


def cv_with_fov(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_sign, n_folds=5):
    n = len(y)
    fold_ids = np.floor(np.arange(n) * n_folds / n).astype(int)
    lpds = {"m2": 0.0, "1d": 0.0, "sum": 0.0}
    def eval_p(tr, te, X_fix, X_nuis, a1, l1, a2, l2, jit):
        n_te = int(np.sum(te))
        dt_all = np.abs(td[:, None] - td[None, :]); C_all = np.cos(psi[:, None] - psi[None, :])
        K = m.NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T)
        if a1 > 0: K = K + (a1 * a1) * m.matern32_corr(dt_all, l1)
        if a2 > 0: K = K + (a2 * a2) * m.matern32_corr(dt_all, l2) * C_all
        K[np.diag_indices(n)] += sig**2 + jit**2
        S_TT = K[np.ix_(tr, tr)]; S_sT = K[np.ix_(te, tr)]; S_ss = K[np.ix_(te, te)]
        det = m.reml_details(y[tr], X_fix[tr], S_TT)
        if det is None: return -1e6
        _, beta, cS, cX, _ = det
        r_T = y[tr] - X_fix[tr] @ beta
        mu_s = X_fix[te] @ beta + S_sT @ cho_solve(cS, r_T, check_finite=False)
        H = X_fix[te] - S_sT @ cho_solve(cS, X_fix[tr], check_finite=False)
        V_s = 0.5 * ((S_ss - S_sT @ cho_solve(cS, S_sT.T, check_finite=False) + H @ cho_solve(cX, H.T, check_finite=False)) + (S_ss - S_sT @ cho_solve(cS, S_sT.T, check_finite=False) + H @ cho_solve(cX, H.T, check_finite=False)).T)
        try:
            cV = m.cho_factor(V_s + 1e-10 * np.eye(n_te), lower=True, check_finite=False)
        except Exception: return -1e6
        diff = y[te] - mu_s
        return -0.5 * (float(diff @ cho_solve(cV, diff, check_finite=False)) + 2.0 * float(np.sum(np.log(np.diag(cV[0])))) + n_te * math.log(2.0 * math.pi))
    for f in range(n_folds):
        te = (fold_ids == f); tr = ~te
        if int(np.sum(tr)) < 15 or int(np.sum(te)) < 2: continue
        X_fix, X_nuis, _ = build_design_with_fov(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_sign, tr_mask=tr)
        dt_T = np.abs(td[tr, None] - td[None, tr]); C_T = np.cos(psi[tr, None] - psi[None, tr])
        base_T = np.diag(sig[tr]**2) + m.NUIS_PRIOR_VAR * (X_nuis[tr] @ X_nuis[tr].T)
        _, j2 = m.fit_m2_white(y[tr], X_fix[tr], base_T)
        ll1, p1 = m.fit_gp_1comp(y[tr], X_fix[tr], dt_T, C_T, base_T, mode="1d", fast=True)
        _, ps, _ = m.fit_m3_sum(y[tr], X_fix[tr], dt_T, C_T, base_T, p1, ll1, fast=True)
        lpds["m2"] += eval_p(tr, te, X_fix, X_nuis, 0, 100, 0, 100, j2)
        lpds["1d"] += eval_p(tr, te, X_fix, X_nuis, p1[0], p1[1], 0, 100, p1[2])
        lpds["sum"] += eval_p(tr, te, X_fix, X_nuis, ps[0], ps[1], ps[2], ps[3], ps[4])
    return lpds


def run_star_fov(task):
    sid, gd = task
    td, ty, psi, pf, y, sig = gd["td"], gd["ty"], gd["psi"], gd["pf"], gd["y"], gd["sig"]
    g_ep, bprp_ep, cf_al, fov_s = gd["g_ep"], gd["bprp_ep"], gd["cf_al"], gd["fov_s"]
    n = len(y)
    # 1. Measure raw PFOV - FFOV shift (7p WLS residual with NO fov nuisance)
    X_f0, X_n0, _ = m.build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al)
    b0 = np.diag(sig**2) + (m.NUIS_PRIOR_VAR * (X_n0 @ X_n0.T) if X_n0.shape[1] > 0 else 0.0)
    _, jm2_0 = m.fit_m2_white(y, X_f0, b0)
    d0 = m.reml_details(y, X_f0, b0 + jm2_0**2 * np.eye(n))
    r0 = y - X_f0 @ d0[1]
    if X_n0.shape[1] > 0:
        r0 = r0 - X_n0 @ (m.NUIS_PRIOR_VAR * (X_n0.T @ cho_solve(d0[2], r0, check_finite=False)))
    delta_fov_half = 0.5 * (float(np.mean(r0[fov_s > 0])) - float(np.mean(r0[fov_s < 0]))) if (np.any(fov_s > 0) and np.any(fov_s < 0)) else np.nan

    # 2. Fit nested REML + 61pt profile + 5-fold CV WITH fov nuisance terms!
    X_fix, X_nuis, _ = build_design_with_fov(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s)
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig**2) + m.NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T)
    ll_m2, j_m2 = m.fit_m2_white(y, X_fix, base_S)
    ll_1d, p_1d = m.fit_gp_1comp(y, X_fix, dt, C_ang, base_S, mode="1d", fast=False)
    ll_sum, p_sum, _ = m.fit_m3_sum(y, X_fix, dt, C_ang, base_S, p_1d, ll_1d, fast=False)
    lrt_fov = max(0.0, 2.0 * (ll_sum - ll_1d))
    prof = m.compute_profile_a2_61pt(y, X_fix, dt, C_ang, base_S, p_sum)
    cv = cv_with_fov(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_s)
    # Also B=40 quick Cholesky-exact bootstrap under FOV-corrected M3_1D_AL!
    S_1d = base_S + (p_1d[0]**2) * m.matern32_corr(dt, p_1d[1]) + (p_1d[2]**2) * np.eye(n)
    L_1d = np.linalg.cholesky(S_1d + 1e-10 * np.eye(n))
    rng = np.random.default_rng(20261208 + (int(sid) % 1000000007))
    bl = np.empty(40, dtype=float)
    for b in range(40):
        ys = L_1d @ rng.standard_normal(n)
        l1b, p1b = m.fit_gp_1comp(ys, X_fix, dt, C_ang, base_S, mode="1d", fast=True)
        l2b, _, _ = m.fit_m3_sum(ys, X_fix, dt, C_ang, base_S, p1b, l1b, fast=True)
        bl[b] = max(0.0, 2.0 * (l2b - l1b))
    ng = int(np.sum(bl > lrt_fov + 1e-9)); ne = int(np.sum(np.abs(bl - lrt_fov) <= 1e-9))
    p_boot = float((1 + ng + ne) / 41.0)
    z_mid = float(stats.norm.isf(min(max((0.5 + ng + 0.5 * ne) / 41.0, 1e-12), 1.0 - 1e-12)))

    return {
        "source_id": int(sid),
        "delta_fov_half_mas": delta_fov_half,
        "jit_m2_fov": float(j_m2), "jit_sum_fov": float(p_sum[4]),
        "A1_al_fov": float(p_sum[0]), "sigma_2d_sky_fov": float(math.sqrt(2.0) * p_sum[2]),
        "lrt_fov": float(lrt_fov), "p_boot_fov": p_boot, "z_mid_fov": z_mid,
        "cv_dlpd_sum_vs_1d_fov": float(cv["sum"] - cv["1d"]),
        "cv_dlpd_sum_vs_m2_fov": float(cv["sum"] - cv["m2"]),
        "ll_gain_fov_m2": float(ll_m2),
    }, prof, bl


if __name__ == "__main__":
    t0 = time.time()
    # Part 1: Measure delta_fov across P3-v1 pools (RED_CEPHEID, FAR_SRV, NEAR_SRV, FAR_MIRA, NEAR_MIRA)!
    print("=== PART 1: GAIA DR4 PFOV-FFOV CHROMATIC OFFSET ACROSS ALL P3-V1 POOLS (266 STARS) ===", flush=True)
    df1 = pd.read_parquet(os.path.join(P3V1, "06_per_star_reml_cv_bootstrap.parquet"))
    tr1 = pd.read_parquet(os.path.join(P3V1, "05_locked_merged_transits.parquet"))
    fov1_rows = []
    for sid, grp in tr1.groupby("source_id"):
        grp = grp.sort_values("t_days_2010")
        if len(grp) < 25: continue
        fov_s = 1.0 - 2.0 * ((grp["transit_id"].to_numpy(np.int64) >> 15) & 1).astype(float)
        X_f, X_n, _ = m.build_design_matrices(grp["t_days_2010"].to_numpy(float), grp["t_yr_2017_5"].to_numpy(float), grp["psi_rad"].to_numpy(float), grp["pf"].to_numpy(float), grp["g_ep"].to_numpy(float), grp["bprp_ep"].to_numpy(float), grp["colour_factor_al"].to_numpy(float))
        S0 = np.diag(grp["sig"].to_numpy(float)**2 + 0.15**2) + (m.NUIS_PRIOR_VAR * (X_n @ X_n.T) if X_n.shape[1] > 0 else 0.0)
        d0 = m.reml_details(grp["y"].to_numpy(float), X_f, S0)
        r = grp["y"].to_numpy(float) - X_f @ d0[1]
        if X_n.shape[1] > 0: r = r - X_n @ (m.NUIS_PRIOR_VAR * (X_n.T @ cho_solve(d0[2], r, check_finite=False)))
        dh = 0.5 * (float(np.mean(r[fov_s > 0])) - float(np.mean(r[fov_s < 0]))) if (np.any(fov_s > 0) and np.any(fov_s < 0)) else np.nan
        fov1_rows.append({"source_id": int(sid), "delta_fov_half_mas": dh})
    df1f = df1.merge(pd.DataFrame(fov1_rows), on="source_id", how="inner")
    for pl in ["RED_CEPHEID", "FAR_SRV", "NEAR_SRV", "FAR_MIRA", "NEAR_MIRA"]:
        sub = df1f[df1f["pool"] == pl]
        print(f"  [P3v1 {pl:11s}] N={len(sub):2d} | med G={sub['med_G_ep'].median():.2f} | med BP-RP={sub['med_bprp_ep'].median():.2f} | med delta_FOV_half={sub['delta_fov_half_mas'].median():+.4f} mas (med |delta|={sub['delta_fov_half_mas'].abs().median():.4f} mas)", flush=True)

    # Part 2: Full FOV-corrected exploratory run on ALL 155 P3-v2 ungated Miras!
    print("\n=== PART 2: POST-UNBLINDING EXPLORATORY FOV-CORRECTED CHECK ON ALL 155 P3-V2 UNGATED MIRAS ===", flush=True)
    lock = json.loads(open(os.path.join(OUT, "P3_V2_UNGATED_PREREG_LOCK.json")).read())
    df2 = pd.read_parquet(os.path.join(OUT, "05_per_star_ungated.parquet"))
    tr2 = pd.read_parquet(os.path.join(OUT, "04_ungated_merged_transits.parquet"))
    tasks = []
    for sid, grp in tr2.groupby("source_id"):
        grp = grp.sort_values("t_days_2010")
        fov_s = 1.0 - 2.0 * ((grp["transit_id"].to_numpy(np.int64) >> 15) & 1).astype(float)
        tasks.append((int(sid), {
            "td": grp["t_days_2010"].to_numpy(float), "ty": grp["t_yr_2017_5"].to_numpy(float),
            "psi": grp["psi_rad"].to_numpy(float), "pf": grp["pf"].to_numpy(float),
            "y": grp["y"].to_numpy(float), "sig": grp["sig"].to_numpy(float),
            "g_ep": grp["g_ep"].to_numpy(float), "bprp_ep": grp["bprp_ep"].to_numpy(float),
            "cf_al": grp["colour_factor_al"].to_numpy(float), "fov_s": fov_s,
        }))

    recs = []; prof_m = {}; boot_m = {}
    with ProcessPoolExecutor(max_workers=12) as ex:
        for f in as_completed([ex.submit(run_star_fov, t) for t in tasks]):
            r, p, bl = f.result()
            recs.append(r); prof_m[r["source_id"]] = p; boot_m[r["source_id"]] = bl
    dff = df2.merge(pd.DataFrame(recs), on="source_id", how="inner").sort_values("source_id").reset_index(drop=True)
    dff.to_parquet(os.path.join(OUT, "05e_post_unblinding_fov_exploratory.parquet"), index=False)

    prim_ids = set(int(s) for s in lock["cohorts"]["primary_zero_gate_unsat_A_sids"])
    xl_ids = set(int(s) for s in lock["cohorts"]["ungated_XL_zero_gate_sids"])
    zg_ids = set(int(s) for s in lock["cohorts"]["extended_zero_gate_allQ_sids"])

    for lbl, sub in [
        ("UNGATED_SMALL_A_ZG", dff[(dff["source_id"].isin(prim_ids)) & (dff["subpool"] == "UNGATED_SMALL_A")]),
        ("UNGATED_LARGE_A_ZG", dff[(dff["source_id"].isin(prim_ids)) & (dff["subpool"] == "UNGATED_LARGE_A")]),
        ("UNGATED_XL_ANYQ_ZG", dff[dff["source_id"].isin(xl_ids)]),
        ("PRIMARY_ALL_ZG_A", dff[dff["source_id"].isin(prim_ids)]),
    ]:
        emp = m.empirical_combined_bootstrap(sub["lrt_fov"].to_numpy(float), np.vstack([boot_m[int(s)] for s in sub["source_id"]]), n_mc=10000, seed=42)
        p_cv = float(stats.wilcoxon(sub["cv_dlpd_sum_vs_1d_fov"]).pvalue)
        print(f"  [{lbl:18s}] N={len(sub):3d} | dFOV_half={sub['delta_fov_half_mas'].median():+.4f} (|d|={sub['delta_fov_half_mas'].abs().median():.4f}) | jit_sum: {sub['jit_sum_mas'].median():.3f}->{sub['jit_sum_fov'].median():.3f} | sig2D_fov={sub['sigma_2d_sky_fov'].median():.4f} | frac(LRT=0)={100*(sub['lrt_fov']<=1e-9).mean():.0f}% | p<.05={int((sub['p_boot_fov']<0.05).sum())}/{len(sub)} | emp_p_z={emp['emp_p_stouffer_z']:.4f} (Z={emp['emp_standardized_Z']:+.2f}) | CV_fov={sub['cv_dlpd_sum_vs_1d_fov'].median():+.4f} (p={p_cv:.4f})", flush=True)

    # Hierarchical gamma(log10 theta_R) AND component specificity AFTER FOV removal (EXPLORATORY!)
    sub_p = dff[dff["source_id"].isin(prim_ids)].reset_index(drop=True)
    sub_z = dff[dff["source_id"].isin(zg_ids)].reset_index(drop=True)
    ctrl_6 = ["log_sig_al_pred", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "logP", "log10_ntr"]
    h_p = m.fit_hier_multistart_repaired(sub_p, np.vstack([prof_m[int(s)] for s in sub_p["source_id"]]), ["log10_thetaR"] + ctrl_6)
    h_z = m.fit_hier_multistart_repaired(sub_z, np.vstack([prof_m[int(s)] for s in sub_z["source_id"]]), ["log10_thetaR"] + ctrl_6)
    print(f"\n  [EXPLORATORY FOV-CORRECTED H1_130_ZG_A] tau={h_p['tau_dex']:.3f} | gamma(log10_thetaR)={h_p['coefficients']['log10_thetaR']['estimate']:+.3f} (CI {h_p['coefficients']['log10_thetaR']['ci95']}, p={h_p['coefficients']['log10_thetaR']['p']:.3e})", flush=True)
    print(f"  [EXPLORATORY FOV-CORRECTED H1_146_ZG  ] tau={h_z['tau_dex']:.3f} | gamma(log10_thetaR)={h_z['coefficients']['log10_thetaR']['estimate']:+.3f} (CI {h_z['coefficients']['log10_thetaR']['ci95']}, p={h_z['coefficients']['log10_thetaR']['p']:.3e})", flush=True)
    for ycol in ["sigma_2d_sky_fov", "jit_sum_fov", "A1_al_fov", "delta_fov_half_mas"]:
        rr, pr = stats.spearmanr(sub_p["theta_R_2mass"], np.abs(sub_p[ycol]) if "delta" in ycol else sub_p[ycol])
        rp, pp = m.partial_spearman(sub_p.assign(_y=np.abs(sub_p[ycol]) if "delta" in ycol else sub_p[ycol]), "_y", "log10_thetaR", ctrl_6)
        print(f"  [EXPLORATORY FOV partial rho on 130] {ycol:18s}: raw={rr:+.3f} (p={pr:.2e}) | partial={rp:+.3f} (p={pp:.2e})", flush=True)
    print(f"\nDONE 05e in {time.time()-t0:.1f}s!", flush=True)
