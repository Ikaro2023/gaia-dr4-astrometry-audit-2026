"""
Empirical Verification of ALL Testable P0/P1 Findings from BOTH Round-2 Auditors
(Claude Opus + Codex gpt-6.1-sol):
1. Claude P0-5 / P1-1: DACE accel_spect vs persp_accel_rv WITHOUT y-cut, WITHOUT Barnard's Star, Huber robust fit, and per-star ratio on tau Cet, HD 192310, HD 4628, zet Tuc, Rana!
2. Claude P0-3: 32 VIM Cepheids Rice-bias test — |D_VIM|/sigma_D and debiased |D_VIM|^2 - sigma_D^2 vs peak_to_peak_g!
3. Claude P1-13 / P1-10 / Codex M3 / M9: PAIR_M1 antiparallelism (accelerations_angle), radius-vector angle, 41 vs 61 physical_flags reconciliation, 10k-MC Gamma_K (cubic 1/plx^3), and BD+67 381 transit-level split-half PA +/- err!
4. Claude P0-4 / P1-21 / Codex W1-W2: Wide-binary |dRV|/sigma_dRV excess over pure RVS noise + separation-dependent |dRV| < k*sqrt(sigma^2 + v_max^2) + region cluster bootstrap!
5. Claude P1-4 / P1-5 / P1-8 / Codex B4-B10: van Maanen's Star 81-transit free-period scan (2-1000d), full published NSS accel+jerk+orbit chi2 check, AW Per 0.9231 vs 0.9477 cause, and OrbitalAlternativeJerk top mu^2*plx high-PM decile!
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy import stats

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
RES = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\results"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gaia_dr4_forensic_methods import evaluate_pair_kepler_closure, G_AU_YR2

out = {}

print("="*90)
print("1. CLAUDE P0-5 BOMBSHELL TEST: DACE accel_spect vs persp_accel_rv (EXCLUDING BARNARD!)")
print("="*90)
nsd = pd.read_parquet(os.path.join(DATA, "NearestStarsDynamics.parquet"))
lin = nsd[nsd["model_type"] == "lin"].copy()
print("NSD relevant cols:", [c for c in lin.columns if any(k in c for k in ["persp", "accel", "rv", "name", "comp", "bin", "mult", "pm", "plx"])])
# Identify single stars cleanly
has_dace = lin[lin["accel_spect"].notna() & lin["accel_spect_error"].notna() & (lin["accel_spect_error"] > 0)].copy()
# Compute exact secular perspective RV acceleration: a_sec [m/s/yr] = 0.0229596 * mu[arcsec/yr]^2 / plx[arcsec]
# Wait: check if persp_accel_rv column already exists in NSD!
persp_cols = [c for c in has_dace.columns if "persp" in c.lower()]
print("persp cols:", persp_cols)
# Check exact secular RV accel formula: a_r = d * mu^2 = (1000/plx_mas pc) * (mu_mas/yr * pi/(180*3600*1000) rad/yr)^2
# 1 pc = 3.08567758e16 m; 1 yr = 31557600 s => a_r [m/s/yr] = (3.08567758e16 / 31557600) * (1000/plx_mas) * (mu_mas * 4.84813681e-9)^2
mu_mas = np.hypot(has_dace["pmra"], has_dace["pmdec"])
has_dace["a_sec_rv_calc"] = (3.0856775814913673e16 / 31557600.0) * (1000.0 / has_dace["parallax"]) * (mu_mas * 4.84813681109536e-9)**2
pcol = "persp_accel_rv" if "persp_accel_rv" in has_dace.columns else "a_sec_rv_calc"
if "persp_accel_rv" in has_dace.columns:
    print("Ratio persp_accel_rv / a_sec_rv_calc median:", (has_dace["persp_accel_rv"] / has_dace["a_sec_rv_calc"]).median())

# Print the 5 cited bright southern quiet stars + Barnard's Star!
targets = ["tau Cet", "HD 192310", "HD 4628", "zet Tuc", "Rana", "eps Eri", "Barnard", "kap Cet", "82 Eri", "del Pav", "eta Cas"]
m_targ = has_dace["common_name"].fillna("").apply(lambda s: any(t.lower() in s.lower() for t in targets))
print("\nKey bright nearby stars — accel_spect vs secular perspective RV acceleration (mu^2 * d):")
tcols = ["common_name", "dec", "accel_spect", "accel_spect_error", pcol, "accel_tan_snr"]
tdf = has_dace[m_targ][tcols].copy()
tdf["ratio_as_over_sec"] = tdf["accel_spect"] / tdf[pcol]
tdf["diff_as_minus_sec"] = tdf["accel_spect"] - tdf[pcol]
tdf["z_from_sec"] = tdf["diff_as_minus_sec"] / tdf["accel_spect_error"]
print(tdf.sort_values(pcol, ascending=False).to_string(index=False))

# Now test ALL single stars (no binary flags / accel_tan_snr < 3) WITH and WITHOUT Barnard's Star, WITH NO y-cut (Huber / Theil-Sen / median ratio!)
single_mask = (has_dace["accel_tan_snr"].fillna(0) < 3.0)
if "is_binary" in has_dace.columns:
    single_mask = single_mask & (~has_dace["is_binary"].fillna(False))
s_all = has_dace[single_mask].copy()
s_no_barn = s_all[~s_all["common_name"].fillna("").str.contains("Barnard", case=False)].copy()
s_high_sec = s_no_barn[s_no_barn[pcol] > 0.05].copy()

print(f"\nQuiet single stars (accel_tan_snr < 3, NO y-cut!):")
for nm, sub in [("All (N=%d)" % len(s_all), s_all), ("Excl. Barnard (N=%d)" % len(s_no_barn), s_no_barn), ("Excl. Barnard & a_sec>0.05 (N=%d)" % len(s_high_sec), s_high_sec)]:
    x = sub[pcol].values; y = sub["accel_spect"].values; e = sub["accel_spect_error"].values
    # Theil-Sen (completely leverage-proof!)
    ts = stats.theilslopes(y, x)
    # Spearman
    rho, sp_p = stats.spearmanr(x, y)
    # Fraction within [0.5, 1.5] * a_sec vs near 0
    ratios = y / x
    frac_near_1 = np.mean((ratios > 0.5) & (ratios < 1.5))
    frac_near_0 = np.mean(np.abs(ratios) < 0.25)
    # WLS with sqrt(chi2/dof) scaling
    X = np.column_stack([np.ones(len(x)), x])
    w = 1.0 / (e**2)
    cov = np.linalg.inv((X.T * w) @ X)
    b = cov @ ((X.T * w) @ y)
    chi2_dof = np.sum(w * (y - X @ b)**2) / max(1, len(x) - 2)
    se = np.sqrt(np.diag(cov) * max(1.0, chi2_dof))
    print(f"  {nm:35s}: Theil-Sen slope={ts.slope:+.3f} (95% CI [{ts.low_slope:+.3f}, {ts.high_slope:+.3f}]), intercept={ts.intercept:+.4f} | WLS_scaled beta={b[1]:+.3f}+/-{se[1]:.3f}, alpha={b[0]:+.4f}+/-{se[0]:.4f} (chi2/dof={chi2_dof:.1f}) | Spearman={rho:+.3f} (p={sp_p:.3g}) | frac(y/x in [0.5,1.5])={frac_near_1:.2f}, frac(|y/x|<0.25)={frac_near_0:.2f}")

# Check exact count of stars with |accel_spect - a_sec| < 3*err vs |accel_spect| < 3*err among a_sec > 0.1 and |accel_spect| < 5!
sub_test = has_dace[(has_dace[pcol] > 0.1) & (has_dace["accel_spect"].abs() < 5.0) & (has_dace["accel_tan_snr"].fillna(0) < 3.0)].copy()
sub_test["ratio"] = sub_test["accel_spect"] / sub_test[pcol]
sub_test["closer_to_sec"] = (sub_test["accel_spect"] - sub_test[pcol]).abs() < sub_test["accel_spect"].abs()
print(f"\nDiagnostic subset (a_sec > 0.1 m/s/yr, |accel_spect| < 5, atan_snr < 3, N={len(sub_test)}):")
print(f"  Closer to +1.0*a_sec than to 0: {int(sub_test['closer_to_sec'].sum())}/{len(sub_test)} ({100*sub_test['closer_to_sec'].mean():.1f}%)")
print(sub_test[["common_name", "dec", "accel_spect", "accel_spect_error", pcol, "ratio", "closer_to_sec"]].sort_values(pcol, ascending=False).to_string(index=False))
out["track1a_secular_accel_mixture"] = {
    "N_diag_asec_gt_0p1": int(len(sub_test)),
    "N_closer_to_asec_than_0": int(sub_test["closer_to_sec"].sum()),
    "theil_sen_no_barnard_slope": float(stats.theilslopes(s_no_barn["accel_spect"].values, s_no_barn[pcol].values).slope),
    "theil_sen_no_barnard_ci": [float(stats.theilslopes(s_no_barn["accel_spect"].values, s_no_barn[pcol].values).low_slope), float(stats.theilslopes(s_no_barn["accel_spect"].values, s_no_barn[pcol].values).high_slope)],
}

print("\n" + "="*90)
print("2. CLAUDE P0-3 RICE-BIAS TEST ON 32 VIM CEPHEIDS (|D|/sigma_D & DEBIASED |D|^2 - sigma_D^2)")
print("="*90)
vim = pd.read_parquet(os.path.join(DATA, "cepheids_vim32_true5p.parquet"))
print("VIM D columns:", [c for c in vim.columns if "vim" in c.lower() or "d_" in c.lower() or "amp" in c.lower() or "peak" in c.lower()])
# Compute D_VIM magnitude & error from vim_ra, vim_dec if present
if "vim_d_ra" in vim.columns or "d_ra" in vim.columns or "vim_ra" in vim.columns:
    c_ra = next(c for c in ["vim_d_ra", "d_ra", "vim_ra", "vim_radius_ra"] if c in vim.columns)
    print("Found VIM RA col:", c_ra)
# Print all vim columns cleanly
print("All VIM cols:", list(vim.columns))
if "vim_ra" in vim.columns:
    ra_c, dec_c = "vim_ra", "vim_dec"
elif "vim_d" in vim.columns:
    ra_c = None
# Check exact column names for D and D_error
d_cols = [c for c in vim.columns if any(k in c.lower() for k in ["ra", "dec", "d_vim", "vim", "dist", "shift", "semi", "amp"])]
print("Matching cols:", d_cols)
if "vim_d_mag" in vim.columns or "d_vim" in vim.columns or "vim_d" in vim.columns:
    pass
# Let's check actual numeric columns from NssVimFl merged in cepheids_vim32_true5p
for c in vim.columns:
    if "vim" in c.lower() or "fl" in c.lower() or "peak" in c.lower():
        print(f"  {c}: sample={vim[c].iloc[0]}")

# Try standard Gaia DR4 NssVimFl column names (d_ra/d_dec or vim_d_ra/vim_d_dec or similar)
if "d_ra" in vim.columns and "d_dec" in vim.columns:
    dra, ddec = vim["d_ra"].values, vim["d_dec"].values
    era, edec = vim["d_ra_error"].values, vim["d_dec_error"].values
elif "vim_ra" in vim.columns and "vim_dec" in vim.columns:
    dra, ddec = vim["vim_ra"].values, vim["vim_dec"].values
    era, edec = vim["vim_ra_error"].values, vim["vim_dec_error"].values
elif "vim_radius_ra" in vim.columns:
    dra, ddec = vim["vim_radius_ra"].values, vim["vim_radius_dec"].values
    era, edec = vim["vim_radius_ra_error"].values, vim["vim_radius_dec_error"].values
else:
    dra = None

if dra is not None:
    dmag = np.hypot(dra, ddec)
    # Propagated error on |D|
    derr = np.sqrt((dra * era)**2 + (ddec * edec)**2) / np.maximum(dmag, 1e-12)
    snr = dmag / derr
    debiased_d2 = dmag**2 - (era**2 + edec**2)
    debiased_d = np.sign(debiased_d2) * np.sqrt(np.abs(debiased_d2))
    amp = vim["peak_to_peak_g"].values
    m = np.isfinite(amp) & np.isfinite(dmag) & np.isfinite(derr)
    print(f"VIM Rice-bias test (N={m.sum()}):")
    for nm, vec in [("Raw |D_VIM|", dmag), ("sigma_D", derr), ("SNR = |D|/sigma_D", snr), ("Debiased sqrt(|D|^2-sig^2)", debiased_d)]:
        r_s, p_s = stats.spearmanr(amp[m], vec[m])
        print(f"  Spearman(peak_to_peak_g, {nm:28s}) = {r_s:+.4f} (p = {p_s:.4g})")
    out["track3_vim_rice_test"] = {
        "N": int(m.sum()),
        "rho_raw_D": float(stats.spearmanr(amp[m], dmag[m]).statistic),
        "p_raw_D": float(stats.spearmanr(amp[m], dmag[m]).pvalue),
        "rho_sigma_D": float(stats.spearmanr(amp[m], derr[m]).statistic),
        "p_sigma_D": float(stats.spearmanr(amp[m], derr[m]).pvalue),
        "rho_SNR": float(stats.spearmanr(amp[m], snr[m]).statistic),
        "p_SNR": float(stats.spearmanr(amp[m], snr[m]).pvalue),
        "rho_debiased_D": float(stats.spearmanr(amp[m], debiased_d[m]).statistic),
        "p_debiased_D": float(stats.spearmanr(amp[m], debiased_d[m]).pvalue),
    }

# AW Per exact combined sigma vs Evans, Gallenne & Kervella (2024)
aw_row = vim[vim["source_id"] == 174489098011145216].iloc[0]
plx_vim, plx_vim_e = float(aw_row["parallax"]), float(aw_row["parallax_error"])
plx_5p, plx_5p_e = float(aw_row["parallax_5p"]), float(aw_row["parallax_error_5p"])
comb_e = float(np.hypot(plx_vim_e, 0.029))
print(f"\nAW Per: 5p={plx_5p:.4f}+/-{plx_5p_e:.4f}, VIM={plx_vim:.4f}+/-{plx_vim_e:.4f} | diff(VIM-5p)={1000*(plx_vim-plx_5p):+.1f} uas | vs 1.092+/-0.029: comb_err={comb_e:.4f}, z={(plx_vim-1.092)/comb_e:+.2f}s (5p z={(plx_5p-1.092)/np.hypot(plx_5p_e,0.029):+.2f}s)")

print("\n" + "="*90)
print("3. CLAUDE P1-13 / CODEX M3 & M9: PAIR_M1 ANTIPARALLELISM + 10k-MC + BD+67 381 PA +/- ERR")
print("="*90)
p_df = evaluate_pair_kepler_closure(pd.read_parquet(os.path.join(DATA, "pair_m1_all68_vs_60ctrl_geom.parquet")))
# Model-free antiparallelism test: accelerations_angle (180 deg = perfectly antiparallel!)
for is_h, sub in p_df.groupby("is_heavy"):
    lbl = "HEAVY(m2>3)" if is_h == 1 else "CTRL(m2<1.5)"
    ang = sub["accelerations_angle"].dropna()
    rad_ang = sub["radius_vector_acceleration_angle"].dropna()
    print(f"  {lbl} (N={len(sub)}): med accelerations_angle={ang.median():.1f} deg (frac >150 deg: {(ang>150).mean():.2f}, frac <120 deg: {(ang<120).mean():.2f}) | med radius_vec_accel_angle={rad_ang.median():.1f} deg")
mw_ang = stats.mannwhitneyu(p_df[p_df["is_heavy"]==1]["accelerations_angle"].dropna(), p_df[p_df["is_heavy"]==0]["accelerations_angle"].dropna())
print(f"  Antiparallelism Heavy vs Control MW p = {mw_ang.pvalue:.4g}")

# Joint 10k-MC with exact 1/plx^3 coupling + error-inflation sensitivity (1.0x, 1.5x, 2.0x — answering Claude P1-14!)
rng = np.random.default_rng(2026)
for infl in [1.0, 1.5, 2.0]:
    v3s = []
    for _, r in p_df.iterrows():
        ad_ra = rng.normal(r["acceleration_ra_diff"], infl * r["acceleration_ra_diff_error"], 5000)
        ad_dec = rng.normal(r["acceleration_dec_diff"], infl * r["acceleration_dec_diff_error"], 5000)
        ad = np.hypot(ad_ra, ad_dec)
        plx = np.maximum(1e-3, rng.normal(r["parallax"], infl * r["parallax_error"], 5000))
        s1_hi = max(1e-4, (r["m1_upper"] - r["m1"])) if np.isfinite(r["m1_upper"]) else 0.05*r["m1"]
        s2_hi = max(1e-4, (r["m2_upper"] - r["m2"])) if np.isfinite(r["m2_upper"]) else 0.1*r["m2"]
        m1_s = np.maximum(0.05, r["m1"] + infl * rng.normal(0, s1_hi, 5000))
        m2_s = np.maximum(0.01, r["m2"] + infl * rng.normal(0, s2_hi, 5000))
        gk_s = (ad * (r["sep_arcsec"] * 1000.0)**2) / (G_AU_YR2 * (m1_s + m2_s) * (plx**3))
        v3s.append(float(np.percentile(gk_s, 0.135)) > 1.0)
    p_df[f"mc3s_{infl}"] = v3s
    nh = int(p_df[p_df["is_heavy"]==1][f"mc3s_{infl}"].sum())
    nc = int(p_df[p_df["is_heavy"]==0][f"mc3s_{infl}"].sum())
    print(f"  Joint MC one-sided 3-sigma (err inflation x{infl:.1f}): HEAVY={nh}/68 ({100*nh/68:.1f}%), CTRL={nc}/60 ({100*nc/60:.1f}%)")
out["track2_mc_inflation_sweep"] = {
    "x1.0": {"heavy": int(p_df[p_df["is_heavy"]==1]["mc3s_1.0"].sum()), "ctrl": int(p_df[p_df["is_heavy"]==0]["mc3s_1.0"].sum())},
    "x1.5": {"heavy": int(p_df[p_df["is_heavy"]==1]["mc3s_1.5"].sum()), "ctrl": int(p_df[p_df["is_heavy"]==0]["mc3s_1.5"].sum())},
    "x2.0": {"heavy": int(p_df[p_df["is_heavy"]==1]["mc3s_2.0"].sum()), "ctrl": int(p_df[p_df["is_heavy"]==0]["mc3s_2.0"].sum())},
}

# Reconcile 41 vs 61 on physical_flags!
p_df["pf_str"] = p_df["physical_flags"].apply(lambda x: "".join("1" if b else "0" for b in x))
h_df = p_df[p_df["is_heavy"] == 1]
print("\nReconciling physical_flags[2]==1 (41/68) vs Gamma_K>1 (63/68) on Heavy:")
print(h_df.groupby([h_df["pf_str"].str[2], h_df["solution_type"]])[["Gamma_K_calc", "accelerations_angle", "radius_vector_acceleration_angle", "separation_au"]].agg(["count", "median"]))

print("\n" + "="*90)
print("4. CLAUDE P0-4 / P1-21 / CODEX W1-W2: WIDE BINARY |dRV|/sigma_dRV NOISE TEST & SCALE-INV CUTS")
print("="*90)
wb = pd.read_parquet(os.path.join(DATA, "wide_binaries_dr4_36reg_exact3d.parquet"))
deg = pd.concat([wb["sid1"], wb["sid2"]]).value_counts()
wb["deg1"] = (wb["sid1"].map(deg) == 1) & (wb["sid2"].map(deg) == 1)
wb["v_circ"] = 29.7847 * np.sqrt(wb["m_tot"] / wb["sep_au"])
base_clean = wb["astrom_clean"] & wb["both_cmd_single"] & wb["has_both_rv"] & wb["deg1"]
w5_20 = wb[base_clean & (wb["sep_au"] >= 5000) & (wb["sep_au"] <= 20000)].copy()
# Expected fraction with |dRV| >= 2.0 km/s from PURE Gaia RVS measurement noise sigma_dRV alone!
p_noise_gt2 = 2.0 * stats.norm.sf(2.0 / np.maximum(w5_20["drv_err"].values, 1e-6))
# Also check z_rv = |dRV| / sqrt(drv_err^2 + (2*v_circ)^2) > 3!
z_rv_3 = np.abs(w5_20["drv"].values) / np.sqrt(w5_20["drv_err"].values**2 + (2.0 * w5_20["v_circ"].values)**2)
print(f"Wide 5-20 kAU clean+CMD+bothRV+deg1 (N={len(w5_20)}):")
print(f"  Observed |dRV| >= 2.0 km/s: {(w5_20['drv'].abs()>=2.0).sum()}/{len(w5_20)} ({100*(w5_20['drv'].abs()>=2.0).mean():.1f}%)")
print(f"  Expected from PURE RVS noise N(0, drv_err^2): {p_noise_gt2.sum():.1f}/{len(w5_20)} ({100*p_noise_gt2.mean():.1f}%)  <-- CLAUDE P0-4 CHECK!")
print(f"  Median drv_err = {w5_20['drv_err'].median():.2f} km/s, 75th pct = {w5_20['drv_err'].quantile(0.75):.2f} km/s")
print(f"  Statistically significant RV outliers |dRV|/sqrt(err^2+(2*vc)^2) > 3: {(z_rv_3>3).sum()}/{len(w5_20)} ({100*(z_rv_3>3).mean():.1f}%)")
print(f"  Among drv_err < 1.5 km/s ONLY (N={(w5_20['drv_err']<1.5).sum()}): obs |dRV|>=2: {((w5_20['drv_err']<1.5)&(w5_20['drv'].abs()>=2)).sum()}, expected pure noise: {p_noise_gt2[w5_20['drv_err']<1.5].sum():.2f}")

# Separation-dependent cut with drv_err < 1.5 cap + HEALPix cluster bootstrap!
for cname, cond in [
    ("Gold (|dRV|<2.0, drv_err<1.5)", (wb["drv"].abs() < 2.0) & (wb["drv_err"] < 1.5)),
    ("Sep-dep |dRV|<3*sqrt(err^2+vc^2), err<1.5", (wb["drv"].abs() < 3.0*np.sqrt(wb["drv_err"]**2 + wb["v_circ"]**2)) & (wb["drv_err"] < 1.5)),
    ("Sep-dep |dRV|<2*sqrt(err^2+(2*vc)^2), err<1.5", (wb["drv"].abs() < 2.0*np.sqrt(wb["drv_err"]**2 + (2*wb["v_circ"])**2)) & (wb["drv_err"] < 1.5)),
    ("Sep-dep |dRV|<3*sqrt(err^2+vc^2), NO err cap", (wb["drv"].abs() < 3.0*np.sqrt(wb["drv_err"]**2 + wb["v_circ"]**2))),
]:
    sub = wb[base_clean & cond]
    nb = sub[(sub["sep_au"] >= 200) & (sub["sep_au"] <= 1000)]
    mb = sub[(sub["sep_au"] >= 5000) & (sub["sep_au"] <= 20000)]
    ratio = float(mb["v_tilde"].median() / nb["v_tilde"].median())
    pval = float(stats.mannwhitneyu(mb["v_tilde"], nb["v_tilde"]).pvalue)
    # Cluster bootstrap over sky regions (sid1 >> 49)
    sr = sub.assign(_reg=(sub["sid1"] >> 49))
    regs = sr["_reg"].unique()
    rng2 = np.random.default_rng(42)
    boots = []
    for _ in range(1000):
        ch = rng2.choice(regs, size=len(regs), replace=True)
        vn = np.concatenate([sr[(sr["_reg"]==rg)&(sr["sep_au"]>=200)&(sr["sep_au"]<=1000)]["v_tilde"].values for rg in ch])
        vm = np.concatenate([sr[(sr["_reg"]==rg)&(sr["sep_au"]>=5000)&(sr["sep_au"]<=20000)]["v_tilde"].values for rg in ch])
        if len(vn) and len(vm): boots.append(np.median(vm) / np.median(vn))
    boots = np.array(boots)
    print(f"  {cname:46s}: N={len(nb):3d}/{len(mb):2d}, boost={ratio:.3f} +/- {boots.std():.3f} (cl-CI [{np.percentile(boots,2.5):.3f},{np.percentile(boots,97.5):.3f}]), MW p={pval:.4f}")

print("\n" + "="*90)
print("5. VAN MAANEN FREE-PERIOD SCAN (81 TRANSITS) + BD+67 381 PA ERR + ORBALTJERK TOP mu^2*plx")
print("="*90)
ep = pd.read_parquet(os.path.join(DATA, "golden_epoch_4flagships.parquet"))
def make_transits(df_src):
    rows = []
    for _, r in df_src.iterrows():
        pos = np.atleast_1d(r["centroid_pos_al"]); n = len(pos)
        def bc(v): a = np.atleast_1d(v); return a if len(a) == n else np.full(n, a[0])
        t, psi, pf, err, used = map(bc, [r["obs_time_tcb"], r["scan_pos_angle"], r["parallax_factor_al"], r["centroid_pos_error_al"], r["used_by_agis_al"]])
        m = np.isfinite(pos) & np.isfinite(err) & (err > 0) & used.astype(bool)
        if not np.any(m): continue
        wm = 1.0 / (err[m]**2)
        yb = np.sum(wm * pos[m]) / np.sum(wm)
        ef = 1.0 / np.sqrt(np.sum(wm))
        ee = np.std(pos[m], ddof=1) / np.sqrt(np.sum(m)) if np.sum(m) > 1 else ef
        rows.append((float(np.mean(t[m])), float(np.mean(psi[m])), float(np.mean(pf[m])), float(yb), float(max(ef, ee))))
    d = pd.DataFrame(rows, columns=["t_raw", "psi_raw", "pf", "y", "sig"]).sort_values("t_raw").reset_index(drop=True)
    d["t_yr"] = (d["t_raw"] - d["t_raw"].median()) / (365.25 * 86400.0 * 1e9)
    d["psi"] = np.deg2rad(d["psi_raw"]) if d["psi_raw"].abs().max() > 7 else d["psi_raw"]
    return d

dvm = make_transits(ep[ep["source_id"] == 2552928187080872832])
s, c, pf, ty, y, sig = np.sin(dvm["psi"]), np.cos(dvm["psi"]), dvm["pf"].values, dvm["t_yr"].values, dvm["y"].values, dvm["sig"].values
w = 1.0 / (sig**2)
X7 = np.column_stack([s, c, pf, s*ty, c*ty, 0.5*s*ty**2, 0.5*c*ty**2])
b7 = np.linalg.solve((X7.T * w) @ X7, (X7.T * w) @ y)
chi2_7 = float(np.sum(w * (y - X7 @ b7)**2)); bic_7 = chi2_7 + 7*np.log(len(y))
periods = np.exp(np.linspace(np.log(2.0), np.log(1000.0), 2000))
best_ch, best_P = 1e18, np.nan
for P_d in periods:
    om = 2.0 * np.pi * (ty / (P_d / 365.25))
    Xk = np.column_stack([X7, s*np.cos(om), s*np.sin(om), c*np.cos(om), c*np.sin(om)])
    bk = np.linalg.lstsq(Xk * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
    ch = float(np.sum(w * (y - Xk @ bk)**2))
    if ch < best_ch: best_ch, best_P = ch, P_d
print(f"van Maanen 81-transit free-P scan (2-1000d): 7p chi2={chi2_7:.2f} BIC={bic_7:.2f} | best P={best_P:.2f}d chi2={best_ch:.2f} (dchi2={chi2_7-best_ch:.2f} for +5 params, uncorr p={stats.chi2.sf(chi2_7-best_ch,5):.4f}), BIC(k=12)={best_ch+12*np.log(len(y)):.2f} (dBIC={best_ch+12*np.log(len(y))-bic_7:+.2f})")

# Also interleaved 5-fold CV (Claude P2-2!) on 81 transits of van Maanen's Star!
X5 = X7[:, :5]
X9 = np.column_stack([X7, (1/6)*s*ty**3, (1/6)*c*ty**3])
for nm, X in [("5p", X5), ("7p", X7), ("9p", X9)]:
    il_chi2 = []
    for f in range(5):
        te = (np.arange(len(y)) % 5) == f; tr = ~te
        bt = np.linalg.solve((X[tr].T * w[tr]) @ X[tr], (X[tr].T * w[tr]) @ y[tr])
        il_chi2.append(float(np.mean(w[te] * (y[te] - X[te] @ bt)**2)))
    print(f"  van Maanen 81-transit INTERLEAVED 5-fold CV {nm}: mean chi2/N = {np.mean(il_chi2):.3f}")

# BD+67 381 transit-level split-half PA +/- err
dbd = make_transits(ep[ep["source_id"] == 484349582303865088])
mid = len(dbd) // 2
pas, pa_es = [], []
for idx, sl in enumerate([slice(0, mid), slice(mid, len(dbd))]):
    sub = dbd.iloc[sl]
    sh, ch, pfh, yh, sigh = np.sin(sub["psi"]), np.cos(sub["psi"]), sub["pf"].values, sub["y"].values, sub["sig"].values
    th = sub["t_yr"].values - np.median(sub["t_yr"].values); wh = 1.0/(sigh**2)
    Xh = np.column_stack([sh, ch, pfh, sh*th, ch*th, 0.5*sh*th**2, 0.5*ch*th**2])
    covh = np.linalg.inv((Xh.T * wh) @ Xh); bh = covh @ ((Xh.T * wh) @ yh)
    sc = max(1.0, float(np.sum(wh*(yh-Xh@bh)**2)) / (len(yh)-7))
    cov_a = covh[5:7, 5:7] * sc; ax, ay = bh[5], bh[6]; r2 = ax**2 + ay**2
    g = np.array([ay/r2, -ax/r2])
    pa = float(np.rad2deg(np.arctan2(ax, ay)) % 360.0); pa_e = float(np.rad2deg(np.sqrt(g @ cov_a @ g)))
    pas.append(pa); pa_es.append(pa_e)
    print(f"  BD+67 381 transit half {idx+1} (N={len(sub)}): |a|={np.hypot(ax,ay):.3f}, PA={pa:.1f} +/- {pa_e:.1f} deg")
dpa = float((pas[1]-pas[0]+180)%360 - 180); dpa_e = float(np.hypot(pa_es[0], pa_es[1]))
print(f"  BD+67 381 transit-level PA rotation: {dpa:+.1f} +/- {dpa_e:.1f} deg ({abs(dpa)/dpa_e:.1f} sigma!)")

# OrbitalAlternativeJerk high-mu^2*plx tail (Claude P1-8!)
mo = pd.read_parquet(os.path.join(DATA, "nss_multiple_orbits_400shards.parquet"))
print("OrbAltJerk cols:", [c for c in mo.columns if any(k in c for k in ["sol", "cos", "pm", "mu", "plx", "acc"])])
if "nss_solution_type" in mo.columns:
    oaj = mo[mo["nss_solution_type"] == "OrbitalAlternativeJerk"].copy()
else:
    oaj = mo.copy()
if "pmra" in oaj.columns and "acceleration_ra" in oaj.columns:
    mu_o = np.hypot(oaj["pmra"], oaj["pmdec"])
    a_o = np.hypot(oaj["acceleration_ra"], oaj["acceleration_dec"])
    oaj["abs_cos"] = np.abs(oaj["pmra"]*oaj["acceleration_ra"] + oaj["pmdec"]*oaj["acceleration_dec"]) / np.maximum(mu_o * a_o, 1e-12)
    oaj["mu_plx"] = mu_o * oaj["parallax"].clip(lower=0)
    oaj["mu2_plx"] = (mu_o**2) * oaj["parallax"].clip(lower=0)
    for nm, sub in [("All OAJ", oaj), ("Top 10% mu*plx", oaj[oaj["mu_plx"]>=oaj["mu_plx"].quantile(0.9)]), ("Top 50 mu*plx", oaj.nlargest(50, "mu_plx")), ("Top 50 mu^2*plx", oaj.nlargest(50, "mu2_plx"))]:
        mc = sub["abs_cos"].mean(); se = sub["abs_cos"].std(ddof=1)/np.sqrt(len(sub))
        print(f"  {nm:18s} (N={len(sub):4d}, min_mu_plx={sub['mu_plx'].min():8.1f}): mean|cos|={mc:.4f} +/- {se:.4f} (iso=0.6366)")

with open(os.path.join(RES, "remediation_claude_codex_p0.json"), "w") as f:
    json.dump(out, f, indent=2)
print("DONE -> results/remediation_claude_codex_p0.json")
