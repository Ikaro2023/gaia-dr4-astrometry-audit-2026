import os, time
import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import cKDTree
import sys
sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\scripts")
from gaia_cdn_fast import fetch_ids_fast, get_table_index, fetch_regions_fast

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
t_start = time.time()

# =====================================================================================
# PART 1 (TRACK 2): PAIR_M1 BLENDING & KEPLER CLOSURE (ALL 68 HEAVY vs 64 CONTROL!)
# Note: NssResolvedPair is TINY (~1 MB/shard), and we only read 6 cols from AllSourceAstrometry
#       for the 35 closest heavy + 35 control systems (~25s total!)
# =====================================================================================
print("="*85)
print("PART 1 (TRACK 2): PAIR_M1 (m2 > 3 M_sun) vs CONTROL BLENDING & KEPLER CLOSURE")
print("="*85)
pm1 = pd.read_parquet(os.path.join(DATA, "pair_m1_gt3_masses.parquet"))
pm1_ids = [int(x) for x in pm1["source_id"].tolist()]
rp_gt3 = fetch_ids_fast("Gaia/gdr4/Non-single_stars/NssResolvedPair", pm1_ids, max_workers=8)
ma120 = pd.read_parquet(os.path.join(DATA, "nss_masses_sample120.parquet"))
ctrl_pm1 = ma120[(ma120["combination_method"] == "PAIR_M1") & (ma120["m2"] < 1.5)].head(60).copy()
rp_ctrl = fetch_ids_fast("Gaia/gdr4/Non-single_stars/NssResolvedPair", ctrl_pm1["source_id"].astype(int).tolist(), max_workers=8)

fl_c = "flag" if "flag" in pm1.columns else "flags"
rp_gt3_m = rp_gt3.merge(pm1[["source_id", "m1", "m1_lower", "m1_upper", "m2", "m2_lower", "m2_upper", fl_c]].rename(columns={fl_c: "flag_mass"}), on="source_id")
rp_gt3_m["is_heavy"] = 1
rp_ctrl_m = rp_ctrl.merge(ctrl_pm1[["source_id", "m1", "m1_lower", "m1_upper", "m2", "m2_lower", "m2_upper", "flag"]].rename(columns={"flag": "flag_mass"}), on="source_id")
rp_ctrl_m["is_heavy"] = 0
rp_all = pd.concat([rp_gt3_m, rp_ctrl_m], ignore_index=True)

# Compute exact NssResolvedPair geometry + Kepler closure Gamma_K + Codex projection-safe M2_min_a1 ON ALL 68+60 PAIRS FIRST (ZERO extra download!)
a1 = np.hypot(rp_all["acceleration_ra_primary"], rp_all["acceleration_dec_primary"])
ad = np.hypot(rp_all["acceleration_ra_diff"], rp_all["acceleration_dec_diff"])
a2 = np.hypot(rp_all["acceleration_ra_primary"] + rp_all["acceleration_ra_diff"],
              rp_all["acceleration_dec_primary"] + rp_all["acceleration_dec_diff"])
rp_all["a1_mas"] = a1; rp_all["a2_mas"] = a2; rp_all["ad_mas"] = ad
rp_all["a1_over_a2"] = a1 / np.maximum(a2, 1e-9)
rp_all["m2_over_m1"] = rp_all["m2"] / np.maximum(rp_all["m1"], 1e-9)
rp_all["sep_arcsec"] = rp_all["separation"] / 1000.0
rp_all["dist_pc"] = 1000.0 / rp_all["parallax"]
rp_all["M_tot_min_accel"] = (ad / rp_all["parallax"]) * (rp_all["separation_au"]**2) / 39.4784176
rp_all["M2_min_a1"] = (a1 / rp_all["parallax"]) * (rp_all["separation_au"]**2) / 39.4784176
rp_all["Gamma_K"] = rp_all["M_tot_min_accel"] / (rp_all["m1"] + rp_all["m2"])
rp_all["max_tuwe"] = np.maximum(rp_all["tuwe_primary"].fillna(0), rp_all["tuwe_secondary"].fillna(0))
rp_all.to_parquet(os.path.join(DATA, "pair_m1_all68_vs_60ctrl_geom.parquet"))

heavy = rp_all[rp_all["is_heavy"] == 1]
ctrl = rp_all[rp_all["is_heavy"] == 0]
print(f"[{time.time()-t_start:.1f}s] GEOMETRY + KEPLER CLOSURE: Heavy (m2>3, N={len(heavy)}) vs Control (m2<1.5, N={len(ctrl)}):")
for col in ["sep_arcsec", "dist_pc", "separation_au", "tuwe_primary", "tuwe_secondary", "max_tuwe", "astrometric_jitter", "Gamma_K", "a1_over_a2", "M2_min_a1", "curvature_relative_motion_significance"]:
    if col in rp_all.columns:
        h = heavy[col].dropna(); c = ctrl[col].dropna()
        p_mw = stats.mannwhitneyu(h, c).pvalue
        rho, p_sp = stats.spearmanr(rp_all.loc[rp_all[col].notna(), col], rp_all.loc[rp_all[col].notna(), "m2"])
        print(f"  {col:38s}: heavy med={h.median():7.3f} | ctrl med={c.median():7.3f} | MW p={p_mw:.2e} | Spearman(col,m2)={rho:+.3f} (p={p_sp:.2e})")

# Now fetch AllSourceAstrometry (ONLY 5 cols: source_id, blended_transits, matched_transits, ipd_frac_multi_peak, ruwe) for top 30 closest heavy + 30 control!
sub_ids = sorted(set(
    heavy.sort_values("dist_pc").head(30)["source_id"].astype(int).tolist() +
    heavy.sort_values("dist_pc").head(30)["source_id_secondary"].astype(int).tolist() +
    ctrl.sort_values("dist_pc").head(30)["source_id"].astype(int).tolist() +
    ctrl.sort_values("dist_pc").head(30)["source_id_secondary"].astype(int).tolist()
))
print(f"[{time.time()-t_start:.1f}s] Fetching 5 blending/IPD cols from AllSourceAstrometry for {len(sub_ids)} pair components...")
asa_p = fetch_ids_fast("Gaia/gdr4/All-source/AllSourceAstrometry", sub_ids, columns=[
    "source_id", "ruwe", "blended_transits", "matched_transits", "ipd_frac_multi_peak"
], max_workers=8)
asa_p["blend_frac"] = asa_p["blended_transits"] / np.maximum(asa_p["matched_transits"], 1)
rp_sub = rp_all[rp_all["source_id"].isin(sub_ids)].copy()
rp_sub = rp_sub.merge(asa_p.add_suffix("_1"), left_on="source_id", right_on="source_id_1", how="left")
rp_sub = rp_sub.merge(asa_p.add_suffix("_2"), left_on="source_id_secondary", right_on="source_id_2", how="left")
rp_sub["max_blend_frac"] = np.maximum(rp_sub["blend_frac_1"].fillna(0), rp_sub["blend_frac_2"].fillna(0))
rp_sub["max_ipd_mp"] = np.maximum(rp_sub["ipd_frac_multi_peak_1"].fillna(0), rp_sub["ipd_frac_multi_peak_2"].fillna(0))
rp_sub.to_parquet(os.path.join(DATA, "pair_m1_top30_vs_30ctrl_blending.parquet"))

hs = rp_sub[rp_sub["is_heavy"] == 1]; cs = rp_sub[rp_sub["is_heavy"] == 0]
print(f"[{time.time()-t_start:.1f}s] BLENDING & IPD DIAGNOSTICS (Top 30 Heavy vs 30 Control):")
for col in ["blend_frac_1", "blend_frac_2", "max_blend_frac", "max_ipd_mp", "ruwe_1", "ruwe_2"]:
    h = hs[col].dropna(); c = cs[col].dropna()
    if len(h) > 5 and len(c) > 5:
        p_mw = stats.mannwhitneyu(h, c).pvalue
        rho, p_sp = stats.spearmanr(rp_sub.loc[rp_sub[col].notna(), col], rp_sub.loc[rp_sub[col].notna(), "m2"])
        print(f"  {col:18s}: heavy med={h.median():7.3f} | ctrl med={c.median():7.3f} | MW p={p_mw:.2e} | Spearman(col,m2)={rho:+.3f} (p={p_sp:.2e})")

print("\nCleanest wide/unblended heavy PAIR_M1 candidates (sep > 0.7\", max_blend < 0.25, max_tuwe < 1.5):")
surv = hs[(hs["sep_arcsec"] > 0.7) & (hs["max_blend_frac"] < 0.25) & (hs["max_tuwe"] < 1.5)]
print(f"  Survivors: N={len(surv)} / {len(hs)}")
if len(surv) > 0:
    print(surv.sort_values("dist_pc")[["source_id", "dist_pc", "sep_arcsec", "separation_au", "m1", "m2", "M2_min_a1", "Gamma_K", "max_blend_frac", "max_tuwe", "flag_mass"]].head(12).to_string(index=False))

# =====================================================================================
# PART 2 (TRACK 4 & TRACK 5 SHARED!): 12 SMALLEST SINGLE-FILE GaiaSource SHARDS!
# ONE single download (~60 MB total!) powers BOTH:
#   - TRACK 4: Clean-Room Wide-Binary Gravity Test (Newton vs MOND + ICP distance shells!)
#   - TRACK 5: AGB / Mira Convection-Cell Photocentre Scaling Law (l_ph vs R, H_p + ICP!)
# =====================================================================================
print("\n" + "="*85)
print(f"[{time.time()-t_start:.1f}s] PART 2 (SHARED TRACKS 4 & 5): 14 SMALLEST GaiaSource REGIONS")
print("="*85)
_, gs_files = get_table_index("Gaia/gdr4/GaiaSource")
_, lpv_files = get_table_index("Gaia/gdr4/Variability/VariLongPeriodVariable")
lpv_regs = set(x[0] for x in lpv_files)
reg_sz = {}
for reg, rel, sz in gs_files:
    reg_sz.setdefault(reg, []).append(sz)
s1 = sorted([(sum(v), reg) for reg, v in reg_sz.items() if len(v) == 1 and reg in lpv_regs])
sel_regs = [reg for _, reg in s1[:14]]
print(f"Selected 14 smallest single-file regions (mean size={np.mean([x[0] for x in s1[:14]])/1e6:.1f} MB): {sel_regs}")

cols_gs = [
    "source_id", "ra", "dec", "parallax", "parallax_error",
    "pmra", "pmra_error", "pmdec", "pmdec_error",
    "phot_g_mean_mag", "bp_rp", "ruwe", "astrometric_excess_noise",
    "ipd_frac_multi_peak", "non_single_star"
]
gs = fetch_regions_fast("Gaia/gdr4/GaiaSource", sel_regs, columns=cols_gs, max_workers=8)
print(f"[{time.time()-t_start:.1f}s] Fetched {len(gs)} GaiaSource rows across 14 regions!")

# --- TRACK 5: AGB / MIRA CONVECTION CELLS ---
print("\n--- TRACK 5: GAIA DR4 AGB / MIRA CONVECTION CELLS (CLAUDE H5 + CODEX H5) ---")
lpv_df = fetch_regions_fast("Gaia/gdr4/Variability/VariLongPeriodVariable", sel_regs, max_workers=8)
giants = gs[
    (gs["phot_g_mean_mag"] < 14.0) &
    (gs["bp_rp"] > 1.8) &
    (gs["parallax"] > 0.20) &
    (gs["parallax"] / gs["parallax_error"] > 5.0) &
    (gs["ipd_frac_multi_peak"].fillna(0) <= 2) &
    (gs["non_single_star"].fillna(0) == 0)
].copy()
giants["M_G"] = giants["phot_g_mean_mag"] + 5.0 * np.log10(giants["parallax"] / 100.0)
giants["dist_kpc"] = 1.0 / giants["parallax"]
giants = giants[giants["M_G"] < 1.5].copy()
lpv_ids = set(lpv_df["source_id"].astype(int))
giants["is_lpv"] = giants["source_id"].astype(int).isin(lpv_ids)
freq_col = [c for c in lpv_df.columns if "freq" in c.lower()][0] if any("freq" in c.lower() for c in lpv_df.columns) else None
amp_col = [c for c in lpv_df.columns if "amp" in c.lower()][0] if any("amp" in c.lower() for c in lpv_df.columns) else None
giants = giants.merge(lpv_df[["source_id"] + ([freq_col] if freq_col else []) + ([amp_col] if amp_col else [])].drop_duplicates("source_id"), on="source_id", how="left")
if freq_col:
    giants["period_d"] = np.where(giants[freq_col] > 0, 1.0 / giants[freq_col], np.nan)

lpvs = giants[giants["is_lpv"]].copy()
ctrls = giants[~giants["is_lpv"]].copy()
print(f"Clean Giants (G<14, bp_rp>1.8, M_G<1.5, plx/err>5, NSS=0): LPVs={len(lpvs)}, Non-var Controls={len(ctrls)}")
if len(lpvs) >= 25 and len(ctrls) >= 80:
    Xc = np.column_stack([ctrls["phot_g_mean_mag"]/0.5, ctrls["bp_rp"]/0.2, np.log10(ctrls["parallax"])/0.15])
    Xl = np.column_stack([lpvs["phot_g_mean_mag"]/0.5, lpvs["bp_rp"]/0.2, np.log10(lpvs["parallax"])/0.15])
    tree_g = cKDTree(Xc)
    dists, idxs = tree_g.query(Xl, k=1)
    gm = dists < 2.0
    lpv_m = lpvs.iloc[gm].reset_index(drop=True)
    ctrl_m = ctrls.iloc[idxs[gm]].reset_index(drop=True)
    lpv_m["ctrl_aen"] = ctrl_m["astrometric_excess_noise"].values
    lpv_m["ctrl_ruwe"] = ctrl_m["ruwe"].values
    lpv_m["excess_aen_mas"] = np.sqrt(np.maximum(0.0, lpv_m["astrometric_excess_noise"]**2 - lpv_m["ctrl_aen"]**2))
    lpv_m["l_ph_au"] = lpv_m["excess_aen_mas"] / lpv_m["parallax"]
    lpv_m["l_ph_raw_au"] = lpv_m["astrometric_excess_noise"] / lpv_m["parallax"]
    lpv_m["l_ph_ctrl_au"] = lpv_m["ctrl_aen"] / lpv_m["parallax"]
    # Stellar radius proxy R ~ 10^(-0.2*M_G) * (bp_rp)^1.0 (bolometric + cooler Teff -> larger R & H_p!)
    lpv_m["log_R_proxy"] = -0.2 * lpv_m["M_G"] + 0.5 * np.log10(np.maximum(lpv_m["bp_rp"], 0.5))
    lpv_m.to_parquet(os.path.join(DATA, "agb_lpv_convection_matched.parquet"))
    print(f"Tight matched LPV-Control pairs: N={len(lpv_m)}")
    print(f"  LPV med AEN={lpv_m['astrometric_excess_noise'].median():.4f} mas vs Ctrl med AEN={lpv_m['ctrl_aen'].median():.4f} mas (Wilcoxon p={stats.wilcoxon(lpv_m['astrometric_excess_noise'], lpv_m['ctrl_aen']).pvalue:.3e})")
    print(f"  LPV med RUWE={lpv_m['ruwe'].median():.4f} vs Ctrl med RUWE={lpv_m['ctrl_ruwe'].median():.4f} (Wilcoxon p={stats.wilcoxon(lpv_m['ruwe'], lpv_m['ctrl_ruwe']).pvalue:.3e})")
    print(f"  Floor-subtracted physical photocentre jitter l_ph: med={lpv_m['l_ph_au'].median():.4f} AU | raw LPV={lpv_m['l_ph_raw_au'].median():.4f} AU vs Ctrl={lpv_m['l_ph_ctrl_au'].median():.4f} AU")
    pos = lpv_m[lpv_m["l_ph_au"] > 0.01]
    for col in ["M_G", "bp_rp", "log_R_proxy", "period_d", "dist_kpc", "phot_g_mean_mag"]:
        if col in pos.columns and pos[col].notna().sum() > 20:
            m = pos[col].notna()
            rho, p = stats.spearmanr(pos.loc[m, col], pos.loc[m, "l_ph_au"])
            print(f"    Spearman(l_ph_au, {col:16s}): rho={rho:+.4f} (p={p:.3e})")
    print("  DISTANCE-SHELL INVARIANCE TEST (fixed luminosity & colour: -3.0 < M_G < 0.0, bp_rp > 2.2):")
    band = lpv_m[(lpv_m["M_G"] > -3.0) & (lpv_m["M_G"] < 0.0) & (lpv_m["bp_rp"] > 2.2)]
    for d0, d1 in [(0.3, 1.5), (1.5, 2.5), (2.5, 3.5), (3.5, 5.0)]:
        b = band[(band["dist_kpc"] >= d0) & (band["dist_kpc"] < d1)]
        if len(b) >= 8:
            print(f"    d [{d0:.1f},{d1:.1f}) kpc: N={len(b):4d} | med AEN_LPV={b['astrometric_excess_noise'].median():.4f} | med AEN_ctrl={b['ctrl_aen'].median():.4f} | med l_ph={b['l_ph_au'].median():.4f} AU")

# --- TRACK 4: CLEAN-ROOM WIDE-BINARY GRAVITY TEST (NEWTON vs MOND) ---
print("\n--- TRACK 4: CLEAN-ROOM WIDE-BINARY GRAVITY TEST (NEWTON vs MOND AT g_N < a0) ---")
near = gs[(gs["parallax"] > 4.0) & (gs["parallax"] / gs["parallax_error"] > 20.0) & (gs["phot_g_mean_mag"] < 17.5) & gs["bp_rp"].notna()].copy().reset_index(drop=True)
near["M_G"] = near["phot_g_mean_mag"] + 5.0 * np.log10(near["parallax"] / 100.0)
near["dist_pc"] = 1000.0 / near["parallax"]
# Fetch ALL DR4 NSS tables in those exact 14 tiny regions (~2 MB total!) for STRICT MULTIPLICITY VETO!
veto_ids = set(near.loc[near["non_single_star"].fillna(0) != 0, "source_id"].astype(int))
for nss_tbl in ["Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit", "Gaia/gdr4/Non-single_stars/NssMultipleOrbits", "Gaia/gdr4/Non-single_stars/NssAccelerationAstro"]:
    d_v = fetch_regions_fast(nss_tbl, sel_regs, columns=["source_id"], max_workers=8)
    if len(d_v) > 0: veto_ids |= set(d_v["source_id"].astype(int))
d_rp = fetch_regions_fast("Gaia/gdr4/Non-single_stars/NssResolvedPair", sel_regs, columns=["source_id", "source_id_secondary", "solution_type"], max_workers=8)
if len(d_rp) > 0:
    div = d_rp[d_rp["solution_type"].isin(["DiverseAcceleration", "DiverseJerk"])]
    veto_ids |= set(div["source_id"].astype(int)) | set(div["source_id_secondary"].astype(int))

mg_knots = np.array([1.5, 2.5, 3.5, 4.67, 5.8, 7.0, 8.5, 10.0, 11.5, 13.0, 14.5])
m_knots = np.array([2.05, 1.55, 1.25, 1.00, 0.84, 0.70, 0.56, 0.40, 0.24, 0.14, 0.09])
near["mass_est"] = np.interp(near["M_G"].values, mg_knots, m_knots)
is_ms = (~((near["M_G"] > 10.0) & (near["bp_rp"] < 1.5))) & (~((near["M_G"] < 2.5) & (near["bp_rp"] > 1.0))) & (near["M_G"] >= 2.0) & (near["M_G"] <= 14.0)
near["is_clean_single"] = (~near["source_id"].astype(int).isin(veto_ids)) & (near["ruwe"] < 1.20) & (near["ipd_frac_multi_peak"].fillna(0) <= 2) & (near["astrometric_excess_noise"].fillna(0) < 0.25) & is_ms

ra_r = np.deg2rad(near["ra"].values); dec_r = np.deg2rad(near["dec"].values)
xyz = np.column_stack([np.cos(dec_r)*np.cos(ra_r), np.cos(dec_r)*np.sin(ra_r), np.sin(dec_r)])
tree = cKDTree(xyz)
pairs = list(tree.query_pairs(r=0.004))
rows = []
plx, plx_e = near["parallax"].values, near["parallax_error"].values
pmra, pmra_e = near["pmra"].values, near["pmra_error"].values
pmdec, pmdec_e = near["pmdec"].values, near["pmdec_error"].values
m_v, clean_v, sid_v = near["mass_est"].values, near["is_clean_single"].values, near["source_id"].values
for i, j in pairs:
    if abs(plx[i] - plx[j]) > 3.0 * np.hypot(plx_e[i], plx_e[j]): continue
    p_m = 0.5 * (plx[i] + plx[j])
    sep_as = np.linalg.norm(xyz[i] - xyz[j]) * 206264.806
    if sep_as < 1.0: continue
    sep_au = sep_as * (1000.0 / p_m)
    if sep_au < 200.0 or sep_au > 25000.0: continue
    dpm_ra, dpm_dec = pmra[i] - pmra[j], pmdec[i] - pmdec[j]
    dpm = np.hypot(dpm_ra, dpm_dec)
    dpm_e = np.sqrt((dpm_ra**2*(pmra_e[i]**2+pmra_e[j]**2) + dpm_dec**2*(pmdec_e[i]**2+pmdec_e[j]**2)) / max(dpm**2, 1e-12))
    v_rel = 4.74047 * dpm / p_m
    v_err = 4.74047 * dpm_e / p_m
    if v_rel > 5.0: continue
    m_tot = m_v[i] + m_v[j]
    v_c = 29.7847 * np.sqrt(m_tot / sep_au)
    rows.append({"sid1": int(sid_v[i]), "sid2": int(sid_v[j]), "dist_pc": 1000.0/p_m, "sep_au": sep_au, "m_tot": m_tot, "v_rel": v_rel, "v_err": v_err, "v_tilde": v_rel/v_c, "v_err_frac": v_err/v_c, "g_N": 5.930e-3*m_tot/(sep_au**2), "both_clean": bool(clean_v[i] and clean_v[j])})
df_wb = pd.DataFrame(rows)
df_wb.to_parquet(os.path.join(DATA, "wide_binaries_dr4_14reg.parquet"))
print(f"Nearby clean stars={len(near)} -> Found {len(df_wb)} wide-binary pairs (both_clean={df_wb['both_clean'].sum() if len(df_wb)>0 else 0})!")
for lbl, sub in [
    ("RAW (before DR4 NSS/RUWE/IPD veto, v_tilde < 3)", df_wb[df_wb["v_tilde"] < 3.0]),
    ("CLEAN-ROOM (DR4 NSS+RUWE<1.2+IPD<=2+MS veto, v_tilde < 3)", df_wb[df_wb["both_clean"] & (df_wb["v_tilde"] < 3.0)]),
    ("ULTRA-CLEAN (CLEAN + v_err/v_c < 0.20, v_tilde < 3)", df_wb[df_wb["both_clean"] & (df_wb["v_tilde"] < 3.0) & (df_wb["v_err_frac"] < 0.20)]),
]:
    print(f"\n  [{lbl}] (N={len(sub)})")
    ctrl_v = None
    for s0, s1, blbl in [(200, 1000, "Newton ctrl"), (1000, 2500, "High-g"), (2500, 6000, "Transition"), (6000, 20000, "Deep MOND g<a0")]:
        b = sub[(sub["sep_au"] >= s0) & (sub["sep_au"] < s1)]
        if len(b) < 8: continue
        med = b["v_tilde"].median()
        rng = np.random.default_rng(123)
        se = np.std(np.median(rng.choice(b["v_tilde"].values, size=(1000, len(b)), replace=True), axis=1))
        if s0 == 200:
            ctrl_v = b["v_tilde"].values; r_str = "1.000 (ref)"
        else:
            p_mw = stats.mannwhitneyu(b["v_tilde"], ctrl_v).pvalue if ctrl_v is not None else np.nan
            r_str = f"{med/np.median(ctrl_v):.3f} (MW p={p_mw:.2e})"
        print(f"    [{s0:5d},{s1:5d}) AU ({blbl:14s}): N={len(b):4d} | med g_N={b['g_N'].median():.2e} | med v_tilde={med:.4f}±{se:.4f} | boost={r_str} | f(v>sqrt2)={(b['v_tilde']>np.sqrt(2)).mean():.3f}")

# ICP Distance-Shell invariance check
uc = df_wb[df_wb["both_clean"] & (df_wb["v_tilde"] < 3.0) & (df_wb["v_err_frac"] < 0.25)]
print("\n  ICP DISTANCE-SHELL INVARIANCE CHECK (ULTRA-CLEAN):")
for d0, d1 in [(20, 120), (120, 180), (180, 250)]:
    nb = uc[(uc["dist_pc"]>=d0)&(uc["dist_pc"]<d1)&(uc["sep_au"]>=200)&(uc["sep_au"]<1500)]
    mb = uc[(uc["dist_pc"]>=d0)&(uc["dist_pc"]<d1)&(uc["sep_au"]>=4000)&(uc["sep_au"]<20000)]
    if len(nb) >= 8 and len(mb) >= 5:
        print(f"    Shell [{d0:3d},{d1:3d}) pc: Newton N={len(nb):3d} med={nb['v_tilde'].median():.3f} | Low-g N={len(mb):3d} med={mb['v_tilde'].median():.3f} | boost={mb['v_tilde'].median()/nb['v_tilde'].median():.3f}")

print(f"\nALL UNIFIED TRACKS 2/4/5 COMPLETE in {time.time()-t_start:.1f}s!")
