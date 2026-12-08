import os, time, requests
import numpy as np
import pandas as pd
from scipy import stats

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
ARI = "https://gaia.ari.uni-heidelberg.de/tap/sync"

def tap_df(sql, timeout=45):
    for att in range(3):
        try:
            r = requests.post(ARI, data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"json","QUERY":sql}, timeout=timeout)
            if r.status_code == 200:
                j = r.json()
                cols = [m["name"] for m in j["metadata"]]
                df = pd.DataFrame(j["data"], columns=cols)
                for c in df.columns:
                    if df[c].dtype == object:
                        df[c] = df[c].replace({"NaN": np.nan, "Infinity": np.inf, "-Infinity": -np.inf})
                        try: df[c] = pd.to_numeric(df[c])
                        except Exception: pass
                return df
        except Exception as e:
            print(f"  TAP err {att+1}: {e}")
        time.sleep(2)
    return pd.DataFrame()

print("="*85)
print("TEST 1: CLAUDE (a1) REPULSIVE-CONFIGURATION DECOY ON 217,522 PAIRS (CORRECT UNITS: mas!)")
print("="*85)
rp15 = pd.read_parquet(os.path.join(DATA, "nss_resolved_pair_sample15.parquet"))
# Check exact units of ra_diff, dec_diff vs separation (mas)
m_curv = rp15["ra_diff"].notna() & rp15["dec_diff"].notna() & rp15["acceleration_ra_diff"].notna() & rp15["acceleration_dec_diff"].notna() & (rp15["separation"] > 0)
sub = rp15[m_curv].copy()
# Note: ra_diff is in deg (or mas)? Check ratio hypot(ra_diff*cos(dec), dec_diff)*3.6e6 / separation
dec_rad = np.deg2rad(sub["dec_primary"].values)
dra_mas = sub["ra_diff"].values * np.cos(dec_rad) * 3.6e6
ddec_mas = sub["dec_diff"].values * 3.6e6
r_chk = np.hypot(dra_mas, ddec_mas)
print(f"Unit check median(hypot(dra_mas, ddec_mas) / separation): {np.median(r_chk / sub['separation'].values):.6f}")
# Also check without cos(dec):
r_nocos = np.hypot(sub["ra_diff"].values * 3.6e6, ddec_mas)
print(f"Unit check without cos(dec):                            {np.median(r_nocos / sub['separation'].values):.6f}")
# Use whichever matches separation = 1.000!
if abs(np.median(r_chk / sub["separation"].values) - 1.0) < abs(np.median(r_nocos / sub["separation"].values) - 1.0):
    rx, ry = dra_mas, ddec_mas
    print("  -> Using ra_diff * cos(dec), dec_diff")
else:
    rx, ry = sub["ra_diff"].values * 3.6e6, ddec_mas
    print("  -> Using ra_diff (already cos-projected), dec_diff")

r_norm = np.hypot(rx, ry)
a1x, a1y = sub["acceleration_ra_primary"].values, sub["acceleration_dec_primary"].values
adx, ady = sub["acceleration_ra_diff"].values, sub["acceleration_dec_diff"].values
a2x, a2y = a1x + adx, a1y + ady
a1_norm = np.hypot(a1x, a1y)
a2_norm = np.hypot(a2x, a2y)
ad_norm = np.hypot(adx, ady)

sub["cos_ad_r"] = (adx*rx + ady*ry) / (ad_norm * r_norm)
sub["cos_a1_r"] = (a1x*rx + a1y*ry) / (a1_norm * r_norm)
sub["cos_a2_r"] = (a2x*rx + a2y*ry) / (a2_norm * r_norm)
sub["sep_arcsec"] = sub["separation"] / 1000.0

for st_lbl, st_mask in [
    ("ALL accel/jerk pairs (N=8,337)", np.ones(len(sub), dtype=bool)),
    ("ResolvedPairAccel/Jerk ONLY (PAIR_M1 parent!)", sub["solution_type"].isin(["ResolvedPairAcceleration", "ResolvedPairJerk"])),
    ("DiverseAccel/Jerk ONLY (non-Keplerian/triples)", sub["solution_type"].isin(["DiverseAcceleration", "DiverseJerk"])),
]:
    print(f"\n--- {st_lbl} (N={st_mask.sum()}) ---")
    s_df = sub[st_mask]
    for sig_cut in [3.0, 5.0, 10.0]:
        print(f"  [curv_sig > {sig_cut}]")
        for s0, s1 in [(0.0, 0.5), (0.5, 0.8), (0.8, 1.2), (1.2, 2.0), (2.0, 5.0), (5.0, 30.0)]:
            b = s_df[(s_df["sep_arcsec"] >= s0) & (s_df["sep_arcsec"] < s1) & (s_df["curvature_relative_motion_significance"] > sig_cut)]
            if len(b) == 0: continue
            n_att = int((b["cos_ad_r"] < -0.9).sum())
            n_rep = int((b["cos_ad_r"] > +0.9).sum())
            n_att2 = int(((b["cos_a1_r"] > +0.9) & (b["cos_a2_r"] < -0.9)).sum())
            n_rep2 = int(((b["cos_a1_r"] < -0.9) & (b["cos_a2_r"] > +0.9)).sum())
            p_bin = stats.binomtest(n_att, n_att + n_rep).pvalue if (n_att + n_rep) > 0 else np.nan
            print(f"    sep [{s0:4.1f}, {s1:4.1f})\": N={len(b):4d} | rel: att={n_att:3d}, rep={n_rep:3d}, R={n_att/max(n_rep,1):6.2f} (p={p_bin:.2e}) | both-star: att={n_att2:3d}, rep={n_rep2:3d}, R={n_att2/max(n_rep2,1):6.2f}")

print("\n" + "="*85)
print("TEST 2: WHITE DWARF persp_accel_tan MYSTERY + GRAVITATIONAL REDSHIFT (CLAUDE H1)")
print("="*85)
nsd = pd.read_parquet(os.path.join(DATA, "NearestStarsDynamics.parquet"))
acc = nsd[nsd["model_type"] == "acc"].copy()
lin = nsd[nsd["model_type"] == "lin"].copy()
wds_acc = acc[acc["objtype"] == "WD"].copy()
wds_lin = lin[lin["objtype"] == "WD"].copy()
# Compute implied v_r used in persp_accel_tan! Formula: a_persp [mas/yr^2] = 2.05543e-6 * plx [mas] * pm [mas/yr] * |v_r| [km/s]
wds_acc["vr_implied_from_persp"] = wds_acc["persp_accel_tan"] / (2.05543e-6 * wds_acc["parallax"] * wds_acc["pm"])
# Also check direction of persp_accel vs pm: dot(persp_accel, pm) / (|persp_accel|*|pm|) -> sign of v_r!
dot_p = wds_acc["persp_accel_ra"]*wds_acc["pmra"] + wds_acc["persp_accel_dec"]*wds_acc["pmdec"]
wds_acc["vr_signed_used"] = -np.sign(dot_p) * wds_acc["vr_implied_from_persp"]
# Check direction of accel_tan vs pm!
dot_a = wds_acc["accel_ra"]*wds_acc["pmra"] + wds_acc["accel_dec"]*wds_acc["pmdec"]
wds_acc["cos_atan_pm"] = dot_a / (wds_acc["accel_tan"] * wds_acc["pm"])
wds_acc["vr_from_atan"] = -dot_a / (2.05543e-6 * wds_acc["parallax"] * (wds_acc["pm"]**2))
m_wd = wds_acc.merge(wds_lin[["source_id", "rv_astrom", "rv_astrom_error"]], on="source_id", suffixes=("", "_lin"))
print(m_wd[["common_name", "multiplicity", "rv_spect", "grav_shift", "vr_signed_used", "vr_from_atan", "rv_astrom_lin", "rv_astrom_error_lin", "cos_atan_pm", "accel_tan_snr"]].sort_values("rv_astrom_error_lin").to_string(index=False))

print("\n" + "="*85)
print("TEST 3: CLAUDE (b1) van Maanen's Star & ALL 4 10-PC WDs IN GaiaExoplanetCandidates + (c4) 7 EXTREME M DWARFS RVS CHECK!")
print("="*85)
wd4_ids = [2552928187080872832, 2349916559152267008, 470826482637310848, 4698424845771339520]
mdw7_ids = [922225002820369152, 1810616448010879488, 3377365057060447616, 786834302080370304, 1412645602995521920, 1470462322431834880, 3288921720025503360]

print("--- (c4) Gaia DR4 RVS check on the 6 extreme Northern M dwarfs + Tabit ---")
sql_c4 = f"""
SELECT source_id, phot_g_mean_mag, radial_velocity, radial_velocity_error,
       rv_nb_transits, rv_chisq_pvalue, rv_amplitude_robust, rv_renormalised_gof, ruwe
FROM gaiadr4.gaia_source
WHERE source_id IN ({','.join(str(x) for x in mdw7_ids)})
"""
df_c4 = tap_df(sql_c4)
if len(df_c4) > 0:
    df_c4 = df_c4.merge(acc[["source_id", "common_name", "accel_spect", "accel_spect_error", "rv_spect", "accel_tan_snr"]], on="source_id", how="left")
    df_c4["pred_dr4_drift_kms"] = df_c4["accel_spect"] * 5.5 / 1000.0
    print(df_c4[["common_name", "phot_g_mean_mag", "accel_spect", "pred_dr4_drift_kms", "radial_velocity", "radial_velocity_error", "rv_nb_transits", "rv_chisq_pvalue", "rv_amplitude_robust", "rv_renormalised_gof"]].to_string(index=False))

print("\n--- (b1) van Maanen's Star & 4 10-pc WDs in nss_multiple_orbits / nss_two_body_orbit / gaia_source ---")
s_wd4 = ",".join(str(x) for x in wd4_ids)
df_wd_gs = tap_df(f"SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_excess_noise FROM gaiadr4.gaia_source WHERE source_id IN ({s_wd4})")
df_wd_asa = tap_df(f"SELECT source_id, parallax AS asa_plx, pmra AS asa_pmra, pmdec AS asa_pmdec, ruwe AS asa_ruwe FROM gaiadr4.all_source_astrometry WHERE source_id IN ({s_wd4})")
df_wd_mo = tap_df(f"SELECT * FROM gaiadr4.nss_multiple_orbits WHERE source_id IN ({s_wd4})")
df_wd_2b = tap_df(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({s_wd4})")
df_wd_ma = tap_df(f"SELECT * FROM gaiadr4.nss_masses WHERE source_id IN ({s_wd4})")
print("WD4 gaia_source vs all_source_astrometry vs NSD(acc):")
m_cmp = acc[acc["source_id"].isin(wd4_ids)][["source_id", "common_name", "parallax", "pmra", "pmdec", "accel_ra", "accel_dec", "accel_tan", "chi2"]].merge(df_wd_gs[["source_id", "parallax", "pmra", "pmdec", "ruwe"]], on="source_id", suffixes=("_nsd", "_gs")).merge(df_wd_asa, on="source_id", how="left")
print(m_cmp.to_string(index=False))
if len(df_wd_mo) > 0:
    print("\nWD4 in nss_multiple_orbits:")
    cols_mo = [c for c in ["source_id", "solution_type", "parallax", "pmra", "pmdec", "period", "eccentricity", "a_thiele_innes", "b_thiele_innes", "f_thiele_innes", "g_thiele_innes", "acceleration_ra", "acceleration_dec", "jerk_ra", "jerk_dec", "goodness_of_fit", "significance"] if c in df_wd_mo.columns]
    print(df_wd_mo[cols_mo].to_string(index=False))
if len(df_wd_2b) > 0:
    print("\nWD4 in nss_two_body_orbit:")
    cols_2b = [c for c in ["source_id", "nss_solution_type", "parallax", "pmra", "pmdec", "period", "eccentricity", "a_thiele_innes", "b_thiele_innes", "f_thiele_innes", "g_thiele_innes", "goodness_of_fit", "significance"] if c in df_wd_2b.columns]
    print(df_wd_2b[cols_2b].to_string(index=False))
if len(df_wd_ma) > 0:
    print("\nWD4 in nss_masses:")
    print(df_wd_ma.to_string(index=False))

# Check Claude (b1) exact model-prediction difference for van Maanen's Star!
vm_mo = df_wd_mo[df_wd_mo["source_id"] == 2552928187080872832]
vm_nsd = acc[acc["source_id"] == 2552928187080872832]
if len(vm_mo) > 0 and len(vm_nsd) > 0:
    r_mo = vm_mo.iloc[0]
    r_nsd = vm_nsd.iloc[0]
    print("\n--- CLAUDE (b1) VAN MAANEN'S STAR MODEL-PREDICTION DIFFERENCE (5.5-yr DR4 baseline, t in [-2.75, +2.75] yr) ---")
    t = np.linspace(-2.75, 2.75, 500)
    # Check ref_epoch difference! NSD ref_epoch vs DR4 ref_epoch (2017.5!)
    print(f"  NSD ref_epoch={r_nsd['ref_epoch']}, DR4 ref_epoch=2017.5")
    print(f"  d_pmra  (MO - NSD) = {r_mo['pmra'] - r_nsd['pmra']:+.4f} mas/yr")
    print(f"  d_pmdec (MO - NSD) = {r_mo['pmdec'] - r_nsd['pmdec']:+.4f} mas/yr")
    print(f"  d_plx   (MO - NSD) = {r_mo['parallax'] - r_nsd['parallax']:+.4f} mas")
    # Polynomial difference: d_ra(t) = d_pmra*t + 0.5*d_acc_ra*t^2 + (1/6)*jerk_ra*t^3
    d_pm_ra = r_mo["pmra"] - r_nsd["pmra"]
    d_pm_dec = r_mo["pmdec"] - r_nsd["pmdec"]
    d_acc_ra = r_mo.get("acceleration_ra", 0.0) - r_nsd["accel_ra"]
    d_acc_dec = r_mo.get("acceleration_dec", 0.0) - r_nsd["accel_dec"]
    j_ra = r_mo.get("jerk_ra", 0.0) if pd.notna(r_mo.get("jerk_ra", np.nan)) else 0.0
    j_dec = r_mo.get("jerk_dec", 0.0) if pd.notna(r_mo.get("jerk_dec", np.nan)) else 0.0
    print(f"  MO  accel=({r_mo.get('acceleration_ra'):+.4f}, {r_mo.get('acceleration_dec'):+.4f}), jerk=({j_ra:+.4f}, {j_dec:+.4f})")
    print(f"  NSD accel=({r_nsd['accel_ra']:+.4f}, {r_nsd['accel_dec']:+.4f}), persp=({r_nsd['persp_accel_ra']:+.4f}, {r_nsd['persp_accel_dec']:+.4f})")
    # Compute polynomial trajectories (mean-subtracted to remove constant ra/dec offset)
    poly_ra = d_pm_ra * t + 0.5 * d_acc_ra * t**2 + (1.0/6.0) * j_ra * t**3
    poly_dec = d_pm_dec * t + 0.5 * d_acc_dec * t**2 + (1.0/6.0) * j_dec * t**3
    poly_ra -= poly_ra.mean(); poly_dec -= poly_dec.mean()
    rms_poly = np.sqrt(np.mean(poly_ra**2 + poly_dec**2))
    max_poly = np.max(np.hypot(poly_ra, poly_dec))
    print(f"  Polynomial trajectory diff (MO_poly - NSD_poly) over [-2.75, +2.75] yr: RMS = {rms_poly:.3f} mas, MAX = {max_poly:.3f} mas!")
    # Check if linear + quadratic + cubic cancel!
    quad_only = np.sqrt(np.mean((0.5*d_acc_ra*t**2 - np.mean(0.5*d_acc_ra*t**2))**2 + (0.5*d_acc_dec*t**2 - np.mean(0.5*d_acc_dec*t**2))**2))
    print(f"  Quadratic-only RMS (without jerk/pm cancellation): {quad_only:.3f} mas!")
    print(f"  Ratio rms_poly / quad_only = {rms_poly / quad_only:.3f}")

print("\n" + "="*85)
print("TEST 4: CLAUDE (d2) 32 VIM CEPHEIDS CHROMATICITY LEAKAGE + HAUSMAN VARIANCE CHECK")
print("="*85)
cep = pd.read_parquet(os.path.join(DATA, "cepheids_vim_complete.parquet"))
# Hausman sigma for nested estimators: sqrt(|sigma_vim^2 - sigma_5p^2|)
cep["sig_hausman_uas"] = np.sqrt(np.abs((cep["vim_plx_err"]*1000)**2 - (cep["parallax_error"]*1000)**2))
cep["z_hausman"] = cep["dplx_uas"] / cep["sig_hausman_uas"]
cep["z_naive"] = cep["dplx_uas"] / (cep["parallax_error"]*1000)
for col in ["peak_to_peak_g", "bp_rp", "astro_scanangle_sig35", "phot_g_scanangle_sig24", "ruwe", "p_use"]:
    m = cep[col].notna() & cep["vim_d"].notna() & cep["dplx_uas"].notna()
    if m.sum() >= 10:
        r_d, p_d = stats.spearmanr(cep.loc[m, col], cep.loc[m, "vim_d"])
        r_p, p_p = stats.spearmanr(cep.loc[m, col], cep.loc[m, "dplx_uas"].abs())
        print(f"  Spearman with {col:24s}: |D_VIM| rho={r_d:+.3f} (p={p_d:.3e}) | |dplx| rho={r_p:+.3f} (p={p_p:.3e})")
print("\nTop 10 VIM Cepheids by |dplx_uas| (with Hausman Z vs naive Z):")
print(cep.reindex(cep["dplx_uas"].abs().sort_values(ascending=False).index)[["source_id", "phot_g_mean_mag", "bp_rp", "peak_to_peak_g", "ruwe", "vim_d", "vim_sig", "dplx_uas", "z_naive", "z_hausman", "astro_scanangle_sig35"]].head(10).to_string(index=False))

print("\n" + "="*85)
print("TEST 5: RESOLVED PAIR ORBIT (480 ORBITS) INFLATED MASS AUDIT")
print("="*85)
rpo = pd.read_parquet(os.path.join(DATA, "ResolvedPairOrbit.parquet"))
rpo["m_tot"] = rpo["mass_primary"].fillna(0) + rpo["mass_secondary"].fillna(0)
rpo["M_G1"] = rpo["phot_g_mag_primary"] + 5*np.log10(rpo["parallax"]/100.0)
rpo["M_G2"] = rpo["phot_g_mag_secondary"] + 5*np.log10(rpo["parallax"]/100.0)
print("Flag distribution:", rpo["flag"].value_counts(dropna=False).to_dict())
print("Median m_tot by flag:")
print(rpo.groupby("flag")[["mass_primary", "mass_secondary", "m_tot", "period", "gof"]].median().to_string())
print("\nTop 15 highest mass_primary or mass_secondary in ResolvedPairOrbit (flag, M_G1, M_G2):")
print(rpo.sort_values("m_tot", ascending=False)[["source_id", "source_id_secondary", "parallax", "period", "eccentricity", "mass_primary", "mass_secondary", "M_G1", "M_G2", "gof", "flag"]].head(15).to_string(index=False))
