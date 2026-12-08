import os, time, requests
import numpy as np
import pandas as pd

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
ARI = "https://gaia.ari.uni-heidelberg.de/tap/sync"

def tap_df(sql, timeout=60, retries=3):
    for attempt in range(retries):
        try:
            r = requests.post(ARI, data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"json","QUERY":sql}, timeout=timeout)
            if r.status_code == 200:
                j = r.json()
                cols = [m["name"] for m in j["metadata"]]
                df = pd.DataFrame(j["data"], columns=cols)
                for c in df.columns:
                    if df[c].dtype == object:
                        df[c] = df[c].replace({"NaN": np.nan, "Infinity": np.inf, "-Infinity": -np.inf})
                        try:
                            df[c] = pd.to_numeric(df[c])
                        except Exception:
                            pass
                return df
            else:
                print(f"  HTTP {r.status_code} (attempt {attempt+1}): {r.text[:150]}")
        except Exception as e:
            print(f"  Err (attempt {attempt+1}): {e}")
        time.sleep(2 * (attempt + 1))
    return None

def tap_in_chunks(table, select_cols, id_col, ids, chunk_size=20, timeout=60):
    dfs = []
    ids = [int(x) for x in ids]
    for i in range(0, len(ids), chunk_size):
        ch = ids[i:i+chunk_size]
        sql = f"SELECT {select_cols} FROM {table} WHERE {id_col} IN ({','.join(str(x) for x in ch)})"
        d = tap_df(sql, timeout=timeout)
        if d is not None and len(d) > 0:
            dfs.append(d)
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()

# PART A: PAIR_M1 m2 > 3.0 M_sun (68 systems)
pm1 = pd.read_parquet(os.path.join(DATA, "pair_m1_gt3_masses.parquet"))
ids = [int(x) for x in pm1["source_id"].tolist()]
print(f"Fetching gaia_source for {len(ids)} PAIR_M1 primaries in chunks of 17...")
gs1 = tap_in_chunks("gaiadr4.gaia_source", "source_id, ra, dec, parallax, parallax_error, phot_g_mean_mag, bp_rp, ruwe, radial_velocity, radial_velocity_error", "source_id", ids, chunk_size=17)
pm1 = pm1.merge(gs1, on="source_id", how="left")
pm1["dist_pc"] = 1000.0 / pm1["parallax"]
pm1.to_parquet(os.path.join(DATA, "pair_m1_gt3_with_gs.parquet"))
print(f"Matched {gs1['source_id'].nunique()}/{len(ids)} PAIR_M1 primaries.")

top30 = pm1.dropna(subset=["ra", "dec", "dist_pc"]).sort_values("dist_pc").head(30)
print(f"Fetching nss_resolved_pair spatial boxes for top {len(top30)} closest PAIR_M1 systems...")
rp_rows = []
for idx, r in top30.iterrows():
    ra0, dec0, sid = float(r["ra"]), float(r["dec"]), int(r["source_id"])
    df_r = tap_df(f"""
    SELECT source_id, source_id_secondary, solution_type, flags, parallax, parallax_error,
           separation, separation_au, ra_primary, dec_primary, ra_diff, dec_diff,
           pmra_primary, pmdec_primary, pmra_diff, pmdec_diff,
           acceleration_ra_primary, acceleration_ra_primary_error,
           acceleration_dec_primary, acceleration_dec_primary_error,
           acceleration_ra_diff, acceleration_ra_diff_error,
           acceleration_dec_diff, acceleration_dec_diff_error,
           fractional_mass_from_acceleration, curvature_relative_motion_significance,
           tuwe_primary, tuwe_secondary, astrometric_jitter,
           gof_with_astrometric_jitter, gof_without_astrometric_jitter, rv_used, perspective_accel_in_primary
    FROM gaiadr4.nss_resolved_pair
    WHERE ra_primary BETWEEN {ra0-0.01:.5f} AND {ra0+0.01:.5f}
      AND dec_primary BETWEEN {dec0-0.01:.5f} AND {dec0+0.01:.5f}
      AND source_id = {sid}
    """, timeout=30)
    if df_r is not None and len(df_r) > 0:
        rp_rows.append(df_r)
    if len(rp_rows) % 10 == 0 and len(rp_rows) > 0:
        print(f"  fetched {len(rp_rows)}/{len(top30)} PAIR_M1 geometries...")

if rp_rows:
    df_rp30 = pd.concat(rp_rows, ignore_index=True)
    df_rp30.to_parquet(os.path.join(DATA, "pair_m1_top30_rp.parquet"))
    all_ids = sorted(set(df_rp30["source_id"].astype(int).tolist() + df_rp30["source_id_secondary"].astype(int).tolist()))
    print(f"Fetching gaia_source + all_source_astrometry + spurious_signal for {len(all_ids)} pair components...")
    gs_both = tap_in_chunks("gaiadr4.gaia_source", "source_id, phot_g_mean_mag, bp_rp, ruwe, radial_velocity, radial_velocity_error, astrometric_excess_noise, ipd_frac_multi_peak, ipd_gof_harmonic_amplitude", "source_id", all_ids, chunk_size=15)
    asa_both = tap_in_chunks("gaiadr4.all_source_astrometry", "source_id, parallax AS asa_plx, parallax_error AS asa_plx_err, ruwe AS asa_ruwe, blended_transits, matched_transits, astrometric_excess_noise AS asa_aen, ipd_frac_multi_peak AS asa_ipd_mp", "source_id", all_ids, chunk_size=15)
    sp_both = tap_in_chunks("gaiadr4.spurious_signal", "source_id, astro_scanangle_sig35, phot_g_scanangle_sig24", "source_id", all_ids, chunk_size=15)
    gs_both.to_parquet(os.path.join(DATA, "pair_m1_top30_gs.parquet"))
    asa_both.to_parquet(os.path.join(DATA, "pair_m1_top30_asa.parquet"))
    if len(sp_both) > 0: sp_both.to_parquet(os.path.join(DATA, "pair_m1_top30_sp.parquet"))
    print(f"SAVED complete top-{len(df_rp30)} PAIR_M1 dataset!")

# PART B: Top 48 clean vari_microlensing Paczynski3 candidates
ul = pd.read_parquet(os.path.join(DATA, "vari_microlensing.parquet"))
ul["theta_snr"] = ul["paczynski3_einstein_radius"] / ul["paczynski3_einstein_radius_error"]
chi_col = [c for c in ul.columns if "chi2" in c.lower() or "reduced" in c.lower()]
print("Microlensing chi2 cols:", chi_col)
# Filter clean candidates
clean_ul = ul[(ul["theta_snr"] > 4) & (ul["paczynski3_te"] > 20)].copy() if "paczynski3_te" in ul.columns else ul[ul["theta_snr"] > 4].copy()
ul_ids = clean_ul["source_id"].astype(int).tolist()[:80]
print(f"Fetching gaia_source + all_source_astrometry + spurious_signal for {len(ul_ids)} microlensing candidates...")
ul_gs = tap_in_chunks("gaiadr4.gaia_source", "source_id, ra, dec, parallax, parallax_error, pmra, pmdec, phot_g_mean_mag, bp_rp, ruwe, astrometric_excess_noise, ipd_frac_multi_peak", "source_id", ul_ids, chunk_size=20)
ul_asa = tap_in_chunks("gaiadr4.all_source_astrometry", "source_id, parallax AS asa_plx, parallax_error AS asa_plx_err, ruwe AS asa_ruwe, blended_transits, matched_transits", "source_id", ul_ids, chunk_size=20)
ul_sp = tap_in_chunks("gaiadr4.spurious_signal", "source_id, astro_scanangle_sig35, phot_g_scanangle_sig24", "source_id", ul_ids, chunk_size=20)
ul_gs.to_parquet(os.path.join(DATA, "ulens_clean_gs.parquet"))
ul_asa.to_parquet(os.path.join(DATA, "ulens_clean_asa.parquet"))
if len(ul_sp) > 0: ul_sp.to_parquet(os.path.join(DATA, "ulens_clean_sp.parquet"))
print(f"SAVED {len(ul_gs)} microlensing gaia_source rows!")
