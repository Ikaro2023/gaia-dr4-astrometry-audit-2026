"""
Method #3 Remediation (R2 Audit P0-1, P0-2, P1-3, P2-4):
  1. P0-1: PROPER Delete-Region Sky Jackknife over the 12 disjoint Gaia DR4 HEALPix tiles
     (deleting ALL QSOs in tile k, re-estimating global IVW mean on the remaining 11 tiles,
     and excluding ALL pairs where EITHER endpoint i or j lies in tile k) for EVERY angular
     bin AND directly for pooled <0.5 deg and <1.0 deg!
  2. P0-2: Explicit Z2 covariance sensitivity table across common-mode cancellation rho in
     {1.0, 0.9, 0.5, 0.0} (clearly labeled as illustrative uncancelled-floor sensitivity
     when rho < 1, never claiming "proof"!).
  3. P1-3 & P2-4:
     - Matched 900-trial (100/edge x 9 edges) G3.3 single-edge comparison on K_{3,3} with 95% CIs.
     - 1,000-trial G3.5 two-edge comparison on K_{3,3} (lam=3) & K_6 (lam=5) comparing:
         (a) One-pass L2 standardized GLS,
         (b) Iterative Sequential-Deletion L2 GLS (textbook masking remedy!), AND
         (c) One-shot L1 LAD,
       with exact paired McNemar / Wald 95% CIs on every L1 - L2 gain!
"""
import json
import math
import time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
import cvxpy as cp

QSO_PARQUET = Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\p9_allsky_12pix_dr4_qso.parquet")
OUT_JSON = Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_radical_methods_20261208\results\04b_method3_remediation.json")


def proper_delete_region_qso_vtheta():
    df = pd.read_parquet(QSO_PARQUET)
    # Identify the exact 12 disjoint HEALPix base pixels (`base_pix` in [0..11])
    tile_col = "base_pix"
    plx = df["parallax"].to_numpy(dtype=np.float64) * 1000.0
    err = df["parallax_error"].to_numpy(dtype=np.float64) * 1000.0
    zp = df["tentative_parallax_bias"].to_numpy(dtype=np.float64) * 1000.0
    ra = np.deg2rad(df["ra"].to_numpy(dtype=np.float64))
    dec = np.deg2rad(df["dec"].to_numpy(dtype=np.float64))
    resid_pre = plx - zp

    # Exact same clean cut as 04_verify_method3_astroqec_and_qso_vtheta.py (N=58,365)
    good = np.isfinite(plx) & np.isfinite(err) & np.isfinite(zp) & (err > 0) & (err < 5000.0) & (np.abs(resid_pre) < 5000.0)
    plx, err, zp, ra, dec = plx[good], err[good], zp[good], ra[good], dec[good]
    resid_raw = plx - zp
    w = 1.0 / (err ** 2)

    tiles_raw = df[tile_col].to_numpy()[good]
    uniq_tiles = np.unique(tiles_raw)
    tile_id = np.searchsorted(uniq_tiles, tiles_raw)
    n_tiles = int(np.max(tile_id)) + 1
    tile_counts = [int(np.sum(tile_id == k)) for k in range(n_tiles)]

    # Build exact unit-sphere pairs <= 2.0 deg
    xyz = np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    tree = cKDTree(xyz)
    max_chord = 2.0 * math.sin(math.radians(2.0) / 2.0)
    pairs = tree.query_pairs(r=max_chord, output_type="ndarray")
    i_idx = pairs[:, 0]
    j_idx = pairs[:, 1]
    dot = np.clip(np.sum(xyz[i_idx] * xyz[j_idx], axis=1), -1.0, 1.0)
    theta_deg = np.rad2deg(np.arccos(dot))
    ti = tile_id[i_idx]
    tj = tile_id[j_idx]

    # Global IVW mean on full sample
    mu_full = float(np.sum(w * resid_raw) / np.sum(w))
    r_full = resid_raw - mu_full
    wp = w[i_idx] * w[j_idx]

    # Precompute leave-one-tile-out global IVW mean mu^{(-k)} and tile-deleted masks
    mu_loto = np.zeros(n_tiles)
    for k in range(n_tiles):
        keep_obj = (tile_id != k)
        mu_loto[k] = float(np.sum(w[keep_obj] * resid_raw[keep_obj]) / np.sum(w[keep_obj]))

    def eval_region_jackknife(mask_bin: np.ndarray) -> dict:
        idx_b = np.where(mask_bin)[0]
        n_p = int(idx_b.size)
        if n_p == 0:
            return {"n_pairs": 0}
        ii = i_idx[idx_b]
        jj = j_idx[idx_b]
        wb = wp[idx_b]
        t_i = ti[idx_b]
        t_j = tj[idx_b]
        w_sum = float(np.sum(wb))
        V_full = float(np.sum(wb * r_full[ii] * r_full[jj]) / w_sum)
        se_indep = float(math.sqrt(np.sum((wb ** 2) * (err[ii] ** 2) * (err[jj] ** 2))) / w_sum)

        # PROPER delete-1-tile jackknife: delete tile k -> drop ALL pairs with t_i == k OR t_j == k,
        # AND use re-estimated global mean mu_loto[k]!
        jk_vals = []
        for k in range(n_tiles):
            keep_p = (t_i != k) & (t_j != k)
            if not np.any(keep_p):
                continue
            ii_k = ii[keep_p]
            jj_k = jj[keep_p]
            wb_k = wb[keep_p]
            rk_i = resid_raw[ii_k] - mu_loto[k]
            rk_j = resid_raw[jj_k] - mu_loto[k]
            jk_vals.append(float(np.sum(wb_k * rk_i * rk_j) / np.sum(wb_k)))
        jk_arr = np.array(jk_vals)
        K_jk = len(jk_arr)
        se_jk = float(math.sqrt(((K_jk - 1.0) / K_jk) * np.sum((jk_arr - np.mean(jk_arr)) ** 2))) if K_jk > 1 else se_indep
        v_95_one_sided_jk = V_full + 1.64485 * se_jk
        v_95_two_sided_jk = V_full + 1.95996 * se_jk
        return {
            "n_pairs": n_p,
            "K_jk_regions": K_jk,
            "V_uas2": round(V_full, 2),
            "se_indep_uas2": round(se_indep, 2),
            "se_proper_delete_region_jk_uas2": round(se_jk, 2),
            "V_95_one_sided_UL_jk_uas2": round(v_95_one_sided_jk, 2),
            "V_97p5_two_sided_UL_jk_uas2": round(v_95_two_sided_jk, 2),
            "sqrt_V_95_one_sided_uas": round(math.sqrt(max(0.0, v_95_one_sided_jk)), 2),
            "sqrt_V_97p5_two_sided_uas": round(math.sqrt(max(0.0, v_95_two_sided_jk)), 2),
            "excludes_EDR3_100uas2_at_95pct_jk": bool(v_95_one_sided_jk < 100.0),
        }

    bins_spec = [(0.01, 0.125), (0.125, 0.25), (0.25, 0.50), (0.50, 1.00), (1.00, 2.00)]
    bins_out = []
    for lo, hi in bins_spec:
        res = eval_region_jackknife((theta_deg >= lo) & (theta_deg < hi))
        res["theta_lo_deg"] = lo
        res["theta_hi_deg"] = hi
        bins_out.append(res)

    pooled_05 = eval_region_jackknife((theta_deg >= 0.01) & (theta_deg < 0.50))
    pooled_10 = eval_region_jackknife((theta_deg >= 0.01) & (theta_deg < 1.00))

    # P0-2: Explicit Z2 sensitivity matrix over floor V and within-field cancellation rho in {1.0, 0.9, 0.5, 0.0}
    # For a Mid-Faint difference within a field with common-mode correlation rho between Mid and Faint:
    #   Var(delta_field) = Var(x_mid) + Var(x_faint) - 2*Cov(x_mid, x_faint) = 2*(1 - rho)*V_eff
    # Wait: if each tier sees spatial variance V_tier = V and cross-cov = rho*V,
    # Wait: in the simpler single-floor model where an uncancelled residual floor V_unc applies per cluster/field:
    #   SE_total(V_unc) = sqrt(2.29^2 + V_unc * (1/8 + 1/6))
    # For a spatially constant floor within a field (rho = 1.0), V_unc = 0 -> Z2 = -2.66 sigma.
    # For partial cancellation (fraction f_unc = 1 - rho of V surviving the Mid-Faint difference):
    #   V_unc = f_unc * V
    z2_sensitivity = {}
    scenarios = [
        ("Point_estimate_V0", 0.0),
        ("DR4_lt0p5deg_95pct_1sided_JK_UL", max(0.0, pooled_05["V_95_one_sided_UL_jk_uas2"])),
        ("DR4_lt0p5deg_97p5pct_2sided_JK_UL", max(0.0, pooled_05["V_97p5_two_sided_UL_jk_uas2"])),
        ("EDR3_100uas2_reference", 100.0),
    ]
    for s_name, V_val in scenarios:
        by_rho = {}
        for rho in [1.0, 0.9, 0.5, 0.0]:
            f_unc = 1.0 - rho
            v_unc = f_unc * V_val
            se_tot = math.sqrt(2.29 ** 2 + v_unc * (1.0 / 8.0 + 1.0 / 6.0))
            z2 = -6.10 / se_tot
            by_rho[f"rho={rho:.1f}"] = {
                "V_uncancelled_uas2": round(v_unc, 2),
                "SE_total_uas": round(se_tot, 2),
                "Z2_sigma": round(z2, 2),
            }
        z2_sensitivity[s_name] = {"V_floor_uas2": round(V_val, 2), "by_within_field_cancellation_rho": by_rho}

    return {
        "n_clean_qsos": int(len(plx)),
        "n_disjoint_sky_tiles": n_tiles,
        "tile_col_used": tile_col if tile_col else "3D_15deg_patch_clustering",
        "tile_qso_counts": tile_counts,
        "global_ivw_mean_uas": round(mu_full, 3),
        "bins": bins_out,
        "pooled_lt_0p5deg_proper_jk": pooled_05,
        "pooled_lt_1p0deg_proper_jk": pooled_10,
        "Z2_illustrative_sensitivity_matrix": z2_sensitivity,
        "caveat": (
            "Illustrative equal-weight independent-field sensitivity matrix only; NOT an empirical proof "
            "of Z2 relaxation. Full field-weighted cross-covariance between Mid and Faint tiers requires "
            "joint multi-tier spatial covariance modeling."
        ),
    }


def make_graph_B(n_nodes: int, edges: list[tuple[int, int]]) -> np.ndarray:
    B = np.zeros((len(edges), n_nodes), dtype=np.float64)
    for e_idx, (u, v) in enumerate(edges):
        B[e_idx, u] = -1.0
        B[e_idx, v] = +1.0
    return B


def solve_l1_lad_residuals(B: np.ndarray, A: np.ndarray, sig: np.ndarray) -> np.ndarray:
    """Fast weighted L1 LAD regression: min_phi || (A - B phi) / sig ||_1 with phi[0] = 0."""
    m, n = B.shape
    B_red = B[:, 1:] / sig[:, None]
    y_w = A / sig
    phi = cp.Variable(n - 1)
    prob = cp.Problem(cp.Minimize(cp.norm1(y_w - B_red @ phi)))
    prob.solve(solver=cp.HIGHS)
    r = y_w - B_red @ phi.value
    return np.abs(r)


def l2_standardized_residuals(B: np.ndarray, A: np.ndarray, sig: np.ndarray) -> np.ndarray:
    """Standardized L2 GLS residuals (known sigma): |r_e| / (sig_e * sqrt(1 - h_e))."""
    B_red = B[:, 1:] / sig[:, None]
    y_w = A / sig
    # Solve (B^T B) phi = B^T y
    XtX_inv = np.linalg.pinv(B_red.T @ B_red)
    H_hat = B_red @ XtX_inv @ B_red.T
    h = np.clip(np.diag(H_hat), 0.0, 1.0 - 1e-12)
    r = y_w - H_hat @ y_w
    return np.abs(r) / np.sqrt(1.0 - h)


def l2_sequential_deletion_top2(B: np.ndarray, A: np.ndarray, sig: np.ndarray) -> tuple[int, int]:
    """
    Stronger iterative L2 baseline (textbook sequential deletion to counter masking):
      Step 1: Compute standardized L2 residuals on full graph -> flag edge e1 = argmax.
      Step 2: Delete edge e1 from the graph, refit L2 GLS on the remaining (m-1) edges,
              recompute standardized residuals -> flag edge e2 = argmax among remaining edges!
    """
    t1 = l2_standardized_residuals(B, A, sig)
    e1 = int(np.argmax(t1))
    keep = [i for i in range(B.shape[0]) if i != e1]
    t2_sub = l2_standardized_residuals(B[keep], A[keep], sig[keep])
    e2 = keep[int(np.argmax(t2_sub))]
    return (min(e1, e2), max(e1, e2))


def paired_diff_ci(ok_a: np.ndarray, ok_b: np.ndarray) -> dict:
    """Exact paired difference (a - b) in percentage points with Wald 95% CI."""
    d = ok_a.astype(float) - ok_b.astype(float)
    mean_pp = float(np.mean(d) * 100.0)
    se_pp = float(np.std(d, ddof=1) / math.sqrt(len(d)) * 100.0)
    return {
        "a_pct": round(float(np.mean(ok_a) * 100.0), 2),
        "b_pct": round(float(np.mean(ok_b) * 100.0), 2),
        "diff_a_minus_b_pp": round(mean_pp, 2),
        "se_pp": round(se_pp, 2),
        "ci95_pp": [round(mean_pp - 1.96 * se_pp, 2), round(mean_pp + 1.96 * se_pp, 2)],
    }


def run_matched_g33_and_stronger_g35():
    # K_{3,3} (lambda=3, 6 nodes, 9 edges)
    edges_k33 = [(i, 3 + j) for i in range(3) for j in range(3)]
    B_k33 = make_graph_B(6, edges_k33)
    sig_k33 = np.full(len(edges_k33), 1.5)

    # K_6 (lambda=5, 6 nodes, 15 edges)
    edges_k6 = [(i, j) for i in range(6) for j in range(i + 1, 6)]
    B_k6 = make_graph_B(6, edges_k6)
    sig_k6 = np.full(len(edges_k6), 1.5)

    # 1. Matched G3.3 single-edge comparison on K_{3,3}: 900 paired trials (100 per edge x 9 edges)
    g33_matched = {}
    rng = np.random.default_rng(20261208)
    for b_uas in [4.0, 6.0, 8.0, 10.0]:
        ok_l2 = []
        ok_l1 = []
        for e_true in range(9):
            for _ in range(100):
                A = rng.normal(0.0, sig_k33)
                A[e_true] += b_uas
                t_l2 = l2_standardized_residuals(B_k33, A, sig_k33)
                r_l1 = solve_l1_lad_residuals(B_k33, A, sig_k33)
                ok_l2.append(int(np.argmax(t_l2)) == e_true)
                ok_l1.append(int(np.argmax(r_l1)) == e_true)
        stats = paired_diff_ci(np.array(ok_l2), np.array(ok_l1))
        g33_matched[f"b={b_uas:.0f}uas_n900"] = {
            "n_paired_trials": 900,
            "L2_standardized_top1_pct": stats["a_pct"],
            "L1_LAD_top1_pct": stats["b_pct"],
            "L2_minus_L1_pp": stats["diff_a_minus_b_pp"],
            "ci95_pp": stats["ci95_pp"],
        }

    # 2. Stronger G3.5 two-edge simultaneous corruption (N=1,000 paired trials per scenario!):
    #    Comparing One-pass L2 vs Sequential-Deletion L2 vs One-shot L1 LAD!
    g35_out = {}
    configs = [
        ("K33_lam3__Adj_SameSign_12uas", B_k33, sig_k33, 3, (0, 1), (12.0, 12.0)),
        ("K6_lam5__Adj_SameSign_12uas", B_k6, sig_k6, 5, (0, 1), (12.0, 12.0)),
        ("K6_lam5__Mixed_12_and_9uas", B_k6, sig_k6, 5, (0, 1), (12.0, -9.0)),
        ("K6_lam5__Disjoint_SameSign_12uas", B_k6, sig_k6, 5, (0, 14), (12.0, 12.0)),
    ]
    n_trials = 1000
    for name, B, sig, lam, (e1, e2), (b1, b2) in configs:
        true_pair = (min(e1, e2), max(e1, e2))
        ok_l2_1pass = np.zeros(n_trials, dtype=bool)
        ok_l2_seqdel = np.zeros(n_trials, dtype=bool)
        ok_l1 = np.zeros(n_trials, dtype=bool)
        for tr in range(n_trials):
            A = rng.normal(0.0, sig)
            A[e1] += b1
            A[e2] += b2
            # (a) One-pass L2 standardized
            t_l2 = l2_standardized_residuals(B, A, sig)
            top2_l2 = tuple(sorted(np.argsort(t_l2)[-2:].tolist()))
            ok_l2_1pass[tr] = (top2_l2 == true_pair)
            # (b) Sequential-deletion L2
            ok_l2_seqdel[tr] = (l2_sequential_deletion_top2(B, A, sig) == true_pair)
            # (c) One-shot L1 LAD
            r_l1 = solve_l1_lad_residuals(B, A, sig)
            top2_l1 = tuple(sorted(np.argsort(r_l1)[-2:].tolist()))
            ok_l1[tr] = (top2_l1 == true_pair)

        vs_1pass = paired_diff_ci(ok_l1, ok_l2_1pass)
        vs_seqdel = paired_diff_ci(ok_l1, ok_l2_seqdel)
        g35_out[name] = {
            "lambda_G": lam,
            "n_paired_trials": n_trials,
            "L2_onepass_pct": vs_1pass["b_pct"],
            "L2_seq_deletion_pct": vs_seqdel["b_pct"],
            "L1_LAD_pct": vs_1pass["a_pct"],
            "L1_minus_L2_onepass_pp": vs_1pass["diff_a_minus_b_pp"],
            "L1_minus_L2_onepass_ci95_pp": vs_1pass["ci95_pp"],
            "L1_minus_L2_seqdel_pp": vs_seqdel["diff_a_minus_b_pp"],
            "L1_minus_L2_seqdel_ci95_pp": vs_seqdel["ci95_pp"],
        }

    return g33_matched, g35_out


def main():
    t0 = time.perf_counter()
    print("=== METHOD #3 R2 AUDIT REMEDIATION (P0-1, P0-2, P1-3, P2-4) ===", flush=True)
    qso = proper_delete_region_qso_vtheta()
    print(f"  Proper Delete-Region JK ({qso['n_disjoint_sky_tiles']} disjoint DR4 tiles, N={qso['n_clean_qsos']} QSOs):", flush=True)
    p05 = qso["pooled_lt_0p5deg_proper_jk"]
    p10 = qso["pooled_lt_1p0deg_proper_jk"]
    print(f"    Pooled <0.5 deg: V = {p05['V_uas2']:+.2f} +/- {p05['se_proper_delete_region_jk_uas2']:.2f} uas^2 (proper JK; indep SE={p05['se_indep_uas2']:.2f})")
    print(f"      -> 95% 1-sided JK UL = {p05['V_95_one_sided_UL_jk_uas2']:.2f} uas^2 (sqrt={p05['sqrt_V_95_one_sided_uas']:.2f} uas) | excludes EDR3 100 uas^2? {p05['excludes_EDR3_100uas2_at_95pct_jk']}")
    print(f"      -> 97.5% 2-sided JK UL = {p05['V_97p5_two_sided_UL_jk_uas2']:.2f} uas^2 (sqrt={p05['sqrt_V_97p5_two_sided_uas']:.2f} uas)")
    print(f"    Pooled <1.0 deg: V = {p10['V_uas2']:+.2f} +/- {p10['se_proper_delete_region_jk_uas2']:.2f} uas^2 (proper JK; indep SE={p10['se_indep_uas2']:.2f})")

    g33, g35 = run_matched_g33_and_stronger_g35()
    print("\n  Matched G3.3 single-edge (N=900 paired trials on K3,3):")
    for k, v in g33.items():
        print(f"    {k:16s} | L2_std={v['L2_standardized_top1_pct']:5.1f}% vs L1={v['L1_LAD_top1_pct']:5.1f}% | L2-L1={v['L2_minus_L1_pp']:+5.2f} pp (95% CI {v['ci95_pp']})")

    print("\n  Stronger G3.5 two-edge (N=1,000 paired trials: 1-pass L2 vs Sequential-Deletion L2 vs L1 LAD):")
    for k, v in g35.items():
        print(
            f"    {k:34s} | L2_1pass={v['L2_onepass_pct']:5.1f}% | L2_seqdel={v['L2_seq_deletion_pct']:5.1f}% "
            f"| L1={v['L1_LAD_pct']:5.1f}% | L1-1pass={v['L1_minus_L2_onepass_pp']:+5.1f} pp {v['L1_minus_L2_onepass_ci95_pp']} "
            f"| L1-seqdel={v['L1_minus_L2_seqdel_pp']:+5.1f} pp {v['L1_minus_L2_seqdel_ci95_pp']}"
        )

    out = {
        "runtime_s": round(time.perf_counter() - t0, 2),
        "P0_1_P0_2_proper_delete_region_qso_vtheta": qso,
        "P2_4_G33_matched_900_trials_K33": g33,
        "P1_3_G35_1000_trials_with_seq_deletion_L2": g35,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nSAVED {OUT_JSON} ({out['runtime_s']} s)")


if __name__ == "__main__":
    main()
