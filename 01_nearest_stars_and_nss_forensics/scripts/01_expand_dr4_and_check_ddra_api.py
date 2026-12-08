import os, sys, inspect
import requests
import numpy as np
import pandas as pd
import xml.etree.ElementTree as ET

sys.path.insert(0, r"D:\BlobMath\BlobMath_20261201")
import blobmath.sota_methods as sm

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206"
DATA = os.path.join(BASE, "data")
ARI = "https://gaia.ari.uni-heidelberg.de/tap/sync"
CDN = "https://cdn.gea.esac.esa.int/"
NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}

print("=== 1. DDRA sota_methods signatures ===")
for fn in ["romano_wolf_stepdown", "e_bh_fdr", "popper_sequential_falsification",
           "gaussian_icp_invariance", "betting_e_process", "conformal_selection_fdr"]:
    f = getattr(sm, fn)
    print(f"  {fn}{inspect.signature(f)}")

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

print("\n=== 2. Fetch expanded Gaia DR4 tables ===")
# 2A. vari_compact_companion (all!)
df_vcc = tap_df("SELECT TOP 10000 * FROM gaiadr4.vari_compact_companion", "vari_compact_companion")
if df_vcc is not None and len(df_vcc) > 0:
    df_vcc.to_parquet(os.path.join(DATA, "vari_compact_companion.parquet"))

# 2B. vari_microlensing (all!)
df_vml = tap_df("SELECT TOP 10000 * FROM gaiadr4.vari_microlensing", "vari_microlensing")
if df_vml is not None and len(df_vml) > 0:
    df_vml.to_parquet(os.path.join(DATA, "vari_microlensing.parquet"))
    p3 = df_vml[df_vml["paczynski3_einstein_radius"].notna()]
    print(f"    -> microlensing with Paczynski3 astrometric Einstein radius: N={len(p3)}")

# 2C. ALL VIMO_M1 & VIMO_M2 in nss_masses (189 systems!)
df_vimo = tap_df("SELECT * FROM gaiadr4.nss_masses WHERE combination_method IN ('VIMO_M1', 'VIMO_M2')", "nss_masses_VIMO")
if df_vimo is not None and len(df_vimo) > 0:
    df_vimo.to_parquet(os.path.join(DATA, "nss_masses_vimo.parquet"))

# 2D. ALL 68 PAIR_M1 systems with m2 > 3.0 M_sun -> fetch in small 15-ID chunks!
df_pm1 = tap_df("SELECT * FROM gaiadr4.nss_masses WHERE combination_method = 'PAIR_M1' AND m2 > 3.0", "nss_masses_PAIR_M1_gt3")
if df_pm1 is not None and len(df_pm1) > 0:
    df_pm1.to_parquet(os.path.join(DATA, "pair_m1_gt3_masses.parquet"))
    ids = [int(x) for x in df_pm1["source_id"].tolist()]
    rp_chunks, gs_chunks, asa_chunks, sp_chunks = [], [], [], []
    for i in range(0, len(ids), 15):
        s_ids = ",".join(str(x) for x in ids[i:i+15])
        c_rp = tap_df(f"SELECT source_id, source_id_secondary, solution_type, flags, parallax, parallax_error, separation, separation_au, ra_primary, dec_primary, ra_diff, dec_diff, pmra_primary, pmdec_primary, pmra_diff, pmdec_diff, acceleration_ra_primary, acceleration_ra_primary_error, acceleration_dec_primary, acceleration_dec_primary_error, acceleration_ra_diff, acceleration_ra_diff_error, acceleration_dec_diff, acceleration_dec_diff_error, fractional_mass_from_acceleration, curvature_relative_motion_significance, tuwe_primary, tuwe_secondary, astrometric_jitter, gof_with_astrometric_jitter, gof_without_astrometric_jitter, perspective_accel_in_primary, rv_used FROM gaiadr4.nss_resolved_pair WHERE source_id IN ({s_ids})", f"pm1_rp_{i}")
        if c_rp is not None and len(c_rp) > 0:
            rp_chunks.append(c_rp)
    if rp_chunks:
        df_pm1_rp = pd.concat(rp_chunks, ignore_index=True)
        df_pm1_rp.to_parquet(os.path.join(DATA, "pair_m1_gt3_rp.parquet"))
        all_pair_ids = sorted(set(df_pm1_rp["source_id"].astype(int).tolist() + df_pm1_rp["source_id_secondary"].astype(int).tolist()))
        for i in range(0, len(all_pair_ids), 40):
            s_ids = ",".join(str(x) for x in all_pair_ids[i:i+40])
            c_gs = tap_df(f"SELECT source_id, ra, dec, parallax, parallax_error, phot_g_mean_mag, bp_rp, ruwe, radial_velocity, radial_velocity_error, astrometric_excess_noise FROM gaiadr4.gaia_source WHERE source_id IN ({s_ids})", f"pm1_gs_{i}")
            c_asa = tap_df(f"SELECT source_id, parallax AS asa_plx, ruwe AS asa_ruwe, blended_transits, ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, matched_transits, astrometric_excess_noise AS asa_aen FROM gaiadr4.all_source_astrometry WHERE source_id IN ({s_ids})", f"pm1_asa_{i}")
            c_sp = tap_df(f"SELECT source_id, astro_scanangle_sig35, phot_g_scanangle_sig24 FROM gaiadr4.spurious_signal WHERE source_id IN ({s_ids})", f"pm1_sp_{i}")
            if c_gs is not None: gs_chunks.append(c_gs)
            if c_asa is not None: asa_chunks.append(c_asa)
            if c_sp is not None: sp_chunks.append(c_sp)
        if gs_chunks: pd.concat(gs_chunks, ignore_index=True).to_parquet(os.path.join(DATA, "pair_m1_gt3_gs.parquet"))
        if asa_chunks: pd.concat(asa_chunks, ignore_index=True).to_parquet(os.path.join(DATA, "pair_m1_gt3_asa.parquet"))
        if sp_chunks: pd.concat(sp_chunks, ignore_index=True).to_parquet(os.path.join(DATA, "pair_m1_gt3_sp.parquet"))

# 2E. Inspect K1A0 white_dwarf_candidate count!
k1a0_path = os.path.join(DATA, "NssOrbitalAlternativeValidationCriteriaK1A0.parquet")
if os.path.exists(k1a0_path):
    k1 = pd.read_parquet(k1a0_path)
    print(f"\n=== 3. K1A0 local summary: N={len(k1):,} ===")
    for c in ["strict_sample", "gold_sample", "white_dwarf_candidate"]:
        if c in k1.columns:
            print(f"  {c}: {k1[c].value_counts(dropna=False).to_dict()}")
    print("  K1A0 exoplanet candidates (non-empty gaia_candidate_id):", k1["gaia_candidate_id"].astype(str).str.len().gt(0).sum())

# 2F. Check VariCepheid & Golden Sample on ESA CDN
for pref in ["Gaia/gdr4/Variability/VariCepheid/data/", "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/data/"]:
    r = requests.get(f"https://gaia-dr4.eu-1.cdn77-storage.com/?prefix={pref}", timeout=20)
    root = ET.fromstring(r.text)
    files = [(ct.find("s3:Key", NS).text, int(ct.find("s3:Size", NS).text)) for ct in root.findall(".//s3:Contents", NS) if ct.find("s3:Key", NS).text.endswith(".parquet")]
    print(f"  CDN {pref}: {len(files)} files, total MB={sum(x[1] for x in files)/1e6:.2f}")
