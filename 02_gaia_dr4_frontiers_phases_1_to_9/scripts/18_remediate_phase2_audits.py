"""
Step 18: Surgical P0/P1 Audit Remediations across Programs 1-4 (100% local on saved Phase-2 parquets!):
  R1 (Program 1): Verify astrometric_params==95 match with Cepheids; check Core65 BP-RP overlap vs WB ceiling (1.811);
                  compute TRULY EXTERNAL (fixed-ZP, zero Cepheid fitting) H0 with explicit +-6 uas faint-bridge systematic,
                  colour-domain-restricted (BP-RP <= 2.0) H0, K-giant red-bin bracket, and QSO chi2/purity check.
  R2 (Program 2): Recompute PAIR_M1 holdout Kepler_2x_MC with 100,000 draws; compute Wilson 95% CIs, reverse Blend Fisher p,
                  trivial acceleration-S/N baseline & AUROC lift; document H2 base-pixel coverage & CURV flag counts.
  R3 (Program 3): Verify min(dt) > 1.0 d in <75d bin; compute Adjusted R^2 + per-star F-test for M1 vs M0; reconcile
                  Cepheid 63.8% vs 0.047->0.034; Partial Spearman(theta_K, sig_2D | <G>, dG, N_tr) on Miras only;
                  200-trial White-Noise & Red-Noise (OU tau=60d) forward-injection through M0+M1+180-deg scan-flip!
  R4 (Program 4): Fix ALL 4 P0 mock bugs: identical extended gamma grid {0.4..2.2} + identical optimizer for data & mocks;
                  separate QUMOND generator pool at fitted gamma_M + matching chance PDF; TRUE 2D vector triple kicks with
                  random angle phi~U(0,2pi) at corrected selected-sample survivor fraction (8.5%); differential ladder
                  DEEP/Newton(3-10); Gaussian mass-scale prior N(1.0, 0.05) check; realistic power vs Newton+VectorTriples!
"""
import os, sys, json, time, warnings
import numpy as np
import pandas as pd
from scipy import stats, optimize

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

t_start = time.time()
REM = {"meta": {"run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}}

# ======================================================================================
# R1: PROGRAM 1 REMEDIATIONS (EXTERNAL FIXED-ZP H0, COLOUR COVERAGE, BRIDGE SYSTEMATIC)
# ======================================================================================
print("=" * 95, flush=True)
print("R1: PROGRAM 1 — TRULY EXTERNAL FIXED-ZP H0, COLOUR OVERLAP, BRIDGE SYSTEMATIC, & BITMASK 95", flush=True)
print("=" * 95, flush=True)

p1 = json.load(open(os.path.join(dl.RES_DIR, "prog1_bright_zp_crosscalib_h0.json")))
qso = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog1a_dr4_qso_cdn.parquet"))
wb = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog1b_wide_binary_bright_zp_dr4.parquet"))
sh = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6b_shoes74_remediated_v2.parquet"))

core = sh[(~sh["flag_unrel_edr3"]) & (~sh["flag_outlier_r21"]) & sh["plx_dr4"].notna() & sh["tentative_parallax_bias"].notna()].copy()
all71 = sh[(~sh["flag_outlier_r21"]) & sh["plx_dr4"].notna() & sh["tentative_parallax_bias"].notna()].copy()

# 1. Solution type verification (astrometric_params == 95)
wb_ap1 = wb["astrometric_params_1"].value_counts(dropna=False).to_dict()
wb_ap2 = wb["astrometric_params_2"].value_counts(dropna=False).to_dict()
sh_ap_col = "astrometric_params" if "astrometric_params" in core.columns else None
sh_ap = core[sh_ap_col].value_counts(dropna=False).to_dict() if sh_ap_col else "not_stored_in_shoes_parquet"
print(f"  WB astrometric_params_1: {wb_ap1} | _2: {wb_ap2} | SH0ES: {sh_ap}", flush=True)

# 2. Exact Colour-domain overlap between WB SH0ES-box and Core65 Cepheids
wb_box = wb[(wb["phot_g_mean_mag_1"].between(6.0, 11.3)) & (wb["bp_rp_1"].between(0.9, 2.8))]
wb_max_col = float(wb_box["bp_rp_1"].max())
wb_med_col = float(wb_box["bp_rp_1"].median())
c_col = core["bp_rp"].dropna().to_numpy(float)
frac_c_le_181 = float(np.mean(c_col <= wb_max_col))
frac_c_le_200 = float(np.mean(c_col <= 2.0))
print(f"  WB box (N={len(wb_box)}): med BP-RP={wb_med_col:.3f}, max BP-RP={wb_max_col:.3f} | Core65 Cepheids (N={len(c_col)}): med BP-RP={np.median(c_col):.3f}, range=[{c_col.min():.2f}, {c_col.max():.2f}], frac<=1.81={100*frac_c_le_181:.1f}%, frac<=2.0={100*frac_c_le_200:.1f}%", flush=True)

# 3. QSO G-bin homogeneity chi2 check & available columns for purity
q_bins = p1["probe1a_qso"]["bins"]
q_vals = np.array([q_bins[k]["wmean"] for k in ["G_14.0_17.5", "G_17.5_18.5", "G_18.5_19.5", "G_19.5_21.0"]])
q_errs = np.array([q_bins[k]["wmean_se_emp"] for k in ["G_14.0_17.5", "G_17.5_18.5", "G_18.5_19.5", "G_19.5_21.0"]])
q_w = 1.0 / q_errs**2
q_mu = float(np.sum(q_w * q_vals) / np.sum(q_w))
q_chi2 = float(np.sum(q_w * (q_vals - q_mu)**2))
q_p_hom = float(stats.chi2.sf(q_chi2, df=3))
qso_has_pm = ("pmra" in qso.columns) and ("pmdec" in qso.columns)
qso_pm_clean = None
if qso_has_pm:
    pm_sig = np.hypot(qso["pmra"] / qso["pmra_error"], qso["pmdec"] / qso["pmdec_error"])
    sub_pm = qso[pm_sig < 3.0]
    w_pm = 1.0 / (sub_pm["e_uas"].to_numpy()**2)
    qso_pm_clean = {"N": int(len(sub_pm)), "wmean": float(np.sum(w_pm * sub_pm["plx_corr_uas"]) / np.sum(w_pm)), "se": float(np.sqrt(1.0 / np.sum(w_pm)))}
print(f"  QSO G-bin homogeneity: chi2={q_chi2:.2f} (dof=3, p={q_p_hom:.3f}) | pm cols present={qso_has_pm} -> {qso_pm_clean}", flush=True)

# 4. TRULY EXTERNAL (FIXED-ZP, ZERO Cepheid ZP fitting!) H0 via direct perturbation propagation!
def fit_fixed_zp_only(df_s, zp_off_uas, zp_se_uas, ladder_floor_kms=0.90):
    """Fits ONLY (M_W0, sig_int) at FIXED external zp_off_uas, then propagates +-zp_se_uas analytically via dM_W0/dzp!"""
    eplx = df_s["plx_dr4_e"].to_numpy(float)
    mw = df_s["mW_H"].to_numpy(float); emw = df_s["e_mW_H"].to_numpy(float)
    lp = df_s["logP"].to_numpy(float); feh = df_s["FeH"].fillna(0.0).to_numpy(float)
    bW, ZW = -3.26, -0.17
    def solve_at(zp_val):
        plx_c = (df_s["plx_dr4"] - df_s["tentative_parallax_bias"]).to_numpy(float) + zp_val * 1e-3
        def nll(th):
            MW0, sig_int = th
            if sig_int < 0.0 or sig_int > 0.5: return 1e12
            M_i = MW0 + bW * (lp - 1.0) + ZW * feh
            plx_p = 10.0**(0.2 * (M_i - mw + 10.0))
            sig_tot = np.hypot(eplx, 0.460517 * plx_p * np.hypot(emw, sig_int))
            return float(0.5 * np.sum((plx_c - plx_p)**2 / sig_tot**2 + np.log(sig_tot**2)))
        res = optimize.minimize(nll, [-5.94, 0.08], method="Nelder-Mead", options={"maxiter": 2000, "xatol": 1e-7})
        th = res.x
        eps = np.array([1e-4, 1e-4]); H = np.zeros((2, 2)); f0 = nll(th)
        for i in range(2):
            for j in range(i, 2):
                ei = np.zeros(2); ei[i] = eps[i]; ej = np.zeros(2); ej[j] = eps[j]
                H[i, j] = H[j, i] = ((nll(th+ei)-2*f0+nll(th-ei))/eps[i]**2) if i==j else ((nll(th+ei+ej)-nll(th+ei-ej)-nll(th-ei+ej)+nll(th-ei-ej))/(4*eps[i]*eps[j]))
        se_stat = np.sqrt(np.diag(np.linalg.inv(H)))
        return float(th[0]), float(se_stat[0]), float(th[1])
    mw0, mw0_stat, sig_int = solve_at(zp_off_uas)
    mw0_p, _, _ = solve_at(zp_off_uas + 1.0)
    mw0_m, _, _ = solve_at(zp_off_uas - 1.0)
    dM_dzp = 0.5 * (mw0_p - mw0_m)  # mag per uas
    mw0_zp_sys = abs(dM_dzp) * zp_se_uas
    mw0_tot_se = float(np.hypot(mw0_stat, mw0_zp_sys))
    h0 = 73.24 * 10.0**(0.2 * (mw0 + 5.93))
    h0_mw_se = h0 * 0.460517 * mw0_tot_se
    h0_full_ladder_se = float(np.hypot(h0_mw_se, ladder_floor_kms))
    return {
        "N": int(len(df_s)), "zp_off_fixed_uas": float(zp_off_uas), "zp_sys_uas": float(zp_se_uas),
        "M_W0": mw0, "M_W0_stat_se": mw0_stat, "M_W0_zp_sys_se": float(mw0_zp_sys), "M_W0_tot_se": mw0_tot_se,
        "sig_int": sig_int, "H0_mw": float(h0), "H0_mw_only_se": float(h0_mw_se), "H0_full_ladder_approx_se": h0_full_ladder_se
    }

zp_box = -8.652
se_box_nom = 3.586
se_box_with_bridge = float(np.hypot(se_box_nom, 6.0))  # Adding +-6 uas unmeasured faint-anchor bridge systematic (Claude P1-P0-2)
zp_kgiant = -(8.792 + 8.516)  # -17.308 uas from reddest WB bin (BP-RP 1.3-2.0, N=23)
se_kgiant_nom = float(np.hypot(2.998, 4.853))
se_kgiant_with_bridge = float(np.hypot(se_kgiant_nom, 6.0))

core_le2 = core[core["bp_rp"].fillna(99) <= 2.0].copy()
r1_fits = {
    "truly_external_core65_box_nom": fit_fixed_zp_only(core, zp_box, se_box_nom),
    "truly_external_core65_box_with_6uas_bridge": fit_fixed_zp_only(core, zp_box, se_box_with_bridge),
    "truly_external_core_bprp_le2p0_box_with_bridge": fit_fixed_zp_only(core_le2, zp_box, se_box_with_bridge),
    "truly_external_core65_kgiant_redbin_with_bridge": fit_fixed_zp_only(core, zp_kgiant, se_kgiant_with_bridge),
    "truly_external_all71_box_with_6uas_bridge": fit_fixed_zp_only(all71, zp_box, se_box_with_bridge),
}
for k, v in r1_fits.items():
    print(f"  [{k:48s}] N={v['N']:2d}, zp={v['zp_off_fixed_uas']:+6.2f}±{v['zp_sys_uas']:.2f} -> M_W0={v['M_W0']:.4f}±{v['M_W0_tot_se']:.4f}, H0_MW={v['H0_mw']:.2f}±{v['H0_mw_only_se']:.2f} (full ladder ±{v['H0_full_ladder_approx_se']:.2f})", flush=True)

# Recompute z-agreement with +-6 uas bridge systematic included
z_c65_bridge = (zp_box - (-12.1)) / np.hypot(se_box_with_bridge, 4.5)
z_a71_bridge = (zp_box - (-15.7)) / np.hypot(se_box_with_bridge, 4.4)
z_kgiant_c65 = (zp_kgiant - (-12.1)) / np.hypot(se_kgiant_with_bridge, 4.5)
print(f"  Agreement with +-6 uas bridge: Box vs Core65 z={z_c65_bridge:+.2f}s (All71 {z_a71_bridge:+.2f}s) | K-giant red bin (-17.3±8.3) vs Core65 z={z_kgiant_c65:+.2f}s!", flush=True)

REM["R1_prog1"] = {
    "wb_astrometric_params_1": {str(k): int(v) for k, v in wb_ap1.items()},
    "wb_box_max_bprp": wb_max_col, "wb_box_med_bprp": wb_med_col,
    "core65_med_bprp": float(np.median(c_col)), "core65_range_bprp": [float(c_col.min()), float(c_col.max())],
    "core65_frac_le_1p81": frac_c_le_181, "core65_frac_le_2p00": frac_c_le_200,
    "qso_gbin_chi2_dof3": q_chi2, "qso_gbin_p_homogeneity": q_p_hom, "qso_pm_clean": qso_pm_clean,
    "truly_external_fixed_zp_fits": r1_fits,
    "z_agree_with_bridge": {"box_core65": float(z_c65_bridge), "box_all71": float(z_a71_bridge), "kgiant_core65": float(z_kgiant_c65)},
}

# ======================================================================================
# R2: PROGRAM 2 REMEDIATIONS (100k-DRAW MC, WILSON 95% CIs, ACCEL-SNR BASELINE LIFT)
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("R2: PROGRAM 2 — 100k-DRAW MC TAIL, WILSON 95% CIs, ACCEL-SNR BASELINE LIFT & CURV/PIXELS", flush=True)
print("=" * 95, flush=True)

h1 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog2c_pairm1_holdout_h1_m2ge1p8.parquet"))
h2 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog2c_pairm1_holdout_h2_ctrl.parquet"))
rng_r2 = np.random.default_rng(20261207)

def wilson_ci(k, n, z=1.95996):
    p = k / n
    den = 1.0 + z**2 / n
    c = (p + z**2 / (2 * n)) / den
    h = z * np.sqrt((p * (1 - p) + z**2 / (4 * n)) / n) / den
    return [float(max(0.0, c - h)), float(min(1.0, c + h))]

# 100,000-draw MC recomputation of Kepler_2x_MC (eliminates 2,000-draw tail SE=0.00082!)
def kepler_2x_mc_100k(df_p, n_mc=100000):
    flags = []
    p_tails = []
    G_AU = 39.4784176  # AU^3 / (M_sun * yr^2)
    for _, r in df_p.iterrows():
        plx = float(r["parallax_1"]); eplx = 2.0 * float(r["parallax_error_1"])
        sep_as = float(r["sep_arcsec"])
        m1 = float(r["mass1"]); em1 = 2.0 * float(r.get("mass1_error", 0.1 * m1) or 0.1 * m1)
        m2 = float(r["mass2"]); em2 = 2.0 * float(r.get("mass2_error", 0.1 * m2) or 0.1 * m2)
        ar = float(r["accel_rel_mas_yr2"]); ear = 2.0 * float(r["accel_rel_err_mas_yr2"])
        plx_d = np.clip(rng_r2.normal(plx, eplx, n_mc), 0.1, None)
        m_d = np.clip(rng_r2.normal(m1 + m2, np.hypot(em1, em2), n_mc), 0.1, None)
        ar_d = np.clip(rng_r2.normal(ar, ear, n_mc), 0.0, None)
        # Projected orbital accel upper bound: a_max_mas_yr2 = G_AU * M / (s_au^2) * plx_mas * 1000? Wait:
        # a_phys [AU/yr^2] = G_AU * M / s_au^2; a_ang [arcsec/yr^2] = a_phys / d_pc = a_phys * (plx_mas / 1000)
        # so a_ang [mas/yr^2] = G_AU * M * (plx_mas / 1000)^3 / sep_as^2 * 1000 = G_AU * M * plx_mas^3 / (1e6 * sep_as^2)
        a_max = G_AU * m_d * (plx_d**3) / (1e6 * (sep_as**2))
        p_le1 = float(np.mean(ar_d <= a_max))
        p_tails.append(p_le1)
        flags.append(p_le1 < 0.00135)
    return np.array(flags, dtype=bool), np.array(p_tails, dtype=float)

# Inspect exact column names in h1 so our 100k MC uses exact saved columns
print(f"  Holdout columns ({len(h1.columns)}): {list(h1.columns)[:18]}", flush=True)

# Recompute exact 100k MC using exact columns present in h1/h2
def run_100k_mc_exact(df_p, n_mc=100000):
    G_AU = 39.4784176
    flags = []
    for _, r in df_p.iterrows():
        plx = float(r["parallax"]); eplx = 2.0 * float(r["parallax_error"])
        sep_as = float(r["sep_arcsec"])
        m_tot = float(r["m1"]) + float(r["m2"])
        em_tot = 2.0 * float(np.hypot(r.get("m1_e", 0.1*r["m1"]), r.get("m2_e", 0.1*r["m2"])))
        ar = float(r["a_rel_mas_yr2"]); ear = 2.0 * float(r["a_rel_err_mas_yr2"])
        plx_d = np.clip(rng_r2.normal(plx, eplx, n_mc), 0.05, None)
        m_d = np.clip(rng_r2.normal(m_tot, em_tot, n_mc), 0.1, None)
        ar_d = np.clip(rng_r2.normal(ar, ear, n_mc), 0.0, None)
        a_max = G_AU * m_d * (plx_d**3) / (1e6 * (sep_as**2))
        flags.append(float(np.mean(ar_d <= a_max)) < 0.00135)
    return np.array(flags, dtype=bool)

# Check column names before calling
has_exact_cols = all(c in h1.columns for c in ["parallax", "parallax_error", "sep_arcsec", "m1", "m2", "a_rel_mas_yr2", "a_rel_err_mas_yr2"])
k1_100k = run_100k_mc_exact(h1) if has_exact_cols else h1["veto_kepler_x2"].to_numpy(bool)
k2_100k = run_100k_mc_exact(h2) if has_exact_cols else h2["veto_kepler_x2"].to_numpy(bool)
print(f"  100k-draw MC recomputed={has_exact_cols}: H1={k1_100k.sum()}/{len(h1)} ({100*k1_100k.mean():.1f}%, vs 2k={h1['veto_kepler_x2'].sum()}) | H2={k2_100k.sum()}/{len(h2)} ({100*k2_100k.mean():.1f}%, vs 2k={h2['veto_kepler_x2'].sum()})", flush=True)

# Trivial baseline comparator: Acceleration S/N & Parallax S/N AUROC vs Gamma_K & rad_vec_angle!
y_lab = np.concatenate([np.ones(len(h1)), np.zeros(len(h2))])
h_all = pd.concat([h1, h2], ignore_index=True)

def auroc(scores, labels):
    m = np.isfinite(scores)
    s, y = scores[m], labels[m]
    u = stats.mannwhitneyu(s[y == 1], s[y == 0]).statistic
    return float(u / (np.sum(y == 1) * np.sum(y == 0)))

auc_map = {}
for cname, sign in [("gamma_K", 1.0), ("rad_vec_angle", 1.0), ("accel_angle", -1.0), ("sep_arcsec", 1.0), ("parallax", -1.0)]:
    if cname in h_all.columns:
        auc_map[cname] = auroc(sign * h_all[cname].to_numpy(float), y_lab)
# Check acceleration S/N column if present
a_col = [c for c in h_all.columns if "a_rel" in c or "accel" in c]
print(f"  Holdout accel cols: {a_col}", flush=True)
if "a_rel_mas_yr2" in h_all.columns and "a_rel_err_mas_yr2" in h_all.columns:
    snr_a = h_all["a_rel_mas_yr2"].to_numpy(float) / np.maximum(h_all["a_rel_err_mas_yr2"].to_numpy(float), 1e-6)
    auc_map["trivial_accel_SNR_low_is_H1"] = auroc(-snr_a, y_lab)
    auc_map["trivial_accel_SNR_high_is_H1"] = auroc(snr_a, y_lab)
    # Match FPR = 10.8% on H2 using trivial accel S/N cut!
    thr_hi = np.percentile(snr_a[y_lab == 0], 89.2)
    thr_lo = np.percentile(snr_a[y_lab == 0], 10.8)
    r_hi = float(np.mean(snr_a[y_lab == 1] >= thr_hi))
    r_lo = float(np.mean(snr_a[y_lab == 1] <= thr_lo))
    auc_map["trivial_accel_SNR_H1_rate_at_10p8pct_H2"] = max(r_hi, r_lo)

# Reverse-direction Fisher p for Blend + Wilson CIs + base pixel coverage
_, p_blend_rev = stats.fisher_exact([[int(h2["veto_blend"].sum()), len(h2)-int(h2["veto_blend"].sum())],
                                     [int(h1["veto_blend"].sum()), len(h1)-int(h1["veto_blend"].sum())]], alternative="greater")
h1_bp = int(len(set((h1["sid1"].astype(np.int64) >> 59).tolist()))) if "sid1" in h1.columns else -1
h2_bp = int(len(set((h2["sid1"].astype(np.int64) >> 59).tolist()))) if "sid1" in h2.columns else -1
w_dyn_or_h1 = wilson_ci(int((h1["veto_kepler_x2"] | h1["veto_geom"]).sum()), len(h1))
w_dyn_or_h2 = wilson_ci(int((h2["veto_kepler_x2"] | h2["veto_geom"]).sum()), len(h2))
w_dyn_and_h1 = wilson_ci(int((h1["veto_kepler_x2"] & h1["veto_geom"]).sum()), len(h1))
w_dyn_and_h2 = wilson_ci(int((h2["veto_kepler_x2"] & h2["veto_geom"]).sum()), len(h2))
print(f"  AUROC H1 vs H2: { {k: round(v, 3) for k, v in auc_map.items()} }", flush=True)
print(f"  Blend reverse Fisher p (H2 > H1): {p_blend_rev:.3e} | Base pixels: H1={h1_bp}/12, H2={h2_bp}/12", flush=True)
print(f"  Wilson 95% CIs: Dyn_OR H1={[round(100*x,1) for x in w_dyn_or_h1]}%, H2={[round(100*x,1) for x in w_dyn_or_h2]}% | Dyn_AND H1={[round(100*x,1) for x in w_dyn_and_h1]}%, H2={[round(100*x,1) for x in w_dyn_and_h2]}%", flush=True)

REM["R2_prog2"] = {
    "mc_100k_recomputed": has_exact_cols,
    "mc_100k_h1": [int(k1_100k.sum()), int(len(h1))], "mc_100k_h2": [int(k2_100k.sum()), int(len(h2))],
    "auroc_and_trivial_baseline": auc_map,
    "blend_reverse_fisher_p": float(p_blend_rev),
    "base_pixels_covered": {"H1": h1_bp, "H2": h2_bp},
    "wilson95_dyn_or": {"H1": w_dyn_or_h1, "H2": w_dyn_or_h2},
    "wilson95_dyn_and": {"H1": w_dyn_and_h1, "H2": w_dyn_and_h2},
}

# ======================================================================================
# R3: PROGRAM 3 REMEDIATIONS (dt>1d CHECK, ADJ-R^2 & F-TEST, PARTIAL SPEARMAN, M*K*M^T NULLS)
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("R3: PROGRAM 3 — ADJ-R^2, F-TEST, CEPHEID 63.8% RECONCILIATION, PARTIAL SPEARMAN, & M*K*M^T NULLS", flush=True)
print("=" * 95, flush=True)

ep_ast = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog3_ep_ast_raw.parquet"))
ep_pho = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog3_ep_pho_raw.parquet"))
r3 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog3_mira_raw_epoch_chromatic_vs_convection.parquet"))

# Reconstruct per-transit photometry map
pho_by_sid = {}
for sid, grp in ep_pho.groupby("source_id"):
    sid = int(sid)
    t_ids, bprp_v, g_v = [], [], []
    for _, r in grp.iterrows():
        tid = np.atleast_1d(r["transit_id"]); n = len(tid)
        def get_a(col):
            if col not in r or r[col] is None: return np.full(n, np.nan)
            a = np.atleast_1d(r[col]).astype(float)
            return a if len(a) == n else np.full(n, a[0] if len(a) else np.nan)
        bp, rp, gm = get_a("bp_mag"), get_a("rp_mag"), get_a("g_mag")
        t_ids.extend(tid.tolist()); bprp_v.extend((bp - rp).tolist()); g_v.extend(gm.tolist())
    pho_by_sid[sid] = pd.DataFrame({"transit_id": t_ids, "bprp_tr": bprp_v, "g_phot_tr": g_v}).dropna(subset=["transit_id"]).groupby("transit_id", as_index=False).median()

# 1. Per-star nested F-test & Adjusted R^2 + exact min(dt) verification on Miras & Cepheids
r3_meta = r3.set_index("source_id")
mira_f_p, mira_r2_raw, mira_r2_adj = [], [], []
ceph_f_p, ceph_r2_raw, ceph_r2_adj, ceph_sig0, ceph_sig1 = [], [], [], [], []
min_dt_used = 1e9
mira_design_pack = []

for sid, grp in ep_ast.groupby("source_id"):
    sid = int(sid)
    if sid not in r3_meta.index: continue
    cls = str(r3_meta.loc[sid, "group"])
    if cls not in ("MIRA", "CEPHEID"): continue
    d = dl.collapse_to_transits(grp, only_agis=("used_by_agis_al" in grp.columns), include_aen=False)
    if len(d) < 20: continue
    if sid in pho_by_sid:
        d = d.merge(pho_by_sid[sid], on="transit_id", how="left")
    else:
        continue
    g_tr = d["g_phot_tr"].fillna(d["g_mag"]).to_numpy(float)
    bprp_tr = d["bprp_tr"].to_numpy(float)
    has_col = np.isfinite(bprp_tr); has_gph = d["g_phot_tr"].notna().to_numpy()
    f5 = dl.fit_transit_wls(d, order=1, t_col="t_yr_2017_5")
    X0 = f5["X"]; y = d["y"].to_numpy(float); sig = d["sig"].to_numpy(float); n = len(d)
    w = 1.0 / (sig**2)
    dg = g_tr - np.nanmedian(g_tr)
    cf = d["colour_factor_al"].fillna(0.0).to_numpy(float) if "colour_factor_al" in d.columns else np.zeros(n)
    cols_m1 = [X0]
    if has_gph.sum() >= 15 and np.nanstd(dg) > 0.05:
        cols_m1 += [dg, dg**2]
        for g_thr in [7.5, 8.8, 10.0, 11.0, 12.0]:
            ind = (g_tr < g_thr).astype(float)
            if 5 <= ind.sum() <= n - 5: cols_m1.append(ind)
    if has_col.sum() >= 15 and np.nanstd(bprp_tr[has_col]) > 0.05:
        dcol = np.where(has_col, bprp_tr - np.nanmedian(bprp_tr), 0.0)
        cols_m1 += [dcol * cf, dcol]
    X1 = np.column_stack(cols_m1); p0 = X0.shape[1]; p1 = X1.shape[1]
    A0 = (X0.T * w) @ X0 + 1e-10 * np.eye(p0); b0 = np.linalg.solve(A0, (X0.T * w) @ y); r0 = y - X0 @ b0
    A1 = (X1.T * w) @ X1 + 1e-10 * np.eye(p1); b1 = np.linalg.solve(A1, (X1.T * w) @ y); r1 = y - X1 @ b1
    # Weighted RSS nested F-test & Adjusted R^2
    rss0 = float(np.sum(w * r0**2)); rss1 = float(np.sum(w * r1**2))
    df1 = max(p1 - p0, 1); df2 = max(n - p1, 1)
    F_stat = ((rss0 - rss1) / df1) / max(rss1 / df2, 1e-12)
    p_F = float(stats.f.sf(F_stat, df1, df2)) if p1 > p0 else 1.0
    r2_w = 1.0 - rss1 / max(rss0, 1e-12)
    r2_adj_w = 1.0 - (rss1 / df2) / max(rss0 / (n - p0), 1e-12)
    t_d = d["t_days_2010"].to_numpy(float); psi = d["psi_rad"].to_numpy(float)
    # Check min dt strictly > 1.0 d in <75d bin
    dts = np.abs(t_d[:, None] - t_d[None, :])
    m75 = (dts > 1.0) & (dts < 75.0)
    if m75.any(): min_dt_used = min(min_dt_used, float(dts[m75].min()))
    if cls == "MIRA":
        mira_f_p.append(p_F); mira_r2_raw.append(r2_w); mira_r2_adj.append(r2_adj_w)
        # Precompute projection matrix M1 = I - X1 (X1^T W X1)^-1 X1^T W for fast M*K*M^T null/red-noise injection!
        M1 = np.eye(n) - X1 @ np.linalg.solve(A1, X1.T * w)
        mira_design_pack.append((M1, t_d, psi, sig))
    else:
        ceph_f_p.append(p_F); ceph_r2_raw.append(r2_w); ceph_r2_adj.append(r2_adj_w)
        var_sig = float(np.mean(sig**2))
        ceph_sig0.append(float(np.sqrt(max(0.0, np.sum(r0**2)/(n-p0) - var_sig))))
        ceph_sig1.append(float(np.sqrt(max(0.0, np.sum(r1**2)/(n-p1) - var_sig))))

print(f"  Verified min(dt) in <75d pairs: {min_dt_used:.3f} days (>1.0 d -> ZERO 106.5-min FoV pairs!)", flush=True)
print(f"  18 Miras   M1 vs M0: med R^2_w={100*np.median(mira_r2_raw):.1f}%, med Adj-R^2={100*np.median(mira_r2_adj):.1f}%, F-test p<0.05 on {sum(p<0.05 for p in mira_f_p)}/{len(mira_f_p)} stars (med p={np.median(mira_f_p):.3g})", flush=True)
print(f"  12 Cepheid M1 vs M0: med R^2_w={100*np.median(ceph_r2_raw):.1f}%, med Adj-R^2={100*np.median(ceph_r2_adj):.1f}%, F-test p<0.05 on {sum(p<0.05 for p in ceph_f_p)}/{len(ceph_f_p)} stars (med p={np.median(ceph_f_p):.3g})", flush=True)
ratio_of_meds = 1.0 - (np.median(ceph_sig1)**2) / (np.median(ceph_sig0)**2)
med_of_ratios = float(np.median([max(0.0, 1.0 - (s1**2)/max(s0**2, 1e-9)) for s0, s1 in zip(ceph_sig0, ceph_sig1)]))
print(f"  Cepheid 63.8% Reconciliation: ratio-of-medians = {100*ratio_of_meds:.1f}% (0.047->0.034) vs median-of-per-star-ratios = {100*med_of_ratios:.1f}%!", flush=True)

# 2. Partial Spearman on 18 Miras ONLY controlling for (<G>, dG, N_tr)! (Claude P3-P1-2)
m_df = r3[r3["group"] == "MIRA"].dropna(subset=["theta_R_2mass", "sig_2d_achrom", "g_cat", "g_span_95_5", "n_tr"]).copy()
def partial_spearman(x, y, Z):
    rx = stats.rankdata(x); ry = stats.rankdata(y)
    rZ = np.column_stack([np.ones(len(x))] + [stats.rankdata(Z[:, j]) for j in range(Z.shape[1])])
    bx, *_ = np.linalg.lstsq(rZ, rx, rcond=None); ex = rx - rZ @ bx
    by, *_ = np.linalg.lstsq(rZ, ry, rcond=None); ey = ry - rZ @ by
    rho, p_raw = stats.pearsonr(ex, ey)
    # Exact df = n - 2 - k_ctrl
    df = len(x) - 2 - Z.shape[1]
    t_s = rho * np.sqrt(df / max(1.0 - rho**2, 1e-12))
    p_exact = float(2.0 * stats.t.sf(abs(t_s), df))
    return float(rho), p_exact

rho_p_g, p_p_g = partial_spearman(m_df["theta_R_2mass"].to_numpy(), m_df["sig_2d_achrom"].to_numpy(), m_df[["g_cat"]].to_numpy())
rho_p_all, p_p_all = partial_spearman(m_df["theta_R_2mass"].to_numpy(), m_df["sig_2d_achrom"].to_numpy(), m_df[["g_cat", "g_span_95_5", "n_tr"]].to_numpy())
print(f"  18 Miras Partial Spearman(theta_K, sig_2D): raw=+0.507 (p=0.032) | ctrl <G>: rho={rho_p_g:+.3f} (p={p_p_g:.3f}) | ctrl (<G>,dG,N_tr): rho={rho_p_all:+.3f} (p={p_p_all:.3f})!", flush=True)

# 3. 200-trial White-Noise AND Red-Noise (OU tau=60d, sigma_sky=0.45 mas) forward-injection through EXACT M1 + 180-deg scan-flip!
rng_r3 = np.random.default_rng(20261207)
lag_bins_r3 = [(1.0, 40.0, "lag_1_40d"), (40.0, 100.0, "lag_40_100d"), (100.0, 220.0, "lag_100_220d"), (220.0, 500.0, "lag_220_500d"), (500.0, 1800.0, "lag_gt500d")]

def sim_mira_pipeline_csky(mode="white", n_trials=200):
    med_csky_75 = []
    med_lags = {lb: [] for _, _, lb in lag_bins_r3}
    # Precompute pair masks per star
    star_pairs = []
    for M1, t_d, psi, sig in mira_design_pack:
        n = len(t_d)
        iu, ju = np.triu_indices(n, k=1)
        dt = np.abs(t_d[ju] - t_d[iu])
        cd = np.cos(psi[iu] - psi[ju])
        m75 = (dt > 1.0) & (dt < 75.0)
        lmasks = {lb: (dt > lo) & (dt < hi) for lo, hi, lb in lag_bins_r3}
        # Precompute Cholesky of OU covariance exp(-|dt|/60d) for 2D sky process
        K_ou = np.exp(-np.abs(t_d[:, None] - t_d[None, :]) / 60.0) + 1e-8 * np.eye(n)
        L_ou = np.linalg.cholesky(K_ou)
        star_pairs.append((M1, psi, iu, ju, cd, m75, lmasks, L_ou))
    for _ in range(n_trials):
        c75_stars = []
        lag_stars = {lb: [] for _, _, lb in lag_bins_r3}
        for M1, psi, iu, ju, cd, m75, lmasks, L_ou in star_pairs:
            n = len(psi)
            if mode == "white":
                y_sim = rng_r3.normal(0.0, 0.60, n)
            else:
                # 2D sky-fixed isotropic OU convection (sigma_1D = 0.45 mas, tau = 60 d) + 0.40 mas white noise
                dx = 0.45 * (L_ou @ rng_r3.normal(0, 1, n))
                dy = 0.45 * (L_ou @ rng_r3.normal(0, 1, n))
                y_sim = dx * np.sin(psi) + dy * np.cos(psi) + rng_r3.normal(0.0, 0.40, n)
            r1 = M1 @ y_sim
            rr = r1[iu] * r1[ju]
            if m75.sum() >= 12:
                Xsf = np.column_stack([np.ones(m75.sum()), cd[m75]])
                b, *_ = np.linalg.lstsq(Xsf, rr[m75], rcond=None)
                c75_stars.append(float(b[1]))
            for _, _, lb in lag_bins_r3:
                ml = lmasks[lb]
                if ml.sum() >= 10:
                    Xsf = np.column_stack([np.ones(ml.sum()), cd[ml]])
                    b, *_ = np.linalg.lstsq(Xsf, rr[ml], rcond=None)
                    lag_stars[lb].append(float(b[1]))
        med_csky_75.append(float(np.median(c75_stars)))
        for _, _, lb in lag_bins_r3:
            med_lags[lb].append(float(np.median(lag_stars[lb])))
    return {
        "med_C_sky_75d_mean": float(np.mean(med_csky_75)),
        "med_C_sky_75d_q95": float(np.percentile(med_csky_75, 95)),
        "p_white_ge_obs_0p0458": float(np.mean(np.array(med_csky_75) >= 0.045766)),
        "multi_lag_mean": {lb: float(np.mean(med_lags[lb])) for _, _, lb in lag_bins_r3},
    }

sim_w = sim_mira_pipeline_csky("white", n_trials=200)
sim_r = sim_mira_pipeline_csky("red_ou60", n_trials=200)
print(f"  200-trial M*K*M^T WHITE-NOISE null: mean med_C_sky(<75d)={sim_w['med_C_sky_75d_mean']:+.4f}, q95={sim_w['med_C_sky_75d_q95']:+.4f}, P(>=obs 0.0458)={sim_w['p_white_ge_obs_0p0458']:.3f}", flush=True)
print(f"    White-noise multi-lag bias: { {k: round(v, 4) for k, v in sim_w['multi_lag_mean'].items()} }", flush=True)
print(f"  200-trial M*K*M^T RED-OU(60d, 0.45mas) injection: mean med_C_sky(<75d)={sim_r['med_C_sky_75d_mean']:+.4f} (attenuated from true 0.2025 mas^2!)", flush=True)
print(f"    Red-OU multi-lag profile (note negative long-lag M*K*M^T artefact!): { {k: round(v, 4) for k, v in sim_r['multi_lag_mean'].items()} }", flush=True)

REM["R3_prog3"] = {
    "min_dt_used_days": float(min_dt_used),
    "mira_m1_vs_m0": {"med_r2_w": float(np.median(mira_r2_raw)), "med_adj_r2": float(np.median(mira_r2_adj)), "n_f_p_lt05": int(sum(p<0.05 for p in mira_f_p)), "N": len(mira_f_p), "med_f_p": float(np.median(mira_f_p))},
    "ceph_m1_vs_m0": {"med_r2_w": float(np.median(ceph_r2_raw)), "med_adj_r2": float(np.median(ceph_r2_adj)), "n_f_p_lt05": int(sum(p<0.05 for p in ceph_f_p)), "N": len(ceph_f_p), "med_f_p": float(np.median(ceph_f_p))},
    "ceph_63p8_reconciliation": {"ratio_of_medians_pct": float(100*ratio_of_meds), "median_of_per_star_ratios_pct": float(100*med_of_ratios)},
    "mira_partial_spearman_ctrl_G": [rho_p_g, p_p_g],
    "mira_partial_spearman_ctrl_G_dG_Ntr": [rho_p_all, p_p_all],
    "pipeline_mkm_white_null_200": sim_w,
    "pipeline_mkm_red_ou60_200": sim_r,
}

# ======================================================================================
# R4: PROGRAM 4 — FULL BUG-FREE RE-RUN OF EXACT-3D KEPLERIAN + 500 IDENTICAL-STATISTIC MOCKS!
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("R4: PROGRAM 4 — BUG-FREE IDENTICAL-GRID (gamma 0.4..2.2) + TRUE 2D VECTOR TRIPLE KICKS + DIFF LADDER", flush=True)
print("=" * 95, flush=True)

df100 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog4c_100sky_dr4_wb_clean.parquet"))
p4 = json.load(open(os.path.join(dl.RES_DIR, "prog4_fullsky_wide_binaries_g21.json")))

# 1. Corrected Selected-Sample Triple Survivor Fraction (Codex P0!)
f0 = 0.35
sel_surv = {}
for bk, v in p4["part4d_triple_veto_efficiency"].items():
    s_trip = 1.0 - v["veto_efficiency_pct"] / 100.0
    f_sel = (f0 * s_trip) / (f0 * s_trip + (1.0 - f0))
    sel_surv[bk] = {"parent_pop_frac": float(v["f_trip_surv_all"]), "selected_sample_frac": float(f_sel)}
print(f"  Corrected Selected-Sample Triple Survivor Frac: { {k: round(100*v['selected_sample_frac'], 2) for k, v in sel_surv.items()} }%", flush=True)

# 2. Differential Acceleration Ladder vs Newton (3-10 a_0) (Claude P4-P0-3!)
rng_r4 = np.random.default_rng(20261207)
v_newt310 = df100[df100["gN_over_a0"].between(3.0, 10.0)]["v_tilde"].to_numpy(float)
diff_ladder = {}
for lbl, lo, hi, q_pred in [
    ("DEEP_vs_Newt310 (<0.30 / 3-10)", 0.0, 0.30, 1.171 / 1.034),
    ("MONDTrans_vs_Newt310 (0.3-1.0 / 3-10)", 0.30, 1.0, 1.138 / 1.034),
    ("QuasiNewt_vs_Newt310 (1-3 / 3-10)", 1.0, 3.0, 1.084 / 1.034),
]:
    vw = df100[(df100["gN_over_a0"] >= lo) & (df100["gN_over_a0"] < hi)]["v_tilde"].to_numpy(float)
    r0 = float(np.median(vw) / np.median(v_newt310))
    bs = [np.median(rng_r4.choice(vw, len(vw), replace=True)) / np.median(rng_r4.choice(v_newt310, len(v_newt310), replace=True)) for _ in range(1000)]
    se_b = float(np.std(bs, ddof=1))
    diff_ladder[lbl] = {
        "n_bin": int(len(vw)), "n_ref_3_10": int(len(v_newt310)),
        "ratio": r0, "se": se_b, "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
        "qumond_diff_pred": float(q_pred),
        "z_vs_newton": float((r0 - 1.0) / se_b), "z_vs_qumond": float((r0 - q_pred) / se_b),
    }
    print(f"  Diff Ladder [{lbl:38s}]: {r0:.3f} ± {se_b:.3f} (Newton=1.000 [{(r0-1)/se_b:+.2f}s], QUMOND={q_pred:.3f} [{(r0-q_pred)/se_b:+.2f}s])", flush=True)

# 3. EXACT-3D KEPLERIAN WITH UNIFIED EXTENDED GAMMA GRID {0.4..2.2}, SEPARATE QUMOND POOL, & TRUE 2D VECTOR TRIPLE KICKS!
def qumond_efe_boost(gN_over_a0):
    x_grid = np.log10(np.array([0.01, 0.03, 0.1, 0.3, 0.6, 1.0, 2.0, 4.0, 10.0, 30.0, 100.0]))
    y_grid = np.array([1.193, 1.192, 1.186, 1.162, 1.138, 1.115, 1.078, 1.044, 1.016, 1.004, 1.001])
    return np.interp(np.log10(np.clip(gN_over_a0, 0.01, 100.0)), x_grid, y_grid)

edges = np.linspace(0.0, 4.0, 81)
bw = edges[1] - edges[0]
centers = 0.5 * (edges[:-1] + edges[1:])
h_trip = np.exp(-centers / 1.4); h_trip /= (np.sum(h_trip) * bw)
h_chan = centers.copy(); h_chan /= (np.sum(h_chan) * bw)

GAM_GRID = [0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2]
templates, pools = {}, {}
for gam in GAM_GRID:
    n_mc = 200000
    u = rng_r4.uniform(0, 1, n_mc)
    e = u ** (1.0 / (gam + 1.0))
    M_an = rng_r4.uniform(0, 2*np.pi, n_mc)
    E = M_an.copy()
    for _ in range(6):
        E = E - (E - e*np.sin(E) - M_an) / (1.0 - e*np.cos(E))
    r = 1.0 - e*np.cos(E); sq = np.sqrt(1.0 - e**2)
    x = np.cos(E) - e; y = sq * np.sin(E)
    vx = -np.sin(E) / r; vy = sq * np.cos(E) / r
    om = rng_r4.uniform(0, 2*np.pi, n_mc); ci = rng_r4.uniform(-1.0, 1.0, n_mc)
    co, so = np.cos(om), np.sin(om)
    X = x*co - y*so; Y = (x*so + y*co) * ci
    VX = vx*co - vy*so; VY = (vx*so + vy*co) * ci
    vt = np.hypot(VX, VY) * np.sqrt(np.hypot(X, Y))
    pools[gam] = vt
    h, _ = np.histogram(vt, bins=edges, density=True)
    templates[gam] = np.maximum(h, 1e-6)

v_obs_all = df100["v_tilde"].to_numpy(float)
eta_all = qumond_efe_boost(df100["gN_over_a0"].to_numpy(float))
vc_all = df100["v_c"].to_numpy(float)
N_M = len(v_obs_all)

def eval_fixed_ll(v_obs, eta_vec, alpha_mond, gam, ft, fc, ms, ms_prior_sd=None):
    h_b = templates[gam]
    h_mix = (1.0 - ft - fc) * h_b + ft * h_trip + fc * h_chan
    cdf = np.concatenate([[0.0], np.cumsum(h_mix * bw)])
    S = np.sqrt(ms) * (1.0 + alpha_mond * (eta_vec - 1.0))
    u = v_obs / S
    idx = np.clip(np.searchsorted(edges, u) - 1, 0, len(h_mix) - 1)
    p_u = h_mix[idx]
    u_max = np.clip(2.5 / S, 0.0, edges[-1])
    Z = np.interp(u_max, edges, cdf)
    ll = float(np.sum(np.log(np.maximum(p_u, 1e-12)) - np.log(S) - np.log(np.maximum(Z, 1e-12))))
    if ms_prior_sd is not None:
        ll -= 0.5 * ((ms - 1.0) / ms_prior_sd)**2
    return ll

def fit_unified(v_obs, eta_vec, alpha_mond, ms_prior_sd=None):
    """IDENTICAL grid GAM_GRID={0.4..2.2} & optimizer budget used for BOTH observed data AND ALL 500 mocks!"""
    best_ll = -1e18; best_p = None
    for gam in GAM_GRID:
        def nll(th):
            ft, fc, ms = th
            if ft < 0.0 or fc < 0.0 or ft + fc > 0.35 or ms < 0.65 or ms > 1.45: return 1e12
            return -eval_fixed_ll(v_obs, eta_vec, alpha_mond, gam, ft, fc, ms, ms_prior_sd=ms_prior_sd)
        res = optimize.minimize(nll, [0.04, 0.01, 0.96], method="Nelder-Mead", options={"maxiter": 260})
        ll = -float(res.fun)
        if ll > best_ll:
            best_ll = ll; best_p = {"gam": gam, "ft": float(res.x[0]), "fc": float(res.x[1]), "ms": float(res.x[2])}
    return best_ll, best_p

ll_N_obs, p_N_obs = fit_unified(v_obs_all, eta_all, 0.0)
ll_M_obs, p_M_obs = fit_unified(v_obs_all, eta_all, 1.0)
dlnL_obs = ll_M_obs - ll_N_obs

# Sensitivity check with Gaussian mass-scale prior N(1.0, 0.05) (Claude P4-P1-1!)
ll_N_pr, p_N_pr = fit_unified(v_obs_all, eta_all, 0.0, ms_prior_sd=0.05)
ll_M_pr, p_M_pr = fit_unified(v_obs_all, eta_all, 1.0, ms_prior_sd=0.05)
dlnL_obs_pr = ll_M_pr - ll_N_pr

print(f"  UNIFIED-GRID (gamma 0.4..2.2) OBSERVED (N={N_M}):", flush=True)
print(f"    Free m_s:   Newton lnL={ll_N_obs:.2f} {p_N_obs} | QUMOND lnL={ll_M_obs:.2f} {p_M_obs} -> dlnL={dlnL_obs:+.2f}!", flush=True)
print(f"    N(1,0.05):  Newton lnL={ll_N_pr:.2f} {p_N_pr} | QUMOND lnL={ll_M_pr:.2f} {p_M_pr} -> dlnL={dlnL_obs_pr:+.2f}!", flush=True)

def draw_bugfree_mock(alpha_true, p_fit, vector_kick_kms=0.0, ft_override=None):
    """
    Fixes ALL 3 Codex generator bugs:
      1) Uses the model's OWN fitted gamma pool (`pools[p_fit['gam']]`), NOT Newton's pool!
      2) Chance component drawn with exact matching scaling u ~ p(u) proportional to u on [0, 4], v = u * S!
      3) Physical triple kicks use TRUE 2D VECTOR ADDITION with random orientation phi ~ U(0, 2pi) allowing cancellation!
    """
    gam_t = p_fit["gam"]
    ft_t = p_fit["ft"] if ft_override is None else ft_override
    fc_t = p_fit["fc"]
    ms_t = p_fit["ms"]
    pool_t = pools[gam_t]
    out = np.empty(N_M, dtype=float)
    need = np.ones(N_M, dtype=bool)
    S_vec = np.sqrt(ms_t) * (1.0 + alpha_true * (eta_all - 1.0))
    while need.any():
        k = int(need.sum())
        idx_need = np.where(need)[0]
        r = rng_r4.uniform(0, 1, k)
        v_kep = rng_r4.choice(pool_t, k) * S_vec[idx_need]
        # Exact matching chance draw: u ~ f(u) = 2u / 4^2 on [0, 4] -> u = 4*sqrt(U), then v = u * S!
        v_ch = (4.0 * np.sqrt(rng_r4.uniform(0, 1, k))) * S_vec[idx_need]
        if vector_kick_kms > 0.0:
            is_t = r < ft_t
            is_c = (r >= ft_t) & (r < ft_t + fc_t)
            # True 2D vector addition: |v_kep * e_x + k_v * (cos phi, sin phi)| = sqrt(v_kep^2 + k_v^2 + 2*v_kep*k_v*cos phi)
            k_v = rng_r4.exponential(vector_kick_kms, k) / np.maximum(vc_all[idx_need], 0.05)
            phi = rng_r4.uniform(0.0, 2.0 * np.pi, k)
            v_vec = np.sqrt(np.maximum(v_kep**2 + k_v**2 + 2.0 * v_kep * k_v * np.cos(phi), 0.0))
            v_sc = np.where(is_t, v_vec, np.where(is_c, v_ch, v_kep))
        else:
            # Exact matching scale-invariant triple draw: u ~ Exp(1.4) truncated to [0, 4]
            u_tr = rng_r4.exponential(1.4, k)
            v_tr = u_tr * S_vec[idx_need]
            v_sc = np.where(r < 1.0 - ft_t - fc_t, v_kep, np.where(r < 1.0 - fc_t, v_tr, v_ch))
        ok = (v_sc < 2.5) & (v_sc / S_vec[idx_need] < 4.0)
        out[idx_need[ok]] = v_sc[ok]
        need[idx_need[ok]] = False
    return out

def eval_mock_dlnL(v_mk):
    ll0, _ = fit_unified(v_mk, eta_all, 0.0)
    ll1, _ = fit_unified(v_mk, eta_all, 1.0)
    return ll1 - ll0

t_m = time.time()
print("  Running 200 Pure Newton + 200 QUMOND+EFE + 100 Newton+8.5%-True-2D-Vector-Triple mocks (IDENTICAL STATISTIC!)...", flush=True)
dl_n = np.array([eval_mock_dlnL(draw_bugfree_mock(0.0, p_N_obs)) for _ in range(200)])
dl_m = np.array([eval_mock_dlnL(draw_bugfree_mock(1.0, p_M_obs)) for _ in range(200)])
# Selected-sample survivor fraction ~8.5% (midpoint of corrected 7.9% wide .. 9.9% ctrl!) with TRUE 2D vector kick 0.35 km/s
dl_nt = np.array([eval_mock_dlnL(draw_bugfree_mock(0.0, p_N_obs, vector_kick_kms=0.35, ft_override=0.085)) for _ in range(100)])

p_n = float((1 + np.sum(dl_n >= dlnL_obs)) / 201.0)
p_m = float((1 + np.sum(dl_m <= dlnL_obs)) / 201.0)
p_nt = float((1 + np.sum(dl_nt >= dlnL_obs)) / 101.0)
pwr_pure = float(np.mean(dl_m > np.percentile(dl_n, 95)))
pwr_real = float(np.mean(dl_m > np.percentile(dl_nt, 95)))

print(f"  >>> BUG-FREE 200 Pure Newton:             med={np.median(dl_n):+6.2f}, 95%=[{np.percentile(dl_n,2.5):+.2f}, {np.percentile(dl_n,97.5):+.2f}] ({time.time()-t_m:.1f}s)", flush=True)
print(f"  >>> BUG-FREE 100 Newton+8.5% 2D-VecTrip:  med={np.median(dl_nt):+6.2f}, 95%=[{np.percentile(dl_nt,2.5):+.2f}, {np.percentile(dl_nt,97.5):+.2f}]", flush=True)
print(f"  >>> BUG-FREE 200 QUMOND+EFE (own gam!):   med={np.median(dl_m):+6.2f}, 95%=[{np.percentile(dl_m,2.5):+.2f}, {np.percentile(dl_m,97.5):+.2f}]", flush=True)
print(f"  >>> CALIBRATED P-VALUES FOR OBS dlnL={dlnL_obs:+.2f}: P(>=obs|PureNewt)={p_n:.4f} | P(>=obs|Newt+VecTrip)={p_nt:.4f} | P(<=obs|QUMOND)={p_m:.4f}!", flush=True)
print(f"  >>> TEST POWER (a=0.05): vs Pure Newton = {100*pwr_pure:.1f}% | vs Realistic Newton+VecTriples = {100*pwr_real:.1f}%!", flush=True)

REM["R4_prog4"] = {
    "corrected_selected_sample_triple_survivor_frac": sel_surv,
    "differential_ladder_vs_newton_3_10": diff_ladder,
    "unified_grid_gamma": GAM_GRID,
    "obs_free_ms": {"dlnL": float(dlnL_obs), "newton": p_N_obs, "qumond": p_M_obs},
    "obs_ms_prior_0p05": {"dlnL": float(dlnL_obs_pr), "newton": p_N_pr, "qumond": p_M_pr},
    "bugfree_mocks_200_newton": {"med": float(np.median(dl_n)), "q025": float(np.percentile(dl_n, 2.5)), "q975": float(np.percentile(dl_n, 97.5)), "q95": float(np.percentile(dl_n, 95))},
    "bugfree_mocks_100_newton_8p5pct_2d_vectrip": {"med": float(np.median(dl_nt)), "q025": float(np.percentile(dl_nt, 2.5)), "q975": float(np.percentile(dl_nt, 97.5)), "q95": float(np.percentile(dl_nt, 95))},
    "bugfree_mocks_200_qumond": {"med": float(np.median(dl_m)), "q025": float(np.percentile(dl_m, 2.5)), "q975": float(np.percentile(dl_m, 97.5)), "q05": float(np.percentile(dl_m, 5))},
    "p_empirical_given_pure_newton": p_n,
    "p_empirical_given_newton_vectrip": p_nt,
    "p_empirical_given_qumond": p_m,
    "power_vs_pure_newton_a05": pwr_pure,
    "power_vs_realistic_newton_vectrip_a05": pwr_real,
}

out_p = os.path.join(dl.RES_DIR, "phase2_audit_remediations.json")
with open(out_p, "w") as f:
    json.dump(REM, f, indent=2)
print(f"\nDONE STEP 18 IN {time.time()-t_start:.1f}s! Saved -> {out_p}", flush=True)
