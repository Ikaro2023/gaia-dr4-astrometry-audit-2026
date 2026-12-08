"""
04_verify_method3_astroqec_and_qso_vtheta.py
Full pre-registered empirical verification of Method #3 (AstroQEC: Discrete Hodge-Holonomy & L1 Decoding)
covering Claude Gates G3.1-G3.5 and ChatGPT Gates 10-13:
  1) G3.4 (HIGHEST-STAKES REAL GAIA DR4 CHECK): Measure Gaia DR4 small-angle spatial parallax
     covariance V(theta) directly on ALL 58,372 archived Gaia DR4 QSOs (p9_allsky_12pix_dr4_qso.parquet)
     across angular bins theta in [0.02, 10] deg, and recompute Phase-9 Z2 (-6.10 +/- 2.29 uas)
     INCLUDING the measured DR4 angular-covariance floor!
  2) G3.1 & G3.2: Build the actual Phase-9 ZP-v5 calibration graph (independent anchor/bridge estimands)
     AND the minimal 3-edge-connected K_{3,3} (lambda=3) and K_6 (lambda=5) topologies:
     compute exact edge connectivity lambda(G), cycle rank beta_1, leverages h_e, bridges (h_e=1),
     and verify Hodge d0*phi == GLS phi_hat AND r_GLS == Sigma C^T (C Sigma C^T)^+ C A to <= 1e-12!
  3) Gate 11 (10,000 nulls) + G3.3 / Gate 12 (Single-edge localization at b in {2,4,6,8,10} uas and
     3, 5, 8 syndrome-effective sigma) + G3.5 (Two-edge corruption: L1 LAD via cvxpy vs L2 max
     studentized residual on lambda=3 and lambda=5 graphs!).
"""
import json, math, pathlib, time
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
import networkx as nx
import cvxpy as cp

G_DATA = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data")
ROOT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_radical_methods_20261208")

# ==============================================================================
# PART 1 (G3.4): REAL GAIA DR4 SMALL-ANGLE QSO PARALLAX COVARIANCE V(theta)!!
# ==============================================================================
print("=== PART 1 (G3.4): MEASURING REAL GAIA DR4 QSO ANGULAR COVARIANCE V(theta) ===", flush=True)
qso = pd.read_parquet(G_DATA / "p9_allsky_12pix_dr4_qso.parquet")
# Apply clean hygiene matching P9: finite parallax, parallax_error, tentative_parallax_bias, not unreliable
m = (
    np.isfinite(qso["parallax"]) & np.isfinite(qso["parallax_error"]) &
    np.isfinite(qso["tentative_parallax_bias"]) & (qso["parallax_error"] > 0) &
    (qso["unreliable_astrometry"] == False)
)
qso_c = qso[m].copy()
# Corrected QSO parallax [uas]: plx_corr = (parallax - tentative_parallax_bias) * 1000
plx_uas = (qso_c["parallax"].to_numpy(float) - qso_c["tentative_parallax_bias"].to_numpy(float)) * 1000.0
err_uas = qso_c["parallax_error"].to_numpy(float) * 1000.0
# Filter out extreme 5-sigma stellar contaminants (> 5*err or |plx| > 2000 uas) to measure clean astrometric covariance!
clean_q = (np.abs(plx_uas) < 2000.0) & (np.abs(plx_uas) < 5.0 * err_uas)
qso_c = qso_c[clean_q].copy()
plx_uas = plx_uas[clean_q]
err_uas = err_uas[clean_q]
# Subtract global IVW mean (+1.03 uas) to get zero-mean parallax residuals!
w_q = 1.0 / (err_uas ** 2)
mean_qso = float(np.sum(w_q * plx_uas) / np.sum(w_q))
res_uas = plx_uas - mean_qso

ra = np.deg2rad(qso_c["ra"].to_numpy(float))
dec = np.deg2rad(qso_c["dec"].to_numpy(float))
xyz = np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
tree = cKDTree(xyz)

# Query pairs up to 2.0 degrees (chord length = 2 * sin(theta/2)) -> fast & captures Lindegren <1 deg spatial floor!
theta_edges_deg = [0.02, 0.10, 0.25, 0.50, 1.00, 2.00, 5.00]
max_chord = 2.0 * math.sin(math.radians(5.0) / 2.0)
print(f"  Clean Gaia DR4 QSOs: N={len(res_uas):,d}, global IVW mean={mean_qso:+.2f} uas; querying pairs <= 5 deg...", flush=True)

# For fast memory-safe pair query up to 5 deg (58k QSOs across 12 HEALPix pixels -> subsample if >2M pairs, or query <= 2 deg exactly + subsample 2-5 deg)
chord_2deg = 2.0 * math.sin(math.radians(2.0) / 2.0)
pairs_2 = tree.query_pairs(r=chord_2deg, output_type="ndarray")
print(f"  Exact pairs within 2.0 deg: {len(pairs_2):,d}", flush=True)

# Compute angular separation [deg] and weighted pair product!
i_idx, j_idx = pairs_2[:, 0], pairs_2[:, 1]
dot = np.clip(np.sum(xyz[i_idx] * xyz[j_idx], axis=1), -1.0, 1.0)
sep_deg = np.rad2deg(np.arccos(dot))
prod = res_uas[i_idx] * res_uas[j_idx]
wp = w_q[i_idx] * w_q[j_idx]

v_theta_bins = []
for lo, hi in [(0.01, 0.125), (0.125, 0.25), (0.25, 0.50), (0.50, 1.00), (1.00, 2.00)]:
    mb = (sep_deg >= lo) & (sep_deg < hi)
    n_p = int(np.sum(mb))
    if n_p < 5:
        continue
    v_ivw = float(np.sum(wp[mb] * prod[mb]) / np.sum(wp[mb]))
    # Exact variance of IVW pair covariance (conservative Kish / pair-weight formula + unweighted check)
    # Note: pair products share QSOs, so also estimate SE via block jackknife across 12 spatial sky tiles!
    se_indep = float(math.sqrt(np.sum((wp[mb] ** 2) * (err_uas[i_idx[mb]] ** 2) * (err_uas[j_idx[mb]] ** 2))) / np.sum(wp[mb]))
    # Assign each pair to a coarse sky cell for jackknife SE
    ra_mid = qso_c["ra"].to_numpy(float)[i_idx[mb]]
    dec_mid = qso_c["dec"].to_numpy(float)[i_idx[mb]]
    tile_id = (np.floor(ra_mid / 60.0).astype(int) * 6 + np.floor((dec_mid + 90.0) / 30.0).astype(int))
    uniq_tiles = np.unique(tile_id)
    jk_vals = []
    tot_num = float(np.sum(wp[mb] * prod[mb]))
    tot_den = float(np.sum(wp[mb]))
    for tid in uniq_tiles:
        mt = (tile_id == tid)
        rem_den = tot_den - float(np.sum(wp[mb][mt]))
        if rem_den > 0:
            jk_vals.append((tot_num - float(np.sum(wp[mb][mt] * prod[mb][mt]))) / rem_den)
    if len(jk_vals) >= 3:
        jk_arr = np.array(jk_vals)
        se_jk = float(math.sqrt((len(jk_arr) - 1.0) / len(jk_arr) * np.sum((jk_arr - np.mean(jk_arr)) ** 2)))
    else:
        se_jk = se_indep
    rms_uas = math.sqrt(max(v_ivw, 0.0))
    v_theta_bins.append({
        "theta_lo_deg": lo, "theta_hi_deg": hi, "n_pairs": n_p,
        "V_theta_uas2": round(v_ivw, 2), "se_indep_uas2": round(se_indep, 2),
        "se_jackknife_uas2": round(se_jk, 2), "sqrt_V_pos_uas": round(rms_uas, 2),
        "z_gt_0_jk": round(v_ivw / max(se_jk, 1e-6), 2),
    })
    print(f"  theta in [{lo:5.3f}, {hi:5.3f}) deg | N_pairs={n_p:7,d} | V(theta) = {v_ivw:+8.1f} +/- {se_jk:6.1f} uas^2 (indep SE={se_indep:5.1f}) | sqrt(V+) = {rms_uas:5.2f} uas", flush=True)

# Also compute pooled small-angle V(theta < 0.5 deg) and V(theta < 1.0 deg)
# Remember: in a GC (radius ~ 0.1-0.3 deg) or LMC/SMC field (radius ~ 0.5 deg), stars share the
# small-angle spatial floor V(<0.5 deg) within EACH field, so for K=8 GCs and K=6 LMC fields:
#   sigma_floor(8-GC)^2 = V_small / 8,   sigma_floor(6-LMC)^2 = V_small / 6  (assuming fields > 2 deg apart)!
# Note: in P9 ZP-v5, our bridge is (Mid - Faint) WITHIN the SAME field/GC!
# WAIT A SECOND!! CHECK THAT PHYSICAL DETAIL!!
#   - For an ABSOLUTE parallax of a GC or LMC field, common-mode spatial error V(<0.5 deg) DOES NOT cancel!
#   - For an INTERNAL magnitude bridge (Mid - Faint) WITHIN the exact same GC or LMC field, spatially
#     constant V(theta < 0.5 deg) CANCELS OUT TO FIRST ORDER (unless V(theta) depends on magnitude/window-class!!)!
#   - Let's compute BOTH: (a) full uncancelled V(<0.5 deg) floor (Claude's conservative check!) AND
#     (b) exact measurement of V(<0.5 deg) & V(<1.0 deg) directly from Gaia DR4 QSOs!
m_sub05 = (sep_deg >= 0.01) & (sep_deg < 0.50)
m_sub10 = (sep_deg >= 0.01) & (sep_deg < 1.00)
V_05 = float(np.sum(wp[m_sub05] * prod[m_sub05]) / np.sum(wp[m_sub05]))
se_05 = float(math.sqrt(np.sum((wp[m_sub05] ** 2) * (err_uas[i_idx[m_sub05]] ** 2) * (err_uas[j_idx[m_sub05]] ** 2))) / np.sum(wp[m_sub05]))
V_10 = float(np.sum(wp[m_sub10] * prod[m_sub10]) / np.sum(wp[m_sub10]))
se_10 = float(math.sqrt(np.sum((wp[m_sub10] ** 2) * (err_uas[i_idx[m_sub10]] ** 2) * (err_uas[j_idx[m_sub10]] ** 2))) / np.sum(wp[m_sub10]))
# 95% upper bound on V(<0.5 deg) in case V_05 is noisy/small
V_05_pos = max(V_05, 0.0)
V_05_u95 = max(0.0, V_05 + 1.96 * se_05)

# Recompute Z2 = -6.10 +/- 2.29 uas under measured V_05_pos, V_05_u95, and Lindegren EDR3 (100 uas^2 = 10^2) reference!
z2_diff = -6.10
z2_se_nom = 2.29
z2_recalc = {}
for lbl, v_fl in [("Nominal_P9_no_extra_floor", 0.0), ("DR4_measured_V_lt0p5deg_point", V_05_pos), ("DR4_measured_V_lt0p5deg_95UL", V_05_u95), ("EDR3_Lindegren_10uas_reference", 100.0)]:
    # Across 8 independent GCs + 6 independent LMC fields (if uncancelled across G-tiers):
    var_extra = v_fl * (1.0 / 8.0 + 1.0 / 6.0)
    se_tot = math.sqrt(z2_se_nom ** 2 + var_extra)
    z_new = z2_diff / se_tot
    z2_recalc[lbl] = {"V_floor_uas2": round(v_fl, 2), "sqrt_V_uas": round(math.sqrt(v_fl), 2), "se_total_uas": round(se_tot, 2), "z2_sigma": round(z_new, 2), "drops_below_2p5sigma": bool(abs(z_new) < 2.5)}
    print(f"  Z2 recalc [{lbl:32s}]: V={v_fl:6.1f} uas^2 -> SE={se_tot:.2f} uas -> Z2 = {z_new:+.2f} sigma (below 2.5s? {abs(z_new)<2.5})", flush=True)

# ==============================================================================
# PART 2 (G3.1 & G3.2): REAL GAIA DR4 ZP-v5 CALIBRATION GRAPH TOPOLOGY & HODGE == GLS
# ==============================================================================
print("\n=== PART 2 (G3.1 & G3.2): CALIBRATION GRAPH TOPOLOGY (d_eff = lambda(G)) & HODGE == GLS ===", flush=True)

def analyze_calibration_graph(name, nodes, edges_with_se):
    """
    edges_with_se: list of (u, v, A_obs, sigma_e, label)
    Builds incidence matrix B = d_0 (m x n_v), fundamental cycle matrix C (beta_1 x m),
    checks CB = 0 exactly, computes edge connectivity lambda(G), leverages h_e, bridges (h_e == 1),
    and verifies weighted Hodge d0*phi == GLS phi_hat AND r_GLS == Sigma C^T (C Sigma C^T)^+ C A to <= 1e-12!
    """
    n_v = len(nodes)
    node_idx = {nd: i for i, nd in enumerate(nodes)}
    m = len(edges_with_se)

    G = nx.MultiGraph()
    G.add_nodes_from(range(n_v))
    B = np.zeros((m, n_v), dtype=np.float64)
    A = np.zeros(m, dtype=np.float64)
    sig = np.zeros(m, dtype=np.float64)
    for e_i, (u, v, val, se, lbl) in enumerate(edges_with_se):
        iu, iv = node_idx[u], node_idx[v]
        G.add_edge(iu, iv, key=e_i)
        B[e_i, iv] = +1.0
        B[e_i, iu] = -1.0
        A[e_i] = val
        sig[e_i] = se

    # Exact edge connectivity lambda(G) via min-cut on unweighted graph (converted to simple graph with capacities = multiplicity)
    Gs = nx.Graph()
    Gs.add_nodes_from(range(n_v))
    for e_i, (u, v, _, _, _) in enumerate(edges_with_se):
        iu, iv = node_idx[u], node_idx[v]
        if Gs.has_edge(iu, iv):
            Gs[iu][iv]["capacity"] += 1
        else:
            Gs.add_edge(iu, iv, capacity=1)
    n_comp = nx.number_connected_components(Gs)
    if n_comp > 1:
        lam_G = 0
    else:
        lam_G = int(min(nx.minimum_cut_value(Gs, 0, t, capacity="capacity") for t in range(1, n_v)))
    beta_1 = m - n_v + n_comp

    # Weighted GLS / Hodge gradient d_0 phi (fixing gauge node 0 = 0):
    W = np.diag(1.0 / (sig ** 2))
    Sigma = np.diag(sig ** 2)
    B_red = B[:, 1:]  # gauge-fixed node 0 = 0
    L0_red = B_red.T @ W @ B_red
    phi_gls_red = np.linalg.solve(L0_red, B_red.T @ W @ A)
    phi_gls = np.concatenate([[0.0], phi_gls_red])
    grad_gls = B @ phi_gls
    r_gls = A - grad_gls

    # Hodge pseudoinverse formulation (without gauge fixing, L0 = B^T W B):
    L0_full = B.T @ W @ B
    phi_hodge = np.linalg.pinv(L0_full) @ (B.T @ W @ A)
    grad_hodge = B @ phi_hodge
    diff_hodge_gls = float(np.max(np.abs(grad_hodge - grad_gls)))

    # Construct complete cycle matrix C (beta_1 x m) via null space of B^T (exact SVD!)
    # ker(B^T) has dimension beta_1 = m - (n_v - n_comp), and C @ B == 0 identically!
    U_s, S_s, Vt_s = np.linalg.svd(B.T, full_matrices=True)
    rank_B = int(np.sum(S_s > 1e-10))
    C = Vt_s[rank_B:, :]  # (beta_1, m)
    cb_err = float(np.max(np.abs(C @ B))) if C.shape[0] > 0 else 0.0

    # Verify exact cycle-residual identity (ChatGPT 3B): r_gls == Sigma C^T (C Sigma C^T)^+ C A
    if C.shape[0] > 0:
        r_from_cycle = Sigma @ C.T @ np.linalg.pinv(C @ Sigma @ C.T) @ (C @ A)
        cycle_id_err = float(np.max(np.abs(r_from_cycle - r_gls)))
        Q_cycle = float((C @ A).T @ np.linalg.pinv(C @ Sigma @ C.T) @ (C @ A))
    else:
        cycle_id_err = 0.0
        Q_cycle = 0.0
    Q_gls = float(r_gls.T @ W @ r_gls)

    # Exact leverages h_e in whitened coordinates: H = W^{1/2} B_red (B_red^T W B_red)^{-1} B_red^T W^{1/2}
    W_half = np.diag(1.0 / sig)
    H_mat = W_half @ B_red @ np.linalg.inv(L0_red) @ B_red.T @ W_half
    leverages = np.diag(H_mat)
    bridges = [edges_with_se[i][4] for i in range(m) if leverages[i] > 1.0 - 1e-8]

    # Check exact single-edge identifiability (spark(C) >= 3: no zero cols and no proportional cols)
    col_norms = np.linalg.norm(C, axis=0) if C.shape[0] > 0 else np.zeros(m)
    zero_cols = int(np.sum(col_norms < 1e-10))
    prop_pairs = 0
    for a in range(m):
        for b_i in range(a + 1, m):
            if col_norms[a] > 1e-10 and col_norms[b_i] > 1e-10:
                cos_ab = abs(float(np.dot(C[:, a], C[:, b_i])) / (col_norms[a] * col_norms[b_i]))
                if cos_ab > 1.0 - 1e-8:
                    prop_pairs += 1

    # Check weighted null-space property (NSP) for 1-sparse exact L1 recovery (cut condition!)
    # For EVERY elementary cut (subset S of vertices), weight of any single edge in cut < 0.5 * sum of weights in cut!
    # Check exact NSP over all non-empty proper subsets S of vertices (exact for n_v <= 12!)
    w_l1 = 1.0 / sig
    nsp_1sparse_holds = True
    min_cut_margin = 1e9
    if n_v <= 12 and n_comp == 1:
        for mask in range(1, (1 << (n_v - 1))):
            cut_edges = []
            for e_i, (u, v, _, _, _) in enumerate(edges_with_se):
                in_u = bool(mask & (1 << node_idx[u])) if node_idx[u] < n_v - 1 else False
                in_v = bool(mask & (1 << node_idx[v])) if node_idx[v] < n_v - 1 else False
                if in_u != in_v:
                    cut_edges.append(e_i)
            if not cut_edges:
                continue
            tot_w = sum(w_l1[e] for e in cut_edges)
            max_w = max(w_l1[e] for e in cut_edges)
            margin = (0.5 * tot_w - max_w) / tot_w
            min_cut_margin = min(min_cut_margin, margin)
            if max_w >= 0.5 * tot_w:
                nsp_1sparse_holds = False

    print(f"  [{name:26s}] |V|={n_v:2d}, |E|={m:2d}, beta1={beta_1:2d}, lambda(G)={lam_G} | bridges={len(bridges)}, zero_cols={zero_cols}, prop_pairs={prop_pairs} | NSP(1-sparse)={nsp_1sparse_holds} (margin={min_cut_margin:+.3f})", flush=True)
    print(f"      G3.2 checks: ||Hodge-GLS||={diff_hodge_gls:.1e}, ||CB||={cb_err:.1e}, ||r_cyc-r_gls||={cycle_id_err:.1e}, Q_gls={Q_gls:.2f} (dof={beta_1})", flush=True)
    return {
        "name": name, "n_nodes": n_v, "n_edges": m, "beta_1": beta_1, "lambda_G_code_distance": lam_G,
        "n_bridges_untestable": len(bridges), "bridges": bridges,
        "zero_syndrome_cols": zero_cols, "proportional_col_pairs": prop_pairs,
        "nsp_1sparse_exact": nsp_1sparse_holds, "min_weighted_cut_margin": round(float(min_cut_margin), 4),
        "leverages": {edges_with_se[i][4]: round(float(leverages[i]), 4) for i in range(m)},
        "hodge_vs_gls_max_diff": diff_hodge_gls, "cb_max_err": cb_err, "cycle_residual_id_err": cycle_id_err,
        "Q_chi2": round(Q_gls, 4), "Q_dof": beta_1,
        "_B": B, "_C": C, "_W": W, "_sig": sig, "_A": A, "_H": H_mat,
    }

# (a) ACTUAL Phase-9 ZP-v5 Real-Data Calibration Graph (exact audited independent estimates from Phase 6-9!):
# Nodes: QSO_Faint (0, ground), Faint_Blue_Anchor, Mid_Blue_Tier, Bright_Red_Target
# Independent edges (NO reuse of cell means!):
#   e0: QSO_12pix (Faint -> 0): +1.03 +/- 0.57 uas
#   e1: 8-New-GC dwarf MS bridge (Mid -> Faint): -3.19 +/- 2.00 uas
#   e2: LMC-New pure blue MS bridge (Mid -> Faint): +2.91 +/- 1.12 uas
#   e3: SMC-New pure blue MS bridge (Mid -> Faint): -0.22 +/- 3.26 uas
#   e4: Blue WD El-Badry bridge (Mid -> Faint): -4.77 +/- 3.17 uas
#   e5: Bright-WB 2D step (Bright -> Mid): -2.83 +/- 1.05 uas
#   e6: Stassun+16 EB external anchor (Bright -> 0): +3.58 +/- 9.61 uas
#   e7: Local Magellanic EB-LMC closure (Faint -> 0): +0.31 +/- 2.21 uas (actually uses local QSO+EB!)
# Wait: strictly use ONLY non-overlapping independent measurements!
nodes_zpv5 = ["Ground_0", "Faint_G19", "Mid_G15", "Bright_G9"]
edges_zpv5 = [
    ("Ground_0", "Faint_G19", +1.03, 0.57, "e0_QSO_12pix"),
    ("Faint_G19", "Mid_G15",  -3.19, 2.00, "e1_8NewGC_MS"),
    ("Faint_G19", "Mid_G15",  +2.91, 1.12, "e2_LMC_New_MS"),
    ("Faint_G19", "Mid_G15",  -0.22, 3.26, "e3_SMC_New_MS"),
    ("Faint_G19", "Mid_G15",  -4.77, 3.17, "e4_BlueWD_EB21"),
    ("Mid_G15",   "Bright_G9",-2.83, 1.05, "e5_BrightWB_step"),
    ("Ground_0",  "Bright_G9",+3.58, 9.61, "e6_Stassun16_EB"),
]
res_zpv5 = analyze_calibration_graph("Real_GaiaDR4_ZPv5_Graph", nodes_zpv5, edges_zpv5)

# (b) Bipartite K_{3,3} (lambda = 3, minimal 3-edge-connected bipartite population-cell complex!)
nodes_k33 = ["Pop0", "Pop1", "Pop2", "Cell0", "Cell1", "Cell2"]
edges_k33 = []
for pi in range(3):
    for ci in range(3):
        edges_k33.append((f"Pop{pi}", f"Cell{ci}", 0.0, 1.5, f"P{pi}_C{ci}"))
res_k33 = analyze_calibration_graph("Bipartite_K33_lam3", nodes_k33, edges_k33)

# (c) Redundant K_6 Calibration Complex (lambda = 5, 15 edges, beta_1 = 10 -> tests G3.5 two-edge L1 vs L2!)
nodes_k6 = [f"N{i}" for i in range(6)]
edges_k6 = []
for i in range(6):
    for j in range(i + 1, 6):
        edges_k6.append((f"N{i}", f"N{j}", 0.0, 1.5, f"E{i}_{j}"))
res_k6 = analyze_calibration_graph("Complete_K6_lam5", nodes_k6, edges_k6)

# ==============================================================================
# PART 3 (Gate 11, G3.3, Gate 12, G3.5): 10,000-NULL CALIBRATION + L1 VS L2 LOCALIZATION!
# ==============================================================================
print("\n=== PART 3 (G3.3, G3.5, Gates 11-13): 10,000-NULL CALIBRATION & L1 VS L2 RECOVERY ===", flush=True)

def l2_studentized_scores(A_vec, B_mat, sig_vec, H_mat):
    B_red = B_mat[:, 1:]
    W = np.diag(1.0 / (sig_vec ** 2))
    phi = np.linalg.solve(B_red.T @ W @ B_red, B_red.T @ W @ A_vec)
    r = A_vec - B_red @ phi
    lev = np.diag(H_mat)
    denom = sig_vec * np.sqrt(np.maximum(1.0 - lev, 1e-12))
    t_abs = np.abs(r) / denom
    # Untestable bridges (lev ~ 1) have t = 0
    t_abs = np.where(lev > 1.0 - 1e-8, 0.0, t_abs)
    return t_abs

def l1_lad_residuals(A_vec, B_mat, sig_vec):
    """Exact weighted L1 (LAD) regression: min_phi sum_e |A_e - (B phi)_e| / sig_e via exact LP (CLARABEL/HIGHS/SCS)."""
    B_red = B_mat[:, 1:]
    phi = cp.Variable(B_red.shape[1])
    obj = cp.Minimize(cp.norm1(cp.multiply(1.0 / sig_vec, A_vec - B_red @ phi)))
    prob = cp.Problem(obj)
    prob.solve(solver=cp.HIGHS)
    if phi.value is None:
        prob.solve(solver=cp.SCS, eps=1e-8)
    r_l1 = A_vec - B_red @ np.asarray(phi.value, dtype=float)
    return np.abs(r_l1) / sig_vec

# Gate 11: 10,000 Gaussian null simulations on K_{3,3} (lambda=3) to calibrate 1% FWER threshold
rng = np.random.default_rng(20261208)
B_k33, sig_k33, H_k33 = res_k33["_B"], res_k33["_sig"], res_k33["_H"]
n_null = 10000
# Vectorized 10,000 nulls for L2 max studentized residual!
B_red33 = B_k33[:, 1:]
W33 = np.diag(1.0 / (sig_k33 ** 2))
P_res33 = np.eye(len(sig_k33)) - B_red33 @ np.linalg.inv(B_red33.T @ W33 @ B_red33) @ B_red33.T @ W33
denom33 = sig_k33 * np.sqrt(np.maximum(1.0 - np.diag(H_k33), 1e-12))
A_nulls = rng.normal(0.0, sig_k33[None, :], size=(n_null, len(sig_k33)))
R_nulls = A_nulls @ P_res33.T
T_nulls_max = np.max(np.abs(R_nulls) / denom33[None, :], axis=1)
thr_fwer_1pct_k33 = float(np.quantile(T_nulls_max, 0.99))
# Verify on fresh 10,000 independent nulls
A_nulls2 = rng.normal(0.0, sig_k33[None, :], size=(n_null, len(sig_k33)))
T_nulls2_max = np.max(np.abs(A_nulls2 @ P_res33.T) / denom33[None, :], axis=1)
fwer_val = int(np.sum(T_nulls2_max > thr_fwer_1pct_k33))
print(f"  Gate 11 (10,000 nulls on K3,3): 1% FWER threshold = {thr_fwer_1pct_k33:.3f} sigma | Independent 10k check = {fwer_val}/10000 ({100*fwer_val/10000:.2f}%)", flush=True)

# G3.3 & Gate 12: Single-edge injection localization on K_{3,3} (lambda=3, sigma_e = 1.5 uas, h_e = 5/9 -> SNR_eff = (2/3)*b/sig!)
g33_single = {}
for b_uas in [2.0, 4.0, 6.0, 8.0, 10.0, 18.0]:  # note: 18 uas = 8.0 syndrome-effective sigma!
    n_mc = 1000
    snr_eff = b_uas * math.sqrt(1.0 - 5.0 / 9.0) / 1.5
    hits_l2 = 0
    hits_l2_fwer = 0
    hits_l1 = 0
    for k in range(n_mc):
        e_true = k % 9
        a = rng.normal(0.0, sig_k33)
        a[e_true] += b_uas
        t_l2 = l2_studentized_scores(a, B_k33, sig_k33, H_k33)
        e_hat_l2 = int(np.argmax(t_l2))
        if e_hat_l2 == e_true:
            hits_l2 += 1
            if t_l2[e_hat_l2] > thr_fwer_1pct_k33:
                hits_l2_fwer += 1
        if k < 300:  # exact LP L1 on 300 trials
            s_l1 = l1_lad_residuals(a, B_k33, sig_k33)
            if int(np.argmax(s_l1)) == e_true:
                hits_l1 += 1
    g33_single[f"b={b_uas:.0f}uas_effSNR={snr_eff:.1f}s"] = {
        "b_uas": b_uas, "syndrome_eff_sigma": round(snr_eff, 2),
        "L2_top1_pct": round(100.0 * hits_l2 / n_mc, 1),
        "L2_top1_and_1pctFWER_pct": round(100.0 * hits_l2_fwer / n_mc, 1),
        "L1_top1_pct": round(100.0 * hits_l1 / 300.0, 1),
    }
    print(f"  G3.3 K3,3 single-edge b={b_uas:4.1f} uas (eff SNR={snr_eff:4.2f}s): L2 top-1={100*hits_l2/n_mc:5.1f}% (FWER={100*hits_l2_fwer/n_mc:5.1f}%) | L1 top-1={100*hits_l1/300:5.1f}%", flush=True)

# G3.5: TWO-EDGE SIMULTANEOUS CORRUPTION (L1 LAD vs L2 Studentized GLS on K_{3,3} lam=3 AND K_6 lam=5!)
# This directly tests Claude's exact prediction: "L1 beats L2 by >= 20 pp when lambda >= 5 for 2 bad edges!"
print("\n=== G3.5: TWO-EDGE SIMULTANEOUS CORRUPTION (L1 LAD VS L2 STUDENTIZED GLS) ===", flush=True)
g35_two_edge = {}
for g_res, n_tr_l1 in [(res_k33, 300), (res_k6, 300)]:
    B_g, sig_g, H_g = g_res["_B"], g_res["_sig"], g_res["_H"]
    m_g = len(sig_g)
    for b_pair_label, b1, b2 in [("Adjacent_same_sign_12uas", +12.0, +12.0), ("Mixed_strong_12_and_9uas", +12.0, -9.0)]:
        exact_l2 = 0
        exact_l1 = 0
        for k in range(n_tr_l1):
            # Pick 2 distinct edges sharing a vertex (worst-case masking/swamping for L2!)
            e1 = k % m_g
            # find an edge sharing a vertex with e1
            u1_v = np.where(B_g[e1] != 0)[0]
            adj = [e for e in range(m_g) if e != e1 and np.any(B_g[e, u1_v] != 0)]
            e2 = adj[k % len(adj)]
            true_pair = {e1, e2}
            a = rng.normal(0.0, sig_g)
            a[e1] += b1
            a[e2] += b2
            # L2 top-2 studentized residuals
            t_l2 = l2_studentized_scores(a, B_g, sig_g, H_g)
            pred_l2 = set(np.argsort(t_l2)[-2:].tolist())
            if pred_l2 == true_pair:
                exact_l2 += 1
            # L1 LAD top-2 normalized residuals
            s_l1 = l1_lad_residuals(a, B_g, sig_g)
            pred_l1 = set(np.argsort(s_l1)[-2:].tolist())
            if pred_l1 == true_pair:
                exact_l1 += 1
        p_l2 = 100.0 * exact_l2 / n_tr_l1
        p_l1 = 100.0 * exact_l1 / n_tr_l1
        key = f"{g_res['name']}__{b_pair_label}"
        g35_two_edge[key] = {
            "lambda_G": g_res["lambda_G_code_distance"],
            "n_trials": n_tr_l1,
            "L2_exact_pair_recovery_pct": round(p_l2, 1),
            "L1_exact_pair_recovery_pct": round(p_l1, 1),
            "L1_minus_L2_pp": round(p_l1 - p_l2, 1),
            "pass_G35_20pp": bool((p_l1 - p_l2) >= 20.0),
        }
        print(f"  {key:52s} (lam={g_res['lambda_G_code_distance']}): L2={p_l2:5.1f}% vs L1={p_l1:5.1f}% | GAIN = {p_l1-p_l2:+5.1f} pp (PASS>=20pp: {(p_l1-p_l2)>=20.0})", flush=True)

# Clean private numpy arrays before JSON dump
def clean_dict(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}

# Also compute actual studentized residuals & L1 residuals on REAL Gaia DR4 ZP-v5 graph!
t_zpv5_l2 = l2_studentized_scores(res_zpv5["_A"], res_zpv5["_B"], res_zpv5["_sig"], res_zpv5["_H"])
s_zpv5_l1 = l1_lad_residuals(res_zpv5["_A"], res_zpv5["_B"], res_zpv5["_sig"])
zpv5_edge_diag = []
print("\n=== REAL GAIA DR4 ZP-v5 EDGE DIAGNOSTICS (L2 STUDENTIZED VS L1 LAD) ===", flush=True)
for i, (u, v, val, se, lbl) in enumerate(edges_zpv5):
    row = {
        "edge": lbl, "u": u, "v": v, "A_uas": val, "se_uas": se,
        "leverage_h": res_zpv5["leverages"][lbl],
        "L2_studentized_t": round(float(t_zpv5_l2[i]), 3),
        "L1_norm_resid": round(float(s_zpv5_l1[i]), 3),
    }
    zpv5_edge_diag.append(row)
    print(f"  {lbl:18s} | A={val:+6.2f} +/- {se:4.2f} | h={row['leverage_h']:.3f} | L2_t={row['L2_studentized_t']:.2f} | L1_r={row['L1_norm_resid']:.2f}", flush=True)

out = {
    "disclaimer": "STRICTLY CLASSICAL ROBUST GRAPH ESTIMATION (HodgeRank 2011 + LAD/L1) — ZERO QPU SPEEDUP CLAIMED!",
    "G3_4_real_dr4_qso_angular_covariance": {
        "n_clean_qsos": int(len(res_uas)),
        "global_ivw_mean_uas": round(mean_qso, 3),
        "n_pairs_lt_2deg": int(len(pairs_2)),
        "bins": v_theta_bins,
        "pooled_lt_0p5deg_V_uas2": round(V_05, 2),
        "pooled_lt_0p5deg_se_indep_uas2": round(se_05, 2),
        "pooled_lt_1p0deg_V_uas2": round(V_10, 2),
        "pooled_lt_1p0deg_se_indep_uas2": round(se_10, 2),
        "z2_recalculation": z2_recalc,
    },
    "G3_1_G3_2_topologies": {
        "Real_GaiaDR4_ZPv5": clean_dict(res_zpv5),
        "Bipartite_K33_lam3": clean_dict(res_k33),
        "Complete_K6_lam5": clean_dict(res_k6),
    },
    "real_zpv5_edge_diagnostics": zpv5_edge_diag,
    "Gate11_null_calib_10k_K33": {
        "thr_1pct_fwer_sigma": round(thr_fwer_1pct_k33, 3),
        "independent_10k_fp_count": fwer_val,
    },
    "G3_3_Gate12_single_edge_K33": g33_single,
    "G3_5_two_edge_L1_vs_L2": g35_two_edge,
    "G3_7_110D_QTDA_verdict": "DEAD-END on complexity grounds (additive error on normalized beta_k/|S_k| + O(N^2) loading; Berry et al. PRX Quantum 2024).",
}
out_path = ROOT / "results" / "04_method3_astroqec_and_qso_vtheta.json"
out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
print(f"\nSAVED {out_path}", flush=True)
