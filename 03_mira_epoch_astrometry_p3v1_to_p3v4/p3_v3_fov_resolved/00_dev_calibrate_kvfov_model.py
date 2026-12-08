"""
00_dev_calibrate_kvfov_model.py
DEVELOPMENT / CALIBRATION ONLY — RUNS STRICTLY ON ARCHIVED P3-v1 (266) + P3-v2 (155) STARS
(ALL 463 PRIOR STARS ARE 100% EXCLUDED FROM P3-v3!).

Tests the exact transit-level generative covariance model fixing ALL P3-v2 audit findings:
  1. Exact 8p Gaia fixed effects: 5p + 2p acceleration + bare colour_factor_al (6th param!).
  2. Nuisance basis: dC*cf_al, dC, dC^2*cf_al, dG, dG^2, dG*sin/cos, dC*sin/cos,
     fov_sign, fov_sign*dC, fov_sign*dG, active gate indicators (prior sigma_beta = 0.5 mas).
  3. EXACT visit-level PFOV-FFOV random-effect covariance kernel:
       K_vfov = sum_{v=1}^V u_v u_v^T,   (u_v)_i = +1 if i in visit v & PFOV, -1 if FFOV, 0 else,
     with scalar hyperparameter sigma_fov >= 0!
     -> Analytically absorbs the -24 sigma visit-specific opposite-sign PFOV-FFOV oscillation
        while preserving ALL n ~ 70 transits, exact 2D-sky GP, and exact nested hierarchy:
          M2_FOV (j, s_fov) < M3_1D_FOV (A1, l1, j, s_fov) < M3_SUM_FOV (A1, l1, A2, l2, j, s_fov)!
  4. EXACT ZERO-AMPLITUDE NESTING: null M3_1D_FOV has A2 == 0.0 literally (NOT 0.003 fallback!).
  5. Evaluates calibration on compact control RED_CEPHEID (N=61), FAR_MIRA (N=75), NEAR_MIRA (N=99),
     UNGATED_SMALL_A (N=69), UNGATED_LARGE_A (N=61), UNGATED_XL (N=16) + 5-fold joint CV!
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_CBWR"] = "COMPATIBLE"

import json, math, time, warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize
from scipy import stats

warnings.filterwarnings("ignore")

P3V1 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched"
P3V2 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
os.makedirs(P3V3, exist_ok=True)

NUIS_PRIOR_VAR = 0.25
GATE_THRS = (7.5, 8.8, 10.0, 11.0, 12.0)


def matern32_corr(dt, ell):
    r = (math.sqrt(3.0) / ell) * dt
    return (1.0 + r) * np.exp(-r)


def build_kvfov_matrix(td, fov_sign, gap_days=2.0):
    """Exact PSD visit-level PFOV-FFOV random-effect kernel K_vfov = sum_v u_v u_v^T."""
    n = len(td)
    K = np.zeros((n, n), dtype=float)
    cur = [0]
    visits = []
    for i in range(1, n):
        if td[i] - td[cur[0]] <= gap_days:
            cur.append(i)
        else:
            visits.append(cur); cur = [i]
    visits.append(cur)
    for v in visits:
        vi = np.array(v, dtype=int)
        u = fov_sign[vi]
        K[np.ix_(vi, vi)] = np.outer(u, u)
    return K


def build_design_8p_fov(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_sign, tr_mask=None):
    """Exact 8p Gaia fixed effects (5p + 2p accel + bare cf_al) + chromatic/FOV/VIM/gate nuisances."""
    n = len(td)
    if tr_mask is None:
        tr_mask = np.ones(n, dtype=bool)
    s = np.sin(psi); c = np.cos(psi)
    # Standardize cf_al slightly only for numerical conditioning? No, cf_al is already O(1), center on tr_mask!
    cf_c = cf_al - float(np.mean(cf_al[tr_mask]))
    X_fix = np.column_stack([s, c, pf, ty * s, ty * c, 0.5 * (ty ** 2) * s, 0.5 * (ty ** 2) * c, cf_c])

    med_g = float(np.median(g_ep[tr_mask]))
    med_c = float(np.median(bprp_ep[tr_mask]))
    dG = g_ep - med_g
    dC = bprp_ep - med_c

    raw_cols = [
        dC * cf_al, dC, (dC ** 2) * cf_al,
        dG, dG ** 2,
        dG * s, dG * c, dC * s, dC * c,
        fov_sign, fov_sign * dC, fov_sign * dG,
    ]
    n_tr = int(np.sum(tr_mask))
    for thr in GATE_THRS:
        ind_tr = (g_ep[tr_mask] < thr).astype(float)
        if 5 <= int(np.sum(ind_tr)) <= n_tr - 5:
            raw_cols.append((g_ep < thr).astype(float))

    std_cols = []
    for col in raw_cols:
        mu = float(np.mean(col[tr_mask])); sd = float(np.std(col[tr_mask]))
        if sd > 1e-8:
            std_cols.append((col - mu) / sd)
    X_nuis = np.column_stack(std_cols) if std_cols else np.zeros((n, 0), dtype=float)
    return X_fix, X_nuis


def reml_details(y, X_fix, S):
    n, p = X_fix.shape
    cS = None
    for j in (0.0, 1e-10, 1e-8):
        try:
            cS = cho_factor(S if j == 0.0 else S + j * np.eye(n), lower=True, check_finite=False)
            break
        except np.linalg.LinAlgError:
            continue
    if cS is None: return None
    logdet_S = 2.0 * float(np.sum(np.log(np.diag(cS[0]))))
    Si_X = cho_solve(cS, X_fix, check_finite=False)
    Si_y = cho_solve(cS, y, check_finite=False)
    XtSiX = X_fix.T @ Si_X
    cX = None
    for jx in (0.0, 1e-12, 1e-10):
        try:
            cX = cho_factor(XtSiX if jx == 0.0 else XtSiX + jx * np.eye(p), lower=True, check_finite=False)
            break
        except np.linalg.LinAlgError:
            continue
    if cX is None: return None
    logdet_X = 2.0 * float(np.sum(np.log(np.diag(cX[0]))))
    beta = cho_solve(cX, X_fix.T @ Si_y, check_finite=False)
    r = y - X_fix @ beta
    quad = float(r @ cho_solve(cS, r, check_finite=False))
    ll = -0.5 * (quad + logdet_S + logdet_X + (n - p) * math.log(2.0 * math.pi))
    return ll, beta, cS, cX


def reml_ll_fov(y, X_fix, dt, C_ang, K_vfov, base_S, a1, l1, a2, l2, jit, sfov):
    n = len(y)
    S = base_S + (jit * jit) * np.eye(n)
    if sfov > 0.0:
        S = S + (sfov * sfov) * K_vfov
    if a1 > 0.0:
        S = S + (a1 * a1) * matern32_corr(dt, l1)
    if a2 > 0.0:
        S = S + (a2 * a2) * matern32_corr(dt, l2) * C_ang
    det = reml_details(y, X_fix, S)
    return -1e12 if det is None else det[0]


def fit_m2_fov(y, X_fix, K_vfov, base_S):
    s_y = max(float(np.std(y)), 0.02)
    bnds = [(math.log(0.003), math.log(5.0)), (math.log(0.001), math.log(5.0))]
    best = (-1e18, [math.log(s_y * 0.5), math.log(s_y * 0.5)])
    for lj in np.linspace(math.log(0.01), math.log(max(s_y, 0.2)), 4):
        for lf in np.linspace(math.log(0.005), math.log(max(s_y * 1.2, 0.2)), 4):
            v = reml_details(y, X_fix, base_S + math.exp(2*lj)*np.eye(len(y)) + math.exp(2*lf)*K_vfov)
            if v is not None and v[0] > best[0]:
                best = (v[0], [float(lj), float(lf)])
    r = minimize(lambda t: -(reml_details(y, X_fix, base_S + math.exp(2*t[0])*np.eye(len(y)) + math.exp(2*t[1])*K_vfov) or (-1e12,))[0],
                 x0=best[1], method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-12, "maxiter": 100})
    return float(-r.fun), [math.exp(float(r.x[0])), math.exp(float(r.x[1]))]


def fit_1d_fov(y, X_fix, dt, C_ang, K_vfov, base_S, j0, sf0, ell_max=600.0):
    """Exact M3_1D_FOV: A1 >= 0 (including explicit A1=0 boundary check!), ell1, jit, sfov."""
    ll_m2 = reml_ll_fov(y, X_fix, dt, C_ang, K_vfov, base_S, 0.0, 100.0, 0.0, 100.0, j0, sf0)
    best_ll = ll_m2
    best_p = [0.0, 120.0, j0, sf0]
    s_y = max(j0, 0.03)
    cands = []
    for a1 in (0.015, max(0.04, s_y * 0.5), max(0.10, s_y * 1.1)):
        for l1 in (35.0, 120.0, 350.0):
            v = reml_ll_fov(y, X_fix, dt, C_ang, K_vfov, base_S, a1, l1, 0.0, 100.0, max(0.005, j0 * 0.6), sf0)
            cands.append((v, [math.log(a1), math.log(l1), math.log(max(0.005, j0 * 0.6)), math.log(max(0.002, sf0))]))
    cands.sort(key=lambda x: x[0], reverse=True)
    bnds = [(math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(ell_max)), (math.log(0.003), math.log(5.0)), (math.log(0.001), math.log(5.0))]
    def obj(th):
        return -reml_ll_fov(y, X_fix, dt, C_ang, K_vfov, base_S, math.exp(th[0]), math.exp(th[1]), 0.0, 100.0, math.exp(th[2]), math.exp(th[3]))
    for _, x0 in cands[:3]:
        r = minimize(obj, x0=x0, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-11, "maxiter": 100})
        if float(-r.fun) > best_ll:
            best_ll = float(-r.fun); best_p = [math.exp(float(v)) for v in r.x]
    return best_ll, best_p


def fit_sum_fov(y, X_fix, dt, C_ang, K_vfov, base_S, p1d, ll_1d, ell_max=600.0):
    """Exact nested M3_SUM_FOV with EXPLICIT A2 == 0.0 exact null point (zero 0.003 fallback discrepancy!)."""
    best_ll = ll_1d
    best_p = [p1d[0], p1d[1], 0.0, 150.0, p1d[2], p1d[3]]  # EXACT A2 == 0.0!
    s_y = max(p1d[0], p1d[2], 0.03)
    cands = []
    for a2 in (0.015, max(0.05, s_y * 0.6), max(0.12, s_y * 1.1)):
        for l2 in (40.0, 150.0, 380.0):
            a1_0 = max(1e-4, p1d[0] * 0.4)
            j_0 = max(0.005, p1d[2] * 0.6)
            v = reml_ll_fov(y, X_fix, dt, C_ang, K_vfov, base_S, a1_0, p1d[1], a2, l2, j_0, p1d[3])
            cands.append((v, [math.log(a1_0), math.log(p1d[1]), math.log(a2), math.log(l2), math.log(j_0), math.log(max(0.002, p1d[3]))]))
    cands.sort(key=lambda x: x[0], reverse=True)
    bnds = [
        (math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(ell_max)),
        (math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(ell_max)),
        (math.log(0.003), math.log(5.0)), (math.log(0.001), math.log(5.0)),
    ]
    def obj(th):
        return -reml_ll_fov(y, X_fix, dt, C_ang, K_vfov, base_S, math.exp(th[0]), math.exp(th[1]), math.exp(th[2]), math.exp(th[3]), math.exp(th[4]), math.exp(th[5]))
    for _, x0 in cands[:3]:
        r = minimize(obj, x0=x0, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-11, "maxiter": 120})
        if float(-r.fun) > best_ll:
            best_ll = float(-r.fun); best_p = [math.exp(float(v)) for v in r.x]
    # Verify exact consistency of returned params and likelihood!
    ll_chk = reml_ll_fov(y, X_fix, dt, C_ang, K_vfov, base_S, *best_p)
    assert abs(ll_chk - best_ll) < 1e-6, f"Nesting consistency err: {ll_chk} vs {best_ll}"
    return best_ll, best_p


def cv_5fold_fov(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_s, n_folds=5):
    n = len(y)
    fold_ids = np.floor(np.arange(n) * n_folds / n).astype(int)
    lpds = {"m2": 0.0, "1d": 0.0, "sum": 0.0}
    dt_all = np.abs(td[:, None] - td[None, :])
    C_all = np.cos(psi[:, None] - psi[None, :])
    K_vf_all = build_kvfov_matrix(td, fov_s, gap_days=2.0)

    def eval_p(tr, te, X_fix, X_nuis, a1, l1, a2, l2, jit, sfov):
        n_te = int(np.sum(te))
        K = (NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T) if X_nuis.shape[1] > 0 else np.zeros((n, n))) + (sfov * sfov) * K_vf_all
        if a1 > 0: K = K + (a1 * a1) * matern32_corr(dt_all, l1)
        if a2 > 0: K = K + (a2 * a2) * matern32_corr(dt_all, l2) * C_all
        K[np.diag_indices(n)] += sig**2 + jit**2
        S_TT = K[np.ix_(tr, tr)]; S_sT = K[np.ix_(te, tr)]; S_ss = K[np.ix_(te, te)]
        det = reml_details(y[tr], X_fix[tr], S_TT)
        if det is None: return -1e6
        _, beta, cS, cX = det
        r_T = y[tr] - X_fix[tr] @ beta
        mu_s = X_fix[te] @ beta + S_sT @ cho_solve(cS, r_T, check_finite=False)
        H = X_fix[te] - S_sT @ cho_solve(cS, X_fix[tr], check_finite=False)
        V_s = S_ss - S_sT @ cho_solve(cS, S_sT.T, check_finite=False) + H @ cho_solve(cX, H.T, check_finite=False)
        V_s = 0.5 * (V_s + V_s.T)
        try:
            cV = cho_factor(V_s + 1e-10 * np.eye(n_te), lower=True, check_finite=False)
        except Exception: return -1e6
        diff = y[te] - mu_s
        return -0.5 * (float(diff @ cho_solve(cV, diff, check_finite=False)) + 2.0 * float(np.sum(np.log(np.diag(cV[0])))) + n_te * math.log(2.0 * math.pi))

    for f in range(n_folds):
        te = (fold_ids == f); tr = ~te
        if int(np.sum(tr)) < 18 or int(np.sum(te)) < 2: continue
        X_fix, X_nuis = build_design_8p_fov(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s, tr_mask=tr)
        dt_T = dt_all[np.ix_(tr, tr)]; C_T = C_all[np.ix_(tr, tr)]; Kvf_T = K_vf_all[np.ix_(tr, tr)]
        base_T = np.diag(sig[tr]**2) + (NUIS_PRIOR_VAR * (X_nuis[tr] @ X_nuis[tr].T) if X_nuis.shape[1] > 0 else 0.0)
        _, p2 = fit_m2_fov(y[tr], X_fix[tr], Kvf_T, base_T)
        ll1, p1 = fit_1d_fov(y[tr], X_fix[tr], dt_T, C_T, Kvf_T, base_T, p2[0], p2[1])
        _, ps = fit_sum_fov(y[tr], X_fix[tr], dt_T, C_T, Kvf_T, base_T, p1, ll1)
        lpds["m2"]  += eval_p(tr, te, X_fix, X_nuis, 0.0, 100.0, 0.0, 100.0, p2[0], p2[1])
        lpds["1d"]  += eval_p(tr, te, X_fix, X_nuis, p1[0], p1[1], 0.0, 100.0, p1[2], p1[3])
        lpds["sum"] += eval_p(tr, te, X_fix, X_nuis, ps[0], ps[1], ps[2], ps[3], ps[4], ps[5])
    return lpds


def eval_dev_star(task):
    sid, cohort, th_r, bprp, gd = task
    td, ty, psi, pf, y, sig = gd["td"], gd["ty"], gd["psi"], gd["pf"], gd["y"], gd["sig"]
    g_ep, bprp_ep, cf_al, fov_s = gd["g_ep"], gd["bprp_ep"], gd["cf_al"], gd["fov_s"]
    n = len(y)
    X_fix, X_nuis = build_design_8p_fov(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s)
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    K_vfov = build_kvfov_matrix(td, fov_s, gap_days=2.0)
    base_S = np.diag(sig**2) + (NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T) if X_nuis.shape[1] > 0 else 0.0)
    ll_m2, p_m2 = fit_m2_fov(y, X_fix, K_vfov, base_S)
    ll_1d, p_1d = fit_1d_fov(y, X_fix, dt, C_ang, K_vfov, base_S, p_m2[0], p_m2[1])
    ll_sum, p_sum = fit_sum_fov(y, X_fix, dt, C_ang, K_vfov, base_S, p_1d, ll_1d)
    lrt = max(0.0, 2.0 * (ll_sum - ll_1d))
    cv = cv_5fold_fov(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_s)
    # Matched-optimizer B=30 exact Cholesky bootstrap!
    S_1d = base_S + (p_1d[3]**2) * K_vfov + (p_1d[2]**2) * np.eye(n)
    if p_1d[0] > 0: S_1d = S_1d + (p_1d[0]**2) * matern32_corr(dt, p_1d[1])
    L_1d = np.linalg.cholesky(S_1d + 1e-10 * np.eye(n))
    rng = np.random.default_rng(20261208 + (int(sid) % 1000000007))
    bl = np.empty(30, dtype=float)
    for b in range(30):
        ys = L_1d @ rng.standard_normal(n)
        _, p2b = fit_m2_fov(ys, X_fix, K_vfov, base_S)
        l1b, p1b = fit_1d_fov(ys, X_fix, dt, C_ang, K_vfov, base_S, p2b[0], p2b[1])
        l2b, _ = fit_sum_fov(ys, X_fix, dt, C_ang, K_vfov, base_S, p1b, l1b)
        bl[b] = max(0.0, 2.0 * (l2b - l1b))
    ng = int(np.sum(bl > lrt + 1e-9)); ne = int(np.sum(np.abs(bl - lrt) <= 1e-9))
    p_boot = float((1 + ng + ne) / 31.0)
    z_mid = float(stats.norm.isf(min(max((0.5 + ng + 0.5 * ne) / 31.0, 1e-12), 1.0 - 1e-12)))
    return {
        "source_id": int(sid), "cohort": cohort, "theta_R": th_r, "bprp": bprp, "n_tr": n,
        "jit_m2": p_m2[0], "sfov_m2": p_m2[1], "jit_sum": p_sum[4], "sfov_sum": p_sum[5],
        "A1_al": p_sum[0], "sigma_2d_sky": math.sqrt(2.0) * p_sum[2],
        "lrt": lrt, "p_boot": p_boot, "z_mid": z_mid,
        "boot_frac_zero": float(np.mean(bl <= 1e-9)),
        "cv_sum_vs_1d": float(cv["sum"] - cv["1d"]),
        "cv_sum_vs_m2": float(cv["sum"] - cv["m2"]),
    }, bl


if __name__ == "__main__":
    t0 = time.time()
    # Load archived dev stars from P3-v1 and P3-v2 (strictly EXCLUDED from P3-v3!)
    d1 = pd.read_parquet(os.path.join(P3V1, "06_per_star_reml_cv_bootstrap.parquet"))
    tr1 = pd.read_parquet(os.path.join(P3V1, "05_locked_merged_transits.parquet"))
    d2 = pd.read_parquet(os.path.join(P3V2, "05_per_star_ungated.parquet"))
    tr2 = pd.read_parquet(os.path.join(P3V2, "04_ungated_merged_transits.parquet"))
    lock2 = json.loads(open(os.path.join(P3V2, "P3_V2_UNGATED_PREREG_LOCK.json")).read())
    prim2 = set(int(s) for s in lock2["cohorts"]["primary_zero_gate_unsat_A_sids"])
    xl2 = set(int(s) for s in lock2["cohorts"]["ungated_XL_zero_gate_sids"])

    tasks = []
    # P3-v1 cohorts
    d1_idx = d1.set_index("source_id")
    for sid, grp in tr1.groupby("source_id"):
        sid = int(sid)
        if sid not in d1_idx.index or len(grp) < 25: continue
        r = d1_idx.loc[sid]
        if r["pool"] not in ("RED_CEPHEID", "FAR_MIRA", "NEAR_MIRA"): continue
        grp = grp.sort_values("t_days_2010")
        fov_s = 1.0 - 2.0 * (((grp["transit_id"].to_numpy(np.int64) >> 15) & 0x03) == 1).astype(float)
        tasks.append((sid, "DEV_V1_" + str(r["pool"]), float(r["theta_R_2mass"]), float(r["med_bprp_ep"]), {
            "td": grp["t_days_2010"].to_numpy(float), "ty": grp["t_yr_2017_5"].to_numpy(float),
            "psi": grp["psi_rad"].to_numpy(float), "pf": grp["pf"].to_numpy(float),
            "y": grp["y"].to_numpy(float), "sig": grp["sig"].to_numpy(float),
            "g_ep": grp["g_ep"].to_numpy(float), "bprp_ep": grp["bprp_ep"].to_numpy(float),
            "cf_al": grp["colour_factor_al"].to_numpy(float), "fov_s": fov_s,
        }))
    # P3-v2 zero-gate cohorts
    d2_idx = d2.set_index("source_id")
    for sid, grp in tr2.groupby("source_id"):
        sid = int(sid)
        if sid not in (prim2 | xl2) or len(grp) < 25: continue
        r = d2_idx.loc[sid]
        grp = grp.sort_values("t_days_2010")
        fov_s = 1.0 - 2.0 * (((grp["transit_id"].to_numpy(np.int64) >> 15) & 0x03) == 1).astype(float)
        tasks.append((sid, "DEV_V2_" + str(r["subpool"]), float(r["theta_R_2mass"]), float(r["med_bprp_ep"]), {
            "td": grp["t_days_2010"].to_numpy(float), "ty": grp["t_yr_2017_5"].to_numpy(float),
            "psi": grp["psi_rad"].to_numpy(float), "pf": grp["pf"].to_numpy(float),
            "y": grp["y"].to_numpy(float), "sig": grp["sig"].to_numpy(float),
            "g_ep": grp["g_ep"].to_numpy(float), "bprp_ep": grp["bprp_ep"].to_numpy(float),
            "cf_al": grp["colour_factor_al"].to_numpy(float), "fov_s": fov_s,
        }))

    print(f"Running DEV calibration of exact K_visit_FOV + 8p (cf_al) model on {len(tasks)} archived dev stars (12 cores)...", flush=True)
    recs = []; boot_m = {}; done = 0
    with ProcessPoolExecutor(max_workers=12) as ex:
        for f in as_completed([ex.submit(eval_dev_star, t) for t in tasks]):
            rec, bl = f.result()
            recs.append(rec); boot_m[rec["source_id"]] = bl; done += 1
            if done % 60 == 0 or done == len(tasks):
                print(f"  done {done:3d}/{len(tasks)} ({time.time()-t0:.1f}s)", flush=True)

    res_df = pd.DataFrame(recs)
    res_df.to_parquet(os.path.join(P3V3, "00_dev_kvfov_calibration.parquet"), index=False)

    print("\n=== DEV CALIBRATION RESULTS: EXACT TRANSIT-LEVEL K_visit_FOV + 8p (cf_al) MODEL ===", flush=True)
    for coh in ["DEV_V1_RED_CEPHEID", "DEV_V1_FAR_MIRA", "DEV_V1_NEAR_MIRA", "DEV_V2_UNGATED_SMALL_A", "DEV_V2_UNGATED_LARGE_A", "DEV_V2_UNGATED_XL_ANYQ"]:
        sub = res_df[res_df["cohort"] == coh]
        # Empirical combined bootstrap Z (LOO over B=30, 10k MC)
        N = len(sub); obs_l = sub["lrt"].to_numpy(float); bmat = np.vstack([boot_m[int(s)] for s in sub["source_id"]])
        B = bmat.shape[1]
        obs_z = sub["z_mid"].to_numpy(float); obs_st = float(np.sum(obs_z) / math.sqrt(N))
        nz = np.empty((N, B))
        for i in range(N):
            row = bmat[i]; diff = row[None, :] - row[:, None]
            pm = np.clip((0.5 + np.sum(diff > 1e-9, axis=1) + 0.5 * (np.sum(np.abs(diff) <= 1e-9, axis=1) - 1)) / float(B), 1e-12, 1.0 - 1e-12)
            nz[i] = stats.norm.isf(pm)
        rng = np.random.default_rng(42)
        idx = rng.integers(0, B, size=(N, 10000)); rr = np.arange(N)[:, None]
        mc_z = np.sum(nz[rr, idx], axis=0) / math.sqrt(N)
        mc_l = np.sum(bmat[rr, idx], axis=0)
        ep_z = float((1 + np.sum(mc_z >= obs_st - 1e-12)) / 10001)
        ep_l = float((1 + np.sum(mc_l >= np.sum(obs_l) - 1e-12)) / 10001)
        Z_emp = float((obs_st - np.mean(mc_z)) / max(np.std(mc_z, ddof=1), 1e-9))
        p_cv = float(stats.wilcoxon(sub["cv_sum_vs_1d"]).pvalue) if np.any(sub["cv_sum_vs_1d"] != 0) else 1.0
        print(f"  [{coh:22s}] N={N:2d} | thR={sub['theta_R'].median():.2f} | sfov={sub['sfov_sum'].median():.3f} jit={sub['jit_sum'].median():.3f} A1={sub['A1_al'].median():.3f} sig2D={sub['sigma_2d_sky'].median():.4f} | f0_obs={100*(sub['lrt']<=1e-9).mean():.0f}% (boot={100*sub['boot_frac_zero'].mean():.0f}%) | p<.05={int((sub['p_boot']<0.05).sum()):2d}/{N:2d} | Z_emp={Z_emp:+5.2f} (p_z={ep_z:.4f}, p_lrt={ep_l:.4f}) | CV_med={sub['cv_sum_vs_1d'].median():+.4f} (p={p_cv:.4f})", flush=True)
    # Also check NEAR_MIRA theta_R >= 2.0 mas & FAR_MIRA vs NEAR_MIRA & SMALL_A vs LARGE_A
    nm2 = res_df[(res_df["cohort"] == "DEV_V1_NEAR_MIRA") & (res_df["theta_R"] >= 2.0)]
    print(f"\n  [DEV_V1 NEAR_MIRA thR>=2.0] N={len(nm2)} | sig2D={nm2['sigma_2d_sky'].median():.4f} (sig/thR={(nm2['sigma_2d_sky']/nm2['theta_R']).median():.4f}) | p<.05={int((nm2['p_boot']<0.05).sum())}/{len(nm2)} | CV_med={nm2['cv_sum_vs_1d'].median():+.4f} (p={stats.wilcoxon(nm2['cv_sum_vs_1d']).pvalue:.4f})", flush=True)
    v2_prim = res_df[res_df["cohort"].isin(["DEV_V2_UNGATED_SMALL_A", "DEV_V2_UNGATED_LARGE_A"])]
    print(f"  [DEV_V2 PRIMARY 130 raw rho] sig2D vs thR = {stats.spearmanr(v2_prim['theta_R'], v2_prim['sigma_2d_sky']).statistic:+.3f} (p={stats.spearmanr(v2_prim['theta_R'], v2_prim['sigma_2d_sky']).pvalue:.2e}) | jit_sum vs thR = {stats.spearmanr(v2_prim['theta_R'], v2_prim['jit_sum']).statistic:+.3f} | sfov vs thR = {stats.spearmanr(v2_prim['theta_R'], v2_prim['sfov_sum']).statistic:+.3f}", flush=True)
    print(f"DONE DEV CALIBRATION in {time.time()-t0:.1f}s!", flush=True)
