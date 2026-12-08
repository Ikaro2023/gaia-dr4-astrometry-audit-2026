"""
05g_visit_collapsed_exploratory.py
STRICTLY POST-UNBLINDING EXPLORATORY MECHANISTIC CHECK (DOES NOT OVERRIDE LOCKED P3-V2 VERDICT!).
1. Checks visit-level PFOV-FFOV half-diff RMS across ALL P3-v1 + P3-v2 cohorts (BP-RP 3.0 -> 7.5).
2. Collapses each 2-day visit (strictly averaging balanced PFOV + FFOV where both exist, or visit mean)
   on ALL 155 P3-v2 ungated Miras to cancel the 83%-variance visit-level PFOV-FFOV oscillation,
   and runs exact nested REML (M3_SUM vs M3_1D_AL) + 61pt profile + 5-fold CV + B=40 Cholesky bootstrap!
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import json, math, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
from scipy import stats
from scipy.linalg import cho_solve

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
P3V1 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched"
sys.path.insert(0, OUT)
import importlib.util
spec = importlib.util.spec_from_file_location("p3v2", os.path.join(OUT, "05_run_locked_p3v2_ungated_analysis.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


def collapse_visits_balanced(grp):
    """Collapse 2-day visits: average PFOV mean & FFOV mean equally when both present (cancels +-delta_v!)."""
    grp = grp.sort_values("t_days_2010").reset_index(drop=True)
    td = grp["t_days_2010"].to_numpy(float)
    fov = ((grp["transit_id"].to_numpy(np.int64) >> 15) & 1)
    vis = []; cur = [0]
    for i in range(1, len(td)):
        if td[i] - td[cur[0]] <= 2.0: cur.append(i)
        else: vis.append(cur); cur = [i]
    vis.append(cur)
    out = []
    for v in vis:
        vi = np.array(v)
        p_i = vi[fov[vi] == 0]; f_i = vi[fov[vi] == 1]
        if len(p_i) > 0 and len(f_i) > 0:
            w = np.zeros(len(vi), dtype=float)
            for k, idx in enumerate(vi):
                w[k] = 0.5 / len(p_i) if fov[idx] == 0 else 0.5 / len(f_i)
            both = True
        else:
            w = np.ones(len(vi), dtype=float) / len(vi)
            both = False
        sub = grp.iloc[vi]
        psi_v = sub["psi_rad"].to_numpy(float)
        psi_bar = float(np.arctan2(np.sum(w * np.sin(psi_v)), np.sum(w * np.cos(psi_v))))
        sig_v = sub["sig"].to_numpy(float)
        # Formal error of weighted average + extra penalty for single-FOV visits (0.25 mas)
        sig_bar = math.sqrt(float(np.sum((w * sig_v) ** 2)) + (0.0 if both else 0.25 ** 2))
        out.append({
            "t_days_2010": float(np.sum(w * sub["t_days_2010"].to_numpy(float))),
            "t_yr_2017_5": float(np.sum(w * sub["t_yr_2017_5"].to_numpy(float))),
            "psi_rad": psi_bar,
            "pf": float(np.sum(w * sub["pf"].to_numpy(float))),
            "y": float(np.sum(w * sub["y"].to_numpy(float))),
            "sig": sig_bar,
            "g_ep": float(np.sum(w * sub["g_ep"].to_numpy(float))),
            "bprp_ep": float(np.sum(w * sub["bprp_ep"].to_numpy(float))),
            "colour_factor_al": float(np.sum(w * sub["colour_factor_al"].to_numpy(float))),
            "has_both_fov": both,
        })
    return pd.DataFrame(out)


def run_star_vis(task):
    sid, gd = task
    td, ty, psi, pf, y, sig = gd["td"], gd["ty"], gd["psi"], gd["pf"], gd["y"], gd["sig"]
    g_ep, bprp_ep, cf_al = gd["g_ep"], gd["bprp_ep"], gd["cf_al"]
    n = len(y)
    X_fix, X_nuis, _ = m.build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al)
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig**2) + (m.NUIS_PRIOR_VAR * (X_nuis @ X_nuis.T) if X_nuis.shape[1] > 0 else 0.0)
    ll_m2, j_m2 = m.fit_m2_white(y, X_fix, base_S)
    ll_1d, p_1d = m.fit_gp_1comp(y, X_fix, dt, C_ang, base_S, mode="1d", fast=False)
    ll_sum, p_sum, _ = m.fit_m3_sum(y, X_fix, dt, C_ang, base_S, p_1d, ll_1d, fast=False)
    lrt = max(0.0, 2.0 * (ll_sum - ll_1d))
    prof = m.compute_profile_a2_61pt(y, X_fix, dt, C_ang, base_S, p_sum)
    cv = m.exact_joint_cv_block_lpd(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, n_folds=5)
    S_1d = base_S + (p_1d[0]**2) * m.matern32_corr(dt, p_1d[1]) + (p_1d[2]**2) * np.eye(n)
    L_1d = np.linalg.cholesky(S_1d + 1e-10 * np.eye(n))
    rng = np.random.default_rng(20261208 + (int(sid) % 1000000007))
    bl = np.empty(40, dtype=float)
    for b in range(40):
        ys = L_1d @ rng.standard_normal(n)
        l1b, p1b = m.fit_gp_1comp(ys, X_fix, dt, C_ang, base_S, mode="1d", fast=True)
        l2b, _, _ = m.fit_m3_sum(ys, X_fix, dt, C_ang, base_S, p1b, l1b, fast=True)
        bl[b] = max(0.0, 2.0 * (l2b - l1b))
    ng = int(np.sum(bl > lrt + 1e-9)); ne = int(np.sum(np.abs(bl - lrt) <= 1e-9))
    p_boot = float((1 + ng + ne) / 41.0)
    z_mid = float(stats.norm.isf(min(max((0.5 + ng + 0.5 * ne) / 41.0, 1e-12), 1.0 - 1e-12)))
    return {
        "source_id": int(sid), "n_vis": int(n),
        "jit_m2_vis": float(j_m2), "jit_sum_vis": float(p_sum[4]),
        "A1_al_vis": float(p_sum[0]), "sigma_2d_sky_vis": float(math.sqrt(2.0) * p_sum[2]),
        "lrt_vis": float(lrt), "p_boot_vis": p_boot, "z_mid_vis": z_mid,
        "cv_dlpd_sum_vs_1d_vis": float(cv["m3_sum"] - cv["m3_1d_al"]),
        "cv_dlpd_sum_vs_m2_vis": float(cv["m3_sum"] - cv["m2_full"]),
    }, prof, bl


if __name__ == "__main__":
    t0 = time.time()
    # 1. Check PFOV-FFOV visit-level oscillation across P3-v1 cohorts too!
    print("=== 1. VISIT-LEVEL PFOV-FFOV OSCILLATION AMPLITUDE ACROSS BP-RP (P3-v1 266 STARS) ===", flush=True)
    df1 = pd.read_parquet(os.path.join(P3V1, "06_per_star_reml_cv_bootstrap.parquet"))
    tr1 = pd.read_parquet(os.path.join(P3V1, "05_locked_merged_transits.parquet"))
    r1_list = []
    for sid, grp in tr1.groupby("source_id"):
        grp = grp.sort_values("t_days_2010")
        if len(grp) < 25: continue
        td = grp["t_days_2010"].to_numpy(float); fov = ((grp["transit_id"].to_numpy(np.int64) >> 15) & 1)
        X_f, X_n, _ = m.build_design_matrices(td, grp["t_yr_2017_5"].to_numpy(float), grp["psi_rad"].to_numpy(float), grp["pf"].to_numpy(float), grp["g_ep"].to_numpy(float), grp["bprp_ep"].to_numpy(float), grp["colour_factor_al"].to_numpy(float))
        S0 = np.diag(grp["sig"].to_numpy(float)**2 + 0.15**2) + (m.NUIS_PRIOR_VAR * (X_n @ X_n.T) if X_n.shape[1] > 0 else 0.0)
        d0 = m.reml_details(grp["y"].to_numpy(float), X_f, S0)
        r = grp["y"].to_numpy(float) - X_f @ d0[1]
        if X_n.shape[1] > 0: r = r - X_n @ (m.NUIS_PRIOR_VAR * (X_n.T @ cho_solve(d0[2], r, check_finite=False)))
        vis = []; cur = [0]
        for i in range(1, len(td)):
            if td[i] - td[cur[0]] <= 2.0: cur.append(i)
            else: vis.append(cur); cur = [i]
        vis.append(cur)
        dh, av = [], []
        for v in vis:
            vi = np.array(v); p_i = vi[fov[vi] == 0]; f_i = vi[fov[vi] == 1]
            if len(p_i) > 0 and len(f_i) > 0:
                dh.append(0.5 * (float(np.mean(r[p_i])) - float(np.mean(r[f_i]))))
                av.append(0.5 * (float(np.mean(r[p_i])) + float(np.mean(r[f_i]))))
        r1_list.append({"source_id": int(sid), "rms_tr": float(np.std(r)), "rms_fov_hd": float(np.sqrt(np.mean(np.array(dh)**2))) if dh else np.nan, "rms_avg": float(np.std(av)) if len(av) >= 5 else np.nan})
    d1v = df1.merge(pd.DataFrame(r1_list), on="source_id")
    for pl in ["RED_CEPHEID", "FAR_SRV", "NEAR_SRV", "FAR_MIRA", "NEAR_MIRA"]:
        sub = d1v[d1v["pool"] == pl]
        print(f"  [P3v1 {pl:11s}] N={len(sub):2d} | BP-RP={sub['med_bprp_ep'].median():.2f} | G={sub['med_G_ep'].median():.2f} | rms_tr={sub['rms_tr'].median():.4f} | rms_FOV_halfdiff={sub['rms_fov_hd'].median():.4f} | rms_PFOV+FFOV_avg={sub['rms_avg'].median():.4f}", flush=True)

    # 2. Run visit-collapsed (PFOV+FFOV cancelled!) exploratory nested REML on ALL 155 P3-v2 ungated Miras!
    print("\n=== 2. EXPLORATORY VISIT-COLLAPSED (PFOV+FFOV CANCELLED) REML ON 155 P3-V2 UNGATED MIRAS ===", flush=True)
    lock = json.loads(open(os.path.join(OUT, "P3_V2_UNGATED_PREREG_LOCK.json")).read())
    df2 = pd.read_parquet(os.path.join(OUT, "05_per_star_ungated.parquet"))
    tr2 = pd.read_parquet(os.path.join(OUT, "04_ungated_merged_transits.parquet"))
    tasks = []
    for sid, grp in tr2.groupby("source_id"):
        vc = collapse_visits_balanced(grp)
        if len(vc) < 18: continue
        tasks.append((int(sid), {
            "td": vc["t_days_2010"].to_numpy(float), "ty": vc["t_yr_2017_5"].to_numpy(float),
            "psi": vc["psi_rad"].to_numpy(float), "pf": vc["pf"].to_numpy(float),
            "y": vc["y"].to_numpy(float), "sig": vc["sig"].to_numpy(float),
            "g_ep": vc["g_ep"].to_numpy(float), "bprp_ep": vc["bprp_ep"].to_numpy(float),
            "cf_al": vc["colour_factor_al"].to_numpy(float),
        }))
    recs, prof_m, boot_m = [], {}, {}
    with ProcessPoolExecutor(max_workers=12) as ex:
        for f in as_completed([ex.submit(run_star_vis, t) for t in tasks]):
            r, p, bl = f.result()
            recs.append(r); prof_m[r["source_id"]] = p; boot_m[r["source_id"]] = bl
    dfv = df2.merge(pd.DataFrame(recs), on="source_id", how="inner").sort_values("source_id").reset_index(drop=True)
    dfv.to_parquet(os.path.join(OUT, "05g_post_unblinding_visit_collapsed.parquet"), index=False)

    prim_ids = set(int(s) for s in lock["cohorts"]["primary_zero_gate_unsat_A_sids"])
    xl_ids = set(int(s) for s in lock["cohorts"]["ungated_XL_zero_gate_sids"])
    zg_ids = set(int(s) for s in lock["cohorts"]["extended_zero_gate_allQ_sids"])

    for lbl, sub in [
        ("UNGATED_SMALL_A_ZG", dfv[(dfv["source_id"].isin(prim_ids)) & (dfv["subpool"] == "UNGATED_SMALL_A")]),
        ("UNGATED_LARGE_A_ZG", dfv[(dfv["source_id"].isin(prim_ids)) & (dfv["subpool"] == "UNGATED_LARGE_A")]),
        ("UNGATED_XL_ANYQ_ZG", dfv[dfv["source_id"].isin(xl_ids)]),
        ("PRIMARY_ALL_ZG_A", dfv[dfv["source_id"].isin(prim_ids)]),
    ]:
        emp = m.empirical_combined_bootstrap(sub["lrt_vis"].to_numpy(float), np.vstack([boot_m[int(s)] for s in sub["source_id"]]), n_mc=10000, seed=42)
        p_cv = float(stats.wilcoxon(sub["cv_dlpd_sum_vs_1d_vis"]).pvalue)
        print(f"  [{lbl:18s}] N={len(sub):3d} (n_vis={sub['n_vis'].median():.0f}) | jit_m2={sub['jit_m2_vis'].median():.4f} jit_s={sub['jit_sum_vis'].median():.4f} | sig2D={sub['sigma_2d_sky_vis'].median():.4f} | frac(LRT=0)={100*(sub['lrt_vis']<=1e-9).mean():.0f}% | p<.05={int((sub['p_boot_vis']<0.05).sum())}/{len(sub)} | emp_p_z={emp['emp_p_stouffer_z']:.4f} (Z={emp['emp_standardized_Z']:+.2f}), emp_p_lrt={emp['emp_p_sum_lrt']:.4f} | CV_vis={sub['cv_dlpd_sum_vs_1d_vis'].median():+.4f} (p={p_cv:.4f})", flush=True)

    sub_p = dfv[dfv["source_id"].isin(prim_ids)].reset_index(drop=True)
    sub_z = dfv[dfv["source_id"].isin(zg_ids)].reset_index(drop=True)
    ctrl_6 = ["log_sig_al_pred", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "logP", "log10_ntr"]
    h_p = m.fit_hier_multistart_repaired(sub_p, np.vstack([prof_m[int(s)] for s in sub_p["source_id"]]), ["log10_thetaR"] + ctrl_6)
    h_z = m.fit_hier_multistart_repaired(sub_z, np.vstack([prof_m[int(s)] for s in sub_z["source_id"]]), ["log10_thetaR"] + ctrl_6)
    print(f"\n  [EXPLORATORY VISIT-AVG H1_130_ZG_A] N={h_p['N']} tau={h_p['tau_dex']:.3f} | gamma(log10_thetaR)={h_p['coefficients']['log10_thetaR']['estimate']:+.3f} (CI {h_p['coefficients']['log10_thetaR']['ci95']}, p={h_p['coefficients']['log10_thetaR']['p']:.3e})", flush=True)
    print(f"  [EXPLORATORY VISIT-AVG H1_146_ZG  ] N={h_z['N']} tau={h_z['tau_dex']:.3f} | gamma(log10_thetaR)={h_z['coefficients']['log10_thetaR']['estimate']:+.3f} (CI {h_z['coefficients']['log10_thetaR']['ci95']}, p={h_z['coefficients']['log10_thetaR']['p']:.3e})", flush=True)
    for ycol in ["sigma_2d_sky_vis", "jit_sum_vis", "jit_m2_vis", "A1_al_vis"]:
        rr, pr = stats.spearmanr(sub_p["theta_R_2mass"], sub_p[ycol])
        rp, pp = m.partial_spearman(sub_p, ycol, "log10_thetaR", ctrl_6)
        print(f"  [EXPLORATORY VISIT-AVG partial rho] {ycol:18s}: raw={rr:+.3f} (p={pr:.2e}) | partial={rp:+.3f} (p={pp:.2e})", flush=True)
    print(f"\nDONE 05g in {time.time()-t0:.1f}s!", flush=True)
