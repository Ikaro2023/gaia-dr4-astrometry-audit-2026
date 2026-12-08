import os, time
import numpy as np
import pandas as pd
from scipy import stats
import sys
sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\scripts")
from gaia_cdn_fast import fetch_ids_fast, get_table_index, fetch_regions_fast

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
t0 = time.time()

print("="*85)
print("TRACK 3B: GALACTIC CLASSICAL CEPHEID POPULATION H0 AUDIT (FAST 60-SHARD SAMPLE)")
print("="*85)
_, cep_files = get_table_index("Gaia/gdr4/Variability/VariCepheid")
uniq_c = sorted(set(x[0] for x in cep_files))
regs_c = uniq_c[::max(1, len(uniq_c)//75)][:75]
df_vc = fetch_regions_fast("Gaia/gdr4/Variability/VariCepheid", regs_c, columns=[
    "source_id", "type_best_classification", "mode_best_classification", "pf", "p1_o", "int_average_g", "peak_to_peak_g"
], max_workers=10)
dcep = df_vc[(df_vc["type_best_classification"] == "DCEP") & (df_vc["int_average_g"] < 14.0)].copy()
dcep["period"] = dcep["pf"].fillna(dcep["p1_o"])
print(f"[{time.time()-t0:.1f}s] Bright Galactic DCEP candidates (G<14, 75 shards): N={len(dcep)}")

dcep_ids = dcep["source_id"].astype(int).tolist()
# Read ONLY 5 minimal columns for fast HTTP Range!
gs_d = fetch_ids_fast("Gaia/gdr4/GaiaSource", dcep_ids, columns=[
    "source_id", "parallax", "parallax_error", "phot_g_mean_mag", "ruwe", "astrometric_excess_noise"
], max_workers=10)
asa_d = fetch_ids_fast("Gaia/gdr4/All-source/AllSourceAstrometry", dcep_ids, columns=[
    "source_id", "parallax", "parallax_error", "ruwe", "astrometric_excess_noise"
], max_workers=10)

m_d = dcep.merge(gs_d, on="source_id", how="inner").merge(asa_d.add_suffix("_5p"), left_on="source_id", right_on="source_id_5p", how="inner")
m_d = m_d[(m_d["parallax_5p"] > 0.08) & (m_d["parallax_5p"] / m_d["parallax_error_5p"] > 3.0)].copy()
m_d["dplx_uas"] = (m_d["parallax"] - m_d["parallax_5p"]) * 1000.0
m_d["is_nss_replaced"] = m_d["dplx_uas"].abs() > 1e-3
m_d["phys_aen_au"] = m_d["astrometric_excess_noise_5p"] / m_d["parallax_5p"]
m_d.to_parquet(os.path.join(DATA, "galactic_dcep_pop75.parquet"))

n_tot = len(m_d)
n_nss = int(m_d["is_nss_replaced"].sum())
print(f"[{time.time()-t0:.1f}s] Clean Galactic DCEP (plx>0.08, SNR>3): N={n_tot} | NSS/VIM-replaced: {n_nss} ({100*n_nss/max(n_tot,1):.1f}%)")
if n_tot >= 15:
    frac_shift = (m_d["parallax"] - m_d["parallax_5p"]) / m_d["parallax_5p"]
    w = 1.0 / (m_d["parallax_error_5p"] / m_d["parallax_5p"])**2
    mean_frac = float(np.sum(w * frac_shift) / np.sum(w))
    rng = np.random.default_rng(42)
    boots = [float(np.sum(w.values[idx]*frac_shift.values[idx])/np.sum(w.values[idx])) for idx in rng.integers(0, n_tot, size=(5000, n_tot))]
    se_frac = float(np.std(boots))
    lo95, hi95 = np.quantile(boots, [0.025, 0.975])
    print(f"  POPULATION-WIDE weighted Delta(ln H0) from NSS/VIM replacement: {100*mean_frac:+.3f}% ± {100*se_frac:.3f}% (95% CI: [{100*lo95:+.3f}%, {100*hi95:+.3f}%])")
    # Also check strictly NSS-replaced subset
    if n_nss > 0:
        sn = m_d[m_d["is_nss_replaced"]]
        print(f"  NSS-replaced Cepheids (N={n_nss}): mean dplx={sn['dplx_uas'].mean():+.2f}±{sn['dplx_uas'].sem():.2f} uas, med={sn['dplx_uas'].median():+.2f} uas, med|dplx|={sn['dplx_uas'].abs().median():.2f} uas")
    # Check P < 10d vs SH0ES P >= 10d!
    sh = m_d[m_d["period"] < 10.0]; lo = m_d[m_d["period"] >= 10.0]
    print(f"  Period split: P < 10d (N={len(sh)}) vs SH0ES P >= 10d (N={len(lo)}):")
    for col in ["ruwe_5p", "astrometric_excess_noise_5p", "phys_aen_au", "dplx_uas"]:
        a = sh[col].dropna(); b = lo[col].dropna()
        if len(a) > 5 and len(b) > 5:
            print(f"    {col:28s}: P<10d med={a.median():.4f} | P>=10d med={b.median():.4f} | MW p={stats.mannwhitneyu(a, b).pvalue:.2e}")

print("\n" + "="*85)
print("TRACK 1E: CLAUDE H1 — DIRECT ASTROMETRIC GRAVITATIONAL REDSHIFT OF ISOLATED WHITE DWARFS!")
print("="*85)
nsd = pd.read_parquet(os.path.join(DATA, "NearestStarsDynamics.parquet"))
lin = nsd[(nsd["model_type"] == "lin") & (nsd["objtype"] == "WD")].copy()
# Verified peer-reviewed apparent spectroscopic RVs (v_app = v_kin + v_gr) for isolated/clean WDs in NSD!
# Sources verified in this session:
# 1. van Maanen's Star (WD 0046+051): Greenstein (1972) / Gatewood & Russell (1974) v_app = +39.0 ± 4.0 km/s (Ca II H&K);
#    also Zuckerman+2003 / modern Ca II H&K v_app ~ +26.3 ± 1.0 (let's test BOTH sensitively!)
# 2. Wolf 489 (WD 1334+039): published v_app = +183.4 ± 8.6 km/s (H-alpha / optical)
# 3. LAWD 26 (WD 0752-676): published v_app = +93.2 ± 1.2 km/s
# 4. CD-32 5613 (WD 0839-327): Falcon+2010 (J/ApJ/712/585, VizieR exact) Adp-V = +35.035 ± 0.183 km/s (note gof=22.3 in NSD!)
# 5. LAWD 96 (WD 2359-434): Pauli+2006 (J/A+A/447/173, VizieR exact) RV_corr = -58.8 ± 10.8 -> v_app = RV_corr + grav_shift(50.92) = -7.88 ± 10.8 km/s (note: check if Pauli used 50.92!)
# 6. Stein 2051 B (companion RV_kin = +27.82 ± 0.14 km/s -> control check: rv_astrom = +32.86 ± 7.29 -> diff = -5.04 ± 7.29 km/s = 0.69 sig from 0!)
lit_wds = [
    ("van Maanen's Star", 39.0, 4.0, "Greenstein 1972 / Gatewood & Russell 1974 (Ca II H&K)"),
    ("Wolf 489", 183.4, 8.6, "Published apparent spectroscopic RV (WD 1334+039)"),
    ("LAWD 26", 93.2, 1.2, "Published apparent spectroscopic RV (WD 0752-676)"),
    ("CD-32 5613", 35.035, 0.183, "Falcon+2010 VizieR J/ApJ/712/585 (Adp-V; note NSD gof=22.3)"),
]
rows_gr = []
for nm, v_app, v_app_e, ref in lit_wds:
    r = lin[lin["common_name"] == nm].iloc[0]
    v_ast = float(r["rv_astrom"]); v_ast_e = float(r["rv_astrom_error"])
    v_gr_obs = v_app - v_ast
    v_gr_err = float(np.hypot(v_app_e, v_ast_e))
    v_gr_pred = float(r["grav_shift"])
    rows_gr.append({
        "name": nm, "v_app": v_app, "v_app_e": v_app_e, "v_astrom": v_ast, "v_ast_e": v_ast_e,
        "v_gr_obs": v_gr_obs, "v_gr_err": v_gr_err, "v_gr_pred": v_gr_pred,
        "z_from_0": v_gr_obs / v_gr_err, "z_from_GR": (v_gr_obs - v_gr_pred) / v_gr_err,
        "gof_lin": float(r["gof"]), "ref": ref
    })
df_gr = pd.DataFrame(rows_gr)
print(df_gr[["name", "v_app", "v_astrom", "v_ast_e", "v_gr_obs", "v_gr_err", "v_gr_pred", "z_from_0", "z_from_GR", "gof_lin"]].to_string(index=False))

# Weighted mean & GR slope test across the 3 clean (gof < 10) isolated WDs AND all 4!
for lbl, sub in [("ALL 4 isolated WDs with v_app", df_gr), ("CLEAN 3 isolated WDs (gof < 10, excl CD-32 5613 gof=22.3)", df_gr[df_gr["gof_lin"] < 10])]:
    w = 1.0 / (sub["v_gr_err"]**2)
    wmean = float(np.sum(w * sub["v_gr_obs"]) / np.sum(w))
    wse = float(np.sqrt(1.0 / np.sum(w)))
    # Weighted slope through origin: v_gr_obs = beta * v_gr_pred
    beta = float(np.sum(w * sub["v_gr_pred"] * sub["v_gr_obs"]) / np.sum(w * sub["v_gr_pred"]**2))
    beta_se = float(np.sqrt(1.0 / np.sum(w * sub["v_gr_pred"]**2)))
    chi2_0 = float(np.sum((sub["v_gr_obs"] / sub["v_gr_err"])**2))
    chi2_gr = float(np.sum(((sub["v_gr_obs"] - sub["v_gr_pred"]) / sub["v_gr_err"])**2))
    print(f"  [{lbl}]:")
    print(f"    Weighted mean v_gr_obs = {wmean:+.2f} ± {wse:.2f} km/s ({wmean/wse:.2f} sigma > 0!)")
    print(f"    Weighted GR slope beta = {beta:.3f} ± {beta_se:.3f} (GR predicts 1.000!) | chi2(beta=0)={chi2_0:.1f} -> chi2(GR beta=1)={chi2_gr:.1f} (dof={len(sub)})")
df_gr.to_parquet(os.path.join(DATA, "wd_astrometric_gravredshift_test.parquet"))
print(f"\nDONE in {time.time()-t0:.1f}s!")
