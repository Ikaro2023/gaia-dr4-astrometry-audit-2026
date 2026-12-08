import os, re, requests
import numpy as np
import pandas as pd
from scipy import stats
import sys
sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\scripts")
from gaia_cdn_fast import fetch_ids_fast, get_table_index, fetch_regions_fast

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
RES = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\results"
os.makedirs(RES, exist_ok=True)

nsd = pd.read_parquet(os.path.join(DATA, "NearestStarsDynamics.parquet"))
acc = nsd[nsd["model_type"] == "acc"].copy()
lin = nsd[nsd["model_type"] == "lin"].copy()

print("="*85)
print("TRACK 1A: CLAUDE (c4) GAIA DR4 RVS KILL TEST ON 6 EXTREME NORTHERN M DWARFS + TABIT")
print("="*85)
mdw7_ids = [922225002820369152, 1810616448010879488, 3377365057060447616, 786834302080370304, 1412645602995521920, 1470462322431834880, 3288921720025503360]
quiet_ids = [2452378776434477184, 4900108950849461248, 6847167606385195648, 2552925644460225152, 5164120762333028736]
all_c4 = mdw7_ids + quiet_ids
df_gs_rv = fetch_ids_fast("Gaia/gdr4/GaiaSource", all_c4, columns=[
    "source_id", "phot_g_mean_mag", "radial_velocity", "radial_velocity_error",
    "rv_nb_transits", "rv_chisq_pvalue", "rv_amplitude_robust", "rv_renormalised_gof", "ruwe"
], max_workers=8)
df_all_rv = fetch_ids_fast("Gaia/gdr4/All-source/AllSourceRvs", all_c4, columns=[
    "source_id", "radial_velocity_single", "radial_velocity_single_error", "rv_nb_transits",
    "rv_chisq_pvalue", "rv_renormalised_gof", "rv_amplitude_robust", "rv_std_dev_robust",
    "rv_uwe_robust", "rv_abbe_value", "rv_time_duration", "rv_expected_sig_to_noise"
], max_workers=8)
print(f"GaiaSource rows={len(df_gs_rv)}, AllSourceRvs rows={len(df_all_rv)}")
if len(df_all_rv) > 0:
    m_rv = df_all_rv.merge(acc[["source_id", "common_name", "sptype", "dec", "g_mag", "n_rv_spec", "rv_spect", "accel_spect", "accel_spect_error", "accel_tan", "accel_tan_snr"]], on="source_id", how="left")
    m_rv["pred_5p5yr_drift_kms"] = m_rv["accel_spect"] * 5.5 / 1000.0
    m_rv["as_snr"] = m_rv["accel_spect"] / m_rv["accel_spect_error"]
    show_c = [c for c in ["common_name", "sptype", "dec", "g_mag", "accel_spect", "as_snr", "pred_5p5yr_drift_kms", "radial_velocity_single", "radial_velocity_single_error", "rv_nb_transits", "rv_chisq_pvalue", "rv_amplitude_robust", "rv_std_dev_robust", "rv_abbe_value", "rv_renormalised_gof"] if c in m_rv.columns]
    print(m_rv.sort_values("accel_spect", ascending=False)[show_c].to_string(index=False))
    m_rv.to_parquet(os.path.join(DATA, "dace_extreme_dr4_rvs.parquet"))

print("\n" + "="*85)
print("TRACK 1B: CLAUDE (b1) VAN MAANEN'S STAR & ALL 4 10-PC WDs IN GaiaExoplanetCandidates")
print("="*85)
wd4_ids = [2552928187080872832, 2349916559152267008, 470826482637310848, 4698424845771339520]
df_mo = fetch_ids_fast("Gaia/gdr4/Non-single_stars/NssMultipleOrbits", wd4_ids, max_workers=4)
df_2b = fetch_ids_fast("Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit", wd4_ids, max_workers=4)
df_ma = fetch_ids_fast("Gaia/gdr4/Non-single_stars/NssMasses", wd4_ids, max_workers=4)
df_asa = fetch_ids_fast("Gaia/gdr4/All-source/AllSourceAstrometry", wd4_ids, columns=["source_id", "parallax", "parallax_error", "pmra", "pmdec", "ruwe", "astrometric_excess_noise"], max_workers=4)
df_sp = fetch_ids_fast("Gaia/gdr4/SpuriousSignal", wd4_ids, columns=["source_id", "astro_scanangle_sig35", "phot_g_scanangle_sig24"], max_workers=4)
print(f"CDN WD4 results: NssMultipleOrbits={len(df_mo)}, NssTwoBodyOrbit={len(df_2b)}, NssMasses={len(df_ma)}, ASA={len(df_asa)}, Spurious={len(df_sp)}")
if len(df_asa) > 0:
    print("\nWD4 AllSourceAstrometry (5p baseline):")
    print(df_asa.to_string(index=False))
if len(df_mo) > 0:
    print("\nWD4 NssMultipleOrbits:")
    print(df_mo.T.dropna().to_string())
if len(df_2b) > 0:
    print("\nWD4 NssTwoBodyOrbit:")
    c2 = [c for c in ["source_id", "nss_solution_type", "parallax", "parallax_error", "pmra", "pmdec", "period", "period_error", "eccentricity", "a_thiele_innes", "b_thiele_innes", "f_thiele_innes", "g_thiele_innes", "goodness_of_fit", "significance"] if c in df_2b.columns]
    print(df_2b[c2].to_string(index=False))
if len(df_ma) > 0:
    print("\nWD4 NssMasses:")
    print(df_ma.to_string(index=False))
if len(df_sp) > 0:
    print("\nWD4 SpuriousSignal:")
    print(df_sp.to_string(index=False))

# Exact Claude (b1) Model-Prediction Difference for van Maanen's Star!
if len(df_mo) > 0 and (df_mo["source_id"] == 2552928187080872832).any():
    r_mo = df_mo[df_mo["source_id"] == 2552928187080872832].iloc[0]
    r_nsd = acc[acc["source_id"] == 2552928187080872832].iloc[0]
    r_lin = lin[lin["source_id"] == 2552928187080872832].iloc[0]
    print("\n--- EXACT CLAUDE (b1) VAN MAANEN'S STAR MODEL-PREDICTION DIFFERENCE ---")
    print(f"  NSD ref_epoch = {r_nsd['ref_epoch']}, MO ref_epoch = {r_mo.get('ref_epoch', 2017.5)}")
    for k in ["parallax", "pmra", "pmdec"]:
        print(f"  {k:10s}: MO={r_mo[k]:+.5f} | NSD_acc={r_nsd[k]:+.5f} | NSD_lin={r_lin[k]:+.5f} | diff(MO-NSD_acc)={r_mo[k]-r_nsd[k]:+.5f}")
    ara_mo = r_mo.get("acceleration_ra", r_mo.get("accel_ra", 0.0))
    adec_mo = r_mo.get("acceleration_dec", r_mo.get("accel_dec", 0.0))
    jra_mo = r_mo.get("jerk_ra", r_mo.get("deriv_accel_ra", 0.0))
    jdec_mo = r_mo.get("jerk_dec", r_mo.get("deriv_accel_dec", 0.0))
    for vname, val in [("ara_mo", ara_mo), ("adec_mo", adec_mo), ("jra_mo", jra_mo), ("jdec_mo", jdec_mo)]:
        print(f"  {vname} = {val}")
    ara_mo = 0.0 if pd.isna(ara_mo) else float(ara_mo)
    adec_mo = 0.0 if pd.isna(adec_mo) else float(adec_mo)
    jra_mo = 0.0 if pd.isna(jra_mo) else float(jra_mo)
    jdec_mo = 0.0 if pd.isna(jdec_mo) else float(jdec_mo)
    # Propagate over DR4 5.5 yr window: t in [-2.75, +2.75] yr around 2017.5!
    t = np.linspace(-2.75, 2.75, 550)
    dpm_ra = float(r_mo["pmra"] - r_nsd["pmra"])
    dpm_dec = float(r_mo["pmdec"] - r_nsd["pmdec"])
    dacc_ra = ara_mo - float(r_nsd["accel_ra"] + r_nsd["persp_accel_ra"])
    dacc_dec = adec_mo - float(r_nsd["accel_dec"] + r_nsd["persp_accel_dec"])
    dra_poly = dpm_ra * t + 0.5 * dacc_ra * t**2 + (1.0/6.0) * jra_mo * t**3
    ddec_poly = dpm_dec * t + 0.5 * dacc_dec * t**2 + (1.0/6.0) * jdec_mo * t**3
    dra_poly -= dra_poly.mean(); ddec_poly -= ddec_poly.mean()
    dra_quad = 0.5 * dacc_ra * t**2; dra_quad -= dra_quad.mean()
    ddec_quad = 0.5 * dacc_dec * t**2; ddec_quad -= ddec_quad.mean()
    print(f"  Quadratic-only RMS (0.5*d_acc*t^2):     {np.sqrt(np.mean(dra_quad**2 + ddec_quad**2)):.4f} mas (max={np.max(np.hypot(dra_quad, ddec_quad)):.4f} mas)")
    print(f"  Full poly diff RMS (pm + acc + jerk):   {np.sqrt(np.mean(dra_poly**2 + ddec_poly**2)):.4f} mas (max={np.max(np.hypot(dra_poly, ddec_poly)):.4f} mas)")
    # Also check with linear trend removed (to check purely non-linear curvature difference!)
    c_ra = np.polyfit(t, dra_poly, 1); c_dec = np.polyfit(t, ddec_poly, 1)
    nl_ra = dra_poly - np.polyval(c_ra, t); nl_dec = ddec_poly - np.polyval(c_dec, t)
    print(f"  Non-linear residual RMS (after refitting linear PM): {np.sqrt(np.mean(nl_ra**2 + nl_dec**2)):.4f} mas (max={np.max(np.hypot(nl_ra, nl_dec)):.4f} mas)")

print("\n" + "="*85)
print("TRACK 1C: CLAUDE (b3) POPULATION COLLINEARITY TEST ACROSS NssMultipleOrbits (80 SHARDS)")
print("="*85)
_, all_mo_files = get_table_index("Gaia/gdr4/Non-single_stars/NssMultipleOrbits")
uniq_regs = sorted(set(x[0] for x in all_mo_files))
regs_mo = uniq_regs[::max(1, len(uniq_regs)//80)][:80]
df_mo_pop = fetch_regions_fast("Gaia/gdr4/Non-single_stars/NssMultipleOrbits", regs_mo, max_workers=12)
print(f"Fetched {len(df_mo_pop)} NssMultipleOrbits rows across {len(regs_mo)} sky regions!")
st_col = "solution_type" if "solution_type" in df_mo_pop.columns else "nss_solution_type"
print("Solution types:", df_mo_pop[st_col].value_counts().to_dict())
acc_ra_c = [c for c in df_mo_pop.columns if "accel" in c and "ra" in c and "err" not in c and "der" not in c][0]
acc_dec_c = [c for c in df_mo_pop.columns if "accel" in c and "dec" in c and "err" not in c and "der" not in c][0]
m_pop = df_mo_pop[acc_ra_c].notna() & df_mo_pop[acc_dec_c].notna() & (df_mo_pop["parallax"] > 0)
pop = df_mo_pop[m_pop].copy()
pm = np.hypot(pop["pmra"], pop["pmdec"])
an = np.hypot(pop[acc_ra_c], pop[acc_dec_c])
pop["abs_cos"] = np.abs(pop[acc_ra_c]*pop["pmra"] + pop[acc_dec_c]*pop["pmdec"]) / (an * pm)
pop["persp_scale"] = pm * pop["parallax"]
pop["pm_tot"] = pm
pop["a_norm"] = an
for st, grp in pop.groupby(st_col):
    if len(grp) >= 20:
        rho, p = stats.spearmanr(grp["persp_scale"], grp["abs_cos"])
        hi_pm = grp[grp["persp_scale"] > grp["persp_scale"].quantile(0.95)]
        lo_pm = grp[grp["persp_scale"] <= grp["persp_scale"].quantile(0.50)]
        mw_p = stats.mannwhitneyu(hi_pm["abs_cos"], lo_pm["abs_cos"], alternative="greater").pvalue
        print(f"  {st:34s}: N={len(grp):5d} | mean|cos|={grp['abs_cos'].mean():.4f} (iso=0.6366) | rho(|cos|,mu*plx)={rho:+.4f} (p={p:.2e}) | top5%={hi_pm['abs_cos'].mean():.4f} vs bot50%={lo_pm['abs_cos'].mean():.4f} (MW p={mw_p:.2e})")
vhi = pop[pop["persp_scale"] > 5000]
print(f"\n  EXTREME high-PM nearby subset (mu*plx > 5,000 mas^2/yr): N={len(vhi)}, mean|cos|={vhi['abs_cos'].mean():.4f}, frac(|cos|>0.9)={(vhi['abs_cos']>0.9).mean():.3f} (iso=0.287), binom_p={stats.binomtest(int((vhi['abs_cos']>0.9).sum()), len(vhi), 0.287, alternative='greater').pvalue if len(vhi)>0 else np.nan:.3e}")
if len(vhi) > 0:
    print(vhi.sort_values("persp_scale", ascending=False)[["source_id", st_col, "parallax", "pm_tot", "persp_scale", "a_norm", "abs_cos"]].head(15).to_string(index=False))
pop.to_parquet(os.path.join(DATA, "nss_multiple_orbits_pop80.parquet"))

print("\n" + "="*85)
print("TRACK 1D: SIMBAD + VIZIER PUBLISHED APPARENT RVs FOR ALL 19 NSD WDs (CLAUDE H1!)")
print("="*85)
wds = lin[lin["objtype"] == "WD"].sort_values("rv_astrom_error")
wd_rows = []
for _, r in wds.iterrows():
    ident = str(r["simbad"]).strip()
    rv_simbad, rv_err_simbad, rv_bib = np.nan, np.nan, ""
    try:
        resp = requests.get("https://simbad.cds.unistra.fr/simbad/sim-id", params={"output.format": "ASCII", "Ident": ident}, timeout=12)
        if resp.status_code == 200:
            for line in resp.text.splitlines():
                if line.startswith("Radial velocity:"):
                    m = re.search(r"Radial velocity:\s*([+-]?\d+\.?\d*)\s*(?:\[([^\]]+)\])?", line)
                    if m:
                        rv_simbad = float(m.group(1))
                        if m.group(2) and m.group(2).strip() != "~":
                            try: rv_err_simbad = float(m.group(2))
                            except: pass
                    m2 = re.search(r"(\d{4}[A-Za-z&.\d]+)", line)
                    if m2: rv_bib = m2.group(1)
    except Exception:
        pass
    wd_rows.append({
        "source_id": int(r["source_id"]), "common_name": r["common_name"], "simbad": ident,
        "sptype": r["sptype"], "mult": int(r["multiplicity"]),
        "rv_spect_nsd": r["rv_spect"], "rv_simbad": rv_simbad, "rv_simbad_err": rv_err_simbad, "rv_bib": rv_bib,
        "rv_astrom": r["rv_astrom"], "rv_astrom_err": r["rv_astrom_error"],
        "grav_shift_pred": r["grav_shift"], "mass": r["mass"], "radius": r["radius"]
    })
df_wd = pd.DataFrame(wd_rows)
df_wd["v_gr_obs"] = df_wd["rv_simbad"] - df_wd["rv_astrom"]
df_wd.to_parquet(os.path.join(DATA, "nsd_wds_simbad_gravredshift.parquet"))
print(df_wd[["common_name", "sptype", "mult", "rv_simbad", "rv_simbad_err", "rv_bib", "rv_astrom", "rv_astrom_err", "v_gr_obs", "grav_shift_pred"]].to_string(index=False))
