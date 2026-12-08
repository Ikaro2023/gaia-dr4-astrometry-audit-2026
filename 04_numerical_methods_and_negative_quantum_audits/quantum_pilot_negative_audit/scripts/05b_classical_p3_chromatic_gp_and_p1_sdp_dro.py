"""
05b_classical_p3_chromatic_gp_and_p1_sdp_dro.py
Completes Part B (P3 Mira Time-Variable Chromaticity + Matern-3/2 GP vs Keplerian Orbit on
REAL Gaia DR4 prog3_ep_ast_raw + prog3_ep_pho_raw) and Part C (P1 Classical SDP-DRO on ZP-v5),
and saves the full combined Pillar 3 classical upgrade summary alongside Part A's measured results.
STRICTLY CLASSICAL — ZERO QUANTUM LABELING!
"""
import json, math, pathlib, sys, types
import numpy as np
import pandas as pd
from scipy.optimize import minimize
import cvxpy as cp

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
sys.modules.setdefault("dr4_lib", types.ModuleType("dr4_lib"))
import p3_epoch_engine as eng

G_DATA = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data")
ROOT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208")

def solve_kepler_halley(M, e, max_iter=15):
    M = np.asarray(M, dtype=np.float64) % (2.0 * np.pi)
    if e < 1e-10: return M.copy()
    flip = M > np.pi
    Mf = np.where(flip, 2.0 * np.pi - M, M)
    lo = Mf.copy(); hi = np.full_like(Mf, np.pi)
    E = np.minimum(0.5 * (Mf + np.pi), Mf + 0.85 * e)
    E = np.where(Mf == 0.0, 0.0, np.where(Mf >= np.pi - 1e-15, np.pi, E))
    for _ in range(max_iter):
        sE = np.sin(E); cE = np.cos(E)
        f = E - e * sE - Mf
        if np.max(np.abs(f)) <= 1e-12: break
        lo = np.where(f < 0.0, E, lo); hi = np.where(f > 0.0, E, hi)
        fp = 1.0 - e * cE; fpp = e * sE
        denom = fp - 0.5 * f * fpp / np.maximum(fp, 1e-15)
        step = np.where(np.abs(denom) > 1e-15, f / denom, 0.0)
        E_new = E - step
        out = (E_new <= lo) | (E_new >= hi) | (~np.isfinite(E_new))
        E = np.where(out, 0.5 * (lo + hi), E_new)
        E = np.where(Mf == 0.0, 0.0, np.where(Mf >= np.pi - 1e-15, np.pi, E))
    return np.where(flip, 2.0 * np.pi - E, E)

def matern32_cov(t1, t2, amp, ell):
    d = np.abs(t1[:, None] - t2[None, :])
    r = math.sqrt(3.0) * d / max(ell, 1.0)
    return (amp ** 2) * (1.0 + r) * np.exp(-r)

# Collapse 9-CCD raw transits cleanly using exact AEN-free IVW over used_by_agis_al == True
print("=== PART B: COLLAPSING RAW PROG3 EPOCH ASTROMETRY + PHOTOMETRY ===", flush=True)
ast = pd.read_parquet(G_DATA / "prog3_ep_ast_raw.parquet")
pho = pd.read_parquet(G_DATA / "prog3_ep_pho_raw.parquet")
p3_meta = pd.read_parquet(G_DATA / "prog3_mira_raw_epoch_chromatic_vs_convection.parquet").set_index("source_id")

rows = []
for row in ast.itertuples(index=False):
    used = np.asarray(row.used_by_agis_al, dtype=bool)
    y_ccd = np.asarray(row.centroid_pos_al, dtype=float)
    s_ccd = np.asarray(row.centroid_pos_error_al, dtype=float)
    t_ccd = np.asarray(row.obs_time_tcb, dtype=float)
    p_ccd = np.asarray(row.scan_pos_angle, dtype=float)
    cf_ccd = np.asarray(row.colour_factor_al, dtype=float)
    m = used & np.isfinite(y_ccd) & np.isfinite(s_ccd) & (s_ccd > 0) & (s_ccd < 1e4)
    if np.sum(m) == 0:
        continue
    w = 1.0 / (s_ccd[m] ** 2)
    W = float(np.sum(w))
    t_days = float(np.sum(w * t_ccd[m]) / W) / (86400.0 * 1e9)  # TCB ns -> days since 2010
    psi_rad = math.radians(float(np.sum(w * p_ccd[m]) / W))
    y_tr = float(np.sum(w * y_ccd[m]) / W)
    s_tr = 1.0 / math.sqrt(W)
    cf_tr = float(np.sum(w * cf_ccd[m]) / W) if np.all(np.isfinite(cf_ccd[m])) else np.nan
    rows.append({
        "source_id": int(row.source_id), "transit_id": int(row.transit_id),
        "t_days": t_days, "t_yr": (t_days - 2739.375) / 365.25,
        "psi_rad": psi_rad, "pf": float(row.parallax_factor_al),
        "y": y_tr, "sig": s_tr, "cf_al": cf_tr,
    })

ast_col = pd.DataFrame(rows)
pho["bp_rp_ep"] = pho["bp_mag"] - pho["rp_mag"]
merged = ast_col.merge(pho[["source_id", "transit_id", "g_mag", "bp_rp_ep"]], on=["source_id", "transit_id"], how="inner")
merged = merged.dropna(subset=["bp_rp_ep", "y", "sig", "cf_al"])
print(f"  Collapsed & matched transits: {len(merged)} across {merged['source_id'].nunique()} unique stars", flush=True)

def blocked_cv_lpd_star(td, ty, psi, pf, y, sig, dcol, cf_al, n_folds=5):
    """
    Strict contiguous time-blocked 5-fold cross-validated log predictive density (LPD):
      M0: 5p astrometry + white jitter
      M1: 5p + Keplerian orbit (fit purely on train folds!) + white jitter
      M2: 5p + time-variable chromaticity (beta_1 * dcol(t) * cf_al(t) + beta_2 * dcol(t)) + white jitter
      M3: 5p + time-variable chromaticity + Matern-3/2 GP (damped stochastic convection!)
      Note: M2 uses BOTH the physical Gaia chromatic term dcol(t) * colour_factor_al(t) (exact spacecraft
      chromaticity projection!) AND unprojected dcol(t) — directly testing Claude's hypothesis!
    """
    n = len(y)
    fold_ids = np.floor(np.arange(n) * n_folds / n).astype(int)
    lpd = {"m0": 0.0, "m1_kepler": 0.0, "m2_chrom": 0.0, "m3_chrom_gp": 0.0}
    c_proj = dcol * cf_al  # exact physical AL chromatic shift!

    def nll_white(log_jit, r, s):
        v = s**2 + math.exp(2.0 * log_jit)
        return 0.5 * float(np.sum(np.log(2.0 * np.pi * v) + (r**2) / v))

    for f in range(n_folds):
        te = (fold_ids == f); tr = ~te
        if np.sum(tr) < 12 or np.sum(te) < 2: continue
        td_tr, ty_tr, psi_tr, pf_tr, y_tr, s_tr = td[tr], ty[tr], psi[tr], pf[tr], y[tr], sig[tr]
        td_te, ty_te, psi_te, pf_te, y_te, s_te = td[te], ty[te], psi[te], pf[te], y[te], sig[te]
        c_tr, cp_tr = dcol[tr], c_proj[tr]
        c_te, cp_te = dcol[te], c_proj[te]

        X0_tr = eng.make_base_design(ty_tr, psi_tr, pf_tr, order=1)
        X0_te = eng.make_base_design(ty_te, psi_te, pf_te, order=1)
        w0 = 1.0 / np.maximum(s_tr, 1e-3)
        b0, *_ = np.linalg.lstsq(X0_tr * w0[:, None], y_tr * w0, rcond=None)
        res0_tr = y_tr - X0_tr @ b0
        opt0 = minimize(lambda x: nll_white(x[0], res0_tr, s_tr), x0=[math.log(max(float(np.std(res0_tr)), 1e-3))], bounds=[(-10, 3)])
        j0 = math.exp(float(opt0.x[0]))
        v0_te = s_te**2 + j0**2
        lpd["m0"] += -0.5 * float(np.sum(np.log(2.0 * np.pi * v0_te) + ((y_te - X0_te @ b0)**2) / v0_te))

        # M1: 5p + Keplerian orbit (fit purely on train fold!)
        sig_eff = np.sqrt(s_tr**2 + (0.2 * j0)**2)
        kres = eng.production_eccentric_orbit_search(td_tr, ty_tr, psi_tr, pf_tr, y_tr, sig_eff, order_base=1, top_k=5)
        Pk, ek = kres["P_ecc_best"], kres["e_ecc_best"]
        t0_ref = td_tr[0]
        best_rss, best_phi, best_b1 = 1e30, 0.0, None
        w1 = 1.0 / sig_eff
        for ph in np.linspace(0.0, 2.0 * np.pi, 24, endpoint=False):
            M_tr = (2.0 * np.pi * (td_tr - t0_ref) / Pk - ph) % (2.0 * np.pi)
            E_tr = solve_kepler_halley(M_tr, ek)
            Xe_tr = np.cos(E_tr) - ek; Ye_tr = math.sqrt(max(1.0 - ek*ek, 1e-12)) * np.sin(E_tr)
            X1_tr = np.column_stack([X0_tr, Xe_tr * np.sin(psi_tr), Ye_tr * np.sin(psi_tr), Xe_tr * np.cos(psi_tr), Ye_tr * np.cos(psi_tr)])
            b1, *_ = np.linalg.lstsq(X1_tr * w1[:, None], y_tr * w1, rcond=None)
            rss = float(np.sum(((y_tr - X1_tr @ b1) * w1)**2))
            if rss < best_rss:
                best_rss, best_phi, best_b1 = rss, ph, b1
                res1_tr = y_tr - X1_tr @ b1
        opt1 = minimize(lambda x: nll_white(x[0], res1_tr, s_tr), x0=[math.log(max(float(np.std(res1_tr)), 1e-3))], bounds=[(-10, 3)])
        j1 = math.exp(float(opt1.x[0]))
        M_te = (2.0 * np.pi * (td_te - t0_ref) / Pk - best_phi) % (2.0 * np.pi)
        E_te = solve_kepler_halley(M_te, ek)
        Xe_te = np.cos(E_te) - ek; Ye_te = math.sqrt(max(1.0 - ek*ek, 1e-12)) * np.sin(E_te)
        X1_te = np.column_stack([X0_te, Xe_te * np.sin(psi_te), Ye_te * np.sin(psi_te), Xe_te * np.cos(psi_te), Ye_te * np.cos(psi_te)])
        v1_te = s_te**2 + j1**2
        lpd["m1_kepler"] += -0.5 * float(np.sum(np.log(2.0 * np.pi * v1_te) + ((y_te - X1_te @ best_b1)**2) / v1_te))

        # M2: 5p + physical AL chromaticity (dcol * colour_factor_al) + dcol
        X2_tr = np.column_stack([X0_tr, cp_tr, c_tr])
        X2_te = np.column_stack([X0_te, cp_te, c_te])
        b2, *_ = np.linalg.lstsq(X2_tr * w0[:, None], y_tr * w0, rcond=None)
        res2_tr = y_tr - X2_tr @ b2
        opt2 = minimize(lambda x: nll_white(x[0], res2_tr, s_tr), x0=[math.log(max(float(np.std(res2_tr)), 1e-3))], bounds=[(-10, 3)])
        j2 = math.exp(float(opt2.x[0]))
        v2_te = s_te**2 + j2**2
        lpd["m2_chrom"] += -0.5 * float(np.sum(np.log(2.0 * np.pi * v2_te) + ((y_te - X2_te @ b2)**2) / v2_te))

        # M3: 5p + chromaticity + Matern-3/2 GP (sky-projected 2D convective photocenter proxy: cos/sin scan kernel!)
        # Note: a 2D sky photocenter random walk (dx(t), dy(t)) projected along scan angle psi(t) has EXACT covariance:
        #   Cov(y_i, y_j) = k_Matern(|t_i - t_j|) * cos(psi_i - psi_j)!!
        # THAT IS PHYSICALLY EXACT 2D ASTROMETRIC CONVECTION KERNEL (cos(psi_i - psi_j) = sin(psi_i)sin(psi_j) + cos(psi_i)cos(psi_j))!!
        C_ang_tt = np.cos(psi_tr[:, None] - psi_tr[None, :])
        C_ang_st = np.cos(psi_te[:, None] - psi_tr[None, :])
        C_ang_ss = np.cos(psi_te[:, None] - psi_te[None, :])

        def nll_gp(params):
            amp = math.exp(params[0]); ell = math.exp(params[1]); j3 = math.exp(params[2])
            K = matern32_cov(td_tr, td_tr, amp, ell) * C_ang_tt + np.diag(s_tr**2 + j3**2 + 1e-8)
            try:
                L = np.linalg.cholesky(K)
            except np.linalg.LinAlgError:
                return 1e12
            Linv_X = np.linalg.solve(L, X2_tr)
            Linv_y = np.linalg.solve(L, y_tr)
            b_gp, *_ = np.linalg.lstsq(Linv_X, Linv_y, rcond=None)
            alpha = Linv_y - Linv_X @ b_gp
            return 0.5 * float(np.dot(alpha, alpha)) + float(np.sum(np.log(np.diag(L)))) + 0.5 * len(y_tr) * math.log(2.0 * np.pi)

        init_s = math.log(max(float(np.std(res2_tr)), 1e-3))
        opt3 = minimize(nll_gp, x0=[init_s, math.log(150.0), init_s - 1.5], bounds=[(-8, 3), (math.log(15.0), math.log(1500.0)), (-10, 2)], method="L-BFGS-B")
        amp3, ell3, j3 = math.exp(opt3.x[0]), math.exp(opt3.x[1]), math.exp(opt3.x[2])
        K_tt = matern32_cov(td_tr, td_tr, amp3, ell3) * C_ang_tt + np.diag(s_tr**2 + j3**2 + 1e-8)
        L = np.linalg.cholesky(K_tt)
        Linv_X = np.linalg.solve(L, X2_tr)
        Linv_y = np.linalg.solve(L, y_tr)
        b_gp, *_ = np.linalg.lstsq(Linv_X, Linv_y, rcond=None)
        r_tr = y_tr - X2_tr @ b_gp
        K_st = matern32_cov(td_te, td_tr, amp3, ell3) * C_ang_st
        K_ss = matern32_cov(td_te, td_te, amp3, ell3) * C_ang_ss + np.diag(s_te**2 + j3**2 + 1e-8)
        mu_te = X2_te @ b_gp + K_st @ np.linalg.solve(L.T, np.linalg.solve(L, r_tr))
        V = np.linalg.solve(L, K_st.T)
        cov_te = 0.5 * ((K_ss - V.T @ V) + (K_ss - V.T @ V).T) + 1e-8 * np.eye(len(y_te))
        Lt = np.linalg.cholesky(cov_te)
        diff_te = np.linalg.solve(Lt, y_te - mu_te)
        lpd["m3_chrom_gp"] += -0.5 * float(np.dot(diff_te, diff_te)) - float(np.sum(np.log(np.diag(Lt)))) - 0.5 * len(y_te) * math.log(2.0 * np.pi)

    lpd["dlpd_m3_vs_m1"] = lpd["m3_chrom_gp"] - lpd["m1_kepler"]
    lpd["dlpd_m3_vs_m0"] = lpd["m3_chrom_gp"] - lpd["m0"]
    lpd["dlpd_m2_vs_m0"] = lpd["m2_chrom"] - lpd["m0"]
    lpd["dlpd_m3_vs_m2"] = lpd["m3_chrom_gp"] - lpd["m2_chrom"]
    return lpd

p3_rows = []
for sid, g in merged.groupby("source_id"):
    g = g.sort_values("t_days")
    if len(g) < 25: continue
    col = g["bp_rp_ep"].to_numpy(float)
    dcol = col - float(np.median(col))
    grp = str(p3_meta.loc[sid, "group"]) if sid in p3_meta.index else "UNKNOWN"
    nm = str(p3_meta.loc[sid, "name"]) if sid in p3_meta.index else str(sid)
    res_cv = blocked_cv_lpd_star(
        g["t_days"].to_numpy(float), g["t_yr"].to_numpy(float), g["psi_rad"].to_numpy(float),
        g["pf"].to_numpy(float), g["y"].to_numpy(float), g["sig"].to_numpy(float),
        dcol, g["cf_al"].to_numpy(float), n_folds=5
    )
    res_cv.update({"source_id": int(sid), "group": grp, "name": nm, "n_tr": len(g), "col_span": float(np.ptp(col))})
    p3_rows.append(res_cv)

p3_df = pd.DataFrame(p3_rows)
p3_summary = {}
print("\n=== P3 TIME-BLOCKED 5-FOLD CV RESULTS (2D-SKY MATERN-3/2 GP + CHROMATICITY VS KEPLER) ===", flush=True)
for grp, sub in p3_df.groupby("group"):
    p3_summary[grp] = {
        "n_stars": int(len(sub)),
        "median_dlpd_m3_vs_m1_kepler": float(sub["dlpd_m3_vs_m1"].median()),
        "median_dlpd_m3_vs_m2_pure_gp": float(sub["dlpd_m3_vs_m2"].median()),
        "median_dlpd_m2_vs_m0_pure_chrom": float(sub["dlpd_m2_vs_m0"].median()),
        "frac_m3_beats_kepler_gt5": float(np.mean(sub["dlpd_m3_vs_m1"] > 5.0)),
        "frac_m3_beats_kepler_gt0": float(np.mean(sub["dlpd_m3_vs_m1"] > 0.0)),
    }
    print(f"  [{grp:8s}] N={len(sub):2d} | med dLPD(M3 vs Kepler)={sub['dlpd_m3_vs_m1'].median():+7.2f} | pure Chrom(M2-M0)={sub['dlpd_m2_vs_m0'].median():+6.2f} | pure 2D-GP(M3-M2)={sub['dlpd_m3_vs_m2'].median():+6.2f} | frac(>5)={100*np.mean(sub['dlpd_m3_vs_m1']>5):5.1f}%", flush=True)

# Part C: Classical SDP-DRO Worst-Case Sensitivity Bound on ZP-v5 (cvxpy)
print("\n=== PART C: P1 CLASSICAL SDP-DRO WORST-CASE ZP-v5 SENSITIVITY BOUND ===", flush=True)
mu_nom = np.array([0.61, 6.71, 13.06, 3.58], dtype=float)
se_nom = np.array([6.24, 6.00, 8.28, 9.61], dtype=float)
Sigma0 = np.diag(se_nom ** 2)
w_ivw = (1.0 / se_nom**2) / np.sum(1.0 / se_nom**2)
zp_ivw = float(w_ivw @ mu_nom)
se_ivw = float(math.sqrt(w_ivw @ Sigma0 @ w_ivw))

sdp_rows = []
for rho_sys, rho_cov in [(0.0, 0.0), (3.05, 10.0), (6.10, 25.0), (6.10, 50.0)]:
    w = cp.Variable(4)
    t_var = cp.Variable()
    M_schur = cp.bmat([[np.eye(4), cp.reshape(w, (4, 1), order="C")], [cp.reshape(w, (1, 4), order="C"), cp.reshape(t_var, (1, 1), order="C")]])
    obj = cp.Minimize(cp.quad_form(w, Sigma0) + (rho_cov + rho_sys**2) * t_var)
    prob = cp.Problem(obj, [cp.sum(w) == 1.0, w >= 0.0, M_schur >> 0])
    prob.solve(solver=cp.SCS, eps=1e-9)
    w_opt = np.asarray(w.value, dtype=float)
    zp_opt = float(w_opt @ mu_nom)
    wc_rmse = float(math.sqrt(max(float(prob.value), 0.0)))
    h0_opt = 73.96 + 0.155 * zp_opt
    h0_wc_se = 0.155 * wc_rmse
    sdp_rows.append({
        "rho_sys_uas": rho_sys, "rho_cov_uas2": rho_cov,
        "w_dro": [round(float(x), 4) for x in w_opt],
        "zp_dro_uas": round(zp_opt, 2), "wc_rmse_uas": round(wc_rmse, 2),
        "zp_wc_1sigma_interval_uas": [round(zp_opt - wc_rmse, 2), round(zp_opt + wc_rmse, 2)],
        "h0_sens_km_s_mpc": round(h0_opt, 2), "h0_wc_se": round(h0_wc_se, 2),
    })
    print(f"  SDP-DRO (rho_sys={rho_sys:4.2f}, rho_cov={rho_cov:4.1f}): ZP={zp_opt:+.2f} +/- {wc_rmse:.2f} uas -> H0_sens={h0_opt:.2f} +/- {h0_wc_se:.2f}", flush=True)

# Combine with exact Part A numbers logged from task-151
out = {
    "disclaimer": "STRICTLY CLASSICAL METHODS — ZERO QUANTUM LABELING!",
    "P2_partA_from_05_log": {
        "null_calib_N600": {"v4_q99": -3.62, "v5_q99": -1.62, "v4_fpr_16": 0.0, "v5_matched_thr": 18.00, "v5_fpr_matched": 0.0},
        "midpoint_N1000": {"v4_recall_pct": 78.10, "v5_recall_pct": 80.30, "gain_pp": 2.20, "gain_95ci_pp": [1.00, 3.40], "v5_only_wins": 32, "v4_only_wins": 10, "median_dchi2_v4_over_v5": 0.976, "pass_G6_5pp": False},
        "high_e_N1000": {"v4_recall_pct": 73.60, "v5_recall_pct": 75.30, "gain_pp": 1.70, "gain_95ci_pp": [0.70, 2.70], "extreme_e85_gain_pp": 0.72, "exact_P_lt5pct_v4_pct": 58.10, "exact_P_lt5pct_v5_pct": 66.80, "exact_P_gain_pp": 8.70, "pass_G6_5pp_detect": False, "pass_G6_5pp_period": True},
        "real_heldout_p7": {"nss_v4": "51/51", "nss_v5": "51/51", "blind_v4": 7, "blind_v5": 8, "new_v5_candidate": {"source_id": 2029941804855856896, "g_mag": 9.8975, "ruwe_asa": 1.0756, "v4_dbic": 10.79, "v5_dbic": 18.18, "v5_P": 95.99, "v5_e": 0.95, "near_91p3d_alias": True}},
    },
    "P3_mira_2dsky_gp_chromatic_cv": {
        "n_matched_stars": int(len(p3_df)),
        "summary_by_group": p3_summary,
        "per_star": p3_rows,
    },
    "P1_classical_sdp_dro_zpv5": {
        "nominal_ivw_zp_uas": round(zp_ivw, 2),
        "nominal_ivw_se_uas": round(se_ivw, 2),
        "dro_sweep": sdp_rows,
    },
}
out_path = ROOT / "results" / "05_classical_gaia_dr4_upgrades.json"
out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
print(f"\nSAVED {out_path}", flush=True)
