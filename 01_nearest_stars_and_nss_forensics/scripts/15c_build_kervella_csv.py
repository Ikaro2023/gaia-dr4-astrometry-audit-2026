import os
import numpy as np
import pandas as pd

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
RES = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\results"

nsd = pd.read_parquet(os.path.join(DATA, "NearestStarsDynamics.parquet"))
lin = nsd[nsd["model_type"] == "lin"].copy()
acc = nsd[nsd["model_type"] == "acc"].copy()
lin_map = lin.set_index("source_id")
rows = []

# 1. EV Lac negative error sentinel
for _, r in lin[lin["common_name"].fillna("").str.contains("EV Lac", case=False)].iterrows():
    rows.append({
        "category": "NSD_negative_error_sentinel",
        "common_name": r["common_name"],
        "source_id": int(r["source_id"]),
        "model_type": "lin",
        "column_flagged": "rv_astrom_error",
        "catalog_value": f"{r['rv_astrom_error']:.4f} km/s (rv_astrom={r['rv_astrom']:.3f})",
        "diagnostic_note": "Negative uncertainty sentinel (-0.001 km/s) in model_type='lin' row",
    })

# 2. Isolated rv_spect=NaN stars (white dwarfs) in model_type='acc' with accel_tan_snr > 2 & PM-collinear accel_tan
wds = acc[(acc["rv_spect"].isna()) & (acc["accel_tan_snr"] > 2.0)].copy()
mu = np.hypot(wds["pmra"], wds["pmdec"])
at = np.hypot(wds["accel_ra"], wds["accel_dec"])
wds["cos_pm_at"] = (wds["pmra"] * wds["accel_ra"] + wds["pmdec"] * wds["accel_dec"]) / np.maximum(mu * at, 1e-12)
pa = np.hypot(wds["persp_accel_ra"], wds["persp_accel_dec"])
wds["cos_pm_persp"] = (wds["pmra"] * wds["persp_accel_ra"] + wds["pmdec"] * wds["persp_accel_dec"]) / np.maximum(mu * pa, 1e-12)

for _, r in wds[wds["cos_pm_at"].abs() > 0.8].sort_values("accel_tan_snr", ascending=False).iterrows():
    sid = int(r["source_id"])
    sp = str(r.get("sptype", ""))
    rva = float(lin_map.loc[sid, "rv_astrom"]) if sid in lin_map.index else np.nan
    rvae = float(lin_map.loc[sid, "rv_astrom_error"]) if sid in lin_map.index else np.nan
    rows.append({
        "category": "NSD_missing_rv_persp_convention",
        "common_name": r["common_name"],
        "source_id": sid,
        "model_type": "acc",
        "column_flagged": "rv_spect / persp_accel / accel_tan",
        "catalog_value": f"accel_tan={r['accel_tan']:.4f} mas/yr2 (SNR={r['accel_tan_snr']:.1f}); lin rv_astrom={rva:.2f}+/-{rvae:.2f} km/s",
        "diagnostic_note": f"sptype={sp}; rv_spect=NaN; cos(persp_accel,pm)={r['cos_pm_persp']:.5f}; |cos(accel_tan,pm)|={abs(r['cos_pm_at']):.4f}",
    })

# 3. Tabit exact accel_tan from acc + accel_spect from lin
tl = lin[lin["common_name"].fillna("").str.contains("Tabit", case=False)].iloc[0]
ta = acc[acc["source_id"] == tl["source_id"]]
at_tab = float(ta.iloc[0]["accel_tan"]) if len(ta) else np.nan
rows.append({
    "category": "NSD_DACE_extreme_slope",
    "common_name": tl["common_name"],
    "source_id": int(tl["source_id"]),
    "model_type": "lin/acc",
    "column_flagged": "accel_spect",
    "catalog_value": f"accel_spect={tl['accel_spect']:+.2f}+/-{tl['accel_spect_error']:.2f} m/s/yr (acc accel_tan={at_tab:.4f} mas/yr2)",
    "diagnostic_note": "Implies ~21.6 mas/yr2 tangential accel for non-LOS orientation (isotropic P<3e-8) vs 0.005 observed; check DACE instrument offsets/aliasing",
})

# 4. 3 Northern M dwarfs with strong Gaia DR4 RVS tension
rvs = pd.read_parquet(os.path.join(DATA, "dace_extreme_dr4_rvs.parquet"))
for nm in ["GJ 1151", "G 144-25", "G 111-47"]:
    r = rvs[rvs["common_name"] == nm].iloc[0]
    dur = float(r["rv_time_duration"]) / 365.25
    D = float(r["accel_spect"]) * dur / 1000.0
    rows.append({
        "category": "NSD_DACE_high_slope_vs_DR4_RVS",
        "common_name": nm,
        "source_id": int(r["source_id"]),
        "model_type": "lin",
        "column_flagged": "accel_spect",
        "catalog_value": f"accel_spect={r['accel_spect']:+.1f}+/-{r['accel_spect_error']:.1f} m/s/yr",
        "diagnostic_note": f"DR4 RVS span={dur:.2f} yr (N={int(r['rv_nb_transits'])}), pred D={D:.2f} km/s (D/sqrt12={D/np.sqrt(12):.3f}) vs std_rob={r['rv_std_dev_robust']:.3f} km/s, p={r['rv_chisq_pvalue']:.5f}, Abbe={r['rv_abbe_value']:.3f}",
    })

# 5. External note: van Maanen's Star DR4 NSS vs NSD discrepancy
vm = lin[lin["source_id"] == 2552928187080872832].iloc[0]
rows.append({
    "category": "External_DR4_NSS_vs_NSD_discrepancy",
    "common_name": vm["common_name"],
    "source_id": int(vm["source_id"]),
    "model_type": "lin vs NssMultipleOrbits",
    "column_flagged": "NssMultipleOrbits.acceleration_ra/dec",
    "catalog_value": f"NSD rv_astrom={vm['rv_astrom']:.2f}+/-{vm['rv_astrom_error']:.2f} km/s vs NSS |a|=1.331 mas/yr2 (implies v_r~-940 km/s)",
    "diagnostic_note": "Outside NSD (DR4 NSS): 81-transit WLS on AGIS-used EpochAstrometryGoldenSample favors 6p perspective (rv_astrom=-15.2+/-3.7 km/s, BIC=134.2) vs NSS accel chi2=63,998 (chi2/dof=842)",
})

df_out = pd.DataFrame(rows)
out_csv = os.path.join(RES, "kervella_nsd_corrigendum_items.csv")
df_out.to_csv(out_csv, index=False)
print(df_out[["category", "common_name", "source_id", "catalog_value"]].to_string(index=False))
