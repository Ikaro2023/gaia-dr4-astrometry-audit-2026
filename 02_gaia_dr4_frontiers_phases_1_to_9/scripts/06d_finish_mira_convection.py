"""
Step 6D (5-second finish of Part 6C — Nearby <500 pc Mira & RSG Giant Convection-Cell Scaling Law!):
Uses the 794 SIMBAD+ARI Gaia DR4 nearby (<500 pc) Miras/AGBs/RSGs + local `fullsky_q25_dr4_d250_rv.parquet`
matched non-variable red controls (`G < 11.5, BP-RP > 1.8`) for exact G-band instrumental AEN floor!
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy import stats
from scipy.interpolate import interp1d

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# 1. Fetch the 794 nearby (<500 pc) Miras/LPVs/AGBs/RSGs via 2s SIMBAD+ARI
q_sim_lpv = """
SELECT TOP 3000 b.main_id, b.otype_txt, b.sp_type, b.ra, b.dec, b.plx_value, i.id AS gaia_id
FROM basic AS b
JOIN ident AS i ON b.oid = i.oidref
WHERE b.plx_value > 2.0 AND b.plx_err > 0 AND (b.plx_value / b.plx_err) > 8
  AND b.otype IN ('Mi*', 'LP*', 'AB*', 'C*', 'S*', 's*r')
  AND i.id LIKE 'Gaia DR3 %'
"""
sim_lpv = dl.simbad_tap_df(q_sim_lpv, timeout=45).drop_duplicates("gaia_id")
sim_lpv["source_id"] = pd.to_numeric(sim_lpv["gaia_id"].str.replace("Gaia DR3 ", "", regex=False), errors="coerce").astype("Int64")
sim_lpv = sim_lpv.dropna(subset=["source_id"]).drop_duplicates("source_id")
lpv_sids = sim_lpv["source_id"].astype(int).tolist()

lpv_gs = dl.tap_in_chunks(
    "gaiadr4.gaia_source",
    ["source_id", "ra", "dec", "parallax", "parallax_error", "phot_g_mean_mag", "bp_rp", "ag", "ebpminrp",
     "teff", "logg", "ruwe", "astrometric_excess_noise", "astrometry_origin", "ipd_frac_multi_peak"],
    lpv_sids, chunk_size=400
).drop_duplicates("source_id")
lpv_v = dl.tap_in_chunks("gaiadr4.vari_long_period_variable", ["source_id", "model_g_amplitude", "model_phot_frequency", "score_lpv", "chemical_type"], lpv_sids, chunk_size=400).drop_duplicates("source_id")
lpv_asa = dl.tap_in_chunks("gaiadr4.all_source_astrometry", ["source_id", "astrometric_excess_noise", "ruwe", "ipd_frac_multi_peak"], lpv_sids, chunk_size=400).drop_duplicates("source_id")

lpvs = lpv_gs.merge(sim_lpv[["source_id", "main_id", "otype_txt", "sp_type"]], on="source_id", how="left")
lpvs = lpvs.merge(lpv_v, on="source_id", how="left")
lpvs = lpvs.merge(lpv_asa.rename(columns={"astrometric_excess_noise": "aen_5p", "ruwe": "ruwe_5p", "ipd_frac_multi_peak": "ipd_mp_5p"}), on="source_id", how="left")
lpvs["ipd_frac_multi_peak"] = lpvs["ipd_mp_5p"].fillna(lpvs["ipd_frac_multi_peak"])
lpvs = lpvs[(lpvs["parallax"] > 2.0) & (lpvs["parallax"]/lpvs["parallax_error"] > 8.0) & (lpvs["phot_g_mean_mag"] < 11.5) & (lpvs["bp_rp"] > 2.0)].copy()

# 2. Local matched non-variable red controls from fullsky_q25_dr4_d250_rv.parquet (25% full sky <250 pc on disk!)
loc = pd.read_parquet(os.path.join(dl.DATA_DIR, "fullsky_q25_dr4_d250_rv.parquet"))
loc_red = loc[(loc["phot_g_mean_mag"].between(4.5, 11.5)) & (loc["bp_rp"].between(1.5, 4.5)) & (loc["parallax"] > 2.0) &
              (loc["phot_variable_flag"] == "NON_VARIABLE") & (loc["astrometry_origin"] == "all_source_astrometry") &
              (~loc["source_id"].isin(set(lpvs["source_id"])))].copy()
# Sample up to 1,200 across G bins & verify aen_5p / ipd_mp via ARI TAP!
loc_red = loc_red.sample(n=min(1200, len(loc_red)), random_state=42)
loc_sids = loc_red["source_id"].astype(int).tolist()
loc_asa = dl.tap_in_chunks("gaiadr4.all_source_astrometry", ["source_id", "astrometric_excess_noise", "ruwe", "ipd_frac_multi_peak"], loc_sids, chunk_size=500).drop_duplicates("source_id")
ctrls = loc_red[["source_id", "parallax", "phot_g_mean_mag", "bp_rp", "teff"]].merge(
    loc_asa.rename(columns={"astrometric_excess_noise": "aen_5p", "ruwe": "ruwe_5p"}), on="source_id", how="inner"
)
ctrls = ctrls[ctrls["ipd_frac_multi_peak"].fillna(0) == 0].copy()
print(f"Loaded {len(lpvs)} nearby (<500 pc) Miras/AGBs/RSGs AND {len(ctrls)} unblended matched NON_VARIABLE red controls (BP-RP>2.0: {(ctrls['bp_rp']>2.0).sum()})!", flush=True)

# 3. Exact G-band instrumental AEN floor from matched non-variable red controls!
g_bins = np.linspace(4.5, 11.5, 11)
ctrl_floor_g, ctrl_floor_aen = [], []
for i in range(len(g_bins)-1):
    sub_c = ctrls[ctrls["phot_g_mean_mag"].between(g_bins[i], g_bins[i+1])]
    if len(sub_c) >= 5:
        ctrl_floor_g.append(0.5*(g_bins[i]+g_bins[i+1]))
        ctrl_floor_aen.append(float(sub_c["aen_5p"].median()))
floor_fn = interp1d(ctrl_floor_g, ctrl_floor_aen, bounds_error=False, fill_value=(ctrl_floor_aen[0], ctrl_floor_aen[-1]))
print(f"Non-variable red control AEN floor (G=4.5..11.5, N={len(ctrls)}): min={min(ctrl_floor_aen):.4f}, med={np.median(ctrl_floor_aen):.4f}, max={max(ctrl_floor_aen):.4f} mas", flush=True)

lpvs["d_pc"] = 1000.0 / lpvs["parallax"]
lpvs["aen_floor"] = floor_fn(lpvs["phot_g_mean_mag"].to_numpy())
lpvs["sigma_theta_mas"] = np.sqrt(np.maximum(0.0, lpvs["aen_5p"]**2 - lpvs["aen_floor"]**2))
lpvs["sigma_c_au"] = lpvs["sigma_theta_mas"] / lpvs["parallax"]

bprp = lpvs["bp_rp"].to_numpy()
teff_est = np.where(lpvs["teff"].notna() & (lpvs["teff"] > 2200) & (lpvs["teff"] < 5000),
                    lpvs["teff"].fillna(3200.0), np.clip(4400.0 - 380.0*(bprp - 1.5), 2400.0, 4200.0))
lpvs["teff_use"] = teff_est
ag_u = lpvs["ag"].fillna(0.0).clip(0.0, 2.5)
mg0 = lpvs["phot_g_mean_mag"] - ag_u + 5.0 * np.log10(lpvs["parallax"] / 100.0)
bc_g = -0.20 - 0.65 * np.maximum(0.0, bprp - 1.5) - 0.14 * np.maximum(0.0, bprp - 2.5)**2
L_lsun = 10.0 ** (-0.4 * (mg0 + bc_g - 4.74))
R_rsun = np.sqrt(L_lsun) * ((5772.0 / teff_est) ** 2)
lpvs["R_au"] = R_rsun * 0.00465047
lpvs["theta_R_mas"] = lpvs["R_au"] * lpvs["parallax"]
lpvs["sigma_c_over_R"] = lpvs["sigma_c_au"] / np.maximum(lpvs["R_au"], 1e-6)
lpvs["Hp_proxy"] = (teff_est / 3200.0) * (lpvs["R_au"] ** 2)
def first_float(val):
    if pd.isna(val): return np.nan
    s = str(val).strip().strip("{}[]")
    if not s: return np.nan
    try:
        return float(s.split(",")[0])
    except Exception:
        return np.nan

lpvs["amp_g_num"] = lpvs["model_g_amplitude"].apply(first_float)
lpvs["freq_num"]  = lpvs["model_phot_frequency"].apply(first_float)
lpvs["model_g_amplitude"] = lpvs["amp_g_num"]
lpvs["period_d"] = np.where(lpvs["freq_num"] > 0, 1.0 / lpvs["freq_num"], np.nan)

# Also compute matched G-bin comparison (G in 5.5..11.5 & BP-RP in 2.0..4.5) so G-distribution matches!
lpv_m = lpvs[(lpvs["phot_g_mean_mag"].between(5.5, 11.5)) & (lpvs["bp_rp"].between(2.0, 4.5))]
ctr_m = ctrls[(ctrls["phot_g_mean_mag"].between(5.5, 11.5)) & (ctrls["bp_rp"].between(2.0, 4.5))]
p_vs_ctrl = float(stats.mannwhitneyu(lpv_m["aen_5p"].dropna(), ctr_m["aen_5p"].dropna(), alternative="greater").pvalue)

m_c = (
    (lpvs["astrometry_origin"] == "all_source_astrometry") &
    (lpvs["ipd_frac_multi_peak"].fillna(0) == 0) &
    (lpvs["R_au"].between(0.3, 12.0)) &
    (lpvs["theta_R_mas"] > 0.5) &
    (lpvs["sigma_theta_mas"] > 0.05) &
    (lpvs["aen_5p"] > 1.5 * lpvs["aen_floor"])
)
cc = lpvs[m_c].copy()
lpvs.to_parquet(os.path.join(dl.DATA_DIR, "step6c_nearby_mira_convection_all500pc.parquet"), index=False)

print(f"\n>>> NEARBY (<500 pc) LPV/MIRA vs MATCHED NON-VARIABLE RED CONTROLS (G=5.5..11.5, BP-RP=2.0..4.5):", flush=True)
print(f"    LPV median AEN = {lpv_m['aen_5p'].median():.4f} mas (N={len(lpv_m)}) vs Control median AEN = {ctr_m['aen_5p'].median():.4f} mas (N={len(ctr_m)}) -> MW p = {p_vs_ctrl:.3e}!", flush=True)
print(f"    Resolved above-floor nearby Miras/AGB (theta_R > 0.5 mas, AEN > 1.5*floor, ipd=0): N = {len(cc)}", flush=True)
print(f"    >>> Chiavassa+2018 Photocentre Ratio sigma_c / R_star: median = {cc['sigma_c_over_R'].median()*100:.2f}%, IQR = [{cc['sigma_c_over_R'].quantile(0.25)*100:.2f}%, {cc['sigma_c_over_R'].quantile(0.75)*100:.2f}%] (3D RHD: 5-11%!)", flush=True)

# 1) PURE ANGULAR TEST (ZERO d-tautology!)
sl_ang, _, r_ang, p_ang, se_ang = stats.linregress(np.log10(cc["theta_R_mas"]), np.log10(cc["sigma_theta_mas"]))
rho_ang, prho_ang = stats.spearmanr(cc["theta_R_mas"], cc["sigma_theta_mas"])
lth = np.log10(cc["theta_R_mas"].to_numpy()); ls = np.log10(cc["sigma_theta_mas"].to_numpy())
lg = cc["phot_g_mean_mag"].to_numpy(); lc = cc["bp_rp"].to_numpy()
Xa = np.column_stack([np.ones_like(lth), lth, lg, lc])
ba = np.linalg.lstsq(Xa, ls, rcond=None)[0]
sea = np.sqrt(np.diag((np.sum((ls - Xa @ ba)**2)/(len(ls)-4)) * np.linalg.inv(Xa.T @ Xa)))
print(f"    >>> PURE ANGULAR TEST (zero d-tautology!): log(sigma_theta) vs log(theta_R): slope = {sl_ang:.3f} ± {se_ang:.3f}, r = {r_ang:.3f} (p = {p_ang:.3e}), Spearman rho = {rho_ang:.3f} (p = {prho_ang:.3e})!", flush=True)
print(f"        Controlling for (G_mag, BP-RP): slope(theta_R) = {ba[1]:.3f} ± {sea[1]:.3f} (t = {ba[1]/sea[1]:+.2f}σ) | gamma(G) = {ba[2]:+.3f}±{sea[2]:.3f} | delta(BP-RP) = {ba[3]:+.3f}±{sea[3]:.3f}!", flush=True)

# 2) JOINT DISTANCE-INVARIANCE ICP + H_p / R_star SCALING!
lx = np.log10(cc["Hp_proxy"].to_numpy()); ld = np.log10(cc["d_pc"].to_numpy()); ly = np.log10(cc["sigma_c_au"].to_numpy())
lr = np.log10(cc["R_au"].to_numpy())
Xd = np.column_stack([np.ones_like(lx), lx, ld])
bd = np.linalg.lstsq(Xd, ly, rcond=None)[0]
sed = np.sqrt(np.diag((np.sum((ly - Xd @ bd)**2)/(len(ly)-3)) * np.linalg.inv(Xd.T @ Xd)))
Xr = np.column_stack([np.ones_like(lr), lr, ld, lg])
br = np.linalg.lstsq(Xr, ly, rcond=None)[0]
ser = np.sqrt(np.diag((np.sum((ly - Xr @ br)**2)/(len(ly)-4)) * np.linalg.inv(Xr.T @ Xr)))
print(f"    >>> CHIAVASSA+18 SCALING + DISTANCE ICP (log sigma_c vs log H_p + log d):", flush=True)
print(f"        alpha(H_p) = {bd[1]:.3f} ± {sed[1]:.3f} | beta(dist) = {bd[2]:+.3f} ± {sed[2]:.3f} (ideal ICP: beta_dist = 0!)", flush=True)
print(f"        Controlling for G_mag: alpha(R) = {br[1]:.3f} ± {ser[1]:.3f} | beta(dist) = {br[2]:+.3f} ± {ser[2]:.3f} | gamma(G) = {br[3]:+.3f} ± {ser[3]:.3f}", flush=True)

# 3) Stratify Miras (amp_G > 1.0) vs SRVs (amp_G <= 1.0) AND test correlation with model_g_amplitude & chemical_type (O vs C)!
miras = cc[cc["model_g_amplitude"].fillna(0) > 1.0]
srvs  = cc[cc["model_g_amplitude"].fillna(0) <= 1.0]
p_ms = float(stats.mannwhitneyu(miras["sigma_c_over_R"], srvs["sigma_c_over_R"]).pvalue) if len(miras)>=5 and len(srvs)>=5 else np.nan
p_mc = float(stats.mannwhitneyu(miras["sigma_c_au"], srvs["sigma_c_au"]).pvalue) if len(miras)>=5 and len(srvs)>=5 else np.nan
print(f"    >>> Miras (amp_G > 1.0, N={len(miras)}): med sigma_c/R = {miras['sigma_c_over_R'].median()*100:.2f}%, med sigma_c = {miras['sigma_c_au'].median():.3f} AU, med AEN = {miras['aen_5p'].median():.3f} mas", flush=True)
print(f"    >>> SRVs  (amp_G <= 1.0, N={len(srvs)}): med sigma_c/R = {srvs['sigma_c_over_R'].median()*100:.2f}%, med sigma_c = {srvs['sigma_c_au'].median():.3f} AU, med AEN = {srvs['aen_5p'].median():.3f} mas (p_ratio={p_ms:.3g}, p_au={p_mc:.3g})", flush=True)

# Check top 8 largest angular-radius resolved Miras/RSGs in our sample!
print("\n    >>> TOP 10 NEARBY RESOLVED MIRAS / AGB / RSGs BY ANGULAR RADIUS theta_R:", flush=True)
print(cc.sort_values("theta_R_mas", ascending=False).head(10)[["main_id", "otype_txt", "d_pc", "phot_g_mean_mag", "bp_rp", "R_au", "theta_R_mas", "aen_5p", "sigma_theta_mas", "sigma_c_over_R", "model_g_amplitude"]].to_string(), flush=True)

conv_summary = {
    "N_all_lpv": int(len(lpvs)), "N_ctrl": int(len(ctrls)), "N_resolved_clean": int(len(cc)),
    "lpv_med_aen_mas": float(lpv_m["aen_5p"].median()), "ctrl_med_aen_mas": float(ctr_m["aen_5p"].median()),
    "p_lpv_vs_ctrl": p_vs_ctrl,
    "sigma_c_over_R_med_pct": float(cc["sigma_c_over_R"].median() * 100.0),
    "sigma_c_over_R_iqr_pct": [float(cc["sigma_c_over_R"].quantile(0.25)*100), float(cc["sigma_c_over_R"].quantile(0.75)*100)],
    "pure_angular_slope": [float(sl_ang), float(se_ang), float(r_ang), float(p_ang)],
    "pure_angular_spearman": [float(rho_ang), float(prho_ang)],
    "pure_angular_ctrl_G_color": [float(ba[1]), float(sea[1]), float(ba[2]), float(sea[2]), float(ba[3]), float(sea[3])],
    "hp_scaling_alpha": [float(bd[1]), float(sed[1])],
    "dist_icp_beta": [float(bd[2]), float(sed[2])],
    "r_scaling_ctrl_G": [float(br[1]), float(ser[1]), float(br[2]), float(ser[2]), float(br[3]), float(ser[3])],
    "mira_vs_srv": {"n_mira": int(len(miras)), "mira_med_pct": float(miras["sigma_c_over_R"].median()*100) if len(miras) else np.nan,
                    "n_srv": int(len(srvs)), "srv_med_pct": float(srvs["sigma_c_over_R"].median()*100) if len(srvs) else np.nan,
                    "p_ratio": p_ms, "p_au": p_mc},
}
# Update step6c_all_polish_summary.json cleanly!
p6_path = os.path.join(dl.RES_DIR, "step6c_all_polish_summary.json")
with open(p6_path, "r") as fp:
    p6 = json.load(fp)
p6["mira_convection"] = conv_summary
with open(p6_path, "w") as fp:
    json.dump(p6, fp, indent=2)
print("\nDONE Step 6D Mira Convection!", flush=True)
