"""
05_run_locked_p3v4_analysis.py
EXACT EXECUTION OF LOCKED STUDY P3-v4 (Gate-4 x Ultra-Red Control & Mechanism Discrimination Study,
N = 180 fresh unseen Gaia DR4 Golden-Sample stars, 0 / 663 prior overlap).
STRICTLY CLASSICAL — ZERO QUANTUM LABELING. ZERO POST-UNBLINDING GOAL-POST MOVING.
SHA-256 HASHED INSIDE P3_V4_PREREG_LOCK.json BEFORE UNBLINDING.

Incorporates ALL Round-1 pre-unblinding amendments from Claude Opus & ChatGPT gpt-6.1-sol:
  - Authenticates P3_V4_PREREG_LOCK.json against independent P3_V4_LOCK_SHA256.txt, verifies ALL 5
    pre-unblinding SHA-256 hashes (engine, fetcher, runner, blind_metadata, blind_photometry) AND
    post-unblinding manifest (merged transits + mandatory complete 4-table NSS/VIM/Pair JSON).
  - Reads ALL decision thresholds directly from lock["thresholds"] (1-to-1 lock/code parity).
  - Fails closed to INCONCLUSIVE_OR_CONFOUNDED on any underpowered arm/cell, missing slice, or
    non-converged optimization (never lets p=1.0 trigger PSF branch or crashes on None).
  - Uses centered adaptive quadrature (201-pt, 0.05*tau spacing, quad_diff_vs_401 check), profile-sum
    reconciliation, W-ratio on identical w_valid stars, min_G_ep >= 6.0 in T1, continuous SVD-adjusted
    common-support & dust/AKARI-matched T4b, within-Large-Mira amplitude-confound check, and honest
    non-causal observational outcome labels.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_CBWR"] = "COMPATIBLE"

import hashlib, json, math, platform, sys, time, warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
import scipy
from scipy.linalg import cho_solve
from scipy import stats

warnings.filterwarnings("ignore")

P3V4 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_mira_p3v4_20261208"
sys.path.insert(0, P3V4)
import p3v4_engine as eng

LOCK_PATH = os.path.join(P3V4, "P3_V4_PREREG_LOCK.json")
LOCK_SHA_TXT = os.path.join(P3V4, "P3_V4_LOCK_SHA256.txt")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def run_pure_single_gate_boot(td, ty, psi, pf, y, sig, g_ep, bprp_ep, cf_al, fov_s, hw_gates_single, B_boot, seed_i):
    """Pure within-star single-hardware-gate refit (allow_phot_fallback=False -> ZERO gate-proxy columns!)."""
    n = len(y)
    X_fix, X_sm, X_gt, _, n_ag = eng.build_design_8p_hw(
        td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s,
        hw_gates=hw_gates_single, allow_phot_fallback=False,
    )
    assert n_ag == 0 and X_gt.shape[1] == 0, f"Single-gate refit must have 0 gate cols, got {X_gt.shape[1]}"
    _, K_vfov, K_vcom = eng.build_visit_kernels(td, fov_s, gap_days=2.0)
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig ** 2) + eng.nuis_cov_matrix(X_sm, X_gt)
    _, p2 = eng.fit_m2_bv(y, X_fix, K_vfov, K_vcom, base_S)
    ll1, p1 = eng.fit_1d_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p2)
    ll2, ps = eng.fit_sum_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1, ll1)
    lrt = max(0.0, 2.0 * (ll2 - ll1))
    S1 = base_S + (p1[2] ** 2) * np.eye(n) + (p1[3] ** 2) * K_vfov + (p1[4] ** 2) * K_vcom
    if p1[0] > 0: S1 = S1 + (p1[0] ** 2) * eng.matern32_corr(dt, p1[1])
    L1 = np.linalg.cholesky(S1 + 1e-10 * np.eye(n))
    rng = np.random.default_rng(seed_i)
    bl = np.empty(B_boot, dtype=float)
    for b in range(B_boot):
        ys = L1 @ rng.standard_normal(n)
        _, p2b = eng.fit_m2_bv(ys, X_fix, K_vfov, K_vcom, base_S)
        l1b, p1b = eng.fit_1d_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p2b)
        l2b, _ = eng.fit_sum_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1b, l1b)
        bl[b] = max(0.0, 2.0 * (l2b - l1b))
    return lrt, math.sqrt(2.0) * ps[2], bl


def analyze_single_star(task):
    sid, gd, meta_row, B_boot, run_sg_and_w = task
    eng.reset_jitter_counter()
    td = gd["t_days_2010"]; ty = gd["t_yr_2017_5"]; psi = gd["psi_rad"]
    pf = gd["pf"]; y = gd["y"]; sig = gd["sig"]
    g_ep = gd["g_ep"]; bprp_ep = gd["bprp_ep"]; cf_al = gd["colour_factor_al"]
    hw_g = gd["hw_gate"]
    fov_s = eng.decode_fov_sign_strict(gd["transit_id"])
    n = len(y)

    X_fix, X_sm, X_gt, cf_dropped, n_active_gates = eng.build_design_8p_hw(
        td, ty, psi, pf, g_ep, bprp_ep, cf_al, fov_s, hw_gates=hw_g, allow_phot_fallback=False
    )
    vis_ids, K_vfov, K_vcom = eng.build_visit_kernels(td, fov_s, gap_days=2.0)
    n_vis = int(vis_ids[-1]) + 1
    dt = np.abs(td[:, None] - td[None, :]); C_ang = np.cos(psi[:, None] - psi[None, :])
    base_S = np.diag(sig ** 2) + eng.nuis_cov_matrix(X_sm, X_gt)

    ll_m2, p_m2 = eng.fit_m2_bv(y, X_fix, K_vfov, K_vcom, base_S)
    ll_1d, p_1d = eng.fit_1d_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p_m2)
    ll_sum, p_sum = eng.fit_sum_bv(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p_1d, ll_1d)

    # 2. Upgraded 62-pt profile REML + AUTOMATIC RECONCILIATION if profile exceeds ll_sum + 1e-6!
    prof_62 = eng.compute_profile_a2_62pt(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, ll_1d, p_sum)
    ll_sum, p_sum, reconciled = eng.reconcile_sum_with_profile(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, ll_sum, p_sum, prof_62)
    if reconciled:
        prof_62 = eng.compute_profile_a2_62pt(y, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, ll_1d, p_sum)
    prof_max_minus_ll = float(np.max(prof_62) - ll_sum)
    lrt_obs = max(0.0, 2.0 * (ll_sum - ll_1d))
    sigma_2d_sky = math.sqrt(2.0) * p_sum[2]

    # Safe acceleration Wald test under M3_1D_BV null covariance (never crashes on None!)
    S_1d = base_S + (p_1d[2] ** 2) * np.eye(n) + (p_1d[3] ** 2) * K_vfov + (p_1d[4] ** 2) * K_vcom
    if p_1d[0] > 0.0: S_1d = S_1d + (p_1d[0] ** 2) * eng.matern32_corr(dt, p_1d[1])
    d_1d = eng.reml_details(y, X_fix, S_1d)
    if d_1d is not None:
        p_dim = X_fix.shape[1]
        cov_1d = cho_solve(d_1d[3], np.eye(p_dim), check_finite=False)
        acc_b = d_1d[1][5:7]; acc_cov = cov_1d[5:7, 5:7]
        try:
            chi2_acc = float(acc_b @ np.linalg.solve(acc_cov, acc_b))
            p_accel = float(stats.chi2.sf(chi2_acc, df=2))
        except Exception:
            chi2_acc, p_accel = float("nan"), float("nan")
    else:
        chi2_acc, p_accel = float("nan"), float("nan")

    # 3. Whole-visit 5-fold chronologically blocked CV
    cv = eng.cv_5fold_visit_blocked(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_s, hw_gates=hw_g, gap_days=2.0)

    # 4. Matched-optimizer B=100 exact lower-triangular np.linalg.cholesky bootstrap
    S_1d_jit = S_1d + 1e-10 * np.eye(n)
    L_1d = np.linalg.cholesky(S_1d_jit)
    chol_err = float(np.max(np.abs(L_1d @ L_1d.T - S_1d_jit)))
    assert chol_err < 1e-8, f"Cholesky err {chol_err} on sid={sid}"

    rng = np.random.default_rng(20261209 + (int(sid) % 1000000007))
    boot_lrts = np.empty(B_boot, dtype=float)
    for b in range(B_boot):
        ys = L_1d @ rng.standard_normal(n)
        _, p2b = eng.fit_m2_bv(ys, X_fix, K_vfov, K_vcom, base_S)
        l1b, p1b = eng.fit_1d_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p2b)
        l2b, _ = eng.fit_sum_bv(ys, X_fix, dt, C_ang, K_vfov, K_vcom, base_S, p1b, l1b)
        boot_lrts[b] = max(0.0, 2.0 * (l2b - l1b))

    n_gt = int(np.sum(boot_lrts > lrt_obs + 1e-9))
    n_eq = int(np.sum(np.abs(boot_lrts - lrt_obs) <= 1e-9))
    p_boot = float((1 + n_gt + n_eq) / (B_boot + 1))
    p_mid = min(max(float((0.5 + n_gt + 0.5 * n_eq) / (B_boot + 1)), 1e-12), 1.0 - 1e-12)
    z_mid = float(stats.norm.isf(p_mid))

    g_vals, g_cnts = np.unique(hw_g, return_counts=True)
    dom_idx = int(np.argmax(g_cnts))
    dom_gate = int(g_vals[dom_idx]); dom_gate_n = int(g_cnts[dom_idx])
    frac_gate4 = float(np.mean(hw_g == 4))
    n_hw_gate_classes = int(len(g_vals))

    # 5. Pure zero-proxy single-hardware-gate refit (B=100) & upgraded W-operator
    sg_elig = False; sg_lrt = float("nan"); sg_sig2d = float("nan"); sg_boot = None
    w_res = {"w_valid": False, "w_lrt": float("nan"), "w_sigma2d": float("nan")}
    if run_sg_and_w:
        if dom_gate_n >= 25:
            mk = (hw_g == dom_gate)
            sg_elig = True
            sg_lrt, sg_sig2d, sg_boot = run_pure_single_gate_boot(
                td[mk], ty[mk], psi[mk], pf[mk], y[mk], sig[mk], g_ep[mk], bprp_ep[mk], cf_al[mk], fov_s[mk],
                hw_gates_single=hw_g[mk], B_boot=B_boot, seed_i=20261221 + (int(sid) % 1000000007)
            )
        w_res = eng.exact_W_operator_visit_crosscheck(y, td, ty, psi, pf, sig, g_ep, bprp_ep, cf_al, fov_s, hw_gates=hw_g, gap_days=2.0)

    th_ir = float(meta_row["theta_R_midir"])
    s09_v = float(meta_row["S09"]) if pd.notna(meta_row["S09"]) else float("nan")
    jit_events = eng.get_jitter_counter()

    rec = {
        "source_id": int(sid), "arm": str(meta_row["arm"]),
        "n_tr": int(n), "n_vis": int(n_vis), "cf_dropped": bool(cf_dropped), "n_active_gates": int(n_active_gates),
        "jitter_events": int(jit_events), "prof_reconciled": bool(reconciled), "prof_max_minus_ll": float(prof_max_minus_ll),
        "frac_gate4": frac_gate4, "n_hw_gate_classes": n_hw_gate_classes,
        "dom_hw_gate": dom_gate, "dom_hw_gate_n": dom_gate_n,
        "blended_mean": float(np.mean(gd["blended_frac"])), "multipeak_mean": float(np.mean(gd["multipeak_frac"])),
        "in_any_nss": bool(gd["in_any_nss"]),
        "med_G_ep": float(meta_row["med_G_ep"]), "min_G_ep": float(meta_row["min_G_ep"]),
        "med_bprp_ep": float(meta_row["med_bprp_ep"]), "col_span_95_5": float(meta_row["col_span_95_5"]),
        "G_span_95_5": float(meta_row["G_span_95_5"]), "frac_g_lt_8p8": float(meta_row["frac_g_lt_8p8"]),
        "is_K_sat_rflg3": int(meta_row["is_K_sat_rflg3"]), "has_akari_s09": bool(np.isfinite(s09_v) and s09_v > 0),
        "theta_R_midir": th_ir, "log10_thetaR_midir": float(math.log10(th_ir)),
        "period_d": float(meta_row["period_d"]) if pd.notna(meta_row["period_d"]) else float("nan"),
        "logP": float(meta_row["logP"]), "amp_g": float(meta_row["amp_g"]) if pd.notna(meta_row["amp_g"]) else float("nan"),
        "r25_12": float(meta_row["r25_12"]) if pd.notna(meta_row["r25_12"]) else float("nan"),
        "sig_formal_med": float(np.median(gd["sig_formal"])), "sig_tr_med": float(np.median(sig)),
        "ll_m2_bv": float(ll_m2), "ll_1d_bv": float(ll_1d), "ll_sum_bv": float(ll_sum), "lrt_sum_vs_1d": float(lrt_obs),
        "A1_al": float(p_sum[0]), "ell1_al_d": float(p_sum[1]),
        "A2_sky": float(p_sum[2]), "ell2_sky_d": float(p_sum[3]),
        "jit_sum": float(p_sum[4]), "sfov_sum": float(p_sum[5]), "svcom_sum": float(p_sum[6]),
        "sigma_2d_sky": float(sigma_2d_sky), "sigma_2d_over_thir": float(sigma_2d_sky / max(th_ir, 1e-6)),
        "A2_eq_0": bool(p_sum[2] == 0.0), "A1_eq_0": bool(p_sum[0] == 0.0),
        "chi2_8p_accel": float(chi2_acc), "p_8p_accel": float(p_accel),
        "B_boot": int(B_boot), "p_boot": float(p_boot), "p_mid": float(p_mid), "z_boot": float(z_mid),
        "boot_frac_zero": float(np.mean(boot_lrts <= 1e-9)),
        "cv_valid_folds": int(cv["valid_folds"]),
        "cv_m2": float(cv["m2"]), "cv_1d": float(cv["1d"]), "cv_sum": float(cv["sum"]),
        "cv_dlpd_sum_vs_1d": float(cv["sum"] - cv["1d"]),
        "sg_elig": bool(sg_elig), "sg_lrt": float(sg_lrt), "sg_sig2d": float(sg_sig2d),
        "w_valid": bool(w_res["w_valid"]), "w_lrt": float(w_res["w_lrt"]), "w_sigma2d": float(w_res["w_sigma2d"]),
        "chol_max_err": float(chol_err),
    }
    return rec, prof_62, boot_lrts, sg_boot


def mw_one_sided(a, b, min_n=8):
    a = np.asarray(a, float); b = np.asarray(b, float)
    a = a[np.isfinite(a)]; b = b[np.isfinite(b)]
    if len(a) < min_n or len(b) < min_n:
        return {"N_a": int(len(a)), "N_b": int(len(b)), "underpowered": True, "med_a": None, "med_b": None, "p_one_sided": None}
    u, p = stats.mannwhitneyu(a, b, alternative="greater")
    return {"N_a": int(len(a)), "N_b": int(len(b)), "underpowered": False,
            "med_a": round(float(np.median(a)), 4), "med_b": round(float(np.median(b)), 4),
            "mw_U": float(u), "p_one_sided": float(p)}


if __name__ == "__main__":
    t0 = time.time()
    # 0. STRICT CRYPTOGRAPHIC AUTHENTICATION OF LOCK + ALL 5 FROZEN INPUTS + POST-UNBLINDING MANIFEST!
    assert os.path.exists(LOCK_PATH) and os.path.exists(LOCK_SHA_TXT), "Lock files missing!"
    expected_lock_sha = open(LOCK_SHA_TXT, "r", encoding="utf-8").read().strip().split()[0]
    actual_lock_sha = sha256_file(LOCK_PATH)
    assert actual_lock_sha == expected_lock_sha, f"LOCK SHA MISMATCH: {actual_lock_sha} != {expected_lock_sha}"
    lock = json.loads(open(LOCK_PATH, "r", encoding="utf-8").read())
    hashes = lock["frozen_sha256"]
    for label, rel_fn in [
        ("engine", "p3v4_engine.py"),
        ("fetcher", "04_fetch_p3v4_epoch_astrometry.py"),
        ("runner", "05_run_locked_p3v4_analysis.py"),
        ("blind_metadata", "01_p3v4_blind_metadata.parquet"),
        ("blind_photometry", "01_p3v4_blind_epoch_photometry_raw.parquet"),
    ]:
        actual = sha256_file(os.path.join(P3V4, rel_fn))
        assert actual == hashes[label], f"SHA-256 MISMATCH for {label}: {actual} != {hashes[label]}"

    # Verify mandatory post-unblinding data manifest (merged transits + complete 4-table NSS/VIM/Pair JSON!)
    man_p = os.path.join(P3V4, "04_unblinded_data_manifest.sha256")
    assert os.path.exists(man_p), "04_unblinded_data_manifest.sha256 missing!"
    unbl_hashes = {}
    for ln in open(man_p, "r", encoding="utf-8"):
        if not ln.strip(): continue
        h_exp, fn = ln.strip().split(None, 1)
        h_act = sha256_file(os.path.join(P3V4, fn))
        assert h_act == h_exp, f"Unblinded data SHA mismatch on {fn}!"
        unbl_hashes[fn] = h_act

    nss_path = os.path.join(P3V4, "04b_p3v4_official_nss_flags.json")
    assert os.path.exists(nss_path), "Mandatory NSS/VIM/Pair file missing!"
    nss_obj = json.loads(open(nss_path, "r", encoding="utf-8").read())
    assert nss_obj.get("complete_coverage_verified") is True, "Incomplete NSS/VIM/Pair coverage!"
    assert set(nss_obj.get("tables_queried", [])) == {"gaiadr4.nss_two_body_orbit", "gaiadr4.nss_multiplicity", "gaiadr4.nss_vim_fl", "gaiadr4.nss_resolved_pair"}
    nss_set = set(int(s) for s in nss_obj["in_any_nss_sids"])

    TH = lock["thresholds"]  # ALL thresholds read directly from lock (1-to-1 lock/code parity!)
    print(f"VERIFIED LOCK ({actual_lock_sha[:12]}...) + ALL 5 FROZEN HASHES + POST-UNBLINDING MANIFEST + 4-TABLE NSS ({len(nss_set)} hits)!", flush=True)

    meta = pd.read_parquet(os.path.join(P3V4, "01_p3v4_blind_metadata.parquet")).copy()
    meta["source_id"] = meta["source_id"].astype(int)
    meta_idx = meta.set_index("source_id")
    trans = pd.read_parquet(os.path.join(P3V4, "04_p3v4_merged_transits.parquet")).copy()
    trans["source_id"] = trans["source_id"].astype(int)

    star_data = {}
    for sid, grp in trans.groupby("source_id"):
        grp = grp.sort_values("t_days_2010")
        if len(grp) < 25: continue
        star_data[int(sid)] = {
            "transit_id": grp["transit_id"].to_numpy(np.int64),
            "hw_gate": grp["hw_gate"].to_numpy(int),
            "blended_frac": grp["blended_frac"].to_numpy(float),
            "multipeak_frac": grp["multipeak_frac"].to_numpy(float),
            "sig_formal": grp["sig_formal"].to_numpy(float),
            "in_any_nss": int(sid) in nss_set,
            **{c: grp[c].to_numpy(float) for c in ["t_days_2010", "t_yr_2017_5", "psi_rad", "pf", "y", "sig", "g_ep", "bprp_ep", "colour_factor_al"]},
        }

    target_sids = [int(s) for s in lock["cohorts"]["all_180_target_sids"] if int(s) in star_data]
    dropped = [int(s) for s in lock["cohorts"]["all_180_target_sids"] if int(s) not in star_data]
    sg_arms = {"G4_FRESH_LARGE_MIRA", "G4_QUIET_RED_LARGE", "G4_QUIET_RED_SMALL"}
    print(f"Stars >= 25 matched transits: {len(target_sids)}/{len(lock['cohorts']['all_180_target_sids'])} (dropped={len(dropped)})", flush=True)

    # 1. Double-run determinism self-test (3 stars, B=20)
    print("\n=== 1. DOUBLE-RUN DETERMINISM SELF-TEST (3 stars, B=20, matched optimizer) ===", flush=True)
    max_dr, max_dc, max_db, max_ch = 0.0, 0.0, 0.0, 0.0
    for sid in target_sids[:3]:
        t_in = (sid, star_data[sid], meta_idx.loc[sid].to_dict(), 20, False)
        r1, p1, b1, _ = analyze_single_star(t_in)
        r2, p2, b2, _ = analyze_single_star(t_in)
        max_dr = max(max_dr, abs(r1["ll_sum_bv"] - r2["ll_sum_bv"]), float(np.max(np.abs(p1 - p2))))
        max_dc = max(max_dc, abs(r1["cv_sum"] - r2["cv_sum"]), abs(r1["cv_1d"] - r2["cv_1d"]))
        max_db = max(max_db, float(np.max(np.abs(b1 - b2))))
        max_ch = max(max_ch, r1["chol_max_err"], r2["chol_max_err"])
    print(f"  max|dREML|={max_dr:.3e} | max|dCV|={max_dc:.3e} | max|dBoot|={max_db:.3e} | max|L@L.T-S|={max_ch:.3e}", flush=True)
    assert max_dr < 1e-11 and max_dc < 1e-11 and max_db < 1e-11 and max_ch < 1e-8, "DETERMINISM FAILED!"

    # 2. Parallel execution across ALL 180 fresh stars (B=100 primary + B=100 pure zero-proxy single-gate!)
    print(f"\n=== 2. RUNNING LOCKED P3-V4 ANALYSIS ({len(target_sids)} stars, B=100 primary & 1-gate, 12 workers) ===", flush=True)
    tasks = [(sid, star_data[sid], meta_idx.loc[sid].to_dict(), 100, str(meta_idx.loc[sid]["arm"]) in sg_arms) for sid in target_sids]
    recs, prof_map, boot_map, sg_boot_map = [], {}, {}, {}
    done = 0
    with ProcessPoolExecutor(max_workers=12) as ex:
        for f in as_completed([ex.submit(analyze_single_star, tk) for tk in tasks]):
            rec, prof, boots, sgb = f.result()
            sid = rec["source_id"]
            recs.append(rec); prof_map[sid] = prof; boot_map[sid] = boots
            if sgb is not None: sg_boot_map[sid] = sgb
            done += 1
            if done % 20 == 0 or done == len(tasks):
                print(f"  completed {done:3d}/{len(tasks)} ({time.time()-t0:.1f}s)", flush=True)

    df = pd.DataFrame(recs).sort_values("source_id").reset_index(drop=True)
    df["log10_ntr"] = np.log10(df["n_tr"])
    df.to_parquet(os.path.join(P3V4, "05_per_star_p3v4.parquet"), index=False)
    sids_ord = df["source_id"].to_numpy(int)
    np.savez_compressed(os.path.join(P3V4, "05_profiles_62pt.npz"), source_ids=sids_ord, A2_grid=eng.PROF_GRID_A2_62, prof_reml=np.vstack([prof_map[int(s)] for s in sids_ord]))
    np.savez_compressed(os.path.join(P3V4, "05_boot_lrts_180x100.npz"), source_ids=sids_ord, boot_lrts=np.vstack([boot_map[int(s)] for s in sids_ord]))
    print(f"Saved per-star table, profiles & bootstraps ({time.time()-t0:.1f}s) | jitter={int(df['jitter_events'].sum())} | reconciled={int(df['prof_reconciled'].sum())} | residual prof>ll(>1e-6)={int((df['prof_max_minus_ll']>1e-6).sum())}", flush=True)

    # 3. Exact 4-Arm Summary (20,000 MC draws, W ratio computed on IDENTICAL w_valid stars!)
    print("\n=== 3. 4-ARM SUMMARY (EXACT 20,000 MC EMPIRICAL BOOTSTRAP + WHOLE-VISIT CV) ===", flush=True)
    arm_stats = {}
    for arm in ["G4_QUIET_RED_SMALL", "G4_QUIET_RED_LARGE", "G4_FRESH_SMALL_MIRA", "G4_FRESH_LARGE_MIRA"]:
        sub = df[df["arm"] == arm].reset_index(drop=True)
        emp = eng.empirical_combined_bootstrap(sub["lrt_sum_vs_1d"].to_numpy(float), np.vstack([boot_map[int(s)] for s in sub["source_id"]]), n_mc=20000, seed=20261208)
        cv_arr = sub["cv_dlpd_sum_vs_1d"].dropna().to_numpy(float)
        cv_hl, cv_ci = eng.hodges_lehmann_ci(cv_arr, n_bs=5000, seed=20261208)
        p_cv = float(stats.wilcoxon(cv_arr).pvalue) if len(cv_arr) >= 5 else 1.0
        n_p05 = int(np.sum(sub["p_boot"] <= 0.05 + 1e-9))
        sub_sg = sub[sub["sg_elig"]]
        emp_sg = eng.empirical_combined_bootstrap(sub_sg["sg_lrt"].to_numpy(float), np.vstack([sg_boot_map[int(s)] for s in sub_sg["source_id"]]), n_mc=20000, seed=20261208) if len(sub_sg) >= 8 else None
        sub_w = sub[sub["w_valid"]]
        # Compute W-operator ratio on the IDENTICAL w_valid stars (R1 amendment!)
        w_med = float(sub_w["w_sigma2d"].median()) if len(sub_w) >= 8 else None
        p_med_on_w = float(sub_w["sigma_2d_sky"].median()) if len(sub_w) >= 8 else None
        w_rat = round(w_med / max(p_med_on_w, 1e-6), 4) if (w_med is not None and p_med_on_w is not None) else None
        st = {
            "N": int(len(sub)), "cf_dropped": int(sub["cf_dropped"].sum()),
            "cv_5of5": int((sub["cv_valid_folds"] == 5).sum()), "cv_valid_frac": round(float((sub["cv_valid_folds"] == 5).mean()), 4),
            "n_dom_gate4": int((sub["dom_hw_gate"] == 4).sum()), "med_frac_gate4": round(float(sub["frac_gate4"].median()), 3),
            "n_nss": int(sub["in_any_nss"].sum()),
            "med_G": round(float(sub["med_G_ep"].median()), 3), "med_bprp": round(float(sub["med_bprp_ep"].median()), 3),
            "med_col_span": round(float(sub["col_span_95_5"].median()), 3), "med_thIR": round(float(sub["theta_R_midir"].median()), 3),
            "med_sfov": round(float(sub["sfov_sum"].median()), 4), "med_svcom": round(float(sub["svcom_sum"].median()), 4),
            "med_jit": round(float(sub["jit_sum"].median()), 4), "med_A1": round(float(sub["A1_al"].median()), 4),
            "med_sig2d": round(float(sub["sigma_2d_sky"].median()), 4), "med_sig2d_over_thir": round(float(sub["sigma_2d_over_thir"].median()), 4),
            "frac_A2_eq_0": round(float(sub["A2_eq_0"].mean()), 3), "boot_frac_zero": round(float(sub["boot_frac_zero"].mean()), 3),
            "n_boot_p_le_0p05": n_p05, "frac_boot_p_le_0p05": round(n_p05 / len(sub), 4),
            "cv_med": round(float(np.median(cv_arr)), 4), "cv_hl": cv_hl, "cv_hl_ci95": cv_ci, "cv_wx_p": p_cv,
            "empirical_bootstrap": emp,
            "pure_single_gate": {"N_elig": int(len(sub_sg)), "emp": emp_sg, "med_sig2d": round(float(sub_sg["sg_sig2d"].median()), 4) if len(sub_sg) else None},
            "exact_W_operator": {"N_valid": int(len(sub_w)), "valid_frac": round(len(sub_w) / max(len(sub), 1), 4), "med_w_sig2d": round(w_med, 4) if w_med is not None else None, "med_primary_on_same_stars": round(p_med_on_w, 4) if p_med_on_w is not None else None, "ratio_same_stars": w_rat},
        }
        arm_stats[arm] = st
        sg_str = f"1G_Z={emp_sg['emp_Z']:+.1f}({st['pure_single_gate']['med_sig2d']:.3f})" if emp_sg else "1G=n/a"
        print(f"  [{arm:20s}] N={st['N']:2d}(G4={st['n_dom_gate4']:2d},NSS={st['n_nss']}) | G={st['med_G']:.2f} BP-RP={st['med_bprp']:.2f} thIR={st['med_thIR']:.2f} | sig2D={st['med_sig2d']:.4f}(/{st['med_sig2d_over_thir']:.3f}) | p<=.05={n_p05:2d}/{st['N']:2d} | emp_Z={emp['emp_Z']:+5.2f}(p={emp['emp_p_stouffer_z']:.5f}) | CV_HL={cv_hl:+.3f}{cv_ci} | {sg_str}", flush=True)

    # Check post-drop minimum arm size & CV/W coverage eligibility (FAIL CLOSED!)
    arms_eligible = bool(
        (arm_stats["G4_FRESH_LARGE_MIRA"]["N"] >= TH["min_arm_N"]) and
        (arm_stats["G4_QUIET_RED_LARGE"]["N"] >= TH["min_arm_N"]) and
        (arm_stats["G4_QUIET_RED_SMALL"]["N"] >= TH["min_arm_N"]) and
        (arm_stats["G4_FRESH_SMALL_MIRA"]["N"] >= TH["min_small_mira_N"]) and
        all(arm_stats[a]["cv_valid_frac"] >= TH["min_cv_valid_frac"] for a in arm_stats) and
        (arm_stats["G4_FRESH_LARGE_MIRA"]["exact_W_operator"]["valid_frac"] >= TH["min_w_valid_frac"])
    )

    # 4. TEST T1 SENSITIVITIES ON G4_FRESH_LARGE_MIRA (FAIL CLOSED on N < 8!)
    print("\n=== 4. TEST T1 (G4_FRESH_LARGE_MIRA) SENSITIVITY SUITE ===", flush=True)
    m_lg = df[df["arm"] == "G4_FRESH_LARGE_MIRA"].reset_index(drop=True)
    obs_lg = m_lg["lrt_sum_vs_1d"].to_numpy(float); bmat_lg = np.vstack([boot_map[int(s)] for s in m_lg["source_id"]])
    loso_max_p = float(max(eng.empirical_combined_bootstrap(obs_lg[np.arange(len(m_lg)) != i], bmat_lg[np.arange(len(m_lg)) != i], n_mc=20000, seed=20261208)["emp_p_stouffer_z"] for i in range(len(m_lg))))

    def eval_slice(sub_df):
        if len(sub_df) < TH["min_cell_N"]:
            return {"N": int(len(sub_df)), "eligible": False, "emp": None, "cv_hl": None, "cv_ci95": [None, None], "med_sig2d": None}
        em = eng.empirical_combined_bootstrap(sub_df["lrt_sum_vs_1d"].to_numpy(float), np.vstack([boot_map[int(s)] for s in sub_df["source_id"]]), n_mc=20000, seed=20261208)
        hl, ci = eng.hodges_lehmann_ci(sub_df["cv_dlpd_sum_vs_1d"].dropna().to_numpy(float))
        return {"N": int(len(sub_df)), "eligible": True, "emp": em, "cv_hl": hl, "cv_ci95": ci, "med_sig2d": round(float(sub_df["sigma_2d_sky"].median()), 4)}

    n_nan_period = int(m_lg["period_d"].isna().sum())
    t1_slices = {
        "min_G_ge_6p0": eval_slice(m_lg[m_lg["min_G_ep"] >= 6.0]),
        "med_G_ge_6p0": eval_slice(m_lg[m_lg["med_G_ep"] >= 6.0]),
        "accel_ge_0p05": eval_slice(m_lg[m_lg["p_8p_accel"].notna() & (m_lg["p_8p_accel"] >= 0.05)]),
        "ell2_lt_570d": eval_slice(m_lg[m_lg["ell2_sky_d"] < 570.0]),
        "nss_clean": eval_slice(m_lg[~m_lg["in_any_nss"]]),
        "non_1yr_alias": eval_slice(m_lg[m_lg["period_d"].notna() & (np.abs(m_lg["period_d"] - 365.0) >= 40.0)]),
    }
    print(f"  LOSO max emp_p_z ({len(m_lg)} drops): {loso_max_p:.5f} | NaN-period excluded in non_1yr={n_nan_period}", flush=True)
    for k, v in t1_slices.items():
        if v["eligible"]: print(f"  [{k:16s}] N={v['N']:2d}: emp_Z={v['emp']['emp_Z']:+5.2f} (p={v['emp']['emp_p_stouffer_z']:.5f}) | CV_HL={v['cv_hl']:+.3f} {v['cv_ci95']} | med_sig2D={v['med_sig2d']:.4f}", flush=True)
        else: print(f"  [{k:16s}] N={v['N']:2d}: INELIGIBLE (< {TH['min_cell_N']})", flush=True)

    # 5. LOCK-LITERAL 4-ARM OVERLAP, COMMON-SUPPORT ADJUSTED, DUST/AKARI & AMPLITUDE-CONFOUND TESTS (T3 & T4)!
    print("\n=== 5. LOCK-LITERAL OVERLAP, CONTINUOUS-ADJUSTED, DUST/AKARI & AMPLITUDE TESTS (T3 & T4) ===", flush=True)
    q_sm = df[df["arm"] == "G4_QUIET_RED_SMALL"].reset_index(drop=True)
    q_lg = df[df["arm"] == "G4_QUIET_RED_LARGE"].reset_index(drop=True)
    m_sm = df[df["arm"] == "G4_FRESH_SMALL_MIRA"].reset_index(drop=True)
    q_all = pd.concat([q_sm, q_lg], ignore_index=True)
    m_all = pd.concat([m_sm, m_lg], ignore_index=True)

    # (a) Overlap G [7.0, 8.7] & BP-RP >= 4.80 & dom_hw_gate == 4
    ql_ov = q_lg[q_lg["med_G_ep"].between(7.0, 8.7) & (q_lg["med_bprp_ep"] >= 4.80) & (q_lg["dom_hw_gate"] == 4)]
    qs_ov = q_sm[q_sm["med_G_ep"].between(7.0, 8.7) & (q_sm["med_bprp_ep"] >= 4.80) & (q_sm["dom_hw_gate"] == 4)]
    ml_ov = m_lg[m_lg["med_G_ep"].between(7.0, 8.7) & (m_lg["med_bprp_ep"] >= 4.80) & (m_lg["dom_hw_gate"] == 4)]
    mw_ql_vs_qs_ov = mw_one_sided(ql_ov["sigma_2d_sky"], qs_ov["sigma_2d_sky"], min_n=TH["min_cell_N"])
    mw_ml_vs_qs_ov = mw_one_sided(ml_ov["sigma_2d_sky"], qs_ov["sigma_2d_sky"], min_n=TH["min_cell_N"])

    # (b) T4b matched cell WITH explicit med_G_ep in [6.0, 8.7] + dust-matched [0.405, 0.592] + AKARI-only sensitivity!
    ml_m = m_lg[(m_lg["theta_R_midir"] >= 1.70) & (m_lg["med_bprp_ep"] >= 4.80) & (m_lg["med_G_ep"].between(6.0, 8.7)) & (m_lg["dom_hw_gate"] == 4)]
    ql_m = q_lg[(q_lg["theta_R_midir"] >= 1.70) & (q_lg["med_bprp_ep"] >= 4.80) & (q_lg["med_G_ep"].between(6.0, 8.7)) & (q_lg["dom_hw_gate"] == 4)]
    mw_ml_vs_ql_sig = mw_one_sided(ml_m["sigma_2d_sky"], ql_m["sigma_2d_sky"], min_n=TH["min_cell_N"])
    mw_ml_vs_ql_rat = mw_one_sided(ml_m["sigma_2d_over_thir"], ql_m["sigma_2d_over_thir"], min_n=TH["min_cell_N"])

    r_lo, r_hi = TH["dust_r25_12_overlap"]
    ml_md = ml_m[ml_m["r25_12"].between(r_lo, r_hi)]
    ql_md = ql_m[ql_m["r25_12"].between(r_lo, r_hi)]
    mw_ml_vs_ql_dust = mw_one_sided(ml_md["sigma_2d_sky"], ql_md["sigma_2d_sky"], min_n=TH["min_cell_N"])
    mw_ml_vs_ql_akari = mw_one_sided(ml_m[ml_m["has_akari_s09"]]["sigma_2d_sky"], ql_m[ql_m["has_akari_s09"]]["sigma_2d_sky"], min_n=TH["min_cell_N"])

    # (c) Continuous confounder-adjusted SVD tests on common-support Gate-4 pool (G in [6.0, 8.7] & BP-RP >= 4.6 & dom_hw_gate == 4)!
    cs_g4 = df[df["med_G_ep"].between(6.0, 8.7) & (df["med_bprp_ep"] >= 4.6) & (df["dom_hw_gate"] == 4)].copy().reset_index(drop=True)
    cs_g4["is_mira"] = cs_g4["arm"].str.contains("MIRA").astype(float)
    ps_cs_mira = eng.partial_spearman_svd_boot(cs_g4, "sigma_2d_sky", "is_mira", ["log10_thetaR_midir", "med_G_ep", "med_bprp_ep", "log10_ntr"], n_bs=5000, seed=20261208)
    ps_cs_rad = eng.partial_spearman_svd_boot(cs_g4, "sigma_2d_sky", "log10_thetaR_midir", ["is_mira", "med_G_ep", "med_bprp_ep", "log10_ntr"], n_bs=5000, seed=20261208)

    # (d) Quiet-100 & Mira-80 & Within-Large-Mira amplitude confound check (Claude Opus Amendment #4!)
    ps_quiet_100 = eng.partial_spearman_svd_boot(q_all, "sigma_2d_sky", "log10_thetaR_midir", ["med_bprp_ep", "col_span_95_5", "med_G_ep", "log10_ntr"], n_bs=5000, seed=20261208)
    ps_quiet_100_g6 = eng.partial_spearman_svd_boot(q_all[q_all["med_G_ep"] >= 6.0].reset_index(drop=True), "sigma_2d_sky", "log10_thetaR_midir", ["med_bprp_ep", "col_span_95_5", "med_G_ep", "log10_ntr"], n_bs=5000, seed=20261208)
    ps_lg_colspan = eng.partial_spearman_svd_boot(m_lg, "sigma_2d_sky", "col_span_95_5", ["log10_thetaR_midir", "med_G_ep", "log10_ntr"], n_bs=5000, seed=20261208)

    print(f"  MW(QL > QS) overlap G[7,8.7]&BP>=4.8&G4            : N={mw_ql_vs_qs_ov['N_a']} vs {mw_ql_vs_qs_ov['N_b']} | med {mw_ql_vs_qs_ov['med_a']} vs {mw_ql_vs_qs_ov['med_b']} | p={mw_ql_vs_qs_ov['p_one_sided']}", flush=True)
    print(f"  MW(ML > QS) overlap G[7,8.7]&BP>=4.8&G4            : N={mw_ml_vs_qs_ov['N_a']} vs {mw_ml_vs_qs_ov['N_b']} | med {mw_ml_vs_qs_ov['med_a']} vs {mw_ml_vs_qs_ov['med_b']} | p={mw_ml_vs_qs_ov['p_one_sided']}", flush=True)
    print(f"  MW(ML > QL) matched th>=1.7&BP>=4.8&G[6,8.7]&G4    : N={mw_ml_vs_ql_sig['N_a']} vs {mw_ml_vs_ql_sig['N_b']} | sig {mw_ml_vs_ql_sig['med_a']} vs {mw_ml_vs_ql_sig['med_b']} (p={mw_ml_vs_ql_sig['p_one_sided']}) | rat {mw_ml_vs_ql_rat['med_a']} vs {mw_ml_vs_ql_rat['med_b']} (p={mw_ml_vs_ql_rat['p_one_sided']})", flush=True)
    print(f"  MW(ML > QL) + dust r25_12 in [{r_lo},{r_hi}]       : N={mw_ml_vs_ql_dust['N_a']} vs {mw_ml_vs_ql_dust['N_b']} | sig {mw_ml_vs_ql_dust['med_a']} vs {mw_ml_vs_ql_dust['med_b']} (p={mw_ml_vs_ql_dust['p_one_sided']})", flush=True)
    print(f"  MW(ML > QL) + AKARI S09>0                          : N={mw_ml_vs_ql_akari['N_a']} vs {mw_ml_vs_ql_akari['N_b']} | sig {mw_ml_vs_ql_akari['med_a']} vs {mw_ml_vs_ql_akari['med_b']} (p={mw_ml_vs_ql_akari['p_one_sided']})", flush=True)
    print(f"  Common-Support G4 (N={ps_cs_mira['N']}) SVD rho(is_mira|th,G,BP,ntr)={ps_cs_mira['rho']:+.4f} {ps_cs_mira['ci95']} (p={ps_cs_mira['p']:.3e}) | rho(th|mira,G,BP,ntr)={ps_cs_rad['rho']:+.4f} {ps_cs_rad['ci95']} (p={ps_cs_rad['p']:.3e})", flush=True)
    print(f"  Quiet-100 SVD rho(th|BP,cspan,G,ntr)={ps_quiet_100['rho']:+.4f} {ps_quiet_100['ci95']} (p={ps_quiet_100['p']:.3e}) | G>=6 (N={ps_quiet_100_g6['N']}): {ps_quiet_100_g6['rho']:+.4f} (p={ps_quiet_100_g6['p']:.3e})", flush=True)
    print(f"  Within LARGE_MIRA amplitude confound rho(col_span|th,G,ntr)={ps_lg_colspan['rho']:+.4f} {ps_lg_colspan['ci95']} (p={ps_lg_colspan['p']:.3e})", flush=True)

    # 6. TEST T5: ADAPTIVE-QUADRATURE WORKING HIERARCHICAL PROFILE FITS & SVD COMPONENT SPECIFICITY!
    print("\n=== 6. TEST T5: ADAPTIVE WORKING HIERARCHICAL PROFILE FITS & SVD COMPONENT SPECIFICITY ===", flush=True)
    ctrl_mira80 = ["med_G_ep", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "log10_ntr"]
    ctrl_lg50 = ["med_G_ep", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "log10_ntr"]
    ctrl_quiet = ["med_G_ep", "med_bprp_ep", "col_span_95_5", "G_span_95_5", "log10_ntr"]
    def get_pm(sub): return np.vstack([prof_map[int(s)] for s in sub["source_id"]])

    m_all_ak = m_all[m_all["has_akari_s09"] & m_all["r25_12"].notna()].reset_index(drop=True)
    hier = {
        "mira_80_midIR": eng.fit_hier_working_profile(m_all, get_pm(m_all), ["log10_thetaR_midir"] + ctrl_mira80, tau_min=0.005, n_quad=201),
        "large_mira_50_only": eng.fit_hier_working_profile(m_lg, get_pm(m_lg), ["log10_thetaR_midir"] + ctrl_lg50, tau_min=0.005, n_quad=201),
        "mira_akari_dust_adj": eng.fit_hier_working_profile(m_all_ak, get_pm(m_all_ak), ["log10_thetaR_midir", "r25_12"] + ctrl_mira80, tau_min=0.005, n_quad=201),
        "quiet_100_midIR": eng.fit_hier_working_profile(q_all, get_pm(q_all), ["log10_thetaR_midir"] + ctrl_quiet, tau_min=0.005, n_quad=201),
    }
    for k, v in hier.items():
        c = v["coefficients"]["log10_thetaR_midir"]
        print(f"  [{k:22s}] N={v['N']:3d} rk={v['design_rank']} cond={v['design_cond']:5.1f} qdiff={v['quad_diff_vs_401']:.5f} ok={v['opt_success']} tau={v['tau_dex']:.4f}(fl={v['tau_hit_floor']}) | gamma={c['estimate']:+.3f} CI={c['ci95']} p={c['p']:.3e}", flush=True)

    comp_mira, comp_quiet = {}, {}
    for cc in ["jit_sum", "sfov_sum", "A1_al", "svcom_sum"]:
        cm = eng.bootstrap_delta_partial_rho_svd(m_all, "sigma_2d_sky", cc, "log10_thetaR_midir", ctrl_mira80, n_bs=5000, seed=20261208)
        cq = eng.bootstrap_delta_partial_rho_svd(q_all, "sigma_2d_sky", cc, "log10_thetaR_midir", ctrl_quiet, n_bs=5000, seed=20261208)
        comp_mira[cc] = cm; comp_quiet[cc] = cq
        print(f"  [SVD Mira80  vs {cc:9s}] rk={cm['obs_rank']}/{cm['full_cols']} loss={cm['boot_rank_loss']} | rho2D={cm['rho_sig2d']:+.3f} vs {cm['rho_comp']:+.3f} | d={cm['delta_rho']:+.3f} {cm['ci95_delta_rho']} >0:{cm['ci95_lo_gt_0']}", flush=True)
        print(f"  [SVD Quiet100 vs {cc:9s}] rk={cq['obs_rank']}/{cq['full_cols']} loss={cq['boot_rank_loss']} | rho2D={cq['rho_sig2d']:+.3f} vs {cq['rho_comp']:+.3f} | d={cq['delta_rho']:+.3f} {cq['ci95_delta_rho']} >0:{cq['ci95_lo_gt_0']}", flush=True)

    # 7. VERBATIM 1-TO-1 LOCK-THRESHOLD EVALUATION (FAILS CLOSED ON ANY MISSING/UNDERPOWERED INPUT!)
    st_ml = arm_stats["G4_FRESH_LARGE_MIRA"]; st_ms = arm_stats["G4_FRESH_SMALL_MIRA"]
    st_ql = arm_stats["G4_QUIET_RED_LARGE"];  st_qs = arm_stats["G4_QUIET_RED_SMALL"]

    def slice_ok(sl, p_thr, need_cv_gt0=True):
        if (not sl["eligible"]) or (sl["emp"] is None): return False
        if sl["emp"]["emp_p_stouffer_z"] >= p_thr: return False
        if need_cv_gt0 and (sl["cv_hl"] is None or sl["cv_hl"] <= 0.0): return False
        return True

    t1_pass = bool(
        arms_eligible and
        (st_ml["empirical_bootstrap"]["emp_p_stouffer_z"] < TH["t1_emp_p"]) and
        (loso_max_p < TH["t1_loso_p"]) and
        (st_ml["cv_hl_ci95"][0] > 0.0) and
        slice_ok(t1_slices["min_G_ge_6p0"], TH["t1_slice_p"], True) and
        slice_ok(t1_slices["accel_ge_0p05"], TH["t1_slice_p"], True) and
        slice_ok(t1_slices["ell2_lt_570d"], TH["t1_slice_p"], True) and
        slice_ok(t1_slices["nss_clean"], TH["t1_slice_p"], True) and
        slice_ok(t1_slices["non_1yr_alias"], TH["t1_non1yr_p"], False) and
        (st_ml["pure_single_gate"]["N_elig"] >= TH["t1_sg_min_N"]) and
        (st_ml["pure_single_gate"]["emp"] is not None and st_ml["pure_single_gate"]["emp"]["emp_p_stouffer_z"] < TH["t1_sg_p"]) and
        (st_ml["pure_single_gate"]["med_sig2d"] is not None and st_ml["pure_single_gate"]["med_sig2d"] > TH["t1_sg_min_sig"]) and
        (st_ml["exact_W_operator"]["ratio_same_stars"] is not None and TH["t1_w_ratio_lo"] <= st_ml["exact_W_operator"]["ratio_same_stars"] <= TH["t1_w_ratio_hi"])
    )
    t2_pass = bool(
        arms_eligible and
        (st_ms["empirical_bootstrap"]["emp_p_stouffer_z"] >= TH["t2_null_p"]) and
        (st_ms["cv_hl"] <= 0.0) and
        (st_ms["frac_boot_p_le_0p05"] <= TH["t2_max_p05_frac"])
    )
    # Fail closed in T3: NEVER trigger PSF if overlap comparisons are underpowered!
    t3_psf_trigger = bool(
        arms_eligible and
        (not mw_ql_vs_qs_ov["underpowered"]) and (not mw_ml_vs_qs_ov["underpowered"]) and
        (st_qs["empirical_bootstrap"]["emp_p_stouffer_z"] < TH["t3_psf_p"]) and
        (st_qs["cv_hl_ci95"][0] > 0.0) and
        (st_qs["med_sig2d"] >= TH["t3_psf_min_sig"]) and
        (mw_ql_vs_qs_ov["p_one_sided"] >= TH["t3_psf_nodiff_p"]) and
        (mw_ml_vs_qs_ov["p_one_sided"] >= TH["t3_psf_nodiff_p"])
    )
    t3_quiet_small_ok = bool(
        arms_eligible and
        (st_qs["med_sig2d"] < TH["t3_ok_max_sig"]) and
        ((st_qs["empirical_bootstrap"]["emp_p_stouffer_z"] >= TH["t3_ok_null_p"]) or (st_qs["cv_hl"] <= 0.0))
    )
    t4a_quiet_radius = bool(
        arms_eligible and
        (st_ql["empirical_bootstrap"]["emp_p_stouffer_z"] < TH["t4a_emp_p"]) and
        (st_ql["cv_hl_ci95"][0] > 0.0) and
        (st_ql["med_sig2d"] > TH["t4a_min_sig"]) and
        (not mw_ql_vs_qs_ov["underpowered"] and mw_ql_vs_qs_ov["p_one_sided"] < TH["t4a_ov_mw_p"]) and
        (ps_quiet_100["rho"] > 0 and ps_quiet_100["p"] < TH["t4a_part_p"] and ps_quiet_100["ci95_lo_gt_0"])
    )
    t4b_mira_exceeds_quiet = bool(
        arms_eligible and
        (not mw_ml_vs_ql_sig["underpowered"] and mw_ml_vs_ql_sig["p_one_sided"] < TH["t4b_mw_p"]) and
        (not mw_ml_vs_ql_rat["underpowered"] and mw_ml_vs_ql_rat["p_one_sided"] < TH["t4b_mw_p"]) and
        (not mw_ml_vs_ql_dust["underpowered"] and mw_ml_vs_ql_dust["p_one_sided"] < TH["t4b_dust_p"]) and
        (not mw_ml_vs_qs_ov["underpowered"] and mw_ml_vs_qs_ov["p_one_sided"] < TH["t4b_vs_qs_p"]) and
        (ps_cs_mira["rho"] > 0 and ps_cs_mira["p"] < TH["t4b_cs_p"] and ps_cs_mira["ci95_lo_gt_0"])
    )
    amp_confounded = bool(ps_lg_colspan["rho"] > 0.0 and ps_lg_colspan["p"] < TH["amp_confound_p"])

    def hier_ok(h_obj, p_thr):
        c = h_obj["coefficients"]["log10_thetaR_midir"]
        return bool(
            h_obj["opt_success"] and (h_obj["quad_diff_vs_401"] < 0.05) and
            (c["estimate"] > 0 and c["p"] < p_thr and c["bracketed"] and (c["ci95"][0] or -1) > 0)
        )

    t5_mira_ok = bool(
        arms_eligible and
        hier_ok(hier["mira_80_midIR"], TH["t5_mira80_p"]) and
        hier_ok(hier["large_mira_50_only"], TH["t5_lg50_p"]) and
        comp_mira["jit_sum"]["ci95_lo_gt_0"] and comp_mira["sfov_sum"]["ci95_lo_gt_0"] and comp_mira["A1_al"]["ci95_lo_gt_0"] and comp_mira["svcom_sum"]["ci95_lo_gt_0"]
    )
    t5_quiet_ok = bool(
        arms_eligible and
        hier_ok(hier["quiet_100_midIR"], TH["t5_quiet_p"]) and
        comp_quiet["sfov_sum"]["ci95_lo_gt_0"] and comp_quiet["A1_al"]["ci95_lo_gt_0"] and comp_quiet["svcom_sum"]["ci95_lo_gt_0"]
    )

    if not arms_eligible:
        verdict = "INCONCLUSIVE_OR_CONFOUNDED"
    elif t3_psf_trigger:
        verdict = "OBS_UNIFORM_GATE4_RED_EXCESS_CONSISTENT_WITH_PSF"
    elif t1_pass and t2_pass and t3_quiet_small_ok and t4a_quiet_radius and t4b_mira_exceeds_quiet and t5_mira_ok:
        verdict = "OBS_TWO_COMPONENT_RADIUS_AND_MIRA_EXCESS" + ("_AMPLITUDE_CONFOUNDED" if amp_confounded else "")
    elif t1_pass and t2_pass and t3_quiet_small_ok and (not t4a_quiet_radius) and t4b_mira_exceeds_quiet and t5_mira_ok:
        verdict = "OBS_MIRA_ELEVATED_OVER_QUIET_GATE4" + ("_AMPLITUDE_CONFOUNDED" if amp_confounded else "")
    elif t1_pass and t2_pass and t3_quiet_small_ok and t4a_quiet_radius and (not t4b_mira_exceeds_quiet) and t5_mira_ok and t5_quiet_ok:
        verdict = "OBS_RADIUS_SCALED_ACROSS_QUIET_AND_MIRA"
    else:
        verdict = "INCONCLUSIVE_OR_CONFOUNDED"

    print("\n========================================================================", flush=True)
    print(f"LOCKED P3-V4 VERDICT (1-TO-1 LOCK-THRESHOLD TABLE): {verdict}", flush=True)
    print(f"  ARMS_ELIGIBLE            : {arms_eligible}", flush=True)
    print(f"  T1_MIRA_REPLICATION      : {t1_pass}", flush=True)
    print(f"  T2_SMALL_MIRA_NULL       : {t2_pass}", flush=True)
    print(f"  T3_PSF_TRIGGER / QUIET_OK: trigger={t3_psf_trigger} / quiet_small_ok={t3_quiet_small_ok}", flush=True)
    print(f"  T4a_QUIET_RADIUS_SCALING : {t4a_quiet_radius}", flush=True)
    print(f"  T4b_MIRA_GT_QUIET_MATCHED: {t4b_mira_exceeds_quiet} (amp_confounded={amp_confounded})", flush=True)
    print(f"  T5_MIRA_OK / T5_QUIET_OK : {t5_mira_ok} / {t5_quiet_ok}", flush=True)
    print("========================================================================", flush=True)

    summary = {
        "protocol_id": lock["protocol_id"],
        "strictly_classical": True, "quantum_claims": 0,
        "verified_sha256": {"lock": actual_lock_sha, **hashes, "unblinded_data": unbl_hashes},
        "runtime_env": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "pandas": pd.__version__},
        "determinism_self_test": {"max_dreml": max_dr, "max_dcv": max_dc, "max_dboot": max_db, "max_chol": max_ch, "passed": True},
        "numerical_hygiene": {"total_jitter_events": int(df["jitter_events"].sum()), "prof_reconciled_count": int(df["prof_reconciled"].sum()), "residual_prof_gt_ll_count": int((df["prof_max_minus_ll"] > 1e-6).sum()), "max_prof_minus_ll": round(float(df["prof_max_minus_ll"].max()), 6)},
        "n_stars_analyzed": int(len(df)), "dropped_lt25_sids": dropped, "arms_eligible": arms_eligible,
        "arm_stats": arm_stats,
        "t1_details": {"loso_max_emp_p_z": loso_max_p, "n_nan_period_excluded": n_nan_period, "slices": t1_slices},
        "t3_t4_tests": {
            "mw_quiet_large_gt_small_overlap_G7_8p7_BP4p8_G4": mw_ql_vs_qs_ov,
            "mw_large_mira_gt_quiet_small_overlap_G7_8p7_BP4p8_G4": mw_ml_vs_qs_ov,
            "mw_large_mira_gt_quiet_large_matched_G6_8p7_th1p7_BP4p8_G4_sig2d": mw_ml_vs_ql_sig,
            "mw_large_mira_gt_quiet_large_matched_G6_8p7_th1p7_BP4p8_G4_ratio": mw_ml_vs_ql_rat,
            "mw_large_mira_gt_quiet_large_dust_overlap": mw_ml_vs_ql_dust,
            "mw_large_mira_gt_quiet_large_akari_only": mw_ml_vs_ql_akari,
            "common_support_g4_svd_is_mira": ps_cs_mira,
            "common_support_g4_svd_radius": ps_cs_rad,
            "svd_partial_quiet_100": ps_quiet_100,
            "svd_partial_quiet_100_G_ge_6": ps_quiet_100_g6,
            "within_large_mira_colspan_amplitude_confound": ps_lg_colspan,
        },
        "t5_working_hierarchical": hier,
        "t5_svd_component_specificity_mira80": comp_mira,
        "t5_svd_component_specificity_quiet100": comp_quiet,
        "gates": {
            "ARMS_ELIGIBLE": arms_eligible, "T1_MIRA_REPLICATION": t1_pass, "T2_SMALL_MIRA_NULL": t2_pass,
            "T3_PSF_TRIGGER": t3_psf_trigger, "T3_QUIET_SMALL_OK": t3_quiet_small_ok,
            "T4a_QUIET_RADIUS_SCALING": t4a_quiet_radius, "T4b_MIRA_GT_QUIET_MATCHED": t4b_mira_exceeds_quiet,
            "AMP_CONFOUNDED": amp_confounded, "T5_MIRA_OK": t5_mira_ok, "T5_QUIET_OK": t5_quiet_ok,
        },
        "LOCKED_VERDICT": verdict,
    }
    out_j = os.path.join(P3V4, "05_locked_p3v4_results.json")
    open(out_j, "w", encoding="utf-8").write(json.dumps(summary, indent=2))
    print(f"\nSAVED {out_j} (total runtime {time.time()-t0:.1f}s)!", flush=True)
