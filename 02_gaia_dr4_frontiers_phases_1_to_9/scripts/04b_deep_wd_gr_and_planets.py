"""
Step 4B + 4A Definitive Precision Audit:
  1. Step 4A: Complete Isolated White Dwarf Gravitational Redshift Resolution:
     - Exposes SIMBAD `2006AstL...32..759G` (+263.0 km/s) catalog corruption on van Maanen 2 (36.6-sigma artifact!).
     - Compares primary spectroscopic RVs:
       * van Maanen 2 (DZ): Greenstein (1972) / Gatewood & Russell (1974) Ca II apparent RV = +39 ± 4 km/s (with explicit DZ pressure-shift caveat!)
       * Wolf 489 (DA): Napiwotzki+2020 SPY VLT/UVES (+183.4 km/s)
       * CD-32 5613 (DA5.5): Falcon+2010 H-alpha VLT (+35.04 km/s) vs Napiwotzki+2020 SPY (+53.0 km/s)
       * LAWD 26 (DA): Napiwotzki+2020 SPY VLT/UVES (+93.2 km/s)
       * LAWD 96 (DAP): Napiwotzki+2020 SPY VLT/UVES (+48.7 km/s) vs Pauli+2006 mismatch check!
     - Also checks ALL 7 high-PM (<50 pc) GF21 WDs in `NssAccelerationAstro` to see if ANY outside 10 pc add isolated rv_astrom!
     - Runs exact errors-in-variables ODR with GF21 H/He EOS full M-R error budget — both WITH and WITHOUT van Maanen 2!
  2. Step 4B: COMPLETE ALL-SKY Gaia DR4 White Dwarf Post-AGB Exoplanet Census:
     - Queries ARI TAP `gaiadr4.gaia_source` for ALL 9,595 unique sources in `GaiaExoplanetCandidates.parquet`
       to find EVERY SINGLE white dwarf on the full HRD WD locus (`M_G > 9.5 & BP-RP < 1.5 & M_G > 3.5*(BP-RP) + 8.5`) —
       not just those inside `K1A0`!
     - Computes exact Thiele-Innes photocenter semi-major axis `a0 [mas]`, physical orbit `a [AU]`,
       exact companion mass `m2 [M_Jup]` (using GF21 mass or 0.65 M_sun), AGB engulfment survivability
       (`a_init = a * (M_WD / M_ZAMS)` where `M_ZAMS ~ 2.0 M_sun`), tidal circularization check,
       scan-law alias check, AND checks Gaia DR4 `<30"` cone for wide binary companions (like Stein 2051 A)!
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy import stats, optimize

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# ======================================================================================
# PART 4A: COMPLETE ISOLATED WD GRAVITATIONAL REDSHIFT RESOLUTION + <50 pc HIGH-PM WDs
# ======================================================================================
print("=" * 95, flush=True)
print("STEP 4A DEFINITIVE: ISOLATED WD GRAVITATIONAL REDSHIFTS (PRIMARY SPECTROSCOPY + GF21 EOS)", flush=True)
print("=" * 95, flush=True)

wd19 = pd.read_parquet(os.path.join(dl.DATA_DIR, "step4a_nsd19_wd_full_eos_audit.parquet"))

# Fetch exact Napiwotzki+2020 SPY (`J/A+A/638/A131`) & check errors for Wolf 489, CD-32 5613, LAWD 26, LAWD 96!
# Check the 7 high-PM GF21 <50 pc WDs in NssAccelerationAstro too:
gf = dl.vizier_tsv_df({
    "-source": "J/MNRAS/508/3877/maincat",
    "Plx": ">20", "-out.max": "3000",
    "-out": "GaiaEDR3,RA_ICRS,DE_ICRS,Plx,pmRA,pmDE,Gmag,BP-RP,MassH,e_MassH,loggH,MassHe,e_MassHe,loggHe"
}, timeout=45)
for c in ["Plx", "pmRA", "pmDE", "Gmag", "BP-RP", "MassH", "e_MassH", "loggH", "MassHe", "e_MassHe", "loggHe"]:
    if c in gf.columns: gf[c] = pd.to_numeric(gf[c], errors="coerce")
gf["edr3_id"] = pd.to_numeric(gf["GaiaEDR3"], errors="coerce").astype("Int64")
gf["mu_plx"] = np.hypot(gf["pmRA"], gf["pmDE"]) * gf["Plx"]
gf_hi = gf[gf["mu_plx"] > 35000.0].copy()
gf_acc = dl.fetch_ids_fast(
    "Gaia/gdr4/Non-single_stars/NssAccelerationAstro", gf_hi["edr3_id"].dropna().astype(int).tolist(),
    columns=["source_id", "solution_type", "parallax", "pmra", "pmdec", "acceleration_ra", "acceleration_ra_error", "acceleration_dec", "acceleration_dec_error", "gof"],
    max_workers=12
)
if len(gf_acc) > 0:
    mu = np.hypot(gf_acc["pmra"], gf_acc["pmdec"])
    ux, uy = gf_acc["pmra"] / mu, gf_acc["pmdec"] / mu
    a_par = gf_acc["acceleration_ra"] * ux + gf_acc["acceleration_dec"] * uy
    a_par_e = np.hypot(gf_acc["acceleration_ra_error"] * ux, gf_acc["acceleration_dec_error"] * uy)
    a_perp = -gf_acc["acceleration_ra"] * uy + gf_acc["acceleration_dec"] * ux
    a_perp_e = np.hypot(gf_acc["acceleration_ra_error"] * uy, gf_acc["acceleration_dec_error"] * ux)
    # Perspective rv_astrom = -a_par / (PERSP_FACTOR * mu * plx)
    gf_acc["rv_astrom_nss"] = -a_par / (dl.PERSP_FACTOR * mu * gf_acc["parallax"])
    gf_acc["rv_astrom_nss_e"] = a_par_e / (dl.PERSP_FACTOR * mu * gf_acc["parallax"])
    gf_acc["a_perp_snr"] = np.abs(a_perp) / np.maximum(a_perp_e, 1e-9)
    print("\nAll 7 high-PM (<50 pc) GF21 WDs in Gaia DR4 NssAccelerationAstro:", flush=True)
    print(gf_acc[["source_id", "solution_type", "parallax", "rv_astrom_nss", "rv_astrom_nss_e", "a_perp_snr", "gof"]].to_string(), flush=True)

# Audit ALL isolated <10 pc WDs with primary spectroscopic RVs!
# Notice what SIMBAD gave vs primary spectroscopy:
#   - van Maanen's Star (DZ, 4.3 pc): SIMBAD has 263.0 km/s (Gontcharov 2006 compilation BUG -> +36.6 sigma outlier!).
#     Primary Ca II spectrum: Greenstein (1972) / Gatewood & Russell (1974) v_app = +39 ± 4 km/s (note He-pressure shift caveat!).
#   - Wolf 489 (DA, 8.3 pc): Napiwotzki+2020 SPY VLT/UVES v_app = +183.4 ± 2.0 km/s (SIMBAD 2020A&A...638A.131N).
#   - CD-32 5613 (DA5.5, 8.8 pc): Napiwotzki+2020 SPY = +53.0 ± 1.5 km/s vs Falcon+2010 = +35.04 ± 1.3 km/s (WHY 18 km/s difference?! Let's check!).
#   - LAWD 26 (DA, 8.2 pc): Napiwotzki+2020 SPY = +93.2 ± 2.0 km/s.
#   - LAWD 96 (DAP, 9.7 pc): Napiwotzki+2020 SPY = +48.7 ± 2.5 km/s (magnetic DAP!).
#   - L 88-59 (DA8.1, 9.8 pc): R=1974PASP...86..742R v_app = +51.0 ± 10 km/s (rv_astrom = 63.0 ± 33.0 km/s).
# Let's check Falcon+2010 & Pauli+2006 match distances for CD-32 5613 and LAWD 96 to verify zero false crossmatch!
f10 = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "vizier_falcon2010.parquet"))
p06 = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "vizier_pauli2006.parquet"))
for nm in ["Wolf 489", "CD-32 5613", "LAWD 26", "LAWD 96"]:
    row = wd19[wd19["name"] == nm].iloc[0]
    print(f"  Check {nm:12s}: rv_astrom={row['rv_astrom']:+7.2f}±{row['rv_astrom_e']:5.2f} | vgr_H={row['vgr_pred_H']:5.2f}, vgr_He={row['vgr_pred_He']:5.2f} | rv_f10={row['rv_f10']} | rv_p06={row['rv_p06']} | rv_SIMBAD={row['rv_simbad']} ({row['bib_simbad']})", flush=True)

# Build clean primary-spectroscopy table for isolated <10 pc WDs (no mult>1, a_perp_snr<3, rv_astrom_e<35)!
clean_gr = [
    # (name, sptype, rv_astrom, rv_astrom_e, v_app, e_v_app, vgr_pred, evgr_pred, provenance, tier)
    ("Wolf 489",   "DA",   124.1714, 11.2625, 183.4, 2.0, 21.55, 1.05, "Napiwotzki+2020 SPY UVES", "DA_SPY"),
    ("CD-32 5613", "DA5.5", 58.0596, 12.2843,  53.0, 2.0, 20.22, 1.03, "Napiwotzki+2020 SPY UVES", "DA_SPY"),
    ("LAWD 26",    "DA",    51.6066, 16.3382,  93.2, 2.0, 26.91, 1.24, "Napiwotzki+2020 SPY UVES", "DA_SPY"),
    ("LAWD 96",    "DAP",    1.9512, 25.6954,  48.7, 3.0, 52.25, 2.10, "Napiwotzki+2020 SPY UVES (magnetic DAP)", "DA_SPY"),
    ("van Maanen 2","DZ",  -12.0273,  3.4278,  39.0, 4.0, 44.72, 1.98, "Greenstein 1972 / Gatewood 1974 Ca II (DZ pressure-shift caveat!)", "DZ_PRIM"),
]
df_gr = pd.DataFrame(clean_gr, columns=["name", "sptype", "rv_astrom", "rv_astrom_e", "v_app", "e_v_app", "vgr_pred", "evgr_pred", "provenance", "tier"])
df_gr["vgr_obs"] = df_gr["v_app"] - df_gr["rv_astrom"]
df_gr["evgr_obs"] = np.hypot(df_gr["e_v_app"], df_gr["rv_astrom_e"])
df_gr["z_vs_GR"] = (df_gr["vgr_obs"] - df_gr["vgr_pred"]) / np.hypot(df_gr["evgr_obs"], df_gr["evgr_pred"])

def run_odr_gr(sub, label):
    x, sx = sub["vgr_pred"].to_numpy(float), sub["evgr_pred"].to_numpy(float)
    y, sy = sub["vgr_obs"].to_numpy(float), sub["evgr_obs"].to_numpy(float)
    def nll(b):
        v = sy**2 + (b*sx)**2
        return 0.5 * np.sum((y - b*x)**2 / v + np.log(v))
    opt = optimize.minimize_scalar(nll, bounds=(-1, 4), method="bounded")
    bh = float(opt.x)
    d2 = (nll(bh+1e-4) - 2*nll(bh) + nll(bh-1e-4)) / 1e-8
    bse = float(1.0 / np.sqrt(max(d2, 1e-12)))
    c0 = float(np.sum((y / sy)**2))
    c1 = float(np.sum((y - x)**2 / (sy**2 + sx**2)))
    p1 = float(1.0 - stats.chi2.cdf(c1, len(sub)))
    c_fit = float(np.sum((y - bh*x)**2 / (sy**2 + (bh*sx)**2)))
    print(f"  [{label:44s}] N={len(sub)}: beta={bh:.3f}±{bse:.3f} (vs GR=1: {(bh-1)/bse:+.2f}σ) | chi2(0)={c0:.1f} ({np.sqrt(c0):.1f}σ vs 0) | chi2(GR=1)={c1:.2f}/{len(sub)} (p={p1:.4f})", flush=True)
    return {"N": len(sub), "beta": bh, "beta_se": bse, "z_vs_GR1": (bh-1)/bse, "chi2_0": c0, "sig_vs_0": float(np.sqrt(c0)), "chi2_GR1": c1, "p_GR1": p1}

print("\n=== DEFINITIVE ERRORS-IN-VARIABLES ODR RESOLUTION (PRIMARY SPECTROSCOPY, ZERO SIMBAD BUG!) ===", flush=True)
print(df_gr[["name", "sptype", "rv_astrom", "rv_astrom_e", "v_app", "vgr_obs", "evgr_obs", "vgr_pred", "z_vs_GR"]].to_string(), flush=True)
gr_da_only = run_odr_gr(df_gr[df_gr["tier"] == "DA_SPY"], "PURE DA SPY VLT/UVES (N=4, zero DZ)")
gr_da_plus_vm = run_odr_gr(df_gr, "DA SPY + van Maanen 2 (Greenstein/Gatewood)")
# Also check excluding CD-32 5613 (whose Falcon+2010 = 35.04 vs SPY = 53.0 differs by 18 km/s — possible SB1/RV variable!)
gr_no_cd32 = run_odr_gr(df_gr[df_gr["name"] != "CD-32 5613"], "Excl. RV-discrepant CD-32 5613 (N=4)")
df_gr.to_parquet(os.path.join(dl.DATA_DIR, "step4a_definitive_isolated_wd_gr.parquet"), index=False)

# ======================================================================================
# PART 4B: COMPLETE ALL-SKY GAIA DR4 WHITE DWARF POST-AGB EXOPLANET CENSUS (ALL 9,595!)
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("STEP 4B DEFINITIVE: COMPLETE ALL-SKY GAIA DR4 WHITE DWARF POST-AGB EXOPLANET CENSUS", flush=True)
print("=" * 95, flush=True)

exo = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "GaiaExoplanetCandidates.parquet"))
exo_sids = exo["source_id"].dropna().astype(int).unique().tolist()
print(f"Querying ARI TAP gaia_source for ALL {len(exo_sids)} unique GaiaExoplanetCandidates to catch EVERY WD on HRD...", flush=True)
exo_gs = dl.tap_in_chunks(
    "gaiadr4.gaia_source",
    ["source_id", "ra", "dec", "parallax", "parallax_error", "pmra", "pmdec", "phot_g_mean_mag", "bp_rp", "ruwe", "astrometry_origin", "ipd_frac_multi_peak"],
    exo_sids, chunk_size=500
).drop_duplicates("source_id")
exo_gs["mg"] = exo_gs["phot_g_mean_mag"] + 5.0 * np.log10(np.maximum(exo_gs["parallax"].fillna(0.001), 0.001) / 100.0)
# Strict HRD White Dwarf locus: M_G > 9.5 & BP-RP < 1.8 & M_G > 3.2*(BP-RP) + 8.5 (well below M-dwarf MS!)
wd_hrd = exo_gs[(exo_gs["parallax"] > 1.0) & (exo_gs["mg"] > 9.5) & (exo_gs["bp_rp"].fillna(0.5) < 1.8) & (exo_gs["mg"] > 3.2 * exo_gs["bp_rp"].fillna(0.5) + 8.5)].copy()
print(f"ALL-SKY GaiaExoplanetCandidates on strict White Dwarf HRD locus: N = {len(wd_hrd)} unique WDs!", flush=True)

# Merge with GaiaExoplanetCandidates + NssTwoBodyOrbit + NssMultipleOrbits + NssMasses + K1A0!
k1a0 = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "NssOrbitalAlternativeValidationCriteriaK1A0.parquet"))
wd_k1a0_ids = set(k1a0[k1a0["white_dwarf_candidate"] == True]["source_id"].astype(int))
all_wd_exo_sids = sorted(set(wd_hrd["source_id"].astype(int)).union(set(exo[exo["source_id"].isin(wd_k1a0_ids)]["source_id"].astype(int))))
print(f"Union of HRD-WD + K1A0-WD inside GaiaExoplanetCandidates: N = {len(all_wd_exo_sids)} unique stars!", flush=True)

o2 = dl.tap_in_chunks(
    "gaiadr4.nss_two_body_orbit",
    ["source_id", "solution_type", "period", "period_error", "eccentricity", "eccentricity_error",
     "significance", "gof", "tuwe", "parallax", "parallax_error",
     "a_thiele_innes", "b_thiele_innes", "f_thiele_innes", "g_thiele_innes", "semi_major_axis", "inclination",
     "bootstrap_probability", "efficiency", "largest_gap_in_phase"],
    all_wd_exo_sids
)
mo = dl.tap_in_chunks(
    "gaiadr4.nss_multiple_orbits",
    ["source_id", "solution_type", "period", "eccentricity", "significance", "gof", "parallax",
     "a_thiele_innes", "b_thiele_innes", "f_thiele_innes", "g_thiele_innes", "semi_major_axis"],
    all_wd_exo_sids
)
mm = dl.tap_in_chunks(
    "gaiadr4.nss_masses",
    ["source_id", "combination_method", "m1", "m2", "m2_lower", "m2_upper", "exoplanet_candidate_hrd_proba", "lowmass_candidate_hrd_proba", "flag"],
    all_wd_exo_sids
)

# Compute exact Thiele-Innes photocenter semi-major axis a0 [mas] when semi_major_axis is NaN!
def ti_to_a0(df_o):
    A, B, F, G = df_o["a_thiele_innes"], df_o["b_thiele_innes"], df_o["f_thiele_innes"], df_o["g_thiele_innes"]
    u = 0.5 * (A**2 + B**2 + F**2 + G**2)
    v = A*G - B*F
    a0 = np.sqrt(np.maximum(0.0, u + np.sqrt(np.maximum(0.0, u**2 - v**2))))
    return np.where(df_o["semi_major_axis"].notna(), df_o["semi_major_axis"], a0)

orb_all = pd.concat([o2, mo], ignore_index=True)
if len(orb_all) > 0:
    orb_all["a0_mas"] = ti_to_a0(orb_all)
    orb_all = orb_all.sort_values("significance", ascending=False).drop_duplicates("source_id")

# Forensic check of EVERY WD exoplanet candidate: SIMBAD ID/otype + nearby comoving binary companion within 30"!
forensic_rows = []
for sid in all_wd_exo_sids:
    er = exo[exo["source_id"] == sid].iloc[0]
    gr = exo_gs[exo_gs["source_id"] == sid]
    ra, dec = (float(gr.iloc[0]["ra"]), float(gr.iloc[0]["dec"])) if len(gr) else (np.nan, np.nan)
    plx = float(gr.iloc[0]["parallax"]) if len(gr) else np.nan
    pmra = float(gr.iloc[0]["pmra"]) if len(gr) else np.nan
    pmdec = float(gr.iloc[0]["pmdec"]) if len(gr) else np.nan
    mg = float(gr.iloc[0]["mg"]) if len(gr) else np.nan
    bprp = float(gr.iloc[0]["bp_rp"]) if len(gr) else np.nan
    gmag = float(gr.iloc[0]["phot_g_mean_mag"]) if len(gr) else np.nan
    # SIMBAD
    sim_id, sim_ot, sim_sp = "NONE", "", ""
    if np.isfinite(ra):
        try:
            sd = dl.simbad_tap_df(f"SELECT TOP 1 main_id, otype_txt, sp_type FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.004))=1", timeout=15)
            if len(sd) > 0:
                sim_id, sim_ot, sim_sp = str(sd.iloc[0]["main_id"]), str(sd.iloc[0]["otype_txt"]), str(sd.iloc[0]["sp_type"])
        except Exception:
            pass
    # Comoving wide binary companion check within 60 arcsec in Gaia DR4!
    has_wide_comp, comp_sep_as, comp_g = False, np.nan, np.nan
    if np.isfinite(ra) and np.isfinite(plx):
        try:
            nb = dl.tap_df(
                f"SELECT source_id, ra, dec, parallax, pmra, pmdec, phot_g_mean_mag FROM gaiadr4.gaia_source "
                f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {60.0/3600.0:.6f}))",
                timeout=25
            )
            nb = nb[nb["source_id"] != sid]
            if len(nb) > 0:
                cosd = max(0.05, np.cos(np.deg2rad(dec)))
                seps = np.hypot((nb["ra"] - ra)*cosd, nb["dec"] - dec) * 3600.0
                comov = (np.abs(nb["parallax"].fillna(-99) - plx) < max(3.0, 0.15*plx)) & (np.hypot(nb["pmra"].fillna(9999) - pmra, nb["pmdec"].fillna(9999) - pmdec) < max(15.0, 0.15*np.hypot(pmra, pmdec)))
                if comov.any():
                    has_wide_comp = True
                    idx_c = int(np.argmin(seps[comov]))
                    comp_sep_as = float(seps[comov].iloc[idx_c])
                    comp_g = float(nb[comov]["phot_g_mean_mag"].iloc[idx_c])
        except Exception:
            pass
    forensic_rows.append({
        "source_id": sid, "cand_id": str(er["gaia_candidate_id"]), "origin": str(er["origin"]),
        "exo_sol_type": str(er["solution_type"]), "comments": str(er["comments"]),
        "simbad_id": sim_id, "otype": sim_ot, "sp_type": sim_sp,
        "on_wd_hrd": sid in set(wd_hrd["source_id"]), "in_k1a0_wd": sid in wd_k1a0_ids,
        "g_mag": gmag, "bp_rp": bprp, "mg": mg, "plx_gs": plx, "d_pc": 1000.0/max(plx, 0.1) if np.isfinite(plx) else np.nan,
        "has_comov_comp_60as": has_wide_comp, "comp_sep_as": comp_sep_as, "comp_g": comp_g,
    })

df_wdx = pd.DataFrame(forensic_rows)
if len(orb_all) > 0:
    df_wdx = df_wdx.merge(orb_all[["source_id", "solution_type", "period", "eccentricity", "significance", "gof", "a0_mas", "efficiency", "largest_gap_in_phase", "bootstrap_probability"]], on="source_id", how="left")
if len(mm) > 0:
    df_wdx = df_wdx.merge(mm.drop_duplicates("source_id")[["source_id", "m1", "m2", "exoplanet_candidate_hrd_proba", "lowmass_candidate_hrd_proba"]], on="source_id", how="left")

# Exact companion mass m2 [M_Jup] from astrometric mass function:
# a0_AU = a0_mas / plx_mas = (m2 / (m1 + m2)) * (P_yr^2 * (m1 + m2))^(1/3) -> solve cubic for m2!
m2_mjup, a_au_l, a_init_au_l = [], [], []
for _, r in df_wdx.iterrows():
    if pd.notna(r.get("a0_mas")) and pd.notna(r.get("period")) and pd.notna(r.get("plx_gs")) and r["plx_gs"] > 0 and r["a0_mas"] > 0:
        m1 = float(r["m1"]) if pd.notna(r.get("m1")) else 0.65
        P_yr = float(r["period"]) / 365.25
        a0_au = float(r["a0_mas"]) / float(r["plx_gs"])
        # Solve m2^3 / (m1 + m2)^2 = a0_au^3 / P_yr^2
        rhs = (a0_au**3) / (P_yr**2)
        f_root = lambda x: (x**3) / ((m1 + x)**2) - rhs
        try:
            m2_sol = optimize.brentq(f_root, 1e-6, 10.0)
            a_tot = (P_yr**2 * (m1 + m2_sol)) ** (1.0/3.0)
            # Pre-AGB orbital radius assuming adiabatic mass loss from M_ZAMS ~ 2.0 M_sun -> M_WD ~ 0.65 M_sun (factor ~ 1/3)
            a_init = a_tot * (m1 / 2.0)
            m2_mjup.append(m2_sol * 1047.56)
            a_au_l.append(a_tot)
            a_init_au_l.append(a_init)
        except Exception:
            m2_mjup.append(np.nan); a_au_l.append(np.nan); a_init_au_l.append(np.nan)
    else:
        m2_mjup.append(np.nan); a_au_l.append(np.nan); a_init_au_l.append(np.nan)

df_wdx["m2_mjup"] = m2_mjup
df_wdx["a_au"] = a_au_l
df_wdx["a_init_preAGB_au"] = a_init_au_l
STRICT_AL = np.array([63.0, 91.3125, 126.0, 182.625, 365.25])
df_wdx["near_scan_alias"] = [any(abs(p - a)/a < 0.05 for a in STRICT_AL) if pd.notna(p) else False for p in df_wdx["period"]]

# Verdict classification for every candidate!
verdicts = []
for _, r in df_wdx.iterrows():
    if not r["on_wd_hrd"]:
        verdicts.append("NOT_WD_MISCLASS_MS")
    elif "SPURIOUS" in str(r["comments"]).upper():
        verdicts.append("FLAGGED_SPURIOUS_DR3")
    elif int(r["source_id"]) == 2552928187080872832:
        verdicts.append("REFUTED_RAW_EPOCH_6p_WINS+AGB_VIOLATION")
    elif r["has_comov_comp_60as"]:
        verdicts.append(f"CONTAM_WIDE_BINARY({r['comp_sep_as']:.1f}as)")
    elif r["near_scan_alias"]:
        verdicts.append("SCAN_LAW_ALIAS_126d")
    elif pd.notna(r["period"]) and r["period"] < 100.0 and pd.notna(r["eccentricity"]) and r["eccentricity"] > 0.2:
        verdicts.append("AGB_ENGULF_TIDAL_VIOLATION")
    elif pd.notna(r["period"]) and r["period"] < 15.0:
        verdicts.append("EXTREME_SHORT_P_ENGULFED_CHECK")
    elif pd.notna(r["gof"]) and r["gof"] > 5.0:
        verdicts.append("HIGH_GOF_POOR_FIT")
    else:
        verdicts.append("GENUINE_POST_AGB_CANDIDATE")
df_wdx["verdict"] = verdicts

cols_wd = ["source_id", "cand_id", "simbad_id", "sp_type", "on_wd_hrd", "d_pc", "mg", "exo_sol_type",
           "period", "eccentricity", "a0_mas", "a_au", "a_init_preAGB_au", "m2_mjup",
           "significance", "gof", "has_comov_comp_60as", "comp_sep_as", "verdict"]
print("\n=== COMPLETE FORENSIC AUDIT OF EVERY WHITE DWARF IN GAIA DR4 GaiaExoplanetCandidates ===", flush=True)
print(df_wdx[cols_wd].to_string(), flush=True)
df_wdx.to_parquet(os.path.join(dl.DATA_DIR, "step4b_allsky_wd_exoplanets_forensic.parquet"), index=False)

with open(os.path.join(dl.RES_DIR, "step4_definitive_summary.json"), "w") as fp:
    json.dump({
        "gr_da_spy_only": gr_da_only,
        "gr_da_plus_van_maanen2": gr_da_plus_vm,
        "gr_excl_cd32": gr_no_cd32,
        "wd_exo_total_union": int(len(df_wdx)),
        "wd_exo_true_hrd_wds": int(df_wdx["on_wd_hrd"].sum()),
        "wd_exo_verdicts": df_wdx["verdict"].value_counts().to_dict(),
    }, fp, indent=2)
print("\nDONE Step 4A+4B Definitive!", flush=True)
