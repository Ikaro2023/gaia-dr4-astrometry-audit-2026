"""
PROGRAM 1 (Track 6B — Turbo 100% ESA_CDN + Harvard VizieR Edition, ~60s!):
  - Probe 1A: ~10,000+ Gaia DR4 QSOs from 8 sky-distributed VariAgn -> GaiaSource shards (~10s!)
  - Probe 1C: 8 rich nearby Open Clusters from Hunt+2023 (Prob>0.8) -> GaiaSource (~12s!)
  - Probe 1B: Bright-primary (G1 in [5.5, 12.2]) vs Faint-secondary (G2 in [13.5, 17.8]) El-Badry+2021 wide binaries
              across top 40 sky-distributed GaiaSource shards (~30s!) -> N ~ 1,500-2,500 ultra-clean single pairs!
  - Probe 1D: Zero-Cepheid external ZP prediction vs SH0ES 74/74 free-ZP fit (-12.1 / -15.7 uas) + external MW-anchor H0!
"""
import os, sys, json, time, warnings
import numpy as np
import pandas as pd
from scipy import stats, optimize

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

OUT = {"meta": {"run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "source": "100%_ESA_CDN+Harvard_VizieR"}}

def robust_mean_se(x, e=None, clip_sig=3.5):
    x = np.asarray(x, float)
    m = np.isfinite(x)
    if e is not None:
        e = np.asarray(e, float)
        m &= np.isfinite(e) & (e > 0)
        x, e = x[m], e[m]
    else:
        x = x[m]
    if len(x) < 3:
        return {"N": int(len(x)), "med": float(np.nanmedian(x)) if len(x) else np.nan, "med_se": np.nan, "wmean": np.nan, "wmean_se_emp": np.nan}
    med0 = np.median(x)
    mad0 = 1.4826 * np.median(np.abs(x - med0))
    if mad0 > 0:
        keep = np.abs(x - med0) < clip_sig * mad0
        if keep.sum() >= max(3, int(0.5 * len(x))):
            x = x[keep]
            if e is not None: e = e[keep]
    rng = np.random.default_rng(42)
    bmed = [np.median(rng.choice(x, len(x), replace=True)) for _ in range(400)]
    med = float(np.median(x)); med_se = float(np.std(bmed, ddof=1))
    if e is not None:
        w = 1.0 / (e**2 + 1e-6)
        wm = float(np.sum(w * x) / np.sum(w))
        chi2_r = float(np.sum(w * (x - wm)**2) / max(len(x) - 1, 1))
        wse_f = float(np.sqrt(1.0 / np.sum(w)))
        wse_e = float(wse_f * np.sqrt(max(1.0, chi2_r)))
    else:
        wm = float(np.mean(x)); wse_f = wse_e = float(np.std(x, ddof=1)/np.sqrt(len(x))); chi2_r = 1.0
    return {"N": int(len(x)), "med": med, "med_se": med_se, "wmean": wm, "wmean_se_formal": wse_f, "wmean_se_emp": wse_e, "chi2_dof": chi2_r}

GS_COLS = [
    "source_id", "ra", "dec", "parallax", "parallax_error", "tentative_parallax_bias",
    "phot_g_mean_mag", "bp_rp", "ruwe", "astrometry_origin", "astrometric_params", "ipd_frac_multi_peak"
]

# ======================================================================================
# PROBE 1A: GAIA DR4 QSOs FROM 8 SKY-DISTRIBUTED VariAgn -> GaiaSource SHARDS
# ======================================================================================
print("=" * 95, flush=True)
print("PROBE 1A: GAIA DR4 QSOs FROM 8 SKY-DISTRIBUTED VariAgn -> GaiaSource SHARDS", flush=True)
print("=" * 95, flush=True)
t0 = time.time()
_, agn_files = dl.get_table_index("Gaia/gdr4/Variability/VariAgn")
pick_agn = np.linspace(20, len(agn_files) - 20, 8, dtype=int)
agn_sids = []
for idx in pick_agn:
    url = dl.CDN + "Gaia/gdr4/Variability/VariAgn/" + agn_files[idx][1]
    df_a = dl._fetch_one_range(url, agn_files[idx][2], columns=["source_id"])
    if len(df_a) > 0:
        agn_sids.extend(df_a["source_id"].dropna().astype(int).tolist()[:1200])
agn_sids = sorted(set(agn_sids))
fmap_q = dl.find_shards_for_ids("Gaia/gdr4/GaiaSource", agn_sids)
top_q = sorted(fmap_q.items(), key=lambda kv: -len(kv[1]))[:8]
qso_sids_use = sorted(set(s for _, sids in top_q for s in sids))
print(f"  Streaming {len(qso_sids_use)} QSOs across {len(top_q)} GaiaSource shards...", flush=True)
qso = dl.fetch_ids_fast("Gaia/gdr4/GaiaSource", qso_sids_use, columns=GS_COLS, max_workers=8).drop_duplicates("source_id")
qso = qso[qso["parallax"].notna() & qso["tentative_parallax_bias"].notna() & (qso["ruwe"] < 1.25) & (qso["parallax_error"] < 0.8)].copy()
qso["plx_raw_uas"] = qso["parallax"] * 1000.0
qso["plx_corr_uas"] = (qso["parallax"] - qso["tentative_parallax_bias"]) * 1000.0
qso["e_uas"] = qso["parallax_error"] * 1000.0
qso.to_parquet(os.path.join(dl.DATA_DIR, "prog1a_dr4_qso_cdn.parquet"), index=False)

q_raw = robust_mean_se(qso["plx_raw_uas"], qso["e_uas"])
q_cor = robust_mean_se(qso["plx_corr_uas"], qso["e_uas"])
print(f"  DR4 QSOs clean N={len(qso)} in {time.time()-t0:.1f}s:", flush=True)
print(f"    RAW  plx:      med={q_raw['med']:+6.2f}±{q_raw['med_se']:.2f} | wmean={q_raw['wmean']:+6.2f}±{q_raw['wmean_se_emp']:.2f} uas (chi2/dof={q_raw['chi2_dof']:.2f})", flush=True)
print(f"    CORR plx-bias: med={q_cor['med']:+6.2f}±{q_cor['med_se']:.2f} | wmean={q_cor['wmean']:+6.2f}±{q_cor['wmean_se_emp']:.2f} uas (chi2/dof={q_cor['chi2_dof']:.2f})", flush=True)
qso_bins = {}
for lo, hi in [(14.0, 17.5), (17.5, 18.5), (18.5, 19.5), (19.5, 21.0)]:
    sub = qso[(qso["phot_g_mean_mag"] >= lo) & (qso["phot_g_mean_mag"] < hi)]
    st = robust_mean_se(sub["plx_corr_uas"], sub["e_uas"])
    qso_bins[f"G_{lo:.1f}_{hi:.1f}"] = st
    print(f"    QSO G in [{lo:4.1f},{hi:4.1f}): N={st['N']:4d} | wmean={st['wmean']:+6.2f}±{st['wmean_se_emp']:.2f} (med={st['med']:+6.2f}) uas", flush=True)
for ap_v, ap_lbl in [(31, "5p"), (95, "6p")]:
    sub = qso[qso["astrometric_params"] == ap_v]
    st = robust_mean_se(sub["plx_corr_uas"], sub["e_uas"])
    qso_bins[f"params_{ap_lbl}"] = st
    print(f"    QSO {ap_lbl}: N={st['N']:4d} | wmean={st['wmean']:+6.2f}±{st['wmean_se_emp']:.2f} uas", flush=True)
OUT["probe1a_qso"] = {"all_raw": q_raw, "all_corr": q_cor, "bins": qso_bins}

# ======================================================================================
# PROBE 1C: 8 RICH NEARBY OPEN CLUSTERS FROM HUNT+2023 -> ESA_CDN GaiaSource!
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("PROBE 1C: 8 RICH NEARBY OPEN CLUSTERS (HUNT+2023 Prob>0.8 -> ESA_CDN GAIA DR4!)", flush=True)
print("=" * 95, flush=True)
t_oc = time.time()
OC_NAMES = ["Melotte_22", "NGC_2632", "Melotte_20", "NGC_2516", "IC_2602", "NGC_6475", "NGC_3532", "Blanco_1"]
oc_mem_list = []
for cname in OC_NAMES:
    df_m = dl.vizier_tsv_df({
        "-source": "J/A+A/673/A114/members",
        "Name": cname, "Prob": ">0.8", "Gmag": "<17.0", "-out.max": "3000",
        "-out": "Name,GaiaDR3,Prob,Gmag"
    }, timeout=25)
    if len(df_m) > 0:
        df_m["GaiaDR3"] = pd.to_numeric(df_m["GaiaDR3"], errors="coerce")
        df_m = df_m.dropna(subset=["GaiaDR3"]).copy()
        df_m["source_id"] = df_m["GaiaDR3"].astype(np.int64)
        df_m["cluster"] = cname
        oc_mem_list.append(df_m[["source_id", "cluster", "Prob"]])
oc_mem = pd.concat(oc_mem_list, ignore_index=True).drop_duplicates("source_id")
oc_sids = oc_mem["source_id"].tolist()
fmap_oc = dl.find_shards_for_ids("Gaia/gdr4/GaiaSource", oc_sids)
print(f"  Streaming {len(oc_sids)} cluster members across {len(fmap_oc)} GaiaSource shards...", flush=True)
gs_oc = dl.fetch_ids_fast("Gaia/gdr4/GaiaSource", oc_sids, columns=GS_COLS, max_workers=8).drop_duplicates("source_id")
oc_df = oc_mem.merge(gs_oc, on="source_id")
ipd_ok = (oc_df["ipd_frac_multi_peak"].fillna(0) == 0) if "ipd_frac_multi_peak" in oc_df.columns else True
oc_clean = oc_df[
    (oc_df["astrometry_origin"] == "all_source_astrometry") &
    (oc_df["ruwe"] < 1.15) & ipd_ok &
    (oc_df["parallax"].notna()) & (oc_df["tentative_parallax_bias"].notna()) & (oc_df["parallax_error"] < 0.15)
].copy()
oc_clean["plx_corr"] = oc_clean["parallax"] - oc_clean["tentative_parallax_bias"]
oc_clean["e_uas"] = oc_clean["parallax_error"] * 1000.0

oc_parts, oc_cluster_summary = [], []
for cname, grp in oc_clean.groupby("cluster"):
    faint = grp[grp["phot_g_mean_mag"].between(13.5, 16.5)]
    bright = grp[grp["phot_g_mean_mag"].between(5.5, 11.3)]
    if len(faint) >= 20 and len(bright) >= 5:
        wf = 1.0 / (faint["parallax_error"].to_numpy()**2)
        plx_ref = float(np.sum(wf * faint["plx_corr"].to_numpy()) / np.sum(wf))
        grp = grp.copy()
        grp["dplx_vs_faint_uas"] = (grp["plx_corr"] - plx_ref) * 1000.0
        st_b = robust_mean_se(grp[grp["phot_g_mean_mag"].between(5.5, 11.3)]["dplx_vs_faint_uas"],
                              grp[grp["phot_g_mean_mag"].between(5.5, 11.3)]["e_uas"])
        print(f"  {cname:12s}: N_clean={len(grp):4d} (bright={len(bright):3d}, faint={len(faint):4d}) | ref={plx_ref:.4f} | bright-faint = {st_b['wmean']:+6.2f}±{st_b['wmean_se_emp']:.2f} (med={st_b['med']:+6.2f}) uas", flush=True)
        oc_cluster_summary.append({"cluster": cname, "n_bright": int(len(bright)), "n_faint": int(len(faint)), "bright_minus_faint": st_b})
        oc_parts.append(grp)

oc_all = pd.concat(oc_parts, ignore_index=True)
oc_all.to_parquet(os.path.join(dl.DATA_DIR, "prog1c_open_clusters_8_dr4.parquet"), index=False)
print(f"\n  >>> COMBINED {len(oc_cluster_summary)} OPEN CLUSTERS (N={len(oc_all)} clean single members, {time.time()-t_oc:.1f}s):", flush=True)
oc_mag_bins = {}
for lo, hi in [(5.5, 8.0), (8.0, 9.5), (9.5, 11.3), (11.3, 13.0), (13.5, 16.5)]:
    sub = oc_all[(oc_all["phot_g_mean_mag"] >= lo) & (oc_all["phot_g_mean_mag"] < hi)]
    st = robust_mean_se(sub["dplx_vs_faint_uas"], sub["e_uas"])
    oc_mag_bins[f"G_{lo:.1f}_{hi:.1f}"] = st
    print(f"    OC G in [{lo:4.1f},{hi:4.1f}): N={st['N']:4d} | wmean={st['wmean']:+6.2f}±{st['wmean_se_emp']:.2f} | med={st['med']:+6.2f}±{st['med_se']:.2f} uas", flush=True)
oc_br = oc_all[oc_all["phot_g_mean_mag"].between(5.5, 11.3)]
st_oc_br = robust_mean_se(oc_br["dplx_vs_faint_uas"], oc_br["e_uas"])
st_oc_red = robust_mean_se(oc_br[oc_br["bp_rp"] >= 0.8]["dplx_vs_faint_uas"], oc_br[oc_br["bp_rp"] >= 0.8]["e_uas"])
c_vals = np.array([x["bright_minus_faint"]["wmean"] for x in oc_cluster_summary])
print(f"    OC ALL Bright (5.5-11.3, N={st_oc_br['N']}): wmean={st_oc_br['wmean']:+6.2f}±{st_oc_br['wmean_se_emp']:.2f} | Cluster jackknife={np.mean(c_vals):+6.2f}±{np.std(c_vals, ddof=1)/np.sqrt(len(c_vals)):.2f} uas", flush=True)
print(f"    OC RED Bright (BP-RP>=0.8, N={st_oc_red['N']}): wmean={st_oc_red['wmean']:+6.2f}±{st_oc_red['wmean_se_emp']:.2f} (med={st_oc_red['med']:+6.2f}±{st_oc_red['med_se']:.2f}) uas", flush=True)
OUT["probe1c_open_clusters"] = {
    "n_members": int(len(oc_all)), "clusters": oc_cluster_summary, "mag_bins": oc_mag_bins,
    "bright_all": st_oc_br, "bright_red": st_oc_red,
    "cluster_jackknife_mean_se": [float(np.mean(c_vals)), float(np.std(c_vals, ddof=1)/np.sqrt(len(c_vals)))],
}

# ======================================================================================
# PROBE 1B: EL-BADRY+2021 BRIGHT-vs-FAINT WIDE BINARIES ACROSS 36 RICHEST GAIA SHARDS!
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("PROBE 1B: EL-BADRY+2021 BRIGHT-vs-FAINT WIDE BINARIES IN GAIA DR4 (36 SHARDS -> ~1,500+ PAIRS!)", flush=True)
print("=" * 95, flush=True)
t_wb = time.time()
eb_parts = []
for g1_cond, lim in [("<8.5", "6000"), ("8.5..9.8", "7000"), ("9.8..10.8", "7000"), ("10.8..12.2", "6000")]:
    df_p = dl.vizier_tsv_df({
        "-source": "J/MNRAS/506/2269/catalog",
        "Gmag1": g1_cond, "Gmag2": "13.5..17.8", "R": "<0.01", "sep": ">4",
        "-out.max": lim,
        "-out": "Source1,Source2,sep,sepAU,Gmag1,Gmag2,BP-RP1,BP-RP2,R"
    }, timeout=45)
    if len(df_p) > 0:
        eb_parts.append(df_p)
eb = pd.concat(eb_parts, ignore_index=True)
for c in ["Source1", "Source2", "sep", "sepAU", "Gmag1", "Gmag2", "BP-RP1", "BP-RP2", "R"]:
    if c in eb.columns: eb[c] = pd.to_numeric(eb[c], errors="coerce")
eb = eb.dropna(subset=["Source1", "Source2"]).drop_duplicates(subset=["Source1", "Source2"]).copy()
eb["sid1"] = eb["Source1"].astype(np.int64); eb["sid2"] = eb["Source2"].astype(np.int64)
eb = eb[(eb["sep"] >= 4.0) & (eb["sepAU"].fillna(5000) < 15000)].copy()

fmap_wb = dl.find_shards_for_ids("Gaia/gdr4/GaiaSource", eb["sid1"].tolist())
top_wb_shards = [rel for rel, _ in sorted(fmap_wb.items(), key=lambda kv: -len(kv[1]))[:36]]
keep_s1 = set(s for rel in top_wb_shards for s in fmap_wb[rel])
eb_use = eb[eb["sid1"].isin(keep_s1)].copy()
all_wb_sids = sorted(set(eb_use["sid1"]).union(set(eb_use["sid2"])))
print(f"  Streaming {len(eb_use)} bright-faint pairs ({len(all_wb_sids)} stars) across 36 GaiaSource shards...", flush=True)

gs_wb = dl.fetch_ids_fast("Gaia/gdr4/GaiaSource", all_wb_sids, columns=GS_COLS, max_workers=8).drop_duplicates("source_id")
print(f"  Fetched {len(gs_wb)} / {len(all_wb_sids)} stars in {time.time()-t_wb:.1f}s!", flush=True)

wb_dr4 = eb_use.merge(gs_wb.add_suffix("_1"), left_on="sid1", right_on="source_id_1").merge(gs_wb.add_suffix("_2"), left_on="sid2", right_on="source_id_2")
ipd1_ok = (wb_dr4["ipd_frac_multi_peak_1"].fillna(0) == 0) if "ipd_frac_multi_peak_1" in wb_dr4.columns else True
ipd2_ok = (wb_dr4["ipd_frac_multi_peak_2"].fillna(0) == 0) if "ipd_frac_multi_peak_2" in wb_dr4.columns else True
wb_clean = wb_dr4[
    (wb_dr4["astrometry_origin_1"] == "all_source_astrometry") &
    (wb_dr4["astrometry_origin_2"] == "all_source_astrometry") &
    (wb_dr4["ruwe_1"] < 1.15) & (wb_dr4["ruwe_2"] < 1.15) & ipd1_ok & ipd2_ok &
    (wb_dr4["parallax_1"].notna()) & (wb_dr4["parallax_2"].notna()) &
    (wb_dr4["tentative_parallax_bias_1"].notna()) & (wb_dr4["tentative_parallax_bias_2"].notna()) &
    (wb_dr4["parallax_error_1"] < 0.15) & (wb_dr4["parallax_error_2"] < 0.15) &
    (wb_dr4["phot_g_mean_mag_2"].between(13.5, 17.8))
].copy()
wb_clean["dplx_raw_uas"] = (wb_clean["parallax_1"] - wb_clean["parallax_2"]) * 1000.0
wb_clean["dplx_corr_uas"] = ((wb_clean["parallax_1"] - wb_clean["tentative_parallax_bias_1"]) -
                             (wb_clean["parallax_2"] - wb_clean["tentative_parallax_bias_2"])) * 1000.0
wb_clean["edplx_uas"] = np.hypot(wb_clean["parallax_error_1"], wb_clean["parallax_error_2"]) * 1000.0
wb_clean = wb_clean[np.abs(wb_clean["dplx_corr_uas"]) < np.maximum(500.0, 8.0 * wb_clean["edplx_uas"])].copy()
wb_clean.to_parquet(os.path.join(dl.DATA_DIR, "prog1b_wide_binary_bright_zp_dr4.parquet"), index=False)

print(f"\n  >>> ULTRA-CLEAN STRICT SINGLE BRIGHT-vs-FAINT DR4 WIDE BINARIES: N = {len(wb_clean)} pairs!", flush=True)
wb_mag_bins = {}
for lo, hi in [(5.0, 7.5), (7.5, 8.5), (8.5, 9.5), (9.5, 10.5), (10.5, 11.5), (11.5, 12.5)]:
    sub = wb_clean[(wb_clean["phot_g_mean_mag_1"] >= lo) & (wb_clean["phot_g_mean_mag_1"] < hi)]
    st_r = robust_mean_se(sub["dplx_raw_uas"], sub["edplx_uas"])
    st_c = robust_mean_se(sub["dplx_corr_uas"], sub["edplx_uas"])
    med_b1 = float(sub["tentative_parallax_bias_1"].median() * 1000.0) if len(sub) else np.nan
    med_b2 = float(sub["tentative_parallax_bias_2"].median() * 1000.0) if len(sub) else np.nan
    wb_mag_bins[f"G1_{lo:.1f}_{hi:.1f}"] = {"raw": st_r, "corr": st_c, "med_bias1_uas": med_b1, "med_bias2_uas": med_b2}
    print(f"    G1 in [{lo:4.1f},{hi:4.1f}): N={st_c['N']:4d} | bias1={med_b1:+5.1f}, bias2={med_b2:+5.1f} | RAW={st_r['wmean']:+6.2f}±{st_r['wmean_se_emp']:.2f} | CORR={st_c['wmean']:+6.2f}±{st_c['wmean_se_emp']:.2f} (med={st_c['med']:+6.2f}±{st_c['med_se']:.2f}) uas", flush=True)

wb_ceph_mag = wb_clean[wb_clean["phot_g_mean_mag_1"].between(6.0, 11.3)]
wb_col_bins = {}
print("\n  Color breakdown inside Cepheid magnitude range G1 in [6.0, 11.3]:", flush=True)
for clo, chi, clbl in [(-0.5, 0.8, "Blue/AF (<0.8)"), (0.8, 1.3, "Solar/G-K (0.8-1.3)"), (1.3, 2.0, "Cepheid/K-Giant (1.3-2.0)"), (2.0, 3.8, "Red/M-Reddened (2.0-3.8)")]:
    sub = wb_ceph_mag[(wb_ceph_mag["bp_rp_1"] >= clo) & (wb_ceph_mag["bp_rp_1"] < chi)]
    st_c = robust_mean_se(sub["dplx_corr_uas"], sub["edplx_uas"])
    st_r = robust_mean_se(sub["dplx_raw_uas"], sub["edplx_uas"])
    wb_col_bins[clbl] = {"raw": st_r, "corr": st_c}
    print(f"    BP-RP1 {clbl:26s}: N={st_c['N']:4d} | RAW={st_r['wmean']:+6.2f}±{st_r['wmean_se_emp']:.2f} | CORR={st_c['wmean']:+6.2f}±{st_c['wmean_se_emp']:.2f} (med={st_c['med']:+6.2f}±{st_c['med_se']:.2f}) uas", flush=True)

wb_shoes_box = wb_clean[(wb_clean["phot_g_mean_mag_1"].between(6.0, 11.3)) & (wb_clean["bp_rp_1"].between(0.9, 2.8))]
st_sb = robust_mean_se(wb_shoes_box["dplx_corr_uas"], wb_shoes_box["edplx_uas"])
st_sb_5p = robust_mean_se(wb_shoes_box[wb_shoes_box["astrometric_params_1"] == 31]["dplx_corr_uas"], wb_shoes_box[wb_shoes_box["astrometric_params_1"] == 31]["edplx_uas"])
st_sb_6p = robust_mean_se(wb_shoes_box[wb_shoes_box["astrometric_params_1"] == 95]["dplx_corr_uas"], wb_shoes_box[wb_shoes_box["astrometric_params_1"] == 95]["edplx_uas"])
st_g2a = robust_mean_se(wb_shoes_box[wb_shoes_box["phot_g_mean_mag_2"].between(13.5, 15.5)]["dplx_corr_uas"], wb_shoes_box[wb_shoes_box["phot_g_mean_mag_2"].between(13.5, 15.5)]["edplx_uas"])
st_g2b = robust_mean_se(wb_shoes_box[wb_shoes_box["phot_g_mean_mag_2"].between(15.5, 17.8)]["dplx_corr_uas"], wb_shoes_box[wb_shoes_box["phot_g_mean_mag_2"].between(15.5, 17.8)]["edplx_uas"])
print(f"\n  >>> EXACT SH0ES-MATCHED BOX (G1 in [6.0,11.3], BP-RP1 in [0.9,2.8]):", flush=True)
print(f"      ALL (N={st_sb['N']}): CORR dplx = {st_sb['wmean']:+6.2f} ± {st_sb['wmean_se_emp']:.2f} uas (med = {st_sb['med']:+6.2f} ± {st_sb['med_se']:.2f})", flush=True)
print(f"      5p  (N={st_sb_5p['N']}): {st_sb_5p['wmean']:+6.2f}±{st_sb_5p['wmean_se_emp']:.2f} | 6p (N={st_sb_6p['N']}): {st_sb_6p['wmean']:+6.2f}±{st_sb_6p['wmean_se_emp']:.2f} uas", flush=True)
print(f"      G2 stability: [13.5,15.5) N={st_g2a['N']} -> {st_g2a['wmean']:+6.2f}±{st_g2a['wmean_se_emp']:.2f} vs [15.5,17.8] N={st_g2b['N']} -> {st_g2b['wmean']:+6.2f}±{st_g2b['wmean_se_emp']:.2f} uas", flush=True)

OUT["probe1b_wide_binaries"] = {
    "N_clean_pairs": int(len(wb_clean)), "mag_bins": wb_mag_bins, "col_bins_G6_11p3": wb_col_bins,
    "shoes_matched_box": {"all": st_sb, "5p": st_sb_5p, "6p": st_sb_6p, "g2_13p5_15p5": st_g2a, "g2_15p5_17p8": st_g2b},
}

# ======================================================================================
# PROBE 1D: ZERO-CEPHEID EXTERNAL BRIGHT-STAR ZP BRIDGE -> SH0ES 74/74 EXTERNAL H0!
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("PROBE 1D: ZERO-CEPHEID EXTERNAL ZP PREDICTION vs SH0ES 74/74 FREE-ZP FIT & EXTERNAL H0", flush=True)
print("=" * 95, flush=True)
sh = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6b_shoes74_remediated_v2.parquet"))
core = sh[(~sh["flag_unrel_edr3"]) & (~sh["flag_outlier_r21"]) & sh["plx_dr4"].notna() & sh["tentative_parallax_bias"].notna()].copy()
all71 = sh[(~sh["flag_outlier_r21"]) & sh["plx_dr4"].notna() & sh["tentative_parallax_bias"].notna()].copy()

wb_xy = wb_clean[["phot_g_mean_mag_1", "bp_rp_1", "dplx_corr_uas", "edplx_uas"]].dropna().reset_index(drop=True)
X_wb = wb_xy[["phot_g_mean_mag_1", "bp_rp_1"]].to_numpy()
zp_qso_val = q_cor["wmean"]; zp_qso_se = q_cor["wmean_se_emp"]

def predict_star_zp_off(g_arr, col_arr, k_nn=80):
    sc = np.array([0.8, 0.5])
    zp_offs, zp_ses = [], []
    for g, col in zip(g_arr, col_arr):
        d2 = np.sum(((X_wb - np.array([g, col])) / sc)**2, axis=1)
        idx = np.argsort(d2)[:min(k_nn, len(wb_xy))]
        sub = wb_xy.iloc[idx]
        st = robust_mean_se(sub["dplx_corr_uas"], sub["edplx_uas"])
        zp_abs = zp_qso_val + st["wmean"]
        zp_offs.append(-zp_abs)
        zp_ses.append(float(np.hypot(zp_qso_se, st["wmean_se_emp"])))
    return np.array(zp_offs), np.array(zp_ses)

zp_abs_box = zp_qso_val + st_sb["wmean"]
zp_abs_box_se = float(np.hypot(zp_qso_se, st_sb["wmean_se_emp"]))
zp_off_pred_box = -zp_abs_box

zp_abs_oc = zp_qso_val + st_oc_red["wmean"]
zp_abs_oc_se = float(np.hypot(zp_qso_se, st_oc_red["wmean_se_emp"]))
zp_off_pred_oc = -zp_abs_oc

zpo_c65, zpe_c65 = predict_star_zp_off(core["phot_g_mean_mag"].to_numpy(), core["bp_rp"].fillna(1.6).to_numpy())
zpo_a71, zpe_a71 = predict_star_zp_off(all71["phot_g_mean_mag"].to_numpy(), all71["bp_rp"].fillna(1.6).to_numpy())

print(f"  QSO faint anchor (N={q_cor['N']}):              zp_QSO       = {zp_qso_val:+6.2f} ± {zp_qso_se:.2f} uas", flush=True)
print(f"  Wide-Binary SH0ES-box (N={st_sb['N']}):        Delta_plx_WB = {st_sb['wmean']:+6.2f} ± {st_sb['wmean_se_emp']:.2f} uas", flush=True)
print(f"  Open-Cluster RED bright (N={st_oc_red['N']}):      Delta_plx_OC = {st_oc_red['wmean']:+6.2f} ± {st_oc_red['wmean_se_emp']:.2f} uas", flush=True)
print(f"  >>> ZERO-CEPHEID PREDICTION (WB+QSO box):    zp_off_pred  = {zp_off_pred_box:+6.2f} ± {zp_abs_box_se:.2f} uas!", flush=True)
print(f"  >>> ZERO-CEPHEID PREDICTION (OC_red+QSO):    zp_off_pred  = {zp_off_pred_oc:+6.2f} ± {zp_abs_oc_se:.2f} uas!", flush=True)
print(f"  >>> ZERO-CEPHEID STAR-BY-STAR MEDIAN (C65):  zp_off_pred  = {np.median(zpo_c65):+6.2f} uas (IQR=[{np.percentile(zpo_c65,25):+.2f},{np.percentile(zpo_c65,75):+.2f}])", flush=True)
print(f"  >>> EMPIRICAL SH0ES FREE-ZP FIT (Step 9B):   Core65 = -12.1 ± 4.5 uas | All71 = -15.7 ± 4.4 uas!", flush=True)
z_ag_c65 = (zp_off_pred_box - (-12.1)) / np.hypot(zp_abs_box_se, 4.5)
z_ag_a71 = (zp_off_pred_box - (-15.7)) / np.hypot(zp_abs_box_se, 4.4)
print(f"  >>> External(WB+QSO) vs SH0ES Agreement: Core65 z = {z_ag_c65:+.2f}σ | All71 z = {z_ag_a71:+.2f}σ!", flush=True)

def fit_ext_abl(df_s, zpo_arr, zpe_sys_uas, label):
    plx_c = (df_s["plx_dr4"] - df_s["tentative_parallax_bias"]).to_numpy(float) + zpo_arr * 1e-3
    eplx = df_s["plx_dr4_e"].to_numpy(float)
    mw = df_s["mW_H"].to_numpy(float); emw = df_s["e_mW_H"].to_numpy(float)
    lp = df_s["logP"].to_numpy(float); feh = df_s["FeH"].fillna(0.0).to_numpy(float)
    bW, ZW = -3.26, -0.17
    def nll(th):
        MW0, dzp, sig_int = th
        if sig_int < 0.0 or sig_int > 0.5 or abs(dzp) > 50.0: return 1e12
        M_i = MW0 + bW * (lp - 1.0) + ZW * feh
        plx_p = 10.0**(0.2 * (M_i - mw + 10.0))
        sig_tot = np.hypot(eplx, 0.460517 * plx_p * np.hypot(emw, sig_int))
        return float(0.5 * np.sum(((plx_c + dzp*1e-3) - plx_p)**2 / sig_tot**2 + np.log(sig_tot**2)) + 0.5 * (dzp / max(zpe_sys_uas, 0.5))**2)
    res = optimize.minimize(nll, [-5.93, 0.0, 0.08], method="Nelder-Mead", options={"maxiter": 3000, "xatol": 1e-6})
    th_h = res.x
    eps = np.array([1e-4, 1e-2, 1e-4])
    H = np.zeros((3, 3)); f0 = nll(th_h)
    for i in range(3):
        for j in range(i, 3):
            ei = np.zeros(3); ei[i] = eps[i]; ej = np.zeros(3); ej[j] = eps[j]
            H[i, j] = H[j, i] = ((nll(th_h+ei) - 2*f0 + nll(th_h-ei))/eps[i]**2) if i==j else ((nll(th_h+ei+ej) - nll(th_h+ei-ej) - nll(th_h-ei+ej) + nll(th_h-ei-ej))/(4*eps[i]*eps[j]))
    se = np.sqrt(np.diag(np.linalg.inv(H)))
    M_f = th_h[0] + bW * (lp - 1.0) + ZW * feh
    plx_pf = 10.0**(0.2 * (M_f - mw + 10.0))
    sig_f = np.hypot(eplx, 0.460517 * plx_pf * np.hypot(emw, 0.07))
    c2_07 = float(np.sum((plx_c - plx_pf)**2 / sig_f**2) / (len(df_s) - 1))
    h0 = 73.24 * 10.0**(0.2 * (th_h[0] + 5.93))
    h0_e = h0 * 0.460517 * se[0]
    print(f"  [{label:46s}] N={len(df_s)}: M_W0={th_h[0]:.4f}±{se[0]:.4f}, resid_dzp={th_h[1]:+.1f}±{se[1]:.1f} uas, sig_int={th_h[2]:.3f}±{se[2]:.3f}, chi2(0.07)/dof={c2_07:.2f} -> H0_MW={h0:.2f}±{h0_e:.2f}", flush=True)
    return {"N": int(len(df_s)), "M_W0": float(th_h[0]), "M_W0_se": float(se[0]), "resid_dzp_uas": float(th_h[1]), "sig_int": float(th_h[2]), "chi2_07_dof": c2_07, "H0_mw": float(h0), "H0_mw_se": float(h0_e)}

OUT["probe1d_external_shoes_h0"] = {
    "zp_off_pred_wb_qso_box": [float(zp_off_pred_box), float(zp_abs_box_se)],
    "zp_off_pred_oc_red_qso": [float(zp_off_pred_oc), float(zp_abs_oc_se)],
    "zp_off_pred_star_by_star_med_core65": float(np.median(zpo_c65)),
    "z_agree_core65": float(z_ag_c65), "z_agree_all71": float(z_ag_a71),
    "core65_ext_box": fit_ext_abl(core, np.full(len(core), zp_off_pred_box), zp_abs_box_se, "Core65 + External Box ZP (WB+QSO)"),
    "all71_ext_box": fit_ext_abl(all71, np.full(len(all71), zp_off_pred_box), zp_abs_box_se, "All71  + External Box ZP (WB+QSO)"),
    "core65_ext_local": fit_ext_abl(core, zpo_c65, float(np.median(zpe_c65)), "Core65 + External Star-by-Star ZP(G,BP-RP)"),
    "all71_ext_local": fit_ext_abl(all71, zpo_a71, float(np.median(zpe_a71)), "All71  + External Star-by-Star ZP(G,BP-RP)"),
}

out_p = os.path.join(dl.RES_DIR, "prog1_bright_zp_crosscalib_h0.json")
with open(out_p, "w") as f:
    json.dump(OUT, f, indent=2)
print(f"\nDONE PROGRAM 1! Saved -> {out_p}", flush=True)
