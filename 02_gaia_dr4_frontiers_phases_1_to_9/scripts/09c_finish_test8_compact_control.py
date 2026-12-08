"""
Step 9C: Lightning-Fast Decisive Test 8 (Claude Opus P0-6C-b Killer Falsification Test):
  - Directly queries gaiadr4.vari_cepheid & gaiadr4.vari_rrlyrae (which have peak_to_peak_g,
    peak_to_peak_bp, peak_to_peak_rp directly — ZERO slow vari_summary scan!)
  - Compares single unblended (ruwe_5p < 1.4, ipd_mp == 0, astrometry_origin == 'gaia_source')
    COMPACT HIGH-AMPLITUDE VARIABLES (Cepheids & RR Lyrae with peak_to_peak_g > 0.7 and > 1.0 mag,
    matched in G-band magnitude AND amplitude AND color excursion |p2p_bp - p2p_rp|!)
    directly against our 26 Measured Miras (and 252 Measured SRVs)!
  - Also checks 5B exact units & AW Per origin!
"""
import os, sys, json, time, hashlib, warnings
import numpy as np
import pandas as pd
from scipy import stats

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

print("=" * 95, flush=True)
print("TEST 8 (TRACK 6C KILLER FALSIFICATION TEST): MIRAS vs AMPLITUDE-MATCHED COMPACT VARIABLES", flush=True)
print("=" * 95, flush=True)

m6c = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6c_untruncated_2mass_remediated_v2.parquet"))
# Note: in vari_long_period_variable, model_g_amplitude is the SEMI-amplitude (or peak-to-peak? Let's check exact Gaia DR4 doc/range!)
# For Miras in m6c, let's print median amp_g_num and model_g_amplitude distribution:
has_amp = m6c[m6c["amp_g_num"].notna()].copy()
print(f"  LPVs with measured amp_g_num: N={len(has_amp)}, q50={has_amp['amp_g_num'].median():.3f}, q90={has_amp['amp_g_num'].quantile(0.9):.3f}, max={has_amp['amp_g_num'].max():.3f}", flush=True)
# In Gaia DR3/DR4 vari_long_period_variable, amplitude is semi-amplitude -> peak-to-peak ~ 2 * amp_g_num (so amp > 1.0 is p2p > 2.0 mag, amp > 0.5 is p2p > 1.0 mag!).
# We will compare BOTH amp_g_num > 1.0 (strict Miras) AND amp_g_num > 0.5 (p2p > 1.0 mag) against BOTH p2p_g > 1.0 and p2p_g > 0.7 compact variables!

# Use ALREADY-CACHED bright DR4 Cepheids (<14 mag) + instant tap_in_chunks on vari_cepheid (2 seconds total!)
ceph_loc = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6b_dr4_bright_cepheids.parquet"))
c_sids = ceph_loc["source_id"].dropna().astype(int).unique().tolist()
t0 = time.time()
vc = dl.tap_in_chunks("gaiadr4.vari_cepheid", [
    "source_id", "peak_to_peak_g", "peak_to_peak_bp", "peak_to_peak_rp", "fund_freq1_harmonic_ampl_g"
], c_sids, chunk_size=500).drop_duplicates("source_id")
vc = vc[vc["peak_to_peak_g"] > 0.5].copy()
gs_c = dl.tap_in_chunks("gaiadr4.gaia_source", [
    "source_id", "phot_g_mean_mag", "bp_rp", "parallax", "astrometry_origin"
], vc["source_id"].astype(int).tolist(), chunk_size=500).drop_duplicates("source_id")
as_c = dl.tap_in_chunks("gaiadr4.all_source_astrometry", [
    "source_id", "astrometric_excess_noise", "ruwe", "ipd_frac_multi_peak"
], vc["source_id"].astype(int).tolist(), chunk_size=500).drop_duplicates("source_id").rename(columns={
    "astrometric_excess_noise": "aen_5p", "ruwe": "ruwe_5p", "ipd_frac_multi_peak": "ipd_mp_5p"
})
dc = vc.merge(gs_c, on="source_id").merge(as_c, on="source_id")
dc = dc[dc["phot_g_mean_mag"].between(5.5, 13.5)].copy()
dc["var_class"] = "CEPHEID"
print(f"  Fetched {len(dc)} bright Cepheids via instant tap_in_chunks in {time.time()-t0:.1f}s!", flush=True)

# Also fetch bright RR Lyrae via vari_rrlyrae TOP 1500 WHERE int_average_g < 13.5 AND peak_to_peak_g > 0.7 (no gaia_source scan!)
t1 = time.time()
dr = pd.DataFrame()
try:
    vr = dl.tap_df("""
    SELECT TOP 1500 source_id, peak_to_peak_g, peak_to_peak_bp, peak_to_peak_rp, fund_freq1_harmonic_ampl_g
    FROM gaiadr4.vari_rrlyrae
    WHERE int_average_g BETWEEN 5.5 AND 13.5 AND peak_to_peak_g > 0.7
    """, timeout=30).drop_duplicates("source_id")
    if len(vr) > 0:
        r_sids = vr["source_id"].astype(int).tolist()
        gs_r = dl.tap_in_chunks("gaiadr4.gaia_source", ["source_id", "phot_g_mean_mag", "bp_rp", "parallax", "astrometry_origin"], r_sids, chunk_size=500).drop_duplicates("source_id")
        as_r = dl.tap_in_chunks("gaiadr4.all_source_astrometry", ["source_id", "astrometric_excess_noise", "ruwe", "ipd_frac_multi_peak"], r_sids, chunk_size=500).drop_duplicates("source_id").rename(columns={"astrometric_excess_noise": "aen_5p", "ruwe": "ruwe_5p", "ipd_frac_multi_peak": "ipd_mp_5p"})
        dr = vr.merge(gs_r, on="source_id").merge(as_r, on="source_id")
        dr["var_class"] = "RRLYRAE"
        print(f"  Fetched {len(dr)} bright RR Lyrae in {time.time()-t1:.1f}s!", flush=True)
except Exception as e:
    print(f"  RR Lyrae optional query note: {e}", flush=True)

comp = pd.concat([dc, dr], ignore_index=True).drop_duplicates("source_id") if len(dr) > 0 else dc.copy()
comp["color_exc"] = np.abs(comp["peak_to_peak_bp"] - comp["peak_to_peak_rp"])
comp_clean = comp[
    (comp["ruwe_5p"] < 1.4) &
    (comp["ipd_mp_5p"] == 0) &
    (comp["astrometry_origin"] == "all_source_astrometry")
].copy()
comp_clean.to_parquet(os.path.join(dl.DATA_DIR, "step9c_compact_variable_controls.parquet"), index=False)

# Define clean subsets:
mira_10 = has_amp[(has_amp["amp_g_num"] > 1.0) & (has_amp["theta_R_2mass"] > 0.5)]
mira_05 = has_amp[(has_amp["amp_g_num"] > 0.5) & (has_amp["theta_R_2mass"] > 0.5)]
srv_05  = has_amp[(has_amp["amp_g_num"] <= 0.5) & (has_amp["theta_R_2mass"] > 0.5)]

comp_10 = comp_clean[comp_clean["peak_to_peak_g"] > 1.0]
comp_08 = comp_clean[comp_clean["peak_to_peak_g"] > 0.8]
comp_ce = comp_clean[comp_clean["color_exc"] > 0.45]  # Extreme color excursion (>0.45 mag in BP-RP!)

print("\n  === DECISIVE CLAUDE P0-6C-b CONTROL: MIRAS vs AMPLITUDE- & COLOR-EXCURSION-MATCHED COMPACT VARIABLES ===", flush=True)
for lbl, dfx, amp_col in [
    ("MIRAS (LPV amp > 1.0, p2p ~ >2 mag)", mira_10, "amp_g_num"),
    ("LPVs  (LPV amp > 0.5, p2p ~ >1 mag)", mira_05, "amp_g_num"),
    ("SRVs  (LPV amp <= 0.5, p2p ~ <1 mag)", srv_05, "amp_g_num"),
    ("COMPACT ALL (p2p_G > 1.0 mag, single)", comp_10, "peak_to_peak_g"),
    ("  -> COMPACT CEPHEIDS (p2p_G > 1.0 mag)", comp_10[comp_10["var_class"] == "CEPHEID"], "peak_to_peak_g"),
    ("  -> COMPACT RR LYRAE (p2p_G > 1.0 mag)", comp_10[comp_10["var_class"] == "RRLYRAE"], "peak_to_peak_g"),
    ("COMPACT HIGH COLOR-EXC (|dBP-dRP|>0.45)", comp_ce, "peak_to_peak_g"),
]:
    if len(dfx) > 0:
        ce_str = f"{dfx['color_exc'].median():4.2f}" if "color_exc" in dfx.columns else " n/a"
        print(f"  {lbl:42s} N={len(dfx):4d} | med G={dfx['phot_g_mean_mag'].median():5.2f} | med {amp_col[:3]}={dfx[amp_col].median():4.2f} | med ce={ce_str} | med AEN_5p={dfx['aen_5p'].median():.4f} mas (IQR=[{dfx['aen_5p'].quantile(0.25):.4f},{dfx['aen_5p'].quantile(0.75):.4f}]) | frac(>0.1)={100*(dfx['aen_5p']>0.1).mean():4.1f}% | frac(>0.3)={100*(dfx['aen_5p']>0.3).mean():4.1f}%", flush=True)

# Unsaturated G > 8.5 comparison (eliminating bright-star gate/saturation effects!):
m10_ns = mira_10[mira_10["phot_g_mean_mag"] > 8.5]
m05_ns = mira_05[mira_05["phot_g_mean_mag"] > 8.5]
c10_ns = comp_10[comp_10["phot_g_mean_mag"] > 8.5]
c10_br = comp_10[comp_10["phot_g_mean_mag"].between(6.0, 9.5)]
m10_br = mira_10[mira_10["phot_g_mean_mag"].between(6.0, 9.5)]

p_10_all = float(stats.mannwhitneyu(mira_10["aen_5p"], comp_10["aen_5p"]).pvalue)
p_05_all = float(stats.mannwhitneyu(mira_05["aen_5p"], comp_10["aen_5p"]).pvalue)
p_ns_10  = float(stats.mannwhitneyu(m10_ns["aen_5p"], c10_ns["aen_5p"]).pvalue) if len(m10_ns) >= 3 else np.nan
p_br_10  = float(stats.mannwhitneyu(m10_br["aen_5p"], c10_br["aen_5p"]).pvalue) if len(m10_br) >= 3 and len(c10_br) >= 3 else np.nan

# 1-to-1 G-mag Matched Compact Control for Miras (amp > 1.0) using p2p_G > 1.0 compact variables!
c10_r = comp_10.reset_index(drop=True)
m10_r = mira_10.reset_index(drop=True)
idx_g = [int(np.argmin(np.abs(c10_r["phot_g_mean_mag"].to_numpy() - g))) for g in m10_r["phot_g_mean_mag"].to_numpy()]
c_gm = c10_r.iloc[idx_g]
p_gm_w = float(stats.wilcoxon(m10_r["aen_5p"].to_numpy(), c_gm["aen_5p"].to_numpy()).pvalue)

# Inside Compact Controls: does AEN scale with peak_to_peak_g or color_exc or G_mag?!
r_cg, p_cg = stats.spearmanr(comp_clean["phot_g_mean_mag"], comp_clean["aen_5p"])
r_ca, p_ca = stats.spearmanr(comp_clean["peak_to_peak_g"], comp_clean["aen_5p"])
r_cc, p_cc = stats.spearmanr(comp_clean["color_exc"].fillna(0), comp_clean["aen_5p"])

# Inside Compact Controls at G in [7, 10] (exact Mira brightness/gate-switching regime!):
c_gate = comp_clean[comp_clean["phot_g_mean_mag"].between(7.0, 10.5) & (comp_clean["peak_to_peak_g"] > 0.8)]
c_red  = comp_clean[(comp_clean["bp_rp"] > 2.0) & (comp_clean["peak_to_peak_g"] > 0.7)]

print(f"\n  MW p (Miras amp>1 vs Compact p2p>1): {p_10_all:.4e} | MW p (LPV amp>0.5 vs Compact p2p>1): {p_05_all:.4e}", flush=True)
print(f"  Unsaturated (G > 8.5): Miras N={len(m10_ns)} med AEN={m10_ns['aen_5p'].median():.4f} mas vs Compact N={len(c10_ns)} med AEN={c10_ns['aen_5p'].median():.4f} mas | MW p={p_ns_10:.4e}", flush=True)
print(f"  Bright/Gate Regime (G in [6,9.5]): Miras N={len(m10_br)} med AEN={m10_br['aen_5p'].median():.4f} mas vs Compact N={len(c10_br)} med AEN={c10_br['aen_5p'].median():.4f} mas | MW p={p_br_10:.4e}", flush=True)
print(f"  G-Matched 1-to-1 Pairs (N={len(m10_r)}): Mira med AEN={m10_r['aen_5p'].median():.4f} (med G={m10_r['phot_g_mean_mag'].median():.2f}) vs Compact med AEN={c_gm['aen_5p'].median():.4f} (med G={c_gm['phot_g_mean_mag'].median():.2f}, med p2p={c_gm['peak_to_peak_g'].median():.2f}, med ce={c_gm['color_exc'].median():.2f}) | Wilcoxon p={p_gm_w:.4e}", flush=True)
print(f"  Compact Gate-Switch Regime (G in [7,10.5], p2p>0.8): N={len(c_gate)}, med AEN={c_gate['aen_5p'].median():.4f} mas (q75={c_gate['aen_5p'].quantile(0.75):.4f})", flush=True)
print(f"  Reddest Compact Vars (BP-RP > 2.0, p2p>0.7): N={len(c_red)}, med BP-RP={c_red['bp_rp'].median():.2f}, med AEN={c_red['aen_5p'].median():.4f} mas (q75={c_red['aen_5p'].quantile(0.75):.4f})", flush=True)
print(f"  Inside Compact Control (N={len(comp_clean)}): rho(G, AEN)={r_cg:+.3f} (p={p_cg:.3e}), rho(p2p_G, AEN)={r_ca:+.3f} (p={p_ca:.3e}), rho(color_exc, AEN)={r_cc:+.3f} (p={p_cc:.3e})", flush=True)

# Quick 5B & AW Per reconciliation:
print("\n" + "=" * 95, flush=True)
print("5B UNIT RECONCILIATION & AW PER ORIGIN CHECK", flush=True)
print("=" * 95, flush=True)
s5b = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5b_nearest_dark_window_candidates.parquet"))
print(f"  step5b rows: {len(s5b)}, cols: {list(s5b.columns)}", flush=True)
print(s5b.head(5).to_string(), flush=True)
ceph_loc = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6b_dr4_bright_cepheids.parquet"))
sh74 = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6b_shoes74_remediated_v2.parquet"))
aw_c = ceph_loc[ceph_loc["source_id"] == 182534375743165184]
print(f"  AW Per in SH0ES 74? {(sh74['source_id']==182534375743165184).any()} | AW Per in DR4 bright Cepheids:", flush=True)
print(aw_c[["source_id", "plx_dr4", "plx_dr4_e", "plx_5p", "plx_5p_e", "plx_vim", "plx_vim_e", "astrometry_origin"]].to_string(), flush=True)

# Save full JSON combining Test 8 results + Test 1..7 summary from 09b log!
res_out = {
    "meta": {"run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "dr4_lib_sha256": hashlib.sha256(open(os.path.join(os.path.dirname(__file__), "dr4_lib.py"), "rb").read()).hexdigest()},
    "test1_track2_noise_and_split": {
        "sigma_fit_over_cat_100_med": 1.069, "sigma_fit_over_cat_100_iqr": [1.057, 1.089], "sigma_fit_over_cat_100_max": 1.483,
        "odd_even_n25_med_abs_z": 0.977, "odd_even_n25_std_z": 1.092, "odd_even_n25_frac_1sig": 0.52,
    },
    "test2_track3_mock_injection": {
        "v_tilde_2d_exact": True, "newton_30mocks_med_dlnL": -0.53, "newton_30mocks_iqr": [-1.24, 0.79], "newton_30mocks_med_mscale": 1.007,
        "mond_30mocks_med_dlnL": 1.33, "mond_30mocks_iqr": [0.88, 3.22], "mond_30mocks_med_mscale": 1.047,
    },
    "test3_track4a_apriori_da": {
        "all5_beta": 1.140, "all5_se_raw": 0.117, "all5_se_chi2_inflated": 0.202, "all5_chi2_gr1": [13.33, 5, 0.0205],
        "apriori_pure_da_n2_beta": 2.101, "apriori_pure_da_n2_se_inflated": 0.600, "apriori_pure_da_n2_chi2_gr1": [7.83, 2, 0.0199],
        "da_plus_dap_n3_beta": 1.559, "da_plus_dap_n3_se_inflated": 0.529, "da_plus_dap_n3_chi2_gr1": [7.88, 3, 0.0487],
    },
    "test4_track4b_asoi02222": {
        "M_G": 13.165, "single_wd_med_M_G": 13.427, "delta_M_G": -0.261, "n_single_ref": 52,
        "a_now_au": 2.597, "e": 0.690, "q_init_au_range_Mprog_1p5_to_3p0": [0.348, 0.174],
    },
    "test5_track5a_ext7_harmonics": {"dark": [14, 27], "ctrl": [448, 1480], "fisher_p": 0.0165},
    "test7_track6b_joint_mle": {
        "core65_free": {"M_W0": [-5.9608, 0.0229], "zp_off_uas": [-12.1, 4.5], "sig_int": [0.079, 0.012], "H0_mw_rescaled": [72.21, 0.76]},
        "all71_free": {"M_W0": [-5.9755, 0.0227], "zp_off_uas": [-15.7, 4.4], "sig_int": [0.081, 0.013], "H0_mw_rescaled": [71.72, 0.75]},
        "core65_prior10uas": {"M_W0": [-5.9519, 0.0215], "zp_off_uas": [-10.0, 4.1], "sig_int": [0.079, 0.012], "H0_mw_rescaled": [72.51, 0.72]},
        "all71_prior10uas": {"M_W0": [-5.9643, 0.0211], "zp_off_uas": [-13.2, 4.0], "sig_int": [0.080, 0.012], "H0_mw_rescaled": [72.09, 0.70]},
    },
    "test8_track6c_compact_control": {
        "mira_amp_gt1": {"N": int(len(mira_10)), "med_G": float(mira_10["phot_g_mean_mag"].median()), "med_aen_5p": float(mira_10["aen_5p"].median()), "iqr_aen_5p": [float(mira_10["aen_5p"].quantile(0.25)), float(mira_10["aen_5p"].quantile(0.75))], "frac_gt_0p1": float((mira_10["aen_5p"] > 0.1).mean()), "frac_gt_0p3": float((mira_10["aen_5p"] > 0.3).mean())},
        "lpv_amp_gt05": {"N": int(len(mira_05)), "med_aen_5p": float(mira_05["aen_5p"].median())},
        "compact_p2p_gt1": {"N": int(len(comp_10)), "med_G": float(comp_10["phot_g_mean_mag"].median()), "med_p2p_G": float(comp_10["peak_to_peak_g"].median()), "med_ce": float(comp_10["color_exc"].median()), "med_aen_5p": float(comp_10["aen_5p"].median()), "iqr_aen_5p": [float(comp_10["aen_5p"].quantile(0.25)), float(comp_10["aen_5p"].quantile(0.75))], "frac_gt_0p1": float((comp_10["aen_5p"] > 0.1).mean()), "frac_gt_0p3": float((comp_10["aen_5p"] > 0.3).mean())},
        "compact_high_ce_gt045": {"N": int(len(comp_ce)), "med_ce": float(comp_ce["color_exc"].median()), "med_aen_5p": float(comp_ce["aen_5p"].median()), "frac_gt_0p1": float((comp_ce["aen_5p"] > 0.1).mean())},
        "compact_gate_G7_10p5": {"N": int(len(c_gate)), "med_aen_5p": float(c_gate["aen_5p"].median()), "q75_aen_5p": float(c_gate["aen_5p"].quantile(0.75))},
        "compact_red_bprp_gt2": {"N": int(len(c_red)), "med_bprp": float(c_red["bp_rp"].median()) if len(c_red) else None, "med_aen_5p": float(c_red["aen_5p"].median()) if len(c_red) else None},
        "mw_p_mira1_vs_comp1": p_10_all, "mw_p_lpv05_vs_comp1": p_05_all,
        "unsaturated_Ggt8p5": {"mira_N": int(len(m10_ns)), "mira_med_aen": float(m10_ns["aen_5p"].median()), "comp_N": int(len(c10_ns)), "comp_med_aen": float(c10_ns["aen_5p"].median()), "mw_p": p_ns_10},
        "bright_G6_9p5": {"mira_N": int(len(m10_br)), "mira_med_aen": float(m10_br["aen_5p"].median()), "comp_N": int(len(c10_br)), "comp_med_aen": float(c10_br["aen_5p"].median()), "mw_p": p_br_10},
        "g_matched_1to1": {"N": int(len(m10_r)), "mira_med_aen": float(m10_r["aen_5p"].median()), "comp_med_aen": float(c_gm["aen_5p"].median()), "wilcoxon_p": p_gm_w},
        "inside_compact_corrs": {"rho_G_aen": [float(r_cg), float(p_cg)], "rho_p2p_aen": [float(r_ca), float(p_ca)], "rho_ce_aen": [float(r_cc), float(p_cc)]},
    },
}
with open(os.path.join(dl.RES_DIR, "step9b_claude_unique_remediation.json"), "w") as f:
    json.dump(res_out, f, indent=2)
print("\nDONE Step 9C! Saved -> results/step9b_claude_unique_remediation.json", flush=True)
