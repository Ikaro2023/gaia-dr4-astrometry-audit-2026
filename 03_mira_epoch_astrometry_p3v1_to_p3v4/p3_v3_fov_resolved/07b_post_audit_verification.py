"""
07b_post_audit_verification.py
Executes ALL 6 post-audit diagnostic verification checks requested independently by
Claude Opus R2 and ChatGPT gpt-6.1-sol R2 on cached Study P3-v3 data.
ZERO modification to any locked file or locked output!
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import json, math, sys, time, warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
from scipy import stats, optimize
from scipy.special import logsumexp

warnings.filterwarnings("ignore")

P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
sys.path.insert(0, P3V3)
import p3v3_engine as eng

def hodges_lehmann_ci(arr, n_bs=5000, seed=20261208):
    a = np.asarray(arr, dtype=float); a = a[np.isfinite(a)]
    n = len(a)
    if n < 3: return float("nan"), [float("nan"), float("nan")]
    i_idx, j_idx = np.triu_indices(n)
    hl_obs = float(np.median(0.5 * (a[i_idx] + a[j_idx])))
    rng = np.random.default_rng(seed)
    bs = np.empty(n_bs, dtype=float)
    for b in range(n_bs):
        s = rng.choice(a, n, replace=True)
        bs[b] = float(np.median(0.5 * (s[i_idx] + s[j_idx])))
    return round(hl_obs, 4), [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]

def svd_residualize(Z, vec, rcond=1e-10):
    """Rank-aware SVD residualization (exact projection onto orthogonal complement of col(Z))."""
    U, s, _ = np.linalg.svd(Z, full_matrices=False)
    rank = int(np.sum(s > rcond * max(s[0], 1e-15)))
    Uk = U[:, :rank]
    return vec - Uk @ (Uk.T @ vec), rank, s

def rank_aware_boot_delta_rho(df_sub, y1_col, y2_col, x_col, ctrl_cols, n_bs=5000, seed=20261208):
    N = len(df_sub)
    arr_y1 = df_sub[y1_col].to_numpy(float)
    arr_y2 = df_sub[y2_col].to_numpy(float)
    arr_x = df_sub[x_col].to_numpy(float)
    arr_c = np.column_stack([df_sub[c].to_numpy(float) for c in ctrl_cols])

    def _calc(ix):
        rx = stats.rankdata(arr_x[ix])
        ry1 = stats.rankdata(arr_y1[ix]); ry2 = stats.rankdata(arr_y2[ix])
        Z = np.column_stack([np.ones(len(ix))] + [stats.rankdata(arr_c[ix, k]) for k in range(arr_c.shape[1])])
        ex, rk, sv = svd_residualize(Z, rx)
        e1, _, _ = svd_residualize(Z, ry1)
        e2, _, _ = svd_residualize(Z, ry2)
        nx = float(np.linalg.norm(ex))
        r1 = float(ex @ e1) / max(nx * float(np.linalg.norm(e1)), 1e-12)
        r2 = float(ex @ e2) / max(nx * float(np.linalg.norm(e2)), 1e-12)
        return r1, r2, rk, sv

    r1_obs, r2_obs, rk_obs, sv_obs = _calc(np.arange(N))
    rng = np.random.default_rng(seed)
    diffs = np.empty(n_bs, dtype=float)
    rank_loss_cnt = 0
    full_cols = 1 + len(ctrl_cols)
    for b in range(n_bs):
        ix = rng.integers(0, N, size=N)
        r1, r2, rk, _ = _calc(ix)
        if rk < full_cols: rank_loss_cnt += 1
        diffs[b] = r1 - r2
    lo, hi = float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))
    return {
        "obs_rank": rk_obs, "full_cols": full_cols,
        "obs_singular_values": [round(float(x), 4) for x in sv_obs],
        "boot_rank_loss_count": rank_loss_cnt, "boot_rank_loss_frac": round(rank_loss_cnt / n_bs, 4),
        "rho_sig2d": round(r1_obs, 4), "rho_comp": round(r2_obs, 4),
        "delta_rho": round(r1_obs - r2_obs, 4),
        "ci95_delta_rho": [round(lo, 4), round(hi, 4)], "ci95_lo_gt_0": bool(lo > 0.0),
    }

def rank_aware_partial_spearman_boot(df_sub, y_col, x_col, ctrl_cols, n_bs=5000, seed=20261208):
    N = len(df_sub)
    ay = df_sub[y_col].to_numpy(float); ax = df_sub[x_col].to_numpy(float)
    ac = np.column_stack([df_sub[c].to_numpy(float) for c in ctrl_cols])
    def _one(ix):
        rx = stats.rankdata(ax[ix]); ry = stats.rankdata(ay[ix])
        Z = np.column_stack([np.ones(len(ix))] + [stats.rankdata(ac[ix, k]) for k in range(ac.shape[1])])
        ex, rk, _ = svd_residualize(Z, rx); ey, _, _ = svd_residualize(Z, ry)
        return float(ex @ ey) / max(float(np.linalg.norm(ex)) * float(np.linalg.norm(ey)), 1e-12), rk
    r_obs, rk = _one(np.arange(N))
    dof = N - rk - 1
    t_s = r_obs * math.sqrt(max(dof, 1) / max(1.0 - r_obs * r_obs, 1e-12))
    p_obs = float(2.0 * stats.t.sf(abs(t_s), df=max(dof, 1)))
    rng = np.random.default_rng(seed)
    bs = np.empty(n_bs, dtype=float)
    for b in range(n_bs):
        ix = rng.integers(0, N, size=N)
        bs[b], _ = _one(ix)
    return {"N": N, "rank": rk, "rho": round(r_obs, 4), "p": p_obs, "ci95": [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]}

def fit_hier_stress(df_sub, prof_mat, x_cols, zero_floor=-3.6, n_grid=100, tau_floor=0.05):
    N = len(df_sub)
    X_raw = df_sub[x_cols].to_numpy(float)
    X = np.column_stack([np.ones(N), X_raw - X_raw.mean(axis=0)])
    p_dim = X.shape[1]
    ls_grid = np.log10(np.maximum(eng.PROF_GRID_A2_62 * math.sqrt(2.0), 1e-12))
    ls_grid[0] = zero_floor
    u_g = np.linspace(-4.5, 4.5, n_grid)
    log_w = -0.5 * u_g ** 2 - logsumexp(-0.5 * u_g ** 2)
    row_idx = np.arange(N)[:, None]
    G = len(ls_grid)

    def nll(th):
        mu = X @ th[:p_dim]
        tau = max(tau_floor, float(np.exp(th[p_dim])))
        pts = mu[:, None] + tau * u_g[None, :]
        # Exact vectorized piecewise-linear interpolation with boundary clamping (matches np.interp to 1e-15!)
        idx = np.searchsorted(ls_grid, pts, side="right") - 1
        idx = np.clip(idx, 0, G - 2)
        x0 = ls_grid[idx]; x1 = ls_grid[idx + 1]
        frac = np.clip((pts - x0) / (x1 - x0), 0.0, 1.0)
        y0 = prof_mat[row_idx, idx]; y1 = prof_mat[row_idx, idx + 1]
        vals = y0 + frac * (y1 - y0)
        return -float(np.sum(logsumexp(log_w[None, :] + vals, axis=1)))

    th0 = np.zeros(p_dim + 1); th0[0] = -1.0; th0[-1] = math.log(0.25)
    bnds = [(-8.0, 8.0)] * p_dim + [(math.log(tau_floor), math.log(2.5))]
    r0 = optimize.minimize(nll, th0, method="L-BFGS-B", bounds=bnds)
    ll_full = -r0.fun; th_hat = r0.x.copy()
    # Profile LRT + bracketed CI on first predictor (index 1)
    def prof_at(val):
        def nll_f(sub):
            th = np.insert(sub, 1, val)
            return nll(th)
        sub0 = np.delete(th_hat, 1); bf = [bnds[j] for j in range(len(bnds)) if j != 1]
        return -optimize.minimize(nll_f, sub0, method="L-BFGS-B", bounds=bf).fun
    ll_null = prof_at(0.0)
    lrt = max(0.0, 2.0 * (ll_full - ll_null))
    p_val = float(stats.chi2.sf(lrt, df=1))
    est = float(th_hat[1]); tgt = ll_full - 1.920729
    def fb(d):
        lo, hi = est, max(-8.0, min(8.0, est + 0.15 * d))
        while -8.0 < hi < 8.0 and prof_at(hi) > tgt:
            lo = hi; hi = max(-8.0, min(8.0, hi + (hi - est) * 0.8 + 0.15 * d))
        if prof_at(hi) > tgt: return None
        for _ in range(18):
            mid = 0.5 * (lo + hi)
            if prof_at(mid) > tgt: lo = mid
            else: hi = mid
        return 0.5 * (lo + hi)
    c_lo, c_hi = fb(-1.0), fb(+1.0)
    return {
        "zero_floor": zero_floor, "n_grid": n_grid, "tau_floor": tau_floor,
        "tau_dex": round(float(np.exp(th_hat[-1])), 4), "tau_hit_floor": bool(abs(np.exp(th_hat[-1]) - tau_floor) < 1e-3),
        "gamma": round(est, 4), "ci95": [round(c_lo, 4) if c_lo is not None else None, round(c_hi, 4) if c_hi is not None else None],
        "bracketed": bool(c_lo is not None and c_hi is not None), "lrt": round(lrt, 3), "p": p_val,
        "opt_success": bool(r0.success),
    }

def pure_single_gate_worker(task):
    """Single-hardware-gate refit with ZERO gate-proxy nuisance columns (no photometric fallback!)."""
    sid, gd, B_boot = task
    hw_g = gd["hw_gate"]
    vals, cnts = np.unique(hw_g, return_counts=True)
    dom_g = int(vals[int(np.argmax(cnts))])
    mk = (hw_g == dom_g)
    td = gd["t_days_2010"][mk]; ty = gd["t_yr_2017_5"][mk]; psi = gd["psi_rad"][mk]
    pf = gd["pf"][mk]; y = gd["y"][mk]; sig = gd["sig"][mk]
    g_ep = gd["g_ep"][mk]; bprp_ep = gd["bprp_ep"][mk]; cf_al = gd["colour_factor_al"][mk]
    fov_s = eng.decode_fov_sign_strict(gd["transit_id"][mk])
    # Pass actual single hw_gate array -> n_active_gates = 0 -> X_gt has 0 columns (ZERO gate proxies!)
    X_fix, X_sm, X_gt, _, n_ag = eng.build_design_8p_hw(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s, hw_gates=hw_g[mk])
    assert n_ag == 0 and X_gt.shape[1] == 0, f"Expected 0 gate cols, got {X_gt.shape[1]}"
    _, K_vfov, K_vcom = eng.build_visit_kernels(td, fov_s, gap_days=2.0)
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig ** 2) + eng.nuis_cov_matrix(X_sm, X_gt)
    _, p2 = eng.fit_m2_bv(y, X_fix, K_vfov, K_vcom, base_S)
    ll1, p1 = eng.fit_1d_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p2)
    ll2, ps = eng.fit_sum_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1, ll1)
    lrt = max(0.0, 2.0 * (ll2 - ll1))
    n = len(y)
    S1 = base_S + (p1[2] ** 2) * np.eye(n) + (p1[3] ** 2) * K_vfov + (p1[4] ** 2) * K_vcom
    if p1[0] > 0: S1 = S1 + (p1[0] ** 2) * eng.matern32_corr(dt, p1[1])
    L1 = np.linalg.cholesky(S1 + 1e-10 * np.eye(n))
    rng = np.random.default_rng(20261219 + (int(sid) % 1000000007))
    bl = np.empty(B_boot, dtype=float)
    for b in range(B_boot):
        ys = L1 @ rng.standard_normal(n)
        _, p2b = eng.fit_m2_bv(ys, X_fix, K_vfov, K_vcom, base_S)
        l1b, p1b = eng.fit_1d_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p2b)
        l2b, _ = eng.fit_sum_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1b, l1b)
        bl[b] = max(0.0, 2.0 * (l2b - l1b))
    return sid, lrt, math.sqrt(2.0) * ps[2], bl

if __name__ == "__main__":
    t0 = time.time()
    df = pd.read_parquet(os.path.join(P3V3, "05_per_star_p3v3.parquet"))
    prof_z = np.load(os.path.join(P3V3, "05_profiles_62pt.npz"))
    boot_z = np.load(os.path.join(P3V3, "05_boot_lrts_200x100.npz"))
    trans = pd.read_parquet(os.path.join(P3V3, "04_p3v3_merged_transits.parquet"))

    prof_map = {int(s): prof_z["prof_reml"][i] for i, s in enumerate(prof_z["source_ids"])}
    boot_map = {int(s): boot_z["boot_lrts"][i] for i, s in enumerate(boot_z["source_ids"])}

    out = {}

    # === CHECK 1: LOCK-LITERAL G2(3) OVERLAPPING-G MANN-WHITNEY & GATE-4 RECONCILIATION ===
    print("=== CHECK 1: LOCK-LITERAL G2(3) OVERLAPPING-G MANN-WHITNEY & GATE-4 VS G RECONCILIATION ===", flush=True)
    lg = df[df["subpool"] == "FRESH_LARGE_MIRA"].copy()
    md = df[df["subpool"] == "FRESH_MED_MIRA"].copy()

    # (1a) Pre-registered lock balance subset: med_G_ep >= 8.8
    lg_88 = lg[lg["med_G_ep"] >= 8.8]; md_88 = md[md["med_G_ep"] >= 8.8]
    u_88, p_88 = stats.mannwhitneyu(lg_88["sigma_2d_sky"], md_88["sigma_2d_sky"], alternative="greater")
    # (1b) Common observed med_G_ep support: [max(min(lg), min(md)), min(max(lg), max(md))]
    g_lo = max(float(lg["med_G_ep"].min()), float(md["med_G_ep"].min()))
    g_hi = min(float(lg["med_G_ep"].max()), float(md["med_G_ep"].max()))
    lg_com = lg[lg["med_G_ep"].between(g_lo, g_hi)]; md_com = md[md["med_G_ep"].between(g_lo, g_hi)]
    u_com, p_com = stats.mannwhitneyu(lg_com["sigma_2d_sky"], md_com["sigma_2d_sky"], alternative="greater")
    # (1c) Tight matched interquartile overlap [8.0, 9.5]
    lg_80 = lg[lg["med_G_ep"].between(8.0, 9.5)]; md_80 = md[md["med_G_ep"].between(8.0, 9.5)]
    u_80, p_80 = stats.mannwhitneyu(lg_80["sigma_2d_sky"], md_80["sigma_2d_sky"], alternative="greater")

    # Reconcile WHY 10 LARGE stars with med_G_ep >= 8.8 have dom_hw_gate == 4!
    lg88_tr = trans[trans["source_id"].isin(lg_88["source_id"])]
    gate_g_summary = trans.groupby("hw_gate")["g_ep"].agg(["count", "min", "median", "max"]).round(3).to_dict(orient="index")
    lg88_gate_g = lg88_tr.groupby("hw_gate")["g_ep"].agg(["count", "min", "median", "max"]).round(3).to_dict(orient="index")

    out["check1_g2_3_g_overlap"] = {
        "prereg_lock_medG_ge_8p8": {
            "N_large": int(len(lg_88)), "N_med": int(len(md_88)),
            "med_sig2d_large": round(float(lg_88["sigma_2d_sky"].median()), 4),
            "med_sig2d_med": round(float(md_88["sigma_2d_sky"].median()), 4),
            "mw_U": float(u_88), "mw_p_one_sided": float(p_88), "pass_lt_0p05": bool(p_88 < 0.05),
            "large_gate4_frac": round(float((lg_88["dom_hw_gate"] == 4).mean()), 3),
            "med_gate4_frac": round(float((md_88["dom_hw_gate"] == 4).mean()), 3),
            "large_med_G": round(float(lg_88["med_G_ep"].median()), 3), "med_med_G": round(float(md_88["med_G_ep"].median()), 3),
            "large_med_bprp": round(float(lg_88["med_bprp_ep"].median()), 3), "med_med_bprp": round(float(md_88["med_bprp_ep"].median()), 3),
            "large_p05_frac": f"{int((lg_88['p_boot']<=0.05).sum())}/{len(lg_88)}",
            "med_p05_frac": f"{int((md_88['p_boot']<=0.05).sum())}/{len(md_88)}",
        },
        "common_observed_G_support_post_audit": {
            "G_interval": [round(g_lo, 4), round(g_hi, 4)],
            "N_large": int(len(lg_com)), "N_med": int(len(md_com)),
            "med_sig2d_large": round(float(lg_com["sigma_2d_sky"].median()), 4),
            "med_sig2d_med": round(float(md_com["sigma_2d_sky"].median()), 4),
            "mw_U": float(u_com), "mw_p_one_sided": float(p_com), "pass_lt_0p05": bool(p_com < 0.05),
            "large_gate4_frac": round(float((lg_com["dom_hw_gate"] == 4).mean()), 3),
            "med_gate4_frac": round(float((md_com["dom_hw_gate"] == 4).mean()), 3),
            "large_med_G": round(float(lg_com["med_G_ep"].median()), 3), "med_med_G": round(float(md_com["med_G_ep"].median()), 3),
            "large_med_bprp": round(float(lg_com["med_bprp_ep"].median()), 3), "med_med_bprp": round(float(md_com["med_bprp_ep"].median()), 3),
        },
        "matched_G_8p0_to_9p5_post_audit": {
            "N_large": int(len(lg_80)), "N_med": int(len(md_80)),
            "med_sig2d_large": round(float(lg_80["sigma_2d_sky"].median()), 4),
            "med_sig2d_med": round(float(md_80["sigma_2d_sky"].median()), 4),
            "mw_p_one_sided": float(p_80),
        },
        "empirical_hw_gate_vs_g_ep_all_transits": gate_g_summary,
        "empirical_hw_gate_vs_g_ep_large_ge_8p8": lg88_gate_g,
    }
    print(f"  [med_G >= 8.8 (LOCK)] LARGE N={len(lg_88)} (med={lg_88['sigma_2d_sky'].median():.4f}, G4={int((lg_88['dom_hw_gate']==4).sum())}/{len(lg_88)}, bprp={lg_88['med_bprp_ep'].median():.2f}) vs MED N={len(md_88)} (med={md_88['sigma_2d_sky'].median():.4f}, G4={int((md_88['dom_hw_gate']==4).sum())}/{len(md_88)}, bprp={md_88['med_bprp_ep'].median():.2f}) -> MW p = {p_88:.5e} (PASS={p_88<0.05})", flush=True)
    print(f"  [Common G [{g_lo:.2f}, {g_hi:.2f}]] LARGE N={len(lg_com)} (med={lg_com['sigma_2d_sky'].median():.4f}) vs MED N={len(md_com)} (med={md_com['sigma_2d_sky'].median():.4f}) -> MW p = {p_com:.5e}", flush=True)
    print(f"  [Empirical hw_gate vs g_ep (all transits)]: {gate_g_summary}", flush=True)

    # === CHECK 2: COVARIATE RANK AUDIT & RANK-AWARE SVD BOOTSTRAP DELTA-RHO ===
    print("\n=== CHECK 2: FRAC_HW_GATED RANK AUDIT & RANK-AWARE SVD BOOTSTRAP DELTA-RHO ===", flush=True)
    mir = df[df["subpool"].str.contains("MIRA")].copy().reset_index(drop=True)
    ctrl_prim = ["log_sig_al_pred", "frac_hw_gated", "col_span_95_5", "G_span_95_5", "logP", "log10_ntr"]
    ctrl_nog = ["log_sig_al_pred", "col_span_95_5", "G_span_95_5", "logP", "log10_ntr"]
    fhw_vc = {round(float(k), 5): int(v) for k, v in mir["frac_hw_gated"].value_counts().items()}
    n_lt1 = int((mir["frac_hw_gated"] < 1.0).sum())
    svd_boot = {}
    svd_boot_nog = {}
    for cc in ["jit_sum", "sfov_sum", "A1_al", "svcom_sum"]:
        svd_boot[cc] = rank_aware_boot_delta_rho(mir, "sigma_2d_sky", cc, "log10_thetaR_midir", ctrl_prim, n_bs=5000, seed=20261208)
        svd_boot_nog[cc] = rank_aware_boot_delta_rho(mir, "sigma_2d_sky", cc, "log10_thetaR_midir", ctrl_nog, n_bs=5000, seed=20261208)
        print(f"  [SVD 6-ctrl vs {cc:9s}] rk={svd_boot[cc]['obs_rank']}/{svd_boot[cc]['full_cols']} loss={svd_boot[cc]['boot_rank_loss_count']}/5000 | delta={svd_boot[cc]['delta_rho']:+.4f} CI={svd_boot[cc]['ci95_delta_rho']} >0:{svd_boot[cc]['ci95_lo_gt_0']} || [5-ctrl no frac_hw_gated] delta={svd_boot_nog[cc]['delta_rho']:+.4f} CI={svd_boot_nog[cc]['ci95_delta_rho']} >0:{svd_boot_nog[cc]['ci95_lo_gt_0']}", flush=True)
    out["check2_rank_and_svd_component_specificity"] = {
        "frac_hw_gated_lt_1_count": n_lt1, "frac_hw_gated_value_counts": fhw_vc,
        "svd_6ctrl_locked": svd_boot, "svd_5ctrl_excl_frac_hw_gated": svd_boot_nog,
    }

    # === CHECK 3: G3 HIERARCHICAL PROFILE NUMERICAL STRESS-TEST ===
    print("\n=== CHECK 3: G3 HIERARCHICAL NUMERICAL STRESS-TEST (GRID, ZERO-FLOOR, TAU-FLOOR, PROFILE MAX VS OPT) ===", flush=True)
    pm_mir = np.vstack([prof_map[int(s)] for s in mir["source_id"]])
    # Check if any cached profile exceeds unrestricted ll_sum_bv beyond 1e-6!
    excess_prof = np.max(pm_mir, axis=1) - mir["ll_sum_bv"].to_numpy(float)
    n_prof_gt = int(np.sum(excess_prof > 1e-6))
    max_prof_ex = float(np.max(excess_prof))
    stress_mid = [
        fit_hier_stress(mir, pm_mir, ["log10_thetaR_midir"] + ctrl_prim, zero_floor=-3.6, n_grid=100, tau_floor=0.05),
        fit_hier_stress(mir, pm_mir, ["log10_thetaR_midir"] + ctrl_prim, zero_floor=-3.6, n_grid=300, tau_floor=0.005),
        fit_hier_stress(mir, pm_mir, ["log10_thetaR_midir"] + ctrl_prim, zero_floor=-4.2, n_grid=300, tau_floor=0.005),
        fit_hier_stress(mir, pm_mir, ["log10_thetaR_midir"] + ctrl_prim, zero_floor=-3.0, n_grid=300, tau_floor=0.005),
        fit_hier_stress(mir, pm_mir, ["log10_thetaR_midir"] + ctrl_nog,  zero_floor=-3.6, n_grid=300, tau_floor=0.005),
    ]
    stress_2m = [
        fit_hier_stress(mir, pm_mir, ["log10_thetaR"] + ctrl_prim, zero_floor=-3.6, n_grid=100, tau_floor=0.05),
        fit_hier_stress(mir, pm_mir, ["log10_thetaR"] + ctrl_prim, zero_floor=-3.6, n_grid=300, tau_floor=0.005),
        fit_hier_stress(mir, pm_mir, ["log10_thetaR"] + ctrl_prim, zero_floor=-4.2, n_grid=300, tau_floor=0.005),
        fit_hier_stress(mir, pm_mir, ["log10_thetaR"] + ctrl_prim, zero_floor=-3.0, n_grid=300, tau_floor=0.005),
    ]
    out["check3_g3_stress_test"] = {
        "cached_prof_exceeds_ll_sum_gt_1e_6_count": n_prof_gt, "max_prof_minus_ll_sum": round(max_prof_ex, 6),
        "midIR_stress": stress_mid, "twomass_stress": stress_2m,
    }
    print(f"  Profile max > ll_sum_bv + 1e-6: {n_prof_gt}/140 stars (max diff={max_prof_ex:.6f})", flush=True)
    for tag, arr in [("midIR", stress_mid), ("2MASS", stress_2m)]:
        for s in arr:
            print(f"  [{tag:5s} zf={s['zero_floor']:4.1f} ng={s['n_grid']:3d} tf={s['tau_floor']:.3f}] tau={s['tau_dex']:.4f}(fl={s['tau_hit_floor']}) | gamma={s['gamma']:+.4f} CI={s['ci95']} p={s['p']:.3e}", flush=True)

    # === CHECK 4: LONG-COHERENCE (ell2 >= 570 d) & STRICT ACCEL (p < 0.05) EXCLUSION ON LARGE_MIRA ===
    print("\n=== CHECK 4: EXCLUDING ell2 >= 570 d & STRICT p_8p_accel < 0.05 ON LARGE_MIRA ===", flush=True)
    mk_lt570 = (lg["ell2_sky_d"] < 570.0)
    lg_lt570 = lg[mk_lt570].reset_index(drop=True)
    lg_ge570 = lg[~mk_lt570].reset_index(drop=True)
    emp_lt570 = eng.empirical_combined_bootstrap(lg_lt570["lrt_sum_vs_1d"].to_numpy(float), np.vstack([boot_map[int(s)] for s in lg_lt570["source_id"]]), n_mc=20000, seed=20261208)
    cv_lt570_hl, cv_lt570_ci = hodges_lehmann_ci(lg_lt570["cv_dlpd_sum_vs_1d"].to_numpy(float))
    tot_cv_pos = float(lg["cv_dlpd_sum_vs_1d"].sum())
    ge570_cv_sum = float(lg_ge570["cv_dlpd_sum_vs_1d"].sum())
    frac_cv_ge570 = ge570_cv_sum / max(abs(tot_cv_pos), 1e-9)

    lg_acc05 = lg[lg["p_8p_accel"] >= 0.05].reset_index(drop=True)
    emp_acc05 = eng.empirical_combined_bootstrap(lg_acc05["lrt_sum_vs_1d"].to_numpy(float), np.vstack([boot_map[int(s)] for s in lg_acc05["source_id"]]), n_mc=20000, seed=20261208)
    cv_acc05_hl, cv_acc05_ci = hodges_lehmann_ci(lg_acc05["cv_dlpd_sum_vs_1d"].to_numpy(float))

    out["check4_ell2_and_strict_accel"] = {
        "n_ge_570d": int(len(lg_ge570)), "n_ge_570d_sig": int((lg_ge570["p_boot"] <= 0.05).sum()),
        "total_cv_sum_all65": round(tot_cv_pos, 3), "cv_sum_ge_570d": round(ge570_cv_sum, 3), "frac_total_cv_from_ge_570d": round(frac_cv_ge570, 4),
        "excl_ell2_ge_570d": {
            "N": int(len(lg_lt570)), "emp_Z": emp_lt570["emp_Z"], "emp_p_z": emp_lt570["emp_p_stouffer_z"],
            "cv_hl": cv_lt570_hl, "cv_ci95": cv_lt570_ci,
            "med_sig2d": round(float(lg_lt570["sigma_2d_sky"].median()), 4),
            "med_sig2d_over_thir": round(float(lg_lt570["sigma_2d_over_thir"].median()), 4),
        },
        "excl_accel_lt_0p05": {
            "N": int(len(lg_acc05)), "emp_Z": emp_acc05["emp_Z"], "emp_p_z": emp_acc05["emp_p_stouffer_z"],
            "cv_hl": cv_acc05_hl, "cv_ci95": cv_acc05_ci,
            "med_sig2d": round(float(lg_acc05["sigma_2d_sky"].median()), 4),
            "med_sig2d_over_thir": round(float(lg_acc05["sigma_2d_over_thir"].median()), 4),
        },
    }
    print(f"  ell2 >= 570d: {len(lg_ge570)}/65 stars ({int((lg_ge570['p_boot']<=0.05).sum())} sig), {100*frac_cv_ge570:.1f}% of sum(CV_dLPD)", flush=True)
    print(f"  Excl ell2 >= 570d (N={len(lg_lt570)}): emp_Z={emp_lt570['emp_Z']:+.2f} (p={emp_lt570['emp_p_stouffer_z']:.5f}), CV_HL={cv_lt570_hl:+.3f} {cv_lt570_ci}, med sig2D/thIR={lg_lt570['sigma_2d_over_thir'].median():.4f}", flush=True)
    print(f"  Excl accel < 0.05 (N={len(lg_acc05)}): emp_Z={emp_acc05['emp_Z']:+.2f} (p={emp_acc05['emp_p_stouffer_z']:.5f}), CV_HL={cv_acc05_hl:+.3f} {cv_acc05_ci}, med sig2D/thIR={lg_acc05['sigma_2d_over_thir'].median():.4f}", flush=True)

    # === CHECK 5: CONFOUNDER-ADJUSTED PARTIAL SPEARMAN INSIDE GATE-4 MIRAS (N=89) & LARGE_MIRA (N=65) ===
    print("\n=== CHECK 5: PARTIAL SPEARMAN(log_thIR, sig2D | bprp, col_span, med_G, logP) INSIDE GATE 4 & LARGE ===", flush=True)
    g4_mir = mir[mir["dom_hw_gate"] == 4].reset_index(drop=True)
    c5_ctrl = ["med_bprp_ep", "col_span_95_5", "med_G_ep", "logP"]
    ps_g4 = rank_aware_partial_spearman_boot(g4_mir, "sigma_2d_sky", "log10_thetaR_midir", c5_ctrl)
    ps_lg = rank_aware_partial_spearman_boot(lg.reset_index(drop=True), "sigma_2d_sky", "log10_thetaR_midir", c5_ctrl)
    ps_all140 = rank_aware_partial_spearman_boot(mir, "sigma_2d_sky", "log10_thetaR_midir", c5_ctrl)
    out["check5_confounder_adj_partial_spearman"] = {
        "within_gate4_miras_N89": ps_g4, "within_large_mira_N65": ps_lg, "all_140_miras": ps_all140,
    }
    print(f"  Within Gate-4 Miras (N={ps_g4['N']}): partial rho = {ps_g4['rho']:+.4f} (95% CI {ps_g4['ci95']}, p = {ps_g4['p']:.3e})", flush=True)
    print(f"  Within LARGE_MIRA   (N={ps_lg['N']}): partial rho = {ps_lg['rho']:+.4f} (95% CI {ps_lg['ci95']}, p = {ps_lg['p']:.3e})", flush=True)
    print(f"  All 140 Miras       (N={ps_all140['N']}): partial rho = {ps_all140['rho']:+.4f} (95% CI {ps_all140['ci95']}, p = {ps_all140['p']:.3e})", flush=True)

    # === CHECK 6: VISIT-GAP PARTITION CHANGE COUNT & PURE SINGLE-GATE REFIT (ZERO GATE-PROXY COLS!) ===
    print("\n=== CHECK 6: VISIT-GAP PARTITION CHANGES & PURE SINGLE-HW-GATE REFIT (ZERO GATE PROXIES!) ===", flush=True)
    star_data = {}
    for sid, grp in trans.groupby("source_id"):
        grp = grp.sort_values("t_days_2010")
        star_data[int(sid)] = {
            "transit_id": grp["transit_id"].to_numpy(np.int64), "hw_gate": grp["hw_gate"].to_numpy(int),
            **{c: grp[c].to_numpy(float) for c in ["t_days_2010", "t_yr_2017_5", "psi_rad", "pf", "y", "sig", "g_ep", "bprp_ep", "colour_factor_al"]},
        }
    chg_1v2, chg_4v2 = 0, 0
    for sid in lg["source_id"]:
        gd = star_data[int(sid)]
        fv = eng.decode_fov_sign_strict(gd["transit_id"])
        v1, _, _ = eng.build_visit_kernels(gd["t_days_2010"], fv, gap_days=1.0)
        v2, _, _ = eng.build_visit_kernels(gd["t_days_2010"], fv, gap_days=2.0)
        v4, _, _ = eng.build_visit_kernels(gd["t_days_2010"], fv, gap_days=4.0)
        if not np.array_equal(v1, v2): chg_1v2 += 1
        if not np.array_equal(v4, v2): chg_4v2 += 1

    sg_sids = [int(s) for s in lg.loc[lg["sg_elig"], "source_id"]]
    tasks = [(sid, star_data[sid], 50) for sid in sg_sids]
    sg_lrts, sg_sigs, sg_bmat = [], [], []
    with ProcessPoolExecutor(max_workers=12) as ex:
        for f in as_completed([ex.submit(pure_single_gate_worker, tk) for tk in tasks]):
            sid, lrt, s2d, bl = f.result()
            sg_lrts.append(lrt); sg_sigs.append(s2d); sg_bmat.append(bl)
    emp_pure_sg = eng.empirical_combined_bootstrap(np.array(sg_lrts), np.vstack(sg_bmat), n_mc=20000, seed=20261208)
    out["check6_visit_partitions_and_pure_single_gate"] = {
        "large_mira_visit_partition_changes_1d_vs_2d": f"{chg_1v2}/{len(lg)}",
        "large_mira_visit_partition_changes_4d_vs_2d": f"{chg_4v2}/{len(lg)}",
        "pure_single_hw_gate_zero_proxies": {
            "N_elig": len(sg_sids), "B_boot": 50, "emp_Z": emp_pure_sg["emp_Z"],
            "emp_p_stouffer_z": emp_pure_sg["emp_p_stouffer_z"],
            "med_sig2d": round(float(np.median(sg_sigs)), 4),
        },
    }
    print(f"  Visit partition changes (LARGE_MIRA): 1d vs 2d = {chg_1v2}/{len(lg)}, 4d vs 2d = {chg_4v2}/{len(lg)}", flush=True)
    print(f"  Pure Single-HW-Gate (ZERO gate-proxy columns, N={len(sg_sids)}, B=50): emp_Z={emp_pure_sg['emp_Z']:+.2f} (p={emp_pure_sg['emp_p_stouffer_z']:.5f}), med_sig2D={np.median(sg_sigs):.4f} mas", flush=True)

    out_p = os.path.join(P3V3, "07b_post_audit_verification.json")
    open(out_p, "w", encoding="utf-8").write(json.dumps(out, indent=2))
    print(f"\nSAVED {out_p} in {time.time()-t0:.1f}s!", flush=True)
