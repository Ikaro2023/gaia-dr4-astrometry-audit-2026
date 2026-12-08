import os, requests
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

# 1. Clean high-quality Paczynski3 astrometric microlensing isolated dark-lens candidates!
vml = pd.read_parquet(os.path.join(DATA, "vari_microlensing.parquet"))
vml["theta_e_snr"] = vml["paczynski3_einstein_radius"] / vml["paczynski3_einstein_radius_error"]
vml["pi_e"] = np.hypot(vml["paczynski2_parallax_north"], vml["paczynski2_parallax_east"])
vml["pi_e_err"] = np.hypot(vml["paczynski2_parallax_north_error"], vml["paczynski2_parallax_east_error"])
vml["pi_e_snr"] = np.where(vml["pi_e_err"] > 1e-6, vml["pi_e"] / vml["pi_e_err"], np.nan)
vml["m_lens_msun"] = np.where(vml["pi_e"] > 1e-4, vml["paczynski3_einstein_radius"] / (8.144 * vml["pi_e"]), np.nan)

clean_ml = vml[(vml["paczynski3_chi2_dof"] < 3.0) & (vml["theta_e_snr"] > 4.0) &
               (vml["paczynski3_flag_negative"] == False) & (vml["paczynski2_te"] > 20)].copy()
print(f"=== 1. CLEAN Paczynski3 Astrometric Microlensing (chi2_dof<3, theta_E SNR>4, t_E>20d): N={len(clean_ml)} ===")
print(clean_ml.sort_values("paczynski3_einstein_radius", ascending=False)[
    ["source_id", "paczynski2_te", "paczynski2_u0", "paczynski3_einstein_radius", "paczynski3_einstein_radius_error",
     "theta_e_snr", "pi_e", "pi_e_snr", "m_lens_msun", "paczynski3_chi2_dof", "paczynski1_fs_g"]
].head(25).to_string())

# 2. Fetch ALL bright/Galactic Classical Cepheids (int_average_g < 13.5 -> clean Galactic sample!)
print("\n=== 2. Fetch Galactic Classical Cepheids (DCEP, G < 13.5) for full Hubble-Tension / Convection / RUWE audit ===")
vc_gal = tap_df("""
SELECT source_id, type_best_classification, mode_best_classification, pf, p1_o,
       int_average_g, peak_to_peak_g, int_average_bp, int_average_rp,
       average_rv, peak_to_peak_rv, g_absorption, metallicity
FROM gaiadr4.vari_cepheid
WHERE type_best_classification = 'DCEP' AND int_average_g < 13.5
""", "dcep_bright")
if vc_gal is not None and len(vc_gal) > 0:
    ids = [int(x) for x in vc_gal["source_id"].tolist()]
    gs_c, asa_c, sp_c = [], [], []
    for i in range(0, len(ids), 200):
        s_ids = ",".join(str(x) for x in ids[i:i+200])
        g1 = tap_df(f"SELECT source_id, ra, dec, l, b, parallax, parallax_error, parallax_over_error, pmra, pmdec, ruwe, astrometric_excess_noise, phot_g_mean_mag, bp_rp, tentative_parallax_bias FROM gaiadr4.gaia_source WHERE source_id IN ({s_ids})", f"dcep_gs_{i}")
        a1 = tap_df(f"SELECT source_id, parallax AS asa_plx, parallax_error AS asa_plx_err, ruwe AS asa_ruwe, astrometric_excess_noise AS asa_aen, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak FROM gaiadr4.all_source_astrometry WHERE source_id IN ({s_ids})", f"dcep_asa_{i}")
        s1 = tap_df(f"SELECT source_id, astro_scanangle_sig35, phot_g_scanangle_sig24 FROM gaiadr4.spurious_signal WHERE source_id IN ({s_ids})", f"dcep_sp_{i}")
        if g1 is not None: gs_c.append(g1)
        if a1 is not None: asa_c.append(a1)
        if s1 is not None: sp_c.append(s1)
    df_dcep = vc_gal.merge(pd.concat(gs_c, ignore_index=True), on="source_id", how="left")
    df_dcep = df_dcep.merge(pd.concat(asa_c, ignore_index=True), on="source_id", how="left")
    if sp_c:
        df_dcep = df_dcep.merge(pd.concat(sp_c, ignore_index=True), on="source_id", how="left")
    df_dcep.to_parquet(os.path.join(DATA, "dcep_galactic_bright.parquet"))
    print(f"Saved dcep_galactic_bright.parquet: shape={df_dcep.shape}")
    # Quick preview: how many have gaia_source.parallax != all_source_astrometry.parallax (i.e. NON-SINGLE-STAR solution adopted in DR4!!)?
    diff = (df_dcep["parallax"] - df_dcep["asa_plx"]).abs() * 1000.0
    print(f"  Galactic DCEP (G<13.5) with NSS-replaced parallax (|plx - asa_plx| > 0.1 uas): {(diff > 0.1).sum()} / {len(df_dcep)} ({100*(diff>0.1).mean():.1f}%)")
