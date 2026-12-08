import os
import requests
import numpy as np
import pandas as pd

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
ARI = "https://gaia.ari.uni-heidelberg.de/tap/sync"

def tap_df(sql, label, timeout=30):
    r = requests.post(ARI, data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"json","QUERY":sql}, timeout=timeout)
    if r.status_code != 200:
        print(f"  [{label}] HTTP {r.status_code}: {r.text[:200]}")
        return None
    df = pd.DataFrame(r.json()["data"])
    for c in df.columns:
        if df[c].dtype == object:
            df[c] = df[c].replace({"NaN": np.nan, "Infinity": np.inf, "-Infinity": -np.inf})
            try:
                df[c] = pd.to_numeric(df[c])
            except Exception:
                pass
    print(f"  [{label}] rows={len(df)}")
    return df

# 1. ASTROMETRIC MICROLENSING (1,360 events with Paczynski3 Einstein radius!) -> ISOLATED DARK REMNANTS / BHs!
vml = pd.read_parquet(os.path.join(DATA, "vari_microlensing.parquet"))
print(f"=== 1. vari_microlensing (N={len(vml)}) ===")
# High-SNR Einstein radius + long Einstein timescale t_E + parallax pi_E -> direct lens mass M_L = theta_E / (kappa * pi_E)!
# kappa = 8.144 mas / M_sun!
vml["theta_e_snr"] = vml["paczynski3_einstein_radius"] / vml["paczynski3_einstein_radius_error"]
vml["pi_e"] = np.hypot(vml["paczynski2_parallax_north"], vml["paczynski2_parallax_east"])
vml["pi_e_err"] = np.hypot(vml["paczynski2_parallax_north_error"], vml["paczynski2_parallax_east_error"])
vml["pi_e_snr"] = vml["pi_e"] / vml["pi_e_err"]
vml["m_lens_msun"] = vml["paczynski3_einstein_radius"] / (8.144 * vml["pi_e"])
good_ml = vml[(vml["theta_e_snr"] > 5) & (vml["paczynski3_flag_negative"] == False) & (vml["paczynski2_te"] > 30)].copy()
print(f"  High-SNR astrometric microlensing (theta_E SNR>5, t_E>30d, non-neg): N={len(good_ml)}")
print(good_ml.sort_values("paczynski3_einstein_radius", ascending=False)[
    ["source_id", "paczynski2_te", "paczynski2_u0", "paczynski3_einstein_radius", "paczynski3_einstein_radius_error",
     "theta_e_snr", "pi_e", "pi_e_snr", "m_lens_msun", "paczynski3_chi2_dof"]
].head(20).to_string())

# 2. VIMO_M1 & VIMO_M2 (189 Variability-Induced Mover Orbital masses — Kervella's EXACT vimbinary frontier!)
vimo = pd.read_parquet(os.path.join(DATA, "nss_masses_vimo.parquet"))
print(f"\n=== 2. nss_masses VIMO_M1 & VIMO_M2 (N={len(vimo)}) ===")
print("  combination_method:", vimo["combination_method"].value_counts().to_dict())
print("  flag:", vimo["flag"].value_counts(dropna=False).to_dict())
# Check if any VIMO systems have massive dark companions (m2 > 2.5 M_sun or fluxratio ~ 0)!
ids_v = ",".join(str(int(x)) for x in vimo["source_id"].tolist())
df_vgs = tap_df(f"SELECT source_id, ra, dec, parallax, phot_g_mean_mag, bp_rp FROM gaiadr4.gaia_source WHERE source_id IN ({ids_v})", "vimo_gs")
df_vcep = tap_df(f"SELECT source_id, type_best_classification, pf, p1_o, peak_to_peak_g FROM gaiadr4.vari_cepheid WHERE source_id IN ({ids_v})", "vimo_cepheid")
df_vlpv = tap_df(f"SELECT source_id, frequency, amplitude FROM gaiadr4.vari_long_period_variable WHERE source_id IN ({ids_v})", "vimo_lpv")
if df_vgs is not None:
    mv = vimo.merge(df_vgs, on="source_id", how="left")
    mv["dist_pc"] = 1000.0 / mv["parallax"]
    print(f"  VIMO overlap with vari_cepheid: {len(df_vcep) if df_vcep is not None else 0}")
    print(f"  VIMO overlap with vari_long_period_variable (AGB/Mira!): {len(df_vlpv) if df_vlpv is not None else 0}")
    if df_vcep is not None and len(df_vcep) > 0:
        print("  *** VIMO CEPHEIDS WITH DIRECT DYNAMICAL MASSES IN DR4!! ***")
        print(mv.merge(df_vcep, on="source_id")[["source_id", "type_best_classification", "pf", "phot_g_mean_mag", "dist_pc", "combination_method", "m1", "m2", "m2_lower", "m2_upper", "fluxratio", "flag"]].to_string())
    # Top massive dark companions in VIMO!
    hi_v = mv[mv["m2"] > 2.5].sort_values("m2", ascending=False)
    print(f"  VIMO systems with m2 > 2.5 M_sun: N={len(hi_v)}")
    if len(hi_v) > 0:
        print(hi_v[["source_id", "combination_method", "dist_pc", "phot_g_mean_mag", "bp_rp", "m1", "m2", "m2_lower", "fluxratio", "flag"]].head(12).to_string())

# 3. K1A0 WHITE DWARF CANDIDATES WITH ORBITS (NssOrbitalAlternativeValidationCriteriaK1A0!)
k1 = pd.read_parquet(os.path.join(DATA, "NssOrbitalAlternativeValidationCriteriaK1A0.parquet"))
print(f"\n=== 3. K1A0 White Dwarf Orbital Candidates (N_total={len(k1):,}) ===")
if "white_dwarf_candidate" in k1.columns:
    wds_k1 = k1[k1["white_dwarf_candidate"] == True].copy()
    print(f"  white_dwarf_candidate == True: N={len(wds_k1)}")
    print("  strict_sample:", wds_k1["strict_sample"].value_counts(dropna=False).to_dict())
    print("  gold_sample:", wds_k1["gold_sample"].value_counts(dropna=False).to_dict())
    print("  exoplanet_candidates:", wds_k1["gaia_candidate_id"].astype(str).str.len().gt(0).sum())
    # Check period distribution of WD orbital candidates for scan-law aliases (63d, 183d, 365d)!
    p_wd = wds_k1["periodogram_period"].dropna()
    print(f"  WD K1A0 period quantiles [10,25,50,75,90%]: {np.quantile(p_wd, [0.1,0.25,0.5,0.75,0.9]).round(1) if len(p_wd)>5 else []}")
    gold_wd = wds_k1[wds_k1["gold_sample"] == True]
    print(f"  GOLD-sample WD orbital candidates: N={len(gold_wd)}")
    if len(gold_wd) > 0:
        print(gold_wd[["source_id", "gaia_candidate_id", "periodogram_period", "periodogram_log10fap", "dbic_k0", "reduced_chi2_with_jitter", "semi_major_axis_h3", "scanangle_ampl_h3"]].head(15).to_string())

# 4. vari_compact_companion (6,224 photometric ellipsoidal/beaming compact-companion candidates!)
vcc = pd.read_parquet(os.path.join(DATA, "vari_compact_companion.parquet"))
print(f"\n=== 4. vari_compact_companion (N={len(vcc)}) ===")
top_vcc = vcc[vcc["mod_min_mass_ratio_three_sigma"] > 1.5].sort_values("mod_min_mass_ratio_three_sigma", ascending=False)
print(f"  Systems with 3-sigma min mass ratio q_min > 1.5 (compact companion heavier than star!): N={len(top_vcc)}")
if len(top_vcc) > 0:
    ids_c = ",".join(str(int(x)) for x in top_vcc["source_id"].values[:40])
    df_cgs = tap_df(f"SELECT source_id, ra, dec, parallax, phot_g_mean_mag, bp_rp, ruwe FROM gaiadr4.gaia_source WHERE source_id IN ({ids_c})", "vcc_top_gs")
    if df_cgs is not None:
        mc = top_vcc.head(40).merge(df_cgs, on="source_id", how="left")
        mc["dist_pc"] = 1000.0 / mc["parallax"]
        print(mc.sort_values("dist_pc")[["source_id", "dist_pc", "phot_g_mean_mag", "bp_rp", "period", "mod_min_mass_ratio", "mod_min_mass_ratio_three_sigma", "ruwe"]].head(15).to_string())
