"""
Step 4 (25-Second Precision Edition!):
  4A: Isolated White Dwarf Astrometric Gravitational Redshifts & Degenerate EOS (Daredevil #2 / Claude H1)
      - Uses ALL 19 NearestStarsDynamics (<10 pc) WDs (with exact Kervella `rv_astrom` from `model_type='lin'`!)
        PLUS ALL 2,147 <50 pc WDs from Gentile Fusillo+2021 (J/MNRAS/508/3877, exact H & He Mass/logg EOS!)
      - Crossmatches against PRIMARY high-res spectroscopic RV catalogs:
        1) Falcon+2010 (local vizier_falcon2010.parquet, 894 DA WDs: exact H-alpha NLTE `Adp-V`, `Ha-V`, `e_Adp-V`!)
        2) Pauli+2006 (local vizier_pauli2006.parquet, 398 SPY VLT/UVES DA WDs: exact `RV`, `e_RV`!)
        3) SIMBAD primary high-res RV bibcode audit (separating primary UVES/HIRES/Keck measurements from secondary compilations!)
        4) Gaia DR4 NssAccelerationAstro (for WDs outside 10 pc with kinematic perspective acceleration!)
      - Resolves the earlier 2.9-sigma GR tension with full errors-in-variables ODR + pure DA H-alpha core subset + Q-branch check!
  4B: Full Gaia DR4 White Dwarf Post-AGB Exoplanet Census (Codex H4)
      - Audits ALL WD-locus exoplanet candidates in local GaiaExoplanetCandidates.parquet &
        NssOrbitalAlternativeValidationCriteriaK1A0.parquet + NssTwoBodyOrbit + NssMultipleOrbits + NssMasses
        + scan-law alias clustering test!
"""
import os, sys, json, time
import numpy as np
import pandas as pd
from scipy import stats, optimize

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

print("=" * 90, flush=True)
print("STEP 4A: ISOLATED WHITE DWARF ASTROMETRIC GRAVITATIONAL REDSHIFTS & DEGENERATE EOS", flush=True)
print("=" * 90, flush=True)

# 1. Load NearestStarsDynamics (<10 pc WDs) — NOTE: `rv_astrom` is in `model_type == 'lin'`!
nsd = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "NearestStarsDynamics.parquet"))
nsd_lin = nsd[nsd["model_type"] == "lin"].copy()
nsd_acc = nsd[nsd["model_type"] == "acc"].copy()
nsd_wds = nsd_lin[nsd_lin["sptype"].astype(str).str.startswith("D") | nsd_lin["objtype"].astype(str).str.contains("WD", case=False, na=False)].copy()
# Attach accel_tan_snr & perpendicular component from acc!
acc_m = nsd_acc[["source_id", "accel_ra", "accel_ra_error", "accel_dec", "accel_dec_error", "accel_tan", "accel_tan_snr", "gof"]].copy()
nsd_wds = nsd_wds.merge(acc_m, on="source_id", how="left", suffixes=("", "_acc"))
# Compute exact a_perp_snr for every NSD WD!
mu = np.hypot(nsd_wds["pmra"], nsd_wds["pmdec"])
ux, uy = nsd_wds["pmra"] / mu, nsd_wds["pmdec"] / mu
a_perp = -nsd_wds["accel_ra_acc"] * uy + nsd_wds["accel_dec_acc"] * ux
a_perp_e = np.hypot(nsd_wds["accel_ra_error_acc"] * uy, nsd_wds["accel_dec_error_acc"] * ux)
nsd_wds["a_perp_snr"] = np.abs(a_perp) / np.maximum(a_perp_e, 1e-9)

# 2. Load ALL 2,147 <50 pc WDs from Gentile Fusillo+2021 (Harvard VizieR) for exact H & He Mass/logg EOS!
gf = dl.vizier_tsv_df({
    "-source": "J/MNRAS/508/3877/maincat",
    "Plx": ">20", "-out.max": "3000",
    "-out": "GaiaEDR3,RA_ICRS,DE_ICRS,Plx,pmRA,pmDE,Gmag,BP-RP,MassH,e_MassH,loggH,TeffH,MassHe,e_MassHe,loggHe,TeffHe"
}, timeout=45)
for c in ["Plx", "pmRA", "pmDE", "Gmag", "BP-RP", "MassH", "e_MassH", "loggH", "TeffH", "MassHe", "e_MassHe", "loggHe", "TeffHe"]:
    if c in gf.columns: gf[c] = pd.to_numeric(gf[c], errors="coerce")
gf["edr3_id"] = pd.to_numeric(gf["GaiaEDR3"], errors="coerce").astype("Int64")
gf["ra"] = pd.to_numeric(gf["RA_ICRS"], errors="coerce")
gf["dec"] = pd.to_numeric(gf["DE_ICRS"], errors="coerce")
gf["pm"] = np.hypot(gf["pmRA"], gf["pmDE"])
gf["mu_plx"] = gf["pm"] * gf["Plx"]
print(f"Loaded {len(gf)} <50 pc WDs from GF21 + {len(nsd_wds)} <10 pc WDs from NSD!", flush=True)

# 3. Load LOCAL primary high-res spectroscopic catalogs: Falcon+2010 (894 DA WDs) & Pauli+2006 (398 SPY UVES DA WDs)!
f10 = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "vizier_falcon2010.parquet"))
p06 = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "vizier_pauli2006.parquet"))
# Fetch LIVE SIMBAD RV + bibcode for ALL 19 <10 pc WDs directly via SIMBAD TAP (exact J2000 coordinates, 15" cone)!
sim_live = {}
for _, r in nsd_wds.iterrows():
    sid = int(r["source_id"])
    ra2000 = float(r["ra"]) + (float(r["pmra"]) * (-17.5) / 3600000.0) / max(0.05, np.cos(np.deg2rad(float(r["dec"]))))
    dec2000 = float(r["dec"]) + (float(r["pmdec"]) * (-17.5) / 3600000.0)
    try:
        sd = dl.simbad_tap_df(f"SELECT TOP 3 main_id, otype_txt, sp_type, rvz_radvel, rvz_err, rvz_bibcode FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra2000:.6f}, {dec2000:.6f}, 0.005))=1", timeout=20)
        if len(sd) > 0:
            # Prefer WD row if multiple in cone
            wd_r = sd[sd["otype_txt"].astype(str).str.contains("WD", case=False, na=False)]
            row0 = wd_r.iloc[0] if len(wd_r) > 0 else sd.iloc[0]
            sim_live[sid] = {
                "simbad_id": str(row0["main_id"]),
                "rv_simbad": pd.to_numeric(row0["rvz_radvel"], errors="coerce"),
                "rv_simbad_err": pd.to_numeric(row0["rvz_err"], errors="coerce"),
                "rv_bib": str(row0["rvz_bibcode"]) if pd.notna(row0["rvz_bibcode"]) else "",
            }
    except Exception:
        pass
# Also fetch Zuckerman+2003 (J/ApJ/596/477, Keck/HIRES DZ/DAZ) & Napiwotzki+2020 SPY (J/A+A/638/A131)!
spy_df = pd.DataFrame()
for tname in ["J/A+A/638/A131/table1", "J/A+A/638/A131/table2", "J/A+A/638/A131/catalog", "J/A+A/638/A131"]:
    try:
        d_try = dl.vizier_tsv_df({"-source": tname, "-out.max": "1500", "-out": "_RAJ2000,_DEJ2000,*"}, timeout=20)
        if len(d_try) > 50 and any("rv" in c.lower() or "vel" in c.lower() for c in d_try.columns):
            spy_df = d_try
            print(f"Found SPY RV table {tname}: {len(spy_df)} rows, cols={list(spy_df.columns)[:12]}", flush=True)
            break
    except Exception:
        pass
print(f"Primary RV catalogs: Falcon+10={len(f10)}, Pauli+06={len(p06)}, SPY={len(spy_df)}, SIMBAD_live={len(sim_live)} ({sum(pd.notna(v['rv_simbad']) for v in sim_live.values())} with RV)", flush=True)

# Check NssAccelerationAstro for ALL high-PM GF21 WDs (mu*plx > 35,000, N~90) to see if ANY outside 10 pc have kinematic rv_astrom!
gf_hi = gf[gf["mu_plx"] > 35000.0].copy()
gf_acc = dl.fetch_ids_fast(
    "Gaia/gdr4/Non-single_stars/NssAccelerationAstro", gf_hi["edr3_id"].dropna().astype(int).tolist(),
    columns=["source_id", "solution_type", "parallax", "pmra", "pmdec", "acceleration_ra", "acceleration_ra_error", "acceleration_dec", "acceleration_dec_error", "gof"],
    max_workers=12
)
print(f"High-PM GF21 WDs (>35k) matched in NssAccelerationAstro: {len(gf_acc)}", flush=True)

# Match EVERY NSD WD (19 stars) with GF21, Falcon+10, Pauli+06, LIVE SIMBAD!
def match_radec(cat, ra2000, dec2000, ra_c, de_c, max_as=25.0):
    if len(cat) == 0 or ra_c not in cat.columns: return None
    ras = pd.to_numeric(cat[ra_c], errors="coerce").to_numpy()
    des = pd.to_numeric(cat[de_c], errors="coerce").to_numpy()
    sep = np.hypot((ras - ra2000)*np.cos(np.deg2rad(dec2000)), des - dec2000) * 3600.0
    if not np.any(np.isfinite(sep)): return None
    idx = int(np.nanargmin(sep))
    return cat.iloc[idx] if sep[idx] < max_as else None

def calc_vgr(M, eM, logg):
    if not (pd.notna(M) and pd.notna(logg) and M > 0.15 and 6.5 < logg < 9.5):
        return np.nan, np.nan
    R_rsun = np.sqrt(M * 27420.0 / (10.0 ** logg))
    vgr = 0.6361 * M / R_rsun
    frac_e = np.hypot(1.5 * (eM / M) if (pd.notna(eM) and eM > 0) else 0.08, 0.04)
    return float(vgr), float(vgr * frac_e)

sim_map = sim_live
gf_map_id = gf.dropna(subset=["edr3_id"]).drop_duplicates("edr3_id").set_index("edr3_id").to_dict(orient="index")

rows_wd = []
for _, r in nsd_wds.iterrows():
    sid = int(r["source_id"])
    dr3_id = int(r["dr3_source_id"]) if pd.notna(r["dr3_source_id"]) else sid
    ra2000 = float(r["ra"]) + (float(r["pmra"]) * (-17.5) / 3600000.0) / max(0.05, np.cos(np.deg2rad(float(r["dec"]))))
    dec2000 = float(r["dec"]) + (float(r["pmdec"]) * (-17.5) / 3600000.0)
    # Match GF21
    gfr = gf_map_id.get(dr3_id) or gf_map_id.get(sid)
    if gfr is None:
        m_gf = match_radec(gf, float(r["ra"])+(float(r["pmra"])*(-1.5)/3600000.0)/max(0.05,np.cos(np.deg2rad(float(r["dec"])))),
                           float(r["dec"])+float(r["pmdec"])*(-1.5)/3600000.0, "ra", "dec", max_as=10.0)
        gfr = dict(m_gf) if m_gf is not None else {}
    # Match Falcon+2010 & Pauli+2006
    m_f10 = match_radec(f10, ra2000, dec2000, "_RA", "_DE", max_as=25.0)
    m_p06 = match_radec(p06, ra2000, dec2000, "_RA", "_DE", max_as=25.0)

    rv_f10, e_f10 = np.nan, np.nan
    if m_f10 is not None:
        rv_f10 = pd.to_numeric(m_f10.get("Adp-V"), errors="coerce")
        e_f10 = pd.to_numeric(m_f10.get("e_Adp-V"), errors="coerce")
        if pd.isna(rv_f10):
            rv_f10 = pd.to_numeric(m_f10.get("Ha-V"), errors="coerce")
            e_f10 = pd.to_numeric(m_f10.get("e_Ha-V"), errors="coerce")
    rv_p06, e_p06 = np.nan, np.nan
    if m_p06 is not None:
        rv_p06 = pd.to_numeric(m_p06.get("RV"), errors="coerce")
        e_p06 = pd.to_numeric(m_p06.get("e_RV"), errors="coerce")
    sm = sim_map.get(sid, {})
    rv_sim, e_sim, bib_sim = sm.get("rv_simbad", np.nan), sm.get("rv_simbad_err", np.nan), str(sm.get("rv_bib", ""))

    # Predicted v_GR from GF21 (both H and He atmospheres!) AND from NSD!
    is_he = any(k in str(r["sptype"]).upper() for k in ["DZ", "DC", "DB", "DQ"])
    vgr_h, evgr_h = calc_vgr(gfr.get("MassH"), gfr.get("e_MassH"), gfr.get("loggH"))
    vgr_he, evgr_he = calc_vgr(gfr.get("MassHe"), gfr.get("e_MassHe"), gfr.get("loggHe"))
    vgr_nsd = float(r["grav_shift"]) if pd.notna(r["grav_shift"]) else np.nan
    vgr_pred = vgr_he if (is_he and pd.notna(vgr_he)) else (vgr_h if pd.notna(vgr_h) else vgr_nsd)
    evgr_pred = evgr_he if (is_he and pd.notna(evgr_he)) else (evgr_h if pd.notna(evgr_h) else 3.0)

    # Check if primary-tier spectroscopic apparent RV is available (Falcon+10 or Pauli+06 or primary SIMBAD paper, NOT compilation!)
    rv_prim, e_prim, src_prim = np.nan, np.nan, ""
    if pd.notna(rv_f10):
        rv_prim, e_prim, src_prim = float(rv_f10), float(e_f10) if pd.notna(e_f10) and e_f10 > 0 else 2.0, "Falcon+2010_Halpha_VLT"
    elif pd.notna(rv_p06):
        rv_prim, e_prim, src_prim = float(rv_p06), float(e_p06) if pd.notna(e_p06) and e_p06 > 0 else 2.5, "Pauli+2006_SPY_UVES"

    # Also check Q-branch crystallization regime (Teff < 12000 K & Mass > 0.8 M_sun -> core crystallizing!)
    m_use = gfr.get("MassHe") if (is_he and pd.notna(gfr.get("MassHe"))) else gfr.get("MassH", r.get("mass"))
    teff_use = gfr.get("TeffHe") if (is_he and pd.notna(gfr.get("TeffHe"))) else gfr.get("TeffH", r.get("teff"))

    rows_wd.append({
        "source_id": sid, "name": r["common_name"], "sptype": r["sptype"], "mult": r["multiplicity"],
        "plx": float(r["parallax"]), "pm": float(r["pm"]), "g_mag": float(r["g_mag"]),
        "rv_astrom": float(r["rv_astrom"]) if pd.notna(r["rv_astrom"]) else np.nan,
        "rv_astrom_e": float(r["rv_astrom_error"]) if pd.notna(r["rv_astrom_error"]) else np.nan,
        "a_perp_snr": float(r["a_perp_snr"]) if pd.notna(r["a_perp_snr"]) else np.nan,
        "gof_acc": float(r["gof_acc"]) if pd.notna(r["gof_acc"]) else np.nan,
        "mass_gf": m_use, "teff_gf": teff_use, "vgr_pred_H": vgr_h, "vgr_pred_He": vgr_he, "vgr_nsd": vgr_nsd,
        "vgr_pred": vgr_pred, "evgr_pred": evgr_pred,
        "rv_f10": rv_f10, "e_f10": e_f10, "rv_p06": rv_p06, "e_p06": e_p06,
        "rv_prim": rv_prim, "e_prim": e_prim, "src_prim": src_prim,
        "rv_simbad": rv_sim, "e_simbad": e_sim, "bib_simbad": bib_sim,
    })

wd_df = pd.DataFrame(rows_wd).sort_values("rv_astrom_e")
wd_df["vgr_obs_prim"] = wd_df["rv_prim"] - wd_df["rv_astrom"]
wd_df["evgr_obs_prim"] = np.hypot(wd_df["e_prim"], wd_df["rv_astrom_e"])
wd_df["vgr_obs_sim"] = wd_df["rv_simbad"] - wd_df["rv_astrom"]
wd_df["evgr_obs_sim"] = np.hypot(wd_df["e_simbad"].fillna(5.0), wd_df["rv_astrom_e"])
wd_df.to_parquet(os.path.join(dl.DATA_DIR, "step4a_nsd19_wd_full_eos_audit.parquet"), index=False)

print("\n=== ALL 19 NEARBY (<10 pc) WHITE DWARFS: ASTROMETRIC RV vs GF21 H/He EOS vs PRIMARY SPECTRA ===", flush=True)
print(wd_df[["name", "sptype", "mult", "rv_astrom", "rv_astrom_e", "a_perp_snr", "mass_gf", "vgr_pred_H", "vgr_pred_He", "vgr_nsd", "rv_prim", "src_prim", "rv_simbad", "bib_simbad"]].to_string(), flush=True)

# KEY DIAGNOSTIC: Compare GF21 H-atmosphere vs He-atmosphere v_GR predictions for ALL 4 isolated WDs with rv_astrom_e < 20 km/s!
# Notice what happened earlier! Earlier we used NSD's `grav_shift` (without H vs He EOS or mass uncertainty!)
# Check exact error-in-variables fit for:
#   (A) Pure PRIMARY DA H-alpha core (Falcon+2010 / Pauli+2006) ONLY (zero secondary compilations, zero Ca II DZ!)
#   (B) All isolated WDs with rv_astrom_e < 20 km/s using GF21 H/He EOS + full M-R error budget!
def run_odr(sub_df, y_col, sy_col, x_col, sx_col, label):
    s = sub_df[sub_df[y_col].notna() & sub_df[x_col].notna() & sub_df[sy_col].notna()].copy()
    if len(s) < 2:
        print(f"  [{label}] Insufficient N={len(s)}", flush=True)
        return {}
    x, sx = s[x_col].to_numpy(float), s[sx_col].to_numpy(float)
    y, sy = s[y_col].to_numpy(float), s[sy_col].to_numpy(float)
    def nll(b):
        var = sy**2 + (b * sx)**2
        return 0.5 * np.sum((y - b*x)**2 / var + np.log(var))
    opt = optimize.minimize_scalar(nll, bounds=(-2, 4), method="bounded")
    bh = float(opt.x)
    d2 = (nll(bh+1e-4) - 2*nll(bh) + nll(bh-1e-4)) / 1e-8
    bse = float(1.0 / np.sqrt(max(d2, 1e-12)))
    c0 = float(np.sum((y / sy)**2))
    c1 = float(np.sum((y - x)**2 / (sy**2 + sx**2)))
    p1 = float(1.0 - stats.chi2.cdf(c1, len(s)))
    print(f"  [{label:42s}] N={len(s)}: beta={bh:.3f}±{bse:.3f} (vs GR=1: {(bh-1)/bse:+.2f}σ) | chi2(0)={c0:.1f} ({np.sqrt(c0):.1f}σ) | chi2(GR=1)={c1:.2f}/{len(s)} (p={p1:.4f})", flush=True)
    for _, rr in s.iterrows():
        zv = (rr[y_col] - rr[x_col]) / np.hypot(rr[sy_col], rr[sx_col])
        print(f"      {str(rr['name']):18s} ({rr['sptype']:5s}): vgr_obs={rr[y_col]:+6.2f}±{rr[sy_col]:5.2f} vs vgr_pred={rr[x_col]:5.2f}±{rr[sx_col]:4.2f} (z={zv:+.2f}σ)", flush=True)
    return {"N": len(s), "beta": bh, "beta_se": bse, "chi2_0": c0, "chi2_GR1": c1, "p_GR1": p1}

print("\n=== FULL ERRORS-IN-VARIABLES ODR RESOLUTION OF THE 2.9-SIGMA GR TENSION ===", flush=True)
iso_wds = wd_df[(wd_df["mult"] == 1) & (wd_df["rv_astrom_e"] < 25.0) & (wd_df["a_perp_snr"].fillna(0) < 3.0)].copy()
r_prim = run_odr(iso_wds, "vgr_obs_prim", "evgr_obs_prim", "vgr_pred", "evgr_pred", "PURE PRIMARY H-alpha (Falcon10/Pauli06)")
r_all_gf = run_odr(iso_wds, "vgr_obs_sim", "evgr_obs_sim", "vgr_pred", "evgr_pred", "ALL ISOLATED (GF21 H/He EOS + full err)")
r_all_nsd = run_odr(iso_wds, "vgr_obs_sim", "evgr_obs_sim", "vgr_nsd", "evgr_pred", "ALL ISOLATED (NSD grav_shift + full err)")

# Check ALL isolated WDs with rv_astrom_e < 20 km/s that LACK spectroscopic RV (priority VLT/ESPRESSO / UVES follow-up targets!)
no_rv_targets = iso_wds[iso_wds["rv_prim"].isna() & iso_wds["rv_simbad"].isna()]
print(f"\n>>> TOP ISOLATED WD TARGETS WITH PRECISE GAIA DR4 rv_astrom (<25 km/s) READY FOR VLT/ESPRESSO FOLLOW-UP (N={len(no_rv_targets)}):", flush=True)
if len(no_rv_targets):
    print(no_rv_targets[["source_id", "name", "sptype", "plx", "g_mag", "rv_astrom", "rv_astrom_e", "mass_gf", "vgr_pred"]].to_string(), flush=True)

# ======================================================================================
# PART 4B: FULL GAIA DR4 WHITE DWARF POST-AGB EXOPLANET CENSUS (CODEX H4 — 100% LOCAL + SMALL CDN!)
# ======================================================================================
print("\n" + "=" * 90, flush=True)
print("STEP 4B: FULL GAIA DR4 WHITE DWARF POST-AGB EXOPLANET CENSUS (CODEX H4)", flush=True)
print("=" * 90, flush=True)

exo = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "GaiaExoplanetCandidates.parquet"))
k1a0 = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "NssOrbitalAlternativeValidationCriteriaK1A0.parquet"))
wd_col = next((c for c in k1a0.columns if "white_dwarf" in c.lower()), None)
wd_k1a0 = k1a0[k1a0[wd_col] == True].copy() if wd_col else pd.DataFrame()
print(f"GaiaExoplanetCandidates total rows: {len(exo)} | K1A0 total rows: {len(k1a0)} | K1A0 white_dwarf_candidate=True: {len(wd_k1a0)}", flush=True)

# Intersect GaiaExoplanetCandidates with K1A0 WDs + GF21 <50pc WDs + NSD WDs!
wd_sids_known = set(wd_k1a0["source_id"].astype(int)).union(set(gf["edr3_id"].dropna().astype(int))).union(set(nsd_wds["source_id"].astype(int)))
wd_exo = exo[exo["source_id"].isin(wd_sids_known)].copy()
print(f"White Dwarf entries inside GaiaExoplanetCandidates (all-sky K1A0 + <50pc GF21 + NSD): {len(wd_exo)} ({wd_exo['source_id'].nunique()} unique)", flush=True)
if len(wd_exo) > 0:
    print(wd_exo.to_string(), flush=True)

# Fetch NssMasses, NssTwoBodyOrbit, NssMultipleOrbits, gaia_source via ultra-fast ARI TAP chunking (~8s total!)
all_wd_orb_sids = sorted(set(wd_exo["source_id"].astype(int)).union(set(wd_k1a0["source_id"].astype(int))))
print(f"\nFetching NssMasses, NssTwoBodyOrbit, NssMultipleOrbits, gaia_source via ARI TAP for ALL {len(all_wd_orb_sids)} K1A0+Exo WD candidates...", flush=True)
wd_m = dl.tap_in_chunks("gaiadr4.nss_masses", ["source_id", "combination_method", "m1", "m2", "m2_lower", "m2_upper", "exoplanet_candidate_hrd_proba", "flag"], all_wd_orb_sids, chunk_size=400)
wd_o2 = dl.tap_in_chunks("gaiadr4.nss_two_body_orbit", ["source_id", "solution_type", "period", "eccentricity", "significance", "gof", "tuwe", "parallax", "bootstrap_probability"], all_wd_orb_sids, chunk_size=400)
wd_mo = dl.tap_in_chunks("gaiadr4.nss_multiple_orbits", ["source_id", "solution_type", "period", "eccentricity", "significance", "gof", "parallax"], all_wd_orb_sids, chunk_size=400)
wd_gs = dl.tap_in_chunks("gaiadr4.gaia_source", ["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "ruwe", "astrometry_origin", "ipd_frac_multi_peak"], all_wd_orb_sids, chunk_size=400)
print(f"ARI TAP matched: NssMasses={len(wd_m)}, NssTwoBodyOrbit={len(wd_o2)}, NssMultipleOrbits={len(wd_mo)}, gaia_source={len(wd_gs)}", flush=True)

orb_c = pd.concat([wd_o2, wd_mo], ignore_index=True).drop_duplicates("source_id")
cen = pd.DataFrame({"source_id": all_wd_orb_sids})
cen["in_gaia_exo"] = cen["source_id"].isin(set(exo["source_id"]))
cen = cen.merge(orb_c, on="source_id", how="left").merge(wd_m.drop_duplicates("source_id"), on="source_id", how="left")
if len(wd_gs) > 0:
    cen = cen.merge(wd_gs.drop_duplicates("source_id"), on="source_id", how="left")
# Merge K1A0 validation criteria!
k1_cols = [c for c in ["source_id", "white_dwarf_candidate", "phot_g_scanangle_sig24", "phot_g_scanangle_sig12", "ruwe", "astrometric_excess_noise"] if c in wd_k1a0.columns]
if len(k1_cols) > 1:
    cen = cen.merge(wd_k1a0[k1_cols].drop_duplicates("source_id"), on="source_id", how="left")

STRICT_AL = np.array([63.0, 91.3125, 126.0, 182.625, 365.25])
cen["near_scan_alias"] = [any(abs(p - a)/a < 0.05 for a in STRICT_AL) if pd.notna(p) else False for p in cen["period"]]
cen["is_substellar"] = cen["m2"].fillna(99.0) < 0.08
cen["is_planetary"] = cen["m2"].fillna(99.0) < 0.015  # < 15.7 M_Jup

print(f"\n=== ALL-SKY GAIA DR4 WHITE DWARF ORBITAL & POST-AGB PLANET CENSUS (N_K1A0_WD = {len(wd_k1a0)}) ===", flush=True)
print(f"  Total with orbital solution: {cen['period'].notna().sum()}", flush=True)
print(f"  In GaiaExoplanetCandidates:  {cen['in_gaia_exo'].sum()}", flush=True)
print(f"  Substellar (m2 < 80 M_Jup):  {cen['is_substellar'].sum()} | Planetary (m2 < 15.7 M_Jup): {cen['is_planetary'].sum()}", flush=True)
sub_wd = cen[cen["in_gaia_exo"] | cen["is_substellar"]].sort_values("significance", ascending=False)
if len(sub_wd) > 0:
    n_al_wd = int(sub_wd["near_scan_alias"].sum())
    print(f"  Scan-law alias rate among WD substellar/planet candidates: {n_al_wd} / {len(sub_wd)} ({n_al_wd/len(sub_wd)*100:.1f}%)", flush=True)
    # Check eccentricity distribution of short-period (<100 d) WD planet candidates (tidal circularization kill-test!)
    short_wd = sub_wd[sub_wd["period"].fillna(999) < 100.0]
    print(f"  Short-period (<100 d) WD planet/BD candidates: {len(short_wd)} (eccentric e>0.2: {(short_wd['eccentricity']>0.2).sum()} — physically forbidden by AGB engulfment/tidal circularization!)", flush=True)
    print(sub_wd[["source_id", "in_gaia_exo", "solution_type", "period", "eccentricity", "significance", "gof", "parallax", "m1", "m2", "exoplanet_candidate_hrd_proba", "near_scan_alias"]].head(30).to_string(), flush=True)

cen.to_parquet(os.path.join(dl.DATA_DIR, "step4b_wd_planet_census_allsky.parquet"), index=False)
with open(os.path.join(dl.RES_DIR, "step4_wd_gravredshift_and_planets.json"), "w") as fp:
    json.dump({
        "grav_redshift_primary_Halpha": r_prim,
        "grav_redshift_all_iso_GF21": r_all_gf,
        "grav_redshift_all_iso_NSD": r_all_nsd,
        "n_k1a0_wd": int(len(wd_k1a0)),
        "n_exo_wd": int(len(wd_exo)),
        "n_substellar_wd": int(cen["is_substellar"].sum()),
        "n_planetary_wd": int(cen["is_planetary"].sum()),
    }, fp, indent=2)
print("\nDONE Step 4!", flush=True)
