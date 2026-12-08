import os
import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import cKDTree
import sys
sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\scripts")
from gaia_cdn_fast import get_table_index, fetch_regions_fast

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"

print("="*85)
print("TRACK 4: CLEAN-ROOM WIDE-BINARY GRAVITY TEST (NEWTON vs MOND AT g_N < a0)")
print("         WITH FULL GAIA DR4 NSS + RUWE + IPD MULTIPLICITY VETOES + ICP DISTANCE SHELLS!")
print("="*85)

# Pick 30 smallest high-latitude GaiaSource regions (20-55 MB total shard size -> ~2.5 MB read over HTTP Range!)
_, gs_files = get_table_index("Gaia/gdr4/GaiaSource")
reg_sz = {}
for reg, rel, sz in gs_files:
    reg_sz.setdefault(reg, []).append(sz)
small_regs = sorted([reg for reg, szs in reg_sz.items() if len(szs) == 1 and 40_000_000 <= szs[0] <= 85_000_000])
sel_regs = small_regs[::max(1, len(small_regs)//20)][:20]
print(f"Selected {len(sel_regs)} low-crowding high-latitude GaiaSource regions (40-85 MB shards, column-pruned via HTTP Range!)...")

cols_gs = [
    "source_id", "ra", "dec", "parallax", "parallax_error",
    "pmra", "pmra_error", "pmdec", "pmdec_error",
    "phot_g_mean_mag", "bp_rp", "ruwe", "astrometric_excess_noise",
    "ipd_frac_multi_peak", "non_single_star"
]
gs = fetch_regions_fast("Gaia/gdr4/GaiaSource", sel_regs, columns=cols_gs, max_workers=12)
print(f"Fetched {len(gs)} stars across 30 regions.")

# Filter nearby volume (d < 250 pc -> parallax > 4.0 mas, plx/err > 20, G < 17.5, valid bp_rp)
near = gs[
    (gs["parallax"] > 4.0) &
    (gs["parallax"] / gs["parallax_error"] > 20.0) &
    (gs["phot_g_mean_mag"] < 17.5) &
    gs["bp_rp"].notna()
].copy().reset_index(drop=True)
near["M_G"] = near["phot_g_mean_mag"] + 5.0 * np.log10(near["parallax"] / 100.0)
near["dist_pc"] = 1000.0 / near["parallax"]
print(f"Nearby clean pool (d < 250 pc, plx/err > 20, G < 17.5): N={len(near)} stars")

# Also fetch ALL DR4 NSS tables in those exact 30 regions for STRICT MULTIPLICITY VETO!
veto_ids = set(near.loc[near["non_single_star"].fillna(0) != 0, "source_id"].astype(int))
for nss_tbl in [
    "Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit",
    "Gaia/gdr4/Non-single_stars/NssMultipleOrbits",
    "Gaia/gdr4/Non-single_stars/NssAccelerationAstro",
]:
    d_v = fetch_regions_fast(nss_tbl, sel_regs, columns=["source_id"], max_workers=12)
    if len(d_v) > 0:
        veto_ids |= set(d_v["source_id"].astype(int))
# Also fetch NssResolvedPair Diverse* (inner triples!) as veto!
d_rp = fetch_regions_fast("Gaia/gdr4/Non-single_stars/NssResolvedPair", sel_regs, columns=["source_id", "source_id_secondary", "solution_type"], max_workers=12)
if len(d_rp) > 0:
    div = d_rp[d_rp["solution_type"].isin(["DiverseAcceleration", "DiverseJerk"])]
    veto_ids |= set(div["source_id"].astype(int)) | set(div["source_id_secondary"].astype(int))
print(f"Total DR4 NSS/triple veto IDs collected in 30 regions: {len(veto_ids)}")

# Main-sequence stellar mass calibration from M_G (Pecaut & Mamajek 2013 + Mann+2019 piecewise log-linear fit, M_G in [2.5, 13.5])
# Anchors: (M_G, M/Msun): (2.5, 1.55), (3.5, 1.25), (4.67, 1.00), (5.8, 0.84), (7.0, 0.70), (8.5, 0.56), (10.0, 0.40), (11.5, 0.24), (13.0, 0.14), (14.5, 0.09)
mg_knots = np.array([1.5, 2.5, 3.5, 4.67, 5.8, 7.0, 8.5, 10.0, 11.5, 13.0, 14.5])
m_knots = np.array([2.05, 1.55, 1.25, 1.00, 0.84, 0.70, 0.56, 0.40, 0.24, 0.14, 0.09])
near["mass_est"] = np.interp(near["M_G"].values, mg_knots, m_knots)
# Main-sequence band check: remove WDs (M_G > 10 & bp_rp < 1.5) and evolved giants (M_G < 2.0 & bp_rp > 1.0)
is_ms = (~((near["M_G"] > 10.0) & (near["bp_rp"] < 1.5))) & (~((near["M_G"] < 2.5) & (near["bp_rp"] > 1.0))) & (near["M_G"] >= 2.0) & (near["M_G"] <= 14.0)
near["is_ms"] = is_ms
near["is_clean_single"] = (
    (~near["source_id"].astype(int).isin(veto_ids)) &
    (near["ruwe"] < 1.20) &
    (near["ipd_frac_multi_peak"].fillna(0) <= 2) &
    (near["astrometric_excess_noise"].fillna(0) < 0.25) &
    near["is_ms"]
)
print(f"Stars passing strict DR4 single-star MS veto: {near['is_clean_single'].sum()} / {len(near)} ({100*near['is_clean_single'].mean():.1f}%)")

# Build 3D unit-sphere KDTree to find ALL pairs within 30,000 AU (at d=50 pc that is 600" = 0.167 deg -> 0.003 rad!)
ra_r = np.deg2rad(near["ra"].values)
dec_r = np.deg2rad(near["dec"].values)
xyz = np.column_stack([np.cos(dec_r)*np.cos(ra_r), np.cos(dec_r)*np.sin(ra_r), np.sin(dec_r)])
tree = cKDTree(xyz)

def find_pairs(df_stars, xyz_arr, shift_deg=0.0):
    if shift_deg != 0.0:
        # Chance-alignment control: shift RA by shift_deg for half or query shifted coordinates!
        ra_s = np.deg2rad(df_stars["ra"].values + shift_deg)
        dec_s = np.deg2rad(df_stars["dec"].values)
        xyz_q = np.column_stack([np.cos(dec_s)*np.cos(ra_s), np.cos(dec_s)*np.sin(ra_s), np.sin(dec_s)])
        t_ref = cKDTree(xyz_arr)
        cand = t_ref.query_ball_point(xyz_q, r=0.004)
        pairs = [(i, j) for i, js in enumerate(cand) for j in js if i < j]
    else:
        pairs = list(tree.query_pairs(r=0.004)) # up to 0.23 deg ~ 30,000 AU at 36 pc
    rows = []
    plx = df_stars["parallax"].values
    plx_e = df_stars["parallax_error"].values
    pmra = df_stars["pmra"].values; pmra_e = df_stars["pmra_error"].values
    pmdec = df_stars["pmdec"].values; pmdec_e = df_stars["pmdec_error"].values
    ra_v = df_stars["ra"].values; dec_v = df_stars["dec"].values
    m_v = df_stars["mass_est"].values
    clean_v = df_stars["is_clean_single"].values
    sid_v = df_stars["source_id"].values
    g_v = df_stars["phot_g_mean_mag"].values
    for i, j in pairs:
        # Consistent parallax (3 sigma)
        sig_p = np.hypot(plx_e[i], plx_e[j])
        if abs(plx[i] - plx[j]) > 3.0 * sig_p:
            continue
        p_mean = 0.5 * (plx[i] + plx[j])
        # Angular separation in arcsec
        if shift_deg == 0.0:
            ang_rad = np.linalg.norm(xyz_arr[i] - xyz_arr[j])
        else:
            ang_rad = np.linalg.norm(xyz_q[i] - xyz_arr[j])
        sep_arcsec = ang_rad * 206264.806
        if sep_arcsec < 1.0:
            continue
        sep_au = sep_arcsec * (1000.0 / p_mean)
        if sep_au < 200.0 or sep_au > 25000.0:
            continue
        # Relative PM and velocity (including perspective correction is negligible at <0.2 deg, ~1e-3 km/s!)
        dpm_ra = pmra[i] - pmra[j]
        dpm_dec = pmdec[i] - pmdec[j]
        dpm = np.hypot(dpm_ra, dpm_dec)
        # Error on dpm
        dpm_e = np.sqrt((dpm_ra**2*(pmra_e[i]**2+pmra_e[j]**2) + dpm_dec**2*(pmdec_e[i]**2+pmdec_e[j]**2)) / max(dpm**2, 1e-12))
        v_rel = 4.74047 * dpm / p_mean
        v_err = 4.74047 * dpm_e / p_mean
        if v_rel > 5.0:
            continue
        m_tot = m_v[i] + m_v[j]
        v_circ = 29.7847 * np.sqrt(m_tot / sep_au) # km/s
        v_tilde = v_rel / v_circ
        # Newtonian acceleration g_N [m/s^2] = G * M_tot / s^2 = 5.930e-3 * m_tot / sep_au^2
        g_N = 5.930e-3 * m_tot / (sep_au**2)
        rows.append({
            "sid1": int(sid_v[i]), "sid2": int(sid_v[j]),
            "dist_pc": 1000.0 / p_mean, "sep_arcsec": sep_arcsec, "sep_au": sep_au,
            "m_tot": m_tot, "v_rel": v_rel, "v_err": v_err, "v_tilde": v_tilde, "g_N": g_N,
            "both_clean": bool(clean_v[i] and clean_v[j]), "g1": g_v[i], "g2": g_v[j]
        })
    return pd.DataFrame(rows)

df_wb = find_pairs(near, xyz, shift_deg=0.0)
df_null = find_pairs(near, xyz, shift_deg=0.5) # Shifted sky chance-alignment control!
print(f"\nFound {len(df_wb)} wide-binary candidates (sep 200-25,000 AU, d<250pc, v<5 km/s) vs {len(df_null)} shifted-sky chance alignments!")
df_wb.to_parquet(os.path.join(DATA, "wide_binaries_dr4_30reg.parquet"))

# Compare RAW (unvetoed!) vs CLEAN-ROOM (DR4 NSS + RUWE + IPD vetoed!)
for lbl, sub in [
    ("RAW (before DR4 NSS/RUWE/IPD veto, v_tilde < 3)", df_wb[df_wb["v_tilde"] < 3.0]),
    ("CLEAN-ROOM (DR4 NSS+RUWE<1.2+IPD<=2+MS veto, v_tilde < 3)", df_wb[df_wb["both_clean"] & (df_wb["v_tilde"] < 3.0)]),
    ("ULTRA-CLEAN (CLEAN + v_err/v_circ < 0.15, v_tilde < 3)", df_wb[df_wb["both_clean"] & (df_wb["v_tilde"] < 3.0) & (df_wb["v_err"] / (29.7847*np.sqrt(df_wb["m_tot"]/df_wb["sep_au"])) < 0.15)]),
]:
    print(f"\n--- {lbl} (N={len(sub)}) ---")
    bins = [(200, 1000, "Newtonian ctrl"), (1000, 2500, "High-g Newton"), (2500, 6000, "Transition"), (6000, 20000, "Deep MOND g<a0")]
    ctrl_vals = None
    for s0, s1, blbl in bins:
        b = sub[(sub["sep_au"] >= s0) & (sub["sep_au"] < s1)]
        if len(b) < 10: continue
        med = b["v_tilde"].median()
        # Bootstrap 1-sigma SE on median
        rng = np.random.default_rng(123)
        b_meds = np.median(rng.choice(b["v_tilde"].values, size=(1000, len(b)), replace=True), axis=1)
        se = np.std(b_meds)
        g_med = b["g_N"].median()
        f_gt_sqrt2 = (b["v_tilde"] > np.sqrt(2)).mean()
        if s0 == 200:
            ctrl_vals = b["v_tilde"].values
            ratio_str = "1.000 (ref)"
            p_mw = np.nan
        else:
            ratio = med / np.median(ctrl_vals) if ctrl_vals is not None else np.nan
            p_mw = stats.mannwhitneyu(b["v_tilde"], ctrl_vals).pvalue if ctrl_vals is not None else np.nan
            ratio_str = f"{ratio:.3f} (MW p={p_mw:.2e})"
        print(f"  [{s0:5d},{s1:5d}) AU ({blbl:14s}): N={len(b):4d} | med g_N={g_med:.2e} | med v_tilde={med:.4f}±{se:.4f} | boost={ratio_str} | f(v>sqrt2)={f_gt_sqrt2:.3f}")

# ICP DISTANCE-SHELL CHECK on ULTRA-CLEAN Deep MOND bin (s in [5000, 20000] AU) vs Newtonian bin (s in [200, 1500] AU)!
uc = df_wb[df_wb["both_clean"] & (df_wb["v_tilde"] < 3.0) & (df_wb["v_err"] / (29.7847*np.sqrt(df_wb["m_tot"]/df_wb["sep_au"])) < 0.20)].copy()
print("\n--- CLAUDE ICP DISTANCE-SHELL INVARIANCE CHECK (ULTRA-CLEAN) ---")
for d0, d1 in [(20, 120), (120, 180), (180, 250)]:
    n_bin = uc[(uc["dist_pc"] >= d0) & (uc["dist_pc"] < d1) & (uc["sep_au"] >= 200) & (uc["sep_au"] < 1500)]
    m_bin = uc[(uc["dist_pc"] >= d0) & (uc["dist_pc"] < d1) & (uc["sep_au"] >= 4000) & (uc["sep_au"] < 20000)]
    if len(n_bin) >= 10 and len(m_bin) >= 5:
        print(f"  Shell [{d0:3d}, {d1:3d}) pc: Newton N={len(n_bin):3d} med={n_bin['v_tilde'].median():.3f} | Low-g N={len(m_bin):3d} med={m_bin['v_tilde'].median():.3f} | ratio={m_bin['v_tilde'].median()/n_bin['v_tilde'].median():.3f}")
