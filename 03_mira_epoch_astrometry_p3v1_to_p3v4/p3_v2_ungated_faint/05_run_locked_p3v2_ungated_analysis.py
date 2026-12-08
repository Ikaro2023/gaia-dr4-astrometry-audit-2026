"""
05_run_locked_p3v2_ungated_analysis.py
EXACT EXECUTION OF LOCKED P3-V2 UNGATED & 2MASS-UNSATURATED O-RICH MIRA PROTOCOL
(P3_V2_UNGATED_PREREG_LOCK.json, SHA-256 = 7ea2c016aff9c66b23c40bec5b1e478e955bea8ef0237559463a810a1576b589).
STRICTLY CLASSICAL — ZERO QUANTUM LABELING. ZERO POST-UNBLINDING GOAL-POST MOVING.

ALL P3-v1 AUDIT REPAIRS BUILT IN FROM LINE 1:
  1. Single-threaded deterministic float64 BLAS (OMP/MKL/OPENBLAS=1, MKL_CBWR=COMPATIBLE).
  2. Double-run determinism self-test (3 stars, B=20 exact np.linalg.cholesky bootstrap)
     asserting max|dREML| < 1e-11, max|dCV| < 1e-11, max|d_boot| < 1e-11, max|L@L.T-S| < 1e-8.
  3. Exact 7p REML (5p + 2p acceleration) + Gaussian-prior nuisance marginalization (0.5 mas).
  4. Nested models M2_full < M3_1D_AL < M3_SUM (ell in [20, 600] d, A in [0.003, 5.0] mas)
     + M3_2D_ONLY + exact 5-fold contiguous joint CV (exact V_* including mean uncertainty)
     + 4-day visit-block scan-angle permutation null (5 seeds) for ALL 155 stars
     + exact 61-pt REML profile curve over log10(A2) in [0.003, 3.0] mas.
  5. Exact np.linalg.cholesky(S_1d + 1e-10*I) parametric bootstrap (B=100) for ALL 155 stars;
     saves full (N x 100) boot_lrts matrix so cohort combined p-values (Stouffer z_mid, sum-LRT,
     sum-sqrt-LRT) are calibrated EMPIRICALLY via 20,000 Monte Carlo null combinations
     (ZERO N(0,1) boundary-mass approximation bias!).
  6. Exact multi-start analytic-gradient extended-tail (180 fine grid pts down to 1e-4 mas,
     tau >= 0.05 dex, NO EIV variance-substitution degeneracy) hierarchical profile-REML,
     STRICTLY asserting ll_full >= ll_null - 1e-6 on EVERY single coefficient!
  7. Full component-specificity comparison (sigma_2D_sky vs jit_sum vs jit_m2 vs A1_AL)
     and locked 3-outcome decision table evaluated verbatim!
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_CBWR"] = "COMPATIBLE"

import hashlib, json, math, platform, time, warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
import scipy
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize
from scipy import stats

warnings.filterwarnings("ignore")

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
LOCK_PATH = os.path.join(OUT, "P3_V2_UNGATED_PREREG_LOCK.json")
EXPECTED_LOCK_SHA = "7ea2c016aff9c66b23c40bec5b1e478e955bea8ef0237559463a810a1576b589"

NUIS_PRIOR_VAR = 0.25  # (0.5 mas)^2 per standardized nuisance column
PROF_GRID_LOG10_A2 = np.linspace(math.log10(0.003), math.log10(3.0), 61)
PROF_GRID_A2 = 10.0 ** PROF_GRID_LOG10_A2
GATE_THRS = (7.5, 8.8, 10.0, 11.0, 12.0)

# Extended fine grid for hierarchical profile-REML (180 pts down to 1e-4 mas)
Y_ORIG_SIG2D = PROF_GRID_LOG10_A2 + 0.5 * math.log10(2.0)
Y_FINE = np.linspace(-4.0, float(Y_ORIG_SIG2D[-1]), 180)
DY_FINE = float(Y_FINE[1] - Y_FINE[0])


def matern32_corr(dt, ell):
    r = (math.sqrt(3.0) / ell) * dt
    return (1.0 + r) * np.exp(-r)


def build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al, tr_mask=None):
    n = len(td)
    if tr_mask is None:
        tr_mask = np.ones(n, dtype=bool)
    s = np.sin(psi); c = np.cos(psi)
    X_fix = np.column_stack([s, c, pf, ty * s, ty * c, 0.5 * (ty ** 2) * s, 0.5 * (ty ** 2) * c])

    med_g = float(np.median(g_ep[tr_mask]))
    med_c = float(np.median(bprp_ep[tr_mask]))
    dG = g_ep - med_g
    dC = bprp_ep - med_c

    raw_cols = [
        dC * cf_al, dC, (dC ** 2) * cf_al,
        dG, dG ** 2,
        dG * s, dG * c, dC * s, dC * c,
    ]
    n_tr = int(np.sum(tr_mask))
    n_active_gates = 0
    for thr in GATE_THRS:
        ind_tr = (g_ep[tr_mask] < thr).astype(float)
        if 5 <= int(np.sum(ind_tr)) <= n_tr - 5:
            raw_cols.append((g_ep < thr).astype(float))
            n_active_gates += 1

    std_cols = []
    for col in raw_cols:
        mu = float(np.mean(col[tr_mask]))
        sd = float(np.std(col[tr_mask]))
        if sd > 1e-8:
            std_cols.append((col - mu) / sd)
    X_nuis = np.column_stack(std_cols) if std_cols else np.zeros((n, 0), dtype=float)
    return X_fix, X_nuis, n_active_gates


def reml_details(y, X_fix, S):
    n, p = X_fix.shape
    cS = None
    for jitter_add in (0.0, 1e-10, 1e-8):
        try:
            M = S if jitter_add == 0.0 else (S + jitter_add * np.eye(n))
            cS = cho_factor(M, lower=True, check_finite=False)
            break
        except np.linalg.LinAlgError:
            continue
    if cS is None:
        return None
    logdet_S = 2.0 * float(np.sum(np.log(np.diag(cS[0]))))
    Si_X = cho_solve(cS, X_fix, check_finite=False)
    Si_y = cho_solve(cS, y, check_finite=False)
    XtSiX = X_fix.T @ Si_X
    cX = None
    for jx in (0.0, 1e-12, 1e-10):
        try:
            Mx = XtSiX if jx == 0.0 else (XtSiX + jx * np.eye(p))
            cX = cho_factor(Mx, lower=True, check_finite=False)
            break
        except np.linalg.LinAlgError:
            continue
    if cX is None:
        return None
    logdet_X = 2.0 * float(np.sum(np.log(np.diag(cX[0]))))
    beta = cho_solve(cX, X_fix.T @ Si_y, check_finite=False)
    r = y - X_fix @ beta
    quad = float(r @ cho_solve(cS, r, check_finite=False))
    ll = -0.5 * (quad + logdet_S + logdet_X + (n - p) * math.log(2.0 * math.pi))
    return ll, beta, cS, cX, XtSiX


def reml_loglik(y, X_fix, dt, C_ang, base_S, a1, l1, a2, l2, jit):
    n = len(y)
    S = base_S + (jit * jit) * np.eye(n)
    if a1 > 0.0:
        S = S + (a1 * a1) * matern32_corr(dt, l1)
    if a2 > 0.0:
        S = S + (a2 * a2) * matern32_corr(dt, l2) * C_ang
    det = reml_details(y, X_fix, S)
    return -1e12 if det is None else det[0]


def fit_m2_white(y, X_fix, base_S):
    s_y = max(float(np.std(y)), 0.02)
    bnds = [(math.log(0.003), math.log(5.0))]
    best = (-1e18, math.log(s_y))
    for lj in np.linspace(math.log(0.005), math.log(max(s_y * 2.0, 0.2)), 8):
        v = reml_details(y, X_fix, base_S + math.exp(2.0 * lj) * np.eye(len(y)))
        if v is not None and v[0] > best[0]:
            best = (v[0], float(lj))
    res = minimize(lambda th: -(reml_details(y, X_fix, base_S + math.exp(2.0 * th[0]) * np.eye(len(y))) or (-1e12,))[0],
                   x0=[best[1]], method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-12, "gtol": 1e-8})
    return float(-res.fun), math.exp(float(res.x[0]))


def fit_gp_1comp(y, X_fix, dt, C_ang, base_S, mode="1d", ell_max=600.0, fast=False):
    s_y = max(float(np.std(y)), 0.02)
    n_la, n_ll, n_lj, n_starts = (3, 5, 2, 2) if fast else (4, 8, 3, 5)
    la_grid = np.linspace(math.log(0.008), math.log(max(s_y * 1.5, 0.3)), n_la)
    ll_grid = np.linspace(math.log(20.0), math.log(ell_max), n_ll)
    lj_grid = np.linspace(math.log(0.005), math.log(max(s_y, 0.15)), n_lj)
    cands = []
    for la in la_grid:
        a = math.exp(la)
        for ll in ll_grid:
            l = math.exp(ll)
            K_a = (a * a) * (matern32_corr(dt, l) if mode == "1d" else matern32_corr(dt, l) * C_ang)
            for lj in lj_grid:
                det = reml_details(y, X_fix, base_S + K_a + math.exp(2.0 * lj) * np.eye(len(y)))
                val = -1e12 if det is None else det[0]
                cands.append((val, [float(la), float(ll), float(lj)]))
    cands.sort(key=lambda x: x[0], reverse=True)
    bnds = [(math.log(0.003), math.log(5.0)), (math.log(20.0), math.log(ell_max)), (math.log(0.003), math.log(5.0))]
    def obj(th):
        a, l, j = math.exp(th[0]), math.exp(th[1]), math.exp(th[2])
        return -reml_loglik(y, X_fix, dt, C_ang, base_S, a, l, 0.0, 100.0, j) if mode == "1d" else -reml_loglik(y, X_fix, dt, C_ang, base_S, 0.0, 100.0, a, l, j)
    best_ll, best_p = -1e18, None
    for _, x0 in cands[:n_starts]:
        res = minimize(obj, x0=x0, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-11, "gtol": 1e-7, "maxiter": 100})
        if float(-res.fun) > best_ll:
            best_ll = float(-res.fun)
            best_p = [math.exp(float(v)) for v in res.x]
    return best_ll, best_p


def fit_m3_sum(y, X_fix, dt, C_ang, base_S, p1d, ll_1d, ell_max=600.0, fast=False):
    s_y = max(float(np.std(y)), 0.02)
    la2_grid = np.linspace(math.log(0.01), math.log(max(s_y * 1.5, 0.3)), 3 if fast else 4)
    ll2_grid = np.linspace(math.log(25.0), math.log(ell_max * 0.9), 4 if fast else 6)
    cands = [(ll_1d, [math.log(p1d[0]), math.log(p1d[1]), math.log(0.003), math.log(150.0), math.log(p1d[2])])]
    for la2 in la2_grid:
        a2 = math.exp(la2)
        for ll2 in ll2_grid:
            l2 = math.exp(ll2)
            K2 = (a2 * a2) * matern32_corr(dt, l2) * C_ang
            for sc in (0.15, 0.85):
                a1_0 = max(0.003, p1d[0] * sc)
                j_0 = max(0.003, p1d[2] * 0.6)
                K1 = (a1_0 * a1_0) * matern32_corr(dt, p1d[1])
                det = reml_details(y, X_fix, base_S + K1 + K2 + (j_0 * j_0) * np.eye(len(y)))
                val = -1e12 if det is None else det[0]
                cands.append((val, [math.log(a1_0), math.log(p1d[1]), float(la2), float(ll2), math.log(j_0)]))
    cands.sort(key=lambda x: x[0], reverse=True)
    bnds = [
        (math.log(0.003), math.log(5.0)), (math.log(20.0), math.log(ell_max)),
        (math.log(0.003), math.log(5.0)), (math.log(20.0), math.log(ell_max)),
        (math.log(0.003), math.log(5.0)),
    ]
    def obj(th):
        return -reml_loglik(y, X_fix, dt, C_ang, base_S, math.exp(th[0]), math.exp(th[1]), math.exp(th[2]), math.exp(th[3]), math.exp(th[4]))
    n_starts = 2 if fast else 5
    optima = [(ll_1d, [p1d[0], p1d[1], 0.003, 150.0, p1d[2]])]
    for _, x0 in cands[:n_starts]:
        res = minimize(obj, x0=x0, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-11, "gtol": 1e-7, "maxiter": 120})
        optima.append((float(-res.fun), [math.exp(float(v)) for v in res.x]))
    optima.sort(key=lambda x: x[0], reverse=True)
    best_ll, best_p = optima[0]
    multimodal = False
    for ll_o, p_o in optima[1:]:
        if (best_ll - ll_o) <= 1.0:
            ratio = max(best_p[2], p_o[2]) / max(min(best_p[2], p_o[2]), 1e-9)
            if ratio > 2.0:
                multimodal = True
                break
    return best_ll, best_p, multimodal


def compute_profile_a2_61pt(y, X_fix, dt, C_ang, base_S, p_sum, ell_max=600.0):
    bnds4 = [
        (math.log(0.003), math.log(5.0)), (math.log(20.0), math.log(ell_max)),
        (math.log(20.0), math.log(ell_max)), (math.log(0.003), math.log(5.0)),
    ]
    prof = np.full(len(PROF_GRID_A2), -1e12, dtype=float)
    i0 = int(np.argmin(np.abs(PROF_GRID_LOG10_A2 - math.log10(max(0.003, min(3.0, p_sum[2]))))))
    x_init = [math.log(p_sum[0]), math.log(p_sum[1]), math.log(p_sum[3]), math.log(p_sum[4])]
    def solve_at(idx, x_start):
        a2_fix = float(PROF_GRID_A2[idx])
        def obj4(th):
            return -reml_loglik(y, X_fix, dt, C_ang, base_S, math.exp(th[0]), math.exp(th[1]), a2_fix, math.exp(th[2]), math.exp(th[3]))
        res = minimize(obj4, x0=x_start, method="L-BFGS-B", bounds=bnds4, options={"ftol": 1e-10, "maxiter": 60})
        return float(-res.fun), list(res.x)
    v0, x0 = solve_at(i0, x_init)
    prof[i0] = v0
    xc = x0
    for idx in range(i0 + 1, len(PROF_GRID_A2)):
        v, xc = solve_at(idx, xc); prof[idx] = v
    xc = x0
    for idx in range(i0 - 1, -1, -1):
        v, xc = solve_at(idx, xc); prof[idx] = v
    return prof


def exact_joint_cv_block_lpd(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, n_folds=5, ell_max=600.0):
    n = len(y)
    fold_ids = np.floor(np.arange(n) * n_folds / n).astype(int)
    lpds = {"m2_full": 0.0, "m3_1d_al": 0.0, "m3_2d_only": 0.0, "m3_sum": 0.0}

    def eval_fold_pred(tr, te, X_fix, X_nuis, a1, l1, a2, l2, jit):
        n_te = int(np.sum(te))
        dt_all = np.abs(td[:, None] - td[None, :])
        C_all = np.cos(psi[:, None] - psi[None, :])
        K_all = NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T) if X_nuis.shape[1] > 0 else np.zeros((n, n))
        if a1 > 0.0:
            K_all = K_all + (a1 * a1) * matern32_corr(dt_all, l1)
        if a2 > 0.0:
            K_all = K_all + (a2 * a2) * matern32_corr(dt_all, l2) * C_all
        K_all[np.diag_indices(n)] += sig ** 2 + jit ** 2

        S_TT = K_all[np.ix_(tr, tr)]
        S_sT = K_all[np.ix_(te, tr)]
        S_ss = K_all[np.ix_(te, te)]
        X_T = X_fix[tr]; X_s = X_fix[te]
        y_T = y[tr]; y_s = y[te]

        det = reml_details(y_T, X_T, S_TT)
        if det is None:
            return -1e6
        _, beta, cS, cX, _ = det
        r_T = y_T - X_T @ beta
        mu_s = X_s @ beta + S_sT @ cho_solve(cS, r_T, check_finite=False)
        Si_ST = cho_solve(cS, S_sT.T, check_finite=False)
        Si_XT = cho_solve(cS, X_T, check_finite=False)
        H = X_s - S_sT @ Si_XT
        V_s = S_ss - S_sT @ Si_ST + H @ cho_solve(cX, H.T, check_finite=False)
        V_s = 0.5 * (V_s + V_s.T)
        cV = None
        for jv in (0.0, 1e-10, 1e-8):
            try:
                cV = cho_factor(V_s if jv == 0.0 else V_s + jv * np.eye(n_te), lower=True, check_finite=False)
                break
            except np.linalg.LinAlgError:
                continue
        if cV is None:
            return -1e6
        diff = y_s - mu_s
        logdet_V = 2.0 * float(np.sum(np.log(np.diag(cV[0]))))
        quad = float(diff @ cho_solve(cV, diff, check_finite=False))
        return -0.5 * (quad + logdet_V + n_te * math.log(2.0 * math.pi))

    for f in range(n_folds):
        te = (fold_ids == f); tr = ~te
        if int(np.sum(tr)) < 15 or int(np.sum(te)) < 2:
            continue
        X_fix, X_nuis, _ = build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al, tr_mask=tr)
        X_T = X_fix[tr]; y_T = y[tr]
        dt_T = np.abs(td[tr, None] - td[None, tr])
        C_T = np.cos(psi[tr, None] - psi[None, tr])
        base_T = np.diag(sig[tr] ** 2) + (NUIS_PRIOR_VAR * (X_nuis[tr] @ X_nuis[tr].T) if X_nuis.shape[1] > 0 else 0.0)

        _, j2 = fit_m2_white(y_T, X_T, base_T)
        ll1, p1 = fit_gp_1comp(y_T, X_T, dt_T, C_T, base_T, mode="1d", ell_max=ell_max, fast=True)
        _, p2d = fit_gp_1comp(y_T, X_T, dt_T, C_T, base_T, mode="2d", ell_max=ell_max, fast=True)
        _, psum, _ = fit_m3_sum(y_T, X_T, dt_T, C_T, base_T, p1, ll1, ell_max=ell_max, fast=True)

        lpds["m2_full"]    += eval_fold_pred(tr, te, X_fix, X_nuis, 0.0, 100.0, 0.0, 100.0, j2)
        lpds["m3_1d_al"]   += eval_fold_pred(tr, te, X_fix, X_nuis, p1[0], p1[1], 0.0, 100.0, p1[2])
        lpds["m3_2d_only"] += eval_fold_pred(tr, te, X_fix, X_nuis, 0.0, 100.0, p2d[0], p2d[1], p2d[2])
        lpds["m3_sum"]     += eval_fold_pred(tr, te, X_fix, X_nuis, psum[0], psum[1], psum[2], psum[3], psum[4])
    return lpds


def visit_block_permutation_lrt(y, X_fix, td, psi, base_S, ell_max=600.0, seed_base=20261208, n_seeds=5):
    n = len(td)
    visits = []
    cur = [0]
    for i in range(1, n):
        if td[i] - td[cur[0]] <= 4.0:
            cur.append(i)
        else:
            visits.append(cur); cur = [i]
    visits.append(cur)
    vis_psi = [float(np.arctan2(np.mean(np.sin(psi[v])), np.mean(np.cos(psi[v])))) for v in visits]
    dt = np.abs(td[:, None] - td[None, :])
    rng = np.random.default_rng(seed_base)
    lrts = []
    ll1, p1 = fit_gp_1comp(y, X_fix, dt, np.ones((n, n)), base_S, mode="1d", ell_max=ell_max, fast=True)
    for _ in range(n_seeds):
        perm = rng.permutation(len(visits))
        psi_p = np.empty(n, dtype=float)
        for vi, idx_list in enumerate(visits):
            psi_p[idx_list] = vis_psi[perm[vi]]
        C_p = np.cos(psi_p[:, None] - psi_p[None, :])
        ll_s, _, _ = fit_m3_sum(y, X_fix, dt, C_p, base_S, p1, ll1, ell_max=ell_max, fast=True)
        lrts.append(max(0.0, 2.0 * (ll_s - ll1)))
    return float(np.mean(lrts))


def analyze_single_star(task):
    sid, g_dict, meta_row, B_boot = task
    td = g_dict["t_days_2010"]; ty = g_dict["t_yr_2017_5"]; psi = g_dict["psi_rad"]
    pf = g_dict["pf"]; y = g_dict["y"]; sig = g_dict["sig"]
    g_ep = g_dict["g_ep"]; bprp_ep = g_dict["bprp_ep"]; cf_al = g_dict["colour_factor_al"]
    n = len(y)

    X_fix, X_nuis, n_active_gates = build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al)
    dt = np.abs(td[:, None] - td[None, :])
    C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig ** 2) + (NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T) if X_nuis.shape[1] > 0 else 0.0)

    # 1. Exact nested REML fits
    ll_m2, j_m2 = fit_m2_white(y, X_fix, base_S)
    ll_1d, p_1d = fit_gp_1comp(y, X_fix, dt, C_ang, base_S, mode="1d", ell_max=600.0, fast=False)
    ll_2d, p_2d = fit_gp_1comp(y, X_fix, dt, C_ang, base_S, mode="2d", ell_max=600.0, fast=False)
    ll_sum, p_sum, multimodal = fit_m3_sum(y, X_fix, dt, C_ang, base_S, p_1d, ll_1d, ell_max=600.0, fast=False)
    assert ll_sum >= ll_1d - 1e-8, f"Nested REML violation sid={sid}: {ll_sum} < {ll_1d}"
    lrt_obs = max(0.0, 2.0 * (ll_sum - ll_1d))
    sigma_2d_sky = math.sqrt(2.0) * p_sum[2]

    # Diagnostics: 7p accel Wald test under M3_1D_AL + parallax shift
    S_m2 = base_S + (j_m2 * j_m2) * np.eye(n)
    S_1d = base_S + (p_1d[0] ** 2) * matern32_corr(dt, p_1d[1]) + (p_1d[2] ** 2) * np.eye(n)
    S_sum = base_S + (p_sum[0] ** 2) * matern32_corr(dt, p_sum[1]) + (p_sum[2] ** 2) * matern32_corr(dt, p_sum[3]) * C_ang + (p_sum[4] ** 2) * np.eye(n)
    d_m2 = reml_details(y, X_fix, S_m2)
    d_1d = reml_details(y, X_fix, S_1d)
    d_sum = reml_details(y, X_fix, S_sum)
    cov_m2 = cho_solve(d_m2[3], np.eye(7), check_finite=False)
    cov_1d = cho_solve(d_1d[3], np.eye(7), check_finite=False)
    acc_b = d_1d[1][5:7]
    acc_cov = cov_1d[5:7, 5:7]
    try:
        chi2_acc = float(acc_b @ np.linalg.solve(acc_cov, acc_b))
        p_accel = float(stats.chi2.sf(chi2_acc, df=2))
    except Exception:
        chi2_acc, p_accel = 0.0, 1.0
    plx_shift_sigma = abs(float(d_sum[1][2] - d_m2[1][2])) / max(math.sqrt(max(float(cov_m2[2, 2]), 1e-12)), 1e-6)

    # 2. Exact 61-point REML profile curve
    prof_61 = compute_profile_a2_61pt(y, X_fix, dt, C_ang, base_S, p_sum, ell_max=600.0)

    # 3. Exact 5-fold contiguous joint CV LPD
    cv = exact_joint_cv_block_lpd(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, n_folds=5, ell_max=600.0)

    # 4. Exact LOWER-TRIANGULAR np.linalg.cholesky parametric bootstrap (B=100)
    S_1d_jit = S_1d + 1e-10 * np.eye(n)
    L_1d = np.linalg.cholesky(S_1d_jit)
    chol_err = float(np.max(np.abs(L_1d @ L_1d.T - S_1d_jit)))
    assert chol_err < 1e-8, f"Cholesky error {chol_err} on sid={sid}"

    rng = np.random.default_rng(20261208 + (int(sid) % 1000000007))
    boot_lrts = np.empty(B_boot, dtype=float)
    for b in range(B_boot):
        y_sim = L_1d @ rng.standard_normal(n)
        ll1_b, p1_b = fit_gp_1comp(y_sim, X_fix, dt, C_ang, base_S, mode="1d", ell_max=600.0, fast=True)
        ll2_b, _, _ = fit_m3_sum(y_sim, X_fix, dt, C_ang, base_S, p1_b, ll1_b, ell_max=600.0, fast=True)
        boot_lrts[b] = max(0.0, 2.0 * (ll2_b - ll1_b))

    n_gt = int(np.sum(boot_lrts > lrt_obs + 1e-9))
    n_eq = int(np.sum(np.abs(boot_lrts - lrt_obs) <= 1e-9))
    p_boot = float((1 + n_gt + n_eq) / (B_boot + 1))
    p_mid = min(max(float((0.5 + n_gt + 0.5 * n_eq) / (B_boot + 1)), 1e-12), 1.0 - 1e-12)
    z_mid = float(stats.norm.isf(p_mid))

    # 5. Visit-block (4 d) scan-angle permutation null (5 seeds)
    lrt_vperm = visit_block_permutation_lrt(y, X_fix, td, psi, base_S, ell_max=600.0, seed_base=20261208 + (int(sid) % 100000), n_seeds=5)

    th_r = float(meta_row["theta_R_2mass"])
    rec = {
        "source_id": int(sid),
        "subpool": str(meta_row["subpool"]),
        "n_tr": int(n),
        "n_active_gates": int(n_active_gates),
        "med_G_ep": float(meta_row["med_G_ep"]),
        "min_G_ep": float(meta_row["min_G_ep"]),
        "p05_G_ep": float(meta_row["p05_G_ep"]),
        "med_bprp_ep": float(meta_row["med_bprp_ep"]),
        "col_span_95_5": float(meta_row["col_span_95_5"]),
        "G_span_95_5": float(meta_row["G_span_95_5"]),
        "log_sig_al_pred": float(meta_row["log_sig_al_pred"]),
        "frac_g_lt_11": float(meta_row["frac_g_lt_11"]),
        "frac_g_lt_12": float(meta_row["frac_g_lt_12"]),
        "n_gate_crossings": int(meta_row["n_gate_crossings"]),
        "K_qflg": str(meta_row["K_qflg"]),
        "Kmag": float(meta_row["Kmag"]),
        "G_minus_K": float(meta_row["G_minus_K"]),
        "theta_R_2mass": th_r,
        "theta_R_vb99_proxy": float(meta_row["theta_R_vb99_proxy"]),
        "period_d": float(meta_row["period_d"]),
        "logP": float(meta_row["logP"]),
        "plx_PL": float(meta_row["plx_PL"]),
        "R_au_PL": float(meta_row["R_au_PL"]),
        "sig_tr_med_obs": float(np.median(sig)),
        "ll_reml_m2_full": float(ll_m2),
        "ll_reml_m3_1d_al": float(ll_1d),
        "ll_reml_m3_2d_only": float(ll_2d),
        "ll_reml_m3_sum": float(ll_sum),
        "lrt_sum_vs_1d": float(lrt_obs),
        "jit_m2_mas": float(j_m2),
        "A1_only_mas": float(p_1d[0]),
        "ell1_only_d": float(p_1d[1]),
        "jit_1d_mas": float(p_1d[2]),
        "A1_al_mas": float(p_sum[0]),
        "ell1_al_d": float(p_sum[1]),
        "A2_sky_mas": float(p_sum[2]),
        "ell2_sky_d": float(p_sum[3]),
        "jit_sum_mas": float(p_sum[4]),
        "sigma_2d_sky_mas": float(sigma_2d_sky),
        "sigma_2d_over_thetaR": float(sigma_2d_sky / max(th_r, 1e-6)),
        "multimodal_flag": bool(multimodal),
        "ell2_at_upper_bound": bool(p_sum[3] >= 595.0),
        "A2_at_lower_bound": bool(p_sum[2] <= 0.0035),
        "chi2_7p_accel": float(chi2_acc),
        "p_7p_accel": float(p_accel),
        "plx_shift_sigma": float(plx_shift_sigma),
        "flag_accel_only": bool(p_accel < 0.01),
        "flag_binary_like": bool((sigma_2d_sky / max(th_r, 1e-6) > 0.30) or (p_accel < 0.01)),
        "flag_plx_degen": bool(plx_shift_sigma > 2.0),
        "B_boot": int(B_boot),
        "p_boot": float(p_boot),
        "p_mid": float(p_mid),
        "z_boot": float(z_mid),
        "boot_lrt_q50": float(np.median(boot_lrts)),
        "boot_lrt_q95": float(np.percentile(boot_lrts, 95)),
        "boot_frac_zero": float(np.mean(boot_lrts <= 1e-9)),
        "lrt_visit_perm_null": float(lrt_vperm),
        "cv_m2_full": float(cv["m2_full"]),
        "cv_m3_1d_al": float(cv["m3_1d_al"]),
        "cv_m3_2d_only": float(cv["m3_2d_only"]),
        "cv_m3_sum": float(cv["m3_sum"]),
        "cv_dlpd_sum_vs_1d": float(cv["m3_sum"] - cv["m3_1d_al"]),
        "cv_dlpd_sum_vs_m2": float(cv["m3_sum"] - cv["m2_full"]),
        "cv_dlpd_2d_vs_1d": float(cv["m3_2d_only"] - cv["m3_1d_al"]),
        "chol_max_err": float(chol_err),
    }
    return rec, prof_61, boot_lrts


# ==============================================================================
# EMPIRICALLY CALIBRATED COMBINED BOOTSTRAP (ZERO N(0,1) APPROXIMATION BIAS!)
# ==============================================================================
def empirical_combined_bootstrap(obs_lrts, boot_mat, n_mc=20000, seed=20261208):
    """
    Given obs_lrts (N,) and exact per-star null boot_mat (N, B):
      1. Computes per-star leave-one-out empirical null z_mid matrix (N, B) where entry (i, b)
         ranks boot_mat[i, b] against the remaining B-1 draws of star i.
      2. Draws n_mc=20,000 independent Monte Carlo cohort combinations (one null draw per star)
         to obtain the EXACT finite-sample null distributions of:
           - Stouffer z_mid = sum(z_mid_i) / sqrt(N)
           - sum(LRT_i)
           - sum(sqrt(LRT_i))
      ZERO N(0,1) approximation bias!
    """
    N, B = boot_mat.shape
    # Observed per-star z_mid
    obs_z = np.empty(N, dtype=float)
    for i in range(N):
        ng = int(np.sum(boot_mat[i] > obs_lrts[i] + 1e-9))
        ne = int(np.sum(np.abs(boot_mat[i] - obs_lrts[i]) <= 1e-9))
        pm = min(max((0.5 + ng + 0.5 * ne) / (B + 1.0), 1e-12), 1.0 - 1e-12)
        obs_z[i] = float(stats.norm.isf(pm))
    obs_stouffer = float(np.sum(obs_z) / math.sqrt(N))
    obs_sum_lrt = float(np.sum(obs_lrts))
    obs_sum_sqrt = float(np.sum(np.sqrt(np.maximum(obs_lrts, 0.0))))

    # Leave-one-out null z_mid table (N, B)
    null_z_tab = np.empty((N, B), dtype=float)
    for i in range(N):
        row = boot_mat[i]
        # Pairwise comparison (B, B)
        diff = row[None, :] - row[:, None]  # diff[b, k] = row[k] - row[b]
        n_gt = np.sum(diff > 1e-9, axis=1)
        # Subtract self from equality count!
        n_eq = np.sum(np.abs(diff) <= 1e-9, axis=1) - 1
        pm_loo = np.clip((0.5 + n_gt + 0.5 * n_eq) / float(B), 1e-12, 1.0 - 1e-12)
        null_z_tab[i] = stats.norm.isf(pm_loo)

    rng = np.random.default_rng(seed)
    idx = rng.integers(0, B, size=(N, n_mc))
    rows = np.arange(N)[:, None]
    mc_z = np.sum(null_z_tab[rows, idx], axis=0) / math.sqrt(N)
    mc_lrt = np.sum(boot_mat[rows, idx], axis=0)
    mc_sqrt = np.sum(np.sqrt(np.maximum(boot_mat[rows, idx], 0.0)), axis=0)

    emp_p_z = float((1 + int(np.sum(mc_z >= obs_stouffer - 1e-12))) / (n_mc + 1))
    emp_p_lrt = float((1 + int(np.sum(mc_lrt >= obs_sum_lrt - 1e-12))) / (n_mc + 1))
    emp_p_sqrt = float((1 + int(np.sum(mc_sqrt >= obs_sum_sqrt - 1e-12))) / (n_mc + 1))

    null_z_mean = float(np.mean(mc_z)); null_z_sd = float(np.std(mc_z, ddof=1))
    z_emp_std = float((obs_stouffer - null_z_mean) / max(null_z_sd, 1e-9))
    return {
        "N": int(N), "B": int(B), "n_mc": int(n_mc),
        "obs_stouffer_z_raw": round(obs_stouffer, 4),
        "null_mc_stouffer_mean": round(null_z_mean, 4),
        "null_mc_stouffer_sd": round(null_z_sd, 4),
        "emp_standardized_Z": round(z_emp_std, 4),
        "emp_p_stouffer_z": emp_p_z,
        "obs_sum_lrt": round(obs_sum_lrt, 3),
        "null_mc_sum_lrt_med": round(float(np.median(mc_lrt)), 3),
        "null_mc_sum_lrt_q95": round(float(np.percentile(mc_lrt, 95)), 3),
        "emp_p_sum_lrt": emp_p_lrt,
        "obs_sum_sqrt_lrt": round(obs_sum_sqrt, 3),
        "null_mc_sum_sqrt_med": round(float(np.median(mc_sqrt)), 3),
        "emp_p_sum_sqrt_lrt": emp_p_sqrt,
    }


# ==============================================================================
# REPAIRED MULTI-START ANALYTIC-GRADIENT EXTENDED-TAIL HIERARCHICAL PROFILE-REML
# ==============================================================================
def interp_profiles_extended(prof_mat):
    N = prof_mat.shape[0]
    P_ext = np.empty((N, len(Y_FINE)), dtype=float)
    for i in range(N):
        pi = prof_mat[i] - float(np.max(prof_mat[i]))
        P_ext[i] = np.interp(Y_FINE, Y_ORIG_SIG2D, pi, left=float(pi[0]), right=float(pi[-1]))
    return P_ext


def fit_hier_multistart_repaired(df_sub, prof_mat, x_cols, tau_min=0.05):
    N = len(df_sub)
    P = interp_profiles_extended(prof_mat)
    X_raw = np.column_stack([np.ones(N)] + [df_sub[c].to_numpy(float) for c in x_cols])
    means = np.zeros(X_raw.shape[1]); means[1:] = np.mean(X_raw[:, 1:], axis=0)
    X = X_raw - means[None, :]
    p_dim = X.shape[1]
    bnds = [(-5.0, 5.0)] * p_dim + [(math.log(tau_min), math.log(2.5))]

    def nll_and_grad(params):
        gamma = params[:p_dim]; ltau = float(params[p_dim]); tau = math.exp(ltau); inv_t2 = 1.0 / (tau * tau)
        mu = X @ gamma
        diff = Y_FINE[None, :] - mu[:, None]
        lp = P - 0.5 * (diff ** 2) * inv_t2 - ltau - 0.5 * math.log(2.0 * math.pi) + math.log(DY_FINE)
        mx = np.max(lp, axis=1, keepdims=True)
        w = np.exp(lp - mx)
        sw = np.sum(w, axis=1, keepdims=True)
        ll = float(np.sum(mx[:, 0] + np.log(sw[:, 0])))
        wn = w / sw
        e_diff = np.sum(wn * diff, axis=1)
        e_diff2 = np.sum(wn * (diff ** 2), axis=1)
        grad = np.empty(p_dim + 1, dtype=float)
        grad[:p_dim] = -(X.T @ (e_diff * inv_t2))
        grad[p_dim] = -float(np.sum(e_diff2 * inv_t2 - 1.0))
        return -ll, grad

    def solve_multi(obj_grad, bnds_use, dim_use, extra_starts=()):
        rng = np.random.default_rng(20261208)
        starts = []
        for s0 in (-1.6, -1.0):
            for t0 in (0.12, 0.40):
                v = np.zeros(dim_use); v[0] = s0; v[-1] = math.log(t0)
                starts.append(v)
        for _ in range(4):
            v = rng.normal(0.0, 0.35, size=dim_use); v[0] = rng.uniform(-2.2, -0.7); v[-1] = math.log(rng.uniform(0.08, 0.55))
            starts.append(v)
        for es in extra_starts:
            starts.append(np.array(es, dtype=float))
        best_ll, best_x = -1e18, None
        lo_b = [b[0] for b in bnds_use]; hi_b = [b[1] for b in bnds_use]
        for x0 in starts:
            x0c = np.clip(x0, lo_b, hi_b)
            r = minimize(obj_grad, x0=x0c, jac=True, method="L-BFGS-B", bounds=bnds_use, options={"ftol": 1e-13, "gtol": 1e-9, "maxiter": 250})
            if float(-r.fun) > best_ll:
                best_ll = float(-r.fun); best_x = r.x.copy()
        return best_ll, best_x

    ll_full, x_full = solve_multi(nll_and_grad, bnds, p_dim + 1)
    null_sols = {}
    for j in range(1, p_dim):
        def obj_null(sub_p, j_idx=j):
            v, g = nll_and_grad(np.insert(sub_p, j_idx, 0.0))
            return v, np.delete(g, j_idx)
        b_sub = [bnds[k] for k in range(p_dim + 1) if k != j]
        ll_n, x_n = solve_multi(obj_null, b_sub, p_dim, extra_starts=[np.delete(x_full, j)])
        null_sols[j] = (ll_n, x_n)
        if ll_n > ll_full + 1e-9:
            ll_full2, x_full2 = solve_multi(nll_and_grad, bnds, p_dim + 1, extra_starts=[np.insert(x_n, j, 0.0), np.insert(x_n, j, 0.05), np.insert(x_n, j, -0.05)])
            if ll_full2 > ll_full:
                ll_full, x_full = ll_full2, x_full2

    coefs = {}
    for j, cname in enumerate(x_cols, start=1):
        def obj_fix(val_j, j_idx=j):
            b_sub = [bnds[k] for k in range(p_dim + 1) if k != j_idx]
            x_warm = np.delete(x_full, j_idx)
            def fg(sp):
                v, g = nll_and_grad(np.insert(sp, j_idx, val_j))
                return v, np.delete(g, j_idx)
            r = minimize(fg, x0=x_warm, jac=True, method="L-BFGS-B", bounds=b_sub, options={"ftol": 1e-12, "maxiter": 180})
            return -float(r.fun)
        ll_n, x_n = null_sols[j]
        ll_null = max(ll_n, obj_fix(0.0))
        if ll_null > ll_full + 1e-7:
            ll_full3, x_full3 = solve_multi(nll_and_grad, bnds, p_dim + 1, extra_starts=[np.insert(x_n, j, 0.0)])
            ll_full, x_full = max((ll_full, x_full), (ll_full3, x_full3), key=lambda t: t[0])
        assert ll_full >= ll_null - 1e-6, f"Optimizer violation on {cname}: full={ll_full} < null={ll_null}"
        lrt = max(0.0, 2.0 * (ll_full - ll_null))
        p_val = float(stats.chi2.sf(lrt, df=1))
        thr = ll_full - 0.5 * 3.8414588
        def find_b(direction):
            lo = float(x_full[j]); step = 0.25 * direction; hi = lo + step
            while abs(hi - lo) < 4.5 and obj_fix(hi) > thr:
                hi += step * 1.5
            for _ in range(18):
                mid = 0.5 * (lo + hi)
                if obj_fix(mid) > thr: lo = mid
                else: hi = mid
            return 0.5 * (lo + hi)
        coefs[cname] = {"estimate": round(float(x_full[j]), 4), "ci95": [round(find_b(-1.0), 4), round(find_b(+1.0), 4)], "lrt": round(lrt, 3), "p": p_val}
    return {"N": N, "ll_full": round(ll_full, 4), "tau_dex": round(math.exp(float(x_full[-1])), 4), "coefficients": coefs}


def partial_spearman(df_sub, y_col, x_col, ctrl_cols):
    """Rank-based partial Spearman correlation between y_col and x_col controlling for ctrl_cols."""
    N = len(df_sub)
    ry = stats.rankdata(df_sub[y_col].to_numpy(float))
    rx = stats.rankdata(df_sub[x_col].to_numpy(float))
    Z = np.column_stack([np.ones(N)] + [stats.rankdata(df_sub[c].to_numpy(float)) for c in ctrl_cols])
    res_y = ry - Z @ np.linalg.lstsq(Z, ry, rcond=None)[0]
    res_x = rx - Z @ np.linalg.lstsq(Z, rx, rcond=None)[0]
    r, _ = stats.pearsonr(res_x, res_y)
    df_dof = N - len(ctrl_cols) - 2
    t_stat = r * math.sqrt(df_dof / max(1.0 - r * r, 1e-12))
    p_val = float(2.0 * stats.t.sf(abs(t_stat), df=df_dof))
    return round(float(r), 4), p_val


def ols_slope_se_p(df_sub, y_col, x_cols, log10_y=True):
    N = len(df_sub)
    y = np.log10(np.maximum(df_sub[y_col].to_numpy(float), 1e-5)) if log10_y else df_sub[y_col].to_numpy(float)
    X = np.column_stack([np.ones(N)] + [df_sub[c].to_numpy(float) for c in x_cols])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ beta
    dof = N - X.shape[1]
    s2 = float(np.sum(resid ** 2)) / dof
    cov = s2 * np.linalg.inv(X.T @ X)
    out = {}
    for j, c in enumerate(x_cols, start=1):
        se = math.sqrt(max(float(cov[j, j]), 1e-12))
        t_val = float(beta[j]) / se
        out[c] = {"est": round(float(beta[j]), 4), "se": round(se, 4), "p": float(2.0 * stats.t.sf(abs(t_val), df=dof))}
    return out


def hodges_lehmann_paired(d):
    d = np.asarray(d, dtype=float)
    n = len(d)
    if n == 0: return float("nan")
    wa = [0.5 * (d[i] + d[j]) for i in range(n) for j in range(i, n)]
    return float(np.median(wa))


if __name__ == "__main__":
    t0 = time.time()
    raw_lock = open(LOCK_PATH, "rb").read()
    actual_sha = hashlib.sha256(raw_lock).hexdigest()
    assert actual_sha == EXPECTED_LOCK_SHA, f"LOCK SHA MISMATCH: {actual_sha}"
    lock = json.loads(raw_lock.decode("utf-8"))
    print(f"VERIFIED P3-V2 LOCK SHA-256 = {actual_sha}", flush=True)

    meta = pd.read_parquet(os.path.join(OUT, "02_ungated_blind_metadata.parquet")).copy()
    meta["source_id"] = meta["source_id"].astype(int)
    meta_idx = meta.set_index("source_id")
    trans = pd.read_parquet(os.path.join(OUT, "04_ungated_merged_transits.parquet")).copy()
    trans["source_id"] = trans["source_id"].astype(int)

    star_data = {}
    for sid, grp in trans.groupby("source_id"):
        grp = grp.sort_values("t_days_2010")
        if len(grp) < 25: continue
        star_data[int(sid)] = {c: grp[c].to_numpy(float) for c in ["t_days_2010", "t_yr_2017_5", "psi_rad", "pf", "y", "sig", "g_ep", "bprp_ep", "colour_factor_al"]}

    target_sids = [int(s) for s in lock["cohorts"]["all_155_target_sids"] if int(s) in star_data]
    dropped = [int(s) for s in lock["cohorts"]["all_155_target_sids"] if int(s) not in star_data]
    print(f"Stars with >=25 matched transits: {len(target_sids)}/{len(lock['cohorts']['all_155_target_sids'])} (dropped={len(dropped)})", flush=True)

    # 1. Double-run determinism self-test (3 stars, B=20 exact np.linalg.cholesky bootstrap!)
    print("\n=== 1. DOUBLE-RUN DETERMINISM SELF-TEST (3 stars, B=20, exact np.linalg.cholesky) ===", flush=True)
    test_sids = target_sids[:3]
    max_dreml, max_dcv, max_dboot, max_chol = 0.0, 0.0, 0.0, 0.0
    for sid in test_sids:
        t_in = (sid, star_data[sid], meta_idx.loc[sid].to_dict(), 20)
        r1, p1, b1 = analyze_single_star(t_in)
        r2, p2, b2 = analyze_single_star(t_in)
        max_dreml = max(max_dreml, abs(r1["ll_reml_m3_sum"] - r2["ll_reml_m3_sum"]), float(np.max(np.abs(p1 - p2))))
        max_dcv = max(max_dcv, abs(r1["cv_m3_sum"] - r2["cv_m3_sum"]), abs(r1["cv_m3_1d_al"] - r2["cv_m3_1d_al"]))
        max_dboot = max(max_dboot, float(np.max(np.abs(b1 - b2))))
        max_chol = max(max_chol, r1["chol_max_err"], r2["chol_max_err"])
    print(f"  max|dREML|={max_dreml:.3e} | max|dCV|={max_dcv:.3e} | max|dBoot|={max_dboot:.3e} | max|L@L.T-S|={max_chol:.3e}", flush=True)
    assert max_dreml < 1e-11 and max_dcv < 1e-11 and max_dboot < 1e-11 and max_chol < 1e-8, "DETERMINISM SELF-TEST FAILED!"

    # 2. Parallel execution across ALL stars (B=100 for EVERY star!)
    print(f"\n=== 2. RUNNING LOCKED P3-V2 REML + 61pt PROFILE + 5-FOLD CV + B=100 EXACT CHOLESKY BOOTSTRAP ({len(target_sids)} stars, 12 workers) ===", flush=True)
    tasks = [(sid, star_data[sid], meta_idx.loc[sid].to_dict(), 100) for sid in target_sids]
    recs = []; prof_map = {}; boot_map = {}; done = 0
    with ProcessPoolExecutor(max_workers=12) as ex:
        for f in as_completed([ex.submit(analyze_single_star, t) for t in tasks]):
            rec, prof, boots = f.result()
            sid = rec["source_id"]
            recs.append(rec); prof_map[sid] = prof; boot_map[sid] = boots
            done += 1
            if done % 20 == 0 or done == len(tasks):
                print(f"  completed {done:3d}/{len(tasks)} ({time.time()-t0:.1f}s)", flush=True)

    df = pd.DataFrame(recs).sort_values("source_id").reset_index(drop=True)
    df["log10_thetaR"] = np.log10(df["theta_R_2mass"])
    df["log10_thetaR_vb99"] = np.log10(df["theta_R_vb99_proxy"])
    df["log10_R_PL"] = np.log10(df["R_au_PL"])
    df["log10_plx_PL"] = np.log10(df["plx_PL"])
    df["log10_ntr"] = np.log10(df["n_tr"])

    df.to_parquet(os.path.join(OUT, "05_per_star_ungated.parquet"), index=False)
    sids_ord = df["source_id"].to_numpy(int)
    np.savez_compressed(os.path.join(OUT, "05_profiles_61pt.npz"), source_ids=sids_ord, log10_A2=PROF_GRID_LOG10_A2, prof_reml=np.vstack([prof_map[int(s)] for s in sids_ord]))
    np.savez_compressed(os.path.join(OUT, "05_boot_lrts_155x100.npz"), source_ids=sids_ord, boot_lrts=np.vstack([boot_map[int(s)] for s in sids_ord]))
    print(f"Saved per-star table, 61-pt profiles, and ({len(sids_ord)}x100) exact bootstrap LRT matrix in {time.time()-t0:.1f}s!", flush=True)

    # 3. Subpool descriptive summary & calibration check
    print("\n=== 3. UNGATED SUBPOOL SUMMARY (STRICT ZERO-GATE frac(G<11)==0) ===", flush=True)
    zg_ids = set(int(s) for s in lock["cohorts"]["extended_zero_gate_allQ_sids"])
    prim_ids = set(int(s) for s in lock["cohorts"]["primary_zero_gate_unsat_A_sids"])
    xl_ids = set(int(s) for s in lock["cohorts"]["ungated_XL_zero_gate_sids"])

    df_prim = df[df["source_id"].isin(prim_ids)].copy().reset_index(drop=True)
    df_zg = df[df["source_id"].isin(zg_ids)].copy().reset_index(drop=True)
    df_lg_a = df_prim[df_prim["subpool"] == "UNGATED_LARGE_A"].copy().reset_index(drop=True)
    df_sm_a = df_prim[df_prim["subpool"] == "UNGATED_SMALL_A"].copy().reset_index(drop=True)
    df_xl = df[df["source_id"].isin(xl_ids)].copy().reset_index(drop=True)

    subpool_stats = {}
    for lbl, sub in [
        ("UNGATED_LARGE_A_ZG", df_lg_a),
        ("UNGATED_SMALL_A_ZG", df_sm_a),
        ("UNGATED_XL_ANYQ_ZG", df_xl),
        ("PRIMARY_ALL_ZG_A", df_prim),
        ("EXTENDED_ALL_ZG", df_zg),
        ("ALL_155_FETCHED", df),
    ]:
        obs_l = sub["lrt_sum_vs_1d"].to_numpy(float)
        b_mat = np.vstack([boot_map[int(s)] for s in sub["source_id"]])
        emp = empirical_combined_bootstrap(obs_l, b_mat, n_mc=20000, seed=20261208)
        cv_arr = sub["cv_dlpd_sum_vs_1d"].to_numpy(float)
        p_wx_cv = float(stats.wilcoxon(cv_arr, alternative="two-sided").pvalue) if np.any(cv_arr != 0) else 1.0
        n_p05 = int(np.sum(sub["p_boot"] < 0.05))
        n_p01 = int(np.sum(sub["p_boot"] < 0.01))
        binom_p05 = float(stats.binomtest(n_p05, len(sub), 0.05, alternative="greater").pvalue)
        st = {
            "N": int(len(sub)),
            "med_G": round(float(sub["med_G_ep"].median()), 3),
            "min_G_med": round(float(sub["min_G_ep"].median()), 3),
            "max_frac_g_lt_11": round(float(sub["frac_g_lt_11"].max()), 4),
            "n_with_active_gate_lt12": int((sub["n_active_gates"] > 0).sum()),
            "med_thetaR": round(float(sub["theta_R_2mass"].median()), 4),
            "med_sig_tr_obs": round(float(sub["sig_tr_med_obs"].median()), 4),
            "med_jit_m2": round(float(sub["jit_m2_mas"].median()), 4),
            "med_A1_al": round(float(sub["A1_al_mas"].median()), 4),
            "med_sigma2d_sky": round(float(sub["sigma_2d_sky_mas"].median()), 4),
            "med_jit_sum": round(float(sub["jit_sum_mas"].median()), 4),
            "med_sigma2d_over_thetaR": round(float(sub["sigma_2d_over_thetaR"].median()), 4),
            "frac_A2_at_floor": round(float(sub["A2_at_lower_bound"].mean()), 4),
            "med_lrt_obs": round(float(sub["lrt_sum_vs_1d"].median()), 4),
            "med_lrt_visit_perm": round(float(sub["lrt_visit_perm_null"].median()), 4),
            "med_boot_q95": round(float(sub["boot_lrt_q95"].median()), 4),
            "mean_boot_frac_zero": round(float(sub["boot_frac_zero"].mean()), 4),
            "n_tiny_lrt_1e-9_to_1e-4": int(((sub["lrt_sum_vs_1d"] > 1e-9) & (sub["lrt_sum_vs_1d"] < 1e-4)).sum()),
            "n_boot_p05": n_p05, "binom_p05": binom_p05, "n_boot_p01": n_p01,
            "med_cv_dlpd_sum_vs_1d": round(float(np.median(cv_arr)), 4),
            "mean_cv_dlpd_sum_vs_1d": round(float(np.mean(cv_arr)), 4),
            "frac_cv_pos": round(float(np.mean(cv_arr > 0)), 4),
            "wilcoxon_p_cv_sum_vs_1d": p_wx_cv,
            "med_cv_dlpd_sum_vs_m2": round(float(sub["cv_dlpd_sum_vs_m2"].median()), 4),
            "med_cv_dlpd_2d_vs_1d": round(float(sub["cv_dlpd_2d_vs_1d"].median()), 4),
            "n_binary_like": int(sub["flag_binary_like"].sum()),
            "n_accel_only": int(sub["flag_accel_only"].sum()),
            "n_plx_degen": int(sub["flag_plx_degen"].sum()),
            "n_multimodal": int(sub["multimodal_flag"].sum()),
            "empirical_bootstrap": emp,
        }
        subpool_stats[lbl] = st
        print(f"  [{lbl:20s}] N={st['N']:3d} | thR={st['med_thetaR']:.3f} | sig2D={st['med_sigma2d_sky']:.4f} (jit_m2={st['med_jit_m2']:.4f}, A1={st['med_A1_al']:.4f}, jit_s={st['med_jit_sum']:.4f}) | LRT={st['med_lrt_obs']:.3f} (vperm={st['med_lrt_visit_perm']:.3f}) | p<.05={n_p05}/{st['N']} | emp_p_z={emp['emp_p_stouffer_z']:.4f} (Z={emp['emp_standardized_Z']:+.2f}), emp_p_lrt={emp['emp_p_sum_lrt']:.4f} | CV_sum_vs_1d={st['med_cv_dlpd_sum_vs_1d']:+.4f} (p={p_wx_cv:.4f})", flush=True)

    # Also evaluate G1 excluding binary-like & excluding accel-only!
    lg_nb = df_lg_a[~df_lg_a["flag_binary_like"]].reset_index(drop=True)
    emp_lg_nb = empirical_combined_bootstrap(lg_nb["lrt_sum_vs_1d"].to_numpy(float), np.vstack([boot_map[int(s)] for s in lg_nb["source_id"]]), n_mc=20000, seed=20261209)
    lg_na = df_lg_a[~df_lg_a["flag_accel_only"]].reset_index(drop=True)
    emp_lg_na = empirical_combined_bootstrap(lg_na["lrt_sum_vs_1d"].to_numpy(float), np.vstack([boot_map[int(s)] for s in lg_na["source_id"]]), n_mc=20000, seed=20261210)
    print(f"  [LARGE_A excl_bin    ] N={len(lg_nb):3d} | emp_p_z={emp_lg_nb['emp_p_stouffer_z']:.4f} (Z={emp_lg_nb['emp_standardized_Z']:+.2f}) | CV_med={lg_nb['cv_dlpd_sum_vs_1d'].median():+.4f}", flush=True)
    print(f"  [LARGE_A excl_accel  ] N={len(lg_na):3d} | emp_p_z={emp_lg_na['emp_p_stouffer_z']:.4f} (Z={emp_lg_na['emp_standardized_Z']:+.2f}) | CV_med={lg_na['cv_dlpd_sum_vs_1d'].median():+.4f}", flush=True)

    # 4. GATE G2: Multi-start extended-tail hierarchical profile-REML + Component Specificity!
    print("\n=== 4. GATE G2: MULTI-START EXTENDED-TAIL HIERARCHICAL PROFILE-REML (STRICT ll_full >= ll_null!) ===", flush=True)
    ctrl_6 = ["log_sig_al_pred", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "logP", "log10_ntr"]
    x_h1 = ["log10_thetaR"] + ctrl_6
    x_h1_vb = ["log10_thetaR_vb99"] + ctrl_6
    x_h2 = ["log10_R_PL", "log10_plx_PL", "log_sig_al_pred", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "log10_ntr"]

    def get_pm(sub): return np.vstack([prof_map[int(s)] for s in sub["source_id"]])

    df_prim_nb = df_prim[~df_prim["flag_binary_like"]].reset_index(drop=True)
    df_prim_na = df_prim[~df_prim["flag_accel_only"]].reset_index(drop=True)
    df_prim_g12 = df_prim[df_prim["min_G_ep"] >= 12.0].reset_index(drop=True)
    df_zg_nb = df_zg[~df_zg["flag_binary_like"]].reset_index(drop=True)
    df_zg_na = df_zg[~df_zg["flag_accel_only"]].reset_index(drop=True)

    hier = {
        "G2_H1_primary_130_ZG_A": fit_hier_multistart_repaired(df_prim, get_pm(df_prim), x_h1),
        "G2_H1_primary_excl_binary_like": fit_hier_multistart_repaired(df_prim_nb, get_pm(df_prim_nb), x_h1),
        "G2_H1_primary_excl_accel_only": fit_hier_multistart_repaired(df_prim_na, get_pm(df_prim_na), x_h1),
        "G2_H1_primary_minG_ge_12": fit_hier_multistart_repaired(df_prim_g12, get_pm(df_prim_g12), x_h1),
        "G2_H1_primary_vanBelle99": fit_hier_multistart_repaired(df_prim, get_pm(df_prim), x_h1_vb),
        "G2_H1_extended_146_ZG_allQ": fit_hier_multistart_repaired(df_zg, get_pm(df_zg), x_h1),
        "G2_H1_extended_excl_binary_like": fit_hier_multistart_repaired(df_zg_nb, get_pm(df_zg_nb), x_h1),
        "G2_H1_extended_excl_accel_only": fit_hier_multistart_repaired(df_zg_na, get_pm(df_zg_na), x_h1),
        "G2_H2_primary_130_R_vs_plx": fit_hier_multistart_repaired(df_prim, get_pm(df_prim), x_h2),
        "G2_H2_primary_excl_accel_R_vs_plx": fit_hier_multistart_repaired(df_prim_na, get_pm(df_prim_na), x_h2),
        "G2_H2_extended_146_R_vs_plx": fit_hier_multistart_repaired(df_zg, get_pm(df_zg), x_h2),
    }
    for k, v in hier.items():
        kc = "log10_thetaR" if "log10_thetaR" in v["coefficients"] else ("log10_thetaR_vb99" if "log10_thetaR_vb99" in v["coefficients"] else "log10_R_PL")
        c = v["coefficients"][kc]
        extra = ""
        if "log10_plx_PL" in v["coefficients"]:
            cd = v["coefficients"]["log10_plx_PL"]
            extra = f" | b_d={cd['estimate']:+.3f} (CI {cd['ci95']}, p={cd['p']:.3e})"
        elif "col_span_95_5" in v["coefficients"]:
            cc = v["coefficients"]["col_span_95_5"]
            extra = f" | col_span={cc['estimate']:+.3f} (p={cc['p']:.3f})"
        print(f"  [{k:34s}] N={v['N']:3d} tau={v['tau_dex']:.3f} | {kc}={c['estimate']:+.3f} (CI {c['ci95']}, p={c['p']:.3e}){extra}", flush=True)

    # Component-specificity audit (partial Spearman + OLS on primary N=130 AND extended N=146!)
    print("\n=== 5. COMPONENT-SPECIFICITY AUDIT (sigma_2D_sky vs jit_sum vs jit_m2 vs A1_AL vs theta_R) ===", flush=True)
    comp_spec = {}
    for cohort_lbl, sub in [("PRIMARY_ZG_A", df_prim), ("EXTENDED_ZG_ALLQ", df_zg)]:
        cs = {}
        for ycol in ["sigma_2d_sky_mas", "jit_sum_mas", "jit_m2_mas", "A1_al_mas", "A1_only_mas", "lrt_sum_vs_1d", "z_boot", "cv_dlpd_sum_vs_1d"]:
            r_raw, p_raw = stats.spearmanr(sub["theta_R_2mass"], sub[ycol])
            r_part, p_part = partial_spearman(sub, ycol, "log10_thetaR", ctrl_6)
            ols = ols_slope_se_p(sub, ycol, x_h1, log10_y=(ycol not in ("lrt_sum_vs_1d", "z_boot", "cv_dlpd_sum_vs_1d")))
            cs[ycol] = {
                "raw_spearman_rho": round(float(r_raw), 4), "raw_spearman_p": float(p_raw),
                "partial_spearman_rho": r_part, "partial_spearman_p": p_part,
                "ols_thetaR": ols["log10_thetaR"], "ols_col_span": ols["col_span_95_5"],
            }
            print(f"  [{cohort_lbl:16s} | {ycol:17s}] raw_rho={r_raw:+.3f} (p={p_raw:.2e}) | partial_rho={r_part:+.3f} (p={p_part:.2e}) | OLS_thR={ols['log10_thetaR']['est']:+.3f}±{ols['log10_thetaR']['se']:.3f} (p={ols['log10_thetaR']['p']:.2e})", flush=True)
        comp_spec[cohort_lbl] = cs

    # 6. GATE G3: Matched Zero-Gate + Unsaturated Pairs (Primary 34 pairs + Tight 13 pairs + Excl-bin/accel!)
    print("\n=== 6. GATE G3: MATCHED ZERO-GATE & 2MASS-'A' PAIRS ===", flush=True)
    res_idx = df.set_index("source_id")
    def eval_pairs(pairs_list, label, drop_mode="none"):
        rows_p = []
        for p in pairs_list:
            ls, ss = int(p["large_sid"]), int(p["small_sid"])
            if ls not in res_idx.index or ss not in res_idx.index: continue
            rl, rs = res_idx.loc[ls], res_idx.loc[ss]
            if drop_mode == "binary_like" and (rl["flag_binary_like"] or rs["flag_binary_like"]): continue
            if drop_mode == "accel_only" and (rl["flag_accel_only"] or rs["flag_accel_only"]): continue
            rows_p.append({
                "pair_idx": p["pair_idx"], "large_sid": ls, "small_sid": ss,
                "sig_L": float(rl["sigma_2d_sky_mas"]), "sig_S": float(rs["sigma_2d_sky_mas"]),
                "d_log_sig": math.log10(max(float(rl["sigma_2d_sky_mas"]), 0.00424)) - math.log10(max(float(rs["sigma_2d_sky_mas"]), 0.00424)),
                "d_log_jit": math.log10(max(float(rl["jit_sum_mas"]), 0.003)) - math.log10(max(float(rs["jit_sum_mas"]), 0.003)),
                "d_log_jm2": math.log10(max(float(rl["jit_m2_mas"]), 0.003)) - math.log10(max(float(rs["jit_m2_mas"]), 0.003)),
                "d_z": float(rl["z_boot"] - rs["z_boot"]),
                "d_lrt": float(rl["lrt_sum_vs_1d"] - rs["lrt_sum_vs_1d"]),
                "d_cv": float(rl["cv_dlpd_sum_vs_1d"] - rs["cv_dlpd_sum_vs_1d"]),
                "z_L": float(rl["z_boot"]), "z_S": float(rs["z_boot"]),
                "th_L": float(rl["theta_R_2mass"]), "th_S": float(rs["theta_R_2mass"]),
            })
        pdf = pd.DataFrame(rows_p)
        n_p = len(pdf)
        d_ls = pdf["d_log_sig"].to_numpy(); d_z = pdf["d_z"].to_numpy()
        d_cv = pdf["d_cv"].to_numpy(); d_jit = pdf["d_log_jit"].to_numpy(); d_jm2 = pdf["d_log_jm2"].to_numpy()
        hl_ls = hodges_lehmann_paired(d_ls); hl_z = hodges_lehmann_paired(d_z); hl_cv = hodges_lehmann_paired(d_cv); hl_jit = hodges_lehmann_paired(d_jit)
        p_ls = float(stats.wilcoxon(d_ls, alternative="two-sided").pvalue) if np.any(d_ls != 0) else 1.0
        p_z  = float(stats.wilcoxon(d_z, alternative="two-sided").pvalue) if np.any(d_z != 0) else 1.0
        p_cv = float(stats.wilcoxon(d_cv, alternative="two-sided").pvalue) if np.any(d_cv != 0) else 1.0
        p_jit = float(stats.wilcoxon(d_jit, alternative="two-sided").pvalue) if np.any(d_jit != 0) else 1.0
        p_jm2 = float(stats.wilcoxon(d_jm2, alternative="two-sided").pvalue) if np.any(d_jm2 != 0) else 1.0
        pass_g3 = bool((hl_ls > 0) and (p_ls < 0.01) and (hl_z > 0) and (p_z < 0.01))
        out = {
            "label": label, "n_pairs": int(n_p),
            "med_sig2d_L": round(float(pdf["sig_L"].median()), 4), "med_sig2d_S": round(float(pdf["sig_S"].median()), 4),
            "hl_d_log10_sig2d": round(hl_ls, 4), "wilcoxon_p_sig2d": p_ls,
            "n_L_gt_S_sig2d": int(np.sum(d_ls > 0)), "n_ties_sig2d": int(np.sum(d_ls == 0)),
            "hl_d_z_boot": round(hl_z, 4), "wilcoxon_p_z_boot": p_z,
            "med_z_L": round(float(pdf["z_L"].median()), 3), "med_z_S": round(float(pdf["z_S"].median()), 3),
            "hl_d_cv": round(hl_cv, 4), "wilcoxon_p_cv": p_cv,
            "hl_d_log10_jit_sum": round(hl_jit, 4), "wilcoxon_p_jit_sum": p_jit,
            "hl_d_log10_jit_m2": round(hodges_lehmann_paired(d_jm2), 4), "wilcoxon_p_jit_m2": p_jm2,
            "PASS_G3": pass_g3,
        }
        print(f"  [{label:26s}] N={n_p:2d} | sig2D: {out['med_sig2d_L']:.4f} vs {out['med_sig2d_S']:.4f} (HL={hl_ls:+.3f}, p={p_ls:.4f}) | z_boot HL={hl_z:+.3f} (p={p_z:.4f}) | CV HL={hl_cv:+.4f} (p={p_cv:.4f}) | jit_sum HL={hl_jit:+.3f} (p={p_jit:.4f}) | PASS_G3={pass_g3}", flush=True)
        return out

    matched = {
        "primary_34_pairs": eval_pairs(lock["cohorts"]["matched_primary_pairs_zero_gate_unsat_A"], "PRIMARY_34_ZG_A", "none"),
        "primary_excl_binary_like": eval_pairs(lock["cohorts"]["matched_primary_pairs_zero_gate_unsat_A"], "PRIMARY_EXCL_BIN", "binary_like"),
        "primary_excl_accel_only": eval_pairs(lock["cohorts"]["matched_primary_pairs_zero_gate_unsat_A"], "PRIMARY_EXCL_ACCEL", "accel_only"),
        "tight_13_pairs": eval_pairs(lock["cohorts"]["matched_tight_pairs_sens"], "TIGHT_13_ZG_A", "none"),
    }

    # 7. VERBATIM EVALUATION OF LOCKED 3-OUTCOME DECISION TABLE!
    st_lg = subpool_stats["UNGATED_LARGE_A_ZG"]
    st_xl = subpool_stats["UNGATED_XL_ANYQ_ZG"]
    g1_pass = bool(
        (st_lg["empirical_bootstrap"]["emp_p_stouffer_z"] < 0.005) and
        (st_lg["med_cv_dlpd_sum_vs_1d"] > 0.0) and
        (st_lg["wilcoxon_p_cv_sum_vs_1d"] < 0.01)
    )
    h1_prim = hier["G2_H1_primary_130_ZG_A"]["coefficients"]["log10_thetaR"]
    h1_nb = hier["G2_H1_primary_excl_binary_like"]["coefficients"]["log10_thetaR"]
    rho_2d = comp_spec["PRIMARY_ZG_A"]["sigma_2d_sky_mas"]["partial_spearman_rho"]
    rho_jit = comp_spec["PRIMARY_ZG_A"]["jit_sum_mas"]["partial_spearman_rho"]
    g2_pass = bool(
        (h1_prim["estimate"] > 0.0) and (h1_prim["p"] < 0.005) and
        (h1_nb["estimate"] > 0.0) and
        (rho_2d > rho_jit)
    )
    g3_pass = bool(matched["primary_34_pairs"]["PASS_G3"])

    if g1_pass and g2_pass and g3_pass:
        verdict = "PROMOTE_PASS"
    elif (not g1_pass) and (not g2_pass) and (h1_prim["p"] >= 0.05) and (not g3_pass) and (st_xl["med_cv_dlpd_sum_vs_1d"] <= 0.0):
        verdict = "NEGATIVE_NO_UNGATED_2D_SIGNAL"
    else:
        verdict = "INCONCLUSIVE_AMPLITUDE_ONLY"

    print("\n========================================================================", flush=True)
    print(f"LOCKED P3-V2 VERDICT (VERBATIM DECISION TABLE): {verdict}", flush=True)
    print(f"  G1_UNGATED_GEOM : {g1_pass} (emp_p_z={st_lg['empirical_bootstrap']['emp_p_stouffer_z']:.4f}, emp_p_lrt={st_lg['empirical_bootstrap']['emp_p_sum_lrt']:.4f}, med_CV={st_lg['med_cv_dlpd_sum_vs_1d']:+.4f}, p_CV={st_lg['wilcoxon_p_cv_sum_vs_1d']:.4f})", flush=True)
    print(f"  G2_UNGATED_SCALE: {g2_pass} (gamma={h1_prim['estimate']:+.3f} p={h1_prim['p']:.3e}; excl_bin={h1_nb['estimate']:+.3f}; partial_rho 2D={rho_2d:+.3f} vs jit={rho_jit:+.3f})", flush=True)
    print(f"  G3_UNGATED_MATCH: {g3_pass} (HL_logsig={matched['primary_34_pairs']['hl_d_log10_sig2d']:+.3f} p={matched['primary_34_pairs']['wilcoxon_p_sig2d']:.4f}; HL_z={matched['primary_34_pairs']['hl_d_z_boot']:+.3f} p={matched['primary_34_pairs']['wilcoxon_p_z_boot']:.4f})", flush=True)
    print(f"  XL_ZERO_GATE    : N={st_xl['N']} (thR={st_xl['med_thetaR']:.3f}) | emp_p_z={st_xl['empirical_bootstrap']['emp_p_stouffer_z']:.4f} | med_CV={st_xl['med_cv_dlpd_sum_vs_1d']:+.4f} (p={st_xl['wilcoxon_p_cv_sum_vs_1d']:.4f})", flush=True)
    print("========================================================================", flush=True)

    summary = {
        "protocol_id": lock["protocol_id"],
        "lock_sha256_verified": actual_sha,
        "strictly_classical": True,
        "runtime_env": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "pandas": pd.__version__},
        "determinism_self_test": {"max_dreml": max_dreml, "max_dcv": max_dcv, "max_dboot": max_dboot, "max_chol_err": max_chol, "passed": True},
        "n_stars_analyzed": int(len(df)),
        "dropped_lt25_sids": dropped,
        "subpool_stats": subpool_stats,
        "large_A_excl_bin_emp_boot": emp_lg_nb,
        "large_A_excl_accel_emp_boot": emp_lg_na,
        "hierarchical_profile_reml": hier,
        "component_specificity": comp_spec,
        "matched_pairs": matched,
        "gates": {"G1_UNGATED_GEOM": g1_pass, "G2_UNGATED_SCALE": g2_pass, "G3_UNGATED_MATCH": g3_pass},
        "LOCKED_VERDICT": verdict,
    }
    out_json = os.path.join(OUT, "05_locked_p3v2_results.json")
    open(out_json, "w", encoding="utf-8").write(json.dumps(summary, indent=2))
    print(f"\nSAVED {out_json} (total runtime {time.time()-t0:.1f}s)!", flush=True)
