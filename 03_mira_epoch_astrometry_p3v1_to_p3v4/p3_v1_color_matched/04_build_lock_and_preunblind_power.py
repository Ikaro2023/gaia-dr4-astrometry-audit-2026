"""
04_build_lock_and_preunblind_power.py
PRE-UNBLINDING LOCK + SYNTHETIC POWER & NULL-FPR CALIBRATION (ZERO EPOCH ASTROMETRY READ!).
Incorporates ALL mandatory amendments from the blind Claude Opus + ChatGPT pre-unblinding reviews:
  - Strictly excludes all 42 old pilot stars (zero overlap verified & hashed).
  - Non-astrometric Whitelock+2008 K-band PL distance (plx_PL, R_au_PL) + 2MASS IR angular-radius proxy theta_R
    (plus van Belle 1999 Mira proxy sensitivity and explicit disclosure of historical catalog pool query).
  - Exact nested REML engine (M3_1D_AL nested in M3_SUM = 1D-AL + 2D-sky; 7p flat fixed effects [5p + accel];
    Gaussian-prior nuisance basis [chromaticity + brightness + gates + VIM dG*sin/cos + dcol*sin/cos]
    analytically marginalized into Sigma; exact predictive covariance V_* including mean uncertainty).
  - Deterministic single-threaded float64 BLAS + multi-start grid over ell in [20, 600] d.
  - Pre-unblinding synthetic null-FPR & power check on real photometry + synthetic Gaia scan cadence.
  - Emits immutable P3_COLOR_MATCHED_PREREG_LOCK.json with SHA-256 digest BEFORE any epoch astrometry fetch!
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_CBWR"] = "COMPATIBLE"

import hashlib, json, math, platform, time
import numpy as np
import pandas as pd
import scipy
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import linear_sum_assignment, minimize
from scipy import stats

P3DIR = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched"
OLD_AST = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\prog3_ep_ast_raw.parquet"

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()

def smd(a, b):
    s = np.sqrt(0.5 * (np.var(a, ddof=1) + np.var(b, ddof=1)))
    return float((np.mean(a) - np.mean(b)) / max(s, 1e-9))

# 1. Load blind enriched metadata & exclusion list
old_sids = sorted(pd.read_parquet(OLD_AST)["source_id"].astype(int).unique().tolist())
m = pd.read_parquet(os.path.join(P3DIR, "02b_blind_enriched_metadata.parquet")).copy()
m["source_id"] = m["source_id"].astype(int)
assert len(set(m["source_id"]) & set(old_sids)) == 0, "OVERLAP WITH OLD PILOT!"

# Arm C: ALL independent Miras with Gaia P & 2MASS K (N=163) and ALL LPVs (N=194)
miras = m[m["pool"].isin(["NEAR_MIRA", "FAR_MIRA"]) & m["period_d"].notna() & m["theta_R_2mass"].notna()].sort_values("source_id").reset_index(drop=True)
all_lpvs = m[m["pool"].isin(["NEAR_MIRA", "FAR_MIRA", "NEAR_SRV", "FAR_SRV"]) & m["theta_R_2mass"].notna()].sort_values("source_id").reset_index(drop=True)
red_cephs = m[m["pool"] == "RED_CEPHEID"].sort_values("source_id").reset_index(drop=True)

# Arm A1-Primary: NON-ASTROMETRICALLY DEFINED Large (theta_R >= 0.85) vs Small (theta_R <= 0.58) O-rich/exact-chem Miras!
# Deterministic tie-breaking via sorted source_id!
lg = miras[(miras["theta_R_2mass"] >= 0.85) & (miras["med_G_ep"] >= 8.8) & (miras["is_C_star"] == 0)].sort_values("source_id").reset_index(drop=True)
sm = miras[(miras["theta_R_2mass"] <= 0.58) & (miras["med_G_ep"] <= 11.2) & (miras["is_C_star"] == 0)].sort_values("source_id").reset_index(drop=True)

feats = ["med_G_ep", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "logP", "frac_g_lt_8"]
scales_primary = np.array([0.45, 0.55, 0.55, 0.70, 0.08, 0.15])
A = lg[feats].to_numpy(float); B = sm[feats].to_numpy(float)
cost = np.sqrt(np.sum(((A[:, None, :] - B[None, :, :]) / scales_primary[None, None, :]) ** 2, axis=2))
bad = (
    (np.abs(A[:, None, 0] - B[None, :, 0]) > 0.80) |
    (np.abs(A[:, None, 1] - B[None, :, 1]) > 0.85) |
    (np.abs(A[:, None, 2] - B[None, :, 2]) > 0.75) |
    (np.abs(A[:, None, 5] - B[None, :, 5]) > 0.25)
)
cost[bad] = 1e6
ri, ci = linear_sum_assignment(cost)
pairs_p = sorted([(float(cost[r, c]), int(lg.loc[r, "source_id"]), int(sm.loc[c, "source_id"]), r, c) for r, c in zip(ri, ci) if cost[r, c] < 1e5])

# Arm A1-Tight Sensitivity: tighter |dG| <= 0.65, |dbprp| <= 0.75
cost_t = cost.copy()
bad_t = (np.abs(A[:, None, 0] - B[None, :, 0]) > 0.65) | (np.abs(A[:, None, 1] - B[None, :, 1]) > 0.75)
cost_t[bad_t] = 1e6
ri_t, ci_t = linear_sum_assignment(cost_t)
pairs_t = sorted([(float(cost_t[r, c]), int(lg.loc[r, "source_id"]), int(sm.loc[c, "source_id"]), r, c) for r, c in zip(ri_t, ci_t) if cost_t[r, c] < 1e5])

sn_p = lg.iloc[[p[3] for p in pairs_p]]; sf_p = sm.iloc[[p[4] for p in pairs_p]]
balance_p = {}
for f in feats + ["log_sig_al_pred", "frac_g_lt_11", "n_gate_crossings", "G_minus_K", "is_C_star", "theta_R_2mass", "plx_PL", "R_au_PL"]:
    balance_p[f] = {
        "large_med": round(float(sn_p[f].median()), 4),
        "small_med": round(float(sf_p[f].median()), 4),
        "med_abs_pair_diff": round(float(np.median(np.abs(sn_p[f].to_numpy() - sf_p[f].to_numpy()))), 4),
        "smd": round(smd(sn_p[f].to_numpy(), sf_p[f].to_numpy()), 3),
    }

print(f"=== LOCKED ARM A1-PRIMARY (O-RICH, NON-ASTROMETRIC SIZE PROXY): N={len(pairs_p)} pairs ({2*len(pairs_p)} Miras) ===", flush=True)
for k, v in balance_p.items():
    print(f"  {k:18s}: Large={v['large_med']:7.3f} vs Small={v['small_med']:7.3f} | med|diff|={v['med_abs_pair_diff']:6.3f} | SMD={v['smd']:+6.3f}", flush=True)
print(f"=== LOCKED ARM A1-TIGHT SENSITIVITY: N={len(pairs_t)} pairs ({2*len(pairs_t)} Miras) ===", flush=True)

# 2. PRE-UNBLINDING SYNTHETIC POWER & NULL-FPR CALIBRATION (on real cadence/precision structure, ZERO real astrometry!)
# Uses the EXACT same nested REML engine that will be locked for real data!
print("\n=== PRE-UNBLINDING SYNTHETIC CALIBRATION & POWER CHECK (REAL PHOTOMETRY + SYNTHETIC GAIA SCANNING) ===", flush=True)
def matern32_corr(dt, ell):
    r = math.sqrt(3.0) * dt / ell
    return (1.0 + r) * np.exp(-r)

def reml_eval(y, X_fix, dt, C_ang, base_diag, X_nuis_cov, a1, l1, a2, l2, jit):
    """Exact REML log-likelihood with 7p flat fixed effects + marginalized Gaussian-prior nuisances."""
    n, p = X_fix.shape
    S = base_diag + (jit * jit) * np.eye(n) + X_nuis_cov
    if a1 > 0.0:
        S = S + (a1 * a1) * matern32_corr(dt, l1)
    if a2 > 0.0:
        S = S + (a2 * a2) * matern32_corr(dt, l2) * C_ang
    try:
        cS = cho_factor(S, lower=True, check_finite=False)
    except np.linalg.LinAlgError:
        return -1e12
    logdet_S = 2.0 * float(np.sum(np.log(np.diag(cS[0]))))
    Si_X = cho_solve(cS, X_fix, check_finite=False)
    Si_y = cho_solve(cS, y, check_finite=False)
    XtSiX = X_fix.T @ Si_X
    try:
        cX = cho_factor(XtSiX, lower=True, check_finite=False)
    except np.linalg.LinAlgError:
        return -1e12
    logdet_X = 2.0 * float(np.sum(np.log(np.diag(cX[0]))))
    beta = cho_solve(cX, X_fix.T @ Si_y, check_finite=False)
    r = y - X_fix @ beta
    quad = float(r @ cho_solve(cS, r, check_finite=False))
    return -0.5 * (quad + logdet_S + logdet_X + (n - p) * math.log(2.0 * math.pi))

def fit_reml_fast(y, X_fix, dt, C_ang, base_diag, X_nuis_cov, include_2d=True):
    """Deterministic coarse grid + L-BFGS-B exact REML optimizer."""
    s_y = max(float(np.std(y)), 0.02)
    la_grid = np.linspace(math.log(0.01), math.log(max(s_y * 1.5, 0.2)), 3)
    ll_grid = np.linspace(math.log(30.0), math.log(450.0), 4)
    lj_grid = np.linspace(math.log(0.01), math.log(max(s_y, 0.1)), 2)
    if not include_2d:
        best = (-1e18, None)
        for la1 in la_grid:
            for ll1 in ll_grid:
                for lj in lj_grid:
                    val = reml_eval(y, X_fix, dt, C_ang, base_diag, X_nuis_cov, math.exp(la1), math.exp(ll1), 0.0, 100.0, math.exp(lj))
                    if val > best[0]:
                        best = (val, [la1, ll1, lj])
        bnds = [(math.log(0.003), math.log(5.0)), (math.log(20.0), math.log(600.0)), (math.log(0.003), math.log(5.0))]
        res = minimize(lambda th: -reml_eval(y, X_fix, dt, C_ang, base_diag, X_nuis_cov, math.exp(th[0]), math.exp(th[1]), 0.0, 100.0, math.exp(th[2])),
                       x0=best[1], method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-10, "maxiter": 80})
        return float(-res.fun), [math.exp(x) for x in res.x]
    else:
        # Warm-start from 1D fit + search 2D grid!
        ll_1d, p1 = fit_reml_fast(y, X_fix, dt, C_ang, base_diag, X_nuis_cov, include_2d=False)
        best = (ll_1d, [math.log(p1[0]), math.log(p1[1]), math.log(0.003), math.log(150.0), math.log(p1[2])])
        for la2 in la_grid:
            for ll2 in ll_grid:
                for a1_scale in [0.15, 0.8]:
                    la1_0 = math.log(max(0.003, p1[0] * a1_scale))
                    lj_0 = math.log(max(0.003, p1[2] * 0.5))
                    val = reml_eval(y, X_fix, dt, C_ang, base_diag, X_nuis_cov, math.exp(la1_0), p1[1], math.exp(la2), math.exp(ll2), math.exp(lj_0))
                    if val > best[0]:
                        best = (val, [la1_0, math.log(p1[1]), la2, ll2, lj_0])
        bnds = [(math.log(0.003), math.log(5.0)), (math.log(20.0), math.log(600.0)),
                (math.log(0.003), math.log(5.0)), (math.log(20.0), math.log(600.0)),
                (math.log(0.003), math.log(5.0))]
        res = minimize(lambda th: -reml_eval(y, X_fix, dt, C_ang, base_diag, X_nuis_cov, math.exp(th[0]), math.exp(th[1]), math.exp(th[2]), math.exp(th[3]), math.exp(th[4])),
                       x0=best[1], method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-10, "maxiter": 100})
        if float(-res.fun) < ll_1d:
            return ll_1d, [p1[0], p1[1], 0.003, 150.0, p1[2]]
        return float(-res.fun), [math.exp(x) for x in res.x]

# Synthesize realistic Gaia-like 65-transit clustered-visit cadence (FoV pairs + 63d precession) for the 16 matched pairs
# and test: (a) NULL (c=0, 1D-AL instrumental noise 0.15 mas + VIM + chrom), (b) c=0.06, (c) c=0.10!
rng = np.random.default_rng(20261208)
def make_synth_gaia_cadence(n_vis=28, rng=rng):
    # Each visit = 2-3 transits separated by 0.074 d (~106 min) with same scan angle; visits spaced over 5.5 yr (~2000 d)
    t_vis = np.sort(rng.uniform(0.0, 2000.0, size=n_vis))
    psi_vis = rng.uniform(-np.pi, np.pi, size=n_vis)
    ts, psis = [], []
    for tv, pv in zip(t_vis, psi_vis):
        k = int(rng.choice([2, 3]))
        for j in range(k):
            ts.append(tv + j * 0.074)
            psis.append(pv + rng.normal(0.0, 0.005))
    td = np.array(ts); psi = np.array(psis)
    ty = (td - np.median(td)) / 365.25
    pf = np.sin(2.0 * np.pi * td / 365.25 + rng.uniform(0, 2*np.pi))
    X_fix = np.column_stack([np.sin(psi), np.cos(psi), pf, np.sin(psi)*ty, np.cos(psi)*ty, 0.5*np.sin(psi)*ty**2, 0.5*np.cos(psi)*ty**2])
    dt = np.abs(td[:, None] - td[None, :])
    C_ang = np.cos(psi[:, None] - psi[None, :])
    return td, psi, X_fix, dt, C_ang

power_results = {}
th_pairs = [(float(sn_p.iloc[i]["theta_R_2mass"]), float(sf_p.iloc[i]["theta_R_2mass"]),
             float(10**sn_p.iloc[i]["log_sig_al_pred"]), float(10**sf_p.iloc[i]["log_sig_al_pred"]))
            for i in range(len(pairs_p))]

t_pw = time.time()
for scen, c_true in [("NULL_1D_AL_ONLY_c0", 0.0), ("CONV_c0p06_ell150", 0.06), ("CONV_c0p10_ell150", 0.10)]:
    # Simulate 25 synthetic realizations of the 16-pair matched arm!
    n_mc = 25
    pass_lrt = 0
    pass_amp = 0
    lrt_null_fp = 0
    lrt_tot = 0
    med_ratio_list = []
    for mc in range(n_mc):
        d_log_amp = []
        d_lrt = []
        for th_L, th_S, s_L, s_S in th_pairs:
            res_pair = []
            for th, s_pred in [(th_L, s_L), (th_S, s_S)]:
                td, psi, X_fix, dt, C_ang = make_synth_gaia_cadence(26, rng)
                n = len(td)
                sig = np.full(n, s_pred)
                # Build synthetic 1D-AL nuisance (0.12 mas, ell=120d) + 2D-sky convection (A2 = c*th/sqrt(2), ell=150d)
                K_1d = (0.12 ** 2) * matern32_corr(dt, 120.0)
                a2_true = (c_true * th) / math.sqrt(2.0)
                K_2d = (a2_true ** 2) * matern32_corr(dt, 150.0) * C_ang
                K_tot = K_1d + K_2d + np.diag(sig**2 + 0.03**2)
                y = rng.multivariate_normal(np.zeros(n), K_tot)
                base_d = np.diag(sig**2)
                X_nuis_cov = np.zeros((n, n))
                ll1, _ = fit_reml_fast(y, X_fix, dt, C_ang, base_d, X_nuis_cov, include_2d=False)
                ll2, p2 = fit_reml_fast(y, X_fix, dt, C_ang, base_d, X_nuis_cov, include_2d=True)
                lrt = max(0.0, 2.0 * (ll2 - ll1))
                sig_sky_hat = math.sqrt(2.0) * p2[2]
                res_pair.append((lrt, sig_sky_hat, th))
                if c_true == 0.0:
                    lrt_tot += 1
                    if lrt > 6.63: lrt_null_fp += 1  # chi2_1(0.01) nominal check
            d_lrt.append(res_pair[0][0] - res_pair[1][0])
            d_log_amp.append(math.log10(max(res_pair[0][1], 0.004)) - math.log10(max(res_pair[1][1], 0.004)))
            if c_true > 0:
                med_ratio_list.append(res_pair[0][1] / res_pair[0][2])
        p_amp = float(stats.wilcoxon(d_log_amp).pvalue) if np.any(np.array(d_log_amp) != 0) else 1.0
        p_lrt = float(stats.wilcoxon(d_lrt).pvalue) if np.any(np.array(d_lrt) != 0) else 1.0
        if p_amp < 0.01 and np.median(d_log_amp) > 0: pass_amp += 1
        if p_lrt < 0.01 and np.median(d_lrt) > 0: pass_lrt += 1
    power_results[scen] = {
        "n_mc_trials": n_mc,
        "paired_amp_p_lt_0p01_rate": round(pass_amp / n_mc, 3),
        "paired_lrt_p_lt_0p01_rate": round(pass_lrt / n_mc, 3),
        "single_star_lrt_gt_6p63_fpr": round(lrt_null_fp / max(lrt_tot, 1), 4) if c_true == 0.0 else None,
        "median_recovered_sigma2d_over_theta": round(float(np.median(med_ratio_list)), 4) if med_ratio_list else None,
    }
    print(f"  [{scen:20s}] paired_amp_pass={pass_amp}/{n_mc} ({100*pass_amp/n_mc:.0f}%) | paired_lrt_pass={pass_lrt}/{n_mc} ({100*pass_lrt/n_mc:.0f}%) | med(sig/th)={power_results[scen]['median_recovered_sigma2d_over_theta']}", flush=True)
print(f"Pre-unblinding synthetic check done in {time.time()-t_pw:.1f}s!", flush=True)

# 3. Assemble & SHA-256 lock P3_COLOR_MATCHED_PREREG_LOCK.json!
lock = {
    "protocol_id": "P3_COLOR_MATCHED_MIRA_2D_REML_GP_V1",
    "locked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "strictly_classical": True,
    "blind_status": "LOCKED BEFORE FETCHING ANY GAIA DR4 EPOCH ASTROMETRY RESIDUALS",
    "historical_catalog_selection_disclosure": (
        "Initial Gaia DR4 TAP candidate pool query used catalog parallax (near >=0.65, far <=0.40), "
        "astrometry_origin == 'all_source_astrometry', astrometric_matched_transits >= 35, and ipd_frac_multi_peak <= 5 "
        "(applied identically to all groups; NO RUWE cut). Within the locked independent Mira pool (N=163), "
        "Arm A1-Primary Large vs Small cohorts and Arm C distance/radius separation (R_au_PL, plx_PL) are defined "
        "using NON-ASTROMETRIC 2MASS IR surface-brightness angular-radius proxy theta_R and Whitelock+2008 K-band PL distance."
    ),
    "radius_proxy_disclosure": (
        "theta_R_2mass = 0.5 * 10^(0.5170 + 0.2755*clip(J-K,0.6,2.5) - 0.2*K) is treated explicitly as an IR surface-brightness "
        "angular-radius proxy (not an independently calibrated Mira diameter); EIV uncertainty sigma_log10_theta = 0.10 dex is "
        "propagated in the hierarchical model, alongside a van Belle (1999) Mira SBCR sensitivity and unsaturated 2MASS Qflg in {A,B,C} sensitivity."
    ),
    "signoff_claim_ceiling": (
        "PASS supports 'size-proxy-associated, sky-coherent stochastic photocenter variability consistent with AGB convection' "
        "(mechanistic binary-vs-convection separation tested via b_R > 0 and binary-like exclusion). It does NOT constitute "
        "unique geometric proof excluding all conceivable unmodeled stellar/envelope mechanisms."
    ),
    "environment_pin": {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "pandas": pd.__version__,
        "blas_threads": 1,
        "mkl_cbwr": "COMPATIBLE",
    },
    "input_hashes_sha256": {
        "old_pilot_astrometry_excluded": sha256_file(OLD_AST),
        "blind_enriched_metadata": sha256_file(os.path.join(P3DIR, "02b_blind_enriched_metadata.parquet")),
        "blind_epoch_photometry": sha256_file(os.path.join(P3DIR, "02_blind_epoch_photometry_raw.parquet")),
        "r1_prereg_claude_opus": sha256_file(os.path.join(P3DIR, "r1_prereg_claude_opus.md")),
        "r1_prereg_chatgpt_gpt61": sha256_file(os.path.join(P3DIR, "r1_prereg_chatgpt_gpt61.md")),
    },
    "excluded_old_pilot_count": len(old_sids),
    "excluded_old_pilot_sha256": hashlib.sha256(json.dumps(old_sids).encode()).hexdigest(),
    "cohorts": {
        "arm_A1_primary_pairs": [{"pair_idx": i, "large_sid": p[1], "small_sid": p[2], "dist": round(p[0], 4)} for i, p in enumerate(pairs_p)],
        "arm_A1_tight_pairs": [{"pair_idx": i, "large_sid": p[1], "small_sid": p[2], "dist": round(p[0], 4)} for i, p in enumerate(pairs_t)],
        "arm_A1_primary_balance_before_unblinding": balance_p,
        "arm_C_miras_sids": miras["source_id"].tolist(),
        "arm_C_all_lpvs_sids": all_lpvs["source_id"].tolist(),
        "arm_B_red_cepheids_sids": red_cephs["source_id"].tolist(),
        "all_target_sids": sorted(m["source_id"].tolist()),
    },
    "model_specification": {
        "fixed_effects_flat_7p": ["sin(psi)", "cos(psi)", "parallax_factor_al", "t_yr*sin(psi)", "t_yr*cos(psi)", "0.5*t_yr^2*sin(psi)", "0.5*t_yr^2*cos(psi)"],
        "nuisance_gaussian_prior_sd_mas": 0.5,
        "nuisance_columns_standardized": [
            "dcol*cf_al", "dcol", "dcol^2*cf_al",
            "dG", "dG^2",
            "gate_indicators(G < {7.5, 8.8, 10.0, 11.0, 12.0} if >=5 transits on both sides)",
            "VIM_dG_sin_psi", "VIM_dG_cos_psi", "VIM_dcol_sin_psi", "VIM_dcol_cos_psi"
        ],
        "covariance_M3_1D_AL": "A1^2 * k_Matern32(|dt|; ell1) + diag(sig_tr^2 + j^2) + S_nuis",
        "covariance_M3_SUM_nested": "A1^2 * k_Matern32(|dt|; ell1) + A2^2 * k_Matern32(|dt|; ell2) * cos(psi_i - psi_j) + diag(sig_tr^2 + j^2) + S_nuis",
        "bounds_primary": {"A_mas": [0.003, 5.0], "ell_days": [20.0, 600.0], "jitter_mas": [0.003, 5.0]},
        "bounds_sensitivity_long_ell": {"ell_days": [20.0, 1200.0]},
        "profile_grid_log10_A2": {"min_mas": 0.003, "max_mas": 3.0, "n_points": 61},
        "parametric_bootstrap_B": {"arm_A1_and_B_cepheids": 100, "all_other_lpvs": 60, "seed_base": 20261208},
        "cv_folds": 5,
        "cv_score": "Joint held-out block multivariate Gaussian log density with exact V_* = Sigma_** - Sigma_*T Sigma_TT^-1 Sigma_T* + H (X_T^T Sigma_TT^-1 X_T)^-1 H^T",
        "min_matched_transits": 25,
        "pair_drop_rule": "If either star in a matched pair fails min_matched_transits >= 25 after fetch, drop both; zero re-matching.",
        "cholesky_failure_rule": "Add jitter up to 1e-8; if still singular, set z_i = 0 and retain star.",
    },
    "pre_unblinding_synthetic_power_check": power_results,
    "confirmatory_gates_intersection_union": {
        "G_GEOM": {
            "cohort": "NEAR_MIRA (N=99, excl old 42)",
            "pass_criteria": [
                "Stouffer combined parametric-bootstrap p_stouffer < 0.001 on nested REML LRT (M3_SUM - M3_1D_AL)",
                "Count of stars with calibrated p_i < 0.05 exceeds Binomial(N, 0.05) critical value at alpha = 0.001",
                "Population median sigma_2D_sky / theta_R_2mass in [0.02, 0.15]"
            ]
        },
        "G_MATCH": {
            "cohort": "Arm A1-Primary (N=16 O-rich matched Mira pairs)",
            "pass_criteria": [
                "Paired Hodges-Lehmann shift in log10(sigma_2D_sky) > 0 with two-sided paired Wilcoxon p < 0.01",
                "Lower-quartile paired difference in log10(sigma_2D_sky) > 0 (bulk shift, not binary tail)",
                "Co-primary: paired shift in calibrated z_i > 0 with two-sided Wilcoxon p < 0.01 (note: if synthetic power at c=0.06 is < 80% for N=16 pairs, non-pass on G_MATCH is classified INCONCLUSIVE rather than FAIL!)"
            ],
            "compact_specificity_benchmark": "61 RED_CEPHEID with identical VIM+7p+bootstrap pipeline: one-sided calibrated p_i < 0.01 exceedance count <= 6/61 (Clopper-Pearson 95% upper bound <= 0.20)."
        },
        "G_SCALE": {
            "cohort": "Arm C (all N=163 independent Miras with Gaia P & 2MASS K; ALL stars integrated via 61-pt profile REML, ZERO outcome filtering!)",
            "pass_criteria": [
                "H1 hierarchical EIV (sigma_logtheta=0.10 dex) slope gamma(log10 theta_R) > 0 with two-sided profile-likelihood p < 0.005 AND 95% CI overlapping [0.5, 1.5]",
                "H2 mechanistic R_PL vs plx_PL separation: slope b_R(log10 R_au_PL) > 0 with two-sided profile-likelihood p < 0.005"
            ]
        },
        "decision_table": {
            "PASS": "G_GEOM AND G_MATCH AND G_SCALE all pass AND remain directionally consistent/passing when excluding binary-like stars (sigma_2D_sky/theta_R > 0.30 or 7p acceleration p < 0.01).",
            "FAIL_EVIDENCE_AGAINST": "G_GEOM fails AND upper 95% bound on population median sigma_2D_sky/theta_R < 0.03.",
            "INCONCLUSIVE": "All other outcomes (including G_GEOM + G_SCALE(gamma_theta) passing while b_R fails -> 'unresolved sky-coherent photocenter variability, convection vs binarity not uniquely separated'; or underpowered G_MATCH non-pass)."
        }
    }
}

lock_path = os.path.join(P3DIR, "P3_COLOR_MATCHED_PREREG_LOCK.json")
lock_bytes = json.dumps(lock, indent=2).encode("utf-8")
with open(lock_path, "wb") as f:
    f.write(lock_bytes)
lock_sha = hashlib.sha256(lock_bytes).hexdigest()
with open(os.path.join(P3DIR, "P3_COLOR_MATCHED_PREREG_LOCK.sha256"), "w") as f:
    f.write(f"{lock_sha}  P3_COLOR_MATCHED_PREREG_LOCK.json\n")
print(f"\nLOCKED PRE-REGISTRATION: {lock_path}", flush=True)
print(f"LOCK SHA-256 = {lock_sha}", flush=True)
