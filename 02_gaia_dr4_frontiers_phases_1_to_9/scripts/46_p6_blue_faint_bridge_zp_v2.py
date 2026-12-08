"""
Phase-6 Milestone 2 (GIT-LOCKED BEFORE EXECUTION!):
  Method: `gaia_dr4_bright_red_zp_chain_v2` (ZERO-EXTRAPOLATION BLUE FAINT BRIDGE!)
  Purpose: Directly resolve the Phase-4 30.7 uas Chain A (+41.1 ± 12.1) vs Chain B (+10.4 ± 8.8) chromatic
  extrapolation ambiguity by measuring the Gaia DR4 faint-to-intermediate parallax offset DIRECTLY inside
  the exact Milliquas spectroscopic QSO colour window (BP-RP_2 ~ 0.65, G_2 ~ 18.0-19.5) with ZERO extrapolation!

  Pre-Registered Architecture:
    1) ALL-SKY BLUE FAINT WIDE-BINARY BRIDGE (El-Badry+2021 `J/MNRAS/506/2269/catalog` -> `gaiadr4.gaia_source` + `all_source_astrometry`):
         * Queries ALL 6 RA slices (0..60 ... 300..360) for:
             (a) `BinType=WDMS` (G1 in [11.5,16.5], G2 in [16.5,19.8], R<0.01, theta>3") -> faint BLUE white-dwarf secondaries!
             (b) `BinType=MSMS` (G1 in [11.5,16.5], G2 in [17.2,19.8], BPmag2<19.6, R<0.01, theta>3", local BP-RP_2<1.5) -> faint BLUE MS/halo secondaries!
         * Enforces unified `all_source_astrometry` cleanliness on BOTH components:
             `astrometry_origin == 'all_source_astrometry'`, `ruwe_asa < 1.25`, `ipd_ha_asa < 0.15`, `ipd_mp_asa <= 2`, `theta_as >= 3.0"`, `sepAU < 20000`.
         * Physically classifies every secondary via absolute magnitude `M_G2 = G2 + 5*log10(plx1/100)` (`plx1 > 0.5`):
             `WD_secondary` vs `Blue_MS_secondary` vs `Red_MS_secondary` (also merging with Phase-3/4 red M-dwarf bridge enriched with ASA IPD + `nu_eff`/`pseudocolour`!).
    2) CONTROLLED ZERO-EXTRAPOLATION CHROMATIC RESOLUTION:
         * Measures `dplx_blue_bridge = plx1_corr - plx2_corr` DIRECTLY inside the QSO colour window `BP-RP_2 in [0.15, 1.15]`
           (zero extrapolation across the M-dwarf gap!), PLUS WLS evaluated at the exact intermediate+faint anchor node
           `(G_1 = 15.94 [bright-WB G2 median], G_2 = G_node, BP-RP_2 = 0.654 [Milliquas QSO median])`!
         * Directly tests `WD_secondary` vs `Blue_MS_secondary` in overlapping colour `[0.3, 1.4]` (testing whether WDs carry a
           distinct Balmer/SED/nu_eff parallax offset!) AND compares 5-parameter (`nu_eff`) vs 6-parameter (`pseudocolour`) astrometry!
         * Maps the full 8-bin chromatic profile across `BP-RP_2 in [-0.4, +3.8]` testing linear vs broken/piecewise chromaticity!
    3) UPDATED ZERO-EXTRAPOLATION ZP CHAIN & EXTERNAL SH0ES H0:
         * Combines Milliquas `Type=='Q*'` spectroscopic QSO anchor `z_QSO(G_node)` + zero-extrapolation blue-bridge step
           (All-Blue, Blue-MS-Only, and WD-Only variants) + Cepheid-matched 2D-(G, BP-RP) bright-WB step (-2.83 ± 1.05 uas)
           + 5.85 uas ESA DR4 spatial covariance floor -> directly tests Chain A (+41.1) vs Chain B (+10.4) & updates external SH0ES H0!
    4) INDEPENDENT NON-GAIA BRIGHT-STAR EXTERNAL TRUTH CHECKS:
         * Stassun & Torres (2016) Detached Eclipsing Binaries (`J/ApJ/831/L6`, 116 bright EBs, `plxEB` independent of Gaia) matched via
           15" ARI_TAP cone search with `|G - V| < 1.8` magnitude match (handling J2000->J2017.5 proper motion of nearby bright EBs!).
         * Groenewegen (2021) VLBI/HST (`J/A+A/654/A20/table1`) stratified by `r_plx` and high-precision `e_plx < 0.10 mas` subset!

  Pre-Registered Gates (Z1-Z4):
    * Z1: N_blue_qso_window >= 300 across >= 10/12 base pixels AND se_emp <= 6.0 uas (plus N_blue_ms >= 80 for WD vs MS check).
    * Z2: Resolves the 30.7 uas Chain A vs B ambiguity with total ZP measurement uncertainty < 8.5 uas (before spatial floor) AND explicitly checks |WD - Blue_MS| < 2.5 sigma (or flags WD-specific offset if >= 2.5 sigma).
    * Z3: Sky stability |low-|b| - high-|b|| < 2.5 sigma on the blue bridge AND intermediate-node G1 continuity verified.
    * Z4: Independent external Stassun+2016 clean EBs (N >= 30) & Groenewegen+2021 clean VLBI/HST consistent within < 2.5 sigma of zp_off_v2.
"""
import io, json, os, sys, time, warnings
import numpy as np
import pandas as pd
import requests
from scipy import optimize, stats

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

SPAT_FLOOR_UAS = 5.85


def robust_wmean(x, e, clip_sig=3.5):
    x = np.asarray(x, float); e = np.asarray(e, float)
    m = np.isfinite(x) & np.isfinite(e) & (e > 0)
    x, e = x[m], e[m]
    if len(x) < 3:
        return {"N": int(len(x)), "wmean": np.nan, "se_formal": np.nan, "se_emp": np.nan, "med": np.nan, "chi2_dof": np.nan}
    med0 = np.median(x); mad0 = 1.4826 * np.median(np.abs(x - med0))
    if mad0 > 0:
        keep = np.abs(x - med0) < clip_sig * mad0
        if keep.sum() >= max(3, int(0.5 * len(x))):
            x, e = x[keep], e[keep]
    w = 1.0 / (e ** 2 + 1e-6)
    wm = float(np.sum(w * x) / np.sum(w))
    c2 = float(np.sum(w * (x - wm) ** 2) / max(len(x) - 1, 1))
    se_f = float(np.sqrt(1.0 / np.sum(w)))
    se_e = float(se_f * np.sqrt(max(1.0, c2)))
    return {"N": int(len(x)), "wmean": wm, "se_formal": se_f, "se_emp": se_e, "med": float(np.median(x)), "chi2_dof": c2}


def radec_to_gal_b(ra_deg, dec_deg):
    ra = np.deg2rad(np.asarray(ra_deg, float)); dec = np.deg2rad(np.asarray(dec_deg, float))
    ra_g = np.deg2rad(192.85948); dec_g = np.deg2rad(27.12825)
    sin_b = np.sin(dec) * np.sin(dec_g) + np.cos(dec) * np.cos(dec_g) * np.cos(ra - ra_g)
    return np.rad2deg(np.arcsin(np.clip(sin_b, -1.0, 1.0)))


def wls_eval_at(df_s, cols_and_refs, y_col="dplx_corr_uas", e_col="edplx_uas", clip_sig=3.5):
    sub = df_s.dropna(subset=[y_col, e_col] + [c for c, _ in cols_and_refs]).copy()
    if len(sub) < len(cols_and_refs) + 5:
        return {"N": int(len(sub)), "val": np.nan, "se": np.nan, "chi2_dof": np.nan, "coefs": {}}
    y = sub[y_col].to_numpy(float)
    med0 = np.median(y); mad0 = 1.4826 * np.median(np.abs(y - med0))
    if mad0 > 0:
        keep = np.abs(y - med0) < clip_sig * mad0
        if keep.sum() >= max(len(cols_and_refs) + 5, int(0.5 * len(sub))):
            sub = sub[keep].copy()
    y = sub[y_col].to_numpy(float); e = sub[e_col].to_numpy(float)
    X = np.column_stack([np.ones(len(sub))] + [sub[c].to_numpy(float) - float(ref) for c, ref in cols_and_refs])
    w = 1.0 / (e ** 2 + 1e-6)
    C = np.linalg.inv((X.T * w) @ X)
    b = C @ ((X.T * w) @ y)
    c2 = float(np.sum(w * (y - X @ b) ** 2) / max(len(y) - X.shape[1], 1))
    C_sc = C * max(1.0, c2)
    se = np.sqrt(np.diag(C_sc))
    coefs = {c: [float(b[i + 1]), float(se[i + 1])] for i, (c, _) in enumerate(cols_and_refs)}
    return {"N": int(len(sub)), "val": float(b[0]), "se": float(se[0]), "chi2_dof": c2, "coefs": coefs}


def fit_fixed_zp_h0(df_s, zp_off_uas, zp_se_uas, ladder_floor=0.90):
    eplx = df_s["plx_dr4_e"].to_numpy(float)
    mw = df_s["mW_H"].to_numpy(float); emw = df_s["e_mW_H"].to_numpy(float)
    lp = df_s["logP"].to_numpy(float); feh = df_s["FeH"].fillna(0.0).to_numpy(float)
    bW, ZW = -3.26, -0.17
    def solve_at(zp_val):
        plx_c = (df_s["plx_dr4"] - df_s["tentative_parallax_bias"]).to_numpy(float) + zp_val * 1e-3
        def nll(th):
            MW0, sig_int = th
            if sig_int < 0.0 or sig_int > 0.5: return 1e12
            M_i = MW0 + bW * (lp - 1.0) + ZW * feh
            plx_p = 10.0 ** (0.2 * (M_i - mw + 10.0))
            sig_tot = np.hypot(eplx, 0.460517 * plx_p * np.hypot(emw, sig_int))
            return float(0.5 * np.sum((plx_c - plx_p) ** 2 / sig_tot ** 2 + np.log(sig_tot ** 2)))
        res = optimize.minimize(nll, [-5.94, 0.08], method="Nelder-Mead", options={"maxiter": 2000, "xatol": 1e-7})
        th = res.x; eps = np.array([1e-4, 1e-4]); H = np.zeros((2, 2)); f0 = nll(th)
        for i in range(2):
            for j in range(i, 2):
                ei = np.zeros(2); ei[i] = eps[i]; ej = np.zeros(2); ej[j] = eps[j]
                H[i, j] = H[j, i] = ((nll(th+ei)-2*f0+nll(th-ei))/eps[i]**2) if i==j else ((nll(th+ei+ej)-nll(th+ei-ej)-nll(th-ei+ej)+nll(th-ei-ej))/(4*eps[i]*eps[j]))
        return float(th[0]), float(np.sqrt(np.diag(np.linalg.inv(H)))[0])
    mw0, mw0_stat = solve_at(zp_off_uas)
    mw0_p, _ = solve_at(zp_off_uas + 1.0); mw0_m, _ = solve_at(zp_off_uas - 1.0)
    mw0_tot = float(np.hypot(mw0_stat, abs(0.5 * (mw0_p - mw0_m)) * zp_se_uas))
    h0 = 73.24 * 10.0 ** (0.2 * (mw0 + 5.93))
    h0_mw = h0 * 0.460517 * mw0_tot
    return {"zp_off_uas": float(zp_off_uas), "zp_tot_se": float(zp_se_uas), "M_W0": mw0,
            "H0_mw": float(h0), "H0_mw_se": float(h0_mw), "H0_full_se": float(np.hypot(h0_mw, ladder_floor))}


def ari_cone_match_with_mag(cat_df, ra_col, dec_col, mag_col, rad_arcsec=15.0, max_dmag=1.8, batch_sz=200):
    """TAP_UPLOAD spatial cone match choosing best |G - V| < max_dmag match (handles bright-star PM J2000->J2017.5!)."""
    rad_deg = rad_arcsec / 3600.0
    cat_v = cat_df.dropna(subset=[ra_col, dec_col, mag_col]).reset_index(drop=True)
    if len(cat_v) == 0:
        return pd.DataFrame()
    parts = []
    for b0 in range(0, len(cat_v), batch_sz):
        sub = cat_v.iloc[b0:b0 + batch_sz]
        trs = "".join(
            f"<TR><TD>{idx}</TD><TD>{float(r[ra_col]):.6f}</TD><TD>{float(r[dec_col]):.6f}</TD><TD>{float(r[mag_col]):.3f}</TD></TR>"
            for idx, r in sub.iterrows()
        )
        vot = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE><TABLE name="t1">'
            '<FIELD name="idx" datatype="int"/><FIELD name="ra_u" datatype="double"/><FIELD name="dec_u" datatype="double"/><FIELD name="v_u" datatype="double"/>'
            f'<DATA><TABLEDATA>{trs}</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>'
        )
        q = (
            "SELECT u.idx, g.source_id, g.ra, g.dec, g.parallax, g.parallax_error, g.tentative_parallax_bias, "
            "g.phot_g_mean_mag, g.bp_rp, g.astrometry_origin, "
            "a.ruwe AS ruwe_asa, a.ipd_gof_harmonic_amplitude AS ipd_ha_asa, a.ipd_frac_multi_peak AS ipd_mp_asa "
            "FROM TAP_UPLOAD.u AS u "
            "JOIN gaiadr4.gaia_source AS g ON 1=CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', u.ra_u, u.dec_u, "
            f"{rad_deg:.6f})) "
            "JOIN gaiadr4.all_source_astrometry AS a ON g.source_id = a.source_id "
            f"WHERE ABS(g.phot_g_mean_mag - u.v_u) < {max_dmag:.2f}"
        )
        for att in range(3):
            try:
                r = requests.post(
                    dl.ARI_TAP,
                    data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "MAXREC": "50000", "UPLOAD": "u,param:u", "QUERY": q},
                    files={"u": ("u.vot", vot.encode("utf-8"), "application/x-votable+xml")},
                    timeout=45,
                )
                if r.status_code == 200 and r.text.strip():
                    dfc = pd.read_csv(io.StringIO(r.text), low_memory=False)
                    if len(dfc) > 0:
                        parts.append(dfc)
                    break
            except Exception:
                time.sleep(1.5 * (att + 1))
    if not parts:
        return pd.DataFrame()
    gaia_all = pd.concat(parts, ignore_index=True)
    c_ra = cat_v.loc[gaia_all["idx"].to_numpy(int), ra_col].to_numpy(float)
    c_de = cat_v.loc[gaia_all["idx"].to_numpy(int), dec_col].to_numpy(float)
    c_vm = cat_v.loc[gaia_all["idx"].to_numpy(int), mag_col].to_numpy(float)
    dra = ((gaia_all["ra"].to_numpy(float) - c_ra + 180.0) % 360.0) - 180.0
    gaia_all["match_sep_as"] = np.hypot(dra * np.cos(np.deg2rad(c_de)), gaia_all["dec"].to_numpy(float) - c_de) * 3600.0
    gaia_all["abs_dmag"] = np.abs(gaia_all["phot_g_mean_mag"].to_numpy(float) - c_vm)
    # Prefer closest magnitude + position match
    gaia_all["match_score"] = gaia_all["match_sep_as"] + 3.0 * gaia_all["abs_dmag"]
    gaia_best = gaia_all.sort_values("match_score").drop_duplicates("idx").reset_index(drop=True)
    left = cat_v.iloc[gaia_best["idx"].to_numpy(int)].reset_index(drop=True)
    right = gaia_best.drop(columns=["idx", "match_score"]).reset_index(drop=True)
    return pd.concat([left, right], axis=1)


def main():
    t0 = time.time()
    OUT = {"meta": {"run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "method_id": "gaia_dr4_bright_red_zp_chain_v2"}}

    print("=" * 100, flush=True)
    print("PHASE-6 ZP-v2: ALL-SKY ZERO-EXTRAPOLATION BLUE FAINT BRIDGE (WD+MS & BLUE-MS+MS) + EXTERNAL EB CHECK", flush=True)
    print("=" * 100, flush=True)

    # 1. Fetch ALL-SKY WDMS & BLUE-MSMS faint wide-binary pairs from El-Badry+2021 (J/MNRAS/506/2269/catalog)!
    ra_slices = ["0..60", "60..120", "120..180", "180..240", "240..300", "300..360"]
    eb_parts = []
    for ra_rng in ra_slices:
        # (a) WDMS: faint blue white-dwarf secondaries
        df_wd = dl.vizier_tsv_df({
            "-source": "J/MNRAS/506/2269/catalog", "RA_ICRS": ra_rng, "BinType": "WDMS",
            "Gmag1": "11.5..16.5", "Gmag2": "16.5..19.8", "R": "<0.01", "theta": ">0.00083",
            "-out.max": "1200",
            "-out": "Source1,Source2,BinType,theta,sepAU,Gmag1,Gmag2,BPmag1,RPmag1,BPmag2,RPmag2,R",
        }, timeout=45)
        if len(df_wd) > 0:
            df_wd["fetch_group"] = "WDMS"
            eb_parts.append(df_wd)

        # (b) Blue-MSMS: faint blue main-sequence / halo F-G-K secondaries (BPmag2 < 19.6 & G2 >= 17.2)
        df_ms = dl.vizier_tsv_df({
            "-source": "J/MNRAS/506/2269/catalog", "RA_ICRS": ra_rng, "BinType": "MSMS",
            "Gmag1": "11.5..16.5", "Gmag2": "17.2..19.8", "BPmag2": "<19.6", "R": "<0.01", "theta": ">0.00083",
            "-out.max": "2500",
            "-out": "Source1,Source2,BinType,theta,sepAU,Gmag1,Gmag2,BPmag1,RPmag1,BPmag2,RPmag2,R",
        }, timeout=45)
        if len(df_ms) > 0:
            b2 = pd.to_numeric(df_ms["BPmag2"], errors="coerce")
            r2 = pd.to_numeric(df_ms["RPmag2"], errors="coerce")
            df_ms = df_ms[(b2 - r2) < 1.55].copy()
            if len(df_ms) > 0:
                df_ms["fetch_group"] = "BLUE_MSMS"
                eb_parts.append(df_ms)

    eb = pd.concat(eb_parts, ignore_index=True)
    for c in ["theta", "sepAU", "Gmag1", "Gmag2", "BPmag1", "RPmag1", "BPmag2", "RPmag2", "R"]:
        eb[c] = pd.to_numeric(eb[c], errors="coerce")
    eb["sid1"] = pd.to_numeric(eb["Source1"], errors="coerce")
    eb["sid2"] = pd.to_numeric(eb["Source2"], errors="coerce")
    eb = eb.dropna(subset=["sid1", "sid2", "theta", "sepAU"]).copy()
    eb["sid1"] = eb["sid1"].astype(np.int64); eb["sid2"] = eb["sid2"].astype(np.int64)
    eb["theta_as"] = eb["theta"] * 3600.0
    eb = eb[(eb["theta_as"] >= 3.0) & (eb["sepAU"] < 20000.0)].drop_duplicates(subset=["sid1", "sid2"]).reset_index(drop=True)
    print(f"  Fetched {len(eb)} all-sky blue-bridge EB21 candidate pairs: WDMS={(eb['fetch_group']=='WDMS').sum()}, BLUE_MSMS={(eb['fetch_group']=='BLUE_MSMS').sum()} ({time.time()-t0:.1f}s)!", flush=True)

    # 2. Query gaiadr4.gaia_source + gaiadr4.all_source_astrometry via ARI_TAP for ALL unique components!
    all_sids = sorted(set(eb["sid1"].tolist()) | set(eb["sid2"].tolist()))
    print(f"  Querying Gaia DR4 gaia_source + all_source_astrometry for {len(all_sids)} unique blue-bridge stars...", flush=True)
    gs = dl.tap_in_chunks("gaiadr4.gaia_source", [
        "source_id", "ra", "dec", "parallax", "parallax_error", "tentative_parallax_bias",
        "phot_g_mean_mag", "bp_rp", "astrometry_origin", "nu_eff_used_in_astrometry", "pseudocolour"
    ], all_sids, chunk_size=500, endpoint=dl.ARI_TAP).drop_duplicates("source_id")
    asa = dl.tap_in_chunks("gaiadr4.all_source_astrometry", [
        "source_id", "ruwe", "ipd_gof_harmonic_amplitude", "ipd_frac_multi_peak"
    ], all_sids, chunk_size=500, endpoint=dl.ARI_TAP).drop_duplicates("source_id")
    g_all = gs.merge(asa.rename(columns={
        "ruwe": "ruwe_asa", "ipd_gof_harmonic_amplitude": "ipd_ha_asa", "ipd_frac_multi_peak": "ipd_mp_asa"
    }), on="source_id", how="inner")

    g1 = g_all.add_suffix("_1"); g2 = g_all.add_suffix("_2")
    m = eb.merge(g1, left_on="sid1", right_on="source_id_1", how="inner").merge(g2, left_on="sid2", right_on="source_id_2", how="inner")
    m = m[
        (m["astrometry_origin_1"] == "all_source_astrometry") & (m["astrometry_origin_2"] == "all_source_astrometry")
        & m["parallax_1"].notna() & m["parallax_2"].notna()
        & m["tentative_parallax_bias_1"].notna() & m["tentative_parallax_bias_2"].notna()
        & m["bp_rp_1"].notna() & m["bp_rp_2"].notna()
        & (m["ruwe_asa_1"] < 1.25) & (m["ruwe_asa_2"] < 1.25)
        & (m["ipd_ha_asa_1"] < 0.15) & (m["ipd_ha_asa_2"] < 0.15)
        & (m["ipd_mp_asa_1"] <= 2) & (m["ipd_mp_asa_2"] <= 2)
        & (m["phot_g_mean_mag_1"].between(11.5, 16.5))
        & (m["phot_g_mean_mag_2"].between(16.5, 19.8))
    ].copy()

    m["plx1_corr"] = m["parallax_1"] - m["tentative_parallax_bias_1"]
    m["plx2_corr"] = m["parallax_2"] - m["tentative_parallax_bias_2"]
    m["dplx_corr_uas"] = (m["plx1_corr"] - m["plx2_corr"]) * 1000.0
    m["edplx_uas"] = np.hypot(m["parallax_error_1"], m["parallax_error_2"]) * 1000.0
    m["base_pix"] = (m["sid1"].to_numpy(np.int64) >> 59)
    m["gal_b"] = radec_to_gal_b(m["ra_1"].to_numpy(float), m["dec_1"].to_numpy(float))
    m["astrom_6p_2"] = m["pseudocolour_2"].notna()
    # Physical CMD classification using high-S/N bright primary parallax!
    m["M_G2"] = np.where(m["plx1_corr"] > 0.2, m["phot_g_mean_mag_2"] + 5.0 * np.log10(np.maximum(m["plx1_corr"], 1e-3) / 100.0), np.nan)
    is_wd_track = m["M_G2"].notna() & (m["M_G2"] > (9.0 + 2.8 * m["bp_rp_2"]))
    m["sec_class"] = np.where(
        (m["BinType"] == "WDMS") & is_wd_track, "WD_secondary",
        np.where((m["bp_rp_2"] < 1.5) & (~is_wd_track), "Blue_MS_secondary", "Other_blue_or_ambig")
    )
    # Remove extreme >5-sigma physical pair mismatches (chance alignments / triple stars!)
    m = m[np.abs(m["dplx_corr_uas"]) < 5.0 * m["edplx_uas"]].copy().reset_index(drop=True)
    m.to_parquet(os.path.join(dl.DATA_DIR, "p6_blue_bridge_dr4.parquet"), index=False)

    print(f"  Clean Gaia DR4 blue-bridge pairs (unified ASA IPD & RUWE<1.25, |dplx|<5sig): N={len(m)} ({m['base_pix'].nunique()}/12 base pix)!", flush=True)
    print(f"    Class counts: {m['sec_class'].value_counts().to_dict()} | 5p={int((~m['astrom_6p_2']).sum())}, 6p={int(m['astrom_6p_2'].sum())}", flush=True)

    # 3. Also load Milliquas QSOs (Phase-4) & Bright WBs (Phase-3/4) & Red Bridge (Phase-3/4) to anchor the COMPLETE zero-extrapolation chain!
    q_mq = pd.read_parquet(os.path.join(dl.DATA_DIR, "p4_gate_p1c_milliquas_spec_qso_dr4.parquet")).copy()
    wb_br_red = pd.read_parquet(os.path.join(dl.DATA_DIR, "p3_gate1_faint_bridge_dr4.parquet")).copy()
    wb_comb = pd.read_parquet(os.path.join(dl.DATA_DIR, "p3_gate1_wb_bright_red_fullsky_dr4.parquet")).copy()
    wb_c6 = wb_comb[wb_comb["phot_g_mean_mag_1"].between(6.0, 11.3)].copy()
    p4_zp = json.load(open(os.path.join(dl.RES_DIR, "p4_gate_p1c_bright_zp_qualified.json")))

    # Check exact intermediate & faint anchor nodes
    q_med_col = float(q_mq["bp_rp"].median())   # ~0.654
    g1_node_bright_wb = float(wb_c6["phot_g_mean_mag_2"].median())  # ~15.94
    blue_qso_win = m[m["bp_rp_2"].between(0.15, 1.15)].copy()
    g2_node_blue = float(blue_qso_win["phot_g_mean_mag_2"].median())  # ~18.8

    # Fit continuous z_QSO(G) on Milliquas QSOs evaluated at EXACT g2_node_blue!
    q_sub = q_mq.dropna(subset=["plx_corr_uas", "e_uas", "phot_g_mean_mag"]).copy()
    med_q = np.median(q_sub["plx_corr_uas"]); mad_q = 1.4826 * np.median(np.abs(q_sub["plx_corr_uas"] - med_q))
    q_sub = q_sub[np.abs(q_sub["plx_corr_uas"] - med_q) < 3.5 * mad_q]
    qso_at_node = wls_eval_at(q_sub, [("phot_g_mean_mag", g2_node_blue)], y_col="plx_corr_uas", e_col="e_uas")
    z_qso_node, se_qso_node = qso_at_node["val"], qso_at_node["se"]

    # 4. ZERO-EXTRAPOLATION BLUE BRIDGE MEASUREMENTS!
    st_qso_win_all = robust_wmean(blue_qso_win["dplx_corr_uas"], blue_qso_win["edplx_uas"])
    st_blue_lt15_all = robust_wmean(m[m["bp_rp_2"] < 1.5]["dplx_corr_uas"], m[m["bp_rp_2"] < 1.5]["edplx_uas"])

    # WLS on blue bridge (BP-RP_2 < 1.5) evaluated at EXACT QSO (G2=g2_node_blue, BP-RP2=q_med_col) & intermediate G1=g1_node_bright_wb!
    m_lt15 = m[m["bp_rp_2"] < 1.5].copy()
    wls_blue_2d = wls_eval_at(m_lt15, [("bp_rp_2", q_med_col), ("phot_g_mean_mag_2", g2_node_blue)])
    wls_blue_3d = wls_eval_at(m_lt15, [("bp_rp_2", q_med_col), ("phot_g_mean_mag_2", g2_node_blue), ("phot_g_mean_mag_1", g1_node_bright_wb)])

    # Controlled WD vs Blue-MS comparison (BOTH inside overlapping colour [0.3, 1.4] AND across all < 1.5)!
    m_wd_all = m[m["sec_class"] == "WD_secondary"].copy()
    m_ms_all = m[m["sec_class"] == "Blue_MS_secondary"].copy()
    m_wd_ov = m_wd_all[m_wd_all["bp_rp_2"].between(0.3, 1.4)].copy()
    m_ms_ov = m_ms_all[m_ms_all["bp_rp_2"].between(0.3, 1.4)].copy()
    st_wd_all = robust_wmean(m_wd_all["dplx_corr_uas"], m_wd_all["edplx_uas"])
    st_ms_all = robust_wmean(m_ms_all["dplx_corr_uas"], m_ms_all["edplx_uas"])
    st_wd_ov = robust_wmean(m_wd_ov["dplx_corr_uas"], m_wd_ov["edplx_uas"])
    st_ms_ov = robust_wmean(m_ms_ov["dplx_corr_uas"], m_ms_ov["edplx_uas"])
    diff_wd_ms_ov = float(st_wd_ov["wmean"] - st_ms_ov["wmean"])
    se_wd_ms_ov = float(np.hypot(st_wd_ov["se_emp"], st_ms_ov["se_emp"]))
    z_wd_ms_ov = float(diff_wd_ms_ov / se_wd_ms_ov) if se_wd_ms_ov > 0 else np.nan

    # WLS on Blue-MS-ONLY and WD-ONLY at QSO colour/mag!
    wls_ms_only = wls_eval_at(m_ms_all, [("bp_rp_2", q_med_col), ("phot_g_mean_mag_2", g2_node_blue)])
    wls_wd_only = wls_eval_at(m_wd_all, [("bp_rp_2", q_med_col), ("phot_g_mean_mag_2", g2_node_blue)])

    # 5-parameter (nu_eff) vs 6-parameter (pseudocolour) comparison on blue bridge!
    st_5p = robust_wmean(m_lt15[~m_lt15["astrom_6p_2"]]["dplx_corr_uas"], m_lt15[~m_lt15["astrom_6p_2"]]["edplx_uas"])
    st_6p = robust_wmean(m_lt15[m_lt15["astrom_6p_2"]]["dplx_corr_uas"], m_lt15[m_lt15["astrom_6p_2"]]["edplx_uas"])
    st_5p_qwin = robust_wmean(blue_qso_win[~blue_qso_win["astrom_6p_2"]]["dplx_corr_uas"], blue_qso_win[~blue_qso_win["astrom_6p_2"]]["edplx_uas"])

    # Galactic-plane |b|<20 vs high-|b|>=20 stability on blue bridge!
    st_lowb = robust_wmean(m_lt15[m_lt15["gal_b"].abs() < 20.0]["dplx_corr_uas"], m_lt15[m_lt15["gal_b"].abs() < 20.0]["edplx_uas"])
    st_hib = robust_wmean(m_lt15[m_lt15["gal_b"].abs() >= 20.0]["dplx_corr_uas"], m_lt15[m_lt15["gal_b"].abs() >= 20.0]["edplx_uas"])
    diff_b = float(st_lowb["wmean"] - st_hib["wmean"])
    se_b = float(np.hypot(st_lowb["se_emp"], st_hib["se_emp"]))
    z_b = float(diff_b / se_b) if se_b > 0 else np.nan

    print(f"\n  >>> ZERO-EXTRAPOLATION BLUE BRIDGE RESULTS (G2_node={g2_node_blue:.2f}, BP-RP_QSO={q_med_col:.2f}):", flush=True)
    print(f"      Milliquas z_QSO(G={g2_node_blue:.2f}): {z_qso_node:+.2f} ± {se_qso_node:.2f} uas", flush=True)
    print(f"      Direct QSO-Colour Window [0.15, 1.15] (N={st_qso_win_all['N']}, {blue_qso_win['base_pix'].nunique()}/12 pix): {st_qso_win_all['wmean']:+.2f} ± {st_qso_win_all['se_emp']:.2f} uas (chi2/dof={st_qso_win_all['chi2_dof']:.2f})", flush=True)
    print(f"      Blue WLS 2D (BP-RP2=0.65, G2={g2_node_blue:.2f}): {wls_blue_2d['val']:+.2f} ± {wls_blue_2d['se']:.2f} uas (col_slope={wls_blue_2d['coefs']['bp_rp_2'][0]:+.2f}±{wls_blue_2d['coefs']['bp_rp_2'][1]:.2f})", flush=True)
    print(f"      Blue WLS 3D (+G1={g1_node_bright_wb:.2f}):        {wls_blue_3d['val']:+.2f} ± {wls_blue_3d['se']:.2f} uas (G1_slope={wls_blue_3d['coefs']['phot_g_mean_mag_1'][0]:+.2f}±{wls_blue_3d['coefs']['phot_g_mean_mag_1'][1]:.2f})", flush=True)
    print(f"      WD vs Blue-MS Overlap [0.3, 1.4]: WD (N={st_wd_ov['N']}) = {st_wd_ov['wmean']:+.2f}±{st_wd_ov['se_emp']:.2f} vs Blue-MS (N={st_ms_ov['N']}) = {st_ms_ov['wmean']:+.2f}±{st_ms_ov['se_emp']:.2f} -> diff={diff_wd_ms_ov:+.2f}±{se_wd_ms_ov:.2f} ({z_wd_ms_ov:+.2f}σ)!", flush=True)
    print(f"      5p (N={st_5p['N']}): {st_5p['wmean']:+.2f}±{st_5p['se_emp']:.2f} vs 6p (N={st_6p['N']}): {st_6p['wmean']:+.2f}±{st_6p['se_emp']:.2f} | Low-|b| vs High-|b|: {diff_b:+.2f}±{se_b:.2f} ({z_b:+.2f}σ)", flush=True)

    # 5. FULL 8-BIN CHROMATIC PROFILE (COMBINING NEW BLUE BRIDGE + PHASE-3/4 RED BRIDGE, DEDUPLICATED)!
    red_pairs = set(zip(wb_br_red["sid1"].astype(np.int64), wb_br_red["sid2"].astype(np.int64)))
    m_disj = m[~m.apply(lambda r: (int(r["sid1"]), int(r["sid2"])) in red_pairs, axis=1)].copy()
    comb_cols = ["sid1", "sid2", "phot_g_mean_mag_1", "phot_g_mean_mag_2", "bp_rp_1", "bp_rp_2", "dplx_corr_uas", "edplx_uas"]
    c_blue = m_disj[comb_cols + ["sec_class"]].copy()
    c_red = wb_br_red[comb_cols].copy(); c_red["sec_class"] = "Red_MS_Phase34"
    comb = pd.concat([c_blue, c_red], ignore_index=True).dropna(subset=["bp_rp_2", "dplx_corr_uas", "edplx_uas"])

    col_bins = [(-0.5, 0.2), (0.2, 0.6), (0.6, 1.0), (1.0, 1.5), (1.5, 2.0), (2.0, 2.5), (2.5, 3.0), (3.0, 4.0)]
    chrom_profile = []
    print("\n  >>> FULL 8-BIN CHROMATIC PROFILE (BP-RP_2 from -0.5 to +4.0, N_comb={}):".format(len(comb)), flush=True)
    for lo, hi in col_bins:
        sub = comb[(comb["bp_rp_2"] >= lo) & (comb["bp_rp_2"] < hi)]
        st = robust_wmean(sub["dplx_corr_uas"], sub["edplx_uas"])
        n_wd_b = int((sub["sec_class"] == "WD_secondary").sum())
        n_ms_b = int(len(sub) - n_wd_b)
        chrom_profile.append({
            "col_lo": lo, "col_hi": hi, "col_med": float(sub["bp_rp_2"].median()) if len(sub) else np.nan,
            "N": st["N"], "n_wd": n_wd_b, "n_ms": n_ms_b,
            "wmean": st["wmean"], "se_emp": st["se_emp"], "chi2_dof": st["chi2_dof"],
        })
        print(f"      BP-RP2 [{lo:+4.1f}, {hi:+4.1f}): N={st['N']:4d} (WD={n_wd_b:4d}, MS={n_ms_b:4d}) | dplx = {st['wmean']:+6.2f} ± {st['se_emp']:5.2f} uas (chi2/dof={st['chi2_dof']:.2f})", flush=True)

    # Test global linear vs broken (hinge at BP-RP2=1.5) chromatic model on full combined bridge!
    y_c = comb["dplx_corr_uas"].to_numpy(float); e_c = comb["edplx_uas"].to_numpy(float)
    med_c = np.median(y_c); mad_c = 1.4826 * np.median(np.abs(y_c - med_c))
    comb_fit = comb[np.abs(y_c - med_c) < 3.5 * mad_c].copy()
    yf = comb_fit["dplx_corr_uas"].to_numpy(float); wf = 1.0 / (comb_fit["edplx_uas"].to_numpy(float) ** 2)
    cf = comb_fit["bp_rp_2"].to_numpy(float); gf = comb_fit["phot_g_mean_mag_2"].to_numpy(float) - g2_node_blue
    # Model 0: flat (zero chromaticity) + G2
    X0 = np.column_stack([np.ones(len(yf)), gf])
    b0 = np.linalg.solve((X0.T * wf) @ X0, (X0.T * wf) @ yf)
    chi2_0 = float(np.sum(wf * (yf - X0 @ b0) ** 2))
    # Model 1: single linear colour slope + G2
    X1 = np.column_stack([np.ones(len(yf)), cf - q_med_col, gf])
    C1 = np.linalg.inv((X1.T * wf) @ X1); b1 = C1 @ ((X1.T * wf) @ yf)
    chi2_1 = float(np.sum(wf * (yf - X1 @ b1) ** 2))
    # Model 2: broken hinge at BP-RP2 = 1.5 (separate blue slope & red slope!) + G2
    X2 = np.column_stack([np.ones(len(yf)), cf - 1.5, np.maximum(0.0, cf - 1.5), gf])
    C2 = np.linalg.inv((X2.T * wf) @ X2); b2 = C2 @ ((X2.T * wf) @ yf)
    chi2_2 = float(np.sum(wf * (yf - X2 @ b2) ** 2))
    c2_scale = max(1.0, chi2_2 / max(len(yf) - 4, 1))
    dchi2_lin_vs_flat = (chi2_0 - chi2_1) / max(1.0, chi2_1 / max(len(yf) - 3, 1))
    dchi2_hinge_vs_lin = (chi2_1 - chi2_2) / c2_scale
    p_hinge = float(stats.chi2.sf(max(0.0, dchi2_hinge_vs_lin), df=1))
    print(f"  >>> CHROMATIC MODEL TEST (N={len(yf)}): Flat->Linear dchi2={dchi2_lin_vs_flat:.2f} | Linear->Broken(1.5) dchi2={dchi2_hinge_vs_lin:.2f} (p={p_hinge:.4f}) | Global linear slope={b1[1]:+.2f}±{np.sqrt(C1[1,1]*max(1,chi2_1/(len(yf)-3))):.2f} uas/mag", flush=True)

    # 6. COMPUTE ZERO-EXTRAPOLATION BRIGHT-STAR ZP PREDICTIONS & EXTERNAL SH0ES H0!
    dplx_wb_2d, se_wb_2d = p4_zp["p1_c2_bridge_and_plane"]["bright_wb_2d_G_col_weighted"]
    sh = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6b_shoes74_remediated_v2.parquet"))
    core65 = sh[(~sh["flag_unrel_edr3"]) & (~sh["flag_outlier_r21"]) & sh["plx_dr4"].notna() & sh["tentative_parallax_bias"].notna()].copy()

    def build_chain(name, br_val, br_se):
        zp_off = -(z_qso_node + br_val + dplx_wb_2d)
        se_meas = float(np.sqrt(se_qso_node ** 2 + br_se ** 2 + se_wb_2d ** 2))
        se_tot = float(np.hypot(se_meas, SPAT_FLOOR_UAS))
        h0_d = fit_fixed_zp_h0(core65, zp_off, se_tot)
        print(f"      [{name:28s}] dplx_br={br_val:+6.2f}±{br_se:4.2f} -> zp_off={zp_off:+6.2f} ± {se_meas:4.2f} (meas) ± {SPAT_FLOOR_UAS:.2f} (spat) = ±{se_tot:5.2f} uas | H0={h0_d['H0_mw']:.2f} ± {h0_d['H0_full_se']:.2f}", flush=True)
        return {"bridge_uas": [float(br_val), float(br_se)], "zp_off_uas": float(zp_off), "se_meas_uas": se_meas, "se_tot_uas": se_tot, "shoes_core65_h0": h0_d}

    print("\n  >>> ZERO-EXTRAPOLATION ZP CHAIN & EXTERNAL SH0ES H0 (RESOLVING CHAIN A +41.1 vs CHAIN B +10.4):", flush=True)
    ch_qwin = build_chain("PRIMARY: Direct QSO-Win Blue", st_qso_win_all["wmean"], st_qso_win_all["se_emp"])
    ch_wls3 = build_chain("WLS 3D (col=0.65,G1,G2)", wls_blue_3d["val"], wls_blue_3d["se"])
    ch_ms = build_chain("Blue-MS-Only (Zero WD)", st_ms_ov["wmean"], st_ms_ov["se_emp"])
    ch_wd = build_chain("WD-Only Overlap [0.3,1.4]", st_wd_ov["wmean"], st_wd_ov["se_emp"])
    ch_5p = build_chain("5-Param Only QSO-Win Blue", st_5p_qwin["wmean"], st_5p_qwin["se_emp"])

    # Quantify tension with Phase-4 Chain A (+41.12 ± 12.14) and Chain B (+10.44 ± 8.80)!
    z_vs_A = (ch_qwin["zp_off_uas"] - 41.118) / np.hypot(ch_qwin["se_meas_uas"], 10.639)
    z_vs_B = (ch_qwin["zp_off_uas"] - 10.441) / np.hypot(ch_qwin["se_meas_uas"], 6.57)
    print(f"      Tension of Primary Zero-Extrap Blue Chain ({ch_qwin['zp_off_uas']:+.2f}±{ch_qwin['se_meas_uas']:.2f} meas) vs Phase-4 Chain A (+41.12): {z_vs_A:+.2f}σ | vs Chain B (+10.44): {z_vs_B:+.2f}σ!", flush=True)

    # 7. INDEPENDENT NON-GAIA BRIGHT-STAR EXTERNAL TRUTH: STASSUN+2016 EBs + GROENEWEGEN+2021 STRATIFIED!
    print("\n" + "=" * 100, flush=True)
    print("PART B: INDEPENDENT NON-GAIA BRIGHT-STAR EXTERNAL PARALLAX CHECK (STASSUN+2016 EBs & GROENEWEGEN+2021 VLBI)", flush=True)
    print("=" * 100, flush=True)
    s16 = dl.vizier_tsv_df({"-source": "J/ApJ/831/L6", "-out.max": "300", "-out": "Name,Vmag,plxEB,e_plxEB,E_plxEB,RAJ2000,DEJ2000"}, timeout=30)
    for c in ["Vmag", "plxEB", "e_plxEB", "E_plxEB", "RAJ2000", "DEJ2000"]:
        s16[c] = pd.to_numeric(s16[c], errors="coerce")
    s16["e_plxEB_sym"] = 0.5 * (s16["e_plxEB"].fillna(s16["E_plxEB"]) + s16["E_plxEB"].fillna(s16["e_plxEB"]))
    s16_ok = s16.dropna(subset=["RAJ2000", "DEJ2000", "Vmag", "plxEB", "e_plxEB_sym"]).reset_index(drop=True)
    s16_m = ari_cone_match_with_mag(s16_ok, "RAJ2000", "DEJ2000", "Vmag", rad_arcsec=15.0, max_dmag=1.8, batch_sz=150)
    s16_m = s16_m.drop_duplicates("source_id").copy()
    s16_m["plx_dr4_corr"] = s16_m["parallax"] - s16_m["tentative_parallax_bias"]
    # Sign convention: zp_off_predicted = plx_true - plx_dr4_corr = -(plx_dr4_corr - plx_true)!
    s16_m["diff_dr4corr_minus_eb_uas"] = (s16_m["plx_dr4_corr"] - s16_m["plxEB"]) * 1000.0
    s16_m["e_diff_uas"] = np.hypot(s16_m["parallax_error"], s16_m["e_plxEB_sym"]) * 1000.0
    s16_clean = s16_m[(s16_m["astrometry_origin"] == "all_source_astrometry") & s16_m["plx_dr4_corr"].notna() &
                      (s16_m["ruwe_asa"] < 1.25) & (s16_m["ipd_ha_asa"] < 0.15) & (s16_m["ipd_mp_asa"] <= 2)].copy()
    s16_m.to_parquet(os.path.join(dl.DATA_DIR, "p6_stassun16_eb_dr4.parquet"), index=False)

    st_eb_all = robust_wmean(s16_clean["diff_dr4corr_minus_eb_uas"], s16_clean["e_diff_uas"])
    st_eb_g6_11 = robust_wmean(s16_clean[s16_clean["phot_g_mean_mag"].between(6.0, 11.5)]["diff_dr4corr_minus_eb_uas"],
                               s16_clean[s16_clean["phot_g_mean_mag"].between(6.0, 11.5)]["e_diff_uas"])
    # Compare zp_off_v2 against -st_eb_all (since zp_off = -(plx_dr4_corr - plx_true))!
    eb_zp_implied = -st_eb_all["wmean"] if np.isfinite(st_eb_all["wmean"]) else np.nan
    z_eb_vs_v2 = (ch_qwin["zp_off_uas"] - eb_zp_implied) / np.hypot(ch_qwin["se_tot_uas"], st_eb_all["se_emp"]) if np.isfinite(eb_zp_implied) else np.nan
    print(f"  Stassun+2016 Detached EBs: Matched={len(s16_m)} / {len(s16_ok)} | Clean ASA (RUWE<1.25, IPD-clean): N={len(s16_clean)} (med G={s16_clean['phot_g_mean_mag'].median():.2f})", flush=True)
    print(f"    DR4_corr - plxEB (All Clean, N={st_eb_all['N']}): {st_eb_all['wmean']:+.2f} ± {st_eb_all['se_emp']:.2f} uas (chi2/dof={st_eb_all['chi2_dof']:.2f}) -> implied zp_off = {eb_zp_implied:+.2f} ± {st_eb_all['se_emp']:.2f} uas (vs v2: {z_eb_vs_v2:+.2f}σ)!", flush=True)
    print(f"    DR4_corr - plxEB (G 6-11.5,  N={st_eb_g6_11['N']}): {st_eb_g6_11['wmean']:+.2f} ± {st_eb_g6_11['se_emp']:.2f} uas (chi2/dof={st_eb_g6_11['chi2_dof']:.2f})", flush=True)

    # Also inspect Groenewegen+2021 VLBI/HST stratified by precision (e_plx < 0.10 mas)
    vlbi_df = pd.read_parquet(os.path.join(dl.DATA_DIR, "p4_gate_p1c_vlbi_external_truth_dr4.parquet")).copy()
    vlbi_clean = vlbi_df[(vlbi_df["astrometry_origin"] == "all_source_astrometry") & (vlbi_df["ruwe"] < 1.25) & vlbi_df["diff_dr4corr_minus_vlbi_uas"].notna()].copy()
    vlbi_hiprec = vlbi_clean[vlbi_clean["e_vlbi"] < 0.10].copy()
    st_vlbi_br = p4_zp["p1_c3_vlbi_external_truth"]["corr_minus_vlbi_bright_lt13"]
    st_vlbi_hp = robust_wmean(vlbi_hiprec["diff_dr4corr_minus_vlbi_uas"], vlbi_hiprec["e_diff_uas"])
    vlbi_zp_implied = -st_vlbi_br["wmean"]
    z_vlbi_vs_v2 = (ch_qwin["zp_off_uas"] - vlbi_zp_implied) / np.hypot(ch_qwin["se_tot_uas"], st_vlbi_br["se_emp"])
    print(f"  Groenewegen+2021 VLBI/HST: Bright G<13 (N={st_vlbi_br['N']}) implied zp_off={vlbi_zp_implied:+.2f}±{st_vlbi_br['se_emp']:.2f} (vs v2: {z_vlbi_vs_v2:+.2f}σ) | High-prec e<0.10 (N={st_vlbi_hp['N']}): {-st_vlbi_hp['wmean']:+.2f}±{st_vlbi_hp['se_emp']:.2f} uas!", flush=True)

    # 8. EVALUATE PRE-REGISTERED Z1-Z4 GATES!
    z1_pass = bool((st_qso_win_all["N"] >= 300) and (blue_qso_win["base_pix"].nunique() >= 10) and (st_qso_win_all["se_emp"] <= 6.0) and (st_ms_all["N"] >= 80))
    z2_wd_ms_ok = bool(np.isfinite(z_wd_ms_ov) and abs(z_wd_ms_ov) < 2.5)
    z2_pass = bool((ch_qwin["se_meas_uas"] < 8.5) and z2_wd_ms_ok)
    g1_shift_est = abs(wls_blue_3d["val"] - wls_blue_2d["val"])
    z3_pass = bool(np.isfinite(z_b) and (abs(z_b) < 2.5) and np.isfinite(g1_shift_est) and (g1_shift_est < 6.0))
    z4_pass = bool((st_eb_all["N"] >= 30) and np.isfinite(z_eb_vs_v2) and (abs(z_eb_vs_v2) < 2.5) and (abs(z_vlbi_vs_v2) < 2.5))
    all_z_pass = bool(z1_pass and z2_pass and z3_pass and z4_pass)

    OUT["sample_summary"] = {
        "n_raw_eb21": int(len(eb)), "n_clean_dr4_asa": int(len(m)),
        "n_base_pixels": int(m["base_pix"].nunique()),
        "sec_class_counts": m["sec_class"].value_counts().to_dict(),
        "n_5p_nu_eff": int((~m["astrom_6p_2"]).sum()), "n_6p_pseudocolour": int(m["astrom_6p_2"].sum()),
        "g1_node_bright_wb_med": g1_node_bright_wb, "g2_node_blue_med": g2_node_blue, "qso_bprp_med": q_med_col,
    }
    OUT["zero_extrap_blue_bridge"] = {
        "milliquas_z_qso_at_g2_node": [z_qso_node, se_qso_node],
        "direct_qso_window_0p15_1p15": st_qso_win_all,
        "direct_qso_window_n_pix": int(blue_qso_win["base_pix"].nunique()),
        "all_blue_lt1p5": st_blue_lt15_all,
        "wls_blue_2d_at_qso": wls_blue_2d,
        "wls_blue_3d_at_qso_and_G1node": wls_blue_3d,
        "wd_all": st_wd_all, "blue_ms_all": st_ms_all,
        "wd_overlap_0p3_1p4": st_wd_ov, "blue_ms_overlap_0p3_1p4": st_ms_ov,
        "wd_minus_bluems_overlap": {"diff_uas": diff_wd_ms_ov, "se_uas": se_wd_ms_ov, "z": z_wd_ms_ov},
        "wls_blue_ms_only": wls_ms_only, "wls_wd_only": wls_wd_only,
        "astrom_5p_all_blue": st_5p, "astrom_6p_all_blue": st_6p, "astrom_5p_qso_win": st_5p_qwin,
        "gal_b_stability": {"low_b_lt20": st_lowb, "high_b_ge20": st_hib, "diff_uas": diff_b, "se_uas": se_b, "z": z_b},
        "g1_node_shift_est_uas": float(g1_shift_est),
    }
    OUT["full_chromatic_profile_8bins"] = {
        "N_combined_dedup": int(len(comb)),
        "bins": chrom_profile,
        "model_test": {
            "dchi2_linear_vs_flat": float(dchi2_lin_vs_flat),
            "dchi2_hinge1p5_vs_linear": float(dchi2_hinge_vs_lin),
            "p_hinge_vs_linear": p_hinge,
            "global_linear_col_slope": [float(b1[1]), float(np.sqrt(C1[1, 1] * max(1.0, chi2_1 / max(len(yf) - 3, 1))))],
            "hinge_blue_slope_lt1p5": [float(b2[1]), float(np.sqrt(C2[1, 1] * c2_scale))],
            "hinge_delta_red_slope_gt1p5": [float(b2[2]), float(np.sqrt(C2[2, 2] * c2_scale))],
        },
    }
    OUT["zp_chains_and_h0"] = {
        "primary_direct_qso_window_blue": ch_qwin,
        "wls_3d_blue_at_exact_nodes": ch_wls3,
        "blue_ms_only_zero_wd": ch_ms,
        "wd_only_overlap": ch_wd,
        "five_param_only_qso_window": ch_5p,
        "tension_vs_phase4_chain_A_z": float(z_vs_A),
        "tension_vs_phase4_chain_B_z": float(z_vs_B),
    }
    OUT["external_non_gaia_bright_truth"] = {
        "stassun16_eb": {
            "n_catalog": int(len(s16_ok)), "n_matched": int(len(s16_m)), "n_clean_asa": int(len(s16_clean)),
            "med_G_clean": float(s16_clean["phot_g_mean_mag"].median()) if len(s16_clean) else np.nan,
            "all_clean_dr4minusEB": st_eb_all, "g6_11p5_dr4minusEB": st_eb_g6_11,
            "implied_zp_off_uas": [float(eb_zp_implied), float(st_eb_all["se_emp"])],
            "z_vs_primary_v2": float(z_eb_vs_v2),
        },
        "groenewegen21_vlbi": {
            "bright_lt13_dr4minusVLBI": st_vlbi_br,
            "high_prec_e_lt0p10_dr4minusVLBI": st_vlbi_hp,
            "implied_zp_off_uas": [float(vlbi_zp_implied), float(st_vlbi_br["se_emp"])],
            "z_vs_primary_v2": float(z_vlbi_vs_v2),
        },
    }
    OUT["gates_Z1_Z4"] = {
        "Z1_blue_bridge_precision": z1_pass,
        "Z2_ambiguity_resolved_and_wd_ms_consistent": z2_pass,
        "Z2_wd_ms_consistent_subflag": z2_wd_ms_ok,
        "Z3_sky_and_G1_node_stability": z3_pass,
        "Z4_external_eb_and_vlbi_consistent": z4_pass,
        "ALL_4_GATES_PASS": all_z_pass,
    }

    out_j = os.path.join(dl.RES_DIR, "p6_blue_faint_bridge_zp_v2.json")
    with open(out_j, "w") as f:
        json.dump(OUT, f, indent=2)
    print(f"\nDONE PHASE-6 BLUE FAINT BRIDGE ZP-v2 IN {time.time()-t0:.1f}s! Gates={OUT['gates_Z1_Z4']} | Saved -> {out_j}", flush=True)


if __name__ == "__main__":
    main()
