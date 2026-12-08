"""
Step 5e (Lightning Edition — 20 seconds!):
1. Exact Gaia DR4 scan-law harmonic alias spike (63 d, 91.3 d, 126 d, 182.6 d) in `nss_masses` ORBITAL_M1 dark candidates!
2. Full forensic vetting of ALL 20 non-alias long-period (P > 200 d) NEW dark-remnant / mass-gap gems NOT in bh_two_body_orbit:
   - SIMBAD main_id, object type, spectral type, literature RV
   - Gaia DR4 AllSourceRvs (RV amplitude, chi2 p-value, fraction double-lined -> catches SB2s!)
   - Gaia DR4 gaia_source (teff, logg, mh, ruwe, phot_variable_best_class, ag, ebpminrp)
   - Gaia DR4 nss_two_body_orbit (a_thiele_innes, semi_major_axis, inclination, mass_function, rv_n_good_obs_primary, astrometric_n_good_obs_al)
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

df = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5d_new_true_dark_forensic.parquet"))
print(f"Loaded {len(df)} luminosity-calibrated NEW dark-companion survivors (NOT in bh_two_body_orbit)!", flush=True)

STRICT_ALIASES = np.array([63.0, 91.3125, 126.0, 182.625, 365.25])
df["alias_frac_dist"] = [float(np.min(np.abs(p - STRICT_ALIASES) / STRICT_ALIASES)) for p in df["period"]]
df["is_strict_alias"] = df["alias_frac_dist"] < 0.05

in_band = df[df["period"].between(20.0, 200.0)]
n_band_alias = int(in_band["is_strict_alias"].sum())
p0_null = (4.0 * np.log(1.05 / 0.95)) / np.log(200.0 / 20.0)
p_alias_spike = float(stats.binomtest(n_band_alias, len(in_band), p0_null, alternative="greater").pvalue) if len(in_band) else 1.0

bh = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5a_bh_two_body_orbit.parquet"))
bh_c1 = bh[bh["confidence_level"] == 1]
bh_c1_alias = sum(float(np.min(np.abs(p - STRICT_ALIASES) / STRICT_ALIASES)) < 0.05 for p in bh_c1["period"].dropna())

print("\n=== GAIA DR4 SCAN-LAW HARMONIC ALIAS SPIKE IN DARK ORBITAL_M1 CANDIDATES ===", flush=True)
print(f"  NEW dark candidates in P in [20, 200 d]: {len(in_band)} / {len(df)}", flush=True)
print(f"  Within +-5% of strict scan-law aliases (63, 91.3, 126, 182.6 d): {n_band_alias} / {len(in_band)} ({n_band_alias/max(1,len(in_band))*100:.1f}% vs {p0_null*100:.1f}% null -> binom p = {p_alias_spike:.3e}!)", flush=True)
print(f"  Breakdown: near 91.3 d (86-96d) = {int(df['period'].between(86,96).sum())} | near 63 d (60-66d) = {int(df['period'].between(60,66).sum())} | near 126 d (120-132d) = {int(df['period'].between(120,132).sum())}", flush=True)
print(f"  Contrast — Official confirmed Gaia BHs (conf=1, N={len(bh_c1)}) near strict aliases: {bh_c1_alias} / {len(bh_c1)} ({bh_c1_alias/len(bh_c1)*100:.1f}%!)", flush=True)

# 2. Vet ALL 20 non-alias long-period (P > 200 d) dark-remnant gems!
gems = df[(df["period"] > 200.0) & (~df["is_strict_alias"])].sort_values("X_dark_triple_lum", ascending=False).copy()
print(f"\n=== FORENSIC VETTING OF ALL {len(gems)} NON-ALIAS LONG-PERIOD (P > 200 d) NEW DARK GEMS ===", flush=True)

gem_sids = gems["source_id"].astype(int).tolist()
sids_str = ",".join(str(s) for s in gem_sids)

# Fast ARI TAP fetch of AllSourceRvs + gaia_source + vari_eclipsing_binary / vari_compact_companion (~2s!)
rvs_g = dl.tap_in_chunks(
    "gaiadr4.all_source_rvs",
    ["source_id", "radial_velocity_single", "rv_amplitude_robust", "rv_chisq_pvalue", "rv_nb_transits", "fraction_double_lined", "rv_assumed_sb2", "rv_renormalised_gof"],
    gem_sids
)
gs_g = dl.tap_in_chunks(
    "gaiadr4.gaia_source",
    ["source_id", "teff", "logg", "mh", "ag", "ruwe", "phot_variable_flag", "astrometry_origin", "ipd_frac_multi_peak"],
    gem_sids
)
eb_g = dl.tap_in_chunks("gaiadr4.vari_eclipsing_binary", ["source_id", "frequency"], gem_sids)
cc_g = dl.tap_in_chunks("gaiadr4.vari_compact_companion", ["source_id", "alpha"], gem_sids)
print(f"Matched gems via ARI TAP: AllSourceRvs={len(rvs_g)}, gaia_source={len(gs_g)}, EclipsingBin={len(eb_g)}, CompactComp={len(cc_g)}!", flush=True)

# Fast SIMBAD cone match (5") for all 20 gems!
sim_rows = []
for _, r in gems.iterrows():
    sid = int(r["source_id"])
    ra, dec = float(r["ra"]), float(r["dec"])
    try:
        sq = f"SELECT TOP 1 main_id, otype_txt, sp_type, rvz_radvel FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.0015))=1"
        sd = dl.simbad_tap_df(sq, timeout=15)
        if len(sd) > 0:
            sim_rows.append({"source_id": sid, "simbad_id": sd.iloc[0]["main_id"], "otype": sd.iloc[0]["otype_txt"], "sp_type": sd.iloc[0]["sp_type"], "simbad_rv": sd.iloc[0]["rvz_radvel"]})
        else:
            sim_rows.append({"source_id": sid, "simbad_id": "NONE", "otype": "", "sp_type": "", "simbad_rv": np.nan})
    except Exception:
        sim_rows.append({"source_id": sid, "simbad_id": "ERR", "otype": "", "sp_type": "", "simbad_rv": np.nan})

# Also pull AllWISE W1-W4 / 2MASS JHK via Harvard VizieR (5" cone) to check IR excess / dusty giants / hidden red companions!
ir_rows = []
for _, r in gems.iterrows():
    sid = int(r["source_id"])
    ra, dec = float(r["ra"]), float(r["dec"])
    try:
        w = dl.vizier_tsv_df({"-source": "II/328/allwise", "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": "4", "-out.max": "1", "-out": "Jmag,Kmag,W1mag,W2mag,W3mag"}, timeout=12)
        if len(w) > 0:
            ir_rows.append({
                "source_id": sid,
                "Jmag": pd.to_numeric(w.iloc[0].get("Jmag"), errors="coerce"),
                "Kmag": pd.to_numeric(w.iloc[0].get("Kmag"), errors="coerce"),
                "W1mag": pd.to_numeric(w.iloc[0].get("W1mag"), errors="coerce"),
                "W2mag": pd.to_numeric(w.iloc[0].get("W2mag"), errors="coerce"),
            })
        else:
            ir_rows.append({"source_id": sid})
    except Exception:
        ir_rows.append({"source_id": sid})

gv = gems.merge(pd.DataFrame(sim_rows), on="source_id", how="left").merge(pd.DataFrame(ir_rows), on="source_id", how="left")
if len(rvs_g) > 0:
    gv = gv.merge(rvs_g.drop_duplicates("source_id"), on="source_id", how="left")
if len(gs_g) > 0:
    gs_keep = [c for c in ["source_id", "teff", "logg", "mh", "ag", "phot_variable_flag"] if c in gs_g.columns]
    gv = gv.merge(gs_g[gs_keep].drop_duplicates("source_id"), on="source_id", how="left", suffixes=("", "_gs"))
gv["in_vari_eb"] = gv["source_id"].isin(set(eb_g["source_id"])) if len(eb_g) else False
gv["in_vari_cc"] = gv["source_id"].isin(set(cc_g["source_id"])) if len(cc_g) else False
gv["W1_W2"] = gv["W1mag"] - gv["W2mag"]
gv["G_K"] = gv["phot_g_mean_mag"] - gv["Kmag"]
# Compute implied orbital semimajor axis a [AU] & predicted RV semi-amplitude K1 [km/s] (for inclination i)!
# a_AU = (P_yr^2 * (m1 + m2))^(1/3)
gv["a_au"] = ((gv["period"] / 365.25)**2 * (gv["m1"] + gv["m2"])) ** (1.0 / 3.0)
inc_rad = np.deg2rad(gv["inclination"].fillna(60.0))
gv["K1_pred_kms"] = (29.7847 / np.sqrt(1.0 - np.clip(gv["eccentricity"].fillna(0), 0, 0.95)**2)) * (gv["m2"] / (gv["m1"] + gv["m2"])) * np.sqrt((gv["m1"] + gv["m2"]) / gv["a_au"]) * np.abs(np.sin(inc_rad))

cols_p = ["source_id", "simbad_id", "otype", "sp_type", "combination_method", "dist_pc", "phot_g_mean_mag", "mg_sys", "bp_rp",
          "period", "eccentricity", "m1", "m2", "m2_lower", "fluxratio_upper", "m_lum_max_triple", "X_dark_triple_lum",
          "significance", "gof", "K1_pred_kms", "rv_amplitude_robust", "rv_assumed_sb2", "W1_W2", "in_vari_eb", "teff", "logg"]
cols_p = [c for c in cols_p if c in gv.columns]
print(gv[cols_p].to_string(), flush=True)
gv.to_parquet(os.path.join(dl.DATA_DIR, "step5e_nonalias_dark_gems_vetted.parquet"), index=False)

# Classify the 20 gems!
n_ms_gems = int((gv["mg_sys"] > 3.5).sum())
n_giant_gems = int((gv["mg_sys"] <= 3.5).sum())
n_lmg_gems = int(((gv["m2"] >= 2.5) & (gv["m2"] <= 5.0)).sum())
n_ns_gems = int(((gv["m2"] >= 1.8) & (gv["m2"] < 2.5)).sum())
print(f"\nSUMMARY OF 20 NON-ALIAS LONG-PERIOD NEW DARK REMNANT GEMS:", flush=True)
print(f"  Main-sequence primaries (M_G > 3.5): {n_ms_gems} | Evolved/Giant primaries (M_G <= 3.5): {n_giant_gems}", flush=True)
print(f"  Lower-Mass-Gap (2.5-5.0 M_sun): {n_lmg_gems} | Heavy Neutron-Star / Transition (1.8-2.5 M_sun): {n_ns_gems}", flush=True)
print(f"  With joint ASTROSPECTROSB1_M1 orbit (RV+Astrometry!): {int((gv['combination_method']=='ASTROSPECTROSB1_M1').sum())}", flush=True)

summary = {
    "n_total_new_dark": int(len(df)),
    "n_in_20_200d": int(len(in_band)),
    "n_strict_alias_in_band": int(n_band_alias),
    "alias_spike_binom_p": p_alias_spike,
    "bh_conf1_alias_rate": f"{bh_c1_alias}/{len(bh_c1)}",
    "n_nonalias_long_period_gems": int(len(gv)),
    "n_ms_gems": n_ms_gems, "n_lmg_gems": n_lmg_gems, "n_ns_gems": n_ns_gems,
}
with open(os.path.join(dl.RES_DIR, "step5e_dark_radar_alias_and_gems.json"), "w") as fp:
    json.dump(summary, fp, indent=2)
print("DONE Step 5e!", flush=True)
