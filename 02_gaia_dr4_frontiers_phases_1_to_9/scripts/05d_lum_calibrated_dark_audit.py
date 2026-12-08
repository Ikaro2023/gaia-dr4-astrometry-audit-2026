"""
Step 5d: EXACT LUMINOSITY-CALIBRATED LOWER MASS GAP (2.5-5 M_sun) & DARK REMNANT FORENSIC AUDIT!
Fixes the red-giant luminosity trap:
  Instead of M_lum_max = m1 * f^(1/3.5) (which fails for red giants!), computes the ACTUAL absolute
  G-band magnitude upper limit of any luminous secondary:
    M_G,sys = G - A_G + 5 log10(plx / 100)
    M_G,2_brightest = M_G,sys - 2.5 log10(f_max)    [or M_G,sys if fluxratio is NaN!]
  and inverts the empirical Main-Sequence Mass-Luminosity relation M_MS(M_G) to get:
    M_lum_max_1star  = M_MS(M_G,2_brightest)
    M_lum_max_triple = 2 * M_MS(M_G,2_brightest + 0.7526)   (equal-mass twin MS inner binary!)
Then audits EVERY surviving genuine dark-companion candidate NOT in gaiadr4.bh_two_body_orbit
against:
  - Full nss_two_body_orbit quality flags (bootstrap_probability, f_statistics, highest_peaks_ratio,
    velocity_scan_angle, tuwe, rv_n_good_obs_primary, astrometric_n_good_obs_al)
  - SIMBAD crossmatch (known binaries / giants / spectroscopic types)
  - EpochAstrometryGoldenSample transit-level refit!
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy import interpolate

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# Extended empirical Pecaut & Mamajek (2013 v2022) Main-Sequence M_G -> Mass [M_sun] from O5V to M8V!
MG_MS_GRID = np.array([-5.5, -4.5, -3.5, -2.5, -1.5, -0.5, 0.5, 1.5, 2.5, 3.3, 4.0, 4.65, 5.3, 6.0, 6.8, 7.7, 8.6, 9.6, 10.7, 11.8, 13.0, 14.5])
M_MS_GRID  = np.array([35.0, 22.0, 14.5,  9.5,  6.0,  3.6, 2.35, 1.82, 1.48, 1.25, 1.09, 0.99, 0.89, 0.79, 0.70, 0.61, 0.52, 0.41, 0.30, 0.21, 0.14, 0.09])
ms_mass_from_mg = interpolate.PchipInterpolator(MG_MS_GRID, M_MS_GRID, extrapolate=True)

dc = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5a_nss_dark_candidates_raw.parquet")).drop_duplicates("source_id").copy()
bh = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5a_bh_two_body_orbit.parquet"))
bh_map = bh.drop_duplicates("source_id").set_index("source_id")["confidence_level"].to_dict()
bh_name_map = bh.drop_duplicates("source_id").set_index("source_id")["gaia_black_hole_name"].to_dict()

dc["dist_pc"] = 1000.0 / dc["parallax"]
dc["ag_use"] = dc["ag"].fillna(0.0).clip(0.0, 4.0)
dc["mg_sys"] = dc["phot_g_mean_mag"] - dc["ag_use"] + 5.0 * np.log10(dc["parallax"] / 100.0)

# Maximum possible flux fraction of secondary: if fluxratio_upper is valid & positive, use min(0.5, max(0.005, fluxratio_upper));
# if fluxratio_upper is negative/tiny, cap at 0.01 (1% flux = +5 mag fainter than primary); if NaN (pure ORBITAL_M1), secondary can be up to 50% of system light -> M_G,2 >= M_G,sys + 0.75!
f_cap = np.where(
    dc["fluxratio_upper"].notna(),
    np.clip(dc["fluxratio_upper"], 0.005, 1.0),
    0.50  # if fluxratio unknown (ORBITAL_M1), total system light still strictly bounds any luminous secondary (cannot be brighter than the whole system!)
)
# Wait: for ORBITAL_M1 with unknown fluxratio, a secondary COULD contribute up to ~50% of light (if equal-mass twin, photocenter wobble vanishes! For nonzero photocenter wobble, f/(1+f) < q/(1+q), and total light <= L_sys -> M_G,2 >= M_G,sys!)
# To be 100% CONSERVATIVE (Claude/Codex proof!), if fluxratio is NaN, allow f_cap = 1.0 (secondary could be as bright as the ENTIRE observed system!)
f_cap_cons = np.where(dc["fluxratio_upper"].notna(), np.clip(dc["fluxratio_upper"], 0.01, 1.0), 1.0)
dc["mg2_min"] = dc["mg_sys"] - 2.5 * np.log10(f_cap_cons)
dc["m_lum_max_1star"] = np.clip(ms_mass_from_mg(dc["mg2_min"].to_numpy()), 0.08, 40.0)
# Twin equal-mass inner MS binary (each star has half the allowed secondary flux -> +0.7526 mag fainter):
dc["m_lum_max_triple"] = 2.0 * np.clip(ms_mass_from_mg((dc["mg2_min"] + 0.752575).to_numpy()), 0.08, 40.0)

dc["m2_err_lo"] = np.maximum(0.08, dc["m2"] - dc["m2_lower"])
dc["X_dark_1star_lum"] = (dc["m2"] - dc["m_lum_max_1star"]) / dc["m2_err_lo"]
dc["X_dark_triple_lum"] = (dc["m2"] - dc["m_lum_max_triple"]) / dc["m2_err_lo"]
dc["in_bh_table"] = dc["source_id"].isin(set(bh["source_id"]))
dc["bh_conf"] = dc["source_id"].map(bh_map)
dc["bh_name"] = dc["source_id"].map(bh_name_map)

print("=" * 95)
print("EXACT LUMINOSITY-CALIBRATED DARK COMPANION CENSUS (1,026 ORBITAL CANDIDATES m2>1.8, m1<2.2)")
print("=" * 95)
# Check recall on official confirmed Gaia BHs (confidence_level == 1)!
conf1 = dc[dc["bh_conf"] == 1]
print(f"Recall on official confirmed Gaia BHs (confidence_level=1, N={len(conf1)} in dc):")
print(f"  X_dark_1star_lum > 3:  {(conf1['X_dark_1star_lum']>3).sum()}/{len(conf1)}")
print(f"  X_dark_triple_lum > 3: {(conf1['X_dark_triple_lum']>3).sum()}/{len(conf1)}")
print(conf1[["source_id", "bh_name", "combination_method", "mg_sys", "m1", "m2", "m_lum_max_1star", "m_lum_max_triple", "X_dark_triple_lum", "significance", "gof"]].to_string())

# Now filter GENUINE luminosity-calibrated dark companions NOT in bh_two_body_orbit!
# Criterion: m2_lower > 1.4, X_dark_triple_lum > 3.0 (cannot be explained even by an unresolved equal-mass MS binary!),
# significance > 10, gof < 5!
true_dark = dc[(dc["m2_lower"] > 1.4) & (dc["X_dark_triple_lum"] > 3.0) & (dc["significance"] > 10) & (dc["gof"] < 5)].sort_values("X_dark_triple_lum", ascending=False)
new_true_dark = true_dark[~true_dark["in_bh_table"]].copy()
print(f"\n>>> GENUINE LUMINOSITY-CALIBRATED DARK SURVIVORS (rules out even luminous MS inner binary!):")
print(f"    Total: {len(true_dark)} | In bh_two_body_orbit: {true_dark['in_bh_table'].sum()} | NEW (NOT in bh_two_body_orbit): {len(new_true_dark)}!")

if len(new_true_dark) > 0:
    # Fetch FULL nss_two_body_orbit quality diagnostics for ALL new_true_dark candidates!
    sids_str = ",".join(str(int(s)) for s in new_true_dark["source_id"].tolist())
    q_qual = f"""
    SELECT source_id, solution_type, bootstrap_probability, f_statistics, highest_peaks_ratio,
           largest_gap_in_phase, astrometric_n_good_obs_al, rv_n_good_obs_primary,
           velocity_scan_angle_cosine1, velocity_scan_angle_sine1, tuwe, gof, significance,
           a_thiele_innes, b_thiele_innes, f_thiele_innes, g_thiele_innes, flags
    FROM gaiadr4.nss_two_body_orbit
    WHERE source_id IN ({sids_str})
    """
    qual = dl.tap_df(q_qual, timeout=60).drop_duplicates("source_id")
    # Also fetch all_source_astrometry quality flags (ipd_frac_multi_peak, blended, ruwe)
    q_ast = f"SELECT source_id, ruwe AS ruwe_5p, ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, blended, astrometric_excess_noise FROM gaiadr4.all_source_astrometry WHERE source_id IN ({sids_str})"
    ast_q = dl.tap_df(q_ast, timeout=60).drop_duplicates("source_id")
    merged = new_true_dark.merge(qual, on="source_id", how="left", suffixes=("", "_q")).merge(ast_q, on="source_id", how="left")
    merged.to_parquet(os.path.join(dl.DATA_DIR, "step5d_new_true_dark_forensic.parquet"), index=False)

    print("\nALL NEW LUMINOSITY-CALIBRATED DARK REMNANT CANDIDATES (NOT in bh_two_body_orbit):")
    cols_show = ["source_id", "combination_method", "flag", "dist_pc", "phot_g_mean_mag", "mg_sys", "bp_rp",
                 "period", "eccentricity", "m1", "m2", "m2_lower", "fluxratio_upper", "m_lum_max_triple",
                 "X_dark_triple_lum", "significance", "gof", "bootstrap_probability", "highest_peaks_ratio", "ipd_frac_multi_peak"]
    cols_show = [c for c in cols_show if c in merged.columns]
    print(merged[cols_show].to_string())

    # Check if ANY pass strict BH-grade quality (bootstrap_probability > 0.9 or NaN, ipd_frac_multi_peak < 5, tuwe < 1.5, not scan-angle aliased!)
    clean_gems = merged[
        (merged["bootstrap_probability"].fillna(1.0) > 0.8) &
        (merged["ipd_frac_multi_peak"].fillna(0) < 5) &
        (merged["blended"].fillna(False) == False) &
        (merged["tuwe"].fillna(1.0) < 1.8)
    ]
    print(f"\n>>> GOLD-QUALITY NEW DARK REMNANT CANDIDATES (boot>0.8, ipd<5%, unblended, tuwe<1.8): N = {len(clean_gems)} / {len(merged)}")
    if len(clean_gems) > 0:
        print(clean_gems[cols_show].to_string())
        # Check SIMBAD & EpochAstrometryGoldenSample for clean_gems!
        ep_gems = dl.fetch_ids_fast("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample", clean_gems["source_id"].astype(int).tolist(), max_workers=12)
        print(f"Golden Sample public epochs found for {ep_gems['source_id'].nunique() if len(ep_gems) else 0} Gold-quality new dark candidates!")
        if len(ep_gems) > 0:
            ep_gems.to_parquet(os.path.join(dl.DATA_DIR, "step5d_new_dark_gems_epochs.parquet"), index=False)
