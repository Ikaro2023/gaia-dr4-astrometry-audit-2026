import os
import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import cKDTree
import sys
sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\scripts")
from gaia_cdn_fast import fetch_ids_fast, get_table_index, fetch_regions_fast

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"

print("="*85)
print("TRACK 3A: ALL 32 VIM CEPHEIDS TRUE 5p (AllSourceAstrometry) vs VIM + HAUSMAN Z")
print("="*85)
cep32 = pd.read_parquet(os.path.join(DATA, "cepheids_vim_complete.parquet"))
ids32 = [int(x) for x in cep32["source_id"].tolist()]
asa32 = fetch_ids_fast("Gaia/gdr4/All-source/AllSourceAstrometry", ids32, columns=[
    "source_id", "parallax", "parallax_error", "ruwe", "astrometric_excess_noise", "blended_transits", "matched_transits"
], max_workers=12)
m32 = cep32.merge(asa32.add_suffix("_5p"), left_on="source_id", right_on="source_id_5p", how="left")
m32["dplx_true_uas"] = (m32["vim_plx"] - m32["parallax_5p"]) * 1000.0
m32["sig_5p_uas"] = m32["parallax_error_5p"] * 1000.0
m32["sig_vim_uas"] = m32["vim_plx_err"] * 1000.0
# Hausman sigma for nested estimators: sqrt(|sig_vim^2 - sig_5p^2|)
m32["sig_hausman_uas"] = np.sqrt(np.maximum(np.abs(m32["sig_vim_uas"]**2 - m32["sig_5p_uas"]**2), 1.0))
m32["z_hausman"] = m32["dplx_true_uas"] / m32["sig_hausman_uas"]
m32["z_5p"] = m32["dplx_true_uas"] / m32["sig_5p_uas"]
m32["d_ln_H0_pct"] = 100.0 * (m32["dplx_true_uas"] / (m32["parallax_5p"] * 1000.0))
m32.to_parquet(os.path.join(DATA, "cepheids_vim32_true5p.parquet"))
print(f"Matched {len(asa32)}/32 VIM Cepheids in AllSourceAstrometry!")
print(f"  Mean dplx (VIM - 5p):   {m32['dplx_true_uas'].mean():+.2f} ± {m32['dplx_true_uas'].sem():.2f} uas (t-test p={stats.ttest_1samp(m32['dplx_true_uas'].dropna(), 0).pvalue:.3f})")
print(f"  Median dplx (VIM - 5p): {m32['dplx_true_uas'].median():+.2f} uas | Median |dplx|: {m32['dplx_true_uas'].abs().median():.2f} uas")
print(f"  Bright RUWE_5p < 1.4 (N={(m32['ruwe_5p']<1.4).sum()}): mean dplx={m32.loc[m32['ruwe_5p']<1.4, 'dplx_true_uas'].mean():+.2f} uas, max |dplx|={m32.loc[m32['ruwe_5p']<1.4, 'dplx_true_uas'].abs().max():.1f} uas")
for col in ["peak_to_peak_g", "bp_rp", "astro_scanangle_sig35", "ruwe_5p", "p_use"]:
    m = m32[col].notna() & m32["dplx_true_uas"].notna()
    r1, p1 = stats.spearmanr(m32.loc[m, col], m32.loc[m, "dplx_true_uas"].abs())
    r2, p2 = stats.spearmanr(m32.loc[m, col], m32.loc[m, "dplx_true_uas"])
    print(f"  Spearman with {col:22s}: |dplx| rho={r1:+.3f} (p={p1:.2e}) | signed rho={r2:+.3f} (p={p2:.2e})")
print("\nTop 12 VIM Cepheids by |dplx_true_uas|:")
print(m32.reindex(m32["dplx_true_uas"].abs().sort_values(ascending=False).index)[["source_id", "phot_g_mean_mag", "p_use", "peak_to_peak_g", "ruwe_5p", "parallax_5p", "vim_plx", "dplx_true_uas", "z_5p", "z_hausman", "d_ln_H0_pct", "astro_scanangle_sig35"]].head(12).to_string(index=False))

print("\n" + "="*85)
print("TRACK 3B: FULL GALACTIC CLASSICAL CEPHEID POPULATION H0 AUDIT (120 ALL-SKY SHARDS)")
print("="*85)
_, cep_files = get_table_index("Gaia/gdr4/Variability/VariCepheid")
uniq_c = sorted(set(x[0] for x in cep_files))
regs_c = uniq_c[::max(1, len(uniq_c)//120)][:120]
df_vc = fetch_regions_fast("Gaia/gdr4/Variability/VariCepheid", regs_c, columns=[
    "source_id", "type_best_classification", "mode_best_classification", "pf", "p1_o", "int_average_g", "peak_to_peak_g"
], max_workers=12)
print(f"Fetched {len(df_vc)} VariCepheid rows from 120 shards. Types: {df_vc['type_best_classification'].value_counts().head(6).to_dict()}")
# Filter Galactic Classical Cepheids (DCEP, G < 14.5 -> removes LMC/SMC at G~15-17!)
dcep = df_vc[(df_vc["type_best_classification"] == "DCEP") & (df_vc["int_average_g"] < 14.5)].copy()
dcep["period"] = dcep["pf"].fillna(dcep["p1_o"])
print(f"Galactic bright DCEP (G < 14.5): N={len(dcep)}")
if len(dcep) > 0:
    dcep_ids = dcep["source_id"].astype(int).tolist()
    gs_d = fetch_ids_fast("Gaia/gdr4/GaiaSource", dcep_ids, columns=[
        "source_id", "ra", "dec", "l", "b", "parallax", "parallax_error", "phot_g_mean_mag", "bp_rp", "ruwe", "astrometric_excess_noise", "non_single_star"
    ], max_workers=12)
    asa_d = fetch_ids_fast("Gaia/gdr4/All-source/AllSourceAstrometry", dcep_ids, columns=[
        "source_id", "parallax", "parallax_error", "ruwe", "astrometric_excess_noise"
    ], max_workers=12)
    m_d = dcep.merge(gs_d, on="source_id", how="inner").merge(asa_d.add_suffix("_5p"), left_on="source_id", right_on="source_id_5p", how="inner")
    # Keep Galactic (parallax > 0.08, i.e., d < 12.5 kpc, |b| or plx_snr > 3)
    m_d = m_d[(m_d["parallax_5p"] > 0.08) & (m_d["parallax_5p"] / m_d["parallax_error_5p"] > 3.0)].copy()
    m_d["dplx_uas"] = (m_d["parallax"] - m_d["parallax_5p"]) * 1000.0
    m_d["is_nss_replaced"] = m_d["dplx_uas"].abs() > 1e-3
    m_d["dist_kpc"] = 1.0 / m_d["parallax_5p"]
    m_d["phys_aen_au"] = m_d["astrometric_excess_noise_5p"] / m_d["parallax_5p"] # mas / mas = AU!
    m_d.to_parquet(os.path.join(DATA, "galactic_dcep_sample120.parquet"))
    n_tot = len(m_d)
    n_nss = int(m_d["is_nss_replaced"].sum())
    print(f"Clean Galactic DCEP (plx>0.08, SNR>3): N={n_tot} | NSS/VIM-replaced parallax: {n_nss} ({100*n_nss/max(n_tot,1):.1f}%)")
    if n_nss > 0:
        sub_n = m_d[m_d["is_nss_replaced"]]
        print(f"  NSS-replaced subset (N={n_nss}): mean dplx={sub_n['dplx_uas'].mean():+.2f}±{sub_n['dplx_uas'].sem():.2f} uas, med={sub_n['dplx_uas'].median():+.2f} uas, med |dplx|={sub_n['dplx_uas'].abs().median():.2f} uas")
        # Population-averaged H0 shift (inverse-variance weighted fractional plx shift across ALL Galactic DCEPs!)
        frac_shift = (m_d["parallax"] - m_d["parallax_5p"]) / m_d["parallax_5p"]
        w = 1.0 / (m_d["parallax_error_5p"] / m_d["parallax_5p"])**2
        mean_frac = np.sum(w * frac_shift) / np.sum(w)
        # Bootstrap SE across stars
        rng = np.random.default_rng(42)
        boots = [np.sum(w[idx]*frac_shift.values[idx])/np.sum(w[idx]) for idx in rng.integers(0, n_tot, size=(2000, n_tot))]
        se_frac = np.std(boots)
        print(f"  POPULATION-WIDE weighted Delta(ln H0) from NSS/VIM replacement: {100*mean_frac:+.3f}% ± {100*se_frac:.3f}% (95% CI: [{100*(mean_frac-1.96*se_frac):+.3f}%, {100*(mean_frac+1.96*se_frac):+.3f}%])")
    # Compare short-period (P < 10d) vs SH0ES long-period (P >= 10d) Cepheids!
    sh = m_d[m_d["period"] < 10.0]; lo = m_d[m_d["period"] >= 10.0]
    print(f"\n  Period split: P < 10d (N={len(sh)}) vs SH0ES P >= 10d (N={len(lo)}):")
    for col in ["ruwe_5p", "astrometric_excess_noise_5p", "phys_aen_au", "dplx_uas"]:
        a = sh[col].dropna(); b = lo[col].dropna()
        if len(a) > 5 and len(b) > 5:
            p_mw = stats.mannwhitneyu(a, b).pvalue
            print(f"    {col:28s}: P<10d med={a.median():.4f} | P>=10d med={b.median():.4f} | MW p={p_mw:.2e}")

print("\n" + "="*85)
print("TRACK 5: GAIA DR4 MEASURING CONVECTION CELLS ON AGB / MIRA LPVs (CLAUDE H5 + CODEX H5!)")
print("="*85)
# Select 18 medium-sized GaiaSource regions (size 30-75 MB -> ~3 MB over HTTP Range!) distributed around sky!
_, gs_files = get_table_index("Gaia/gdr4/GaiaSource")
_, lpv_files = get_table_index("Gaia/gdr4/Variability/VariLongPeriodVariable")
lpv_regs = set(x[0] for x in lpv_files)
# Keep regions with single file and size between 35 MB and 80 MB that exist in both GaiaSource and VariLongPeriodVariable
cand_regs = []
reg_sz = {}
for reg, rel, sz in gs_files:
    reg_sz.setdefault(reg, []).append(sz)
for reg, szs in sorted(reg_sz.items()):
    if len(szs) == 1 and 40_000_000 <= szs[0] <= 90_000_000 and reg in lpv_regs:
        cand_regs.append(reg)
sel_regs = cand_regs[::max(1, len(cand_regs)//14)][:14]
print(f"Selected {len(sel_regs)} sky regions (40-90 MB shards, column-pruned via HTTP Range!) for AGB/Mira LPV vs Matched Control Red Giants...")
lpv_df = fetch_regions_fast("Gaia/gdr4/Variability/VariLongPeriodVariable", sel_regs, max_workers=12)
print(f"Fetched {len(lpv_df)} LPVs in 18 regions! cols={list(lpv_df.columns)}")
gs_lpv_reg = fetch_regions_fast("Gaia/gdr4/GaiaSource", sel_regs, columns=[
    "source_id", "ra", "dec", "parallax", "parallax_error", "phot_g_mean_mag", "bp_rp",
    "ruwe", "astrometric_excess_noise", "astrometric_excess_noise_sig", "ipd_frac_multi_peak", "non_single_star"
], max_workers=12)
print(f"Fetched {len(gs_lpv_reg)} total stars from GaiaSource (8 cols) in 18 regions!")

# Filter bright cool giants (G < 13.5, bp_rp > 1.8, parallax > 0.25 [d < 4 kpc], plx_snr > 5, NSS == 0, ipd_mp <= 2!)
giants = gs_lpv_reg[
    (gs_lpv_reg["phot_g_mean_mag"] < 13.5) &
    (gs_lpv_reg["bp_rp"] > 1.8) &
    (gs_lpv_reg["parallax"] > 0.25) &
    (gs_lpv_reg["parallax"] / gs_lpv_reg["parallax_error"] > 5.0) &
    (gs_lpv_reg["ipd_frac_multi_peak"].fillna(0) <= 2) &
    (gs_lpv_reg["non_single_star"].fillna(0) == 0)
].copy()
giants["M_G"] = giants["phot_g_mean_mag"] + 5.0 * np.log10(giants["parallax"] / 100.0)
giants["dist_kpc"] = 1.0 / giants["parallax"]
# Keep true giants (M_G < 1.5, excludes red dwarfs!)
giants = giants[giants["M_G"] < 1.5].copy()
lpv_ids = set(lpv_df["source_id"].astype(int))
giants["is_lpv"] = giants["source_id"].astype(int).isin(lpv_ids)
# Merge LPV period/amplitude
freq_col = [c for c in lpv_df.columns if "freq" in c.lower()][0] if any("freq" in c.lower() for c in lpv_df.columns) else None
amp_col = [c for c in lpv_df.columns if "amp" in c.lower()][0] if any("amp" in c.lower() for c in lpv_df.columns) else None
merge_c = ["source_id"] + ([freq_col] if freq_col else []) + ([amp_col] if amp_col else [])
giants = giants.merge(lpv_df[merge_c].drop_duplicates("source_id"), on="source_id", how="left")
if freq_col:
    giants["period_d"] = np.where(giants[freq_col] > 0, 1.0 / giants[freq_col], np.nan)

lpvs = giants[giants["is_lpv"]].copy()
ctrls = giants[~giants["is_lpv"]].copy()
print(f"Clean Giants (G<13.5, bp_rp>1.8, M_G<1.5, plx_snr>5, NSS=0): LPVs={len(lpvs)}, Non-var Controls={len(ctrls)}")

if len(lpvs) >= 30 and len(ctrls) >= 100:
    # 1-to-1 nearest-neighbor caliper match in standardized (phot_g_mean_mag, bp_rp, log10(parallax))!
    # Wait: matching on (G, bp_rp, parallax) automatically matches M_G AND distance AND instrumental noise floor!
    X_ctrl = np.column_stack([ctrls["phot_g_mean_mag"]/0.5, ctrls["bp_rp"]/0.2, np.log10(ctrls["parallax"])/0.15])
    X_lpv = np.column_stack([lpvs["phot_g_mean_mag"]/0.5, lpvs["bp_rp"]/0.2, np.log10(lpvs["parallax"])/0.15])
    tree = cKDTree(X_ctrl)
    dists, idxs = tree.query(X_lpv, k=1)
    good_m = dists < 2.0 # tight caliper match!
    lpv_m = lpvs.iloc[good_m].reset_index(drop=True)
    ctrl_m = ctrls.iloc[idxs[good_m]].reset_index(drop=True)
    lpv_m["ctrl_aen"] = ctrl_m["astrometric_excess_noise"].values
    lpv_m["ctrl_ruwe"] = ctrl_m["ruwe"].values
    lpv_m["excess_aen_mas"] = np.sqrt(np.maximum(0.0, lpv_m["astrometric_excess_noise"]**2 - lpv_m["ctrl_aen"]**2))
    # Physical photocentre jitter in AU: l_ph [AU] = excess_aen [mas] / parallax [mas]!
    lpv_m["l_ph_au"] = lpv_m["excess_aen_mas"] / lpv_m["parallax"]
    lpv_m["l_ph_raw_au"] = lpv_m["astrometric_excess_noise"] / lpv_m["parallax"]
    lpv_m["l_ph_ctrl_au"] = lpv_m["ctrl_aen"] / lpv_m["parallax"]
    # Proxy for stellar radius R_proxy ~ 10^(-0.2 * M_G) * (bp_rp)^1.5 (cooler & brighter = bigger R & bigger H_p!)
    lpv_m["log_R_proxy"] = -0.2 * lpv_m["M_G"] + 0.5 * np.log10(np.maximum(lpv_m["bp_rp"], 0.5))
    lpv_m.to_parquet(os.path.join(DATA, "agb_lpv_convection_matched.parquet"))
    ctrl_m.to_parquet(os.path.join(DATA, "agb_ctrl_matched.parquet"))

    print(f"Tight caliper-matched LPV vs Non-var Giant pairs: N={len(lpv_m)}")
    print(f"  LPV median AEN={lpv_m['astrometric_excess_noise'].median():.4f} mas | Control median AEN={lpv_m['ctrl_aen'].median():.4f} mas (Wilcoxon p={stats.wilcoxon(lpv_m['astrometric_excess_noise'], lpv_m['ctrl_aen']).pvalue:.3e})")
    print(f"  LPV median RUWE={lpv_m['ruwe'].median():.4f} | Control median RUWE={lpv_m['ctrl_ruwe'].median():.4f} (Wilcoxon p={stats.wilcoxon(lpv_m['ruwe'], lpv_m['ctrl_ruwe']).pvalue:.3e})")
    print(f"  Physical photocentre jitter l_ph (floor-subtracted): median={lpv_m['l_ph_au'].median():.4f} AU, mean={lpv_m['l_ph_au'].mean():.4f} AU")
    print(f"  Raw l_ph LPV={lpv_m['l_ph_raw_au'].median():.4f} AU vs Control={lpv_m['l_ph_ctrl_au'].median():.4f} AU")

    # Test Scaling Law: l_ph_au vs M_G, bp_rp, period_d, log_R_proxy!
    pos = lpv_m[lpv_m["l_ph_au"] > 0.01].copy()
    print(f"\n  SCALING LAW (N_pos={len(pos)} with l_ph > 0.01 AU):")
    for col in ["M_G", "bp_rp", "log_R_proxy", "period_d", "dist_kpc", "phot_g_mean_mag"]:
        if col in pos.columns:
            m = pos[col].notna()
            if m.sum() > 20:
                rho, p = stats.spearmanr(pos.loc[m, col], pos.loc[m, "l_ph_au"])
                print(f"    Spearman(l_ph_au, {col:16s}): rho={rho:+.4f} (p={p:.3e})")

    # CLAUDE ICP KILL TEST: Does l_ph_au stay INVARIANT across distance shells at fixed (M_G, bp_rp) while angular AEN falls as 1/d?!
    print("\n  CLAUDE DISTANCE-SHELL INVARIANCE TEST (fixed luminosity band -2.5 < M_G < -0.5, bp_rp > 2.5):")
    band = lpv_m[(lpv_m["M_G"] > -2.5) & (lpv_m["M_G"] < -0.5) & (lpv_m["bp_rp"] > 2.5)].copy()
    for d0, d1 in [(0.3, 1.2), (1.2, 2.0), (2.0, 3.0), (3.0, 4.0)]:
        b = band[(band["dist_kpc"] >= d0) & (band["dist_kpc"] < d1)]
        if len(b) >= 10:
            print(f"    d [{d0:.1f}, {d1:.1f}) kpc: N={len(b):4d} | med AEN_LPV={b['astrometric_excess_noise'].median():.4f} mas | med AEN_ctrl={b['ctrl_aen'].median():.4f} mas | med l_ph={b['l_ph_au'].median():.4f} AU | med l_ph_raw={b['l_ph_raw_au'].median():.4f} AU")
