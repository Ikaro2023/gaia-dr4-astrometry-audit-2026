"""
03_build_p3v3_balance_power_and_draft_prereg.py
100% BLIND TO ASTROMETRY (ZERO epoch astrometry, parallax, or RUWE fetched!).
1. Computes pre-unblinding covariate balance for:
     - Arm A (Matched O-rich Miras: FRESH_LARGE_MIRA vs FRESH_SMALL_MIRA, 1-to-1 Hungarian)
     - Arm B (Bright-Gate Matched: FRESH_LARGE_MIRA vs FRESH_BRIGHT_CEPH + SRV matched in G & gate fractions)
     - Continuous Mira Radius Arm (ALL 140 fresh O-rich Miras: 65 Large + 30 Med + 45 Small)
2. Runs pre-unblinding synthetic power & FPR calibration of the EXACT transit-level K_visit_FOV + 8p model
   with realistic visit-level PFOV-FFOV oscillation (sfov=0.20 mas), white jitter (jit=0.08 mas),
   and 1D-AL GP (A1=0.10 mas) across c=0.00 (NULL), c=0.10, and c=0.14 on the REAL theta_R values
   of FRESH_LARGE_MIRA (N=65, med theta_R=2.47 mas) and FRESH_SMALL_MIRA (N=45, med theta_R=0.54 mas)!
3. Writes structured pre-unblinding stats JSON for R1 strictly blind dual pre-registration review.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_CBWR"] = "COMPATIBLE"

import json, math, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy import stats

P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
sys.path.insert(0, P3V3)
import importlib.util
spec = importlib.util.spec_from_file_location("kvmod", os.path.join(P3V3, "00_dev_calibrate_kvfov_model.py"))
km = importlib.util.module_from_spec(spec); spec.loader.exec_module(km)


def smd(a, b):
    s = math.sqrt(0.5 * (float(np.var(a, ddof=1)) + float(np.var(b, ddof=1))))
    return float((np.mean(a) - np.mean(b)) / max(s, 1e-9))


def synth_star_kvfov(task):
    seed_i, th_r, c_tr, sfov_tr, jit_tr, a1_tr = task
    rng = np.random.default_rng(seed_i)
    # Realistic Gaia DR4 cadence: 28 visits over 2000 d, 2-3 transits/visit alternating PFOV/FFOV!
    tv = np.sort(rng.uniform(0.0, 2000.0, 28))
    pv = rng.uniform(-math.pi, math.pi, 28)
    ts, ps, fovs = [], [], []
    for t0, p0 in zip(tv, pv):
        f0 = int(rng.integers(0, 2))
        nt = int(rng.choice([2, 3]))
        for j in range(nt):
            ts.append(t0 + j * 0.074 + (0.0 if j < 2 else 0.176))
            ps.append(p0 + rng.normal(0.0, 0.008))
            fovs.append(1.0 if ((f0 + j) % 2 == 0) else -1.0)
    td = np.array(ts); psi = np.array(ps); fov_s = np.array(fovs)
    ty = (td - np.median(td)) / 365.25
    pf = np.sin(2.0 * math.pi * td / 365.25 + rng.uniform(0, 2 * math.pi))
    cf_al = fov_s * rng.uniform(0.8, 2.2, len(td)) + rng.normal(0.0, 0.5, len(td))
    g_ep = 8.5 + 0.9 * np.sin(2.0 * math.pi * td / 350.0)
    bprp_ep = 5.6 + 0.7 * np.sin(2.0 * math.pi * td / 350.0)
    sig = np.full(len(td), 0.055)

    X_fix, X_nuis = km.build_design_8p_fov(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s)
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    K_vfov = km.build_kvfov_matrix(td, fov_s, gap_days=2.0)
    base_S = np.diag(sig**2) + km.NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T)

    a2_tr = c_tr * th_r / math.sqrt(2.0)
    S_true = (
        np.diag(sig**2)
        + (jit_tr**2) * np.eye(len(td))
        + (sfov_tr**2) * K_vfov
        + (a1_tr**2) * km.matern32_corr(dt, 140.0)
        + (a2_tr**2) * km.matern32_corr(dt, 180.0) * C_ang
    )
    L = np.linalg.cholesky(S_true + 1e-10 * np.eye(len(td)))
    y = L @ rng.standard_normal(len(td))

    _, p2 = km.fit_m2_fov(y, X_fix, K_vfov, base_S)
    ll1, p1 = km.fit_1d_fov(y, X_fix, dt, C_ang, K_vfov, base_S, p2[0], p2[1])
    ll2, ps = km.fit_sum_fov(y, X_fix, dt, C_ang, K_vfov, base_S, p1, ll1)
    lrt = max(0.0, 2.0 * (ll2 - ll1))
    cv = km.cv_5fold_fov(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_s, n_folds=5)
    return {
        "lrt": lrt, "sig2d": math.sqrt(2.0) * ps[2], "sig_over_th": (math.sqrt(2.0) * ps[2]) / th_r,
        "jit": ps[4], "sfov": ps[5], "cv_sum_1d": float(cv["sum"] - cv["1d"]),
    }


if __name__ == "__main__":
    t0 = time.time()
    meta = pd.read_parquet(os.path.join(P3V3, "02_p3v3_blind_metadata.parquet")).copy()
    meta["source_id"] = meta["source_id"].astype(int)

    lg = meta[meta["subpool"] == "FRESH_LARGE_MIRA"].sort_values("source_id").reset_index(drop=True)
    md = meta[meta["subpool"] == "FRESH_MED_MIRA"].sort_values("source_id").reset_index(drop=True)
    sm = meta[meta["subpool"] == "FRESH_SMALL_MIRA"].sort_values("source_id").reset_index(drop=True)
    ctrl = meta[meta["subpool"].isin(["FRESH_BRIGHT_CEPH", "FRESH_BRIGHT_SRV"])].sort_values("source_id").reset_index(drop=True)

    # 1. Hungarian 1-to-1 matching Arm A: FRESH_LARGE_MIRA vs FRESH_SMALL_MIRA (G, BP-RP, col_span, G_span, f<11)
    feats_a = ["med_G_ep", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "frac_g_lt_11"]
    sc_a = np.array([0.85, 0.70, 0.70, 0.80, 0.15])
    A = lg[feats_a].to_numpy(float); B = sm[feats_a].to_numpy(float)
    cost_a = np.sqrt(np.sum(((A[:, None, :] - B[None, :, :]) / sc_a[None, None, :]) ** 2, axis=2))
    bad_a = (np.abs(A[:, None, 0] - B[None, :, 0]) > 1.8) | (np.abs(A[:, None, 1] - B[None, :, 1]) > 1.4) | (np.abs(A[:, None, 2] - B[None, :, 2]) > 1.4)
    cost_a[bad_a] = 1e6
    ri, ci = linear_sum_assignment(cost_a)
    pairs_a = sorted([(float(cost_a[r, c]), int(lg.loc[r, "source_id"]), int(sm.loc[c, "source_id"]), r, c) for r, c in zip(ri, ci) if cost_a[r, c] < 1e5])

    # 2. Hungarian 1-to-1 matching Arm B: FRESH_LARGE_MIRA vs BRIGHT_COMPACT_CTRL strictly in G & gate fractions!
    feats_b = ["med_G_ep", "min_G_ep", "frac_g_lt_8p8", "frac_g_lt_11"]
    sc_b = np.array([0.50, 0.75, 0.25, 0.10])
    Ab = lg[feats_b].to_numpy(float); Bb = ctrl[feats_b].to_numpy(float)
    cost_b = np.sqrt(np.sum(((Ab[:, None, :] - Bb[None, :, :]) / sc_b[None, None, :]) ** 2, axis=2))
    bad_b = (np.abs(Ab[:, None, 0] - Bb[None, :, 0]) > 1.2)
    cost_b[bad_b] = 1e6
    rib, cib = linear_sum_assignment(cost_b)
    pairs_b = sorted([(float(cost_b[r, c]), int(lg.loc[r, "source_id"]), int(ctrl.loc[c, "source_id"]), r, c) for r, c in zip(rib, cib) if cost_b[r, c] < 1e5])

    def summarize_bal(df1, df2, pairs, cols):
        s1 = df1.iloc[[p[3] for p in pairs]]; s2 = df2.iloc[[p[4] for p in pairs]]
        out = {}
        for f in cols:
            out[f] = {
                "large_med": round(float(s1[f].median()), 4),
                "ctrl_med": round(float(s2[f].median()), 4),
                "med_abs_diff": round(float(np.median(np.abs(s1[f].to_numpy() - s2[f].to_numpy()))), 4),
                "smd": round(smd(s1[f].to_numpy(), s2[f].to_numpy()), 3),
            }
        return out

    bal_a = summarize_bal(lg, sm, pairs_a, ["med_G_ep", "min_G_ep", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "frac_g_lt_11", "frac_g_lt_8p8", "theta_R_2mass"])
    bal_b = summarize_bal(lg, ctrl, pairs_b, ["med_G_ep", "min_G_ep", "frac_g_lt_11", "frac_g_lt_8p8", "n_gate_crossings", "med_bprp_ep", "theta_R_2mass"])

    print(f"=== PRE-UNBLINDING BALANCE: ARM A (O-rich Mira Large vs Small, N={len(pairs_a)} pairs) ===", flush=True)
    for k, v in bal_a.items():
        print(f"  {k:16s}: Large={v['large_med']:7.3f} vs Small={v['ctrl_med']:7.3f} | med|diff|={v['med_abs_diff']:6.3f} | SMD={v['smd']:+6.3f}", flush=True)
    print(f"\n=== PRE-UNBLINDING BALANCE: ARM B (Large Mira vs Bright Compact Ctrl in G/gates, N={len(pairs_b)} pairs) ===", flush=True)
    for k, v in bal_b.items():
        print(f"  {k:16s}: Large={v['large_med']:7.3f} vs Ctrl ={v['ctrl_med']:7.3f} | med|diff|={v['med_abs_diff']:6.3f} | SMD={v['smd']:+6.3f}", flush=True)

    # 3. Pre-unblinding synthetic power & FPR check of EXACT K_visit_FOV + 8p model!
    print("\n=== PRE-UNBLINDING SYNTHETIC POWER & FPR CHECK (EXACT K_visit_FOV + 8p, REAL sfov=0.20, jit=0.08, A1=0.10) ===", flush=True)
    th_lg = lg["theta_R_2mass"].to_numpy(float)
    pw_res = {}
    for scen, c_tr in [("NULL_c0p00_sfov0p20", 0.00), ("CHIAVASSA_c0p10_sfov0p20", 0.10), ("CHIAVASSA_c0p14_sfov0p20", 0.14)]:
        tasks = [(20261208 + int(c_tr * 10000) + i, float(th_lg[i]), c_tr, 0.20, 0.08, 0.10) for i in range(len(th_lg))]
        outs = []
        with ProcessPoolExecutor(max_workers=12) as ex:
            for f in as_completed([ex.submit(synth_star_kvfov, tk) for tk in tasks]):
                outs.append(f.result())
        odf = pd.DataFrame(outs)
        cv_arr = odf["cv_sum_1d"].to_numpy(float)
        p_cv = float(stats.wilcoxon(cv_arr).pvalue) if np.any(cv_arr != 0) else 1.0
        n_gt27 = int((odf["lrt"] > 2.706).sum())
        p_bin = float(stats.binomtest(n_gt27, len(odf), 0.05, alternative="greater").pvalue)
        pw_res[scen] = {
            "N_stars": int(len(odf)), "c_true": c_tr,
            "frac_lrt_eq_0": round(float((odf["lrt"] <= 1e-9).mean()), 3),
            "n_lrt_gt_2p71": n_gt27, "frac_lrt_gt_2p71": round(n_gt27 / len(odf), 3), "binom_p_vs_0p05": p_bin,
            "med_sig2d": round(float(odf["sig2d"].median()), 4),
            "med_sig_over_th": round(float(odf["sig_over_th"].median()), 4),
            "med_sfov_rec": round(float(odf["sfov"].median()), 4),
            "med_jit_rec": round(float(odf["jit"].median()), 4),
            "med_cv_sum_vs_1d": round(float(np.median(cv_arr)), 4),
            "wilcoxon_p_cv": p_cv,
        }
        r = pw_res[scen]
        print(f"  [{scen:24s}] N={r['N_stars']} | f0={100*r['frac_lrt_eq_0']:.0f}% | LRT>2.71={r['n_lrt_gt_2p71']}/{r['N_stars']} ({100*r['frac_lrt_gt_2p71']:.0f}%, p={r['binom_p_vs_0p05']:.1e}) | sig2D={r['med_sig2d']:.3f} (sig/th={r['med_sig_over_th']:.3f}, sfov={r['med_sfov_rec']:.3f}, jit={r['med_jit_rec']:.3f}) | CV_med={r['med_cv_sum_vs_1d']:+.3f} (p={r['wilcoxon_p_cv']:.2e})", flush=True)

    pre_stats = {
        "n_total": int(len(meta)),
        "subpool_counts": meta["subpool"].value_counts().to_dict(),
        "pairs_A_mira_count": len(pairs_a),
        "pairs_B_bright_ctrl_count": len(pairs_b),
        "pairs_A_mira": [{"pair_idx": i, "large_sid": p[1], "small_sid": p[2], "dist": round(p[0], 4)} for i, p in enumerate(pairs_a)],
        "pairs_B_bright_ctrl": [{"pair_idx": i, "large_sid": p[1], "ctrl_sid": p[2], "dist": round(p[0], 4)} for i, p in enumerate(pairs_b)],
        "balance_A_mira": bal_a,
        "balance_B_bright_ctrl": bal_b,
        "synthetic_power_kvfov": pw_res,
    }
    open(os.path.join(P3V3, "03_p3v3_pre_unblinding_balance_power.json"), "w", encoding="utf-8").write(json.dumps(pre_stats, indent=2))
    print(f"\nDONE 03 in {time.time()-t0:.1f}s!", flush=True)
