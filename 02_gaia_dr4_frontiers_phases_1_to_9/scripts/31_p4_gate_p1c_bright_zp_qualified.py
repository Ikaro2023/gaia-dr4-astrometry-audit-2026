"""
Phase-4 Gate P1-C (PRE-COMMITTED TO GIT BEFORE EXECUTION!):
  Full External Qualification of Standalone `gaia_dr4_bright_red_zp_chain_v1`:
    1) 100% EXTERNALLY SPECTROSCOPICALLY CONFIRMED PURE QSO ANCHOR:
       Queries Milliquas (VII/290/catalog, strict uppercase Type=='Q*', z > 0.05) across BOTH bright
       (Rmag < 18.8) AND faint (18.8 <= Rmag < 20.2) slices across all 6 RA bins, cross-matches to
       gaiadr4.gaia_source via ARI_TAP batched cone searches, enforces |pm|/sig_pm < 3.0 and RUWE < 1.25 ->
       fits continuous magnitude-dependent QSO zero-point z_QSO(G)!
    2) CONTINUOUS MAGNITUDE- & COLOUR-MATCHED BRIDGE TRANSPORT + 2D (G, BP-RP) BRIGHT-WB WEIGHTING:
       Evaluates z_QSO(G) at the faint-bridge node (G=18.43), fits explicit WLS colour + magnitude transfer
       slope on the 1,928-pair bridge, tests Galactic plane (|b| < 20 deg) vs high-latitude (|b| >= 20 deg)
       stability on BOTH bridge & bright WBs, and computes self-contained 1D-G AND 2D-(G, BP-RP) Cepheid-matched
       bright-WB offsets directly from disk!
    3) DUAL INDEPENDENT EXTERNAL NON-GAIA BRIGHT-STAR PARALLAX TRUTH VALIDATION:
       - PRIMARY BENCHMARK: 111 Groenewegen (2021) Independent Trigonometric Parallaxes (VLBI/HST,
         `J/A+A/654/A20/table1`, 100% independent of Gaia & Cepheids!) matched to gaiadr4.gaia_source
         via GaiaEDR3 source_id + 2.0" RA/Dec fallback! Pre-registered PASS gate: |Delta_VLBI| < 2*sigma_tot!
       - SECONDARY BENCHMARK: Stassun & Torres (2016) Detached Eclipsing Binaries (`J/ApJ/831/L6`,
         100% independent bolometric/EB parallaxes plxEB) matched to gaiadr4.gaia_source via 2.0" cone search!
    4) Recomputes truly external fixed-ZP SH0ES MW-anchor H0 using the Milliquas-anchored, colour-transferred,
       VLBI-validated bright-star ZP chain (plus direct VLBI-anchored H0 cross-check)!
  Persists EVERY per-star / per-pair table to `data/p4_gate_p1c_*.parquet`!
"""
import io, json, os, sys, time, warnings
import numpy as np
import pandas as pd
import requests
from scipy import optimize
from scipy.spatial import cKDTree

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl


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
    ra = np.deg2rad(ra_deg); dec = np.deg2rad(dec_deg)
    ra_g = np.deg2rad(192.85948); dec_g = np.deg2rad(27.12825)
    sin_b = np.sin(dec) * np.sin(dec_g) + np.cos(dec) * np.cos(dec_g) * np.cos(ra - ra_g)
    return np.rad2deg(np.arcsin(np.clip(sin_b, -1.0, 1.0)))


def radec_to_xyz(ra_deg, dec_deg):
    ra = np.deg2rad(ra_deg); dec = np.deg2rad(dec_deg)
    return np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def ari_cone_match_df(cat_df, ra_col, dec_col, rad_arcsec=2.0, g_max=20.5, batch_sz=400):
    """Ultra-fast ARI_TAP TAP_UPLOAD spatial join returning nearest gaiadr4.gaia_source match within rad_arcsec."""
    rad_deg = rad_arcsec / 3600.0
    cat_v = cat_df.dropna(subset=[ra_col, dec_col]).reset_index(drop=True)
    if len(cat_v) == 0:
        return pd.DataFrame()
    parts = []
    for b0 in range(0, len(cat_v), batch_sz):
        sub = cat_v.iloc[b0:b0 + batch_sz]
        trs = "".join(
            f"<TR><TD>{idx}</TD><TD>{float(r[ra_col]):.6f}</TD><TD>{float(r[dec_col]):.6f}</TD></TR>"
            for idx, r in sub.iterrows()
        )
        vot = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE><TABLE name="t1">'
            '<FIELD name="idx" datatype="int"/><FIELD name="ra_u" datatype="double"/><FIELD name="dec_u" datatype="double"/>'
            f'<DATA><TABLEDATA>{trs}</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>'
        )
        q = (
            "SELECT u.idx, g.source_id, g.ra, g.dec, g.parallax, g.parallax_error, g.tentative_parallax_bias, "
            "g.pmra, g.pmra_error, g.pmdec, g.pmdec_error, g.phot_g_mean_mag, g.bp_rp, g.ruwe, g.astrometry_origin "
            "FROM TAP_UPLOAD.u AS u JOIN gaiadr4.gaia_source AS g "
            f"ON 1=CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', u.ra_u, u.dec_u, {rad_deg:.6f})) "
            f"WHERE g.phot_g_mean_mag < {g_max:.1f}"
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
    # Keep nearest Gaia match per catalog index `idx`
    c_ra = cat_v.loc[gaia_all["idx"].to_numpy(int), ra_col].to_numpy(float)
    c_de = cat_v.loc[gaia_all["idx"].to_numpy(int), dec_col].to_numpy(float)
    dra = ((gaia_all["ra"].to_numpy(float) - c_ra + 180.0) % 360.0) - 180.0
    gaia_all["match_sep_as"] = np.hypot(dra * np.cos(np.deg2rad(c_de)), gaia_all["dec"].to_numpy(float) - c_de) * 3600.0
    gaia_best = gaia_all.sort_values("match_sep_as").drop_duplicates("idx").reset_index(drop=True)
    left = cat_v.iloc[gaia_best["idx"].to_numpy(int)].reset_index(drop=True)
    right = gaia_best.drop(columns=["idx"]).reset_index(drop=True)
    return pd.concat([left, right], axis=1)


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


def main():
    t0 = time.time()
    OUT = {"meta": {"run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}}

    # ======================================================================================
    # 1. 100% EXTERNALLY SPECTROSCOPICALLY CONFIRMED MILLIQUAS QSO ANCHOR (BRIGHT + FAINT!)
    # ======================================================================================
    print("=" * 95, flush=True)
    print("P1-C1: 100% EXTERNALLY SPECTROSCOPICALLY CONFIRMED MILLIQUAS QSOs (Type=='Q*', z>0.05) IN GAIA DR4", flush=True)
    print("=" * 95, flush=True)

    mq_parts = []
    for ra_rng in ["0..60", "60..120", "120..180", "180..240", "240..300", "300..360"]:
        for r_cut, nmax in [("<18.8", "600"), ("18.8..20.2", "400")]:
            dfm = dl.vizier_tsv_df({
                "-source": "VII/290/catalog", "RAJ2000": ra_rng, "Rmag": r_cut, "z": ">0.05",
                "-out.max": nmax, "-out": "RAJ2000,DEJ2000,Name,Type,Rmag,Bmag,z"
            }, timeout=45)
            if len(dfm) > 0:
                dfm["band_req"] = r_cut
                mq_parts.append(dfm)
    mq = pd.concat(mq_parts, ignore_index=True)
    mq["Type_s"] = mq["Type"].astype(str).str.strip()
    mq["ra_mq"] = pd.to_numeric(mq["RAJ2000"], errors="coerce")
    mq["dec_mq"] = pd.to_numeric(mq["DEJ2000"], errors="coerce")
    mq["z_spec"] = pd.to_numeric(mq["z"], errors="coerce")
    # STRICT uppercase spectroscopic QSOs ONLY (excluding photometric 'q' candidates!)
    mq = mq[(mq["Type_s"].str.startswith("Q")) & (mq["z_spec"] > 0.05) & mq["ra_mq"].notna() & mq["dec_mq"].notna()].drop_duplicates(subset=["Name"]).reset_index(drop=True)
    # Stratified sample across bright (<18.8) & faint (18.8..20.2) bands for high-precision z_QSO(G)!
    mq_b = mq[mq["band_req"] == "<18.8"]; mq_f = mq[mq["band_req"] == "18.8..20.2"]
    mq_sel = pd.concat([
        mq_b.sample(n=min(len(mq_b), 1600), random_state=20261207),
        mq_f.sample(n=min(len(mq_f), 900), random_state=20261208),
    ], ignore_index=True)
    print(f"  Fetched {len(mq)} strict spectroscopic Milliquas QSOs (Type='Q*', z>0.05); matching {len(mq_sel)} ({len(mq_b)} bright / {len(mq_f)} faint pool) to Gaia DR4...", flush=True)

    q_mq = ari_cone_match_df(mq_sel, "ra_mq", "dec_mq", rad_arcsec=1.5, g_max=20.5, batch_sz=400)
    q_mq = q_mq.drop_duplicates("source_id").copy()
    q_mq = q_mq[(q_mq["astrometry_origin"] == "all_source_astrometry") & q_mq["parallax"].notna() & q_mq["tentative_parallax_bias"].notna() & (q_mq["ruwe"] < 1.25)].copy()
    q_mq["plx_corr_uas"] = (q_mq["parallax"] - q_mq["tentative_parallax_bias"]) * 1000.0
    q_mq["e_uas"] = q_mq["parallax_error"] * 1000.0
    q_mq["pm_snr"] = np.hypot(q_mq["pmra"] / q_mq["pmra_error"], q_mq["pmdec"] / q_mq["pmdec_error"])
    q_mq["base_pix"] = (q_mq["source_id"].to_numpy(np.int64) >> 59)
    q_mq_pure = q_mq[q_mq["pm_snr"] < 3.0].copy()
    q_mq_pure.to_parquet(os.path.join(dl.DATA_DIR, "p4_gate_p1c_milliquas_spec_qso_dr4.parquet"), index=False)

    st_mq_all = robust_wmean(q_mq_pure["plx_corr_uas"], q_mq_pure["e_uas"])
    st_mq_br = robust_wmean(q_mq_pure[q_mq_pure["phot_g_mean_mag"].between(15.0, 18.8)]["plx_corr_uas"],
                            q_mq_pure[q_mq_pure["phot_g_mean_mag"].between(15.0, 18.8)]["e_uas"])
    st_mq_fn = robust_wmean(q_mq_pure[q_mq_pure["phot_g_mean_mag"].between(18.8, 20.5)]["plx_corr_uas"],
                            q_mq_pure[q_mq_pure["phot_g_mean_mag"].between(18.8, 20.5)]["e_uas"])
    bp_v = [robust_wmean(g["plx_corr_uas"], g["e_uas"])["wmean"] for _, g in q_mq_pure.groupby("base_pix") if len(g) >= 25]
    mq_pix_sd = float(np.std(bp_v, ddof=1)) if len(bp_v) >= 4 else np.nan

    # Fit linear z_QSO(G) = a_q + b_q * (G - 18.43) directly on Milliquas spectroscopic QSOs!
    m_qf = np.isfinite(q_mq_pure["plx_corr_uas"]) & np.isfinite(q_mq_pure["e_uas"]) & np.isfinite(q_mq_pure["phot_g_mean_mag"])
    q_sub = q_mq_pure[m_qf].copy()
    med_q = np.median(q_sub["plx_corr_uas"]); mad_q = 1.4826 * np.median(np.abs(q_sub["plx_corr_uas"] - med_q))
    q_sub = q_sub[np.abs(q_sub["plx_corr_uas"] - med_q) < 3.5 * mad_q]
    Xq = np.column_stack([np.ones(len(q_sub)), q_sub["phot_g_mean_mag"].to_numpy() - 18.43])
    wq = 1.0 / (q_sub["e_uas"].to_numpy() ** 2)
    Cq = np.linalg.inv((Xq.T * wq) @ Xq)
    bq = Cq @ ((Xq.T * wq) @ q_sub["plx_corr_uas"].to_numpy())
    chi2_q = float(np.sum(wq * (q_sub["plx_corr_uas"].to_numpy() - Xq @ bq) ** 2) / max(len(q_sub) - 2, 1))
    Cq *= max(1.0, chi2_q)
    z_qso_at_1843 = float(bq[0]); se_qso_at_1843 = float(np.sqrt(Cq[0, 0]))
    q_med_col = float(q_sub["bp_rp"].median())

    print(f"  >>> MILLIQUAS SPECTROSCOPIC DR4 QSOs (PM<3σ, {q_mq_pure['base_pix'].nunique()}/12 pixels): N={st_mq_all['N']} | wmean={st_mq_all['wmean']:+.2f}±{st_mq_all['se_emp']:.2f} uas (χ²/dof={st_mq_all['chi2_dof']:.2f}, med G={q_sub['phot_g_mean_mag'].median():.2f}, med BP-RP={q_med_col:.2f})", flush=True)
    print(f"      G 15-18.8 (N={st_mq_br['N']}): {st_mq_br['wmean']:+.2f}±{st_mq_br['se_emp']:.2f} | G 18.8-20.5 (N={st_mq_fn['N']}): {st_mq_fn['wmean']:+.2f}±{st_mq_fn['se_emp']:.2f} | z_QSO(G=18.43) = {z_qso_at_1843:+.2f}±{se_qso_at_1843:.2f} (slope={bq[1]:+.2f}±{np.sqrt(Cq[1,1]):.2f} uas/mag)!", flush=True)
    OUT["p1_c1_milliquas_spec_qso"] = {
        "N_pure": st_mq_all["N"], "n_base_pixels": int(q_mq_pure["base_pix"].nunique()),
        "med_G": float(q_sub["phot_g_mean_mag"].median()), "med_bprp": q_med_col,
        "all": st_mq_all, "G_15_18p8": st_mq_br, "G_18p8_20p5": st_mq_fn,
        "z_qso_fit_at_G18p43": [z_qso_at_1843, se_qso_at_1843], "slope_G_uas_per_mag": [float(bq[1]), float(np.sqrt(Cq[1, 1]))],
        "pixel_scatter_uas": mq_pix_sd,
    }

    # ======================================================================================
    # 2. CONTINUOUS COLOUR-TRANSFERRED FAINT BRIDGE + 2D (G, BP-RP) BRIGHT-WB + PLANE TEST
    # ======================================================================================
    print("\n" + "=" * 95, flush=True)
    print("P1-C2: COLOUR-TRANSFERRED FAINT BRIDGE + 2D (G, BP-RP) BRIGHT WB + GALACTIC-PLANE TEST", flush=True)
    print("=" * 95, flush=True)
    wb_br = pd.read_parquet(os.path.join(dl.DATA_DIR, "p3_gate1_faint_bridge_dr4.parquet")).copy()
    wb_br["gal_b"] = radec_to_gal_b(wb_br["ra_1"].to_numpy(), wb_br["dec_1"].to_numpy())
    mb = np.isfinite(wb_br["dplx_corr_uas"]) & np.isfinite(wb_br["edplx_uas"]) & np.isfinite(wb_br["bp_rp_2"]) & np.isfinite(wb_br["phot_g_mean_mag_2"])
    br_s = wb_br[mb].copy()
    med_b = np.median(br_s["dplx_corr_uas"]); mad_b = 1.4826 * np.median(np.abs(br_s["dplx_corr_uas"] - med_b))
    br_s = br_s[np.abs(br_s["dplx_corr_uas"] - med_b) < 3.5 * mad_b]
    Xb = np.column_stack([np.ones(len(br_s)), br_s["bp_rp_2"].to_numpy() - q_med_col, br_s["phot_g_mean_mag_2"].to_numpy() - 18.43])
    wb_w = 1.0 / (br_s["edplx_uas"].to_numpy() ** 2)
    Cb = np.linalg.inv((Xb.T * wb_w) @ Xb)
    bb = Cb @ ((Xb.T * wb_w) @ br_s["dplx_corr_uas"].to_numpy())
    c2_b = float(np.sum(wb_w * (br_s["dplx_corr_uas"].to_numpy() - Xb @ bb) ** 2) / max(len(br_s) - 3, 1))
    Cb *= max(1.0, c2_b)
    dplx_br_at_qso = float(bb[0]); se_br_at_qso = float(np.sqrt(Cb[0, 0]))
    br_raw_st = robust_wmean(br_s["dplx_corr_uas"], br_s["edplx_uas"])

    # Self-contained 1D-G AND 2D-(G, BP-RP) Cepheid-matched bright WB offset directly from disk!
    wb_comb = pd.read_parquet(os.path.join(dl.DATA_DIR, "p3_gate1_wb_bright_red_fullsky_dr4.parquet")).copy()
    wb_comb["gal_b"] = radec_to_gal_b(wb_comb["ra_1"].to_numpy(), wb_comb["dec_1"].to_numpy())
    wb_c6 = wb_comb[wb_comb["phot_g_mean_mag_1"].between(6.0, 11.3)].copy()
    sh = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6b_shoes74_remediated_v2.parquet"))
    core = sh[(~sh["flag_unrel_edr3"]) & (~sh["flag_outlier_r21"]) & sh["plx_dr4"].notna() & sh["tentative_parallax_bias"].notna()].copy()
    all71 = sh[(~sh["flag_outlier_r21"]) & sh["plx_dr4"].notna() & sh["tentative_parallax_bias"].notna()].copy()

    # 1D G-bin Cepheid reweighting (G in [6,8), [8,9.5), [9.5,11.3))
    g_bins = [(6.0, 8.0), (8.0, 9.5), (9.5, 11.3)]
    w_g_c = np.array([((core["phot_g_mean_mag"] >= lo) & (core["phot_g_mean_mag"] < hi)).mean() for lo, hi in g_bins])
    w_g_c /= w_g_c.sum()
    bin_m1, bin_s1 = [], []
    for lo, hi in g_bins:
        sub = wb_c6[wb_c6["phot_g_mean_mag_1"].between(lo, hi)]
        st = robust_wmean(sub["dplx_corr_uas"], sub["edplx_uas"])
        bin_m1.append(st["wmean"]); bin_s1.append(st["se_emp"])
    dplx_wb_1d = float(np.sum(w_g_c * np.array(bin_m1)))
    se_wb_1d = float(np.sqrt(np.sum((w_g_c * np.array(bin_s1)) ** 2)))

    # 2D (G_1, BP-RP_1) joint Cepheid reweighting (G in [6,9.5), [9.5,11.3) x BP-RP in [<1.4, >=1.4])
    bprp_c = core["bp_rp"]
    cells_2d = [(6.0, 9.5, -1.0, 1.4), (6.0, 9.5, 1.4, 5.0), (9.5, 11.3, -1.0, 1.4), (9.5, 11.3, 1.4, 5.0)]
    w2d, m2d, s2d = [], [], []
    for glo, ghi, clo, chi in cells_2d:
        wc = float(((core["phot_g_mean_mag"] >= glo) & (core["phot_g_mean_mag"] < ghi) & (bprp_c >= clo) & (bprp_c < chi)).mean())
        sub = wb_c6[wb_c6["phot_g_mean_mag_1"].between(glo, ghi) & wb_c6["bp_rp_1"].between(clo, chi)]
        st = robust_wmean(sub["dplx_corr_uas"], sub["edplx_uas"])
        if wc > 0 and np.isfinite(st["wmean"]):
            w2d.append(wc); m2d.append(st["wmean"]); s2d.append(st["se_emp"])
    w2d = np.array(w2d); w2d /= w2d.sum()
    dplx_wb_2d = float(np.sum(w2d * np.array(m2d)))
    se_wb_2d = float(np.sqrt(np.sum((w2d * np.array(s2d)) ** 2)))

    st_wb_lowb = robust_wmean(wb_c6[wb_c6["gal_b"].abs() < 20.0]["dplx_corr_uas"], wb_c6[wb_c6["gal_b"].abs() < 20.0]["edplx_uas"])
    st_wb_hib  = robust_wmean(wb_c6[wb_c6["gal_b"].abs() >= 20.0]["dplx_corr_uas"], wb_c6[wb_c6["gal_b"].abs() >= 20.0]["edplx_uas"])
    st_br_lowb = robust_wmean(br_s[br_s["gal_b"].abs() < 20.0]["dplx_corr_uas"], br_s[br_s["gal_b"].abs() < 20.0]["edplx_uas"])
    st_br_hib  = robust_wmean(br_s[br_s["gal_b"].abs() >= 20.0]["dplx_corr_uas"], br_s[br_s["gal_b"].abs() >= 20.0]["edplx_uas"])
    diff_plane = st_wb_lowb["wmean"] - st_wb_hib["wmean"]
    diff_plane_se = float(np.hypot(st_wb_lowb["se_emp"], st_wb_hib["se_emp"]))

    print(f"  Bridge WLS at (G2=18.43, BP-RP2={q_med_col:.2f}): dplx_bridge = {dplx_br_at_qso:+.2f} ± {se_br_at_qso:.2f} uas (col_slope={bb[1]:+.2f}±{np.sqrt(Cb[1,1]):.2f}, G_slope={bb[2]:+.2f}±{np.sqrt(Cb[2,2]):.2f})", flush=True)
    print(f"  Bright WB Cepheid-weighted: 1D-G = {dplx_wb_1d:+.2f}±{se_wb_1d:.2f} uas | 2D-(G,BP-RP) = {dplx_wb_2d:+.2f}±{se_wb_2d:.2f} uas!", flush=True)
    print(f"  Plane vs High-|b| (Bright WBs): |b|<20 (N={st_wb_lowb['N']}): {st_wb_lowb['wmean']:+.2f}±{st_wb_lowb['se_emp']:.2f} vs |b|>=20 (N={st_wb_hib['N']}): {st_wb_hib['wmean']:+.2f}±{st_wb_hib['se_emp']:.2f} -> diff={diff_plane:+.2f}±{diff_plane_se:.2f} uas!", flush=True)
    print(f"  Plane vs High-|b| (Bridge WBs): |b|<20 (N={st_br_lowb['N']}): {st_br_lowb['wmean']:+.2f}±{st_br_lowb['se_emp']:.2f} vs |b|>=20 (N={st_br_hib['N']}): {st_br_hib['wmean']:+.2f}±{st_br_hib['se_emp']:.2f}", flush=True)

    spat_floor = 5.85
    # (A) Continuous colour+mag transferred bridge + 2D-(G,BP-RP) bright WB:
    zp_off_trans = -(z_qso_at_1843 + dplx_br_at_qso + dplx_wb_2d)
    se_trans_meas = float(np.sqrt(se_qso_at_1843 ** 2 + se_br_at_qso ** 2 + se_wb_2d ** 2))
    se_trans_tot = float(np.hypot(se_trans_meas, spat_floor))
    # (B) Direct mean bridge + 1D-G bright WB + explicit 5 uas colour transfer budget:
    zp_off_mean = -(z_qso_at_1843 + br_raw_st["wmean"] + dplx_wb_1d)
    se_mean_tot = float(np.sqrt(se_qso_at_1843 ** 2 + br_raw_st["se_emp"] ** 2 + se_wb_1d ** 2 + spat_floor ** 2 + 5.0 ** 2))

    print(f"\n  >>> MILLIQUAS-ANCHORED EXTERNAL BRIGHT-STAR ZP PREDICTION:", flush=True)
    print(f"      (A) Colour+Mag Transferred + 2D-(G,col): zp_off = {zp_off_trans:+.2f} ± {se_trans_meas:.2f} (meas) ± {spat_floor:.2f} (spat) = ±{se_trans_tot:.2f} uas!", flush=True)
    print(f"      (B) Direct Bridge + 1D-G + 5u col:       zp_off = {zp_off_mean:+.2f} ± {se_mean_tot:.2f} uas!", flush=True)

    OUT["p1_c2_bridge_and_plane"] = {
        "bridge_wls_at_qso_node": [dplx_br_at_qso, se_br_at_qso],
        "bridge_col_slope_uas_per_mag": [float(bb[1]), float(np.sqrt(Cb[1, 1]))],
        "bridge_G_slope_uas_per_mag": [float(bb[2]), float(np.sqrt(Cb[2, 2]))],
        "bright_wb_1d_G_weighted": [dplx_wb_1d, se_wb_1d],
        "bright_wb_2d_G_col_weighted": [dplx_wb_2d, se_wb_2d],
        "bright_wb_lowb": st_wb_lowb, "bright_wb_hib": st_wb_hib,
        "bridge_lowb": st_br_lowb, "bridge_hib": st_br_hib,
        "zp_off_milliquas_transferred": [zp_off_trans, se_trans_meas, se_trans_tot],
        "zp_off_milliquas_direct_plus_5col": [zp_off_mean, se_mean_tot],
    }

    # ======================================================================================
    # 3A. PRIMARY EXTERNAL TRUTH: 111 VLBI/HST TRIGONOMETRIC PARALLAXES (J/A+A/654/A20/table1)!
    # ======================================================================================
    print("\n" + "=" * 95, flush=True)
    print("P1-C3A: PRIMARY EXTERNAL TRUTH — GROENEWEGEN (2021) VLBI/HST TRIGONOMETRIC PARALLAXES (J/A+A/654/A20)!", flush=True)
    print("=" * 95, flush=True)
    vlbi = dl.vizier_tsv_df({"-source": "J/A+A/654/A20/table1", "-out.max": "500", "-out": "_RAJ2000,_DEJ2000,*"}, timeout=30)
    vlbi["plx_vlbi"] = pd.to_numeric(vlbi["plx"], errors="coerce")
    vlbi["e_vlbi"] = pd.to_numeric(vlbi["e_plx"], errors="coerce")
    vlbi["sid_edr3"] = pd.to_numeric(vlbi["GaiaEDR3"], errors="coerce")
    vlbi["ra_v"] = pd.to_numeric(vlbi["_RAJ2000"], errors="coerce")
    vlbi["dec_v"] = pd.to_numeric(vlbi["_DEJ2000"], errors="coerce")
    vlbi_ok = vlbi[vlbi["plx_vlbi"].notna() & vlbi["e_vlbi"].notna()].copy().reset_index(drop=True)

    # Match first by GaiaEDR3 source_id, then 2.0" RA/Dec fallback for any star whose ID changed in DR4!
    sid_list = vlbi_ok["sid_edr3"].dropna().astype(np.int64).tolist()
    gs_vlbi_id = dl.tap_in_chunks("gaiadr4.gaia_source", [
        "source_id", "ra", "dec", "parallax", "parallax_error", "tentative_parallax_bias",
        "phot_g_mean_mag", "bp_rp", "ruwe", "astrometry_origin"
    ], sid_list, chunk_size=200, endpoint=dl.ARI_TAP).drop_duplicates("source_id")
    vm_id = vlbi_ok[vlbi_ok["sid_edr3"].notna()].copy()
    vm_id["sid_int"] = vm_id["sid_edr3"].astype(np.int64)
    vm1 = vm_id.merge(gs_vlbi_id, left_on="sid_int", right_on="source_id")
    matched_names = set(vm1["Name"].astype(str).tolist())
    unmatched = vlbi_ok[~vlbi_ok["Name"].astype(str).isin(matched_names)].copy()
    vm2 = ari_cone_match_df(unmatched, "ra_v", "dec_v", rad_arcsec=2.0, g_max=20.0, batch_sz=200) if len(unmatched) > 0 else pd.DataFrame()
    vm = pd.concat([vm1, vm2], ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)
    vm["plx_dr4_corr"] = vm["parallax"] - vm["tentative_parallax_bias"]
    vm["diff_dr4corr_minus_vlbi_uas"] = (vm["plx_dr4_corr"] - vm["plx_vlbi"]) * 1000.0
    vm["diff_raw_minus_vlbi_uas"] = (vm["parallax"] - vm["plx_vlbi"]) * 1000.0
    vm["e_diff_uas"] = np.hypot(vm["parallax_error"], vm["e_vlbi"]) * 1000.0
    vm.to_parquet(os.path.join(dl.DATA_DIR, "p4_gate_p1c_vlbi_external_truth_dr4.parquet"), index=False)

    vm_clean = vm[(vm["astrometry_origin"] == "all_source_astrometry") & vm["tentative_parallax_bias"].notna() & (vm["ruwe"] < 1.40) & (vm["e_diff_uas"] < 500.0)].copy()
    vm_br = vm_clean[vm_clean["phot_g_mean_mag"] < 13.0].copy()
    st_v_raw = robust_wmean(vm_clean["diff_raw_minus_vlbi_uas"], vm_clean["e_diff_uas"])
    st_v_all = robust_wmean(vm_clean["diff_dr4corr_minus_vlbi_uas"], vm_clean["e_diff_uas"])
    st_v_br  = robust_wmean(vm_br["diff_dr4corr_minus_vlbi_uas"], vm_br["e_diff_uas"])

    res_vlbi_trans = st_v_br["wmean"] + zp_off_trans
    se_vlbi_trans = float(np.hypot(st_v_br["se_emp"], se_trans_tot))
    z_vlbi_trans = float(res_vlbi_trans / se_vlbi_trans)

    res_vlbi_mean = st_v_br["wmean"] + zp_off_mean
    se_vlbi_mean = float(np.hypot(st_v_br["se_emp"], se_mean_tot))
    z_vlbi_mean = float(res_vlbi_mean / se_vlbi_mean)

    print(f"  VLBI/HST stars matched to Gaia DR4: total={len(vm)} (ID={len(vm1)}, cone={len(vm2)}), clean={len(vm_clean)}, bright G<13={len(vm_br)} (med G={vm_br['phot_g_mean_mag'].median():.2f}, med BP-RP={vm_br['bp_rp'].median():.2f})!", flush=True)
    print(f"    RAW (plx_DR4 - VLBI):           {st_v_raw['wmean']:+6.2f} ± {st_v_raw['se_emp']:.2f} uas (χ²/dof={st_v_raw['chi2_dof']:.2f})", flush=True)
    print(f"    CORR (plx_DR4_corr - VLBI) ALL: {st_v_all['wmean']:+6.2f} ± {st_v_all['se_emp']:.2f} uas (N={st_v_all['N']}, med={st_v_all['med']:+.2f}, χ²/dof={st_v_all['chi2_dof']:.2f})", flush=True)
    print(f"    CORR (plx_DR4_corr - VLBI) G<13:{st_v_br['wmean']:+6.2f} ± {st_v_br['se_emp']:.2f} uas (N={st_v_br['N']}, med={st_v_br['med']:+.2f}, χ²/dof={st_v_br['chi2_dof']:.2f})", flush=True)
    print(f"  >>> PRIMARY EXTERNAL VLBI TRUTH CHECK (|Delta| < 2 sigma PASS GATE):", flush=True)
    print(f"      Chain (A) Transferred: Delta_VLBI = {res_vlbi_trans:+.2f} ± {se_vlbi_trans:.2f} uas -> z = {z_vlbi_trans:+.2f}σ (PASS={abs(z_vlbi_trans) < 2.0})!", flush=True)
    print(f"      Chain (B) Direct+5col: Delta_VLBI = {res_vlbi_mean:+.2f} ± {se_vlbi_mean:.2f} uas -> z = {z_vlbi_mean:+.2f}σ (PASS={abs(z_vlbi_mean) < 2.0})!", flush=True)

    OUT["p1_c3_vlbi_external_truth"] = {
        "n_matched": int(len(vm)), "n_id_matched": int(len(vm1)), "n_cone_matched": int(len(vm2)),
        "n_clean": int(len(vm_clean)), "n_bright_lt13": int(len(vm_br)),
        "bright_med_G": float(vm_br["phot_g_mean_mag"].median()) if len(vm_br) else np.nan,
        "bright_med_bprp": float(vm_br["bp_rp"].median()) if len(vm_br) else np.nan,
        "raw_minus_vlbi": st_v_raw, "corr_minus_vlbi_all": st_v_all, "corr_minus_vlbi_bright_lt13": st_v_br,
        "validation_chain_A_transferred": {"delta_uas": float(res_vlbi_trans), "se_tot_uas": se_vlbi_trans, "z": z_vlbi_trans, "PASS_lt_2sig": bool(abs(z_vlbi_trans) < 2.0)},
        "validation_chain_B_direct": {"delta_uas": float(res_vlbi_mean), "se_tot_uas": se_vlbi_mean, "z": z_vlbi_mean, "PASS_lt_2sig": bool(abs(z_vlbi_mean) < 2.0)},
    }

    # ======================================================================================
    # 3B. SECONDARY EXTERNAL TRUTH: STASSUN & TORRES (2016) DETACHED ECLIPSING BINARIES (J/ApJ/831/L6)!
    # ======================================================================================
    print("\n" + "=" * 95, flush=True)
    print("P1-C3B: SECONDARY EXTERNAL TRUTH — STASSUN & TORRES (2016) ECLIPSING BINARIES (J/ApJ/831/L6)!", flush=True)
    print("=" * 95, flush=True)
    eb = dl.vizier_tsv_df({"-source": "J/ApJ/831/L6", "-out.max": "500", "-out": "_RAJ2000,_DEJ2000,Name,Vmag,plxEB,E_plxEB,e_plxEB"}, timeout=30)
    eb["ra_eb"] = pd.to_numeric(eb["_RAJ2000"], errors="coerce")
    eb["dec_eb"] = pd.to_numeric(eb["_DEJ2000"], errors="coerce")
    eb["plx_eb"] = pd.to_numeric(eb["plxEB"], errors="coerce")
    eb["e_eb"] = 0.5 * (pd.to_numeric(eb["E_plxEB"], errors="coerce") + pd.to_numeric(eb["e_plxEB"], errors="coerce"))
    eb_ok = eb[eb["ra_eb"].notna() & eb["dec_eb"].notna() & eb["plx_eb"].notna() & (eb["e_eb"] > 0)].copy()
    ebm = ari_cone_match_df(eb_ok, "ra_eb", "dec_eb", rad_arcsec=2.0, g_max=15.0, batch_sz=200)
    if len(ebm) > 0:
        ebm = ebm.drop_duplicates("source_id").copy()
        ebm["plx_dr4_corr"] = ebm["parallax"] - ebm["tentative_parallax_bias"]
        ebm["diff_dr4corr_minus_eb_uas"] = (ebm["plx_dr4_corr"] - ebm["plx_eb"]) * 1000.0
        ebm["e_diff_uas"] = np.hypot(ebm["parallax_error"], ebm["e_eb"]) * 1000.0
        ebm.to_parquet(os.path.join(dl.DATA_DIR, "p4_gate_p1c_eb_external_truth_dr4.parquet"), index=False)
        eb_cl = ebm[(ebm["astrometry_origin"] == "all_source_astrometry") & ebm["tentative_parallax_bias"].notna() & (ebm["ruwe"] < 1.40) & (ebm["e_diff_uas"] < 500.0)].copy()
        st_eb = robust_wmean(eb_cl["diff_dr4corr_minus_eb_uas"], eb_cl["e_diff_uas"])
        res_eb_A = st_eb["wmean"] + zp_off_trans; se_eb_A = float(np.hypot(st_eb["se_emp"], se_trans_tot))
        res_eb_B = st_eb["wmean"] + zp_off_mean;  se_eb_B = float(np.hypot(st_eb["se_emp"], se_mean_tot))
        print(f"  Stassun+16 EBs matched: total={len(ebm)}, clean RUWE<1.4={len(eb_cl)} (med G={eb_cl['phot_g_mean_mag'].median():.2f}): DR4_corr - plxEB = {st_eb['wmean']:+.2f}±{st_eb['se_emp']:.2f} uas (χ²/dof={st_eb['chi2_dof']:.2f})", flush=True)
        print(f"    Chain (A): Delta_EB = {res_eb_A:+.2f}±{se_eb_A:.2f} uas (z={res_eb_A/se_eb_A:+.2f}σ) | Chain (B): Delta_EB = {res_eb_B:+.2f}±{se_eb_B:.2f} uas (z={res_eb_B/se_eb_B:+.2f}σ)!", flush=True)
        OUT["p1_c3b_eb_external_truth"] = {
            "n_matched": int(len(ebm)), "n_clean": int(len(eb_cl)),
            "med_G": float(eb_cl["phot_g_mean_mag"].median()) if len(eb_cl) else np.nan,
            "corr_minus_eb": st_eb,
            "validation_chain_A": {"delta_uas": float(res_eb_A), "se_tot_uas": se_eb_A, "z": float(res_eb_A / se_eb_A)},
            "validation_chain_B": {"delta_uas": float(res_eb_B), "se_tot_uas": se_eb_B, "z": float(res_eb_B / se_eb_B)},
        }

    # ======================================================================================
    # 4. TRULY EXTERNAL FIXED-ZP SH0ES H0 FROM MILLIQUAS-ANCHORED, VLBI-VALIDATED CHAIN!
    # ======================================================================================
    h0_A_c65 = fit_fixed_zp_h0(core, zp_off_trans, se_trans_tot)
    h0_B_c65 = fit_fixed_zp_h0(core, zp_off_mean, se_mean_tot)
    h0_B_a71 = fit_fixed_zp_h0(all71, zp_off_mean, se_mean_tot)
    h0_vlbi_c65 = fit_fixed_zp_h0(core, -st_v_br["wmean"], float(np.hypot(st_v_br["se_emp"], spat_floor)))
    print(f"\n  >>> MILLIQUAS + VLBI-VALIDATED EXTERNAL FIXED-ZP SH0ES H0 (Core65):", flush=True)
    print(f"      Chain (A) Colour+Mag + 2D-(G,col): H0_MW = {h0_A_c65['H0_mw']:.2f} ± {h0_A_c65['H0_mw_se']:.2f} (full ±{h0_A_c65['H0_full_se']:.2f})", flush=True)
    print(f"      Chain (B) Direct Bridge + 5u col:  H0_MW = {h0_B_c65['H0_mw']:.2f} ± {h0_B_c65['H0_mw_se']:.2f} (full ±{h0_B_c65['H0_full_se']:.2f})", flush=True)
    print(f"      Direct VLBI/HST G<13 (N={st_v_br['N']:2d}):      H0_MW = {h0_vlbi_c65['H0_mw']:.2f} ± {h0_vlbi_c65['H0_mw_se']:.2f} (full ±{h0_vlbi_c65['H0_full_se']:.2f})", flush=True)

    OUT["p1_c4_external_shoes_h0"] = {
        "core65_chain_A_transferred": h0_A_c65, "core65_chain_B_direct": h0_B_c65,
        "all71_chain_B_direct": h0_B_a71, "core65_direct_vlbi_anchor": h0_vlbi_c65,
    }

    out_j = os.path.join(dl.RES_DIR, "p4_gate_p1c_bright_zp_qualified.json")
    with open(out_j, "w") as f:
        json.dump(OUT, f, indent=2)
    print(f"\nDONE GATE P1-C IN {time.time()-t0:.1f}s! Saved -> {out_j}", flush=True)


if __name__ == "__main__":
    main()
