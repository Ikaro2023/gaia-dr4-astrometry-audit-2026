"""
Step 2: Instrument Calibration of Transit-Level Epoch Astrometry Engine on 50+ Control Stars
- 5p single stars (ruwe < 1.03, astrometric_params = 5)
- 7p NssAccelerationAstro stars (solution_type = 'Acceleration7')
- Plus AW Per split-half diagnostic (resolving R2 Claude P1-5 / Codex C4 21 uas discrepancy!)
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

print("=== STEP 2: 50-STAR INSTRUMENT CALIBRATION OF EPOCH ASTROMETRY ENGINE ===")

# Check astrometry_origin values & pull golden sample stars directly from 8 spread-out CDN shards!
reg_map, all_files = dl.get_table_index("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample")
print(f"EpochAstrometryGoldenSample total shards: {len(all_files)}")
# Pick 10 spread-out medium shards (0.3-2.0 MB) across the sky
cands = [f for f in all_files if 300_000 < f[2] < 2_000_000]
step = max(1, len(cands) // 12)
pick = cands[::step][:10]
print(f"Downloading {len(pick)} sky-distributed Golden Sample shards for unbiased calibration...")
ep_list = []
for reg, rel, sz in pick:
    d_sh = dl._fetch_one_range(dl.CDN + "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/" + rel, sz)
    if len(d_sh) > 0:
        ep_list.append(d_sh)
ep_all = pd.concat(ep_list, ignore_index=True)
u_sids = ep_all["source_id"].unique().tolist()
print(f"Loaded {len(ep_all)} transit rows across {len(u_sids)} unique Golden Sample stars.")

# Inspect exact obs_time_tcb units and range
t0_sample = np.atleast_1d(ep_all["obs_time_tcb"].iloc[0])
print(f"Sample obs_time_tcb[0] = {t0_sample[0]}, type={type(t0_sample[0])}")

# Query gaia_source and nss_acceleration_astro in batches of 400
def fetch_in_batches(sids, sql_template, batch_size=350):
    out = []
    for i in range(0, len(sids), batch_size):
        chunk = ",".join(str(int(s)) for s in sids[i:i+batch_size])
        d = dl.tap_df(sql_template.format(ids=chunk), timeout=60)
        if len(d) > 0:
            out.append(d)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()

sample_sids = u_sids[:700]
gs = fetch_in_batches(
    sample_sids,
    "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, "
    "phot_g_mean_mag, bp_rp, ruwe, astrometric_excess_noise, astrometric_params, astrometry_origin, "
    "rv_used_in_astrometry, unreliable_astrometry FROM gaiadr4.gaia_source WHERE source_id IN ({ids})"
)
acc = fetch_in_batches(
    sample_sids,
    "SELECT source_id, solution_type, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, "
    "acceleration_ra, acceleration_ra_error, acceleration_dec, acceleration_dec_error, gof, significance "
    "FROM gaiadr4.nss_acceleration_astro WHERE source_id IN ({ids})"
)
print(f"Matched {len(gs)} in gaia_source (astrometry_origin counts: {gs['astrometry_origin'].value_counts().to_dict() if len(gs) else {}})")
print(f"Matched {len(acc)} in nss_acceleration_astro (solution_type counts: {acc['solution_type'].value_counts().to_dict() if len(acc) else {}})")

# Check exact solution_type values in nss_acceleration_astro!
st_df = dl.tap_df("SELECT solution_type, COUNT(*) AS n FROM gaiadr4.nss_acceleration_astro GROUP BY solution_type", timeout=45)
print("nss_acceleration_astro solution_types:", st_df.to_dict(orient="records"))

# Fetch bright Acceleration (7p) and Jerk (9p) stars from TAP + CDN!
acc_bright = dl.tap_df("""
SELECT TOP 150
  a.source_id, a.solution_type, a.parallax, a.parallax_error, a.pmra, a.pmra_error, a.pmdec, a.pmdec_error,
  a.acceleration_ra, a.acceleration_ra_error, a.acceleration_dec, a.acceleration_dec_error, a.gof, a.significance,
  g.phot_g_mean_mag, g.ruwe
FROM gaiadr4.nss_acceleration_astro AS a
JOIN gaiadr4.gaia_source AS g ON a.source_id = g.source_id
WHERE a.solution_type LIKE 'Acceleration%'
  AND g.phot_g_mean_mag < 11.5
  AND a.parallax > 5.0
  AND a.gof < 3.0
  AND SQRT(a.acceleration_ra*a.acceleration_ra + a.acceleration_dec*a.acceleration_dec) > 0.25
""", timeout=60)
print(f"Fetched {len(acc_bright)} bright Acceleration7 candidates from TAP; pulling their Golden Sample epochs...")
ep_acc = dl.fetch_ids_fast("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample", acc_bright["source_id"].astype(int).tolist(), max_workers=16)
print(f"Found {ep_acc['source_id'].nunique() if len(ep_acc) else 0} Acceleration7 stars in Golden Sample!")

# Benchmark 5p single stars: clean astrometric_params==5, ruwe<1.05, not in nss_acceleration_astro, unreliable_astrometry==False
acc_sids = set(acc["source_id"].astype(int)) if len(acc) else set()
clean_5p = gs[
    (gs["ruwe"] < 1.05) &
    (gs["astrometric_params"] == 5) &
    (~gs["source_id"].isin(acc_sids)) &
    (gs["astrometry_origin"].astype(str).str.contains("AGIS|SINGLE|PRIMARY|0|1", case=False, na=True))
].copy()
# Check what astrometric_params values exist
print("astrometric_params value counts:", gs["astrometric_params"].value_counts().to_dict())
if len(clean_5p) < 50:
    # Use the most common single-star astrometric_params & astrometry_origin
    top_orig = gs["astrometry_origin"].value_counts().index[0]
    clean_5p = gs[(gs["ruwe"] < 1.05) & (gs["astrometry_origin"] == top_orig) & (~gs["source_id"].isin(acc_sids))].copy()

res_5p = []
for _, row in clean_5p.head(100).iterrows():
    sid = int(row["source_id"])
    sub = ep_all[ep_all["source_id"] == sid]
    d = dl.collapse_to_transits(sub, only_agis=True, include_aen=True)
    if len(d) < 20:
        continue
    # Fit both standard (J2017.5) and with colour_factor_al diagnostic
    f5 = dl.fit_transit_wls(d, order=1, t_col="t_yr_2017_5")
    plx_f, plx_fe = float(f5["beta"][2]), float(f5["se"][2])
    pmra_f, pmdec_f = float(f5["beta"][3]), float(f5["beta"][4])
    res_5p.append({
        "source_id": sid, "n_tr": len(d), "g_mag": float(row["phot_g_mean_mag"]),
        "bp_rp": float(row["bp_rp"]) if pd.notna(row["bp_rp"]) else np.nan,
        "ruwe": float(row["ruwe"]),
        "plx_cat": float(row["parallax"]), "plx_cat_e": float(row["parallax_error"]),
        "plx_fit": plx_f, "plx_fit_e": plx_fe,
        "dplx_uas": (plx_f - float(row["parallax"])) * 1000.0,
        "z_plx": (plx_f - float(row["parallax"])) / float(row["parallax_error"]),
        "pmra_cat": float(row["pmra"]), "pmra_fit": pmra_f,
        "dpmra_uas_yr": (pmra_f - float(row["pmra"])) * 1000.0,
        "pmdec_cat": float(row["pmdec"]), "pmdec_fit": pmdec_f,
        "dpmdec_uas_yr": (pmdec_f - float(row["pmdec"])) * 1000.0,
        "chi2_dof": f5["chi2_dof"],
    })
df5 = pd.DataFrame(res_5p)

# Benchmark 7p Acceleration7 controls (from both shards + bright query!)
res_7p = []
ep_7_comb = pd.concat([ep_all, ep_acc], ignore_index=True) if len(ep_acc) else ep_all
acc_comb = pd.concat([acc, acc_bright], ignore_index=True).drop_duplicates("source_id")
ep_7_sids = set(ep_7_comb["source_id"].astype(int))
for _, row in acc_comb.iterrows():
    sid = int(row["source_id"])
    if sid not in ep_7_sids:
        continue
    d = dl.collapse_to_transits(ep_7_comb[ep_7_comb["source_id"] == sid], only_agis=True, include_aen=True)
    if len(d) < 20:
        continue
    order = 3 if "Jerk" in str(row["solution_type"]) else 2
    f7 = dl.fit_transit_wls(d, order=order, t_col="t_yr_2017_5")
    res_7p.append({
        "source_id": sid, "n_tr": len(d),
        "plx_cat": float(row["parallax"]), "plx_fit": float(f7["beta"][2]),
        "dplx_uas": (float(f7["beta"][2]) - float(row["parallax"])) * 1000.0,
        "ara_cat": float(row["acceleration_ra"]), "ara_cat_e": float(row["acceleration_ra_error"]),
        "ara_fit": float(f7["beta"][5]), "ara_fit_e": float(f7["se"][5]),
        "dara": float(f7["beta"][5]) - float(row["acceleration_ra"]),
        "adec_cat": float(row["acceleration_dec"]), "adec_cat_e": float(row["acceleration_dec_error"]),
        "adec_fit": float(f7["beta"][6]), "adec_fit_e": float(f7["se"][6]),
        "dadec": float(f7["beta"][6]) - float(row["acceleration_dec"]),
        "chi2_dof": f7["chi2_dof"],
    })
df7 = pd.DataFrame(res_7p)

print("\n" + "="*80)
print(f"CALIBRATION SUMMARY: N_5p = {len(df5)}, N_7p = {len(df7)}")
print("="*80)
if len(df5) > 0:
    print(f"[5p SINGLE STARS (N={len(df5)})]")
    print(f"  Δplx (fit - cat): median = {df5['dplx_uas'].median():+.2f} uas, MAD = {stats.median_abs_deviation(df5['dplx_uas']):.2f} uas, IQR = [{df5['dplx_uas'].quantile(0.25):+.2f}, {df5['dplx_uas'].quantile(0.75):+.2f}] uas")
    print(f"  |z_plx| <= 1: {(df5['z_plx'].abs()<=1).mean()*100:.1f}%, <= 2: {(df5['z_plx'].abs()<=2).mean()*100:.1f}%, median |z| = {df5['z_plx'].abs().median():.2f}")
    print(f"  Δpmra:  median = {df5['dpmra_uas_yr'].median():+.2f} uas/yr, MAD = {stats.median_abs_deviation(df5['dpmra_uas_yr']):.2f} uas/yr")
    print(f"  Δpmdec: median = {df5['dpmdec_uas_yr'].median():+.2f} uas/yr, MAD = {stats.median_abs_deviation(df5['dpmdec_uas_yr']):.2f} uas/yr")
    print(f"  Transit chi2/dof: median = {df5['chi2_dof'].median():.3f}, IQR = [{df5['chi2_dof'].quantile(0.25):.3f}, {df5['chi2_dof'].quantile(0.75):.3f}]")
    df5.to_parquet(os.path.join(dl.DATA_DIR, "calib_5p_controls.parquet"), index=False)

if len(df7) > 0:
    z_ra = df7["dara"] / df7["ara_cat_e"]
    z_dec = df7["dadec"] / df7["adec_cat_e"]
    print(f"\n[7p ACCELERATION7 STARS (N={len(df7)})]")
    print(f"  Δplx: median = {df7['dplx_uas'].median():+.2f} uas, MAD = {stats.median_abs_deviation(df7['dplx_uas']):.2f} uas")
    print(f"  Δaccel_ra:  median = {df7['dara'].median():+.4f} mas/yr^2, MAD = {stats.median_abs_deviation(df7['dara']):.4f}, Pearson r = {df7['ara_fit'].corr(df7['ara_cat']):.6f}")
    print(f"  Δaccel_dec: median = {df7['dadec'].median():+.4f} mas/yr^2, MAD = {stats.median_abs_deviation(df7['dadec']):.4f}, Pearson r = {df7['adec_fit'].corr(df7['adec_cat']):.6f}")
    print(f"  Median |z_accel_ra| = {z_ra.abs().median():.2f}, |z_accel_dec| = {z_dec.abs().median():.2f}")
    df7.to_parquet(os.path.join(dl.DATA_DIR, "calib_7p_controls.parquet"), index=False)

# AW Per exact split-half diagnostic (resolving Claude P1-5 / Codex C4!)
print("\n[AW PER (174489098011145216) TRANSIT-LEVEL SPLIT-HALF RESOLUTION]")
aw_ep = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "golden_epoch_4flagships.parquet"))
aw_ep = aw_ep[aw_ep["source_id"] == 174489098011145216]
d_aw = dl.collapse_to_transits(aw_ep, only_agis=True, include_aen=True)
t_med = d_aw["t_yr_2017_5"].median()
for lbl, sub in [("FULL (69 tr)", d_aw), ("HALF-1 (<=med)", d_aw[d_aw["t_yr_2017_5"] <= t_med]), ("HALF-2 (>med)", d_aw[d_aw["t_yr_2017_5"] > t_med])]:
    f = dl.fit_transit_wls(sub, order=1, t_col="t_yr_2017_5")
    f7 = dl.fit_transit_wls(sub, order=2, t_col="t_yr_2017_5")
    print(f"  {lbl:16s} N_tr={len(sub):2d}: 5p plx={f['beta'][2]:.4f}±{f['se'][2]:.4f} (chi2/dof={f['chi2_dof']:.2f}) | 7p plx={f7['beta'][2]:.4f}±{f7['se'][2]:.4f} (|a|={np.hypot(f7['beta'][5],f7['beta'][6]):.4f})")
# Also check official 5p parallax of AW Per from all_source_astrometry!
aw_asa = dl.tap_df("SELECT source_id, parallax, parallax_error, pmra, pmdec, ruwe, astrometric_excess_noise FROM gaiadr4.all_source_astrometry WHERE source_id = 174489098011145216")
aw_gs = dl.tap_df("SELECT source_id, parallax, parallax_error, pmra, pmdec, ruwe, astrometry_origin FROM gaiadr4.gaia_source WHERE source_id = 174489098011145216")
print("  Official all_source_astrometry (5p):", aw_asa.to_dict(orient="records"))
print("  Official gaia_source (VIM replaced):", aw_gs.to_dict(orient="records"))

summary = {
    "n_5p": int(len(df5)),
    "n_7p": int(len(df7)),
    "plx_5p_med_uas": float(df5["dplx_uas"].median()) if len(df5) else None,
    "plx_5p_mad_uas": float(stats.median_abs_deviation(df5["dplx_uas"])) if len(df5) else None,
    "plx_5p_z_med": float(df5["z_plx"].abs().median()) if len(df5) else None,
    "pmra_5p_mad_uas_yr": float(stats.median_abs_deviation(df5["dpmra_uas_yr"])) if len(df5) else None,
    "pmdec_5p_mad_uas_yr": float(stats.median_abs_deviation(df5["dpmdec_uas_yr"])) if len(df5) else None,
    "chi2_dof_5p_med": float(df5["chi2_dof"].median()) if len(df5) else None,
    "acc_7p_corr_ra": float(df7["ara_fit"].corr(df7["ara_cat"])) if len(df7) else None,
    "acc_7p_corr_dec": float(df7["adec_fit"].corr(df7["adec_cat"])) if len(df7) else None,
    "acc_7p_mad_ra": float(stats.median_abs_deviation(df7["dara"])) if len(df7) else None,
    "acc_7p_mad_dec": float(stats.median_abs_deviation(df7["dadec"])) if len(df7) else None,
}
with open(os.path.join(dl.RES_DIR, "step2_epoch_engine_calibration.json"), "w") as fp:
    json.dump(summary, fp, indent=2)
print("\nSaved step2_epoch_engine_calibration.json!")
