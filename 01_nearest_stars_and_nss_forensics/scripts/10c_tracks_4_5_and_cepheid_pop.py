import os, time
import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import cKDTree
import sys
sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\scripts")
from gaia_cdn_fast import fetch_ids_fast, get_table_index, fetch_regions_fast

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
t0 = time.time()

# =====================================================================================
# 1. SHARED 18 SMALLEST SINGLE-FILE GaiaSource REGIONS (~3M STARS -> ~35s!)
#    Powers BOTH Track 5 (AGB/Mira Convection Cells) & Track 4 (Wide-Binary Newton vs MOND)!
# =====================================================================================
_, gs_files = get_table_index("Gaia/gdr4/GaiaSource")
_, lpv_files = get_table_index("Gaia/gdr4/Variability/VariLongPeriodVariable")
lpv_regs = set(x[0] for x in lpv_files)
reg_sz = {}
for reg, rel, sz in gs_files:
    reg_sz.setdefault(reg, []).append(sz)
s1 = sorted([(sum(v), reg) for reg, v in reg_sz.items() if len(v) == 1 and reg in lpv_regs])
sel_regs = [reg for _, reg in s1[:18]]
print(f"[{time.time()-t0:.1f}s] Fetching 18 smallest single-file GaiaSource regions (mean {np.mean([x[0] for x in s1[:18]])/1e6:.1f} MB)...")

cols_gs = [
    "source_id", "ra", "dec", "parallax", "parallax_error",
    "pmra", "pmra_error", "pmdec", "pmdec_error",
    "phot_g_mean_mag", "bp_rp", "ruwe", "astrometric_excess_noise",
    "ipd_frac_multi_peak"
]
gs = fetch_regions_fast("Gaia/gdr4/GaiaSource", sel_regs, columns=cols_gs, max_workers=10)
print(f"[{time.time()-t0:.1f}s] Fetched {len(gs)} GaiaSource stars across 18 regions!")

# Collect ALL DR4 NSS veto IDs across those 18 tiny regions (~3s!)
veto_ids = set(gs.loc[gs["ruwe"].isna(), "source_id"].astype(int)) # In DR4, ruwe=NaN indicates NSS/VIM adoption!
for nss_tbl in [
    "Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit",
    "Gaia/gdr4/Non-single_stars/NssMultipleOrbits",
    "Gaia/gdr4/Non-single_stars/NssAccelerationAstro",
    "Gaia/gdr4/Non-single_stars/NssVimFl",
]:
    d_v = fetch_regions_fast(nss_tbl, sel_regs, columns=["source_id"], max_workers=10)
    if len(d_v) > 0:
        veto_ids |= set(d_v["source_id"].astype(int))
d_rp = fetch_regions_fast("Gaia/gdr4/Non-single_stars/NssResolvedPair", sel_regs, columns=["source_id", "source_id_secondary", "solution_type"], max_workers=10)
if len(d_rp) > 0:
    div = d_rp[d_rp["solution_type"].isin(["DiverseAcceleration", "DiverseJerk"])]
    veto_ids |= set(div["source_id"].astype(int)) | set(div["source_id_secondary"].astype(int))
print(f"[{time.time()-t0:.1f}s] Collected {len(veto_ids)} strict DR4 NSS/VIM/triple veto IDs in 18 regions.")

# =====================================================================================
# TRACK 5: GAIA DR4 MEASURING CONVECTION CELLS ON AGB / MIRA LPVs (CLAUDE H5 + CODEX H5)
# =====================================================================================
print("\n" + "="*85)
print("TRACK 5: GAIA DR4 AGB / MIRA CONVECTION CELLS (l_ph vs R, H_p + ICP DISTANCE SHELLS!)")
print("="*85)
lpv_df = fetch_regions_fast("Gaia/gdr4/Variability/VariLongPeriodVariable", sel_regs, max_workers=10)
print(f"Fetched {len(lpv_df)} VariLongPeriodVariable rows! cols={list(lpv_df.columns)}")
giants = gs[
    (gs["phot_g_mean_mag"] < 14.0) &
    (gs["bp_rp"] > 1.8) &
    (gs["parallax"] > 0.20) &
    (gs["parallax"] / gs["parallax_error"] > 5.0) &
    (gs["ipd_frac_multi_peak"].fillna(0) <= 2) &
    (~gs["source_id"].astype(int).isin(veto_ids))
].copy()
giants["M_G"] = giants["phot_g_mean_mag"] + 5.0 * np.log10(giants["parallax"] / 100.0)
giants["dist_kpc"] = 1.0 / giants["parallax"]
giants = giants[giants["M_G"] < 1.5].copy()

lpv_ids = set(lpv_df["source_id"].astype(int))
giants["is_lpv"] = giants["source_id"].astype(int).isin(lpv_ids)
freq_col = [c for c in lpv_df.columns if "freq" in c.lower()][0] if any("freq" in c.lower() for c in lpv_df.columns) else None
amp_col = [c for c in lpv_df.columns if "amp" in c.lower()][0] if any("amp" in c.lower() for c in lpv_df.columns) else None
merge_cols = ["source_id"] + ([freq_col] if freq_col else []) + ([amp_col] if amp_col else [])
giants = giants.merge(lpv_df[merge_cols].drop_duplicates("source_id"), on="source_id", how="left")
if freq_col:
    giants["period_d"] = np.where(giants[freq_col] > 0, 1.0 / giants[freq_col], np.nan)

lpvs = giants[giants["is_lpv"]].copy()
ctrls = giants[~giants["is_lpv"]].copy()
print(f"Clean Single Giants (G<14, bp_rp>1.8, M_G<1.5, plx/err>5, NSS=0): LPVs={len(lpvs)}, Non-var Controls={len(ctrls)}")

if len(lpvs) >= 25 and len(ctrls) >= 80:
    # Caliper 1-to-1 match on (G, bp_rp, log10(parallax)) -> exact match on apparent brightness, colour, AND distance/luminosity!
    Xc = np.column_stack([ctrls["phot_g_mean_mag"]/0.4, ctrls["bp_rp"]/0.15, np.log10(ctrls["parallax"])/0.12])
    Xl = np.column_stack([lpvs["phot_g_mean_mag"]/0.4, lpvs["bp_rp"]/0.15, np.log10(lpvs["parallax"])/0.12])
    tree_g = cKDTree(Xc)
    dists, idxs = tree_g.query(Xl, k=1)
    gm = dists < 2.0
    lpv_m = lpvs.iloc[gm].reset_index(drop=True)
    ctrl_m = ctrls.iloc[idxs[gm]].reset_index(drop=True)
    lpv_m["ctrl_aen"] = ctrl_m["astrometric_excess_noise"].values
    lpv_m["ctrl_ruwe"] = ctrl_m["ruwe"].values
    lpv_m["ctrl_g"] = ctrl_m["phot_g_mean_mag"].values
    lpv_m["ctrl_bprp"] = ctrl_m["bp_rp"].values
    lpv_m["excess_aen_mas"] = np.sqrt(np.maximum(0.0, lpv_m["astrometric_excess_noise"]**2 - lpv_m["ctrl_aen"]**2))
    lpv_m["l_ph_au"] = lpv_m["excess_aen_mas"] / lpv_m["parallax"]
    lpv_m["l_ph_raw_au"] = lpv_m["astrometric_excess_noise"] / lpv_m["parallax"]
    lpv_m["l_ph_ctrl_au"] = lpv_m["ctrl_aen"] / lpv_m["parallax"]
    # Estimate stellar radius R_est [R_sun] and pressure scale height proxy H_p ~ R^2 * Teff:
    # For M giants (bp_rp in 2..6), Teff ~ 3800 - 300*(bp_rp - 2.0) clipped [2400, 4200], BC_G ~ -0.7*(bp_rp - 1.5)
    teff = np.clip(3900.0 - 280.0 * (lpv_m["bp_rp"].values - 1.8), 2400.0, 4200.0)
    bc_g = -0.65 * np.maximum(lpv_m["bp_rp"].values - 1.5, 0.0)
    m_bol = lpv_m["M_G"].values + bc_g
    log_L = -0.4 * (m_bol - 4.74)
    log_R_au = 0.5 * log_L - 2.0 * np.log10(teff / 5772.0) - np.log10(215.032) # R in AU!
    lpv_m["R_est_au"] = 10.0**log_R_au
    lpv_m["log_R_au"] = log_R_au
    lpv_m["log_Hp_proxy"] = 2.0 * log_R_au + np.log10(teff / 3000.0) # H_p ~ R^2 * Teff / M!
    lpv_m["l_ph_over_R"] = lpv_m["l_ph_au"] / lpv_m["R_est_au"]
    lpv_m.to_parquet(os.path.join(DATA, "agb_lpv_convection_matched.parquet"))

    p_aen = stats.wilcoxon(lpv_m["astrometric_excess_noise"], lpv_m["ctrl_aen"]).pvalue
    p_ruwe = stats.wilcoxon(lpv_m["ruwe"], lpv_m["ctrl_ruwe"]).pvalue
    print(f"Tight caliper-matched LPV-Control pairs: N={len(lpv_m)} (med |dG|={(lpv_m['phot_g_mean_mag']-lpv_m['ctrl_g']).abs().median():.3f}, |d(BP-RP)|={(lpv_m['bp_rp']-lpv_m['ctrl_bprp']).abs().median():.3f})")
    print(f"  LPV med AEN  = {lpv_m['astrometric_excess_noise'].median():.4f} mas | Ctrl med AEN  = {lpv_m['ctrl_aen'].median():.4f} mas (Wilcoxon p={p_aen:.3e})")
    print(f"  LPV med RUWE = {lpv_m['ruwe'].median():.4f}     | Ctrl med RUWE = {lpv_m['ctrl_ruwe'].median():.4f}     (Wilcoxon p={p_ruwe:.3e})")
    print(f"  Physical photocentre jitter l_ph: med={lpv_m['l_ph_au'].median():.4f} AU, mean={lpv_m['l_ph_au'].mean():.4f} AU | med(l_ph / R_star) = {100*lpv_m['l_ph_over_R'].median():.1f}% of R_star (Chiavassa+2018 predicts 5-11%!)")

    pos = lpv_m[lpv_m["l_ph_au"] > 0.01].copy()
    print(f"\n  SCALING LAW (N_pos={len(pos)} with l_ph > 0.01 AU):")
    for col in ["M_G", "bp_rp", "log_R_au", "log_Hp_proxy", "period_d", "dist_kpc", "phot_g_mean_mag"]:
        if col in pos.columns and pos[col].notna().sum() > 20:
            m = pos[col].notna()
            rho, p = stats.spearmanr(pos.loc[m, col], pos.loc[m, "l_ph_au"])
            print(f"    Spearman(l_ph_au, {col:16s}): rho={rho:+.4f} (p={p:.3e})")
    # Log-log OLS slope of log10(l_ph_au) on log_R_au and log_Hp_proxy!
    if len(pos) > 30:
        sl_r = stats.linregress(pos["log_R_au"], np.log10(pos["l_ph_au"]))
        sl_h = stats.linregress(pos["log_Hp_proxy"], np.log10(pos["l_ph_au"]))
        print(f"    Log-log slope log(l_ph) vs log(R_star):   alpha = {sl_r.slope:+.3f} ± {sl_r.stderr:.3f} (r={sl_r.rvalue:+.3f}, p={sl_r.pvalue:.2e})")
        print(f"    Log-log slope log(l_ph) vs log(H_p):      alpha = {sl_h.slope:+.3f} ± {sl_h.stderr:.3f} (r={sl_h.rvalue:+.3f}, p={sl_h.pvalue:.2e})")

    # CLAUDE ICP KILL TEST: Distance-shell invariance at FIXED luminosity & colour!
    print("\n  CLAUDE ICP DISTANCE-SHELL INVARIANCE (fixed -2.5 < M_G < 0.0, bp_rp > 2.2):")
    band = lpv_m[(lpv_m["M_G"] > -2.5) & (lpv_m["M_G"] < 0.0) & (lpv_m["bp_rp"] > 2.2)].copy()
    for d0, d1 in [(0.3, 1.5), (1.5, 2.5), (2.5, 3.5), (3.5, 5.0)]:
        b = band[(band["dist_kpc"] >= d0) & (band["dist_kpc"] < d1)]
        if len(b) >= 10:
            print(f"    d [{d0:.1f},{d1:.1f}) kpc: N={len(b):4d} | med AEN_LPV={b['astrometric_excess_noise'].median():.4f} mas | med AEN_ctrl={b['ctrl_aen'].median():.4f} mas | med l_ph={b['l_ph_au'].median():.4f} AU | l_ph/R={100*b['l_ph_over_R'].median():.1f}%")
    if len(band) > 30:
        r_d, p_d = stats.spearmanr(band["dist_kpc"], band["l_ph_au"])
        r_a, p_a = stats.spearmanr(band["dist_kpc"], band["excess_aen_mas"])
        print(f"    >>> In fixed band (N={len(band)}): Spearman(excess_aen_mas, dist)={r_a:+.3f} (p={p_a:.2e}) | Spearman(l_ph_au, dist)={r_d:+.3f} (p={p_d:.2e})")

# =====================================================================================
# TRACK 4: CLEAN-ROOM WIDE-BINARY GRAVITY TEST (NEWTON vs MOND AT g_N < a0)
# =====================================================================================
print("\n" + "="*85)
print("TRACK 4: CLEAN-ROOM WIDE-BINARY GRAVITY TEST (NEWTON vs MOND AT g_N < a0, 18 REGIONS!)")
print("="*85)
near = gs[(gs["parallax"] > 4.0) & (gs["parallax"] / gs["parallax_error"] > 20.0) & (gs["phot_g_mean_mag"] < 17.5) & gs["bp_rp"].notna()].copy().reset_index(drop=True)
near["M_G"] = near["phot_g_mean_mag"] + 5.0 * np.log10(near["parallax"] / 100.0)
near["dist_pc"] = 1000.0 / near["parallax"]
mg_knots = np.array([1.5, 2.5, 3.5, 4.67, 5.8, 7.0, 8.5, 10.0, 11.5, 13.0, 14.5])
m_knots = np.array([2.05, 1.55, 1.25, 1.00, 0.84, 0.70, 0.56, 0.40, 0.24, 0.14, 0.09])
near["mass_est"] = np.interp(near["M_G"].values, mg_knots, m_knots)
is_ms = (~((near["M_G"] > 10.0) & (near["bp_rp"] < 1.5))) & (~((near["M_G"] < 2.5) & (near["bp_rp"] > 1.0))) & (near["M_G"] >= 2.0) & (near["M_G"] <= 14.0)
near["is_clean_single"] = (~near["source_id"].astype(int).isin(veto_ids)) & (near["ruwe"] < 1.20) & (near["ipd_frac_multi_peak"].fillna(0) <= 2) & (near["astrometric_excess_noise"].fillna(0) < 0.25) & is_ms

ra_r = np.deg2rad(near["ra"].values); dec_r = np.deg2rad(near["dec"].values)
xyz = np.column_stack([np.cos(dec_r)*np.cos(ra_r), np.cos(dec_r)*np.sin(ra_r), np.sin(dec_r)])
tree = cKDTree(xyz)
pairs = list(tree.query_pairs(r=0.004))

# Also run chance-alignment shifted-sky null (RA shifted by +0.5 deg)!
ra_s = np.deg2rad(near["ra"].values + 0.5)
xyz_s = np.column_stack([np.cos(dec_r)*np.cos(ra_s), np.cos(dec_r)*np.sin(ra_s), np.sin(dec_r)])
cand_null = tree.query_ball_point(xyz_s, r=0.004)
null_pairs = [(i, j) for i, js in enumerate(cand_null) for j in js if i < j]

def extract_pairs(pair_list, xyz_a, xyz_b):
    rows = []
    plx, plx_e = near["parallax"].values, near["parallax_error"].values
    pmra, pmra_e = near["pmra"].values, near["pmra_error"].values
    pmdec, pmdec_e = near["pmdec"].values, near["pmdec_error"].values
    m_v, clean_v, sid_v = near["mass_est"].values, near["is_clean_single"].values, near["source_id"].values
    for i, j in pair_list:
        if abs(plx[i] - plx[j]) > 3.0 * np.hypot(plx_e[i], plx_e[j]): continue
        p_m = 0.5 * (plx[i] + plx[j])
        sep_as = np.linalg.norm(xyz_a[i] - xyz_b[j]) * 206264.806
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
        rows.append({"sid1": int(sid_v[i]), "sid2": int(sid_v[j]), "dist_pc": 1000.0/p_m, "sep_as": sep_as, "sep_au": sep_au, "m_tot": m_tot, "v_rel": v_rel, "v_err": v_err, "v_tilde": v_rel/v_c, "v_err_frac": v_err/v_c, "g_N": 5.930e-3*m_tot/(sep_au**2), "both_clean": bool(clean_v[i] and clean_v[j])})
    return pd.DataFrame(rows)

df_wb = extract_pairs(pairs, xyz, xyz)
df_null = extract_pairs(null_pairs, xyz_s, xyz)
df_wb.to_parquet(os.path.join(DATA, "wide_binaries_dr4_18reg.parquet"))
print(f"Nearby stars (d<250pc, plx/err>20)={len(near)} -> Physical pairs={len(df_wb)} (both_clean={df_wb['both_clean'].sum() if len(df_wb)>0 else 0}) vs Shifted-sky chance alignments={len(df_null)} (clean={df_null['both_clean'].sum() if len(df_null)>0 else 0})!")

for lbl, sub in [
    ("RAW (before DR4 NSS/RUWE/IPD veto, v_tilde < 3)", df_wb[df_wb["v_tilde"] < 3.0]),
    ("CLEAN-ROOM (DR4 NSS+RUWE<1.2+IPD<=2+MS veto, v_tilde < 3)", df_wb[df_wb["both_clean"] & (df_wb["v_tilde"] < 3.0)]),
    ("ULTRA-CLEAN (CLEAN + v_err/v_c < 0.20, v_tilde < 3)", df_wb[df_wb["both_clean"] & (df_wb["v_tilde"] < 3.0) & (df_wb["v_err_frac"] < 0.20)]),
    ("BOUND-WINDOW (ULTRA-CLEAN, v_tilde < 2.0)", df_wb[df_wb["both_clean"] & (df_wb["v_tilde"] < 2.0) & (df_wb["v_err_frac"] < 0.20)]),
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

# ICP Distance-Shell invariance check (ULTRA-CLEAN, v_tilde < 2.5)
uc = df_wb[df_wb["both_clean"] & (df_wb["v_tilde"] < 2.5) & (df_wb["v_err_frac"] < 0.25)]
print("\n  CLAUDE ICP DISTANCE-SHELL INVARIANCE CHECK (ULTRA-CLEAN, v_tilde < 2.5):")
for d0, d1 in [(20, 120), (120, 180), (180, 250)]:
    nb = uc[(uc["dist_pc"]>=d0)&(uc["dist_pc"]<d1)&(uc["sep_au"]>=200)&(uc["sep_au"]<1500)]
    mb = uc[(uc["dist_pc"]>=d0)&(uc["dist_pc"]<d1)&(uc["sep_au"]>=4000)&(uc["sep_au"]<20000)]
    if len(nb) >= 8 and len(mb) >= 5:
        print(f"    Shell [{d0:3d},{d1:3d}) pc: Newton N={len(nb):3d} med={nb['v_tilde'].median():.3f} | Low-g N={len(mb):3d} med={mb['v_tilde'].median():.3f} | boost={mb['v_tilde'].median()/nb['v_tilde'].median():.3f}")

print(f"\nALL DONE in {time.time()-t0:.1f}s!")
