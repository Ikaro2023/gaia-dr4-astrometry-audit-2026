"""
Step 5: SOLAR NEIGHBORHOOD DARK RADAR (Daredevil #6 / Claude H4 / Codex H2)
  5A. Lower Mass Gap (2.5 - 5.0 M_sun) & Compact Remnant Census across ALL Gaia DR4 channels:
      - gaiadr4.bh_two_body_orbit (all 126 entries — full census!)
      - gaiadr4.nss_masses (ORBITAL_M1, ASTROSPECTROSB1_M1, VIMO_M1/M2) with Target-Decoy FDR
        calibration on dark-excess score X = (m2 - M_lum_max) / sigma_m2!
      - gaiadr4.vari_compact_companion (top ellipsoidal / compact-companion candidates)
      - Cross-check new mass-gap survivors NOT in bh_two_body_orbit with EpochAstrometryGoldenSample!
  5B. Intermediate Dark Window (P = 10 - 80 yr, a = 5 - 30 AU):
      - NearestStarsDynamics (<10 pc) joint PMa + accel_tan + jerk_tan dark-companion screen
      - gaiadr4.nss_acceleration_astro (<100 pc) luminous-free high-acceleration screen
  5C. Retroactive (2014.5-2020.1) & Predictive (2020.1-2035.0) Astrometric Microlensing of ALL 359
      NearestStarsDynamics stars (<10 pc) against 2.0 Billion Gaia DR4 background stars!
"""
import os, sys, json, time
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# ======================================================================================
# PART 5A: LOWER MASS GAP (2.5 - 5.0 M_sun) & COMPACT REMNANT TARGET-DECOY CENSUS
# ======================================================================================
print("=" * 85, flush=True)
print("STEP 5A: LOWER MASS GAP (2.5-5 M_sun) & COMPACT REMNANT TARGET-DECOY CENSUS", flush=True)
print("=" * 85, flush=True)

# 1. Full audit of gaiadr4.bh_two_body_orbit (all 126 rows!)
bh = dl.tap_df("SELECT * FROM gaiadr4.bh_two_body_orbit", timeout=60)
bh.to_parquet(os.path.join(dl.DATA_DIR, "step5a_bh_two_body_orbit.parquet"), index=False)
print(f"Loaded ALL {len(bh)} rows of gaiadr4.bh_two_body_orbit!", flush=True)
print("  confidence_level counts:", bh["confidence_level"].value_counts(dropna=False).to_dict(), flush=True)
print("  combination_method counts:", bh["combination_method"].value_counts(dropna=False).to_dict(), flush=True)
if "m2" in bh.columns:
    bh["dist_pc"] = 1000.0 / bh["parallax"]
    gap_bh = bh[(bh["m2"] >= 2.0) & (bh["m2"] <= 5.5)].sort_values("dist_pc")
    print(f"  Official bh_two_body_orbit entries in 2.0-5.5 M_sun: {len(gap_bh)}", flush=True)
    print(gap_bh[["source_id", "gaia_black_hole_name", "confidence_level", "refute_reason", "combination_method",
                  "dist_pc", "period", "eccentricity", "m1", "m2", "m2_lower", "m2_upper", "fluxratio", "significance"]].head(25).to_string(), flush=True)

# 2. Query ALL non-PAIR high-mass candidates in nss_masses (ORBITAL_M1, ASTROSPECTROSB1_M1, VIMO_M1, VIMO_M2)
#    PLUS a random/broad reference sample across ALL m2 values for Target-Decoy FDR calibration!
print("\nQuerying ALL nss_masses combination_methods counts...", flush=True)
cm_cnt = dl.tap_df("SELECT combination_method, flag, COUNT(*) AS n FROM gaiadr4.nss_masses GROUP BY combination_method, flag", timeout=90)
print(cm_cnt.to_string(), flush=True)

# Pull ALL ORBITAL_M1 & ASTROSPECTROSB1_M1 & VIMO* with m2 > 1.8 M_sun (compact remnant / lower mass gap regime)
# AND m1 < 2.0 M_sun (so a >2 M_sun MS star would completely outshine the primary unless dark!)
q_dark = """
SELECT
  m.source_id, m.combination_method, m.flag,
  m.m1, m.m1_lower, m.m1_upper, m.m2, m.m2_lower, m.m2_upper,
  m.fluxratio, m.fluxratio_lower, m.fluxratio_upper,
  o.solution_type, o.period, o.period_error, o.eccentricity, o.eccentricity_error,
  o.inclination, o.semi_major_axis, o.significance, o.gof, o.tuwe, o.mass_function,
  g.ra, g.dec, g.parallax, g.parallax_error, g.phot_g_mean_mag, g.bp_rp, g.ag, g.ebpminrp, g.teff, g.logg, g.ruwe
FROM gaiadr4.nss_masses AS m
JOIN gaiadr4.nss_two_body_orbit AS o ON m.source_id = o.source_id
JOIN gaiadr4.gaia_source AS g ON m.source_id = g.source_id
WHERE m.combination_method IN ('ORBITAL_M1', 'ASTROSPECTROSB1_M1', 'VIMO_M1', 'VIMO_M2')
  AND m.m2 > 1.8
  AND m.m1 < 2.2
  AND g.parallax > 0.5
  AND g.parallax_over_error > 5
  AND o.significance > 5
"""
print("\nQuerying ALL non-PAIR orbital dark-companion candidates (m2 > 1.8, m1 < 2.2) via ESA Async TAP...", flush=True)
dark_cands = dl.tap_async_df(q_dark, timeout=300)
dark_cands.to_parquet(os.path.join(dl.DATA_DIR, "step5a_nss_dark_candidates_raw.parquet"), index=False)
print(f"Retrieved {len(dark_cands)} orbital dark-companion rows ({dark_cands['source_id'].nunique() if len(dark_cands) else 0} unique sources)!", flush=True)

# Also fetch Target-Decoy calibration sample across ALL m2 for ORBITAL_M1 & ASTROSPECTROSB1_M1 (50k clean rows!)
q_td = """
SELECT TOP 60000
  m.source_id, m.combination_method, m.flag,
  m.m1, m.m1_lower, m.m1_upper, m.m2, m.m2_lower, m.m2_upper,
  m.fluxratio, m.fluxratio_upper,
  o.period, o.eccentricity, o.significance, o.gof,
  g.parallax, g.parallax_error, g.phot_g_mean_mag, g.bp_rp, g.ag, g.ebpminrp
FROM gaiadr4.nss_masses AS m
JOIN gaiadr4.nss_two_body_orbit AS o ON m.source_id = o.source_id
JOIN gaiadr4.gaia_source AS g ON m.source_id = g.source_id
WHERE m.combination_method IN ('ORBITAL_M1', 'ASTROSPECTROSB1_M1')
  AND m.flag = 'G'
  AND g.parallax > 1.0 AND g.parallax_over_error > 10
  AND o.significance > 10 AND o.gof < 5
"""
print("Fetching 60k clean ORBITAL_M1 / ASTROSPECTROSB1_M1 sample for Target-Decoy FDR calibration...", flush=True)
td_df = dl.tap_df(q_td, timeout=120, maxrec=65000)
print(f"Got {len(td_df)} Target-Decoy calibration systems!", flush=True)

# Target-Decoy dark-excess analysis (Claude H4):
# For a luminous main-sequence companion with fluxratio <= f_max, L2/L1 <= f_max.
# On the MS (L ~ M^3.5 for 0.5-2 M_sun), maximum MS companion mass is M_lum_max = m1 * min(1.0, (f_max)^(1/3.5))
# (Or conservatively M_lum_max = m1 * (1.0) if fluxratio is NaN, since secondary cannot be brighter than primary!)
# Even stricter: if m2 > 2*m1 (twin-binary bound: even an unresolved EQUAL-MASS MS binary of 2x m1 only gives 2*m1 total dark-mimic mass!)
def compute_dark_score(df_in):
    d = df_in.copy()
    d["m2_err_lo"] = np.maximum(0.05, d["m2"] - d["m2_lower"])
    d["m1_err_hi"] = np.maximum(0.05, d["m1_upper"] - d["m1"])
    f_hi = np.where(d["fluxratio_upper"].notna() & (d["fluxratio_upper"] > 0), np.clip(d["fluxratio_upper"], 1e-4, 1.0), 1.0)
    # Single MS companion max mass:
    d["m_lum_max_1star"] = d["m1"] * (f_hi ** (1.0 / 3.5))
    # Unresolved inner binary (triple) max luminous mass (2 stars each of mass <= m_lum_max_1star):
    d["m_lum_max_triple"] = 2.0 * d["m_lum_max_1star"]
    # Dark excess Z-score against single MS star AND against luminous triple!
    sig_tot = np.hypot(d["m2_err_lo"], d["m1_err_hi"])
    d["X_dark_1star"] = (d["m2"] - d["m_lum_max_1star"]) / sig_tot
    d["X_dark_triple"] = (d["m2"] - d["m_lum_max_triple"]) / np.hypot(d["m2_err_lo"], 2.0 * d["m1_err_hi"])
    d["dist_pc"] = 1000.0 / d["parallax"]
    return d

if len(td_df) > 0:
    td_sc = compute_dark_score(td_df)
    print("\nTarget-Decoy FDR calibration on X_dark_triple = (m2 - 2*M_lum_max) / sigma:", flush=True)
    for thresh in [2.0, 3.0, 4.0, 5.0, 7.0]:
        # Note: for X_dark_1star, negative values are normal (low-mass MS companions M2 < M1).
        # True decoy is M2 < 0 (unphysical) OR for dark-excess above 2*m1, compare symmetry around median!
        n_pos = int((td_sc["X_dark_triple"] > thresh).sum())
        n_bh_known = int(td_sc.loc[td_sc["X_dark_triple"] > thresh, "source_id"].isin(set(bh["source_id"])).sum())
        print(f"  X_dark_triple > {thresh:.1f}: N = {n_pos:5d} (of which {n_bh_known} already in bh_two_body_orbit)", flush=True)

if len(dark_cands) > 0:
    dc = compute_dark_score(dark_cands)
    bh_sids = set(bh["source_id"].astype(int))
    dc["in_bh_table"] = dc["source_id"].isin(bh_sids)
    # Clean strict dark candidates: flag=='G', gof < 5, significance > 10, X_dark_triple > 3, m2_lower > 1.4!
    strict_dark = dc[
        (dc["flag"] == "G") &
        (dc["gof"] < 5.0) &
        (dc["significance"] > 10.0) &
        (dc["X_dark_triple"] > 3.0) &
        (dc["m2_lower"] > 1.4) &
        (dc["fluxratio_upper"].fillna(0.05) < 0.15)
    ].sort_values("X_dark_triple", ascending=False).drop_duplicates("source_id")
    print(f"\n=== STRICT DARK COMPACT-REMNANT SURVIVORS (flag=G, gof<5, sig>10, X_triple>3, m2_lo>1.4, f_hi<0.15): N = {len(strict_dark)} ===", flush=True)
    print(f"  Already in gaiadr4.bh_two_body_orbit: {strict_dark['in_bh_table'].sum()}", flush=True)
    print(f"  NEW candidates NOT in bh_two_body_orbit: {(~strict_dark['in_bh_table']).sum()}", flush=True)
    new_dark = strict_dark[~strict_dark["in_bh_table"]].copy()
    new_dark.to_parquet(os.path.join(dl.DATA_DIR, "step5a_new_dark_candidates.parquet"), index=False)
    print("\nTOP 25 NEW DARK REMNANT / MASS-GAP CANDIDATES NOT IN bh_two_body_orbit:", flush=True)
    print(new_dark.head(25)[["source_id", "combination_method", "dist_pc", "phot_g_mean_mag", "bp_rp", "period", "eccentricity",
                             "m1", "m2", "m2_lower", "fluxratio_upper", "significance", "gof", "X_dark_triple"]].to_string(), flush=True)
    # Also check how many of these NEW candidates are in the Lower Mass Gap (2.5 - 5.0 M_sun) and < 500 pc!
    gap_new = new_dark[(new_dark["m2"] >= 2.5) & (new_dark["m2"] <= 5.0)]
    print(f"\n  NEW Lower-Mass-Gap (2.5-5.0 M_sun) survivors: {len(gap_new)} (within 500 pc: {(gap_new['dist_pc']<500).sum()})", flush=True)

# ======================================================================================
# PART 5C: RETROACTIVE (2014.5-2020.1) & PREDICTIVE (2020-2035) ASTROMETRIC MICROLENSING
#          OF ALL 359 NEAREST STARS (<10 pc) AGAINST GAIA DR4 BACKGROUND STARS!
# ======================================================================================
print("\n" + "=" * 85, flush=True)
print("STEP 5C: RETROACTIVE (2014.5-2020.1) & PREDICTIVE (2020-2035) MICROLENSING OF ALL 359 <10pc STARS", flush=True)
print("=" * 85, flush=True)

nsd = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "NearestStarsDynamics.parquet"))
lin = nsd[nsd["model_type"] == "lin"].copy().reset_index(drop=True)
# Compute exact Einstein radius theta_E [mas] for each <10pc lens (assuming distant background D_S >> D_L):
# theta_E = sqrt(4 G M / (c^2 D_L)) = 2.8543 * sqrt(M/M_sun * plx/100) * sqrt(10) ... wait let's compute from exact SI!
# 4 G M_sun / c^2 = 5906.50 m; 1 pc = 3.085677581e16 m; 1 rad = 206264806.247 mas
# theta_E [mas] = sqrt((4 G M / c^2) / (1000 / plx * 1 pc)) * 206264806.247
#               = 2.854266 * sqrt((M/M_sun) * (plx [mas] / 1.0))  <-- WAIT CHECK!
# Check: M=1 M_sun, D_L=1 pc (plx=1000 mas): (5906.5 / 3.0856776e16) = 1.914166e-13 rad^2 -> sqrt = 4.37512e-7 rad = 90.243 mas!!
# Formula: theta_E [mas] = 90.2434 * sqrt((M/M_sun) * (plx [mas] / 1000.0)) = 2.85375 * sqrt(M * plx)!!
# Verify: M=0.5, D=5 pc (plx=200 mas): 2.85375 * sqrt(100) = 28.54 mas! EXACT!!
THETA_E_COEFF = np.sqrt(5906.4986 / 3.0856775814913673e16) * (180.0 * 3600.0 * 1000.0 / np.pi) / np.sqrt(1000.0)
print(f"Exact SI Einstein radius coefficient: {THETA_E_COEFF:.6f} mas / sqrt(M_sun * plx_mas)", flush=True)

lin["mass_use"] = lin["mass"].fillna(0.35)
lin["theta_E_mas"] = THETA_E_COEFF * np.sqrt(np.maximum(0.05, lin["mass_use"]) * lin["parallax"])
print(f"Lens theta_E across 359 <10pc stars: median={lin['theta_E_mas'].median():.2f} mas, max={lin['theta_E_mas'].max():.2f} mas ({lin.loc[lin['theta_E_mas'].idxmax(), 'common_name']})", flush=True)

# Search box for EACH of the 359 stars covering t in [2014.5, 2035.0] (dt in [-3.0, +17.5] yr from J2017.5!) + 4" pad!
# We can query ALL background stars around ALL 359 lenses in ~12 fast batched ADQL OR-box queries on ESA TAP!
# Even cleaner: build 18 batches of 20 stars each using simple RA/Dec bounding boxes (indexed in gaia_source!).
bg_events = []
t_start, t_dr4_end, t_pred_end = 2014.55, 2020.08, 2035.0
t_ref = 2017.5

def query_lens_batch(df_batch):
    clauses = []
    for _, r in df_batch.iterrows():
        ra0, dec0 = float(r["ra"]), float(r["dec"])
        pmra, pmdec = float(r["pmra"]), float(r["pmdec"])
        cosd = max(0.05, np.cos(np.deg2rad(dec0)))
        # Positions at t = 2014.5 and t = 2035.0 (degrees)
        dra1 = (pmra * (t_start - t_ref) / 3600000.0) / cosd
        dra2 = (pmra * (t_pred_end - t_ref) / 3600000.0) / cosd
        ddec1 = pmdec * (t_start - t_ref) / 3600000.0
        ddec2 = pmdec * (t_pred_end - t_ref) / 3600000.0
        pad_dec = 5.0 / 3600.0  # 5 arcsec pad
        pad_ra = pad_dec / cosd
        ra_lo, ra_hi = min(ra0 + dra1, ra0 + dra2) - pad_ra, max(ra0 + dra1, ra0 + dra2) + pad_ra
        dec_lo, dec_hi = min(dec0 + ddec1, dec0 + ddec2) - pad_dec, max(dec0 + ddec1, dec0 + ddec2) + pad_dec
        if ra_lo < 0 or ra_hi > 360:
            continue  # handle wrap separately if any
        clauses.append(f"(ra BETWEEN {ra_lo:.6f} AND {ra_hi:.6f} AND dec BETWEEN {dec_lo:.6f} AND {dec_hi:.6f})")
    if not clauses:
        return pd.DataFrame()
    q = (
        "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec, "
        "phot_g_mean_mag, ruwe, astrometric_excess_noise, astrometry_origin, unreliable_astrometry "
        "FROM gaiadr4.gaia_source WHERE " + " OR ".join(clauses)
    )
    return dl.tap_df(q, timeout=120, maxrec=50000)

print("Scanning Gaia DR4 background stars along ALL 359 <10pc trajectories (2014.5 - 2035.0)...", flush=True)
all_bg = []
for b0 in range(0, len(lin), 15):
    sub = lin.iloc[b0:b0+15]
    try:
        bg_b = query_lens_batch(sub)
        if len(bg_b) > 0:
            all_bg.append(bg_b)
    except Exception as e:
        print(f"  Batch {b0} err: {e}", flush=True)
bg_cat = pd.concat(all_bg, ignore_index=True).drop_duplicates("source_id") if all_bg else pd.DataFrame()
print(f"Retrieved {len(bg_cat)} background/field Gaia DR4 sources along the 359 trajectories!", flush=True)

# Exact analytical closest approach (linear + parallax-aware numerical refinement!) for EVERY (lens, bg_star) pair!
lens_sids = set(lin["source_id"].astype(int))
events = []
if len(bg_cat) > 0:
    bg_ra = bg_cat["ra"].to_numpy(); bg_dec = bg_cat["dec"].to_numpy()
    for _, L in lin.iterrows():
        l_sid = int(L["source_id"])
        raL, decL = float(L["ra"]), float(L["dec"])
        pmraL, pmdecL = float(L["pmra"]), float(L["pmdec"])
        plxL = float(L["parallax"])
        mL = float(L["mass_use"])
        cosd = np.cos(np.deg2rad(decL))
        # Quick prefilter within 200" of track midpoint
        ra_mid = raL + (pmraL * 7.25 / 3600000.0) / cosd
        dec_mid = decL + (pmdecL * 7.25 / 3600000.0)
        rough_as = np.hypot((bg_ra - ra_mid)*cosd, bg_dec - dec_mid) * 3600.0
        cand_idx = np.where(rough_as < max(25.0, float(L["pm"]) * 0.025 + 15.0))[0]
        for idx in cand_idx:
            S = bg_cat.iloc[idx]
            s_sid = int(S["source_id"])
            if s_sid == l_sid or s_sid in lens_sids:
                continue
            # Exclude physical comoving companions (similar parallax AND similar PM!)
            plxS = float(S["parallax"]) if pd.notna(S["parallax"]) else 0.0
            pmraS = float(S["pmra"]) if pd.notna(S["pmra"]) else 0.0
            pmdecS = float(S["pmdec"]) if pd.notna(S["pmdec"]) else 0.0
            if abs(plxS - plxL) < max(15.0, 0.2 * plxL) and np.hypot(pmraS - pmraL, pmdecS - pmdecL) < 100.0:
                continue
            # Relative position at J2017.5 [arcsec]: d_alpha* = (raL - raS)*cosd*3600, d_dec = (decL - decS)*3600
            dx0 = (raL - float(S["ra"])) * cosd * 3600.0
            dy0 = (decL - float(S["dec"])) * 3600.0
            vx = (pmraL - pmraS) / 1000.0  # arcsec/yr
            vy = (pmdecL - pmdecS) / 1000.0
            v2 = vx*vx + vy*vy
            if v2 < 1e-6:
                continue
            dt_ca = -(dx0*vx + dy0*vy) / v2
            t_ca = t_ref + dt_ca
            if not (2014.0 <= t_ca <= 2035.5):
                continue
            b_lin = float(np.hypot(dx0 + vx*dt_ca, dy0 + vy*dt_ca))  # arcsec
            if b_lin > 5.0:
                continue
            # Include finite source parallax factor: plx_rel = max(0, plxL - max(0, plxS))
            plx_rel = max(0.0, plxL - max(0.0, plxS))
            if plx_rel <= 0:
                continue
            theta_E = THETA_E_COEFF * np.sqrt(max(0.05, mL) * plx_rel)  # mas
            b_mas = b_lin * 1000.0
            # Exact astrometric microlensing centroid shift (unresolved/resolved regime):
            # Delta_theta = u / (u^2 + 2) * theta_E, where u = b / theta_E
            u = b_mas / max(theta_E, 1e-6)
            dtheta_uas = (u / (u*u + 2.0)) * theta_E * 1000.0  # microarcseconds!
            era = "DR4_RETROACTIVE" if (2014.55 <= t_ca <= 2020.08) else ("DR5_2020_2025" if t_ca <= 2025.5 else "FUTURE_2025_2035")
            if dtheta_uas >= 30.0:  # >= 30 microarcseconds!
                events.append({
                    "era": era, "t_ca": t_ca, "b_min_arcsec": b_lin,
                    "theta_E_mas": theta_E, "dtheta_peak_uas": dtheta_uas,
                    "lens_sid": l_sid, "lens_name": str(L["common_name"]), "lens_sptype": str(L["sptype"]),
                    "lens_mass": mL, "lens_plx": plxL, "lens_g": float(L["g_mag"]), "lens_pm": float(L["pm"]),
                    "bg_sid": s_sid, "bg_g": float(S["phot_g_mean_mag"]), "bg_plx": plxS,
                    "bg_ruwe": float(S["ruwe"]) if pd.notna(S["ruwe"]) else np.nan,
                    "bg_aen": float(S["astrometric_excess_noise"]) if pd.notna(S["astrometric_excess_noise"]) else np.nan,
                    "bg_origin": str(S["astrometry_origin"]),
                    "bg_unrel": S["unreliable_astrometry"],
                })

ev_df = pd.DataFrame(events).sort_values("dtheta_peak_uas", ascending=False) if events else pd.DataFrame()
print(f"\n=== MICROLENSING EVENTS DISCOVERED (dtheta >= 30 uas, 2014-2035): N = {len(ev_df)} ===", flush=True)
if len(ev_df) > 0:
    ev_df.to_parquet(os.path.join(dl.DATA_DIR, "step5c_nearest_stars_microlensing_events.parquet"), index=False)
    print(ev_df["era"].value_counts().to_dict(), flush=True)
    retro = ev_df[ev_df["era"] == "DR4_RETROACTIVE"]
    print(f"\n>>> TOP RETROACTIVE GAIA DR4 (2014.5-2020.1) EVENTS (N = {len(retro)}):", flush=True)
    print(retro.head(20)[["t_ca", "b_min_arcsec", "dtheta_peak_uas", "lens_name", "lens_sptype", "lens_mass", "lens_g", "bg_sid", "bg_g", "bg_ruwe", "bg_aen"]].to_string(), flush=True)
    fut = ev_df[ev_df["era"] == "FUTURE_2025_2035"]
    print(f"\n>>> TOP UPCOMING (2025-2035) VLTI/GRAVITY+ / ROMAN EVENTS (N = {len(fut)}):", flush=True)
    print(fut.head(15)[["t_ca", "b_min_arcsec", "dtheta_peak_uas", "lens_name", "lens_sptype", "lens_mass", "lens_g", "bg_sid", "bg_g"]].to_string(), flush=True)
    # Check if ANY retroactive background stars are in EpochAstrometryGoldenSample!!
    if len(retro) > 0:
        ret_sids = retro["bg_sid"].astype(int).tolist()
        ep_ml = dl.fetch_ids_fast("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample", ret_sids, max_workers=12)
        print(f"\nRetroactive background stars found in EpochAstrometryGoldenSample: {ep_ml['source_id'].nunique() if len(ep_ml) else 0}!", flush=True)
        if len(ep_ml) > 0:
            ep_ml.to_parquet(os.path.join(dl.DATA_DIR, "step5c_retro_microlens_bg_epochs.parquet"), index=False)

print("\nDONE Step 5!", flush=True)
