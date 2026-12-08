"""
03_build_ungated_lock_and_power.py
PRE-UNBLINDING COVARIATE BALANCE + SYNTHETIC POWER CHECK + SHA-256 LOCK
FOR P3-v2: 100% UNGATED (frac_g_lt_11 == 0) & 100% 2MASS-UNSATURATED (K_qflg == 'A') O-RICH MIRAS!
ZERO ASTROMETRY HAS BEEN FETCHED OR INSPECTED AT ANY STAGE (NO parallax, NO RUWE, NO epoch astrometry!).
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

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
OLD1 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\prog3_ep_ast_raw.parquet"
OLD2 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched\02b_blind_enriched_metadata.parquet"

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""): h.update(ch)
    return h.hexdigest()

def smd(a, b):
    s = np.sqrt(0.5 * (np.var(a, ddof=1) + np.var(b, ddof=1)))
    return float((np.mean(a) - np.mean(b)) / max(s, 1e-9))

old_sids = sorted(set(pd.read_parquet(OLD1)["source_id"].astype(int)) | set(pd.read_parquet(OLD2)["source_id"].astype(int)))
m = pd.read_parquet(os.path.join(OUT, "02_ungated_blind_metadata.parquet")).copy()
m["source_id"] = m["source_id"].astype(int)
assert len(set(m["source_id"]) & set(old_sids)) == 0, "OVERLAP!"

# Strict zero-gate (frac_g_lt_11 == 0.0) & 2MASS unsaturated (K_qflg == 'A') primary cohort!
u_strict = m[(m["frac_g_lt_11"] == 0.0) & (m["K_qflg"] == "A")].sort_values("source_id").reset_index(drop=True)
u_all_zero_gate = m[m["frac_g_lt_11"] == 0.0].sort_values("source_id").reset_index(drop=True)
lg = u_strict[u_strict["subpool"] == "UNGATED_LARGE_A"].sort_values("source_id").reset_index(drop=True)
sm = u_strict[u_strict["subpool"] == "UNGATED_SMALL_A"].sort_values("source_id").reset_index(drop=True)
xl = u_all_zero_gate[u_all_zero_gate["subpool"] == "UNGATED_XL_ANYQ"].sort_values("source_id").reset_index(drop=True)
print(f"STRICT ZERO-GATE (frac(G<11)==0) & 2MASS 'A' COHORT: N={len(u_strict)} (Large={len(lg)}, Small={len(sm)}) | + XL zero-gate={len(xl)} (total zero-gate={len(u_all_zero_gate)}, all fetched={len(m)})", flush=True)

# 1-to-1 Hungarian matching on (med_G_ep, med_bprp_ep, col_span_95_5, G_span_95_5, logP) with tight calipers!
feats = ["med_G_ep", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "logP"]
scales = np.array([0.45, 0.55, 0.50, 0.65, 0.08])
A = lg[feats].to_numpy(float); B = sm[feats].to_numpy(float)
cost = np.sqrt(np.sum(((A[:, None, :] - B[None, :, :]) / scales[None, None, :]) ** 2, axis=2))
bad = (
    (np.abs(A[:, None, 0] - B[None, :, 0]) > 0.70) |
    (np.abs(A[:, None, 1] - B[None, :, 1]) > 0.85) |
    (np.abs(A[:, None, 2] - B[None, :, 2]) > 0.75) |
    (np.abs(A[:, None, 3] - B[None, :, 3]) > 0.90)
)
cost[bad] = 1e6
ri, ci = linear_sum_assignment(cost)
pairs_p = sorted([(float(cost[r, c]), int(lg.loc[r, "source_id"]), int(sm.loc[c, "source_id"]), r, c) for r, c in zip(ri, ci) if cost[r, c] < 1e5])

# Also tighter sensitivity (|dG|<=0.45, |dbprp|<=0.60, |dcol|<=0.50)
cost_t = cost.copy()
bad_t = (np.abs(A[:, None, 0] - B[None, :, 0]) > 0.45) | (np.abs(A[:, None, 1] - B[None, :, 1]) > 0.60) | (np.abs(A[:, None, 2] - B[None, :, 2]) > 0.50)
cost_t[bad_t] = 1e6
ri_t, ci_t = linear_sum_assignment(cost_t)
pairs_t = sorted([(float(cost_t[r, c]), int(lg.loc[r, "source_id"]), int(sm.loc[c, "source_id"]), r, c) for r, c in zip(ri_t, ci_t) if cost_t[r, c] < 1e5])

sn = lg.iloc[[p[3] for p in pairs_p]]; sf = sm.iloc[[p[4] for p in pairs_p]]
balance = {}
for f in feats + ["min_G_ep", "frac_g_lt_11", "frac_g_lt_12", "n_gate_crossings", "log_sig_al_pred", "G_minus_K", "theta_R_2mass", "plx_PL", "R_au_PL"]:
    balance[f] = {
        "large_med": round(float(sn[f].median()), 4),
        "small_med": round(float(sf[f].median()), 4),
        "med_abs_diff": round(float(np.median(np.abs(sn[f].to_numpy() - sf[f].to_numpy()))), 4),
        "smd": round(smd(sn[f].to_numpy(), sf[f].to_numpy()), 3),
    }

print(f"\n=== LOCKED UNGATED + UNSATURATED MATCHED ARM (N={len(pairs_p)} pairs = {2*len(pairs_p)} Miras; Tight sens={len(pairs_t)} pairs) ===", flush=True)
for k, v in balance.items():
    print(f"  {k:18s}: Large={v['large_med']:7.3f} vs Small={v['small_med']:7.3f} | med|diff|={v['med_abs_diff']:6.3f} | SMD={v['smd']:+6.3f}", flush=True)

# Pre-unblinding synthetic SNR/power check on the ACTUAL ungated precision & theta_R!
# At G ~ 13.5, sig_tr_obs ~ 0.065 mas, jit_1d ~ 0.06 mas (realistic ungated noise floor from RED_CEPHEID/FAR_SRV!),
# vs theta_R_large = 0.90 mas (convection c=0.08 -> sig_2D = 0.072 mas, A2 = 0.051 mas) & XL theta_R = 1.35 mas (sig_2D = 0.108 mas, A2 = 0.076 mas)!
print("\n=== PRE-UNBLINDING SYNTHETIC POWER CHECK AT UNGATED NOISE FLOOR (sig_tr=0.065, A1_AL=0.05, jit=0.04 mas) ===", flush=True)
rng = np.random.default_rng(20261208)
def matern32_corr(dt, ell):
    r = math.sqrt(3.0) * dt / ell
    return (1.0 + r) * np.exp(-r)

def reml_ll(y, X, dt, C, base_d, a1, l1, a2, l2, j):
    n, p = X.shape
    S = base_d + (j * j) * np.eye(n)
    if a1 > 0: S = S + (a1 * a1) * matern32_corr(dt, l1)
    if a2 > 0: S = S + (a2 * a2) * matern32_corr(dt, l2) * C
    try:
        cS = cho_factor(S, lower=True, check_finite=False)
        SiX = cho_solve(cS, X, check_finite=False); Siy = cho_solve(cS, y, check_finite=False)
        cX = cho_factor(X.T @ SiX, lower=True, check_finite=False)
    except np.linalg.LinAlgError:
        return -1e12
    b = cho_solve(cX, X.T @ Siy, check_finite=False); r = y - X @ b
    return -0.5 * (float(r @ cho_solve(cS, r, check_finite=False)) + 2.0 * float(np.sum(np.log(np.diag(cS[0])))) + 2.0 * float(np.sum(np.log(np.diag(cX[0])))) + (n - p) * math.log(2.0 * math.pi))

def fit_fast(y, X, dt, C, bd, two_d=False):
    if not two_d:
        bnds = [(math.log(0.003), math.log(2.0)), (math.log(20.0), math.log(600.0)), (math.log(0.003), math.log(2.0))]
        r = minimize(lambda t: -reml_ll(y, X, dt, C, bd, math.exp(t[0]), math.exp(t[1]), 0.0, 150.0, math.exp(t[2])),
                     x0=[math.log(0.05), math.log(120.0), math.log(0.04)], method="L-BFGS-B", bounds=bnds, options={"maxiter": 60})
        return float(-r.fun), [math.exp(x) for x in r.x]
    ll1, p1 = fit_fast(y, X, dt, C, bd, False)
    bnds = [(math.log(0.003), math.log(2.0)), (math.log(20.0), math.log(600.0)), (math.log(0.003), math.log(2.0)), (math.log(20.0), math.log(600.0)), (math.log(0.003), math.log(2.0))]
    best = (ll1, [p1[0], p1[1], 0.003, 150.0, p1[2]])
    for a2_0 in (0.04, 0.10):
        r = minimize(lambda t: -reml_ll(y, X, dt, C, bd, math.exp(t[0]), math.exp(t[1]), math.exp(t[2]), math.exp(t[3]), math.exp(t[4])),
                     x0=[math.log(max(0.005, p1[0]*0.5)), math.log(p1[1]), math.log(a2_0), math.log(150.0), math.log(max(0.005, p1[2]*0.7))],
                     method="L-BFGS-B", bounds=bnds, options={"maxiter": 80})
        if float(-r.fun) > best[0]:
            best = (float(-r.fun), [math.exp(x) for x in r.x])
    return best

def synth_cadence(n_vis=28):
    tv = np.sort(rng.uniform(0.0, 2000.0, n_vis)); pv = rng.uniform(-np.pi, np.pi, n_vis)
    ts, ps = [], []
    for t0, p0 in zip(tv, pv):
        for j in range(int(rng.choice([2, 3]))):
            ts.append(t0 + j * 0.074); ps.append(p0 + rng.normal(0.0, 0.005))
    td = np.array(ts); psi = np.array(ps); ty = (td - np.median(td)) / 365.25
    pf = np.sin(2.0 * np.pi * td / 365.25 + rng.uniform(0, 2*np.pi))
    X = np.column_stack([np.sin(psi), np.cos(psi), pf, np.sin(psi)*ty, np.cos(psi)*ty, 0.5*np.sin(psi)*ty**2, 0.5*np.cos(psi)*ty**2])
    return X, np.abs(td[:, None] - td[None, :]), np.cos(psi[:, None] - psi[None, :])

# Check single-star & matched-pair power across 30 pairs at c=0.00, c=0.08, c=0.12 (both low-noise 0.055 and higher-noise 0.12 mas)!
pw = {}
for scen, c_tr, jit_tr in [("NULL_c0_lownoise", 0.0, 0.04), ("CONV_c0p08_lownoise", 0.08, 0.04), ("CONV_c0p12_lownoise", 0.12, 0.04), ("CONV_c0p10_highnoise", 0.10, 0.12)]:
    n_mc = 15
    p_amp_ok, p_lrt_ok = 0, 0
    recs_r = []
    for _ in range(n_mc):
        dls, dlrt = [], []
        for i in range(len(pairs_p)):
            thL, thS = float(sn.iloc[i]["theta_R_2mass"]), float(sf.iloc[i]["theta_R_2mass"])
            out_p = []
            for th in (thL, thS):
                X, dt, C = synth_cadence(26); n = len(X)
                K = (0.05**2)*matern32_corr(dt, 120.0) + ((c_tr*th/math.sqrt(2.0))**2)*matern32_corr(dt, 150.0)*C + (0.065**2 + jit_tr**2)*np.eye(n)
                L = np.linalg.cholesky(K + 1e-10*np.eye(n))
                y = L @ rng.standard_normal(n)
                bd = (0.065**2)*np.eye(n)
                ll1, _ = fit_fast(y, X, dt, C, bd, False)
                ll2, p2 = fit_fast(y, X, dt, C, bd, True)
                out_p.append((max(0.0, 2.0*(ll2 - ll1)), math.sqrt(2.0)*p2[2]))
            dlrt.append(out_p[0][0] - out_p[1][0])
            dls.append(math.log10(max(out_p[0][1], 0.00424)) - math.log10(max(out_p[1][1], 0.00424)))
            if c_tr > 0: recs_r.append(out_p[0][1] / thL)
        if np.any(np.array(dls) != 0) and stats.wilcoxon(dls).pvalue < 0.01 and np.median(dls) > 0: p_amp_ok += 1
        if np.any(np.array(dlrt) != 0) and stats.wilcoxon(dlrt).pvalue < 0.01 and np.median(dlrt) > 0: p_lrt_ok += 1
    pw[scen] = {"n_mc": n_mc, "n_pairs": len(pairs_p), "amp_pass_rate": round(p_amp_ok/n_mc, 3), "lrt_pass_rate": round(p_lrt_ok/n_mc, 3), "med_sig_over_th": round(float(np.median(recs_r)), 4) if recs_r else None}
    print(f"  [{scen:22s}] N_pairs={len(pairs_p)} | amp_p<.01={p_amp_ok}/{n_mc} ({100*p_amp_ok/n_mc:.0f}%) | lrt_p<.01={p_lrt_ok}/{n_mc} ({100*p_lrt_ok/n_mc:.0f}%) | med(sig/th)={pw[scen]['med_sig_over_th']}", flush=True)

# Write immutable SHA-256 lock BEFORE fetching a single byte of astrometry!
lock = {
    "protocol_id": "P3_V2_UNGATED_UNSATURATED_MIRA_RESOLUTION_LOCK",
    "locked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "strictly_classical": True,
    "zero_astrometry_pool_selection": True,
    "blind_status": "LOCKED BEFORE FETCHING ANY GAIA DR4 PARALLAX, RUWE, OR EPOCH ASTROMETRY!",
    "excluded_prior_stars_count": len(old_sids),
    "excluded_prior_stars_sha256": hashlib.sha256(json.dumps(old_sids).encode()).hexdigest(),
    "input_hashes_sha256": {
        "blind_metadata": sha256_file(os.path.join(OUT, "02_ungated_blind_metadata.parquet")),
        "blind_epoch_photometry": sha256_file(os.path.join(OUT, "02_ungated_blind_epoch_photometry_raw.parquet")),
    },
    "cohorts": {
        "primary_zero_gate_unsat_A_sids": u_strict["source_id"].tolist(),
        "extended_zero_gate_allQ_sids": u_all_zero_gate["source_id"].tolist(),
        "ungated_XL_zero_gate_sids": xl["source_id"].tolist(),
        "matched_primary_pairs_zero_gate_unsat_A": [{"pair_idx": i, "large_sid": p[1], "small_sid": p[2], "dist": round(p[0], 4)} for i, p in enumerate(pairs_p)],
        "matched_tight_pairs_sens": [{"pair_idx": i, "large_sid": p[1], "small_sid": p[2], "dist": round(p[0], 4)} for i, p in enumerate(pairs_t)],
        "matched_primary_balance_before_unblinding": balance,
        "all_155_target_sids": sorted(m["source_id"].tolist()),
    },
    "repaired_numerical_specification": {
        "fixed_effects_7p": "5p astrometry + 2p acceleration (exact REML)",
        "nuisance_marginalized": "dcol*cf_al, dcol, dcol^2*cf_al, dG, dG^2, active gate indicators (0 for strict zero-gate!), VIM dG*sin/cos + dcol*sin/cos; prior N(0, 0.5^2 mas^2)",
        "nested_models": "M2_full < M3_1D_AL < M3_SUM (1D-AL + 2D-sky), ell in [20, 600] d, A in [0.003, 5.0] mas",
        "bootstrap": "Exact np.linalg.cholesky(S_1d + 1e-10*I), B=100 for ALL 155 stars; combined Stouffer/sum-LRT p-value calibrated EMPIRICALLY by 10,000 Monte Carlo draws from the actual per-star bootstrap null LRT distributions (zero normal-approx bias!).",
        "hierarchical_profile_reml": "Exact multi-start analytic-gradient extended-tail (1e-4 to 3.0 mas, 180 fine grid pts, tau>=0.05 dex, NO EIV variance-substitution degeneracy, strictly asserting ll_full >= ll_null on every coefficient!).",
        "cv_score": "5-fold contiguous time-blocked joint multivariate Gaussian log density with exact V_* including flat-prior mean uncertainty.",
    },
    "pre_unblinding_power_table": pw,
    "three_outcome_decision_table": {
        "G1_UNGATED_GEOM": "On strict zero-gate + K_qflg=='A' UNGATED_LARGE_A (N=61): empirically-calibrated combined bootstrap p < 0.005 AND median nested CV dLPD(M3_SUM - M3_1D_AL) > 0 (two-sided Wilcoxon p < 0.01).",
        "G2_UNGATED_SCALE": "On ALL strict zero-gate + K_qflg=='A' O-rich Miras (N=130): multi-start extended-tail hierarchical gamma(log10 theta_R) > 0 with p < 0.005 controlling for (log_sig_al_pred, med_bprp, col_span, G_span, logP, log10 n_tr), AND remains positive excluding binary-like stars, AND sigma_2D_sky partial correlation exceeds white jitter partial correlation.",
        "G3_UNGATED_MATCH": f"On matched zero-gate + K_qflg=='A' pairs (N={len(pairs_p)} pairs): Large > Small in paired log10(sigma_2D_sky) (two-sided Wilcoxon p < 0.01) AND paired z_boot (two-sided Wilcoxon p < 0.01).",
        "PROMOTE_PASS": "G1 AND G2 AND G3 all pass.",
        "NEGATIVE_NO_UNGATED_2D_SIGNAL": "G1 fails AND G2 fails (gamma p >= 0.05 on N=130 unsat) AND G3 fails AND extended XL zero-gate (thR~1.35 mas) median nested CV <= 0.",
        "INCONCLUSIVE_AMPLITUDE_ONLY": "All intermediate cases (e.g., G2 amplitude scaling passes in zero-gate/unsat data while per-star nested 2D-vs-1D CV stays null or G3 underpowered)."
    }
}

lp = os.path.join(OUT, "P3_V2_UNGATED_PREREG_LOCK.json")
lb = json.dumps(lock, indent=2).encode("utf-8")
open(lp, "wb").write(lb)
lsha = hashlib.sha256(lb).hexdigest()
open(os.path.join(OUT, "P3_V2_UNGATED_PREREG_LOCK.sha256"), "w").write(f"{lsha}  P3_V2_UNGATED_PREREG_LOCK.json\n")
print(f"\nLOCKED P3-V2 UNGATED PRE-REGISTRATION: {lp}", flush=True)
print(f"LOCK SHA-256 = {lsha}", flush=True)
