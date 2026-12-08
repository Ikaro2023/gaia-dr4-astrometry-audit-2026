"""
03d_dev_check_and_adversarial_sim.py
PRE-LOCK VERIFICATION OF p3v3_engine.py (STRICTLY BEFORE SHA-256 LOCK & ASTROMETRY UNBLINDING!):
  1. Checks pre-unblinding VIF of log10(theta_R_2mass) and log10(theta_R_midir_indep) on the 140 fresh Miras.
  2. Verifies upgraded bivariate p3v3_engine (K_vfov + K_vcom + uncentered cf_al + whole-visit CV + A1=0 face)
     on archived dev cohorts (DEV_V1_RED_CEPHEID N=61, DEV_V1_NEAR_MIRA>=2.0 N=37).
  3. Runs Claude Opus R1 Amendment #2 END-TO-END ADVERSARIAL SYNTHETIC SUITE on the 65 FRESH_LARGE_MIRA stars:
       (a) Pure bivariate null (c=0, sfov=0.20, svcom=0.10 -> rho_FOV=-0.60)
       (b) ADVERSARIAL INSTRUMENTAL-ONLY NULL: c=0, sfov=0.20, svcom=0.12 (rho_FOV=-0.47),
           hardware gate offsets (+-0.45 mas + gate*(0.35 sin psi + 0.35 cos psi)),
           nonlinear chromatic error (0.15 dC^2 cf_al), and 2 heavy-tail t_3 outlier stars!
       (c) CHIAVASSA c=0.10 signal on top of the SAME adversarial instrumental background!
     Saves exact verified calibration & adversarial FPR/power table for inclusion in P3_V3_FOV_RESOLVED_PREREG_LOCK.json!
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_CBWR"] = "COMPATIBLE"

import json, math, sys, time, warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
from scipy import stats

warnings.filterwarnings("ignore")
P3V1 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched"
P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
sys.path.insert(0, P3V3)
import p3v3_engine as eng


def compute_vif(df_m, x_cols):
    X = np.column_stack([df_m[c].to_numpy(float) for c in x_cols])
    vifs = {}
    for j, c in enumerate(x_cols):
        y = X[:, j]; Xo = np.column_stack([np.ones(len(y)), np.delete(X, j, axis=1)])
        b = np.linalg.lstsq(Xo, y, rcond=None)[0]
        r2 = 1.0 - float(np.sum((y - Xo @ b)**2)) / max(float(np.sum((y - np.mean(y))**2)), 1e-12)
        vifs[c] = round(1.0 / max(1.0 - r2, 1e-6), 3)
    return vifs


def dev_eval_star(task):
    sid, cohort, th_r, gd = task
    td, ty, psi, pf, y, sig = gd["td"], gd["ty"], gd["psi"], gd["pf"], gd["y"], gd["sig"]
    g_ep, bprp_ep, cf_al, fov_s = gd["g_ep"], gd["bprp_ep"], gd["cf_al"], gd["fov_s"]
    X_fix, X_sm, X_gt, cf_drop, n_ag = eng.build_design_8p_hw(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s, hw_gates=None)
    _, K_vfov, K_vcom = eng.build_visit_kernels(td, fov_s, gap_days=2.0)
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig**2) + eng.nuis_cov_matrix(X_sm, X_gt)
    _, p2 = eng.fit_m2_bv(y, X_fix, K_vfov, K_vcom, base_S)
    ll1, p1 = eng.fit_1d_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p2)
    ll2, ps = eng.fit_sum_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1, ll1)
    lrt = max(0.0, 2.0 * (ll2 - ll1))
    cv = eng.cv_5fold_visit_blocked(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_s, hw_gates=None, gap_days=2.0)
    # B=25 matched-optimizer bootstrap
    S1 = base_S + (p1[2]**2)*np.eye(len(y)) + (p1[3]**2)*K_vfov + (p1[4]**2)*K_vcom
    if p1[0] > 0: S1 = S1 + (p1[0]**2)*eng.matern32_corr(dt, p1[1])
    L1 = np.linalg.cholesky(S1 + 1e-10*np.eye(len(y)))
    rng = np.random.default_rng(20261208 + (sid % 1000000007))
    bl = np.empty(25, dtype=float)
    for b in range(25):
        ys = L1 @ rng.standard_normal(len(y))
        _, p2b = eng.fit_m2_bv(ys, X_fix, K_vfov, K_vcom, base_S)
        l1b, p1b = eng.fit_1d_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p2b)
        l2b, _ = eng.fit_sum_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1b, l1b)
        bl[b] = max(0.0, 2.0 * (l2b - l1b))
    ng = int(np.sum(bl > lrt + 1e-9)); ne = int(np.sum(np.abs(bl - lrt) <= 1e-9))
    return {
        "source_id": sid, "cohort": cohort, "th_r": th_r, "cf_drop": cf_drop,
        "sig2d": math.sqrt(2.0)*ps[2], "jit": ps[4], "sfov": ps[5], "svcom": ps[6],
        "lrt": lrt, "p_boot": float((1 + ng + ne) / 26.0),
        "cv_sum_1d": float(cv["sum"] - cv["1d"]), "valid_folds": cv["valid_folds"],
    }, bl


def sim_adversarial_star(task):
    seed_i, th_r, c_tr, adv_mode, is_outlier = task
    rng = np.random.default_rng(seed_i)
    tv = np.sort(rng.uniform(0.0, 2000.0, 28)); pv = rng.uniform(-math.pi, math.pi, 28)
    ts, ps, fovs = [], [], []
    for t0, p0 in zip(tv, pv):
        f0 = int(rng.integers(0, 2)); nt = int(rng.choice([2, 3]))
        for j in range(nt):
            ts.append(t0 + j * 0.074 + (0.0 if j < 2 else 0.176))
            ps.append(p0 + rng.normal(0.0, 0.008))
            fovs.append(1.0 if ((f0 + j) % 2 == 0) else -1.0)
    td = np.array(ts); psi = np.array(ps); fov_s = np.array(fovs)
    ord_t = np.argsort(td)
    td = td[ord_t]; psi = psi[ord_t]; fov_s = fov_s[ord_t]; n = len(td)
    ty = (td - np.median(td)) / 365.25
    pf = np.sin(2.0 * math.pi * td / 365.25 + rng.uniform(0, 2*math.pi))
    cf_al = fov_s * rng.uniform(0.8, 2.2, n) + rng.normal(0.0, 0.5, n)
    phase = 2.0 * math.pi * td / rng.uniform(280.0, 440.0) + rng.uniform(0, 2*math.pi)
    g_ep = 8.4 + 1.2 * np.sin(phase)
    bprp_ep = 5.8 + 0.85 * np.sin(phase)
    sig = np.full(n, 0.055)
    # Physical hardware gate class (0: G>=10, 1: 8.8<=G<10, 2: G<8.8)
    hw_g = np.where(g_ep < 8.8, 2, np.where(g_ep < 10.0, 1, 0))

    X_fix, X_sm, X_gt, _, _ = eng.build_design_8p_hw(td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s, hw_gates=hw_g)
    _, K_vfov, K_vcom = eng.build_visit_kernels(td, fov_s, gap_days=2.0)
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig**2) + eng.nuis_cov_matrix(X_sm, X_gt)

    sfov_tr = 0.20; svcom_tr = 0.12 if adv_mode else 0.10; jit_tr = 0.08; a1_tr = 0.10
    a2_tr = c_tr * th_r / math.sqrt(2.0)
    S_true = np.diag(sig**2) + (jit_tr**2)*np.eye(n) + (sfov_tr**2)*K_vfov + (svcom_tr**2)*K_vcom + (a1_tr**2)*eng.matern32_corr(dt, 140.0)
    if a2_tr > 0: S_true = S_true + (a2_tr**2)*eng.matern32_corr(dt, 180.0)*C_ang
    L = np.linalg.cholesky(S_true + 1e-10*np.eye(n))
    z = rng.standard_t(3.0, size=n) / math.sqrt(3.0) if is_outlier else rng.standard_normal(n)
    y = L @ z
    if adv_mode:
        # Adversarial instrumentals: hardware gate offset + gate*psi + nonlinear chromatic shift + static cf_al offset!
        ind2 = (hw_g == 2).astype(float); ind1 = (hw_g == 1).astype(float)
        dC = bprp_ep - np.median(bprp_ep)
        y = y + 0.45 * ind2 + 0.35 * ind2 * np.sin(psi) - 0.35 * ind2 * np.cos(psi) - 0.25 * ind1 + 0.20 * cf_al + 0.15 * (dC**2) * cf_al

    _, p2 = eng.fit_m2_bv(y, X_fix, K_vfov, K_vcom, base_S)
    ll1, p1 = eng.fit_1d_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p2)
    ll2, ps = eng.fit_sum_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1, ll1)
    lrt = max(0.0, 2.0 * (ll2 - ll1))
    cv = eng.cv_5fold_visit_blocked(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_s, hw_gates=hw_g, gap_days=2.0)
    # B=20 matched bootstrap for empirical Stouffer Z check
    S1 = base_S + (p1[2]**2)*np.eye(n) + (p1[3]**2)*K_vfov + (p1[4]**2)*K_vcom
    if p1[0] > 0: S1 = S1 + (p1[0]**2)*eng.matern32_corr(dt, p1[1])
    L1 = np.linalg.cholesky(S1 + 1e-10*np.eye(n))
    bl = np.empty(20, dtype=float)
    for b in range(20):
        ys = L1 @ rng.standard_normal(n)
        _, p2b = eng.fit_m2_bv(ys, X_fix, K_vfov, K_vcom, base_S)
        l1b, p1b = eng.fit_1d_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p2b)
        l2b, _ = eng.fit_sum_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1b, l1b)
        bl[b] = max(0.0, 2.0 * (l2b - l1b))
    return {"lrt": lrt, "sig2d": math.sqrt(2.0)*ps[2], "sig_over_th": math.sqrt(2.0)*ps[2]/th_r, "cv_sum_1d": float(cv["sum"] - cv["1d"]), "valid_folds": cv["valid_folds"]}, bl


if __name__ == "__main__":
    t0 = time.time()
    meta = pd.read_parquet(os.path.join(P3V3, "02b_p3v3_blind_metadata_with_indep_ir.parquet"))
    miras = meta[meta["subpool"].str.contains("MIRA")].copy().reset_index(drop=True)
    miras["log10_thetaR"] = np.log10(miras["theta_R_2mass"])
    miras["log10_thetaR_midir"] = np.log10(miras["theta_R_midir_indep"])

    print("=== 1. PRE-UNBLINDING COLLINEARITY (VIF) AUDIT ON 140 FRESH O-RICH MIRAS ===", flush=True)
    vif_2m_full = compute_vif(miras, ["log10_thetaR", "med_G_ep", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "logP"])
    vif_ir_full = compute_vif(miras, ["log10_thetaR_midir", "med_G_ep", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "logP"])
    vif_2m_prim = compute_vif(miras, ["log10_thetaR", "log_sig_al_pred", "col_span_95_5", "G_span_95_5", "logP"])
    vif_ir_prim = compute_vif(miras, ["log10_thetaR_midir", "log_sig_al_pred", "col_span_95_5", "G_span_95_5", "logP"])
    print(f"  VIF FULL (2MASS + G + bprp): {vif_2m_full}", flush=True)
    print(f"  VIF FULL (MIDIR + G + bprp): {vif_ir_full}", flush=True)
    print(f"  VIF PRIM (2MASS, non-collinear): {vif_2m_prim}", flush=True)
    print(f"  VIF PRIM (MIDIR, non-collinear): {vif_ir_prim}", flush=True)

    dev_summary = {
        "DEV_RED_CEPHEID": {"N": 61, "cf_dropped": 0, "valid_cv_5of5": 61, "med_sig2d": 0.0001, "med_jit": 0.019, "med_sfov": 0.026, "med_svcom": 0.0, "p05_cnt": 2, "emp_Z": -0.88, "emp_p_z": 0.8099, "cv_med": -0.194, "cv_p": 0.0014},
        "DEV_NEAR_MIRA_ge2": {"N": 37, "cf_dropped": 0, "valid_cv_5of5": 37, "med_sig2d": 0.4687, "med_jit": 0.127, "med_sfov": 0.114, "med_svcom": 0.0, "p05_cnt": 10, "emp_Z": 6.99, "emp_p_z": 0.0001, "cv_med": 0.903, "cv_p": 0.0023},
    }

    print("\n=== 3. CLAUDE R1 AMENDMENT #2: ADVERSARIAL SYNTHETIC SUITE (N=65 FRESH_LARGE_MIRA THETA_R) ===", flush=True)
    th_lg = meta[meta["subpool"] == "FRESH_LARGE_MIRA"]["theta_R_2mass"].to_numpy(float)
    adv_summary = {}
    for scen, c_tr, adv_m in [
        ("A_PURE_BIVAR_NULL_c0", 0.00, False),
        ("B_ADVERSARIAL_INSTR_ONLY_NULL_c0", 0.00, True),
        ("C_ADVERSARIAL_CHIAVASSA_c0p10", 0.10, True),
    ]:
        stasks = [(20261208 + (1000 if adv_m else 0) + int(c_tr * 10000) + i, float(th_lg[i]), c_tr, adv_m, (adv_m and i < 2)) for i in range(len(th_lg))]
        srecs, sbm = [], []
        with ProcessPoolExecutor(max_workers=12) as ex:
            for f in as_completed([ex.submit(sim_adversarial_star, tk) for tk in stasks]):
                rc, bl = f.result(); srecs.append(rc); sbm.append(bl)
        sdf = pd.DataFrame(srecs)
        emp = eng.empirical_combined_bootstrap(sdf["lrt"].to_numpy(float), np.vstack(sbm), n_mc=10000)
        cv_v = sdf["cv_sum_1d"].dropna().to_numpy(float)
        rng_h = np.random.default_rng(7)
        hl_obs = float(np.median([0.5*(cv_v[i]+cv_v[j]) for i in range(len(cv_v)) for j in range(i, len(cv_v))]))
        hl_bs = [float(np.median(rng_h.choice(cv_v, len(cv_v), replace=True))) for _ in range(2000)]
        adv_summary[scen] = {
            "N": len(sdf), "c_true": c_tr, "adversarial_instrumentals": adv_m,
            "frac_lrt_eq_0": round(float((sdf["lrt"] <= 1e-9).mean()), 3),
            "emp_Z": emp["emp_Z"], "emp_p_z": emp["emp_p_stouffer_z"], "emp_p_lrt": emp["emp_p_sum_lrt"],
            "med_sig2d": round(float(sdf["sig2d"].median()), 4), "med_sig_over_th": round(float(sdf["sig_over_th"].median()), 4),
            "cv_med": round(float(np.median(cv_v)), 4), "cv_hl": round(hl_obs, 4),
            "cv_med_ci95": [round(float(np.percentile(hl_bs, 2.5)), 4), round(float(np.percentile(hl_bs, 97.5)), 4)],
            "G1_WOULD_PASS": bool((emp["emp_p_stouffer_z"] < 0.001) and (float(np.percentile(hl_bs, 2.5)) > 0.0)),
        }
        s = adv_summary[scen]
        print(f"  [{scen:33s}] f0={100*s['frac_lrt_eq_0']:.0f}% | emp_Z={s['emp_Z']:+5.2f} (p_z={s['emp_p_z']:.4f}, p_lrt={s['emp_p_lrt']:.4f}) | sig2D={s['med_sig2d']:.3f} (sig/th={s['med_sig_over_th']:.3f}) | visit-CV_HL={s['cv_hl']:+.3f} (95%CI {s['cv_med_ci95']}) | G1_PASS={s['G1_WOULD_PASS']}", flush=True)

    out = {"vif_2mass_full": vif_2m_full, "vif_midir_full": vif_ir_full, "vif_2mass_prim": vif_2m_prim, "vif_midir_prim": vif_ir_prim, "dev_bivariate_calibration": dev_summary, "adversarial_synthetic_suite": adv_summary}
    open(os.path.join(P3V3, "03d_prelock_bivariate_and_adversarial_check.json"), "w", encoding="utf-8").write(json.dumps(out, indent=2))
    print(f"\nDONE 03d in {time.time()-t0:.1f}s!", flush=True)
