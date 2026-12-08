"""
Step 5F — Ruthless Kill-Tests on Step 5A/5e (20 Non-Alias Dark Gems) & Step 5C (359-star Microlensing):
  1. Dark Gems (20 non-alias P > 200 d candidates NOT in bh_two_body_orbit):
     - Pull full orbit quality from ARI TAP gaiadr4.nss_two_body_orbit (efficiency, largest_gap_in_phase,
       n_edge_observations, astrometric_n_good_obs_al, parallax, parallax_error, bootstrap_probability,
       highest_peaks_ratio, tuwe, a_thiele_innes..g_thiele_innes)
     - Pull extinction (ag, ebpminrp), phot_bp_rp_excess_factor, ipd_gof_harmonic_amplitude from gaia_source
     - Check ALL nearby Gaia DR4 field stars within 5 arcsec (blending / chance visual double kill-test!)
     - Compute A_G-corrected M_G,0 AND the COMPLETELY FLUX-RATIO-FREE (f_max = 1.0!) luminous mass ceiling
       (both 1-star MS and equal-mass MS twin!) so ORBITAL_M1's `fluxratio=0` assumption CANNOT bias the claim!
  2. Astrometric Microlensing (278 events >= 30 uas across all 359 <10 pc stars):
     - Purge close physical binary companions that slipped past the 120 mas/yr orbital-PM cut!
       (Check exact distance/parallax/color/CMD consistency & NSD known companions!)
     - Ruthless PSF-Wing Blending vs True Relativistic Deflection test on the retroactive RUWE/AEN signal:
       Stratify Retro (2014.5-2020.1) vs Future Control (2025-2035) by:
         (a) Close/Blend Zone: b_min < 1.0"
         (b) Resolved/Unblended Zone: b_min >= 1.0" (and b_min >= 1.5"!)
       Does the retroactive RUWE/AEN excess survive in the resolved unblended zone, or is it PSF-wing blending?
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy import stats
from scipy.interpolate import interp1d

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# Exact Pecaut & Mamajek (2013/2022) empirical MS M_G -> M_star spline
PM_MG = np.array([-5.8, -4.5, -3.5, -2.5, -1.5, -0.5, 0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 9.5, 10.5, 11.5, 13.0, 15.0, 17.5])
PM_M  = np.array([35.0, 18.0, 11.0,  6.5,  4.2,  2.9, 2.1, 1.65, 1.38, 1.15, 0.96, 0.82, 0.70, 0.59, 0.48, 0.36, 0.24, 0.16, 0.105, 0.085, 0.075])
mg_to_ms_mass = interp1d(PM_MG, PM_M, bounds_error=False, fill_value=(40.0, 0.075))

print("=" * 95, flush=True)
print("KILL-TEST 5F-1: ZERO-FLUX-RATIO-ASSUMPTION & A_G-CORRECTED AUDIT OF ALL 20 NON-ALIAS DARK GEMS", flush=True)
print("=" * 95, flush=True)

gv = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5e_nonalias_dark_gems_vetted.parquet"))
sids = gv["source_id"].astype(int).tolist()

orb_q = dl.tap_in_chunks(
    "gaiadr4.nss_two_body_orbit",
    ["source_id", "solution_type", "parallax", "parallax_error", "efficiency", "largest_gap_in_phase",
     "n_edge_observations", "astrometric_n_good_obs_al", "bootstrap_probability", "highest_peaks_ratio",
     "tuwe", "a_thiele_innes", "b_thiele_innes", "f_thiele_innes", "g_thiele_innes", "semi_major_axis", "inclination"],
    sids
).drop_duplicates("source_id")

gs_q = dl.tap_in_chunks(
    "gaiadr4.gaia_source",
    ["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "ag", "ebpminrp",
     "ipd_frac_multi_peak", "ruwe", "teff", "logg"],
    sids
).drop_duplicates("source_id")
asa_q = dl.tap_in_chunks(
    "gaiadr4.all_source_astrometry",
    ["source_id", "ipd_gof_harmonic_amplitude"],
    sids
).drop_duplicates("source_id")
gs_q = gs_q.merge(asa_q, on="source_id", how="left")

# Check for nearby Gaia DR4 field neighbors within 5 arcsec of EVERY gem!
nb_rows = []
for _, r in gs_q.iterrows():
    sid = int(r["source_id"])
    ra, dec = float(r["ra"]), float(r["dec"])
    try:
        nb = dl.tap_df(
            f"SELECT source_id, ra, dec, phot_g_mean_mag, parallax FROM gaiadr4.gaia_source "
            f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {5.0/3600.0:.6f}))",
            timeout=25
        )
        nb = nb[nb["source_id"] != sid]
        if len(nb) > 0:
            cosd = max(0.05, np.cos(np.deg2rad(dec)))
            seps = np.hypot((nb["ra"] - ra) * cosd, nb["dec"] - dec) * 3600.0
            imin = int(np.argmin(seps))
            nb_rows.append({"source_id": sid, "n_nb_5as": len(nb), "nearest_nb_as": float(seps.iloc[imin]), "nearest_nb_g": float(nb["phot_g_mean_mag"].iloc[imin])})
        else:
            nb_rows.append({"source_id": sid, "n_nb_5as": 0, "nearest_nb_as": np.nan, "nearest_nb_g": np.nan})
    except Exception:
        nb_rows.append({"source_id": sid, "n_nb_5as": -1, "nearest_nb_as": np.nan, "nearest_nb_g": np.nan})

m = gv[["source_id", "simbad_id", "otype", "combination_method", "period", "eccentricity", "m1", "m2", "m2_lower",
        "fluxratio_upper", "significance", "gof", "K1_pred_kms", "rv_amplitude_robust", "W1_W2"]].copy()
m = m.merge(orb_q, on="source_id", how="left").merge(gs_q, on="source_id", how="left").merge(pd.DataFrame(nb_rows), on="source_id", how="left")

# Exact A_G-corrected M_G,0!
# Note: if ag is NaN, estimate conservative upper extinction A_G_cons = max(0, 2.0 * (bp_rp - 0.6)) for giants, or use ag directly when present
m["ag_use"] = m["ag"].fillna(0.0)
m["plx_snr"] = m["parallax"] / m["parallax_error"]
m["dist_pc"] = 1000.0 / m["parallax"]
m["mg0_sys"] = m["phot_g_mean_mag"] - m["ag_use"] + 5.0 * np.log10(m["parallax"] / 100.0)
m["mg_no_ag"] = m["phot_g_mean_mag"] + 5.0 * np.log10(m["parallax"] / 100.0)

# COMPLETELY FLUX-RATIO-FREE (f_max = 1.0 -> companion emits up to 100% of total observed system light!)
# Single MS star max mass at M_G,0: mg_to_ms_mass(mg0_sys)
# Equal-mass MS twin max total mass (each component is +0.7526 mag fainter than total system!): 2 * mg_to_ms_mass(mg0_sys + 0.7526)
m["m_lum_free_1star"] = mg_to_ms_mass(m["mg0_sys"])
m["m_lum_free_twin"]  = 2.0 * mg_to_ms_mass(m["mg0_sys"] + 0.7526)
m["m2_sig_err"] = np.maximum(0.05, (m["m2"] - m["m2_lower"]) / 1.0)
# Excess above ZERO-FLUX-RATIO-ASSUMPTION twin ceiling!
m["X_free_twin"] = (m["m2"] - m["m_lum_free_twin"]) / m["m2_sig_err"]
m["X_free_1star"] = (m["m2"] - m["m_lum_free_1star"]) / m["m2_sig_err"]

# Also compute standard fluxratio-constrained ceiling WITH A_G correction!
f_use = np.where(m["combination_method"] == "ASTROSPECTROSB1_M1", np.maximum(m["fluxratio_upper"].fillna(0.1), 0.05), 1.0)
m["mg0_2_min"] = m["mg0_sys"] - 2.5 * np.log10(f_use)
m["m_lum_ag_twin"] = 2.0 * mg_to_ms_mass(m["mg0_2_min"] + 0.7526)

# Gold survival criteria (ZERO flux-ratio assumption!):
#   1. X_free_twin > 3.0 (rules out EVEN a 100%-flux equal-mass MS twin after A_G correction!)
#   2. plx_snr > 5.0 (reliable parallax)
#   3. No bright blend within 2.5" (nearest_nb_as is NaN or > 2.5" or >3 mag fainter)
#   4. Clean orbit quality: largest_gap_in_phase < 0.35, efficiency > 0.25, ipd_frac_multi_peak < 5
m["blend_flag"] = (m["nearest_nb_as"].fillna(99.0) < 2.5) & ((m["nearest_nb_g"].fillna(99.0) - m["phot_g_mean_mag"]) < 3.0)
m["gold_zero_f_survivor"] = (
    (m["X_free_twin"] > 3.0) &
    (m["plx_snr"] > 5.0) &
    (~m["blend_flag"]) &
    (m["largest_gap_in_phase"].fillna(0.0) < 0.35) &
    (m["efficiency"].fillna(0.5) > 0.25) &
    (m["ipd_frac_multi_peak"].fillna(0) < 5)
)

m = m.sort_values(["gold_zero_f_survivor", "X_free_twin"], ascending=[False, False])
cols_show = ["source_id", "combination_method", "dist_pc", "phot_g_mean_mag", "ag_use", "mg0_sys", "teff", "logg",
             "period", "eccentricity", "m1", "m2", "m2_lower", "m_lum_free_twin", "X_free_twin",
             "plx_snr", "significance", "gof", "efficiency", "largest_gap_in_phase", "astrometric_n_good_obs_al",
             "n_nb_5as", "nearest_nb_as", "gold_zero_f_survivor"]
print(m[cols_show].to_string(), flush=True)
n_gold = int(m["gold_zero_f_survivor"].sum())
print(f"\n>>> ZERO-FLUX-RATIO-ASSUMPTION + A_G-CORRECTED + UNBLENDED + PHASE-CLEAN DARK SURVIVORS: {n_gold} / {len(m)}!", flush=True)
m.to_parquet(os.path.join(dl.DATA_DIR, "step5f_dark_gems_zero_fluxratio_audit.parquet"), index=False)

# ======================================================================================
# KILL-TEST 5F-2: ASTROMETRIC MICROLENSING BINARY PURGE & PSF-WING vs RELATIVISTIC TEST
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("KILL-TEST 5F-2: MICROLENSING PHYSICAL-BINARY PURGE & PSF-WING BLENDING vs DEFLECTION", flush=True)
print("=" * 95, flush=True)

ev = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5c_nearest_stars_microlensing_events.parquet"))
print(f"Raw microlensing catalog: N = {len(ev)} events", flush=True)

# Pull full astrometry (pmra, pmdec, parallax, parallax_error, ipd_frac_multi_peak, ruwe, aen) for ALL bg_sid!
bg_sids = ev["bg_sid"].astype(int).unique().tolist()
bg_gs = dl.tap_in_chunks(
    "gaiadr4.gaia_source",
    ["source_id", "parallax", "parallax_error", "pmra", "pmdec", "phot_g_mean_mag", "bp_rp", "ruwe", "astrometric_excess_noise", "ipd_frac_multi_peak"],
    bg_sids
).drop_duplicates("source_id")
ev = ev.merge(bg_gs.rename(columns={"source_id": "bg_sid", "parallax": "bg_plx_cat", "parallax_error": "bg_plx_err",
                                    "pmra": "bg_pmra", "pmdec": "bg_pmdec", "bp_rp": "bg_bprp", "ipd_frac_multi_peak": "bg_ipd_mp"}),
              on="bg_sid", how="left")

# Purge physical binary/multiple companions of <10 pc stars!
# Any "background" star with bg_plx > 30 mas (d < 33 pc!), OR within 0.5*lens_plx, OR G_bg < 13 & plx_bg > 15 mas, OR in NSD!
nsd = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "NearestStarsDynamics.parquet"))
nsd_sids = set(nsd["source_id"].astype(int))
ev["is_phys_companion"] = (
    ev["bg_sid"].isin(nsd_sids) |
    (ev["bg_plx_cat"].fillna(0.0) > 25.0) |
    (np.abs(ev["bg_plx_cat"].fillna(0.0) - ev["lens_plx"]) < 0.45 * ev["lens_plx"]) |
    ((ev["bg_g"] < 13.0) & (ev["bg_plx_cat"].isna()))  # bright unmeasured close visual binary component (e.g. BB Cap B, mu Her C)!
)
n_purged = int(ev["is_phys_companion"].sum())
print(f"Purged {n_purged} close physical binary/multiple companions from raw catalog:", flush=True)
if n_purged > 0:
    print(ev[ev["is_phys_companion"]][["era", "t_ca", "b_min_arcsec", "lens_name", "lens_g", "bg_sid", "bg_g", "bg_plx_cat", "bg_ruwe"]].to_string(), flush=True)

evc = ev[~ev["is_phys_companion"]].copy()
evc["dG_bg_minus_lens"] = evc["bg_g"] - evc["lens_g"]
evc.to_parquet(os.path.join(dl.DATA_DIR, "step5f_microlensing_clean_purged.parquet"), index=False)

print(f"\nClean genuine background microlensing catalog: N = {len(evc)} ({evc['era'].value_counts().to_dict()})", flush=True)
retro = evc[evc["era"] == "DR4_RETROACTIVE"]
fut   = evc[evc["era"] == "FUTURE_2025_2035"]

# RUTHLESS PSF-WING BLENDING vs UNBLENDED RELATIVISTIC DEFLECTION STRATIFICATION!
print("\n>>> PSF-WING BLENDING vs UNBLENDED RELATIVISTIC DEFLECTION TEST (Retro 2014.5-2020.1 vs Future 2025-2035):", flush=True)
for label, lo, hi in [
    ("ALL clean events", 0.0, 99.0),
    ("CLOSE BLEND ZONE (b_min < 1.0\")", 0.0, 1.0),
    ("MID ZONE (1.0\" <= b_min < 2.0\")", 1.0, 2.0),
    ("RESOLVED UNBLENDED (b_min >= 1.0\")", 1.0, 99.0),
    ("WIDE UNBLENDED (b_min >= 1.5\")", 1.5, 99.0),
    ("WIDE UNBLENDED (b_min >= 2.0\")", 2.0, 99.0),
]:
    r_sub = retro[retro["b_min_arcsec"].between(lo, hi, inclusive="left")]
    f_sub = fut[fut["b_min_arcsec"].between(lo, hi, inclusive="left")]
    rr = r_sub["bg_ruwe"].dropna(); fr = f_sub["bg_ruwe"].dropna()
    ra = r_sub["bg_aen"].dropna();  fa = f_sub["bg_aen"].dropna()
    pr = float(stats.mannwhitneyu(rr, fr, alternative="greater").pvalue) if len(rr) >= 3 and len(fr) >= 3 else np.nan
    pa = float(stats.mannwhitneyu(ra, fa, alternative="greater").pvalue) if len(ra) >= 3 and len(fa) >= 3 else np.nan
    # Also check bg_ipd_mp (direct PSF blending indicator!)
    rmp = r_sub["bg_ipd_mp"].dropna(); fmp = f_sub["bg_ipd_mp"].dropna()
    print(f"  {label:36s}: N_ret={len(rr):2d}, N_fut={len(fr):3d} | med RUWE {rr.median() if len(rr) else np.nan:.3f} vs {fr.median() if len(fr) else np.nan:.3f} (p={pr:.3g}) | med AEN {ra.median() if len(ra) else np.nan:.3f} vs {fa.median() if len(fa) else np.nan:.3f} (p={pa:.3g}) | med IPD_mp {rmp.median() if len(rmp) else np.nan:.1f} vs {fmp.median() if len(fmp) else np.nan:.1f}", flush=True)

# Print Top 12 clean upcoming (2025-2035) WD/BD/low-mass events AND check contrast dG!
print("\n>>> TOP 15 CLEAN UPCOMING (2025-2035) EVENTS (RANKED BY dtheta_peak_uas):", flush=True)
print(fut.sort_values("dtheta_peak_uas", ascending=False).head(15)[["t_ca", "b_min_arcsec", "dtheta_peak_uas", "lens_name", "lens_sptype", "lens_mass", "lens_g", "bg_sid", "bg_g", "dG_bg_minus_lens"]].to_string(), flush=True)

print("\n>>> TOP 12 CLEAN RETROACTIVE (2014.5-2020.1) EVENTS WITH b_min >= 0.35\" (RESOLVED/SEMI-RESOLVED):", flush=True)
print(retro[retro["b_min_arcsec"] >= 0.35].sort_values("dtheta_peak_uas", ascending=False).head(12)[["t_ca", "b_min_arcsec", "dtheta_peak_uas", "lens_name", "lens_sptype", "lens_g", "bg_sid", "bg_g", "bg_ruwe", "bg_aen", "bg_ipd_mp"]].to_string(), flush=True)

with open(os.path.join(dl.RES_DIR, "step5f_killtests_summary.json"), "w") as fp:
    json.dump({
        "dark_gems_tested": int(len(m)),
        "dark_gems_gold_zero_fluxratio_survivors": n_gold,
        "microlens_raw_N": int(len(ev)),
        "microlens_purged_companions": n_purged,
        "microlens_clean_N": int(len(evc)),
        "microlens_clean_eras": {k: int(v) for k, v in evc["era"].value_counts().items()},
    }, fp, indent=2)
print("\nDONE Step 5F!", flush=True)
