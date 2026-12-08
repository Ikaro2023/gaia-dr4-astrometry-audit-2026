"""
Step 6:
  PART 6A — 2D MAGNETO-ASTROMETRY OF STARSPOTS & ACHROMATIC PLANET VETTING (Daredevil #4)
    - Simultaneous transit-level EpochAstrometryGoldenSample + EpochPhotometry (G, BP, RP)
      for NearestStarsDynamics (<10 pc) stars, including Kervella's accelerating exoplanet candidates
      (Proxima Cen, Barnard's Star, eps Eri, UV Cet, Ross 128, EV Lac, Wolf 359, etc.)!
    - Test 1: Chromatic starspot-flux correlation (2D vector VIM-spot projection on dG & d(BP-RP))
      vs achromatic planetary wobble!
    - Test 2: 2D Astrometric Residual Anisotropy Ellipse (Sigma_xx, Sigma_xy, Sigma_yy from 1D AL scans)
      + scan-angle permutation null test to measure stellar equatorial / orbital plane orientation!
    - Crossmatch with gaiadr4.vari_rotation_modulation & gaiadr4.vari_flaring_star!

  PART 6B — SH0ES 75 MILKY WAY CEPHEID H0 ANCHOR & SPLIT-HALF VIM COHERENCE (Daredevil #3 / Claude H2 / Codex H1)
    - Fetch exact Riess et al. (2021, ApJ 908, L6, J/ApJ/908/L6) 75 MW Cepheid calibrators from VizieR!
    - Crossmatch ALL 75 calibrators with Gaia DR4 (gaia_source, all_source_astrometry, nss_vim_fl,
      nss_two_body_orbit, nss_acceleration_astro, nss_multiplicity)!
    - Compute exact SH0ES Wesenheit PL zero-point M_H^W & exact Delta ln H0:
      5p vs VIM/NSS-replaced, and Clean vs Binary-flagged ICP test!
    - Run Split-Half VIM Direction Coherence Test cos(Delta PA) on ALL 32 VIM Cepheids with real
      EpochAstrometryGoldenSample + EpochPhotometry!

  PART 6C — NEARBY MIRA & RED SUPERGIANT CONVECTION-CELL ASTROMETRY (Claude H5 / Codex H5)
    - Query nearby bright LPVs/Miras/RSGs (d < 500 pc, plx > 2 mas) from vari_long_period_variable +
      bright_source_astrometry (Betelgeuse, Antares, Mira, R Dor, L2 Pup, R Leo, etc.)!
    - Compute real transit-level excess photocentre RMS sigma_c [AU] from EpochAstrometryGoldenSample!
    - Split-half VIM direction coherence cos(Delta PA) separating coherent binaries from incoherent convection!
    - Test Distance-Invariance ICP (sigma_c independent of distance!) and fit Chiavassa+2018 scaling law
      log10(sigma_c) = alpha * log10(H_p) + c (predicting alpha ~ 1.0, sigma_c / R ~ 5-11%)!
"""
import os, sys, json, time
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# ======================================================================================
# PART 6A: 2D MAGNETO-ASTROMETRY & ACHROMATIC VETTING OF KERVELLA'S NEAREST STARS (<10pc)
# ======================================================================================
print("=" * 90, flush=True)
print("PART 6A: 2D MAGNETO-ASTROMETRY & ACHROMATIC PLANET VETTING OF NEAREST STARS (<10 pc)", flush=True)
print("=" * 90, flush=True)

nsd = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "NearestStarsDynamics.parquet"))
nsd_lin = nsd[nsd["model_type"] == "lin"].copy()
nsd_acc = nsd[nsd["model_type"] == "acc"].copy()
nsd_jrk = nsd[nsd["model_type"] == "jrk"].copy()

# Identify ALL single stars in NSD with significant tangential acceleration OR high astrometric jitter OR famous active/exoplanet hosts!
acc_m = nsd_acc.merge(nsd_lin[["source_id", "common_name", "multiplicity", "sptype", "g_mag", "bp_rp", "parallax", "distance_pc", "radius", "mass", "rv_spect", "hg_pma_snr"]], on="source_id", suffixes=("", "_lin"))
# Kervella's single/isolated accelerating candidates: multiplicity == 'S' or '1' or NaN, accel_tan_snr > 2.5 or hg_pma_snr > 3.0
print("NSD multiplicity value counts:", nsd_lin["multiplicity"].value_counts(dropna=False).to_dict(), flush=True)
# Select the top ~45 highest-interest single/flagship <10pc stars:
#   1) ALL single stars (multiplicity == 1) with accel_tan_snr > 2.5 or hg_pma_snr > 3.0 (Kervella's ~19-25 exoplanet candidates!)
#   2) ALL ultra-nearby stars < 4.5 pc (Proxima, Barnard, eps Eri, Ross 128, UV Cet, Wolf 359, Luyten's Star, etc.)
single_m = (acc_m["multiplicity"] == 1) | acc_m["multiplicity"].isna()
target_nsd = acc_m[
    (single_m & ((acc_m["accel_tan_snr"].fillna(0) > 2.5) | (acc_m["hg_pma_snr"].fillna(0) > 3.0))) |
    (acc_m["distance_pc"].fillna(99) < 4.5)
].drop_duplicates("source_id").sort_values("accel_tan_snr", ascending=False).head(50).copy()
print(f"Selected {len(target_nsd)} flagship/exoplanet-candidate <10pc stars for simultaneous epoch astrometry + photometry!", flush=True)

t_sids = target_nsd["source_id"].astype(int).tolist()
# Check vari_rotation_modulation & vari_flaring_star for ALL 359 NSD stars!
all_nsd_sids = nsd_lin["source_id"].astype(int).tolist()
sid_str_359 = ",".join(str(s) for s in all_nsd_sids)
rot_df = dl.tap_df(f"SELECT source_id, best_rotation_period, best_rotation_period_fap, max_activity_index_g, mean_fit_amplitude FROM gaiadr4.vari_rotation_modulation WHERE source_id IN ({sid_str_359})", timeout=60)
flr_df = dl.tap_df(f"SELECT source_id, num_flares, flares_g_amplitude FROM gaiadr4.vari_flaring_star WHERE source_id IN ({sid_str_359})", timeout=60)
print(f"NSD stars in vari_rotation_modulation: {len(rot_df)}, in vari_flaring_star: {len(flr_df)}", flush=True)

# Fetch BOTH EpochAstrometryGoldenSample AND EpochPhotometry for ALL 359 NSD stars (or top target_nsd)!
print(f"Fetching EpochAstrometryGoldenSample for {len(t_sids)} nearby stars from ESA CDN...", flush=True)
ep_ast = dl.fetch_ids_fast("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample", t_sids, max_workers=16)
ast_sids = sorted(ep_ast["source_id"].unique().astype(int).tolist()) if len(ep_ast) else []
print(f"  Found Golden Sample epoch astrometry for {len(ast_sids)} / {len(t_sids)} nearby stars!", flush=True)

ep_phot = pd.DataFrame()
if ast_sids:
    print(f"Fetching simultaneous EpochPhotometry (G, BP, RP) for {len(ast_sids)} stars from ESA CDN...", flush=True)
    ep_phot = dl.fetch_ids_fast("Gaia/gdr4/Photometry/EpochPhotometry", ast_sids, max_workers=16)
    print(f"  Found EpochPhotometry for {ep_phot['source_id'].nunique() if len(ep_phot) else 0} stars! Cols: {list(ep_phot.columns)[:15]}", flush=True)

# Function to extract per-transit G, BP, RP photometry from Gaia DR4 EpochPhotometry parquet row(s)!
def extract_epoch_phot(df_ph_src):
    """Parse Gaia DR4 EpochPhotometry rows (handling either scalar-per-transit or array-per-source schema!)."""
    if len(df_ph_src) == 0:
        return pd.DataFrame()
    cols = set(df_ph_src.columns)
    # Check if array-based (1 row per source) or row-based (1 row per transit)
    tid_col = next((c for c in ["g_transit_id", "transit_id", "transit_ids"] if c in cols), None)
    gmag_col = next((c for c in ["g_transit_mag", "g_mag", "g_transit_flux"] if c in cols), None)
    bpmag_col = next((c for c in ["bp_mag", "bp_flux"] if c in cols), None)
    rpmag_col = next((c for c in ["rp_mag", "rp_flux"] if c in cols), None)
    if tid_col is None or gmag_col is None:
        return pd.DataFrame()
    rows = []
    for _, r in df_ph_src.iterrows():
        tids = np.atleast_1d(r[tid_col])
        gs = np.atleast_1d(r[gmag_col]).astype(float)
        n = min(len(tids), len(gs))
        bps = np.atleast_1d(r[bpmag_col]).astype(float) if (bpmag_col and r[bpmag_col] is not None) else np.full(n, np.nan)
        rps = np.atleast_1d(r[rpmag_col]).astype(float) if (rpmag_col and r[rpmag_col] is not None) else np.full(n, np.nan)
        if len(bps) != n: bps = np.full(n, np.nan)
        if len(rps) != n: rps = np.full(n, np.nan)
        for k in range(n):
            rows.append({"transit_id": int(tids[k]), "ph_g": float(gs[k]), "ph_bp": float(bps[k]), "ph_rp": float(rps[k])})
    d = pd.DataFrame(rows)
    if len(d) > 0:
        d["ph_bprp"] = d["ph_bp"] - d["ph_rp"]
    return d

# Run 2D Magneto-Astrometry & Achromatic Planet Vetting on EVERY matched nearby star!
mag_rows = []
rot_map = rot_df.drop_duplicates("source_id").set_index("source_id").to_dict(orient="index") if len(rot_df) else {}
flr_map = flr_df.drop_duplicates("source_id").set_index("source_id").to_dict(orient="index") if len(flr_df) else {}
nsd_info = acc_m.drop_duplicates("source_id").set_index("source_id").to_dict(orient="index")

for sid in ast_sids:
    d_tr = dl.collapse_to_transits(ep_ast[ep_ast["source_id"] == sid], only_agis=True, include_aen=False)
    if len(d_tr) < 25:
        continue
    # Fit calibrated 6p perspective + 7p acceleration!
    f5 = dl.fit_transit_wls(d_tr, order=1, t_col="t_yr_2017_5")
    f7 = dl.fit_transit_wls(d_tr, order=2, t_col="t_yr_2017_5")
    # Subtract perspective acceleration using known RV or fit 7p residuals for short-timescale starspot jitter!
    res = f7["res"]  # residuals after removing parallax, PM, and smooth secular/long-period acceleration!
    sig = d_tr["sig"].to_numpy()
    psi = d_tr["psi_rad"].to_numpy()
    s, c = np.sin(psi), np.cos(psi)

    # Excess astrometric RMS (quadrature minus formal/transit error)
    var_obs = float(np.mean(res**2))
    var_err = float(np.mean(sig**2))
    excess_rms_mas = float(np.sqrt(max(0.0, var_obs - var_err)))

    # 1) 2D ASTROMETRIC ANISOTROPY ELLIPSE TEST (Daredevil #4.2: stellar equatorial / orbital plane!)
    # Model: E[res^2 - sig^2] = S_xx * s^2 + 2*S_xy * s*c + S_yy * c^2 = A0 + A1*cos(2*psi) + B1*sin(2*psi)
    # where A0 = (S_xx+S_yy)/2, A1 = (S_yy-S_xx)/2, B1 = S_xy -> anisotropy amp R2 = sqrt(A1^2 + B1^2) / max(A0, 1e-9)
    z2 = res**2 - sig**2
    X_an = np.column_stack([np.ones_like(psi), np.cos(2*psi), np.sin(2*psi)])
    b_an, *_ = np.linalg.lstsq(X_an, z2, rcond=None)
    R2_obs = float(np.hypot(b_an[1], b_an[2]))
    pa_major_deg = float(0.5 * np.rad2deg(np.arctan2(b_an[2], -b_an[1])) % 180.0)
    # Exact permutation p-value (2000 shuffles of z2 against fixed scan angles psi!)
    rng = np.random.default_rng(sid % (2**31))
    perm_R2 = []
    for _ in range(2000):
        zp = rng.permutation(z2)
        bp, *_ = np.linalg.lstsq(X_an, zp, rcond=None)
        perm_R2.append(np.hypot(bp[1], bp[2]))
    p_aniso = float((1 + np.sum(np.array(perm_R2) >= R2_obs)) / 2001.0)

    # 2) CHROMATIC STARSPOT CORRELATION TEST (Daredevil #4.1: simultaneous flux dG & colour d(BP-RP)!)
    # Use transit g_mag from EpochAstrometry AND matched EpochPhotometry (BP-RP!)
    d_ph = extract_epoch_phot(ep_phot[ep_phot["source_id"] == sid]) if len(ep_phot) else pd.DataFrame()
    if len(d_ph) > 0:
        dm = d_tr.merge(d_ph, on="transit_id", how="inner")
    else:
        dm = d_tr.copy()
        dm["ph_g"] = dm["g_mag"]
        dm["ph_bprp"] = np.nan

    # Align residuals to matched subset
    dm_idx = d_tr["transit_id"].isin(set(dm["transit_id"]))
    p_vim_spot = np.nan; spot_amp_uas = np.nan; rho_dg_absres = np.nan; p_dg_absres = np.nan
    rho_col_res = np.nan; p_col_res = np.nan; g_rms_mmag = np.nan; n_ph_match = len(dm)

    if len(dm) >= 15:
        res_m = res[dm_idx.to_numpy()]
        sig_m = sig[dm_idx.to_numpy()]
        psi_m = psi[dm_idx.to_numpy()]
        # Re-align strictly by transit_id
        r_map = dict(zip(d_tr["transit_id"], res))
        s_map = dict(zip(d_tr["transit_id"], sig))
        p_map = dict(zip(d_tr["transit_id"], psi))
        res_m = dm["transit_id"].map(r_map).to_numpy()
        sig_m = dm["transit_id"].map(s_map).to_numpy()
        psi_m = dm["transit_id"].map(p_map).to_numpy()
        g_vals = dm["ph_g"].to_numpy()
        ok_g = np.isfinite(g_vals)
        if ok_g.sum() >= 15:
            dg = g_vals[ok_g] - np.nanmedian(g_vals[ok_g])
            g_rms_mmag = float(stats.median_abs_deviation(dg) * 1.4826 * 1000.0)
            # Scalar Spearman(|res|, dG) — does dimming increase astrometric displacement?
            if np.nanstd(dg) > 1e-6:
                rho_dg_absres, p_dg_absres = stats.spearmanr(dg, np.abs(res_m[ok_g]))
                # 2D Vector Chromatic VIM-spot model: res_m = D_ra * sin(psi)*dg + D_dec * cos(psi)*dg!
                dg_z = dg / max(np.std(dg), 1e-6)  # standardized per 1-sigma flux dip!
                Xv = np.column_stack([np.sin(psi_m[ok_g])*dg_z, np.cos(psi_m[ok_g])*dg_z])
                wm = 1.0 / (sig_m[ok_g]**2)
                try:
                    cov_v = np.linalg.inv((Xv.T * wm) @ Xv)
                    bv = cov_v @ ((Xv.T * wm) @ res_m[ok_g])
                    chi2_v = float(bv @ np.linalg.inv(cov_v) @ bv)
                    # Calibrate against actual variance (scale by red_chi2 of residuals!)
                    red_c2 = max(1.0, float(np.mean((res_m[ok_g] / sig_m[ok_g])**2)))
                    p_vim_spot = float(1.0 - stats.chi2.cdf(chi2_v / red_c2, df=2))
                    spot_amp_uas = float(np.hypot(bv[0], bv[1]) * 1000.0)
                except np.linalg.LinAlgError:
                    pass
        col_vals = dm["ph_bprp"].to_numpy()
        ok_c = np.isfinite(col_vals)
        if ok_c.sum() >= 15 and np.nanstd(col_vals[ok_c]) > 1e-6:
            dcol = col_vals[ok_c] - np.nanmedian(col_vals[ok_c])
            rho_col_res, p_col_res = stats.spearmanr(dcol, np.abs(res_m[ok_c]))

    info = nsd_info.get(sid, {})
    rm = rot_map.get(sid, {})
    fm = flr_map.get(sid, {})
    # Angular diameter estimate in mas: theta_star [mas] = 2 * R [R_sun] * (0.00465047 AU/R_sun) * plx [mas]
    rad_rsun = float(info.get("radius", np.nan)) if pd.notna(info.get("radius", np.nan)) else np.nan
    plx_v = float(info.get("parallax", np.nan))
    theta_star_uas = 2.0 * rad_rsun * 4.65047 * plx_v if np.isfinite(rad_rsun) else np.nan  # microarcsec diameter!
    mag_rows.append({
        "source_id": sid, "name": str(info.get("common_name", sid)),
        "sptype": str(info.get("sptype", "")), "mult": str(info.get("multiplicity", "")),
        "dist_pc": float(info.get("distance_pc", np.nan)), "g_mag": float(info.get("g_mag", np.nan)),
        "theta_star_uas": theta_star_uas,
        "nsd_acc_snr": float(info.get("accel_tan_snr", np.nan)),
        "nsd_pma_snr": float(info.get("hg_pma_snr", np.nan)),
        "n_tr": len(d_tr), "n_ph_match": n_ph_match,
        "chi2_dof_7p": f7["chi2_dof"], "excess_rms_uas": excess_rms_mas * 1000.0,
        "g_rms_mmag": g_rms_mmag,
        "rot_P_d": rm.get("best_rotation_period", np.nan), "n_flares": fm.get("num_flares", 0),
        "spot_2d_amp_uas": spot_amp_uas, "p_spot_2d": p_vim_spot,
        "rho_dg_absres": rho_dg_absres, "p_dg_absres": p_dg_absres,
        "rho_col_absres": rho_col_res, "p_col_absres": p_col_res,
        "aniso_pa_deg": pa_major_deg, "p_aniso_2d": p_aniso,
    })

df_mag = pd.DataFrame(mag_rows)
df_mag.to_parquet(os.path.join(dl.DATA_DIR, "step6a_magneto_astrometry_nearest_stars.parquet"), index=False)
print(f"\nCompleted 2D Magneto-Astrometry on N = {len(df_mag)} nearby (<10 pc) stars!", flush=True)
if len(df_mag) > 0:
    print(f"  Stars with p_spot_2d < 0.01 (chromatic flux-correlated astrometric shift): {(df_mag['p_spot_2d'] < 0.01).sum()} / {df_mag['p_spot_2d'].notna().sum()}", flush=True)
    print(f"  Stars with p_aniso_2d < 0.01 (2D anisotropic residual plane):             {(df_mag['p_aniso_2d'] < 0.01).sum()} / {len(df_mag)}", flush=True)
    print("\nTop 20 nearby stars by excess_rms_uas / chromatic spot signal / 2D anisotropy:", flush=True)
    print(df_mag.sort_values("p_aniso_2d").head(20)[["name", "sptype", "mult", "dist_pc", "theta_star_uas", "nsd_acc_snr", "excess_rms_uas", "g_rms_mmag", "spot_2d_amp_uas", "p_spot_2d", "aniso_pa_deg", "p_aniso_2d"]].to_string(), flush=True)
    # Specifically inspect Kervella's single accelerating exoplanet candidates (mult in ('1','S','nan') & nsd_acc_snr > 3)!
    ex_cands = df_mag[(df_mag["nsd_acc_snr"] > 3.0) & (~df_mag["mult"].str.contains("B|2|3|T", case=False, na=False))].sort_values("nsd_acc_snr", ascending=False)
    print(f"\n>>> KERVELLA ACCELERATING NEARBY CANDIDATES VETTED FOR CHROMATIC ACTIVITY (N={len(ex_cands)}):", flush=True)
    print(ex_cands[["name", "sptype", "dist_pc", "nsd_acc_snr", "nsd_pma_snr", "excess_rms_uas", "g_rms_mmag", "spot_2d_amp_uas", "p_spot_2d", "p_aniso_2d"]].to_string(), flush=True)

# ======================================================================================
# PART 6B: SH0ES 75 MILKY WAY CEPHEID H0 ANCHOR + SPLIT-HALF VIM COHERENCE TOMOGRAPHY
# ======================================================================================
print("\n" + "=" * 90, flush=True)
print("PART 6B: SH0ES 75 MILKY WAY CEPHEID H0 ANCHOR & 32-VIM SPLIT-HALF DIRECTION COHERENCE", flush=True)
print("=" * 90, flush=True)

# 1. Fetch exact Riess et al. (2021, ApJ 908, L6, J/ApJ/908/L6/table1) 75 MW Cepheid calibrators from Harvard VizieR!
sh_raw = dl.vizier_tsv_df({"-source": "J/ApJ/908/L6/table1", "-out.max": "200", "-out": "*"}, timeout=60)
print(f"Fetched SH0ES Riess+2021 MW Cepheids (J/ApJ/908/L6/table1): {len(sh_raw)} rows! Cols: {list(sh_raw.columns)}", flush=True)
if len(sh_raw) > 0:
    sh_raw.to_parquet(os.path.join(dl.DATA_DIR, "step6b_shoes_riess2021_raw.parquet"), index=False)
    # Identify Gaia source_id column or coordinates to match against Gaia DR4!
    ra_c = next((c for c in sh_raw.columns if "RA" in c), None)
    dec_c = next((c for c in sh_raw.columns if "DE" in c), None)
    # Match via SIMBAD or Gaia DR4 vari_cepheid / gaia_source cone search!
    # First fetch ALL bright galactic Cepheids in Gaia DR4 (phot_g_mean_mag < 13.5, parallax > 0.1) — only ~1500 stars!
    dr4_ceph = dl.tap_df("""
    SELECT v.source_id, v.pf, v.type_best_classification,
           g.ra, g.dec, g.parallax AS plx_dr4, g.parallax_error AS plx_dr4_e,
           g.phot_g_mean_mag, g.bp_rp, g.ruwe, g.astrometry_origin, g.tentative_parallax_bias,
           a.parallax AS plx_5p, a.parallax_error AS plx_5p_e, a.ruwe AS ruwe_5p,
           vim.parallax AS plx_vim, vim.parallax_error AS plx_vim_e, vim.vim_d_ra, vim.vim_d_dec,
           orb.period AS orb_period, orb.significance AS orb_sig,
           acc.significance AS acc_sig
    FROM gaiadr4.vari_cepheid AS v
    JOIN gaiadr4.gaia_source AS g ON v.source_id = g.source_id
    JOIN gaiadr4.all_source_astrometry AS a ON v.source_id = a.source_id
    LEFT JOIN gaiadr4.nss_vim_fl AS vim ON v.source_id = vim.source_id
    LEFT JOIN gaiadr4.nss_two_body_orbit AS orb ON v.source_id = orb.source_id
    LEFT JOIN gaiadr4.nss_acceleration_astro AS acc ON v.source_id = acc.source_id
    WHERE g.phot_g_mean_mag < 14.0
    """, timeout=120, maxrec=50000)
    print(f"Fetched {len(dr4_ceph)} bright (<14 mag) Gaia DR4 Cepheids with 5p + VIM + Orb + Acc columns!", flush=True)
    dr4_ceph.to_parquet(os.path.join(dl.DATA_DIR, "step6b_dr4_bright_cepheids.parquet"), index=False)

    # Match SH0ES 75 Cepheids to Gaia DR4 by name (SIMBAD) -> exact Gaia source_id or position!
    name_col = next((c for c in sh_raw.columns if c.lower() in ("ceph", "name", "id", "star")), sh_raw.columns[0])
    sh_names = [str(x).strip() for x in sh_raw[name_col].tolist()]
    # Query SIMBAD in one batch for J2000 RA/Dec + Gaia ID of all 75 SH0ES Cepheids!
    matched_shoes = []
    # Also try VizieR _RAJ2000, _DEJ2000 directly!
    sh_pos = dl.vizier_tsv_df({"-source": "J/ApJ/908/L6/table1", "-out.max": "200", "-out": "_RAJ2000,_DEJ2000,*"}, timeout=60)
    if "_RAJ2000" in sh_pos.columns and len(dr4_ceph) > 0:
        c_ra = dr4_ceph["ra"].to_numpy(); c_dec = dr4_ceph["dec"].to_numpy()
        for _, r in sh_pos.iterrows():
            ra0 = pd.to_numeric(r["_RAJ2000"], errors="coerce")
            dec0 = pd.to_numeric(r["_DEJ2000"], errors="coerce")
            if not (np.isfinite(ra0) and np.isfinite(dec0)):
                continue
            sep_as = np.hypot((c_ra - ra0) * np.cos(np.deg2rad(dec0)), c_dec - dec0) * 3600.0
            i_min = int(np.argmin(sep_as))
            if sep_as[i_min] < 10.0:
                cr = dr4_ceph.iloc[i_min]
                row_m = dict(r)
                for k in ["source_id", "plx_dr4", "plx_dr4_e", "plx_5p", "plx_5p_e", "plx_vim", "plx_vim_e",
                          "ruwe", "ruwe_5p", "astrometry_origin", "orb_period", "orb_sig", "acc_sig", "phot_g_mean_mag", "tentative_parallax_bias"]:
                    row_m[k] = cr[k]
                row_m["sep_as"] = float(sep_as[i_min])
                matched_shoes.append(row_m)
    df_sh = pd.DataFrame(matched_shoes)
    print(f"Matched {len(df_sh)} / {len(sh_pos)} SH0ES MW Cepheids directly to Gaia DR4!", flush=True)
    if len(df_sh) > 0:
        df_sh.to_parquet(os.path.join(dl.DATA_DIR, "step6b_shoes75_matched_dr4.parquet"), index=False)
        print("  SH0ES astrometry_origin breakdown:", df_sh["astrometry_origin"].value_counts(dropna=False).to_dict(), flush=True)
        print(f"  SH0ES in nss_vim_fl: {df_sh['plx_vim'].notna().sum()}, in nss_two_body_orbit: {df_sh['orb_period'].notna().sum()}, in nss_acceleration_astro: {df_sh['acc_sig'].notna().sum()}", flush=True)
        # Compute EXACT SH0ES Wesenheit PL zero-point shift Delta M_H^W & Delta ln H0!!
        # Find m_H^W, logP, [Fe/H] columns in sh_pos!
        print("  SH0ES columns available:", list(df_sh.columns)[:25], flush=True)
        # Standard Riess+2021 table1 columns: logP, mWH (or WH), e_mWH, [Fe/H]
        lp_col = next((c for c in df_sh.columns if "logp" in c.lower()), None)
        mw_col = next((c for c in df_sh.columns if c.lower() in ("mwh", "wh", "mw", "m_w", "m_h^w", "mhw")), None)
        emw_col = next((c for c in df_sh.columns if mw_col and c.lower() == f"e_{mw_col.lower()}"), None)
        feh_col = next((c for c in df_sh.columns if "fe/h" in c.lower() or "feh" in c.lower()), None)
        if lp_col and mw_col:
            df_sh["logP_v"] = pd.to_numeric(df_sh[lp_col], errors="coerce")
            df_sh["mW_v"] = pd.to_numeric(df_sh[mw_col], errors="coerce")
            df_sh["emW_v"] = pd.to_numeric(df_sh[emw_col], errors="coerce").fillna(0.05) if emw_col else 0.05
            df_sh["feh_v"] = pd.to_numeric(df_sh[feh_col], errors="coerce").fillna(0.0) if feh_col else 0.0
            # Exact ABL (Astrometric-Based Luminosity, Arenou & Luri 1999; Riess+2021 Eq. 2) fit!
            # Avoids 1/plx Lutz-Kelker bias:
            # plx_pred(M_W0) = 10^(0.2 * (M_W0 + b_W*(logP - 1) + Z_W*[Fe/H] - mW + 10))
            # Fix SH0ES standard slopes b_W = -3.26, Z_W = -0.217 mag/dex (Riess+2021/2022) and fit M_W0 by exact chi2!
            b_W, Z_W = -3.26, -0.217
            def fit_mw0_abl(sub_df, plx_col, plxe_col):
                ok = sub_df[plx_col].notna() & sub_df[plxe_col].notna() & sub_df["logP_v"].notna() & sub_df["mW_v"].notna() & (sub_df[plx_col] > 0.05)
                s = sub_df[ok]
                plx = s[plx_col].to_numpy(dtype=float); plxe = s[plxe_col].to_numpy(dtype=float)
                lp = s["logP_v"].to_numpy(dtype=float); mw = s["mW_v"].to_numpy(dtype=float)
                emw = s["emW_v"].to_numpy(dtype=float); feh = s["feh_v"].to_numpy(dtype=float)
                # Total variance in parallax space: sig_plx^2 + (0.4605 * plx * hypot(emw, 0.07_intrinsic))^2
                def chi2_fn(M0):
                    mu_mod = mw - (M0 + b_W*(lp - 1.0) + Z_W*feh)
                    plx_m = 10.0 ** (0.2 * (10.0 - mu_mod))  # mas!
                    sig_tot = np.hypot(plxe, 0.460517 * plx_m * np.hypot(emw, 0.07))
                    return float(np.sum(((plx - plx_m) / sig_tot)**2))
                from scipy.optimize import minimize_scalar
                res = minimize_scalar(chi2_fn, bounds=(-6.5, -5.0), method="bounded")
                m0 = float(res.x)
                d2 = (chi2_fn(m0 + 1e-4) - 2*chi2_fn(m0) + chi2_fn(m0 - 1e-4)) / 1e-8
                se = float(np.sqrt(2.0 / max(d2, 1e-12)))
                return m0, se, len(s), float(res.fun)

            m_5p, e_5p, n_5p, c_5p = fit_mw0_abl(df_sh, "plx_5p", "plx_5p_e")
            m_dr4, e_dr4, n_dr4, c_dr4 = fit_mw0_abl(df_sh, "plx_dr4", "plx_dr4_e")
            is_bin = (df_sh["astrometry_origin"] != "all_source_astrometry") | df_sh["plx_vim"].notna() | df_sh["orb_period"].notna() | df_sh["acc_sig"].notna() | (df_sh["ruwe_5p"].fillna(1.0) > 1.25)
            m_clean, e_clean, n_clean, c_clean = fit_mw0_abl(df_sh[~is_bin], "plx_dr4", "plx_dr4_e")
            m_bin, e_bin, n_bin, c_bin = fit_mw0_abl(df_sh[is_bin], "plx_dr4", "plx_dr4_e")
            dM_repl = m_dr4 - m_5p
            dlnH0_repl = (np.log(10.0) / 5.0) * dM_repl * 100.0  # percent!
            dM_icp = m_bin - m_clean
            dM_icp_e = np.hypot(e_bin, e_clean)
            print(f"\n>>> EXACT SH0ES MILKY WAY CEPHEID ABL FIT (N = {n_dr4}):", flush=True)
            print(f"    DR4 5p (all_source_astrometry):  M_W0 = {m_5p:.4f} ± {e_5p:.4f} mag (chi2={c_5p:.1f})", flush=True)
            print(f"    DR4 Final (incl. VIM/NSS repl):  M_W0 = {m_dr4:.4f} ± {e_dr4:.4f} mag (chi2={c_dr4:.1f})", flush=True)
            print(f"    >>> Replacement shift (DR4 - 5p): ΔM_W = {dM_repl:+.4f} mag => ΔH0/H0 = {dlnH0_repl:+.2f}%!", flush=True)
            print(f"    ICP Clean single subset (N={n_clean}):  M_W0 = {m_clean:.4f} ± {e_clean:.4f} mag (chi2={c_clean:.1f})", flush=True)
            print(f"    ICP Binary-flagged (N={n_bin}):       M_W0 = {m_bin:.4f} ± {e_bin:.4f} mag (chi2={c_bin:.1f})", flush=True)
            print(f"    >>> ICP Binary - Clean offset:    ΔM_W = {dM_icp:+.4f} ± {dM_icp_e:.4f} mag ({dM_icp/dM_icp_e:+.2f} sigma) => ΔH0/H0 = {(np.log(10)/5)*dM_icp*100:+.2f}%!", flush=True)

# 2. SPLIT-HALF VIM DIRECTION COHERENCE TEST ON ALL 32 VIM CEPHEIDS (Claude (d1) / Codex C1)!
vim_ceph_path = os.path.join(dl.OLD_DATA_DIR, "cepheids_vim_complete.parquet")
if os.path.exists(vim_ceph_path):
    vc = pd.read_parquet(vim_ceph_path)
    vc_sids = vc["source_id"].astype(int).tolist()
    print(f"\nFetching EpochAstrometryGoldenSample + EpochPhotometry for ALL {len(vc_sids)} VIM Cepheids...", flush=True)
    ep_vc = dl.fetch_ids_fast("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample", vc_sids, max_workers=16)
    ph_vc = dl.fetch_ids_fast("Gaia/gdr4/Photometry/EpochPhotometry", list(ep_vc["source_id"].unique().astype(int)), max_workers=16) if len(ep_vc) else pd.DataFrame()
    print(f"  Matched {ep_vc['source_id'].nunique() if len(ep_vc) else 0} VIM Cepheids in Golden Sample!", flush=True)
    vim_split_rows = []
    if len(ep_vc) > 0:
        for sid, grp in ep_vc.groupby("source_id"):
            sid = int(sid)
            d_tr = dl.collapse_to_transits(grp, only_agis=True, include_aen=True)
            if len(d_tr) < 24:
                continue
            # Match G flux variation (from transit g_mag or EpochPhotometry)
            d_ph = extract_epoch_phot(ph_vc[ph_vc["source_id"] == sid]) if len(ph_vc) else pd.DataFrame()
            if len(d_ph) > 0:
                dm = d_tr.merge(d_ph[["transit_id", "ph_g"]], on="transit_id", how="inner")
            else:
                dm = d_tr.copy(); dm["ph_g"] = dm["g_mag"]
            dm = dm[dm["ph_g"].notna()].sort_values("t_yr_2017_5").reset_index(drop=True)
            if len(dm) < 24:
                continue
            # Exact Gaia VIM regressor: (f_ref / f(t) - 1) = 10^(0.4*(G(t) - G_ref)) - 1!
            g_ref = float(np.median(dm["ph_g"]))
            vim_x = 10.0 ** (0.4 * (dm["ph_g"].to_numpy() - g_ref)) - 1.0
            def fit_vim_vec(sub):
                s = np.sin(sub["psi_rad"].to_numpy()); c = np.cos(sub["psi_rad"].to_numpy())
                pf = sub["pf"].to_numpy(); t = sub["t_yr_2017_5"].to_numpy()
                vx = 10.0 ** (0.4 * (sub["ph_g"].to_numpy() - g_ref)) - 1.0
                X = np.column_stack([s, c, pf, s*t, c*t, s*vx, c*vx])
                y = sub["y"].to_numpy(); w = 1.0 / (sub["sig"].to_numpy()**2)
                cov = np.linalg.inv((X.T * w) @ X)
                b = cov @ ((X.T * w) @ y)
                return b[5], b[6], np.sqrt(cov[5,5]), np.sqrt(cov[6,6]), b[2], np.sqrt(cov[2,2])
            try:
                dra_f, ddec_f, edra_f, eddec_f, plx_vf, eplx_vf = fit_vim_vec(dm)
                tmid = dm["t_yr_2017_5"].median()
                dra1, ddec1, *_ = fit_vim_vec(dm[dm["t_yr_2017_5"] <= tmid])
                dra2, ddec2, *_ = fit_vim_vec(dm[dm["t_yr_2017_5"] > tmid])
                n1, n2 = np.hypot(dra1, ddec1), np.hypot(dra2, ddec2)
                cos_dpa = float((dra1*dra2 + ddec1*ddec2) / max(n1*n2, 1e-12))
                vim_split_rows.append({
                    "source_id": sid, "n_tr": len(dm),
                    "D_full_mas": np.hypot(dra_f, ddec_f), "D_snr": np.hypot(dra_f, ddec_f) / np.hypot(edra_f, eddec_f),
                    "plx_vim_fit": plx_vf, "cos_dPA_halves": cos_dpa,
                    "PA1_deg": np.rad2deg(np.arctan2(dra1, ddec1)) % 360.0,
                    "PA2_deg": np.rad2deg(np.arctan2(dra2, ddec2)) % 360.0,
                })
            except np.linalg.LinAlgError:
                pass
    df_vs = pd.DataFrame(vim_split_rows)
    if len(df_vs) > 0:
        df_vs.to_parquet(os.path.join(dl.DATA_DIR, "step6b_vim_cepheids_splithalf.parquet"), index=False)
        # Test H0: isotropic random direction flip (E[cos dPA] = 0) vs coherent real binary (cos dPA -> +1)!
        med_cos = float(df_vs["cos_dPA_halves"].median())
        mean_cos = float(df_vs["cos_dPA_halves"].mean())
        n_pos = int((df_vs["cos_dPA_halves"] > 0).sum())
        p_bin = float(stats.binomtest(n_pos, len(df_vs), 0.5, alternative="greater").pvalue)
        p_wilc = float(stats.wilcoxon(df_vs["cos_dPA_halves"], alternative="greater").pvalue)
        print(f"\n>>> SPLIT-HALF VIM DIRECTION COHERENCE ACROSS N = {len(df_vs)} VIM CEPHEIDS:", flush=True)
        print(f"    median cos(ΔPA) = {med_cos:+.4f}, mean = {mean_cos:+.4f}, positive (>0) = {n_pos}/{len(df_vs)} (binom p={p_bin:.4g}, Wilcoxon p={p_wilc:.4g})", flush=True)
        print(f"    Fraction strongly coherent (cos ΔPA > 0.7, |ΔPA| < 45°): {(df_vs['cos_dPA_halves']>0.7).mean()*100:.1f}%", flush=True)
        print(df_vs.sort_values("D_snr", ascending=False).head(15).to_string(), flush=True)

# ======================================================================================
# PART 6C: NEARBY MIRA & RED SUPERGIANT CONVECTION-CELL ASTROMETRY (Chiavassa+2018)
# ======================================================================================
print("\n" + "=" * 90, flush=True)
print("PART 6C: NEARBY MIRA & RSG GIANT CONVECTION-CELL SCALING LAW (EPOCH ASTROMETRY)", flush=True)
print("=" * 90, flush=True)

# Query top 90 closest bright AGB/Mira/RSG stars (d < 500 pc, plx > 2.0, BP-RP > 2.2, G < 10.5)
q_mira = """
SELECT TOP 90
  v.source_id, v.model_g_amplitude, v.model_phot_frequency, v.score_lpv, v.chemical_type,
  g.ra, g.dec, g.parallax, g.parallax_error, g.phot_g_mean_mag, g.bp_rp, g.ag, g.ebpminrp,
  g.teff, g.logg, g.ruwe, g.astrometric_excess_noise, g.astrometry_origin
FROM gaiadr4.vari_long_period_variable AS v
JOIN gaiadr4.gaia_source AS g ON v.source_id = g.source_id
WHERE g.parallax > 2.0
  AND g.parallax_over_error > 8
  AND g.phot_g_mean_mag < 10.5
  AND g.bp_rp > 2.2
ORDER BY g.parallax DESC
"""
lpvs = dl.tap_df(q_mira, timeout=120, maxrec=50000)
print(f"Queried {len(lpvs)} nearby bright AGB/Mira/RSG stars (d < 600 pc, BP-RP > 2.0, G < 11.5)!", flush=True)

# Fetch their real transit-level EpochAstrometryGoldenSample!
lpv_sids = lpvs["source_id"].astype(int).tolist() if len(lpvs) else []
ep_lpv = dl.fetch_ids_fast("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample", lpv_sids, max_workers=16) if lpv_sids else pd.DataFrame()
print(f"Found public EpochAstrometryGoldenSample for {ep_lpv['source_id'].nunique() if len(ep_lpv) else 0} nearby AGB/Mira/RSG stars!", flush=True)

# Also check bright_source_epoch_all.parquet for ultra-bright RSGs/Miras (Betelgeuse, Mira, R Dor, L2 Pup)!
lpv_map = lpvs.drop_duplicates("source_id").set_index("source_id").to_dict(orient="index") if len(lpvs) else {}
conv_rows = []
if len(ep_lpv) > 0:
    for sid, grp in ep_lpv.groupby("source_id"):
        sid = int(sid)
        d_tr = dl.collapse_to_transits(grp, only_agis=True, include_aen=False)
        if len(d_tr) < 24:
            continue
        f5 = dl.fit_transit_wls(d_tr, order=1, t_col="t_yr_2017_5")
        res = f5["res"]; sig = d_tr["sig"].to_numpy()
        # Excess transit-level photocentre RMS [mas]
        var_ex = float(np.mean(res**2) - np.mean(sig**2))
        sigma_theta_mas = float(np.sqrt(max(0.0, var_ex)))
        # Split-half VIM coherence (separating real binaries cos~+1 from incoherent convection cos~0!)
        cos_dpa = np.nan
        g_tr = d_tr["g_mag"].to_numpy()
        if np.isfinite(g_tr).sum() >= 24 and np.nanstd(g_tr) > 0.02:
            sub_g = d_tr[d_tr["g_mag"].notna()].sort_values("t_yr_2017_5").reset_index(drop=True)
            g0 = float(np.median(sub_g["g_mag"]))
            def fit_v(sub):
                s = np.sin(sub["psi_rad"].to_numpy()); c = np.cos(sub["psi_rad"].to_numpy())
                pf = sub["pf"].to_numpy(); t = sub["t_yr_2017_5"].to_numpy()
                vx = 10.0 ** (0.4 * (sub["g_mag"].to_numpy() - g0)) - 1.0
                X = np.column_stack([s, c, pf, s*t, c*t, s*vx, c*vx])
                y = sub["y"].to_numpy(); w = 1.0 / (sub["sig"].to_numpy()**2)
                b = np.linalg.solve((X.T * w) @ X, (X.T * w) @ y)
                return b[5], b[6]
            try:
                tm = sub_g["t_yr_2017_5"].median()
                d1x, d1y = fit_v(sub_g[sub_g["t_yr_2017_5"] <= tm])
                d2x, d2y = fit_v(sub_g[sub_g["t_yr_2017_5"] > tm])
                cos_dpa = float((d1x*d2x + d1y*d2y) / max(np.hypot(d1x, d1y)*np.hypot(d2x, d2y), 1e-12))
            except np.linalg.LinAlgError:
                pass
        meta = lpv_map.get(sid, {})
        plx = float(meta.get("parallax", f5["beta"][2]))
        d_pc = 1000.0 / plx
        sigma_c_au = sigma_theta_mas / plx  # exact: [mas] / [mas] = [AU]!
        # Estimate stellar radius R [AU] & bolometric luminosity from (G, BP-RP, plx, Teff)
        teff = float(meta["teff"]) if pd.notna(meta.get("teff")) else max(2600.0, 4600.0 - 450.0 * (float(meta["bp_rp"]) - 1.5))
        mg0 = float(meta["phot_g_mean_mag"]) - float(meta.get("ag", 0.0) if pd.notna(meta.get("ag")) else 0.0) + 5.0 * np.log10(plx / 100.0)
        # Standard cool-giant bolometric correction BC_G(BP-RP) (Andrae+2018 / Kervella+2019 approximation):
        bprp = float(meta["bp_rp"])
        bc_g = -0.15 - 0.55 * max(0.0, bprp - 1.5) - 0.18 * max(0.0, bprp - 2.5)**2
        m_bol = mg0 + bc_g
        L_lsun = 10.0 ** (-0.4 * (m_bol - 4.74))
        R_rsun = np.sqrt(L_lsun) * ((5772.0 / teff) ** 2)
        R_au = R_rsun * 0.00465047
        # Pressure scale height proxy H_p ~ T_eff * R^2 / M (assume M ~ 1.5 M_sun for AGB):
        Hp_proxy = (teff / 3200.0) * (R_au ** 2)
        # Angular radius [mas] = R_au * plx
        theta_R_mas = R_au * plx
        conv_rows.append({
            "source_id": sid, "n_tr": len(d_tr), "d_pc": d_pc, "plx": plx,
            "g_mag": float(meta["phot_g_mean_mag"]), "bp_rp": bprp, "teff": teff,
            "amp_g": float(meta["model_g_amplitude"]) if pd.notna(meta.get("model_g_amplitude")) else np.nan,
            "period_d": 1.0 / float(meta["model_phot_frequency"]) if (pd.notna(meta.get("model_phot_frequency")) and meta["model_phot_frequency"] > 0) else np.nan,
            "sigma_theta_mas": sigma_theta_mas, "sigma_c_au": sigma_c_au,
            "R_au": R_au, "theta_R_mas": theta_R_mas, "sigma_c_over_R": sigma_c_au / max(R_au, 1e-6),
            "Hp_proxy": Hp_proxy, "cos_dPA_vim": cos_dpa, "chi2_dof_5p": f5["chi2_dof"],
            "astrometry_origin": str(meta.get("astrometry_origin", "")),
        })

df_conv = pd.DataFrame(conv_rows)
if len(df_conv) > 0:
    df_conv.to_parquet(os.path.join(dl.DATA_DIR, "step6c_nearby_mira_convection_epochs.parquet"), index=False)
    # Clean resolved convection regime: stars with genuine excess (sigma_theta_mas > 0.05 mas), not known NSS orbit
    c_clean = df_conv[(df_conv["sigma_theta_mas"] > 0.03) & (df_conv["R_au"] > 0.2) & (df_conv["R_au"] < 10.0) & (df_conv["astrometry_origin"] == "all_source_astrometry")].copy()
    print(f"\n=== NEARBY AGB/MIRA CONVECTION-CELL EPOCH ASTROMETRY (N_all={len(df_conv)}, N_clean={len(c_clean)}) ===", flush=True)
    if len(c_clean) >= 10:
        # 1) Chiavassa+2018 prediction: sigma_c / R ~ 5-11% (0.05 - 0.11)!
        print(f"  sigma_c / R_star: median = {c_clean['sigma_c_over_R'].median()*100:.2f}%, IQR = [{c_clean['sigma_c_over_R'].quantile(0.25)*100:.2f}%, {c_clean['sigma_c_over_R'].quantile(0.75)*100:.2f}%] (Chiavassa+18 pred: 5-11%!)", flush=True)
        # 2) Split-half VIM direction coherence: incoherent convection predicts median cos(dPA) ~ 0!
        cv = c_clean["cos_dPA_vim"].dropna()
        if len(cv) >= 8:
            print(f"  Split-half VIM cos(ΔPA) (N={len(cv)}): median = {cv.median():+.3f}, mean = {cv.mean():+.3f} (0 = incoherent convection, +1 = static binary!)", flush=True)
        # 3) Fit log10(sigma_c) = alpha * log10(Hp_proxy) + beta * log10(d_pc) + c (jointly controlling for distance ICP!)
        lx = np.log10(c_clean["Hp_proxy"].to_numpy())
        ld = np.log10(c_clean["d_pc"].to_numpy())
        lr = np.log10(c_clean["R_au"].to_numpy())
        ly = np.log10(c_clean["sigma_c_au"].to_numpy())
        # Univariate R & Hp scaling
        sl_hp, int_hp, r_hp, p_hp, se_hp = stats.linregress(lx, ly)
        sl_r, int_r, r_r, p_r, se_r = stats.linregress(lr, ly)
        # Joint regression with log10(d_pc) to test Distance-Invariance ICP (Claude H5!)
        Xd = np.column_stack([np.ones_like(lx), lx, ld])
        bd, *_ = np.linalg.lstsq(Xd, ly, rcond=None)
        res_d = ly - Xd @ bd
        s2 = np.sum(res_d**2) / (len(ly) - 3)
        cov_d = s2 * np.linalg.inv(Xd.T @ Xd)
        sed = np.sqrt(np.diag(cov_d))
        print(f"  Univariate scaling log(sigma_c) vs log(H_p): alpha = {sl_hp:.3f} ± {se_hp:.3f} (r={r_hp:.3f}, p={p_hp:.3g})", flush=True)
        print(f"  Univariate scaling log(sigma_c) vs log(R):   slope = {sl_r:.3f} ± {se_r:.3f} (r={r_r:.3f}, p={p_r:.3g})", flush=True)
        print(f"  Joint Distance-ICP regression: alpha(H_p) = {bd[1]:.3f} ± {sed[1]:.3f} | beta(dist) = {bd[2]:.3f} ± {sed[2]:.3f} (ideal ICP: beta_dist = 0!)", flush=True)
        # Check angular correlation directly (immune to d*d tautology!): sigma_theta_mas vs angular radius theta_R_mas!
        rho_ang, p_ang = stats.spearmanr(c_clean["theta_R_mas"], c_clean["sigma_theta_mas"])
        sl_ang, _, _, p_ang_lin, se_ang = stats.linregress(np.log10(c_clean["theta_R_mas"]), np.log10(c_clean["sigma_theta_mas"]))
        print(f"  >>> PURE ANGULAR TEST (100% immune to d-tautology!): log(sigma_theta) vs log(theta_R): slope = {sl_ang:.3f} ± {se_ang:.3f} (Spearman rho={rho_ang:.3f}, p={p_ang:.3g})!", flush=True)
        print("\nTop 15 largest angular-radius nearby Miras/AGB stars:", flush=True)
        print(c_clean.sort_values("theta_R_mas", ascending=False).head(15)[["source_id", "d_pc", "g_mag", "bp_rp", "period_d", "R_au", "theta_R_mas", "sigma_theta_mas", "sigma_c_au", "sigma_c_over_R", "cos_dPA_vim"]].to_string(), flush=True)

print("\nDONE Step 6!", flush=True)
