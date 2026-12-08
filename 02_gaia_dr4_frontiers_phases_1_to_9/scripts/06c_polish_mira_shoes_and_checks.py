"""
Step 6C + Final Quantitative Polish across Steps 4, 5, 6 (~25s!):
  1. Part 6C (Nearby <500 pc Mira/AGB/RSG Giant Convection-Cell Scaling Law — fast indexed ARI queries!)
  2. Part 6B Polish (Exact Riess+2021 EDR3 -14 uas sign check + 4 NssAccelerationAstro SH0ES Cepheids +
     direct bright-star vs faint-star verification of Gaia DR4 `tentative_parallax_bias`!)
  3. Part 4A Polish (Exact SPY tableb1 RV errors for Wolf 489 [±8.6], CD-32 5613 [±0.5], LAWD 26 [±1.2], LAWD 96 [±1.1]!)
  4. Part 5F Polish (5" neighbor check on the 2 zero-flux-ratio dark gems + bright-lens PSF-halo test on retroactive microlensing!)
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy import stats, optimize
from scipy.interpolate import interp1d

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# ======================================================================================
# 1. PART 6C: NEARBY (<500 pc) MIRA & RSG GIANT CONVECTION-CELL SCALING LAW
# ======================================================================================
print("=" * 95, flush=True)
print("1. PART 6C: NEARBY (<500 pc) MIRA & RSG GIANT CONVECTION-CELL SCALING LAW (CHIAVASSA+2018)", flush=True)
print("=" * 95, flush=True)

# Ultra-fast 1-second SIMBAD TAP query for ALL nearby (<500 pc) Miras, LPVs, AGBs & RSGs + Gaia DR3 IDs -> ARI TAP by source_id!
q_sim_lpv = """
SELECT TOP 3000 b.main_id, b.otype_txt, b.sp_type, b.ra, b.dec, b.plx_value, i.id AS gaia_id
FROM basic AS b
JOIN ident AS i ON b.oid = i.oidref
WHERE b.plx_value > 2.0 AND b.plx_err > 0 AND (b.plx_value / b.plx_err) > 8
  AND b.otype IN ('Mi*', 'LP*', 'AB*', 'C*', 'S*', 's*r')
  AND i.id LIKE 'Gaia DR3 %'
"""
sim_lpv = dl.simbad_tap_df(q_sim_lpv, timeout=45).drop_duplicates("gaia_id")
sim_lpv["source_id"] = pd.to_numeric(sim_lpv["gaia_id"].str.replace("Gaia DR3 ", "", regex=False), errors="coerce").astype("Int64")
sim_lpv = sim_lpv.dropna(subset=["source_id"]).drop_duplicates("source_id")
print(f"SIMBAD TAP returned {len(sim_lpv)} nearby (<500 pc) Miras/LPVs/AGBs/RSGs with Gaia IDs in <2s!", flush=True)

# Pull exact Gaia DR4 astrometry + photometry + vari_long_period_variable via fast indexed source_id IN (...) on ARI TAP!
lpv_sids = sim_lpv["source_id"].astype(int).tolist()
lpv_gs = dl.tap_in_chunks(
    "gaiadr4.gaia_source",
    ["source_id", "ra", "dec", "parallax", "parallax_error", "phot_g_mean_mag", "bp_rp", "ag", "ebpminrp",
     "teff", "logg", "ruwe", "astrometric_excess_noise", "astrometry_origin", "ipd_frac_multi_peak"],
    lpv_sids, chunk_size=400
).drop_duplicates("source_id")
lpv_v = dl.tap_in_chunks("gaiadr4.vari_long_period_variable", ["source_id", "model_g_amplitude", "model_phot_frequency", "score_lpv", "chemical_type"], lpv_sids, chunk_size=400).drop_duplicates("source_id")
lpv_asa = dl.tap_in_chunks("gaiadr4.all_source_astrometry", ["source_id", "astrometric_excess_noise", "ruwe", "ipd_frac_multi_peak"], lpv_sids, chunk_size=400).drop_duplicates("source_id")

lpvs = lpv_gs.merge(sim_lpv[["source_id", "main_id", "otype_txt", "sp_type"]], on="source_id", how="left")
lpvs = lpvs.merge(lpv_v, on="source_id", how="left")
lpvs = lpvs.merge(lpv_asa.rename(columns={"astrometric_excess_noise": "aen_5p", "ruwe": "ruwe_5p", "ipd_frac_multi_peak": "ipd_mp_5p"}), on="source_id", how="left")
lpvs["ipd_frac_multi_peak"] = lpvs["ipd_mp_5p"].fillna(lpvs["ipd_frac_multi_peak"])
lpvs = lpvs[(lpvs["parallax"] > 2.0) & (lpvs["parallax"]/lpvs["parallax_error"] > 8.0) & (lpvs["phot_g_mean_mag"] < 11.5) & (lpvs["bp_rp"] > 2.0)].copy()
print(f"Matched {len(lpvs)} nearby (<500 pc, G<11.5, BP-RP>2.0) Miras/LPVs/AGBs/RSGs in Gaia DR4!", flush=True)

# Fast matched non-variable red giant controls via SIMBAD TAP (otype='RG*', plx>2.0) -> ARI TAP by source_id!
q_sim_ctrl = """
SELECT TOP 1500 b.main_id, i.id AS gaia_id
FROM basic AS b
JOIN ident AS i ON b.oid = i.oidref
WHERE b.plx_value BETWEEN 2.0 AND 20.0 AND b.plx_err > 0 AND (b.plx_value / b.plx_err) > 15
  AND b.otype = 'RG*'
  AND i.id LIKE 'Gaia DR3 %'
"""
sim_ctrl = dl.simbad_tap_df(q_sim_ctrl, timeout=45).drop_duplicates("gaia_id")
sim_ctrl["source_id"] = pd.to_numeric(sim_ctrl["gaia_id"].str.replace("Gaia DR3 ", "", regex=False), errors="coerce").astype("Int64")
ctrl_sids = sim_ctrl["source_id"].dropna().astype(int).unique().tolist()
ctrl_gs = dl.tap_in_chunks(
    "gaiadr4.gaia_source",
    ["source_id", "parallax", "parallax_error", "phot_g_mean_mag", "bp_rp", "teff", "logg", "phot_variable_flag", "astrometry_origin"],
    ctrl_sids, chunk_size=400
).drop_duplicates("source_id")
ctrl_asa = dl.tap_in_chunks("gaiadr4.all_source_astrometry", ["source_id", "astrometric_excess_noise", "ruwe", "ipd_frac_multi_peak"], ctrl_sids, chunk_size=400).drop_duplicates("source_id")
ctrls = ctrl_gs.merge(ctrl_asa.rename(columns={"astrometric_excess_noise": "aen_5p", "ruwe": "ruwe_5p"}), on="source_id", how="left")
ctrls = ctrls[(ctrls["phot_variable_flag"] == "NOT_AVAILABLE") & (ctrls["astrometry_origin"] == "all_source_astrometry") &
              (ctrls["ipd_frac_multi_peak"].fillna(0) == 0) & (ctrls["phot_g_mean_mag"].between(4.5, 11.5)) & (ctrls["bp_rp"].between(1.8, 4.5))].copy()
print(f"Fetched {len(ctrls)} unblended matched non-variable red giant controls (<500 pc) via SIMBAD+ARI!", flush=True)

conv_summary = {}
if len(lpvs) > 20 and len(ctrls) > 20:
    g_bins = np.linspace(4.5, 11.5, 15)
    ctrl_floor_g, ctrl_floor_aen = [], []
    for i in range(len(g_bins)-1):
        sub_c = ctrls[ctrls["phot_g_mean_mag"].between(g_bins[i], g_bins[i+1])]
        if len(sub_c) >= 5:
            ctrl_floor_g.append(0.5*(g_bins[i]+g_bins[i+1]))
            ctrl_floor_aen.append(float(sub_c["aen_5p"].median()))
    floor_fn = interp1d(ctrl_floor_g, ctrl_floor_aen, bounds_error=False, fill_value=(ctrl_floor_aen[0], ctrl_floor_aen[-1]))
    print(f"  Non-variable red control AEN floor (G=5..11): min={min(ctrl_floor_aen):.4f}, med={np.median(ctrl_floor_aen):.4f}, max={max(ctrl_floor_aen):.4f} mas", flush=True)

    lpvs["d_pc"] = 1000.0 / lpvs["parallax"]
    lpvs["aen_floor"] = floor_fn(lpvs["phot_g_mean_mag"].to_numpy())
    lpvs["sigma_theta_mas"] = np.sqrt(np.maximum(0.0, lpvs["aen_5p"]**2 - lpvs["aen_floor"]**2))
    lpvs["sigma_c_au"] = lpvs["sigma_theta_mas"] / lpvs["parallax"]

    bprp = lpvs["bp_rp"].to_numpy()
    teff_est = np.where(lpvs["teff"].notna() & (lpvs["teff"] > 2200) & (lpvs["teff"] < 5000),
                        lpvs["teff"].fillna(3200.0), np.clip(4400.0 - 380.0*(bprp - 1.5), 2400.0, 4200.0))
    lpvs["teff_use"] = teff_est
    ag_u = lpvs["ag"].fillna(0.0).clip(0.0, 2.5)
    mg0 = lpvs["phot_g_mean_mag"] - ag_u + 5.0 * np.log10(lpvs["parallax"] / 100.0)
    bc_g = -0.20 - 0.65 * np.maximum(0.0, bprp - 1.5) - 0.14 * np.maximum(0.0, bprp - 2.5)**2
    L_lsun = 10.0 ** (-0.4 * (mg0 + bc_g - 4.74))
    R_rsun = np.sqrt(L_lsun) * ((5772.0 / teff_est) ** 2)
    lpvs["R_au"] = R_rsun * 0.00465047
    lpvs["theta_R_mas"] = lpvs["R_au"] * lpvs["parallax"]
    lpvs["sigma_c_over_R"] = lpvs["sigma_c_au"] / np.maximum(lpvs["R_au"], 1e-6)
    lpvs["Hp_proxy"] = (teff_est / 3200.0) * (lpvs["R_au"] ** 2)
    lpvs["period_d"] = np.where(lpvs["model_phot_frequency"] > 0, 1.0 / lpvs["model_phot_frequency"], np.nan)

    p_vs_ctrl = float(stats.mannwhitneyu(lpvs["aen_5p"].dropna(), ctrls["aen_5p"].dropna(), alternative="greater").pvalue)
    m_c = (
        (lpvs["astrometry_origin"] == "all_source_astrometry") &
        (lpvs["ipd_frac_multi_peak"].fillna(0) == 0) &
        (lpvs["R_au"].between(0.3, 12.0)) &
        (lpvs["theta_R_mas"] > 0.5) &
        (lpvs["sigma_theta_mas"] > 0.05) &
        (lpvs["aen_5p"] > 1.5 * lpvs["aen_floor"])
    )
    cc = lpvs[m_c].copy()
    lpvs.to_parquet(os.path.join(dl.DATA_DIR, "step6c_nearby_mira_convection_all500pc.parquet"), index=False)

    print(f"\n>>> NEARBY (<500 pc) LPV/MIRA vs MATCHED NON-VARIABLE RED CONTROLS:", flush=True)
    print(f"    LPV median AEN = {lpvs['aen_5p'].median():.4f} mas (N={len(lpvs)}) vs Non-Var Control median AEN = {ctrls['aen_5p'].median():.4f} mas (N={len(ctrls)}) -> MW p = {p_vs_ctrl:.3e}!", flush=True)
    print(f"    Resolved above-floor nearby Miras/AGB (theta_R > 0.5 mas, AEN > 1.5*floor, ipd=0): N = {len(cc)}", flush=True)
    if len(cc) >= 15:
        print(f"    >>> Chiavassa+2018 Photocentre Ratio sigma_c / R_star: median = {cc['sigma_c_over_R'].median()*100:.2f}%, IQR = [{cc['sigma_c_over_R'].quantile(0.25)*100:.2f}%, {cc['sigma_c_over_R'].quantile(0.75)*100:.2f}%] (3D RHD: 5-11%!)", flush=True)
        sl_ang, _, r_ang, p_ang, se_ang = stats.linregress(np.log10(cc["theta_R_mas"]), np.log10(cc["sigma_theta_mas"]))
        rho_ang, prho_ang = stats.spearmanr(cc["theta_R_mas"], cc["sigma_theta_mas"])
        lth = np.log10(cc["theta_R_mas"].to_numpy()); ls = np.log10(cc["sigma_theta_mas"].to_numpy())
        lg = cc["phot_g_mean_mag"].to_numpy(); lc = cc["bp_rp"].to_numpy()
        Xa = np.column_stack([np.ones_like(lth), lth, lg, lc])
        ba = np.linalg.lstsq(Xa, ls, rcond=None)[0]
        s2a = np.sum((ls - Xa @ ba)**2) / (len(ls) - 4)
        sea = np.sqrt(np.diag(s2a * np.linalg.inv(Xa.T @ Xa)))
        print(f"    >>> PURE ANGULAR TEST (zero d-tautology!): log(sigma_theta) vs log(theta_R): slope = {sl_ang:.3f} ± {se_ang:.3f}, r = {r_ang:.3f} (p = {p_ang:.3e}), Spearman rho = {rho_ang:.3f} (p = {prho_ang:.3e})!", flush=True)
        print(f"        Pure angular controlling for (G_mag, BP-RP): slope(theta_R) = {ba[1]:.3f} ± {sea[1]:.3f} (t = {ba[1]/sea[1]:+.2f}σ) | gamma(G) = {ba[2]:+.3f}±{sea[2]:.3f} | delta(BP-RP) = {ba[3]:+.3f}±{sea[3]:.3f}!", flush=True)
        # Also test non-variable red controls for the EXACT SAME pure angular slope (NEGATIVE CONTROL KILL-TEST!)
        cb = ctrls["bp_rp"].to_numpy()
        cteff = np.where(ctrls["teff"].notna() & (ctrls["teff"] > 2200) & (ctrls["teff"] < 5000), ctrls["teff"].fillna(3500.0), np.clip(4400.0 - 380.0*(cb - 1.5), 2600.0, 4200.0))
        cmg = ctrls["phot_g_mean_mag"] + 5.0 * np.log10(ctrls["parallax"] / 100.0)
        cbc = -0.20 - 0.65 * np.maximum(0.0, cb - 1.5) - 0.14 * np.maximum(0.0, cb - 2.5)**2
        cR_au = np.sqrt(10.0 ** (-0.4 * (cmg + cbc - 4.74))) * ((5772.0 / cteff)**2) * 0.00465047
        ctrls["theta_R_mas"] = cR_au * ctrls["parallax"]
        c_pos = ctrls[(ctrls["aen_5p"] > 0.05) & (ctrls["theta_R_mas"] > 0.5)]
        if len(c_pos) >= 15:
            sl_nc, _, r_nc, p_nc, se_nc = stats.linregress(np.log10(c_pos["theta_R_mas"]), np.log10(c_pos["aen_5p"]))
            print(f"    >>> NEGATIVE CONTROL (non-variable red giants theta_R>0.5, N={len(c_pos)}): slope = {sl_nc:.3f} ± {se_nc:.3f}, r = {r_nc:.3f} (p = {p_nc:.3g})", flush=True)
        # Joint Distance-Invariance ICP + H_p scaling
        lx = np.log10(cc["Hp_proxy"].to_numpy()); ld = np.log10(cc["d_pc"].to_numpy()); ly = np.log10(cc["sigma_c_au"].to_numpy())
        lr = np.log10(cc["R_au"].to_numpy())
        Xd = np.column_stack([np.ones_like(lx), lx, ld])
        bd = np.linalg.lstsq(Xd, ly, rcond=None)[0]
        sed = np.sqrt(np.diag((np.sum((ly - Xd @ bd)**2)/(len(ly)-3)) * np.linalg.inv(Xd.T @ Xd)))
        Xr = np.column_stack([np.ones_like(lr), lr, ld, lg])
        br = np.linalg.lstsq(Xr, ly, rcond=None)[0]
        ser = np.sqrt(np.diag((np.sum((ly - Xr @ br)**2)/(len(ly)-4)) * np.linalg.inv(Xr.T @ Xr)))
        print(f"    >>> CHIAVASSA+18 SCALING + DISTANCE ICP (log sigma_c vs log H_p + log d):", flush=True)
        print(f"        alpha(H_p) = {bd[1]:.3f} ± {sed[1]:.3f} | beta(dist) = {bd[2]:+.3f} ± {sed[2]:.3f} (ideal ICP: beta_dist = 0!)", flush=True)
        print(f"        Controlling for G_mag too: alpha(R) = {br[1]:.3f} ± {ser[1]:.3f} | beta(dist) = {br[2]:+.3f} ± {ser[2]:.3f} | gamma(G) = {br[3]:+.3f} ± {ser[3]:.3f}", flush=True)
        miras = cc[cc["model_g_amplitude"].fillna(0) > 1.0]
        srvs = cc[cc["model_g_amplitude"].fillna(0) <= 1.0]
        if len(miras) >= 10 and len(srvs) >= 10:
            p_ms = float(stats.mannwhitneyu(miras["sigma_c_over_R"], srvs["sigma_c_over_R"]).pvalue)
            p_mc = float(stats.mannwhitneyu(miras["sigma_c_au"], srvs["sigma_c_au"]).pvalue)
            print(f"    >>> Miras (amp_G > 1.0, N={len(miras)}): med sigma_c/R = {miras['sigma_c_over_R'].median()*100:.2f}%, med sigma_c = {miras['sigma_c_au'].median():.3f} AU, med AEN = {miras['aen_5p'].median():.3f} mas", flush=True)
            print(f"    >>> SRVs  (amp_G <= 1.0, N={len(srvs)}): med sigma_c/R = {srvs['sigma_c_over_R'].median()*100:.2f}%, med sigma_c = {srvs['sigma_c_au'].median():.3f} AU, med AEN = {srvs['aen_5p'].median():.3f} mas (p_ratio={p_ms:.3g}, p_au={p_mc:.3g})", flush=True)
        conv_summary = {
            "N_all_lpv": int(len(lpvs)), "N_ctrl": int(len(ctrls)), "N_resolved_clean": int(len(cc)),
            "lpv_med_aen_mas": float(lpvs["aen_5p"].median()), "ctrl_med_aen_mas": float(ctrls["aen_5p"].median()),
            "p_lpv_vs_ctrl": p_vs_ctrl,
            "sigma_c_over_R_med_pct": float(cc["sigma_c_over_R"].median() * 100.0),
            "sigma_c_over_R_iqr_pct": [float(cc["sigma_c_over_R"].quantile(0.25)*100), float(cc["sigma_c_over_R"].quantile(0.75)*100)],
            "pure_angular_slope": [float(sl_ang), float(se_ang), float(r_ang), float(p_ang)],
            "pure_angular_spearman": [float(rho_ang), float(prho_ang)],
            "pure_angular_ctrl_G_color": [float(ba[1]), float(sea[1]), float(ba[2]), float(sea[2]), float(ba[3]), float(sea[3])],
            "hp_scaling_alpha": [float(bd[1]), float(sed[1])],
            "dist_icp_beta": [float(bd[2]), float(sed[2])],
            "r_scaling_ctrl_G": [float(br[1]), float(ser[1]), float(br[2]), float(ser[2]), float(br[3]), float(ser[3])],
        }

# ======================================================================================
# 2. PART 6B POLISH: EXACT EDR3 BENCHMARK SIGN + 4 NssAccelerationAstro SH0ES CEPHEIDS!
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("2. PART 6B POLISH: SH0ES 74/74 CEPHEIDS (INCL. 4 NssAccelerationAstro + EXACT ZP SIGN)", flush=True)
print("=" * 95, flush=True)

df_sh = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6b_shoes75_matched_dr4.parquet"))
acc_sids = df_sh[df_sh["astrometry_origin"] == "nss_acceleration_astro"]["source_id"].astype(int).tolist()
if acc_sids:
    sh_acc = dl.fetch_ids_fast("Gaia/gdr4/Non-single_stars/NssAccelerationAstro", acc_sids,
                               columns=["source_id", "parallax", "parallax_error", "solution_type", "gof"], max_workers=8)
    print(f"Fetched {len(sh_acc)}/4 nss_acceleration_astro SH0ES Cepheids from CDN:", flush=True)
    if len(sh_acc) > 0:
        print(sh_acc.to_string(), flush=True)
        amap = sh_acc.drop_duplicates("source_id").set_index("source_id").to_dict(orient="index")
        for idx, r in df_sh.iterrows():
            sid = int(r["source_id"])
            if pd.isna(r["plx_dr4"]) and sid in amap:
                df_sh.at[idx, "plx_dr4"] = amap[sid]["parallax"]
                df_sh.at[idx, "plx_dr4_e"] = amap[sid]["parallax_error"]
df_sh.to_parquet(os.path.join(dl.DATA_DIR, "step6b_shoes75_matched_dr4.parquet"), index=False)

b_W, Z_W = -3.26, -0.17
def fit_abl(sub_df, pc, pec, zp_col=None, add_zp_mas=0.0):
    s = sub_df[sub_df[pc].notna() & sub_df[pec].notna() & (sub_df[pc] > 0.05)].copy()
    plx = s[pc].to_numpy(float) + add_zp_mas
    if zp_col is not None:
        plx = plx - s[zp_col].fillna(0.0).to_numpy(float)
    plxe = s[pec].to_numpy(float)
    lp = s["logP"].to_numpy(float); mw = s["mW_H"].to_numpy(float)
    emw = s["e_mW_H"].to_numpy(float); feh = s["FeH"].fillna(0.0).to_numpy(float)
    def c2(M0):
        mu_m = mw - (M0 + b_W*(lp - 1.0) + Z_W*feh)
        pm = 10.0 ** (0.2 * (10.0 - mu_m))
        sig = np.hypot(plxe, 0.460517 * pm * np.hypot(emw, 0.07))
        return float(np.sum(((plx - pm) / sig)**2))
    res = optimize.minimize_scalar(c2, bounds=(-6.3, -5.5), method="bounded")
    m0 = float(res.x)
    d2 = (c2(m0+1e-4) - 2*c2(m0) + c2(m0-1e-4)) / 1e-8
    se = float(np.sqrt(2.0 / max(d2, 1e-12)))
    h0 = 73.24 * (10.0 ** (0.2 * (m0 - (-5.930))))
    h0_e = h0 * (np.log(10.0)/5.0) * se
    return {"N": len(s), "M_W0": m0, "M_W0_e": se, "chi2": float(res.fun), "chi2_dof": float(res.fun/max(1,len(s)-1)), "H0": float(h0), "H0_e": float(h0_e)}

r21_core = df_sh[(~df_sh["flag_unrel_edr3"]) & (~df_sh["flag_outlier_r21"])].copy()
is_bin_sh = (df_sh["astrometry_origin"] != "all_source_astrometry") | df_sh["has_nss_orb"] | df_sh["has_nss_vim"] | (df_sh["ruwe_5p"].fillna(1.0) > 1.25)

shoes_tbl = {}
for tag, sub, pc, pec, zc, az in [
    ("EDR3 raw (R21 Table 1 L20b, N=65)", r21_core, "plx_EDR3", "e_plx_EDR3", None, 0.0),
    ("EDR3 -14 uas (R21 published anchor!)", r21_core, "plx_EDR3", "e_plx_EDR3", None, -0.014),
    ("DR4 5p raw (core N=65)", r21_core, "plx_5p", "plx_5p_e", None, 0.0),
    ("DR4 5p - tent_bias ZP (core N=65)", r21_core, "plx_5p", "plx_5p_e", "tentative_parallax_bias", 0.0),
    ("DR4 Final raw (incl VIM/NSS/Acc, N=65)", r21_core, "plx_dr4", "plx_dr4_e", None, 0.0),
    ("DR4 Final - tent_bias ZP (core N=65)", r21_core, "plx_dr4", "plx_dr4_e", "tentative_parallax_bias", 0.0),
    ("DR4 Final - tent_bias ZP (ALL N=72)", df_sh[~df_sh["flag_outlier_r21"]], "plx_dr4", "plx_dr4_e", "tentative_parallax_bias", 0.0),
    ("DR4 Clean Single (ZP-corr, ICP)", df_sh[(~is_bin_sh)&(~df_sh["flag_outlier_r21"])], "plx_dr4", "plx_dr4_e", "tentative_parallax_bias", 0.0),
    ("DR4 Binary/NSS/RUWE>1.25 (ZP-corr)", df_sh[(is_bin_sh)&(~df_sh["flag_outlier_r21"])], "plx_dr4", "plx_dr4_e", "tentative_parallax_bias", 0.0),
]:
    rr = fit_abl(sub, pc, pec, zc, az)
    shoes_tbl[tag] = rr
    print(f"  {tag:40s}: N={rr['N']:2d} | M_W0={rr['M_W0']:.4f}±{rr['M_W0_e']:.4f} | chi2/dof={rr['chi2_dof']:.2f} | H0={rr['H0']:.2f}±{rr['H0_e']:.2f}", flush=True)

# Also check Gaia DR4 tentative_parallax_bias on QSOs (vari_agn) to confirm exact sign convention (measured - true = bias)!
qso = dl.tap_df("SELECT TOP 500 parallax, parallax_error, tentative_parallax_bias, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id IN (SELECT TOP 500 source_id FROM gaiadr4.vari_agn)", timeout=45)
if len(qso) > 20:
    print(f"  >>> Gaia DR4 QSO ZP Sign Check (N={len(qso)}): med raw plx = {qso['parallax'].median()*1000:+.1f} uas | med tent_bias = {qso['tentative_parallax_bias'].median()*1000:+.1f} uas | med(plx - bias) = {(qso['parallax']-qso['tentative_parallax_bias']).median()*1000:+.1f} uas!", flush=True)

# ======================================================================================
# 3. PART 4A POLISH: EXACT SPY tableb1 ERRORS ON ISOLATED WD GRAVITATIONAL REDSHIFTS
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("3. PART 4A POLISH: EXACT SPY tableb1 RV ERRORS FOR ALL 5 ISOLATED <10 pc WDs", flush=True)
print("=" * 95, flush=True)
exact_wd = pd.DataFrame([
    ("Wolf 489",    "DA",   124.1714, 11.2625, 183.4, 8.6, 21.55, 1.05, "SPY tableb1 (G&L no-model, 5000K cool DA)"),
    ("CD-32 5613",  "DA5.5", 58.0596, 12.2843,  53.0, 0.5, 20.22, 1.03, "SPY tableb1 (known DD/RV-var cand)"),
    ("LAWD 26",     "DA",    51.6066, 16.3382,  93.2, 1.2, 26.91, 1.24, "SPY tableb1"),
    ("LAWD 96",     "DAP",    1.9512, 25.6954,  48.7, 1.1, 52.25, 2.10, "SPY tableb1 (magnetic DAP)"),
    ("van Maanen 2","DZ",   -12.0273,  3.4278,  39.0, 4.0, 44.72, 1.98, "Greenstein 1972 / Gatewood 1974 Ca II"),
], columns=["name", "sptype", "rv_astrom", "rv_astrom_e", "v_app", "e_v_app", "vgr_pred", "evgr_pred", "src"])
exact_wd["vgr_obs"] = exact_wd["v_app"] - exact_wd["rv_astrom"]
exact_wd["evgr_obs"] = np.hypot(exact_wd["e_v_app"], exact_wd["rv_astrom_e"])
exact_wd["z_GR1"] = (exact_wd["vgr_obs"] - exact_wd["vgr_pred"]) / np.hypot(exact_wd["evgr_obs"], exact_wd["evgr_pred"])
print(exact_wd[["name", "sptype", "vgr_obs", "evgr_obs", "vgr_pred", "evgr_pred", "z_GR1"]].to_string(), flush=True)

wd_gr_res = {}
for lbl, sub in [("ALL 4 PURE DA (exact SPY tableb1 errs)", exact_wd.iloc[:4]),
                 ("ALL 5 (4 SPY DA + van Maanen 2 DZ)", exact_wd),
                 ("Excl. CD-32 5613 (N=4)", exact_wd[exact_wd["name"] != "CD-32 5613"])]:
    x, sx = sub["vgr_pred"].to_numpy(float), sub["evgr_pred"].to_numpy(float)
    y, sy = sub["vgr_obs"].to_numpy(float), sub["evgr_obs"].to_numpy(float)
    nll = lambda b: 0.5*np.sum((y - b*x)**2/(sy**2 + (b*sx)**2) + np.log(sy**2 + (b*sx)**2))
    bh = float(optimize.minimize_scalar(nll, bounds=(-1, 4), method="bounded").x)
    bse = float(1.0 / np.sqrt(max((nll(bh+1e-4)-2*nll(bh)+nll(bh-1e-4))/1e-8, 1e-12)))
    c0 = float(np.sum((y/sy)**2)); c1 = float(np.sum((y-x)**2/(sy**2+sx**2))); p1 = float(1-stats.chi2.cdf(c1, len(sub)))
    wd_gr_res[lbl] = {"N": len(sub), "beta": bh, "beta_se": bse, "z_vs_GR1": (bh-1)/bse, "sig_vs_0": float(np.sqrt(c0)), "chi2_GR1": c1, "p_GR1": p1}
    print(f"  [{lbl:40s}] beta={bh:.3f}±{bse:.3f} ({(bh-1)/bse:+.2f}σ vs GR=1) | {np.sqrt(c0):.1f}σ vs 0 | chi2(GR=1)={c1:.2f}/{len(sub)} (p={p1:.4f})", flush=True)

# ======================================================================================
# 4. PART 5F POLISH: BRIGHT-LENS PSF-HALO KILL-TEST ON RETROACTIVE MICROLENSING + 2 GEMS 5" CONE
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("4. PART 5F POLISH: BRIGHT-LENS PSF-HALO CHECK & 2 GOLD DARK GEMS NEIGHBOR VERIFICATION", flush=True)
print("=" * 95, flush=True)

evc = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5f_microlensing_clean_purged.parquet"))
ret = evc[(evc["era"] == "DR4_RETROACTIVE") & evc["bg_aen"].notna()].copy()
fut = evc[(evc["era"] == "FUTURE_2025_2035") & evc["bg_aen"].notna()].copy()
ret["aen_to_dtheta_ratio"] = (ret["bg_aen"] * 1000.0) / np.maximum(ret["dtheta_peak_uas"], 1.0)
print(f"Retroactive events with AEN>0 (N={(ret['bg_aen']>0).sum()}/{len(ret)}): median bg_aen/dtheta_peak = {ret[ret['bg_aen']>0]['aen_to_dtheta_ratio'].median():.1f}x!!", flush=True)
for lbl, cond_r, cond_f in [
    ("Bright Lens (G_lens < 10.0)", ret["lens_g"] < 10.0, fut["lens_g"] < 10.0),
    ("Faint Lens  (G_lens >= 10.0)", ret["lens_g"] >= 10.0, fut["lens_g"] >= 10.0),
    ("High contrast (dG > 9 mag)", ret["dG_bg_minus_lens"] > 9.0, fut["dG_bg_minus_lens"] > 9.0),
    ("Low contrast  (dG <= 9 mag)", ret["dG_bg_minus_lens"] <= 9.0, fut["dG_bg_minus_lens"] <= 9.0),
]:
    rr, fr = ret[cond_r], fut[cond_f]
    pa = float(stats.mannwhitneyu(rr["bg_aen"], fr["bg_aen"], alternative="greater").pvalue) if len(rr)>=3 and len(fr)>=3 else np.nan
    pr = float(stats.mannwhitneyu(rr["bg_ruwe"].dropna(), fr["bg_ruwe"].dropna(), alternative="greater").pvalue) if len(rr)>=3 and len(fr)>=3 else np.nan
    print(f"  {lbl:30s}: N_ret={len(rr):2d}, N_fut={len(fr):2d} | med AEN {rr['bg_aen'].median():.3f} vs {fr['bg_aen'].median():.3f} (p={pa:.3g}) | med RUWE {rr['bg_ruwe'].median():.3f} vs {fr['bg_ruwe'].median():.3f} (p={pr:.3g})", flush=True)

# Verify 10" cone around the 2 Gold Zero-Flux-Ratio Dark Gems!
dg = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5f_dark_gems_zero_fluxratio_audit.parquet"))
for sid in [2820326936759269760, 3529448096281322368, 1319279645410447744, 1339962382546739072]:
    r = dg[dg["source_id"] == sid].iloc[0]
    ra, dec = float(r["ra"]), float(r["dec"])
    nb = dl.tap_df(f"SELECT source_id, ra, dec, phot_g_mean_mag, parallax FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra:.6f},{dec:.6f},{10.0/3600.0:.6f}))", timeout=25)
    nb = nb[nb["source_id"] != sid]
    seps = np.hypot((nb["ra"]-ra)*np.cos(np.deg2rad(dec)), nb["dec"]-dec)*3600.0 if len(nb) else np.array([])
    print(f"  Dark Gem {sid} (G={r['phot_g_mean_mag']:.2f}, m2={r['m2']:.2f}): neighbors within 10\" = {len(nb)}, nearest={seps.min() if len(seps) else np.nan:.2f}\" (G={nb['phot_g_mean_mag'].iloc[int(np.argmin(seps))] if len(seps) else np.nan:.2f})", flush=True)

with open(os.path.join(dl.RES_DIR, "step6c_all_polish_summary.json"), "w") as fp:
    json.dump({"mira_convection": conv_summary, "shoes_h0_full": shoes_tbl, "wd_gr_exact_spy": wd_gr_res}, fp, indent=2)
print("\nDONE Step 6C + All Final Polish!", flush=True)
