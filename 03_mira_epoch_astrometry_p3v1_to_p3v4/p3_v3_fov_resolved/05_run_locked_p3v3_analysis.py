"""
05_run_locked_p3v3_analysis.py
EXACT EXECUTION OF LOCKED STUDY P3-v3 (P3_V3_FOV_RESOLVED_PREREG_LOCK.json,
SHA-256 = 61a1816293d3e495ae4c325aed76e74966712191fd9f0bf73c1a541f35e7711c;
p3v3_engine.py SHA-256 = dc28df8f0d536844e95a54861614d0f7f947428f2e4e324231193a267e0c3e3d).
STRICTLY CLASSICAL — ZERO QUANTUM LABELING. ZERO POST-UNBLINDING GOAL-POST MOVING.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_CBWR"] = "COMPATIBLE"

import hashlib, json, math, platform, sys, time, warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
import scipy
from scipy.linalg import cho_solve
from scipy import stats

warnings.filterwarnings("ignore")

P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
sys.path.insert(0, P3V3)
import p3v3_engine as eng

LOCK_PATH = os.path.join(P3V3, "P3_V3_FOV_RESOLVED_PREREG_LOCK.json")
EXPECTED_LOCK_SHA = "61a1816293d3e495ae4c325aed76e74966712191fd9f0bf73c1a541f35e7711c"
EXPECTED_ENG_SHA = "dc28df8f0d536844e95a54861614d0f7f947428f2e4e324231193a267e0c3e3d"


def hodges_lehmann(arr):
    a = np.asarray(arr, dtype=float)
    a = a[np.isfinite(a)]
    n = len(a)
    if n == 0: return float("nan")
    wa = [0.5 * (a[i] + a[j]) for i in range(n) for j in range(i, n)]
    return float(np.median(wa))


def hl_bootstrap_ci(arr, n_bs=5000, seed=20261208):
    a = np.asarray(arr, dtype=float); a = a[np.isfinite(a)]
    n = len(a)
    if n < 3: return float("nan"), [float("nan"), float("nan")]
    hl_obs = hodges_lehmann(a)
    rng = np.random.default_rng(seed)
    bs = np.empty(n_bs, dtype=float)
    for b in range(n_bs):
        s = rng.choice(a, n, replace=True)
        # Vectorized HL on sample size <= 150
        i_idx, j_idx = np.triu_indices(n)
        bs[b] = float(np.median(0.5 * (s[i_idx] + s[j_idx])))
    return round(hl_obs, 4), [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]


def partial_spearman(df_sub, y_col, x_col, ctrl_cols):
    N = len(df_sub)
    ry = stats.rankdata(df_sub[y_col].to_numpy(float))
    rx = stats.rankdata(df_sub[x_col].to_numpy(float))
    Z = np.column_stack([np.ones(N)] + [stats.rankdata(df_sub[c].to_numpy(float)) for c in ctrl_cols])
    res_y = ry - Z @ np.linalg.lstsq(Z, ry, rcond=None)[0]
    res_x = rx - Z @ np.linalg.lstsq(Z, rx, rcond=None)[0]
    r, _ = stats.pearsonr(res_x, res_y)
    dof = N - len(ctrl_cols) - 2
    t_s = r * math.sqrt(dof / max(1.0 - r * r, 1e-12))
    return float(r), float(2.0 * stats.t.sf(abs(t_s), df=dof))


def bootstrap_delta_partial_rho(df_sub, y1_col, y2_col, x_col, ctrl_cols, n_bs=5000, seed=20261208):
    """Star-level bootstrap of Delta_rho = partial_rho(y1, x | ctrl) - partial_rho(y2, x | ctrl)."""
    r1_obs, p1 = partial_spearman(df_sub, y1_col, x_col, ctrl_cols)
    r2_obs, p2 = partial_spearman(df_sub, y2_col, x_col, ctrl_cols)
    d_obs = r1_obs - r2_obs
    N = len(df_sub)
    rng = np.random.default_rng(seed)
    arr_y1 = df_sub[y1_col].to_numpy(float)
    arr_y2 = df_sub[y2_col].to_numpy(float)
    arr_x = df_sub[x_col].to_numpy(float)
    arr_c = np.column_stack([df_sub[c].to_numpy(float) for c in ctrl_cols])
    diffs = np.empty(n_bs, dtype=float)
    for b in range(n_bs):
        ix = rng.integers(0, N, size=N)
        rx = stats.rankdata(arr_x[ix])
        ry1 = stats.rankdata(arr_y1[ix]); ry2 = stats.rankdata(arr_y2[ix])
        Z = np.column_stack([np.ones(N)] + [stats.rankdata(arr_c[ix, k]) for k in range(arr_c.shape[1])])
        Q, _ = np.linalg.qr(Z, mode="reduced")
        ex = rx - Q @ (Q.T @ rx)
        e1 = ry1 - Q @ (Q.T @ ry1)
        e2 = ry2 - Q @ (Q.T @ ry2)
        nx = float(np.linalg.norm(ex))
        r1 = float(ex @ e1) / max(nx * float(np.linalg.norm(e1)), 1e-12)
        r2 = float(ex @ e2) / max(nx * float(np.linalg.norm(e2)), 1e-12)
        diffs[b] = r1 - r2
    lo, hi = float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))
    return {
        "rho_sig2d": round(r1_obs, 4), "p_sig2d": p1,
        "rho_comp": round(r2_obs, 4), "p_comp": p2,
        "delta_rho": round(d_obs, 4), "ci95_delta_rho": [round(lo, 4), round(hi, 4)],
        "ci95_lo_gt_0": bool(lo > 0.0),
    }


def run_subset_refit_with_boot(td, ty, psi, pf, y, sig, g_ep, bprp_ep, cf_al, fov_s, hw_gates, gap_days, B_boot, seed_i):
    """Helper for within-star single-gate refit and visit-gap sensitivity."""
    n = len(y)
    X_fix, X_sm, X_gt, _, _ = eng.build_design_8p_hw(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s, hw_gates=hw_gates)
    _, K_vfov, K_vcom = eng.build_visit_kernels(td, fov_s, gap_days=gap_days)
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig ** 2) + eng.nuis_cov_matrix(X_sm, X_gt)
    _, p2 = eng.fit_m2_bv(y, X_fix, K_vfov, K_vcom, base_S)
    ll1, p1 = eng.fit_1d_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p2)
    ll2, ps = eng.fit_sum_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1, ll1)
    lrt = max(0.0, 2.0 * (ll2 - ll1))
    S1 = base_S + (p1[2] ** 2) * np.eye(n) + (p1[3] ** 2) * K_vfov + (p1[4] ** 2) * K_vcom
    if p1[0] > 0: S1 = S1 + (p1[0] ** 2) * eng.matern32_corr(dt, p1[1])
    L1 = np.linalg.cholesky(S1 + 1e-10 * np.eye(n))
    rng = np.random.default_rng(seed_i)
    bl = np.empty(B_boot, dtype=float)
    for b in range(B_boot):
        ys = L1 @ rng.standard_normal(n)
        _, p2b = eng.fit_m2_bv(ys, X_fix, K_vfov, K_vcom, base_S)
        l1b, p1b = eng.fit_1d_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p2b)
        l2b, _ = eng.fit_sum_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1b, l1b)
        bl[b] = max(0.0, 2.0 * (l2b - l1b))
    return lrt, math.sqrt(2.0) * ps[2], bl


def analyze_single_star(task):
    sid, gd, meta_row, B_boot, run_large_sens = task
    td = gd["t_days_2010"]; ty = gd["t_yr_2017_5"]; psi = gd["psi_rad"]
    pf = gd["pf"]; y = gd["y"]; sig = gd["sig"]
    g_ep = gd["g_ep"]; bprp_ep = gd["bprp_ep"]; cf_al = gd["colour_factor_al"]
    hw_g = gd["hw_gate"]; hw_gc = gd["hw_g_class"]
    fov_s = eng.decode_fov_sign_strict(gd["transit_id"])
    n = len(y)

    # 1. Exact primary bivariate REML (gap=2.0 d, uncentered physical 8p + hardware gates + gate*psi!)
    X_fix, X_sm, X_gt, cf_dropped, n_active_gates = eng.build_design_8p_hw(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s, hw_gates=hw_g)
    vis_ids, K_vfov, K_vcom = eng.build_visit_kernels(td, fov_s, gap_days=2.0)
    n_vis = int(vis_ids[-1]) + 1
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig ** 2) + eng.nuis_cov_matrix(X_sm, X_gt)

    ll_m2, p_m2 = eng.fit_m2_bv(y, X_fix, K_vfov, K_vcom, base_S)
    ll_1d, p_1d = eng.fit_1d_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p_m2)
    ll_sum, p_sum = eng.fit_sum_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p_1d, ll_1d)
    lrt_obs = max(0.0, 2.0 * (ll_sum - ll_1d))
    sigma_2d_sky = math.sqrt(2.0) * p_sum[2]

    # Astrometry-derived acceleration Wald test strictly under M3_1D_BV null covariance!
    S_1d = base_S + (p_1d[2] ** 2) * np.eye(n) + (p_1d[3] ** 2) * K_vfov + (p_1d[4] ** 2) * K_vcom
    if p_1d[0] > 0.0: S_1d = S_1d + (p_1d[0] ** 2) * eng.matern32_corr(dt, p_1d[1])
    d_1d = eng.reml_details(y, X_fix, S_1d)
    p_dim = X_fix.shape[1]
    cov_1d = cho_solve(d_1d[3], np.eye(p_dim), check_finite=False)
    acc_b = d_1d[1][5:7]; acc_cov = cov_1d[5:7, 5:7]
    try:
        chi2_acc = float(acc_b @ np.linalg.solve(acc_cov, acc_b))
        p_accel = float(stats.chi2.sf(chi2_acc, df=2))
    except Exception:
        chi2_acc, p_accel = 0.0, 1.0

    # 2. Exact 62-pt profile REML curve (A2=0.0 + 61 log-spaced [0.001, 5.0])
    prof_62 = eng.compute_profile_a2_62pt(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, ll_1d, p_sum)

    # 3. Whole-visit 5-fold blocked CV (never splits a visit!)
    cv = eng.cv_5fold_visit_blocked(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_s, hw_gates=hw_g, gap_days=2.0)

    # 4. Matched-optimizer B=100 exact lower-triangular np.linalg.cholesky bootstrap!
    S_1d_jit = S_1d + 1e-10 * np.eye(n)
    L_1d = np.linalg.cholesky(S_1d_jit)
    chol_err = float(np.max(np.abs(L_1d @ L_1d.T - S_1d_jit)))
    assert chol_err < 1e-8, f"Cholesky err {chol_err} on sid={sid}"

    rng = np.random.default_rng(20261208 + (int(sid) % 1000000007))
    boot_lrts = np.empty(B_boot, dtype=float)
    for b in range(B_boot):
        ys = L_1d @ rng.standard_normal(n)
        _, p2b = eng.fit_m2_bv(ys, X_fix, K_vfov, K_vcom, base_S)
        l1b, p1b = eng.fit_1d_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p2b)
        l2b, _ = eng.fit_sum_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1b, l1b)
        boot_lrts[b] = max(0.0, 2.0 * (l2b - l1b))

    n_gt = int(np.sum(boot_lrts > lrt_obs + 1e-9))
    n_eq = int(np.sum(np.abs(boot_lrts - lrt_obs) <= 1e-9))
    p_boot = float((1 + n_gt + n_eq) / (B_boot + 1))
    p_mid = min(max(float((0.5 + n_gt + 0.5 * n_eq) / (B_boot + 1)), 1e-12), 1.0 - 1e-12)
    z_mid = float(stats.norm.isf(p_mid))

    # Hardware gate summary telemetry
    g_vals, g_cnts = np.unique(hw_g, return_counts=True)
    dom_idx = int(np.argmax(g_cnts))
    dom_gate = int(g_vals[dom_idx]); dom_gate_n = int(g_cnts[dom_idx])
    frac_hw_gated = float(np.mean(hw_g > 0))
    n_hw_gate_classes = int(len(g_vals))

    # Sensitivity & cross-checks on FRESH_LARGE_MIRA!
    sens_boots = {}
    sg_elig = False; sg_lrt = float("nan"); sg_sig2d = float("nan")
    g1_lrt = float("nan"); g1_sig2d = float("nan"); g4_lrt = float("nan"); g4_sig2d = float("nan")
    w_res = {"w_valid": False, "w_lrt": float("nan"), "w_sigma2d": float("nan")}
    if run_large_sens:
        # (a) Mandatory within-star single-hardware-gate refit (ZERO gate transitions inside star!)
        if dom_gate_n >= 25:
            mk = (hw_g == dom_gate)
            sg_elig = True
            sg_lrt, sg_sig2d, sg_bl = run_subset_refit_with_boot(
                td[mk], ty[mk], psi[mk], pf[mk], y[mk], sig[mk], g_ep[mk], bprp_ep[mk], cf_al[mk], fov_s[mk],
                hw_gates=None, gap_days=2.0, B_boot=50, seed_i=20261211 + (int(sid) % 1000000007)
            )
            sens_boots["single_gate"] = sg_bl
        # (b) Visit-gap sensitivity {1.0, 4.0} d
        g1_lrt, g1_sig2d, g1_bl = run_subset_refit_with_boot(td, ty, psi, pf, y, sig, g_ep, bprp_ep, cf_al, fov_s, hw_g, 1.0, 40, 20261212 + (int(sid) % 1000000007))
        g4_lrt, g4_sig2d, g4_bl = run_subset_refit_with_boot(td, ty, psi, pf, y, sig, g_ep, bprp_ep, cf_al, fov_s, hw_g, 4.0, 40, 20261213 + (int(sid) % 1000000007))
        sens_boots["gap1d"] = g1_bl; sens_boots["gap4d"] = g4_bl
        # (c) Exact W-operator visit-averaged cross-check
        w_res = eng.exact_W_operator_visit_crosscheck(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_s, hw_gates=hw_g, gap_days=2.0)

    th_2m = float(meta_row["theta_R_2mass"])
    th_ir = float(meta_row["theta_R_midir_indep"]) if pd.notna(meta_row["theta_R_midir_indep"]) else float("nan")
    sf_s, sc_s = float(p_sum[5]), float(p_sum[6])
    rho_fov_est = (sc_s**2 - sf_s**2) / max(sc_s**2 + sf_s**2, 1e-12)

    rec = {
        "source_id": int(sid), "subpool": str(meta_row["subpool"]), "cand_class": str(meta_row["cand_class"]),
        "n_tr": int(n), "n_vis": int(n_vis), "cf_dropped": bool(cf_dropped), "n_active_gates": int(n_active_gates),
        "frac_hw_gated": frac_hw_gated, "n_hw_gate_classes": n_hw_gate_classes,
        "dom_hw_gate": dom_gate, "dom_hw_gate_n": dom_gate_n,
        "blended_mean": float(np.mean(gd["blended_frac"])), "multipeak_mean": float(np.mean(gd["multipeak_frac"])),
        "nu_eff_med": float(np.nanmedian(gd["nu_eff_used"])),
        "med_G_ep": float(meta_row["med_G_ep"]), "min_G_ep": float(meta_row["min_G_ep"]),
        "med_bprp_ep": float(meta_row["med_bprp_ep"]), "col_span_95_5": float(meta_row["col_span_95_5"]),
        "G_span_95_5": float(meta_row["G_span_95_5"]), "log_sig_al_pred": float(meta_row["log_sig_al_pred"]),
        "frac_g_lt_11": float(meta_row["frac_g_lt_11"]), "frac_g_lt_8p8": float(meta_row["frac_g_lt_8p8"]),
        "K_qflg": str(meta_row["K_qflg"]), "K_rflg": str(meta_row["K_rflg"]), "is_K_sat_rflg3": int(meta_row["is_K_sat_rflg3"]),
        "theta_R_2mass": th_2m, "theta_R_midir_indep": th_ir, "theta_R_vb99_proxy": float(meta_row["theta_R_vb99_proxy"]),
        "period_d": float(meta_row["period_d"]), "logP": float(meta_row["logP"]),
        "plx_PL": float(meta_row["plx_PL"]), "R_au_PL": float(meta_row["R_au_PL"]),
        "sig_formal_med": float(np.median(gd["sig_formal"])), "sig_tr_med": float(np.median(sig)),
        "ll_m2_bv": float(ll_m2), "ll_1d_bv": float(ll_1d), "ll_sum_bv": float(ll_sum), "lrt_sum_vs_1d": float(lrt_obs),
        "jit_m2": float(p_m2[0]), "sfov_m2": float(p_m2[1]), "svcom_m2": float(p_m2[2]),
        "A1_al": float(p_sum[0]), "ell1_al_d": float(p_sum[1]),
        "A2_sky": float(p_sum[2]), "ell2_sky_d": float(p_sum[3]),
        "jit_sum": float(p_sum[4]), "sfov_sum": sf_s, "svcom_sum": sc_s, "rho_fov_est": float(rho_fov_est),
        "sigma_2d_sky": float(sigma_2d_sky),
        "sigma_2d_over_th2m": float(sigma_2d_sky / max(th_2m, 1e-6)),
        "sigma_2d_over_thir": float(sigma_2d_sky / max(th_ir, 1e-6)) if np.isfinite(th_ir) else float("nan"),
        "A2_eq_0": bool(p_sum[2] == 0.0), "A1_eq_0": bool(p_sum[0] == 0.0),
        "chi2_8p_accel": float(chi2_acc), "p_8p_accel": float(p_accel), "flag_accel_lt_0p01": bool(p_accel < 0.01),
        "B_boot": int(B_boot), "p_boot": float(p_boot), "p_mid": float(p_mid), "z_boot": float(z_mid),
        "boot_frac_zero": float(np.mean(boot_lrts <= 1e-9)), "boot_lrt_q95": float(np.percentile(boot_lrts, 95)),
        "cv_valid_folds": int(cv["valid_folds"]),
        "cv_m2": float(cv["m2"]), "cv_1d": float(cv["1d"]), "cv_sum": float(cv["sum"]),
        "cv_dlpd_sum_vs_1d": float(cv["sum"] - cv["1d"]), "cv_dlpd_sum_vs_m2": float(cv["sum"] - cv["m2"]),
        "sg_elig": bool(sg_elig), "sg_lrt": float(sg_lrt), "sg_sig2d": float(sg_sig2d),
        "gap1d_lrt": float(g1_lrt), "gap1d_sig2d": float(g1_sig2d),
        "gap4d_lrt": float(g4_lrt), "gap4d_sig2d": float(g4_sig2d),
        "w_valid": bool(w_res["w_valid"]), "w_lrt": float(w_res["w_lrt"]), "w_sigma2d": float(w_res["w_sigma2d"]),
        "chol_max_err": float(chol_err),
    }
    return rec, prof_62, boot_lrts, sens_boots


if __name__ == "__main__":
    t0 = time.time()
    raw_lock = open(LOCK_PATH, "rb").read()
    actual_lsha = hashlib.sha256(raw_lock).hexdigest()
    actual_esha = hashlib.sha256(open(os.path.join(P3V3, "p3v3_engine.py"), "rb").read()).hexdigest()
    assert actual_lsha == EXPECTED_LOCK_SHA, f"LOCK SHA MISMATCH: {actual_lsha}"
    assert actual_esha == EXPECTED_ENG_SHA, f"ENGINE SHA MISMATCH: {actual_esha}"
    lock = json.loads(raw_lock.decode("utf-8"))
    print(f"VERIFIED LOCK SHA-256 = {actual_lsha}\nVERIFIED ENGINE SHA-256 = {actual_esha}", flush=True)

    meta = pd.read_parquet(os.path.join(P3V3, "02b_p3v3_blind_metadata_with_indep_ir.parquet")).copy()
    meta["source_id"] = meta["source_id"].astype(int)
    meta_idx = meta.set_index("source_id")
    trans = pd.read_parquet(os.path.join(P3V3, "04_p3v3_merged_transits.parquet")).copy()
    trans["source_id"] = trans["source_id"].astype(int)

    star_data = {}
    for sid, grp in trans.groupby("source_id"):
        grp = grp.sort_values("t_days_2010")
        if len(grp) < 25: continue
        star_data[int(sid)] = {
            "transit_id": grp["transit_id"].to_numpy(np.int64),
            "hw_gate": grp["hw_gate"].to_numpy(int),
            "hw_g_class": grp["hw_g_class"].to_numpy(int),
            "blended_frac": grp["blended_frac"].to_numpy(float),
            "multipeak_frac": grp["multipeak_frac"].to_numpy(float),
            "nu_eff_used": grp["nu_eff_used"].to_numpy(float),
            "sig_formal": grp["sig_formal"].to_numpy(float),
            **{c: grp[c].to_numpy(float) for c in ["t_days_2010", "t_yr_2017_5", "psi_rad", "pf", "y", "sig", "g_ep", "bprp_ep", "colour_factor_al"]},
        }

    target_sids = [int(s) for s in lock["cohorts"]["all_200_target_sids"] if int(s) in star_data]
    dropped = [int(s) for s in lock["cohorts"]["all_200_target_sids"] if int(s) not in star_data]
    lg_set = set(int(s) for s in lock["cohorts"]["subpools"]["FRESH_LARGE_MIRA"])
    print(f"Stars >= 25 matched transits: {len(target_sids)}/{len(lock['cohorts']['all_200_target_sids'])} (dropped={len(dropped)})", flush=True)

    # 1. Double-run determinism self-test (3 stars, B=20!)
    print("\n=== 1. DOUBLE-RUN DETERMINISM SELF-TEST (3 stars, B=20, matched optimizer) ===", flush=True)
    max_dr, max_dc, max_db, max_ch = 0.0, 0.0, 0.0, 0.0
    for sid in target_sids[:3]:
        t_in = (sid, star_data[sid], meta_idx.loc[sid].to_dict(), 20, False)
        r1, p1, b1, _ = analyze_single_star(t_in)
        r2, p2, b2, _ = analyze_single_star(t_in)
        max_dr = max(max_dr, abs(r1["ll_sum_bv"] - r2["ll_sum_bv"]), float(np.max(np.abs(p1 - p2))))
        max_dc = max(max_dc, abs(r1["cv_sum"] - r2["cv_sum"]), abs(r1["cv_1d"] - r2["cv_1d"]))
        max_db = max(max_db, float(np.max(np.abs(b1 - b2))))
        max_ch = max(max_ch, r1["chol_max_err"], r2["chol_max_err"])
    print(f"  max|dREML|={max_dr:.3e} | max|dCV|={max_dc:.3e} | max|dBoot|={max_db:.3e} | max|L@L.T-S|={max_ch:.3e}", flush=True)
    assert max_dr < 1e-11 and max_dc < 1e-11 and max_db < 1e-11 and max_ch < 1e-8, "DETERMINISM FAILED!"

    # 2. Parallel execution across ALL 200 stars (B=100 matched-optimizer Cholesky bootstrap!)
    print(f"\n=== 2. RUNNING LOCKED P3-V3 BIVARIATE REML + 62pt PROFILE + VISIT-CV + B=100 BOOTSTRAP ({len(target_sids)} stars, 12 workers) ===", flush=True)
    tasks = [(sid, star_data[sid], meta_idx.loc[sid].to_dict(), 100, sid in lg_set) for sid in target_sids]
    recs, prof_map, boot_map, sens_map = [], {}, {}, {}
    done = 0
    with ProcessPoolExecutor(max_workers=12) as ex:
        for f in as_completed([ex.submit(analyze_single_star, tk) for tk in tasks]):
            rec, prof, boots, sb = f.result()
            sid = rec["source_id"]
            recs.append(rec); prof_map[sid] = prof; boot_map[sid] = boots
            if sb: sens_map[sid] = sb
            done += 1
            if done % 25 == 0 or done == len(tasks):
                print(f"  completed {done:3d}/{len(tasks)} ({time.time()-t0:.1f}s)", flush=True)

    df = pd.DataFrame(recs).sort_values("source_id").reset_index(drop=True)
    df["log10_thetaR"] = np.log10(df["theta_R_2mass"])
    df["log10_thetaR_midir"] = np.log10(df["theta_R_midir_indep"])
    df["log10_thetaR_vb99"] = np.log10(df["theta_R_vb99_proxy"])
    df["log10_R_PL"] = np.log10(df["R_au_PL"])
    df["log10_plx_PL"] = np.log10(df["plx_PL"])
    df["log10_ntr"] = np.log10(df["n_tr"])

    df.to_parquet(os.path.join(P3V3, "05_per_star_p3v3.parquet"), index=False)
    sids_ord = df["source_id"].to_numpy(int)
    np.savez_compressed(os.path.join(P3V3, "05_profiles_62pt.npz"), source_ids=sids_ord, A2_grid=eng.PROF_GRID_A2_62, prof_reml=np.vstack([prof_map[int(s)] for s in sids_ord]))
    np.savez_compressed(os.path.join(P3V3, "05_boot_lrts_200x100.npz"), source_ids=sids_ord, boot_lrts=np.vstack([boot_map[int(s)] for s in sids_ord]))
    print(f"Saved per-star table, 62-pt profiles, and ({len(sids_ord)}x100) bootstrap matrix in {time.time()-t0:.1f}s!", flush=True)

    # 3. Subpool Summary (Exact 20,000 MC Draws Matching Lock!)
    print("\n=== 3. SUBPOOL SUMMARY (EXACT 20,000 MC EMPIRICAL BOOTSTRAP + WHOLE-VISIT CV) ===", flush=True)
    sub_stats = {}
    for sp in ["FRESH_BRIGHT_CEPH", "FRESH_BRIGHT_SRV", "FRESH_SMALL_MIRA", "FRESH_MED_MIRA", "FRESH_LARGE_MIRA"]:
        sub = df[df["subpool"] == sp].reset_index(drop=True)
        obs_l = sub["lrt_sum_vs_1d"].to_numpy(float)
        bmat = np.vstack([boot_map[int(s)] for s in sub["source_id"]])
        emp = eng.empirical_combined_bootstrap(obs_l, bmat, n_mc=20000, seed=20261208)
        cv_arr = sub["cv_dlpd_sum_vs_1d"].dropna().to_numpy(float)
        cv_hl, cv_ci = hl_bootstrap_ci(cv_arr, n_bs=5000, seed=20261208)
        p_cv = float(stats.wilcoxon(cv_arr).pvalue) if len(cv_arr) >= 5 else 1.0
        n_p05 = int(np.sum(sub["p_boot"] <= 0.05 + 1e-9))
        n_p01 = int(np.sum(sub["p_boot"] < 0.01))
        st = {
            "N": int(len(sub)), "cf_dropped": int(sub["cf_dropped"].sum()),
            "cv_5of5": int((sub["cv_valid_folds"] == 5).sum()),
            "med_G": round(float(sub["med_G_ep"].median()), 3), "med_bprp": round(float(sub["med_bprp_ep"].median()), 3),
            "frac_hw_gated_med": round(float(sub["frac_hw_gated"].median()), 3),
            "med_thR_2m": round(float(sub["theta_R_2mass"].median()), 3),
            "med_thR_ir": round(float(sub["theta_R_midir_indep"].median()), 3),
            "med_sfov": round(float(sub["sfov_sum"].median()), 4), "med_svcom": round(float(sub["svcom_sum"].median()), 4),
            "med_jit": round(float(sub["jit_sum"].median()), 4), "med_A1": round(float(sub["A1_al"].median()), 4),
            "med_sig2d": round(float(sub["sigma_2d_sky"].median()), 4),
            "med_sig2d_over_th2m": round(float(sub["sigma_2d_over_th2m"].median()), 4),
            "med_sig2d_over_thir": round(float(sub["sigma_2d_over_thir"].median()), 4),
            "frac_A2_eq_0": round(float(sub["A2_eq_0"].mean()), 3),
            "boot_frac_zero": round(float(sub["boot_frac_zero"].mean()), 3),
            "n_boot_p_le_0p05": n_p05, "frac_boot_p_le_0p05": round(n_p05 / len(sub), 4),
            "binom_p_gt_0p05": float(stats.binomtest(n_p05, len(sub), 0.05, alternative="greater").pvalue),
            "n_boot_p_lt_0p01": n_p01,
            "n_accel_lt_0p01": int(sub["flag_accel_lt_0p01"].sum()),
            "cv_med": round(float(np.median(cv_arr)), 4), "cv_hl": cv_hl, "cv_hl_ci95": cv_ci, "cv_wx_p": p_cv,
            "empirical_bootstrap": emp,
        }
        sub_stats[sp] = st
        print(f"  [{sp:18s}] N={st['N']:2d} (cv5={st['cv_5of5']}, hwG={st['frac_hw_gated_med']:.2f}) | thIR={st['med_thR_ir']:.2f} | sfov={st['med_sfov']:.3f} svcom={st['med_svcom']:.3f} jit={st['med_jit']:.3f} sig2D={st['med_sig2d']:.4f} (/{st['med_sig2d_over_thir']:.3f}) | f0={100*st['frac_A2_eq_0']:.0f}%({100*st['boot_frac_zero']:.0f}%) | p<=.05={n_p05:2d}/{st['N']:2d} | emp_Z={emp['emp_Z']:+5.2f} (p_z={emp['emp_p_stouffer_z']:.5f}) | CV_HL={cv_hl:+.3f} (CI {cv_ci})", flush=True)

    # 4. GATE G1: FRESH_LARGE_MIRA (N=65) + LOSO + Accel Filter + Sensitivities!
    print("\n=== 4. GATE G1 (FRESH_LARGE_MIRA): LOSO, ACCEL FILTER, SINGLE-GATE, VISIT-GAP, P-ALIAS, W-OP ===", flush=True)
    df_lg = df[df["subpool"] == "FRESH_LARGE_MIRA"].reset_index(drop=True)
    obs_lg = df_lg["lrt_sum_vs_1d"].to_numpy(float)
    bmat_lg = np.vstack([boot_map[int(s)] for s in df_lg["source_id"]])
    # Leave-one-star-out (LOSO)
    loso_ps = []
    for i in range(len(df_lg)):
        mk = np.arange(len(df_lg)) != i
        el = eng.empirical_combined_bootstrap(obs_lg[mk], bmat_lg[mk], n_mc=20000, seed=20261208)
        loso_ps.append(el["emp_p_stouffer_z"])
    loso_max_p = float(max(loso_ps))
    # Accel-filtered (p_8p_accel >= 0.01 under M3_1D_BV)
    lg_na = df_lg[~df_lg["flag_accel_lt_0p01"]].reset_index(drop=True)
    emp_lg_na = eng.empirical_combined_bootstrap(lg_na["lrt_sum_vs_1d"].to_numpy(float), np.vstack([boot_map[int(s)] for s in lg_na["source_id"]]), n_mc=20000, seed=20261208)
    cv_na_hl, cv_na_ci = hl_bootstrap_ci(lg_na["cv_dlpd_sum_vs_1d"].dropna().to_numpy(float), n_bs=5000)
    # Period-aliasing sensitivity |P - 365| >= 40 d
    lg_np = df_lg[np.abs(df_lg["period_d"] - 365.0) >= 40.0].reset_index(drop=True)
    emp_lg_np = eng.empirical_combined_bootstrap(lg_np["lrt_sum_vs_1d"].to_numpy(float), np.vstack([boot_map[int(s)] for s in lg_np["source_id"]]), n_mc=20000, seed=20261208)
    cv_np_hl, cv_np_ci = hl_bootstrap_ci(lg_np["cv_dlpd_sum_vs_1d"].dropna().to_numpy(float), n_bs=5000)
    # Mandatory within-star single-hardware-gate refit (G2b)
    lg_sg = df_lg[df_lg["sg_elig"]].reset_index(drop=True)
    emp_sg = eng.empirical_combined_bootstrap(lg_sg["sg_lrt"].to_numpy(float), np.vstack([sens_map[int(s)]["single_gate"] for s in lg_sg["source_id"]]), n_mc=20000, seed=20261208) if len(lg_sg) >= 5 else None
    sg_med_sig = float(lg_sg["sg_sig2d"].median()) if len(lg_sg) else float("nan")
    # Visit-gap {1.0, 4.0} d
    emp_g1 = eng.empirical_combined_bootstrap(df_lg["gap1d_lrt"].to_numpy(float), np.vstack([sens_map[int(s)]["gap1d"] for s in df_lg["source_id"]]), n_mc=20000, seed=20261208)
    emp_g4 = eng.empirical_combined_bootstrap(df_lg["gap4d_lrt"].to_numpy(float), np.vstack([sens_map[int(s)]["gap4d"] for s in df_lg["source_id"]]), n_mc=20000, seed=20261208)
    # Exact W-operator visit-averaged cross-check
    lg_w = df_lg[df_lg["w_valid"]]
    w_med_sig = float(lg_w["w_sigma2d"].median()) if len(lg_w) else float("nan")
    w_ratio = w_med_sig / max(float(df_lg["sigma_2d_sky"].median()), 1e-6) if np.isfinite(w_med_sig) else float("nan")

    print(f"  LOSO max emp_p_z (65 drops) : {loso_max_p:.5f}", flush=True)
    print(f"  Accel >= 0.01 (N={len(lg_na):2d})       : emp_Z={emp_lg_na['emp_Z']:+.2f} (p={emp_lg_na['emp_p_stouffer_z']:.5f}) | CV_HL={cv_na_hl:+.3f} (CI {cv_na_ci})", flush=True)
    print(f"  |P-365| >= 40d (N={len(lg_np):2d})      : emp_Z={emp_lg_np['emp_Z']:+.2f} (p={emp_lg_np['emp_p_stouffer_z']:.5f}) | CV_HL={cv_np_hl:+.3f} (CI {cv_np_ci})", flush=True)
    if emp_sg: print(f"  Single-HW-Gate (N={len(lg_sg):2d})      : emp_Z={emp_sg['emp_Z']:+.2f} (p={emp_sg['emp_p_stouffer_z']:.5f}) | med_sig2D={sg_med_sig:.4f} mas", flush=True)
    print(f"  Visit-Gap 1.0 d             : emp_Z={emp_g1['emp_Z']:+.2f} (p={emp_g1['emp_p_stouffer_z']:.5f}) | med_sig2D={df_lg['gap1d_sig2d'].median():.4f}", flush=True)
    print(f"  Visit-Gap 4.0 d             : emp_Z={emp_g4['emp_Z']:+.2f} (p={emp_g4['emp_p_stouffer_z']:.5f}) | med_sig2D={df_lg['gap4d_sig2d'].median():.4f}", flush=True)
    print(f"  Exact W-Operator (N={len(lg_w):2d})    : med_w_sig2D={w_med_sig:.4f} vs primary={df_lg['sigma_2d_sky'].median():.4f} (ratio={w_ratio:.3f}) | med_w_LRT={lg_w['w_lrt'].median():.3f}", flush=True)

    # 5. GATE G2: Separate Compact Controls + Single-Gate + Dose-Response (LARGE > MED > SMALL)!
    print("\n=== 5. GATE G2: CONTROLS, DOSE-RESPONSE (LARGE > MED > SMALL) & OVERLAPPING BP-RP ===", flush=True)
    df_miras = df[df["subpool"].str.contains("MIRA")].copy().reset_index(drop=True)
    ord_map = {"FRESH_SMALL_MIRA": 0, "FRESH_MED_MIRA": 1, "FRESH_LARGE_MIRA": 2}
    df_miras["tier"] = df_miras["subpool"].map(ord_map)
    r_dose, p_dose = stats.spearmanr(df_miras["tier"], df_miras["sigma_2d_sky"])
    df_md = df[df["subpool"] == "FRESH_MED_MIRA"]; df_sm = df[df["subpool"] == "FRESH_SMALL_MIRA"]
    p_lg_vs_md = float(stats.mannwhitneyu(df_lg["sigma_2d_sky"], df_md["sigma_2d_sky"], alternative="greater").pvalue)
    p_lg_vs_sm = float(stats.mannwhitneyu(df_lg["sigma_2d_sky"], df_sm["sigma_2d_sky"], alternative="greater").pvalue)
    # Overlapping BP-RP in [4.5, 5.8] sensitivity
    m_ov = df_miras[df_miras["med_bprp_ep"].between(4.5, 5.8)]
    r_ov, p_ov = stats.spearmanr(m_ov["theta_R_midir_indep"], m_ov["sigma_2d_sky"])
    print(f"  Dose-Response (LARGE>MED>SMALL): sig2D med {df_lg['sigma_2d_sky'].median():.4f} > {df_md['sigma_2d_sky'].median():.4f} > {df_sm['sigma_2d_sky'].median():.4f} | Spearman={r_dose:+.3f} (p={p_dose:.2e}) | MW(LARGE>MED) p={p_lg_vs_md:.4f} | MW(LARGE>SMALL) p={p_lg_vs_sm:.2e}", flush=True)
    print(f"  BP-RP overlap [4.5, 5.8] (N={len(m_ov)} Miras): Spearman(thIR, sig2D) = {r_ov:+.3f} (p={p_ov:.2e})", flush=True)

    # 6. GATE G3: Co-Primary Independent Mid-IR & 2MASS Bracketed Hierarchical Profile-REML + Bootstrap Delta-Rho!
    print("\n=== 6. GATE G3: CO-PRIMARY BRACKETED HIERARCHICAL PROFILE-REML & BOOTSTRAP COMPONENT SPECIFICITY ===", flush=True)
    ctrl_prim = ["log_sig_al_pred", "frac_hw_gated", "col_span_95_5", "G_span_95_5", "logP", "log10_ntr"]
    ctrl_full = ["med_G_ep", "frac_hw_gated", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "logP", "log10_ntr"]
    def get_pm(sub): return np.vstack([prof_map[int(s)] for s in sub["source_id"]])

    m_na = df_miras[~df_miras["flag_accel_lt_0p01"]].reset_index(drop=True)
    hier = {
        "G3_H1_midIR_prim_140": eng.fit_hier_profile_bracketed(df_miras, get_pm(df_miras), ["log10_thetaR_midir"] + ctrl_prim),
        "G3_H1_midIR_excl_accel": eng.fit_hier_profile_bracketed(m_na, get_pm(m_na), ["log10_thetaR_midir"] + ctrl_prim),
        "G3_H1_2mass_prim_140": eng.fit_hier_profile_bracketed(df_miras, get_pm(df_miras), ["log10_thetaR"] + ctrl_prim),
        "G3_H1_2mass_excl_accel": eng.fit_hier_profile_bracketed(m_na, get_pm(m_na), ["log10_thetaR"] + ctrl_prim),
        "G3_H1_vb99_sens_140": eng.fit_hier_profile_bracketed(df_miras, get_pm(df_miras), ["log10_thetaR_vb99"] + ctrl_prim),
        "G3_H1_midIR_collinear_G_bprp_sens": eng.fit_hier_profile_bracketed(df_miras, get_pm(df_miras), ["log10_thetaR_midir"] + ctrl_full),
        "G3_H2_secondary_R_vs_plx_140": eng.fit_hier_profile_bracketed(df_miras, get_pm(df_miras), ["log10_R_PL", "log10_plx_PL", "log_sig_al_pred", "frac_hw_gated", "col_span_95_5", "G_span_95_5", "log10_ntr"]),
    }
    for k, v in hier.items():
        kc = [c for c in v["coefficients"] if "thetaR" in c or c == "log10_R_PL"][0]
        c = v["coefficients"][kc]
        ex_str = f" | b_d={v['coefficients']['log10_plx_PL']['estimate']:+.3f} (p={v['coefficients']['log10_plx_PL']['p']:.2e})" if "log10_plx_PL" in v["coefficients"] else ""
        print(f"  [{k:34s}] N={v['N']:3d} tau={v['tau_dex']:.3f} | {kc}={c['estimate']:+.3f} (CI {c['ci95']} brack={c['bracketed']}, p={c['p']:.3e}){ex_str}", flush=True)

    # 5,000 star-level bootstrap Delta-Rho component specificity (against jit_sum, sfov_sum, A1_al!)
    comp_boot = {}
    for comp_col in ["jit_sum", "sfov_sum", "A1_al", "svcom_sum"]:
        cb = bootstrap_delta_partial_rho(df_miras, "sigma_2d_sky", comp_col, "log10_thetaR_midir", ctrl_prim, n_bs=5000, seed=20261208)
        comp_boot[comp_col] = cb
        print(f"  [Boot Delta-Rho vs {comp_col:9s}] rho_2D={cb['rho_sig2d']:+.3f} (p={cb['p_sig2d']:.2e}) vs rho_comp={cb['rho_comp']:+.3f} (p={cb['p_comp']:.2e}) | delta={cb['delta_rho']:+.3f} (95%CI {cb['ci95_delta_rho']}, >0: {cb['ci95_lo_gt_0']})", flush=True)

    # 7. VERBATIM EVALUATION OF LOCKED 3-OUTCOME DECISION TABLE!
    st_lg = sub_stats["FRESH_LARGE_MIRA"]; st_cp = sub_stats["FRESH_BRIGHT_CEPH"]; st_sr = sub_stats["FRESH_BRIGHT_SRV"]
    g1_pass = bool(
        (st_lg["empirical_bootstrap"]["emp_p_stouffer_z"] < 0.001) and
        (loso_max_p < 0.005) and
        (st_lg["cv_hl_ci95"][0] > 0.0) and
        (emp_lg_na["emp_p_stouffer_z"] < 0.005) and
        (cv_na_hl > 0.0)
    )
    plaus_ok = bool(0.03 <= st_lg["med_sig2d_over_thir"] <= 0.25)

    g2_ctrl_ok = bool(
        (st_cp["empirical_bootstrap"]["emp_p_stouffer_z"] >= 0.01) and (st_cp["cv_hl"] <= 0.0) and (st_cp["frac_boot_p_le_0p05"] <= 0.15) and
        (st_sr["empirical_bootstrap"]["emp_p_stouffer_z"] >= 0.01) and (st_sr["cv_hl"] <= 0.0)
    )
    g2_sg_underpow = bool(len(lg_sg) < 20)
    g2_sg_ok = bool((not g2_sg_underpow) and (emp_sg["emp_p_stouffer_z"] < 0.01) and (sg_med_sig > 0.10))
    g2_dose_ok = bool((r_dose > 0) and (p_dose < 0.001) and (p_lg_vs_md < 0.05))
    g2_pass = bool(g2_ctrl_ok and g2_sg_ok and g2_dose_ok)

    h_ir = hier["G3_H1_midIR_prim_140"]["coefficients"]["log10_thetaR_midir"]
    h_ir_na = hier["G3_H1_midIR_excl_accel"]["coefficients"]["log10_thetaR_midir"]
    h_2m = hier["G3_H1_2mass_prim_140"]["coefficients"]["log10_thetaR"]
    h_2m_na = hier["G3_H1_2mass_excl_accel"]["coefficients"]["log10_thetaR"]
    g3_h1_ok = bool(
        (h_ir["estimate"] > 0 and h_ir["p"] < 0.001 and h_ir["bracketed"] and (h_ir["ci95"][0] or -1) > 0) and
        (h_2m["estimate"] > 0 and h_2m["p"] < 0.001 and h_2m["bracketed"] and (h_2m["ci95"][0] or -1) > 0) and
        (h_ir_na["estimate"] > 0 and h_ir_na["p"] < 0.01) and (h_2m_na["estimate"] > 0 and h_2m_na["p"] < 0.01)
    )
    g3_comp_ok = bool(comp_boot["jit_sum"]["ci95_lo_gt_0"] and comp_boot["sfov_sum"]["ci95_lo_gt_0"] and comp_boot["A1_al"]["ci95_lo_gt_0"])
    g3_pass = bool(g3_h1_ok and g3_comp_ok)

    sens_agree = bool(
        (emp_g1["emp_p_stouffer_z"] < 0.01) and (emp_g4["emp_p_stouffer_z"] < 0.01) and
        (emp_lg_np["emp_p_stouffer_z"] < 0.01) and
        (np.isfinite(w_ratio) and 0.5 <= w_ratio <= 2.0)
    )

    if g1_pass and g2_pass and g3_pass and plaus_ok and sens_agree:
        verdict = "CONFIRMED_2D_SKY_EXCESS"
    elif ((st_lg["empirical_bootstrap"]["emp_p_stouffer_z"] >= 0.05) or (st_lg["cv_hl"] <= 0.0)) and ((h_ir["p"] >= 0.05) or (not h_ir["bracketed"])):
        verdict = "NO_DETECTED_2D_EXCESS"
    else:
        verdict = "INCONCLUSIVE_OR_CONFOUNDED"

    print("\n========================================================================", flush=True)
    print(f"LOCKED P3-V3 VERDICT (VERBATIM DECISION TABLE): {verdict}", flush=True)
    print(f"  G1_HIGH_SNR_2D_GEOM : {g1_pass} (emp_p_z={st_lg['empirical_bootstrap']['emp_p_stouffer_z']:.5f}, LOSO_max={loso_max_p:.5f}, CV_HL={st_lg['cv_hl']:+.3f} CI={st_lg['cv_hl_ci95']}, accel_p={emp_lg_na['emp_p_stouffer_z']:.5f} CV_na={cv_na_hl:+.3f}, plaus={plaus_ok})", flush=True)
    print(f"  G2_HW_GATE_AND_CTRL : {g2_pass} (ctrl_ok={g2_ctrl_ok}, single_gate_ok={g2_sg_ok} [N={len(lg_sg)}], dose_ok={g2_dose_ok})", flush=True)
    print(f"  G3_RADIUS_AND_SPEC  : {g3_pass} (h1_ok={g3_h1_ok}, comp_spec_ok={g3_comp_ok})", flush=True)
    print(f"  SENS_AGREE          : {sens_agree} (gap1_p={emp_g1['emp_p_stouffer_z']:.5f}, gap4_p={emp_g4['emp_p_stouffer_z']:.5f}, non1yr_p={emp_lg_np['emp_p_stouffer_z']:.5f}, W_ratio={w_ratio:.3f})", flush=True)
    print("========================================================================", flush=True)

    summary = {
        "protocol_id": lock["protocol_id"],
        "lock_sha256_verified": actual_lsha, "engine_sha256_verified": actual_esha,
        "strictly_classical": True,
        "runtime_env": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "pandas": pd.__version__},
        "determinism_self_test": {"max_dreml": max_dr, "max_dcv": max_dc, "max_dboot": max_db, "max_chol": max_ch, "passed": True},
        "n_stars_analyzed": int(len(df)), "dropped_lt25_sids": dropped,
        "subpool_stats": sub_stats,
        "g1_details": {
            "loso_max_emp_p_z": loso_max_p,
            "accel_ge_0p01": {"N": len(lg_na), "emp": emp_lg_na, "cv_hl": cv_na_hl, "cv_ci": cv_na_ci},
            "non_1yr_alias": {"N": len(lg_np), "emp": emp_lg_np, "cv_hl": cv_np_hl, "cv_ci": cv_np_ci},
            "visit_gap_1d": {"emp": emp_g1, "med_sig2d": round(float(df_lg["gap1d_sig2d"].median()), 4)},
            "visit_gap_4d": {"emp": emp_g4, "med_sig2d": round(float(df_lg["gap4d_sig2d"].median()), 4)},
            "exact_W_operator": {"N_valid": int(len(lg_w)), "med_w_sig2d": round(w_med_sig, 4), "ratio_vs_primary": round(w_ratio, 4), "med_w_lrt": round(float(lg_w["w_lrt"].median()), 4)},
            "plausibility_0p03_0p25": plaus_ok,
        },
        "g2_details": {
            "ctrl_separate_ok": g2_ctrl_ok,
            "single_hw_gate_refit": {"N_elig": int(len(lg_sg)), "underpowered_lt20": g2_sg_underpow, "emp": emp_sg, "med_sig2d": round(sg_med_sig, 4) if np.isfinite(sg_med_sig) else None, "ok": g2_sg_ok},
            "dose_response": {"spearman_rho": round(float(r_dose), 4), "spearman_p": float(p_dose), "mw_large_gt_med_p": p_lg_vs_md, "mw_large_gt_small_p": p_lg_vs_sm, "ok": g2_dose_ok},
            "bprp_overlap_4p5_5p8": {"N": int(len(m_ov)), "spearman_rho": round(float(r_ov), 4), "spearman_p": float(p_ov)},
        },
        "g3_hierarchical": hier,
        "g3_component_specificity_boot5k": comp_boot,
        "gates": {"G1_HIGH_SNR_2D_GEOM": g1_pass, "G2_HARDWARE_GATE_AND_CONTROL_SPECIFICITY": g2_pass, "G3_INDEPENDENT_RADIUS_SCALING_AND_SPECIFICITY": g3_pass, "plausibility_ok": plaus_ok, "sens_agree": sens_agree},
        "LOCKED_VERDICT": verdict,
    }
    out_j = os.path.join(P3V3, "05_locked_p3v3_results.json")
    open(out_j, "w", encoding="utf-8").write(json.dumps(summary, indent=2))
    print(f"\nSAVED {out_j} (total runtime {time.time()-t0:.1f}s)!", flush=True)
