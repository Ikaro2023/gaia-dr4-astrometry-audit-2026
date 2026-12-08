"""
06b_fix_bootstrap_cholesky_bug_and_recompute.py
BUG-FIX ONLY (ZERO change to locked hypotheses, cohorts, REML fits, 61-pt profiles, or CV LPDs!).
Fixes the objective software bug in 06_run_locked_color_matched_p3_analysis.py line 250:
  `L_1d = cho_factor(S_1d, lower=True)[0]` left the unzeroed upper triangle of S_1d in L_1d,
  corrupting simulated y* = L_1d @ z_std and inflating boot_lrt_q95 from ~3 to ~22-92!
Replaces it with exact `L_1d = np.linalg.cholesky(S_1d + 1e-10 * np.eye(n))` (strictly lower triangular!),
verifies `max|L_1d @ L_1d.T - S_1d| < 1e-9`, and computes BOTH:
  - exact conservative p_boot = (1 + #{lrt_b >= lrt_obs - 1e-9}) / (B + 1) (for exceedance counts p<0.05, p<0.01)
  - exact finite mid-p (standard for boundary mass at LRT=0):
      p_mid = (0.5 + #{lrt_b > lrt_obs + 1e-9} + 0.5 * #{|lrt_b - lrt_obs| <= 1e-9}) / (B + 1),
      z_mid = Phi^-1(1 - p_mid)   [guaranteed finite, E[z_mid] = 0 under null!]
Re-evaluates ALL locked gates cleanly on the exact same real-data fits!
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_CBWR"] = "COMPATIBLE"

import hashlib, json, math, sys, time, warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
from scipy import stats

warnings.filterwarnings("ignore")
P3DIR = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched"
sys.path.insert(0, P3DIR)
import importlib.util
spec = importlib.util.spec_from_file_location("p3mod", os.path.join(P3DIR, "06_run_locked_color_matched_p3_analysis.py"))
p3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p3)

def run_fixed_bootstrap_star(task):
    sid, g_dict, lrt_obs, B_boot = task
    td = g_dict["t_days_2010"]; ty = g_dict["t_yr_2017_5"]; psi = g_dict["psi_rad"]
    pf = g_dict["pf"]; y = g_dict["y"]; sig = g_dict["sig"]
    g_ep = g_dict["g_ep"]; bprp_ep = g_dict["bprp_ep"]; cf_al = g_dict["colour_factor_al"]
    n = len(y)
    X_fix, X_nuis = p3.build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al)
    dt = np.abs(td[:, None] - td[None, :])
    C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig ** 2) + (p3.NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T) if X_nuis.shape[1] > 0 else 0.0)
    # Refit exact M3_1D_AL (bit-identical to 06!) to reconstruct exact S_1d
    _, p_1d = p3.fit_gp_1comp(y, X_fix, dt, C_ang, base_S, mode="1d", ell_max=600.0, fast=False)
    S_1d = base_S + (p_1d[0] ** 2) * p3.matern32_corr(dt, p_1d[1]) + (p_1d[2] ** 2) * np.eye(n)
    # EXACT LOWER-TRIANGULAR CHOLESKY (fixes cho_factor upper-triangle bug!)
    L_1d = np.linalg.cholesky(S_1d + 1e-10 * np.eye(n))
    cov_err = float(np.max(np.abs(L_1d @ L_1d.T - (S_1d + 1e-10 * np.eye(n)))))
    assert cov_err < 1e-8, f"Cholesky err {cov_err}"

    rng = np.random.default_rng(20261208 + (int(sid) % 1000000007))
    boot_lrts = np.empty(B_boot, dtype=float)
    for b in range(B_boot):
        y_sim = L_1d @ rng.standard_normal(n)
        ll1_b, p1_b = p3.fit_gp_1comp(y_sim, X_fix, dt, C_ang, base_S, mode="1d", ell_max=600.0, fast=True)
        ll2_b, _, _ = p3.fit_m3_sum(y_sim, X_fix, dt, C_ang, base_S, p1_b, ll1_b, ell_max=600.0, fast=True)
        boot_lrts[b] = max(0.0, 2.0 * (ll2_b - ll1_b))

    n_gt = int(np.sum(boot_lrts > lrt_obs + 1e-9))
    n_eq = int(np.sum(np.abs(boot_lrts - lrt_obs) <= 1e-9))
    p_boot = float((1 + n_gt + n_eq) / (B_boot + 1))
    p_mid = float((0.5 + n_gt + 0.5 * n_eq) / (B_boot + 1))
    p_mid = min(max(p_mid, 1e-12), 1.0 - 1e-12)
    z_mid = float(stats.norm.isf(p_mid))
    return {
        "source_id": int(sid),
        "p_boot_fixed": p_boot,
        "p_mid_fixed": p_mid,
        "z_mid_fixed": z_mid,
        "boot_lrt_q50_fixed": float(np.median(boot_lrts)),
        "boot_lrt_q95_fixed": float(np.percentile(boot_lrts, 95)),
        "boot_lrt_q99_fixed": float(np.percentile(boot_lrts, 99)),
        "boot_frac_zero_fixed": float(np.mean(boot_lrts <= 1e-9)),
    }

if __name__ == "__main__":
    t0 = time.time()
    lock = json.loads(open(os.path.join(P3DIR, "P3_COLOR_MATCHED_PREREG_LOCK.json"), "r", encoding="utf-8").read())
    old_out = json.loads(open(os.path.join(P3DIR, "06_locked_p3_results.json"), "r", encoding="utf-8").read())
    df = pd.read_parquet(os.path.join(P3DIR, "06_per_star_reml_cv_bootstrap.parquet"))
    trans = pd.read_parquet(os.path.join(P3DIR, "05_locked_merged_transits.parquet"))

    star_data = {}
    for sid, grp in trans.groupby("source_id"):
        grp = grp.sort_values("t_days_2010")
        if len(grp) < 25: continue
        star_data[int(sid)] = {c: grp[c].to_numpy(float) for c in ["t_days_2010", "t_yr_2017_5", "psi_rad", "pf", "y", "sig", "g_ep", "bprp_ep", "colour_factor_al"]}

    tasks = [(int(r.source_id), star_data[int(r.source_id)], float(r.lrt_sum_vs_1d), int(r.B_boot)) for r in df.itertuples(index=False)]
    print(f"Re-running Cholesky-fixed parametric bootstrap on {len(tasks)} stars (12 workers)...", flush=True)

    rows = []
    done = 0
    with ProcessPoolExecutor(max_workers=12) as ex:
        for f in as_completed([ex.submit(run_fixed_bootstrap_star, t) for t in tasks]):
            rows.append(f.result())
            done += 1
            if done % 40 == 0 or done == len(tasks):
                print(f"  completed {done:3d}/{len(tasks)} ({time.time()-t0:.1f}s)", flush=True)

    dfb = pd.DataFrame(rows)
    df = df.merge(dfb, on="source_id", how="inner")
    # Update primary columns cleanly while preserving old buggy values for full audit transparency!
    df["p_boot_buggy_cho_factor"] = df["p_boot"]
    df["boot_lrt_q95_buggy"] = df["boot_lrt_q95"]
    df["p_boot"] = df["p_boot_fixed"]
    df["p_mid"] = df["p_mid_fixed"]
    df["z_boot"] = df["z_mid_fixed"]
    df["boot_lrt_q95"] = df["boot_lrt_q95_fixed"]
    df.to_parquet(os.path.join(P3DIR, "06_per_star_reml_cv_bootstrap.parquet"), index=False)

    print(f"\n=== CHOLESKY-FIXED NULL BOOTSTRAP CALIBRATION CHECK (ALL 266 STARS) ===", flush=True)
    for pl, sub in df.groupby("pool"):
        print(f"  [{pl:12s}] N={len(sub):3d} | med boot_q95={sub['boot_lrt_q95'].median():.3f} (was {sub['boot_lrt_q95_buggy'].median():.1f}!), frac_zero={100*sub['boot_frac_zero_fixed'].mean():.1f}% | p<.05: {int((sub['p_boot']<0.05).sum())}/{len(sub)} ({100*(sub['p_boot']<0.05).mean():.1f}%) | p<.01: {int((sub['p_boot']<0.01).sum())}/{len(sub)} ({100*(sub['p_boot']<0.01).mean():.1f}%) | med z_mid={sub['z_boot'].median():+.3f}", flush=True)

    # Re-evaluate G-GEOM, G-MATCH, RED_CEPHEID specificity, and overall verdict!
    res_idx = df.set_index("source_id")
    def eval_g_geom(sub_df, label):
        N = len(sub_df)
        z_arr = sub_df["z_boot"].to_numpy(float)
        stouffer_z = float(np.sum(z_arr) / math.sqrt(N))
        stouffer_p = float(stats.norm.sf(stouffer_z))
        n_p05 = int(np.sum(sub_df["p_boot"] < 0.05))
        n_p01 = int(np.sum(sub_df["p_boot"] < 0.01))
        binom_p05 = float(stats.binomtest(n_p05, N, 0.05, alternative="greater").pvalue)
        ratios = sub_df["sigma_2d_over_thetaR"].to_numpy(float)
        med_rat = float(np.median(ratios))
        rng_b = np.random.default_rng(42)
        b_meds = [float(np.median(rng_b.choice(ratios, N, replace=True))) for _ in range(4000)]
        ci95_rat = [round(float(np.percentile(b_meds, 2.5)), 4), round(float(np.percentile(b_meds, 97.5)), 4)]
        passed = bool((stouffer_p < 0.001) and (binom_p05 < 0.001) and (0.02 <= med_rat <= 0.15))
        return {
            "label": label, "N": int(N),
            "stouffer_z": round(stouffer_z, 3), "stouffer_p": stouffer_p,
            "n_boot_p_lt_0p05": n_p05, "frac_boot_p_lt_0p05": round(n_p05 / N, 4), "binom_p_gt_0p05": binom_p05,
            "n_boot_p_lt_0p01": n_p01, "frac_boot_p_lt_0p01": round(n_p01 / N, 4),
            "median_lrt_sum_vs_1d": round(float(sub_df["lrt_sum_vs_1d"].median()), 3),
            "median_boot_lrt_q95": round(float(sub_df["boot_lrt_q95"].median()), 3),
            "median_lrt_visit_perm_null": round(float(sub_df["lrt_visit_perm_null"].median()), 3) if "lrt_visit_perm_null" in sub_df and sub_df["lrt_visit_perm_null"].notna().any() else None,
            "median_cv_dlpd_sum_vs_1d": round(float(sub_df["cv_dlpd_sum_vs_1d"].median()), 3),
            "median_sigma2d_sky_mas": round(float(sub_df["sigma_2d_sky_mas"].median()), 4),
            "median_sigma2d_over_thetaR": round(med_rat, 4),
            "ci95_median_sigma2d_over_thetaR": ci95_rat,
            "n_binary_like": int(sub_df["flag_binary_like"].sum()),
            "n_plx_degen": int(sub_df["flag_plx_degen"].sum()),
            "n_multimodal": int(sub_df["multimodal_flag"].sum()),
            "PASS_G_GEOM": passed,
        }

    nm_df = df[df["pool"] == "NEAR_MIRA"].copy()
    g_geom_all = eval_g_geom(nm_df, "NEAR_MIRA_ALL")
    g_geom_nobin = eval_g_geom(nm_df[~nm_df["flag_binary_like"]], "NEAR_MIRA_EXCL_BINARY_LIKE")
    # Also check Q4 largest-thetaR Miras (descriptive!)
    g_geom_large2 = eval_g_geom(nm_df[nm_df["theta_R_2mass"] >= 2.0], "NEAR_MIRA_thetaR_ge_2mas_DESCRIPTIVE")

    def eval_matched_pairs(pairs_list, label, excl_bin=False):
        rows_p = []
        for p in pairs_list:
            ls, ss = int(p["large_sid"]), int(p["small_sid"])
            rl, rs = res_idx.loc[ls], res_idx.loc[ss]
            if excl_bin and (rl["flag_binary_like"] or rs["flag_binary_like"]): continue
            rows_p.append({
                "pair_idx": p["pair_idx"], "large_sid": ls, "small_sid": ss,
                "sig_L": float(rl["sigma_2d_sky_mas"]), "sig_S": float(rs["sigma_2d_sky_mas"]),
                "d_log_sig": math.log10(max(float(rl["sigma_2d_sky_mas"]), 0.00424)) - math.log10(max(float(rs["sigma_2d_sky_mas"]), 0.00424)),
                "z_L": float(rl["z_boot"]), "z_S": float(rs["z_boot"]),
                "d_z": float(rl["z_boot"] - rs["z_boot"]),
                "p_L": float(rl["p_boot"]), "p_S": float(rs["p_boot"]),
                "cv_L": float(rl["cv_dlpd_sum_vs_1d"]), "cv_S": float(rs["cv_dlpd_sum_vs_1d"]),
                "d_cv": float(rl["cv_dlpd_sum_vs_1d"] - rs["cv_dlpd_sum_vs_1d"]),
                "lrt_L": float(rl["lrt_sum_vs_1d"]), "lrt_S": float(rs["lrt_sum_vs_1d"]),
                "d_lrt": float(rl["lrt_sum_vs_1d"] - rs["lrt_sum_vs_1d"]),
                "th_L": float(rl["theta_R_2mass"]), "th_S": float(rs["theta_R_2mass"]),
            })
        pdf = pd.DataFrame(rows_p)
        n_p = len(pdf)
        d_ls = pdf["d_log_sig"].to_numpy(); d_z = pdf["d_z"].to_numpy(); d_cv = pdf["d_cv"].to_numpy(); d_lrt = pdf["d_lrt"].to_numpy()
        hl_ls = p3.hodges_lehmann_paired(d_ls); hl_z = p3.hodges_lehmann_paired(d_z); hl_cv = p3.hodges_lehmann_paired(d_cv)
        p_wx_ls = float(stats.wilcoxon(d_ls, alternative="two-sided").pvalue) if np.any(d_ls != 0) else 1.0
        p_wx_z  = float(stats.wilcoxon(d_z, alternative="two-sided").pvalue) if np.any(d_z != 0) else 1.0
        p_wx_cv = float(stats.wilcoxon(d_cv, alternative="two-sided").pvalue) if np.any(d_cv != 0) else 1.0
        p_wx_lrt = float(stats.wilcoxon(d_lrt, alternative="two-sided").pvalue) if np.any(d_lrt != 0) else 1.0
        p_sign_ls = float(stats.binomtest(int(np.sum(d_ls > 0)), int(np.sum(d_ls != 0)), 0.5).pvalue) if np.sum(d_ls != 0) else 1.0
        q25_ls = float(np.percentile(d_ls, 25))
        rng_b = np.random.default_rng(42)
        q25_bs = [float(np.percentile(rng_b.choice(d_ls, n_p, replace=True), 25)) for _ in range(4000)]
        hl_bs = [p3.hodges_lehmann_paired(rng_b.choice(d_ls, n_p, replace=True)) for _ in range(2000)]
        pass_gm = bool((hl_ls > 0) and (p_wx_ls < 0.01) and (q25_ls > 0) and (hl_z > 0) and (p_wx_z < 0.01))
        return {
            "label": label, "n_pairs": int(n_p),
            "med_sig2d_large_mas": round(float(pdf["sig_L"].median()), 4),
            "med_sig2d_small_mas": round(float(pdf["sig_S"].median()), 4),
            "hl_d_log10_sig2d": round(hl_ls, 4),
            "ci95_hl_d_log10_sig2d": [round(float(np.percentile(hl_bs, 2.5)), 4), round(float(np.percentile(hl_bs, 97.5)), 4)],
            "wilcoxon_p_d_log10_sig2d": p_wx_ls, "sign_test_p_d_log10_sig2d": p_sign_ls,
            "n_pairs_large_gt_small_sig": int(np.sum(d_ls > 0)), "n_pairs_ties": int(np.sum(d_ls == 0)),
            "q25_d_log10_sig2d": round(q25_ls, 4),
            "ci95_q25_d_log10_sig2d": [round(float(np.percentile(q25_bs, 2.5)), 4), round(float(np.percentile(q25_bs, 97.5)), 4)],
            "med_z_large": round(float(pdf["z_L"].median()), 3), "med_z_small": round(float(pdf["z_S"].median()), 3),
            "hl_d_z": round(hl_z, 3), "wilcoxon_p_d_z": p_wx_z,
            "wilcoxon_p_d_lrt": p_wx_lrt,
            "hl_d_cv_sum_vs_1d": round(hl_cv, 3), "wilcoxon_p_d_cv": p_wx_cv,
            "PASS_G_MATCH": pass_gm,
            "pairs_detail": rows_p,
        }

    gm_p = eval_matched_pairs(lock["cohorts"]["arm_A1_primary_pairs"], "Arm_A1_Primary", False)
    gm_p_nb = eval_matched_pairs(lock["cohorts"]["arm_A1_primary_pairs"], "Arm_A1_Primary_ExclBin", True)
    gm_t = eval_matched_pairs(lock["cohorts"]["arm_A1_tight_pairs"], "Arm_A1_Tight_Sens", False)

    rc_df = df[df["pool"] == "RED_CEPHEID"]
    k01 = int(np.sum(rc_df["p_boot"] < 0.01)); k05 = int(np.sum(rc_df["p_boot"] < 0.05))
    rc_spec = {
        "N": int(len(rc_df)), "k_p_lt_0p01": k01, "rate_p_lt_0p01": round(k01 / len(rc_df), 4),
        "clopper_pearson_upper95_p01": round(p3.clopper_pearson_upper95(k01, len(rc_df)), 4),
        "PASS_specificity_le_6of61": bool(k01 <= 6),
        "k_p_lt_0p05": k05, "rate_p_lt_0p05": round(k05 / len(rc_df), 4),
        "median_boot_lrt_q95": round(float(rc_df["boot_lrt_q95"].median()), 3),
        "median_sigma2d_sky_mas": round(float(rc_df["sigma_2d_sky_mas"].median()), 4),
        "median_lrt_sum_vs_1d": round(float(rc_df["lrt_sum_vs_1d"].median()), 3),
        "median_cv_dlpd_sum_vs_1d": round(float(rc_df["cv_dlpd_sum_vs_1d"].median()), 4),
    }

    pass_g_scale = old_out["gate_3_G_SCALE"]["PASS_G_SCALE"]
    h1_nb_est = old_out["gate_3_G_SCALE"]["sensitivities"]["S4a_H1_excl_binary_like"]["coefficients"]["log10_thetaR"]["estimate"]
    h2_nb_est = old_out["gate_3_G_SCALE"]["sensitivities"]["S4b_H2_excl_binary_like"]["coefficients"]["log10_R_PL"]["estimate"]
    if g_geom_all["PASS_G_GEOM"] and gm_p["PASS_G_MATCH"] and pass_g_scale and g_geom_nobin["PASS_G_GEOM"] and h1_nb_est > 0 and h2_nb_est > 0:
        verdict = "PASS"
    elif (not g_geom_all["PASS_G_GEOM"]) and (g_geom_all["ci95_median_sigma2d_over_thetaR"][1] < 0.03):
        verdict = "FAIL_EVIDENCE_AGAINST"
    else:
        verdict = "INCONCLUSIVE"

    # Update JSON cleanly with explicit bug-fix disclosure!
    old_out["bootstrap_cholesky_bugfix_disclosure"] = (
        "Initial run of 06 used scipy.linalg.cho_factor(S_1d, lower=True)[0] without zeroing the upper triangle, "
        "which corrupted simulated bootstrap datasets (inflating null boot_lrt_q95 to ~22-92) and gave z_boot=-inf at LRT=0. "
        "06b fixed ONLY that software bug using exact np.linalg.cholesky(S_1d + 1e-10*I) and finite mid-p z_mid, "
        "leaving ALL real-data REML fits, 61-pt profile curves, CV LPDs, and hierarchical models 100% unchanged."
    )
    old_out["overall_locked_verdict"] = verdict
    old_out["gate_1_G_GEOM"] = {"all_near_mira": g_geom_all, "excl_binary_like": g_geom_nobin, "descriptive_thetaR_ge_2mas": g_geom_large2}
    old_out["gate_2_G_MATCH"] = {
        "arm_A1_primary": {k: v for k, v in gm_p.items() if k != "pairs_detail"},
        "arm_A1_primary_excl_binary_like": {k: v for k, v in gm_p_nb.items() if k != "pairs_detail"},
        "arm_A1_tight_sensitivity": {k: v for k, v in gm_t.items() if k != "pairs_detail"},
        "compact_specificity_61_red_cepheids": rc_spec,
        "arm_A1_primary_pairs_detail": gm_p["pairs_detail"],
    }
    for pl, sub in df.groupby("pool"):
        old_out["descriptive_pool_summary"][pl].update({
            "med_boot_lrt_q95": round(float(sub["boot_lrt_q95"].median()), 3),
            "med_z_boot": round(float(sub["z_boot"].median()), 3),
            "frac_boot_p_lt_0p05": round(float(np.mean(sub["p_boot"] < 0.05)), 4),
            "frac_boot_p_lt_0p01": round(float(np.mean(sub["p_boot"] < 0.01)), 4),
        })

    out_path = os.path.join(P3DIR, "06_locked_p3_results.json")
    open(out_path, "w", encoding="utf-8").write(json.dumps(old_out, indent=2))

    print("\n" + "=" * 95, flush=True)
    print(f"CHOLESKY-FIXED LOCKED VERDICT: {verdict} (fixed in {time.time()-t0:.1f}s)", flush=True)
    print("=" * 95, flush=True)
    print(f"[G-GEOM NEAR_MIRA N={g_geom_all['N']}] PASS={g_geom_all['PASS_G_GEOM']} | Stouffer z={g_geom_all['stouffer_z']:+.2f} (p={g_geom_all['stouffer_p']:.3e}) | p<.05: {g_geom_all['n_boot_p_lt_0p05']}/{g_geom_all['N']} ({100*g_geom_all['frac_boot_p_lt_0p05']:.1f}%, binom p={g_geom_all['binom_p_gt_0p05']:.3e}) | p<.01: {g_geom_all['n_boot_p_lt_0p01']}/{g_geom_all['N']} | med sig2D/thR={100*g_geom_all['median_sigma2d_over_thetaR']:.2f}% (95%CI {100*g_geom_all['ci95_median_sigma2d_over_thetaR'][0]:.2f}..{100*g_geom_all['ci95_median_sigma2d_over_thetaR'][1]:.2f}%)", flush=True)
    print(f"[G-GEOM EXCL-BIN  N={g_geom_nobin['N']}] PASS={g_geom_nobin['PASS_G_GEOM']} | Stouffer z={g_geom_nobin['stouffer_z']:+.2f} (p={g_geom_nobin['stouffer_p']:.3e}) | p<.05: {g_geom_nobin['n_boot_p_lt_0p05']}/{g_geom_nobin['N']} ({100*g_geom_nobin['frac_boot_p_lt_0p05']:.1f}%, binom p={g_geom_nobin['binom_p_gt_0p05']:.3e}) | med sig2D/thR={100*g_geom_nobin['median_sigma2d_over_thetaR']:.2f}%", flush=True)
    print(f"[G-GEOM thR>=2mas N={g_geom_large2['N']}] Stouffer z={g_geom_large2['stouffer_z']:+.2f} (p={g_geom_large2['stouffer_p']:.3e}) | p<.05: {g_geom_large2['n_boot_p_lt_0p05']}/{g_geom_large2['N']} ({100*g_geom_large2['frac_boot_p_lt_0p05']:.1f}%, binom p={g_geom_large2['binom_p_gt_0p05']:.3e}) | med sig2D/thR={100*g_geom_large2['median_sigma2d_over_thetaR']:.2f}%", flush=True)
    print(f"[G-MATCH A1-PRIM  N={gm_p['n_pairs']} pairs] PASS={gm_p['PASS_G_MATCH']} | HL dlog10(sig)={gm_p['hl_d_log10_sig2d']:+.3f} (Wx p={gm_p['wilcoxon_p_d_log10_sig2d']:.3e}, {gm_p['n_pairs_large_gt_small_sig']}/{gm_p['n_pairs']}>0, ties={gm_p['n_pairs_ties']}) | HL dz={gm_p['hl_d_z']:+.3f} (Wx p={gm_p['wilcoxon_p_d_z']:.3e}) | dLRT Wx p={gm_p['wilcoxon_p_d_lrt']:.3e}", flush=True)
    print(f"[G-MATCH EXCL-BIN N={gm_p_nb['n_pairs']} pairs] HL dlog10(sig)={gm_p_nb['hl_d_log10_sig2d']:+.3f} (Wx p={gm_p_nb['wilcoxon_p_d_log10_sig2d']:.3e}) | HL dz={gm_p_nb['hl_d_z']:+.3f} (Wx p={gm_p_nb['wilcoxon_p_d_z']:.3e})", flush=True)
    print(f"[RED_CEPHEID SPEC N={rc_spec['N']}] PASS={rc_spec['PASS_specificity_le_6of61']} | p<.01: {rc_spec['k_p_lt_0p01']}/{rc_spec['N']} (CP95 upper={rc_spec['clopper_pearson_upper95_p01']:.3f}) | p<.05: {rc_spec['k_p_lt_0p05']}/{rc_spec['N']} ({100*rc_spec['rate_p_lt_0p05']:.1f}%) | med boot_q95={rc_spec['median_boot_lrt_q95']:.3f}", flush=True)
    print(f"SAVED -> {out_path}", flush=True)
