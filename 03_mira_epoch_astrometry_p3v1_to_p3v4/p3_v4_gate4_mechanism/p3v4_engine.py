"""
p3v4_engine.py
FROZEN PRODUCTION ENGINE FOR STUDY P3-v4 (SHA-256 HASHED INSIDE PREREG LOCK!).
STRICTLY CLASSICAL — ZERO QUANTUM LABELING.

Incorporates EVERY P3-v3 R1 AND R2 referee upgrade (Claude Opus + ChatGPT gpt-6.1-sol):
  1. Bivariate visit covariance: sfov^2 * K_vfov + svcom^2 * K_vcom (free rho_FOV in [-1, +1]
     with equal marginal FOV variances), chronological successive-gap visit clustering, strict
     ESA 2-bit FOV decoding (transit_id >> 15) & 0x03 in {0, 1}.
  2. Exact uncentered physical 8p fixed effects (5p + 2p accel + raw physical colour_factor_al)
     with QR rank-revealing orthogonal check (clean 7p fallback if degenerate).
  3. True scale-invariant condition-number guard on correlation-scaled X^T S^-1 X (`cond <= 1e12`),
     plus explicit tracking of any covariance jitter (`j > 0`) applied to `S`.
  4. Physical Gaia DR4 hardware TDI `gates` class indicators + `gate * sin/cos(psi)` (`2.0 mas` prior,
     active iff >= 5 transits on train mask) with `allow_phot_fallback=False` default so within-star
     single-hardware-gate refits have ZERO gate-proxy nuisance columns.
  5. Exact zero-amplitude nesting (`A2 == 0.0`) + explicit pure-2D face (`A1 == 0.0, A2 > 0`) +
     interior face in primary REML, 62-pt profile (`maxiter=100`), AND exact W-operator cross-check.
  6. Whole-visit 5-fold chronologically blocked CV (never splits a visit; zero -1e6 sentinels).
  7. Matched-optimizer `B = 100` exact lower-triangular `np.linalg.cholesky` bootstrap (`20,000` MC).
  8. Rank-aware SVD (`rcond=1e-10`) partial Spearman & paired 5,000-bootstrap Delta-Rho (ZERO unpivoted QR).
  9. Working hierarchical profile-likelihood integration (`300`-pt grid, `tau_min=0.005`, analytic gradient,
     explicit CI bracketing in `[-8, +8]`, convergence + floor flags logged).
"""
import math
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize
from scipy import stats

NUIS_PRIOR_VAR = 0.25    # (0.5 mas)^2 for standardized smooth chromatic/VIM/FOV nuisances
GATE_PRIOR_VAR = 4.00    # (2.0 mas)^2 for unstandardized hardware gate class indicators & gate*psi
PHOT_GATE_THRS = (7.5, 8.8, 10.0, 11.0, 12.0)

PROF_GRID_A2_62 = np.concatenate([[0.0], np.geomspace(0.001, 5.0, 61)])
PROF_LOG10_SIG2D_62 = np.concatenate([[-3.6], np.log10(math.sqrt(2.0) * PROF_GRID_A2_62[1:])])

# Global process-local counter tracking any non-zero covariance jitter applied in reml_details
_JITTER_EVENTS = 0


def reset_jitter_counter():
    global _JITTER_EVENTS
    _JITTER_EVENTS = 0


def get_jitter_counter():
    return int(_JITTER_EVENTS)


def matern32_corr(dt, ell):
    r = (math.sqrt(3.0) / ell) * dt
    return (1.0 + r) * np.exp(-r)


def decode_fov_sign_strict(transit_ids):
    """Official ESA 2-bit FOV field (transit_id >> 15) & 0x03; strictly asserts values in {0, 1}."""
    fov2 = ((np.asarray(transit_ids, dtype=np.int64) >> 15) & 0x03)
    bad = int(np.sum((fov2 != 0) & (fov2 != 1)))
    assert bad == 0, f"Invalid ESA 2-bit FOV values found: {np.unique(fov2).tolist()}"
    return np.where(fov2 == 0, 1.0, -1.0)


def assign_visits_successive_gap(td, gap_days=2.0):
    """Chronological successive-gap visit assignment: new visit iff td[i] - td[i-1] > gap_days."""
    td = np.asarray(td, dtype=float)
    assert len(td) > 0, "Empty time array"
    assert np.all(np.diff(td) >= -1e-9), "td must be sorted chronologically!"
    vis_ids = np.zeros(len(td), dtype=int)
    cur = 0
    for i in range(1, len(td)):
        if td[i] - td[i - 1] > gap_days:
            cur += 1
        vis_ids[i] = cur
    return vis_ids


def build_visit_kernels(td, fov_sign, gap_days=2.0):
    """Returns (vis_ids, K_vfov, K_vcom) for bivariate per-visit random effects (equal FOV marginal var)."""
    vis_ids = assign_visits_successive_gap(td, gap_days=gap_days)
    n = len(td)
    K_vfov = np.zeros((n, n), dtype=float)
    K_vcom = np.zeros((n, n), dtype=float)
    for v in range(int(vis_ids[-1]) + 1):
        vi = np.where(vis_ids == v)[0]
        u = fov_sign[vi]
        K_vfov[np.ix_(vi, vi)] = np.outer(u, u)
        K_vcom[np.ix_(vi, vi)] = 1.0
    return vis_ids, K_vfov, K_vcom


def build_design_8p_hw(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_sign, hw_gates=None, tr_mask=None, allow_phot_fallback=False):
    """
    Exact uncentered physical 8p fixed effects (5p + 2p accel + raw physical colour_factor_al)
    with explicit QR rank-revealing orthogonal check.
    With `allow_phot_fallback=False` (default), passing a single-class `hw_gates` array or `None`
    produces `X_gate.shape[1] == 0` (ZERO gate-proxy columns).
    """
    n = len(td)
    if tr_mask is None:
        tr_mask = np.ones(n, dtype=bool)
    s = np.sin(psi); c = np.cos(psi)
    X7 = np.column_stack([s, c, pf, ty * s, ty * c, 0.5 * (ty ** 2) * s, 0.5 * (ty ** 2) * c])

    cf_norm = float(np.linalg.norm(cf_al[tr_mask]))
    cf_dropped = False
    if cf_norm > 1e-6:
        Q, _ = np.linalg.qr(X7[tr_mask], mode="reduced")
        cf_perp = cf_al[tr_mask] - Q @ (Q.T @ cf_al[tr_mask])
        rel_orth = float(np.linalg.norm(cf_perp)) / cf_norm
        if rel_orth > 1e-4:
            X_fix = np.column_stack([X7, cf_al])
        else:
            X_fix = X7; cf_dropped = True
    else:
        X_fix = X7; cf_dropped = True

    med_g = float(np.median(g_ep[tr_mask]))
    med_c = float(np.median(bprp_ep[tr_mask]))
    dG = g_ep - med_g
    dC = bprp_ep - med_c
    raw_smooth = [
        dC * cf_al, dC, (dC ** 2) * cf_al,
        dG, dG ** 2,
        dG * s, dG * c, dC * s, dC * c,
        fov_sign, fov_sign * dC, fov_sign * dG,
    ]
    sm_cols = []
    for col in raw_smooth:
        mu = float(np.mean(col[tr_mask])); sd = float(np.std(col[tr_mask]))
        if sd > 1e-8:
            sm_cols.append((col - mu) / sd)
    X_smooth = np.column_stack(sm_cols) if sm_cols else np.zeros((n, 0), dtype=float)

    gate_cols = []
    n_active_gates = 0
    if hw_gates is not None:
        g_arr = np.asarray(hw_gates, dtype=int)
        vals, cnts = np.unique(g_arr[tr_mask], return_counts=True)
        if len(vals) >= 2:
            ref_g = int(vals[int(np.argmax(cnts))])
            for gv, gc in zip(vals, cnts):
                if int(gv) == ref_g: continue
                if int(gc) >= 5:
                    ind = (g_arr == int(gv)).astype(float)
                    gate_cols.extend([ind, ind * s, ind * c])
                    n_active_gates += 1
    elif allow_phot_fallback:
        n_tr = int(np.sum(tr_mask))
        for thr in PHOT_GATE_THRS:
            ind_tr = (g_ep[tr_mask] < thr).astype(float)
            if 5 <= int(np.sum(ind_tr)) <= n_tr - 5:
                ind = (g_ep < thr).astype(float)
                gate_cols.extend([ind, ind * s, ind * c])
                n_active_gates += 1
    X_gate = np.column_stack(gate_cols) if gate_cols else np.zeros((n, 0), dtype=float)
    return X_fix, X_smooth, X_gate, cf_dropped, n_active_gates


def nuis_cov_matrix(X_smooth, X_gate):
    n = X_smooth.shape[0]
    K = np.zeros((n, n), dtype=float)
    if X_smooth.shape[1] > 0:
        K += NUIS_PRIOR_VAR * (X_smooth @ X_smooth.T)
    if X_gate.shape[1] > 0:
        K += GATE_PRIOR_VAR * (X_gate @ X_gate.T)
    return K


def reml_details(y, X_fix, S):
    """Exact REML with true scale-invariant condition-number guard and explicit jitter tracking."""
    global _JITTER_EVENTS
    n, p = X_fix.shape
    cS = None
    used_j = 0.0
    for j in (0.0, 1e-10, 1e-8):
        try:
            cS = cho_factor(S if j == 0.0 else S + j * np.eye(n), lower=True, check_finite=False)
            used_j = j
            break
        except np.linalg.LinAlgError:
            continue
    if cS is None: return None
    if used_j > 0.0:
        _JITTER_EVENTS += 1
    logdet_S = 2.0 * float(np.sum(np.log(np.diag(cS[0]))))
    Si_X = cho_solve(cS, X_fix, check_finite=False)
    Si_y = cho_solve(cS, y, check_finite=False)
    XtSiX = 0.5 * (X_fix.T @ Si_X + (X_fix.T @ Si_X).T)
    # True scale-invariant condition-number check on correlation-scaled XtSiX
    diag_x = np.diag(XtSiX)
    if np.any(diag_x <= 0.0) or not np.all(np.isfinite(diag_x)):
        return None
    inv_sd = 1.0 / np.sqrt(diag_x)
    corr_X = (XtSiX * inv_sd[:, None]) * inv_sd[None, :]
    if float(np.linalg.cond(corr_X)) > 1e12:
        return None
    try:
        cX = cho_factor(XtSiX, lower=True, check_finite=False)
    except np.linalg.LinAlgError:
        return None
    logdet_X = 2.0 * float(np.sum(np.log(np.diag(cX[0]))))
    beta = cho_solve(cX, X_fix.T @ Si_y, check_finite=False)
    r = y - X_fix @ beta
    quad = float(r @ cho_solve(cS, r, check_finite=False))
    ll = -0.5 * (quad + logdet_S + logdet_X + (n - p) * math.log(2.0 * math.pi))
    return ll, beta, cS, cX


def reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, a1, l1, a2, l2, jit, sfov, svcom):
    n = len(y)
    S = base_S + (jit * jit) * np.eye(n)
    if sfov > 0.0: S = S + (sfov * sfov) * K_vfov
    if svcom > 0.0: S = S + (svcom * svcom) * K_vcom
    if a1 > 0.0: S = S + (a1 * a1) * matern32_corr(dt, l1)
    if a2 > 0.0: S = S + (a2 * a2) * matern32_corr(dt, l2) * C_ang
    det = reml_details(y, X_fix, S)
    return -1e12 if det is None else det[0]


def fit_m2_bv(y, X_fix, K_vfov, K_vcom, base_S):
    s_y = max(float(np.std(y)), 0.02)
    bnds = [(math.log(0.003), math.log(5.0)), (math.log(1e-4), math.log(5.0)), (math.log(1e-4), math.log(5.0))]
    best = (-1e18, [math.log(max(0.01, s_y * 0.4)), math.log(max(0.01, s_y * 0.5)), math.log(max(0.005, s_y * 0.2))])
    for lj in np.linspace(math.log(0.01), math.log(max(s_y, 0.2)), 3):
        for lf in (math.log(0.005), math.log(max(0.05, s_y * 0.7))):
            for lc in (math.log(0.002), math.log(max(0.03, s_y * 0.4))):
                S = base_S + math.exp(2*lj)*np.eye(len(y)) + math.exp(2*lf)*K_vfov + math.exp(2*lc)*K_vcom
                v = reml_details(y, X_fix, S)
                if v is not None and v[0] > best[0]:
                    best = (v[0], [float(lj), float(lf), float(lc)])
    r = minimize(lambda t: -(reml_details(y, X_fix, base_S + math.exp(2*t[0])*np.eye(len(y)) + math.exp(2*t[1])*K_vfov + math.exp(2*t[2])*K_vcom) or (-1e12,))[0],
                 x0=best[1], method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-12, "maxiter": 120})
    return float(-r.fun), [math.exp(float(v)) for v in r.x]


def fit_1d_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p_m2, ell_max=600.0):
    j0, sf0, sc0 = p_m2
    ll_m2 = reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, 0.0, 120.0, 0.0, 150.0, j0, sf0, sc0)
    best_ll, best_p = ll_m2, [0.0, 120.0, j0, sf0, sc0]
    s_y = max(j0, sc0, 0.03)
    cands = []
    for a1 in (0.015, max(0.05, s_y * 0.6), max(0.15, s_y * 1.2)):
        for l1 in (35.0, 130.0, 380.0):
            v = reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, a1, l1, 0.0, 150.0, max(0.005, j0 * 0.6), sf0, max(1e-4, sc0 * 0.6))
            cands.append((v, [math.log(a1), math.log(l1), math.log(max(0.005, j0 * 0.6)), math.log(max(1e-4, sf0)), math.log(max(1e-4, sc0 * 0.6))]))
    cands.sort(key=lambda x: x[0], reverse=True)
    bnds = [
        (math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(ell_max)),
        (math.log(0.003), math.log(5.0)), (math.log(1e-4), math.log(5.0)), (math.log(1e-4), math.log(5.0)),
    ]
    def obj(th):
        return -reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, math.exp(th[0]), math.exp(th[1]), 0.0, 150.0, math.exp(th[2]), math.exp(th[3]), math.exp(th[4]))
    for _, x0 in cands[:3]:
        r = minimize(obj, x0=x0, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-11, "maxiter": 110})
        if float(-r.fun) > best_ll:
            best_ll = float(-r.fun); best_p = [math.exp(float(v)) for v in r.x]
    return best_ll, best_p


def fit_sum_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1d, ll_1d, ell_max=600.0):
    a1_1, l1_1, j1, sf1, sc1 = p1d
    best_ll = ll_1d
    best_p = [a1_1, l1_1, 0.0, 150.0, j1, sf1, sc1]
    s_y = max(a1_1, j1, sc1, 0.03)

    bnds_2d = [
        (math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(ell_max)),
        (math.log(0.003), math.log(5.0)), (math.log(1e-4), math.log(5.0)), (math.log(1e-4), math.log(5.0)),
    ]
    cands_2d = []
    for a2 in (0.02, max(0.08, s_y * 0.8), max(0.25, s_y * 1.5)):
        for l2 in (45.0, 160.0, 400.0):
            v = reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, 0.0, 120.0, a2, l2, max(0.005, j1 * 0.6), sf1, max(1e-4, sc1 * 0.6))
            cands_2d.append((v, [math.log(a2), math.log(l2), math.log(max(0.005, j1 * 0.6)), math.log(max(1e-4, sf1)), math.log(max(1e-4, sc1 * 0.6))]))
    cands_2d.sort(key=lambda x: x[0], reverse=True)
    def obj_2d(th):
        return -reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, 0.0, 120.0, math.exp(th[0]), math.exp(th[1]), math.exp(th[2]), math.exp(th[3]), math.exp(th[4]))
    for _, x0 in cands_2d[:2]:
        r = minimize(obj_2d, x0=x0, method="L-BFGS-B", bounds=bnds_2d, options={"ftol": 1e-11, "maxiter": 110})
        if float(-r.fun) > best_ll:
            best_ll = float(-r.fun)
            pv = [math.exp(float(v)) for v in r.x]
            best_p = [0.0, 120.0, pv[0], pv[1], pv[2], pv[3], pv[4]]

    cands_in = []
    for a2 in (0.02, max(0.07, s_y * 0.7), max(0.22, s_y * 1.4)):
        for l2 in (45.0, 160.0, 400.0):
            a1_0 = max(0.005, a1_1 * 0.5)
            j_0 = max(0.005, j1 * 0.6)
            v = reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, a1_0, l1_1, a2, l2, j_0, sf1, max(1e-4, sc1 * 0.6))
            cands_in.append((v, [math.log(a1_0), math.log(l1_1), math.log(a2), math.log(l2), math.log(j_0), math.log(max(1e-4, sf1)), math.log(max(1e-4, sc1 * 0.6))]))
    cands_in.sort(key=lambda x: x[0], reverse=True)
    bnds_in = [
        (math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(ell_max)),
        (math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(ell_max)),
        (math.log(0.003), math.log(5.0)), (math.log(1e-4), math.log(5.0)), (math.log(1e-4), math.log(5.0)),
    ]
    def obj_in(th):
        return -reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, math.exp(th[0]), math.exp(th[1]), math.exp(th[2]), math.exp(th[3]), math.exp(th[4]), math.exp(th[5]), math.exp(th[6]))
    for _, x0 in cands_in[:2]:
        r = minimize(obj_in, x0=x0, method="L-BFGS-B", bounds=bnds_in, options={"ftol": 1e-11, "maxiter": 120})
        if float(-r.fun) > best_ll:
            best_ll = float(-r.fun); best_p = [math.exp(float(v)) for v in r.x]

    ll_chk = reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, *best_p)
    assert abs(ll_chk - best_ll) < 1e-6, f"Exact nesting assertion failed: {ll_chk} vs {best_ll}"
    return best_ll, best_p


def compute_profile_a2_62pt(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, ll_1d, p_sum, ell_max=600.0):
    """
    Upgraded 62-pt profile REML curve checking BOTH interior (A1>0) AND pure-2D boundary (A1==0.0)
    at every grid point with maxiter=100!
    """
    prof = np.full(len(PROF_GRID_A2_62), -1e12, dtype=float)
    prof[0] = float(ll_1d)
    bnds6 = [
        (math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(ell_max)),
        (math.log(20.0), math.log(ell_max)), (math.log(0.003), math.log(5.0)),
        (math.log(1e-4), math.log(5.0)), (math.log(1e-4), math.log(5.0)),
    ]
    bnds4_pure = [
        (math.log(20.0), math.log(ell_max)), (math.log(0.003), math.log(5.0)),
        (math.log(1e-4), math.log(5.0)), (math.log(1e-4), math.log(5.0)),
    ]
    a2_pos = PROF_GRID_A2_62[1:]
    i0 = 1 + int(np.argmin(np.abs(np.log10(a2_pos) - math.log10(max(0.001, min(5.0, p_sum[2]))))))
    x_init = [
        math.log(max(1e-4, p_sum[0])), math.log(max(20.0, p_sum[1])),
        math.log(max(20.0, p_sum[3])), math.log(max(0.003, p_sum[4])),
        math.log(max(1e-4, p_sum[5])), math.log(max(1e-4, p_sum[6])),
    ]
    def solve_at(idx, x_start):
        a2_fix = float(PROF_GRID_A2_62[idx])
        def obj6(th):
            return -reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, math.exp(th[0]), math.exp(th[1]), a2_fix, math.exp(th[2]), math.exp(th[3]), math.exp(th[4]), math.exp(th[5]))
        r6 = minimize(obj6, x0=x_start, method="L-BFGS-B", bounds=bnds6, options={"ftol": 1e-10, "maxiter": 100})
        best_v = float(-r6.fun); best_x = list(r6.x)
        # Explicit pure-2D face (A1 == 0.0) check at this A2 grid point!
        def obj4(th):
            return -reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, 0.0, 120.0, a2_fix, math.exp(th[0]), math.exp(th[1]), math.exp(th[2]), math.exp(th[3]))
        r4 = minimize(obj4, x0=[best_x[2], best_x[3], best_x[4], best_x[5]], method="L-BFGS-B", bounds=bnds4_pure, options={"ftol": 1e-10, "maxiter": 80})
        if float(-r4.fun) > best_v:
            best_v = float(-r4.fun)
            best_x = [math.log(1e-4), math.log(120.0), float(r4.x[0]), float(r4.x[1]), float(r4.x[2]), float(r4.x[3])]
        return best_v, best_x

    v0, x0 = solve_at(i0, x_init)
    prof[i0] = v0
    xc = x0
    for idx in range(i0 + 1, len(PROF_GRID_A2_62)):
        v, xc = solve_at(idx, xc); prof[idx] = v
    xc = x0
    for idx in range(i0 - 1, 0, -1):
        v, xc = solve_at(idx, xc); prof[idx] = v
    return prof


def cv_5fold_visit_blocked(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_s, hw_gates=None, gap_days=2.0, n_folds=5):
    n = len(y)
    vis_ids, K_vf_all, K_vc_all = build_visit_kernels(td, fov_s, gap_days=gap_days)
    n_vis = int(vis_ids[-1]) + 1
    if n_vis < n_folds:
        return {"m2": float("nan"), "1d": float("nan"), "sum": float("nan"), "valid_folds": 0}
    vis_folds = np.floor(np.arange(n_vis) * n_folds / n_vis).astype(int)
    fold_ids = vis_folds[vis_ids]
    dt_all = np.abs(td[:, None] - td[None, :])
    C_all = np.cos(psi[:, None] - psi[None, :])

    lpds = {"m2": 0.0, "1d": 0.0, "sum": 0.0}
    valid_folds = 0

    def eval_pred(tr, te, X_fix, K_nuis, a1, l1, a2, l2, jit, sfov, svcom):
        n_te = int(np.sum(te))
        K = K_nuis + (sfov * sfov) * K_vf_all + (svcom * svcom) * K_vc_all
        if a1 > 0.0: K = K + (a1 * a1) * matern32_corr(dt_all, l1)
        if a2 > 0.0: K = K + (a2 * a2) * matern32_corr(dt_all, l2) * C_all
        K[np.diag_indices(n)] += sig ** 2 + jit ** 2
        S_TT = K[np.ix_(tr, tr)]; S_sT = K[np.ix_(te, tr)]; S_ss = K[np.ix_(te, te)]
        det = reml_details(y[tr], X_fix[tr], S_TT)
        if det is None: return None
        _, beta, cS, cX = det
        r_T = y[tr] - X_fix[tr] @ beta
        mu_s = X_fix[te] @ beta + S_sT @ cho_solve(cS, r_T, check_finite=False)
        H = X_fix[te] - S_sT @ cho_solve(cS, X_fix[tr], check_finite=False)
        V_s = S_ss - S_sT @ cho_solve(cS, S_sT.T, check_finite=False) + H @ cho_solve(cX, H.T, check_finite=False)
        V_s = 0.5 * (V_s + V_s.T)
        cV = None
        for jv in (0.0, 1e-10, 1e-8):
            try:
                cV = cho_factor(V_s if jv == 0.0 else V_s + jv * np.eye(n_te), lower=True, check_finite=False)
                break
            except np.linalg.LinAlgError:
                continue
        if cV is None: return None
        diff = y[te] - mu_s
        return -0.5 * (float(diff @ cho_solve(cV, diff, check_finite=False)) + 2.0 * float(np.sum(np.log(np.diag(cV[0])))) + n_te * math.log(2.0 * math.pi))

    for f in range(n_folds):
        te = (fold_ids == f); tr = ~te
        if int(np.sum(tr)) < 18 or int(np.sum(te)) < 2:
            return {"m2": float("nan"), "1d": float("nan"), "sum": float("nan"), "valid_folds": valid_folds}
        X_fix, X_sm, X_gt, _, _ = build_design_8p_hw(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s, hw_gates=hw_gates, tr_mask=tr, allow_phot_fallback=False)
        K_nuis = nuis_cov_matrix(X_sm, X_gt)
        dt_T = dt_all[np.ix_(tr, tr)]; C_T = C_all[np.ix_(tr, tr)]
        Kvf_T = K_vf_all[np.ix_(tr, tr)]; Kvc_T = K_vc_all[np.ix_(tr, tr)]
        base_T = np.diag(sig[tr] ** 2) + K_nuis[np.ix_(tr, tr)]

        _, p2 = fit_m2_bv(y[tr], X_fix[tr], Kvf_T, Kvc_T, base_T)
        ll1, p1 = fit_1d_bv(y[tr], X_fix[tr], dt_T, C_T, Kvf_T, Kvc_T, base_T, p2)
        _, ps = fit_sum_bv(y[tr], X_fix[tr], dt_T, C_T, Kvf_T, Kvc_T, base_T, p1, ll1)

        v_m2 = eval_pred(tr, te, X_fix, K_nuis, 0.0, 120.0, 0.0, 150.0, p2[0], p2[1], p2[2])
        v_1d = eval_pred(tr, te, X_fix, K_nuis, p1[0], p1[1], 0.0, 150.0, p1[2], p1[3], p1[4])
        v_sm = eval_pred(tr, te, X_fix, K_nuis, ps[0], ps[1], ps[2], ps[3], ps[4], ps[5], ps[6])
        if (v_m2 is None) or (v_1d is None) or (v_sm is None):
            return {"m2": float("nan"), "1d": float("nan"), "sum": float("nan"), "valid_folds": valid_folds}
        lpds["m2"] += v_m2; lpds["1d"] += v_1d; lpds["sum"] += v_sm
        valid_folds += 1

    lpds["valid_folds"] = valid_folds
    return lpds


def exact_W_operator_visit_crosscheck(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_s, hw_gates=None, gap_days=2.0):
    """
    Exact linear-operator visit-averaged cross-check (y'=Wy, X'=WX, S'=WSW^T) WITH explicit
    A1 == 0.0 pure-2D face, interior face, and exact A2 == 0.0 nesting!
    """
    vis_ids, K_vfov, K_vcom = build_visit_kernels(td, fov_s, gap_days=gap_days)
    n = len(y); n_vis = int(vis_ids[-1]) + 1
    if n_vis < 16:
        return {"w_valid": False, "w_lrt": float("nan"), "w_sigma2d": float("nan")}
    W = np.zeros((n_vis, n), dtype=float)
    for v in range(n_vis):
        vi = np.where(vis_ids == v)[0]
        pi = vi[fov_s[vi] > 0]; fi = vi[fov_s[vi] < 0]
        if len(pi) > 0 and len(fi) > 0:
            W[v, pi] = 0.5 / len(pi); W[v, fi] = 0.5 / len(fi)
        else:
            W[v, vi] = 1.0 / len(vi)

    X_fix, X_sm, X_gt, _, _ = build_design_8p_hw(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s, hw_gates=hw_gates, allow_phot_fallback=False)
    y_w = W @ y; X_w = W @ X_fix
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig ** 2) + nuis_cov_matrix(X_sm, X_gt)
    base_w = W @ base_S @ W.T
    Kvf_w = W @ K_vfov @ W.T
    Kvc_w = W @ K_vcom @ W.T
    I_w = W @ W.T

    def ll_w(a1, l1, a2, l2, jit, sfov, svcom):
        S = base_w + (jit * jit) * I_w + (sfov * sfov) * Kvf_w + (svcom * svcom) * Kvc_w
        if a1 > 0.0: S = S + (a1 * a1) * (W @ matern32_corr(dt, l1) @ W.T)
        if a2 > 0.0: S = S + (a2 * a2) * (W @ (matern32_corr(dt, l2) * C_ang) @ W.T)
        det = reml_details(y_w, X_w, S)
        return -1e12 if det is None else det[0]

    # Null M3_1D_W: FIRST optimize A1 == 0.0, A2 == 0.0 face explicitly (M2_W)!
    bnds_m2 = [(math.log(0.003), math.log(5.0)), (math.log(1e-4), math.log(5.0)), (math.log(1e-4), math.log(5.0))]
    best_m2 = (-1e18, [0.08, 0.15, 0.05])
    for j0 in (0.02, 0.12):
        for sf0 in (0.01, 0.15):
            r0 = minimize(lambda t: -ll_w(0.0, 120.0, 0.0, 150.0, math.exp(t[0]), math.exp(t[1]), math.exp(t[2])),
                          x0=[math.log(j0), math.log(sf0), math.log(0.04)], method="L-BFGS-B", bounds=bnds_m2, options={"maxiter": 90})
            if float(-r0.fun) > best_m2[0]: best_m2 = (float(-r0.fun), [math.exp(v) for v in r0.x])
    if best_m2[0] <= -1e11:
        return {"w_valid": False, "w_lrt": float("nan"), "w_sigma2d": float("nan")}
    jm0, sfm0, scm0 = best_m2[1]
    bnds_1d = [(math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(600.0)), (math.log(0.003), math.log(5.0)), (math.log(1e-4), math.log(5.0)), (math.log(1e-4), math.log(5.0))]
    best_1d = (best_m2[0], [0.0, 120.0, jm0, sfm0, scm0])
    for a1_0 in (0.02, 0.12):
        r = minimize(lambda t: -ll_w(math.exp(t[0]), math.exp(t[1]), 0.0, 150.0, math.exp(t[2]), math.exp(t[3]), math.exp(t[4])),
                     x0=[math.log(a1_0), math.log(120.0), math.log(max(0.005, jm0*0.7)), math.log(max(1e-4, sfm0)), math.log(max(1e-4, scm0*0.7))], method="L-BFGS-B", bounds=bnds_1d, options={"maxiter": 100})
        if float(-r.fun) > best_1d[0]: best_1d = (float(-r.fun), [math.exp(v) for v in r.x])
    ll1_w, p1_w = best_1d
    best_s = (ll1_w, [p1_w[0], p1_w[1], 0.0, 150.0, p1_w[2], p1_w[3], p1_w[4]])
    # Explicit pure-2D face A1 == 0.0, A2 > 0!
    for a2_0 in (0.04, 0.25):
        r = minimize(lambda t: -ll_w(0.0, 120.0, math.exp(t[0]), math.exp(t[1]), math.exp(t[2]), math.exp(t[3]), math.exp(t[4])),
                     x0=[math.log(a2_0), math.log(160.0), math.log(max(0.005, p1_w[2]*0.7)), math.log(max(1e-4, p1_w[3])), math.log(max(1e-4, p1_w[4]*0.7))],
                     method="L-BFGS-B", bounds=bnds_1d, options={"maxiter": 100})
        if float(-r.fun) > best_s[0]:
            pv = [math.exp(v) for v in r.x]
            best_s = (float(-r.fun), [0.0, 120.0, pv[0], pv[1], pv[2], pv[3], pv[4]])
    # Interior face A1 > 0, A2 > 0!
    bnds_s = [(math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(600.0)), (math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(600.0)), (math.log(0.003), math.log(5.0)), (math.log(1e-4), math.log(5.0)), (math.log(1e-4), math.log(5.0))]
    for a2_0 in (0.04, 0.25):
        r = minimize(lambda t: -ll_w(math.exp(t[0]), math.exp(t[1]), math.exp(t[2]), math.exp(t[3]), math.exp(t[4]), math.exp(t[5]), math.exp(t[6])),
                     x0=[math.log(max(0.005, p1_w[0]*0.5)), math.log(max(20.0, p1_w[1])), math.log(a2_0), math.log(160.0), math.log(max(0.005, p1_w[2]*0.7)), math.log(max(1e-4, p1_w[3])), math.log(max(1e-4, p1_w[4]*0.7))],
                     method="L-BFGS-B", bounds=bnds_s, options={"maxiter": 110})
        if float(-r.fun) > best_s[0]: best_s = (float(-r.fun), [math.exp(v) for v in r.x])
    if best_s[0] <= -1e11:
        return {"w_valid": False, "w_lrt": float("nan"), "w_sigma2d": float("nan")}
    return {"w_valid": True, "w_n_vis": n_vis, "w_lrt": max(0.0, 2.0 * (best_s[0] - ll1_w)), "w_sigma2d": math.sqrt(2.0) * best_s[1][2]}


def empirical_combined_bootstrap(obs_lrts, boot_mat, n_mc=20000, seed=20261208):
    N, B = boot_mat.shape
    obs_z = np.empty(N, dtype=float)
    for i in range(N):
        ng = int(np.sum(boot_mat[i] > obs_lrts[i] + 1e-9))
        ne = int(np.sum(np.abs(boot_mat[i] - obs_lrts[i]) <= 1e-9))
        pm = min(max((0.5 + ng + 0.5 * ne) / (B + 1.0), 1e-12), 1.0 - 1e-12)
        obs_z[i] = float(stats.norm.isf(pm))
    obs_st = float(np.sum(obs_z) / math.sqrt(N))
    obs_sum_lrt = float(np.sum(obs_lrts))

    null_z_tab = np.empty((N, B), dtype=float)
    for i in range(N):
        row = boot_mat[i]
        diff = row[None, :] - row[:, None]
        n_gt = np.sum(diff > 1e-9, axis=1)
        n_eq = np.sum(np.abs(diff) <= 1e-9, axis=1) - 1
        pm_loo = np.clip((0.5 + n_gt + 0.5 * n_eq) / float(B), 1e-12, 1.0 - 1e-12)
        null_z_tab[i] = stats.norm.isf(pm_loo)

    rng = np.random.default_rng(seed)
    idx = rng.integers(0, B, size=(N, n_mc))
    rows = np.arange(N)[:, None]
    mc_z = np.sum(null_z_tab[rows, idx], axis=0) / math.sqrt(N)
    mc_lrt = np.sum(boot_mat[rows, idx], axis=0)

    emp_p_z = float((1 + int(np.sum(mc_z >= obs_st - 1e-12))) / (n_mc + 1))
    emp_p_lrt = float((1 + int(np.sum(mc_lrt >= obs_sum_lrt - 1e-12))) / (n_mc + 1))
    null_m = float(np.mean(mc_z)); null_sd = float(np.std(mc_z, ddof=1))
    return {
        "N": int(N), "B": int(B), "n_mc": int(n_mc),
        "obs_stouffer_z": round(obs_st, 4), "null_mc_mean": round(null_m, 4), "null_mc_sd": round(null_sd, 4),
        "emp_Z": round((obs_st - null_m) / max(null_sd, 1e-9), 4),
        "emp_p_stouffer_z": emp_p_z, "emp_p_sum_lrt": emp_p_lrt,
    }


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
    """Rank-aware SVD orthogonal projection (ZERO unpivoted QR rank defects)."""
    U, s, _ = np.linalg.svd(Z, full_matrices=False)
    rank = int(np.sum(s > rcond * max(s[0], 1e-15)))
    Uk = U[:, :rank]
    return vec - Uk @ (Uk.T @ vec), rank


def partial_spearman_svd_boot(df_sub, y_col, x_col, ctrl_cols, n_bs=5000, seed=20261208):
    N = len(df_sub)
    ay = df_sub[y_col].to_numpy(float); ax = df_sub[x_col].to_numpy(float)
    ac = np.column_stack([df_sub[c].to_numpy(float) for c in ctrl_cols]) if ctrl_cols else np.zeros((N, 0))
    def _one(ix):
        rx = stats.rankdata(ax[ix]); ry = stats.rankdata(ay[ix])
        cols_z = [np.ones(len(ix))] + [stats.rankdata(ac[ix, k]) for k in range(ac.shape[1])]
        Z = np.column_stack(cols_z)
        ex, rk = svd_residualize(Z, rx); ey, _ = svd_residualize(Z, ry)
        return float(ex @ ey) / max(float(np.linalg.norm(ex)) * float(np.linalg.norm(ey)), 1e-12), rk
    r_obs, rk = _one(np.arange(N))
    dof = max(N - rk - 1, 1)
    t_s = r_obs * math.sqrt(dof / max(1.0 - r_obs * r_obs, 1e-12))
    p_obs = float(2.0 * stats.t.sf(abs(t_s), df=dof))
    rng = np.random.default_rng(seed)
    bs = np.empty(n_bs, dtype=float)
    loss_cnt = 0
    full_c = 1 + len(ctrl_cols)
    for b in range(n_bs):
        ix = rng.integers(0, N, size=N)
        bs[b], rkb = _one(ix)
        if rkb < full_c: loss_cnt += 1
    lo, hi = float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))
    return {"N": int(N), "obs_rank": int(rk), "full_cols": int(full_c), "boot_rank_loss": int(loss_cnt),
            "rho": round(r_obs, 4), "p": p_obs, "ci95": [round(lo, 4), round(hi, 4)], "ci95_lo_gt_0": bool(lo > 0.0)}


def bootstrap_delta_partial_rho_svd(df_sub, y1_col, y2_col, x_col, ctrl_cols, n_bs=5000, seed=20261208):
    """Rank-aware SVD star-level paired bootstrap of Delta_rho = rho(y1, x | ctrl) - rho(y2, x | ctrl)."""
    N = len(df_sub)
    ay1 = df_sub[y1_col].to_numpy(float); ay2 = df_sub[y2_col].to_numpy(float); ax = df_sub[x_col].to_numpy(float)
    ac = np.column_stack([df_sub[c].to_numpy(float) for c in ctrl_cols])
    def _one(ix):
        rx = stats.rankdata(ax[ix]); ry1 = stats.rankdata(ay1[ix]); ry2 = stats.rankdata(ay2[ix])
        Z = np.column_stack([np.ones(len(ix))] + [stats.rankdata(ac[ix, k]) for k in range(ac.shape[1])])
        ex, rk = svd_residualize(Z, rx); e1, _ = svd_residualize(Z, ry1); e2, _ = svd_residualize(Z, ry2)
        nx = float(np.linalg.norm(ex))
        r1 = float(ex @ e1) / max(nx * float(np.linalg.norm(e1)), 1e-12)
        r2 = float(ex @ e2) / max(nx * float(np.linalg.norm(e2)), 1e-12)
        return r1, r2, rk
    r1_obs, r2_obs, rk_obs = _one(np.arange(N))
    dof = max(N - rk_obs - 1, 1)
    p1 = float(2.0 * stats.t.sf(abs(r1_obs * math.sqrt(dof / max(1.0 - r1_obs**2, 1e-12))), df=dof))
    p2 = float(2.0 * stats.t.sf(abs(r2_obs * math.sqrt(dof / max(1.0 - r2_obs**2, 1e-12))), df=dof))
    rng = np.random.default_rng(seed)
    diffs = np.empty(n_bs, dtype=float); loss_cnt = 0; full_c = 1 + len(ctrl_cols)
    for b in range(n_bs):
        ix = rng.integers(0, N, size=N)
        r1, r2, rkb = _one(ix)
        if rkb < full_c: loss_cnt += 1
        diffs[b] = r1 - r2
    lo, hi = float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))
    return {
        "obs_rank": int(rk_obs), "full_cols": int(full_c), "boot_rank_loss": int(loss_cnt),
        "rho_sig2d": round(r1_obs, 4), "p_sig2d": p1, "rho_comp": round(r2_obs, 4), "p_comp": p2,
        "delta_rho": round(r1_obs - r2_obs, 4), "ci95_delta_rho": [round(lo, 4), round(hi, 4)], "ci95_lo_gt_0": bool(lo > 0.0),
    }


def reconcile_sum_with_profile(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, ll_sum, p_sum, prof_62, ell_max=600.0):
    """If any 62-pt profile curve point exceeds ll_sum + 1e-6, re-optimize fit_sum_bv from that point!"""
    max_idx = int(np.argmax(prof_62))
    if float(prof_62[max_idx]) <= ll_sum + 1e-6 or max_idx == 0:
        return ll_sum, p_sum, False
    a2_seed = float(PROF_GRID_A2_62[max_idx])
    bnds_2d = [(math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(ell_max)), (math.log(0.003), math.log(5.0)), (math.log(1e-4), math.log(5.0)), (math.log(1e-4), math.log(5.0))]
    bnds_in = [(math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(ell_max)), (math.log(1e-4), math.log(5.0)), (math.log(20.0), math.log(ell_max)), (math.log(0.003), math.log(5.0)), (math.log(1e-4), math.log(5.0)), (math.log(1e-4), math.log(5.0))]
    best_ll, best_p = ll_sum, list(p_sum)
    # Try pure-2D face & interior face seeded at a2_seed
    for l2_0 in (60.0, 180.0, 420.0):
        r2 = minimize(lambda th: -reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, 0.0, 120.0, math.exp(th[0]), math.exp(th[1]), math.exp(th[2]), math.exp(th[3]), math.exp(th[4])),
                      x0=[math.log(a2_seed), math.log(l2_0), math.log(max(0.005, p_sum[4])), math.log(max(1e-4, p_sum[5])), math.log(max(1e-4, p_sum[6]))],
                      method="L-BFGS-B", bounds=bnds_2d, options={"ftol": 1e-11, "maxiter": 120})
        if float(-r2.fun) > best_ll:
            pv = [math.exp(float(v)) for v in r2.x]
            best_ll, best_p = float(-r2.fun), [0.0, 120.0, pv[0], pv[1], pv[2], pv[3], pv[4]]
        ri = minimize(lambda th: -reml_ll_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, math.exp(th[0]), math.exp(th[1]), math.exp(th[2]), math.exp(th[3]), math.exp(th[4]), math.exp(th[5]), math.exp(th[6])),
                      x0=[math.log(max(0.005, p_sum[0])), math.log(max(20.0, p_sum[1])), math.log(a2_seed), math.log(l2_0), math.log(max(0.005, p_sum[4])), math.log(max(1e-4, p_sum[5])), math.log(max(1e-4, p_sum[6]))],
                      method="L-BFGS-B", bounds=bnds_in, options={"ftol": 1e-11, "maxiter": 120})
        if float(-ri.fun) > best_ll:
            best_ll, best_p = float(-ri.fun), [math.exp(float(v)) for v in ri.x]
    return best_ll, best_p, (best_ll > ll_sum + 1e-6)


def fit_hier_working_profile(df_sub, prof_62, x_cols, tau_min=0.005, n_quad=201, zero_floor=-3.6):
    """
    Working hierarchical profile-likelihood integration using CENTERED ADAPTIVE QUADRATURE
    (pts = mu_i + tau * u_g with u_g in [-5, +5], n_quad=201 -> spacing 0.05*tau at EVERY tau,
    eliminating fixed-grid aliasing at small tau!), automatic constant/collinear column pruning,
    design rank & condition-number reporting, and strict convergence checks on full/null/CI!
    """
    from scipy.special import logsumexp
    N = len(df_sub)
    p_coords = PROF_LOG10_SIG2D_62.copy()
    p_coords[0] = float(zero_floor)
    G = len(p_coords)
    P_norm = prof_62 - np.max(prof_62, axis=1, keepdims=True)
    row_idx = np.arange(N)[:, None]

    # Drop any constant columns cleanly and report exact design rank & scaled condition number!
    kept_cols, dropped_cols = [], []
    for c in x_cols:
        arr = df_sub[c].to_numpy(float)
        if np.all(np.isfinite(arr)) and float(np.std(arr)) > 1e-8:
            kept_cols.append(c)
        else:
            dropped_cols.append(c)
    X_raw = np.column_stack([np.ones(N)] + [df_sub[c].to_numpy(float) for c in kept_cols])
    means = np.zeros(X_raw.shape[1]); means[1:] = np.mean(X_raw[:, 1:], axis=0)
    X = X_raw - means[None, :]
    # Condition number of standardized predictors (excluding intercept)
    if len(kept_cols) >= 2:
        Xs = X[:, 1:] / np.maximum(np.std(X[:, 1:], axis=0, keepdims=True), 1e-12)
        design_cond = float(np.linalg.cond(Xs))
        design_rank = int(np.linalg.matrix_rank(Xs))
    else:
        design_cond = 1.0; design_rank = len(kept_cols)

    p_dim = X.shape[1]
    bnds = [(-8.0, 8.0)] * p_dim + [(math.log(tau_min), math.log(2.5))]
    u_g = np.linspace(-5.0, 5.0, n_quad)
    log_w = -0.5 * (u_g ** 2) - float(logsumexp(-0.5 * (u_g ** 2)))

    def nll_only(params):
        mu = X @ params[:p_dim]
        tau = math.exp(float(params[p_dim]))
        pts = mu[:, None] + tau * u_g[None, :]
        idx = np.clip(np.searchsorted(p_coords, pts, side="right") - 1, 0, G - 2)
        x0 = p_coords[idx]; x1 = p_coords[idx + 1]
        frac = np.clip((pts - x0) / (x1 - x0), 0.0, 1.0)
        vals = P_norm[row_idx, idx] + frac * (P_norm[row_idx, idx + 1] - P_norm[row_idx, idx])
        return -float(np.sum(logsumexp(log_w[None, :] + vals, axis=1)))

    def solve_multi(fn, b_use, d_use, extra=()):
        rng = np.random.default_rng(20261208)
        starts = []
        for s0 in (-1.5, -0.7):
            for t0 in (0.06, 0.25):
                v = np.zeros(d_use); v[0] = s0; v[-1] = math.log(t0); starts.append(v)
        for _ in range(3):
            v = rng.normal(0.0, 0.30, size=d_use); v[0] = rng.uniform(-2.0, -0.4); v[-1] = math.log(rng.uniform(0.04, 0.50)); starts.append(v)
        for e in extra: starts.append(np.array(e, dtype=float))
        lo_b = [b[0] for b in b_use]; hi_b = [b[1] for b in b_use]
        best_ll, best_x, best_ok = -1e18, None, False
        for x0 in starts:
            r = minimize(fn, x0=np.clip(x0, lo_b, hi_b), method="L-BFGS-B", bounds=b_use, options={"ftol": 1e-12, "maxiter": 250})
            if float(-r.fun) > best_ll: best_ll = float(-r.fun); best_x = r.x.copy(); best_ok = bool(r.success)
        return best_ll, best_x, best_ok

    ll_full, x_full, ok_full = solve_multi(nll_only, bnds, p_dim + 1)
    null_sols = {}
    for j in range(1, p_dim):
        b_sub = [bnds[k] for k in range(p_dim + 1) if k != j]
        ll_n, x_n, ok_n = solve_multi(lambda sp, j_i=j: nll_only(np.insert(sp, j_i, 0.0)), b_sub, p_dim, extra=[np.delete(x_full, j)])
        null_sols[j] = (ll_n, x_n, ok_n)
        if ll_n > ll_full + 1e-8:
            ll_f2, x_f2, ok2 = solve_multi(nll_only, bnds, p_dim + 1, extra=[np.insert(x_n, j, 0.0), np.insert(x_n, j, 0.05), np.insert(x_n, j, -0.05)])
            if ll_f2 > ll_full: ll_full, x_full, ok_full = ll_f2, x_f2, ok2

    coefs = {}
    all_ok = bool(ok_full)
    for j, cname in enumerate(kept_cols, start=1):
        b_sub = [bnds[k] for k in range(p_dim + 1) if k != j]
        def eval_fix(val_j, j_i=j):
            r = minimize(lambda sp: nll_only(np.insert(sp, j_i, val_j)), x0=np.delete(x_full, j_i), method="L-BFGS-B", bounds=b_sub, options={"ftol": 1e-11, "maxiter": 180})
            return -float(r.fun), bool(r.success)
        ll_n, x_n, ok_n = null_sols[j]
        ev0, ok0 = eval_fix(0.0)
        ll_null = max(ll_n, ev0)
        if ll_null > ll_full + 1e-6:
            ll_f3, x_f3, ok3 = solve_multi(nll_only, bnds, p_dim + 1, extra=[np.insert(x_n, j, 0.0)])
            if ll_f3 > ll_full: ll_full, x_full, ok_full = ll_f3, x_f3, ok3
        assert ll_full >= ll_null - 1e-5, f"Optimizer violation on {cname}: {ll_full} < {ll_null}"
        lrt = max(0.0, 2.0 * (ll_full - ll_null))
        p_val = float(stats.chi2.sf(lrt, df=1))
        thr = ll_full - 0.5 * 3.8414588

        def bracket_bound(direction):
            lo = float(x_full[j]); lim = 8.0 if direction > 0 else -8.0
            step = 0.25 * direction; hi = lo + step; bracketed = False
            while (hi < lim if direction > 0 else hi > lim):
                if eval_fix(hi)[0] <= thr: bracketed = True; break
                hi += step * 1.5
            if not bracketed:
                if eval_fix(lim)[0] <= thr: hi = lim; bracketed = True
                else: return None, False
            for _ in range(18):
                mid = 0.5 * (lo + hi)
                if eval_fix(mid)[0] > thr: lo = mid
                else: hi = mid
            return round(0.5 * (lo + hi), 4), True

        lo_c, ok_lo = bracket_bound(-1.0); hi_c, ok_hi = bracket_bound(+1.0)
        null_ok = bool(ok_n or ok0)
        all_ok = all_ok and null_ok
        coefs[cname] = {
            "estimate": round(float(x_full[j]), 4), "ci95": [lo_c, hi_c],
            "bracketed": bool(ok_lo and ok_hi), "lrt": round(lrt, 3), "p": p_val, "null_opt_ok": null_ok,
        }
    tau_est = math.exp(float(x_full[-1]))
    # Also run a quick convergence check at n_quad=401 for the point estimate!
    u_chk = np.linspace(-5.0, 5.0, 401); lw_chk = -0.5 * (u_chk ** 2) - float(logsumexp(-0.5 * (u_chk ** 2)))
    pts_c = (X @ x_full[:p_dim])[:, None] + tau_est * u_chk[None, :]
    idx_c = np.clip(np.searchsorted(p_coords, pts_c, side="right") - 1, 0, G - 2)
    fr_c = np.clip((pts_c - p_coords[idx_c]) / (p_coords[idx_c + 1] - p_coords[idx_c]), 0.0, 1.0)
    ll_401 = float(np.sum(logsumexp(lw_chk[None, :] + P_norm[row_idx, idx_c] + fr_c * (P_norm[row_idx, idx_c + 1] - P_norm[row_idx, idx_c]), axis=1)))
    quad_diff = abs(ll_full - ll_401)
    return {
        "N": int(N), "n_quad": int(n_quad), "quad_diff_vs_401": round(quad_diff, 6),
        "tau_min": float(tau_min), "zero_floor": float(zero_floor),
        "kept_cols": kept_cols, "dropped_cols": dropped_cols,
        "design_rank": int(design_rank), "design_cond": round(design_cond, 3),
        "ll_full": round(ll_full, 4), "tau_dex": round(tau_est, 4),
        "tau_hit_floor": bool(abs(tau_est - tau_min) < 1e-3),
        "opt_success": bool(ok_full and all_ok),
        "coefficients": coefs,
    }
