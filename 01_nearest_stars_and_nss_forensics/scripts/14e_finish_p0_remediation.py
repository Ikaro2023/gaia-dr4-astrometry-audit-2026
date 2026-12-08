"""
Finish the remaining 4 sections of 14d (fixing vim_d_ra column match & sid1 uint64/int64 bitshift):
1. Claude P0-3: 32 VIM Cepheids Rice-bias test (|D_VIM|/sigma_D & debiased |D|^2 - sigma^2 vs peak_to_peak_g).
2. Claude P1-13: Exact MW p-value on PAIR_M1 radius_vector_acceleration_angle (51.7 deg vs 2.8 deg!).
3. Track 4: Wide-binary scale-invariant cuts + HEALPix cluster bootstrap + exact test of whether drv_err drives the 5-20 kAU boost!
4. Track 1B & 2: van Maanen 81-transit free-period scan (2-1000d) + interleaved 5-fold CV + BD+67 381 transit PA +/- err + OrbitalAlternativeJerk top mu^2*plx tail!
"""
import os, json
import numpy as np
import pandas as pd
from scipy import stats

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
RES = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\results"
out = {}

print("="*90)
print("1. CLAUDE P0-3: 32 VIM CEPHEIDS RICE-BIAS TEST (vim_d_ra, vim_d_dec)")
print("="*90)
vim = pd.read_parquet(os.path.join(DATA, "cepheids_vim32_true5p.parquet"))
dra, ddec = vim["vim_d_ra"].values, vim["vim_d_dec"].values
era, edec = vim["vim_d_ra_error"].values, vim["vim_d_dec_error"].values
dmag = np.hypot(dra, ddec)
derr = np.sqrt((dra * era)**2 + (ddec * edec)**2) / np.maximum(dmag, 1e-12)
snr = dmag / derr
debiased_d2 = dmag**2 - (era**2 + edec**2)
debiased_d = np.sign(debiased_d2) * np.sqrt(np.abs(debiased_d2))
amp = vim["peak_to_peak_g"].values
m = np.isfinite(amp) & np.isfinite(dmag) & np.isfinite(derr)
vim_res = {"N": int(m.sum())}
for nm, key, vec in [
    ("Raw |D_VIM|", "raw_D", dmag),
    ("sigma_D", "sigma_D", derr),
    ("SNR = |D|/sigma_D", "snr_D", snr),
    ("vim_sig (Gaia official)", "vim_sig", vim["vim_sig"].values),
    ("Debiased sqrt(|D|^2-sig^2)", "debiased_D", debiased_d),
]:
    r_s, p_s = stats.spearmanr(amp[m], vec[m])
    print(f"  Spearman(peak_to_peak_g, {nm:28s}) = {r_s:+.4f} (p = {p_s:.4g})")
    vim_res[key] = {"rho": float(r_s), "p": float(p_s)}
out["track3_vim_rice_test"] = vim_res

print("\n" + "="*90)
print("2. CLAUDE P1-13: PAIR_M1 MODEL-FREE CENTRAL-FORCE ALIGNMENT (radius_vector_acceleration_angle)")
print("="*90)
p_df = pd.read_parquet(os.path.join(DATA, "pair_m1_all68_vs_60ctrl_geom.parquet"))
h_rad = p_df[p_df["is_heavy"] == 1]["radius_vector_acceleration_angle"].dropna()
c_rad = p_df[p_df["is_heavy"] == 0]["radius_vector_acceleration_angle"].dropna()
h_ang = p_df[p_df["is_heavy"] == 1]["accelerations_angle"].dropna()
c_ang = p_df[p_df["is_heavy"] == 0]["accelerations_angle"].dropna()
# Check folded angle from 0/180 (min(theta, 180-theta)) just in case of sign convention!
h_fold = np.minimum(h_rad, 180.0 - h_rad)
c_fold = np.minimum(c_rad, 180.0 - c_rad)
mw_rad = stats.mannwhitneyu(h_rad, c_rad)
mw_fold = stats.mannwhitneyu(h_fold, c_fold)
mw_ang = stats.mannwhitneyu(h_ang, c_ang)
print(f"  CTRL (N={len(c_rad)}): med rad_vec_angle={c_rad.median():.2f} deg (folded={c_fold.median():.2f} deg, frac>30deg={(c_fold>30).mean():.3f}) | med accel_angle={c_ang.median():.2f} deg")
print(f"  HEAVY(N={len(h_rad)}): med rad_vec_angle={h_rad.median():.2f} deg (folded={h_fold.median():.2f} deg, frac>30deg={(h_fold>30).mean():.3f}) | med accel_angle={h_ang.median():.2f} deg")
print(f"  MW p (rad_vec_angle) = {mw_rad.pvalue:.4e} | MW p (folded) = {mw_fold.pvalue:.4e} | MW p (accel_angle) = {mw_ang.pvalue:.4e}")
out["track2_model_free_geometry"] = {
    "ctrl_med_rad_angle": float(c_rad.median()), "heavy_med_rad_angle": float(h_rad.median()),
    "ctrl_med_rad_folded": float(c_fold.median()), "heavy_med_rad_folded": float(h_fold.median()),
    "ctrl_frac_fold_gt30": float((c_fold>30).mean()), "heavy_frac_fold_gt30": float((h_fold>30).mean()),
    "mw_p_rad_folded": float(mw_fold.pvalue),
    "ctrl_med_accel_angle": float(c_ang.median()), "heavy_med_accel_angle": float(h_ang.median()),
    "mw_p_accel_angle": float(mw_ang.pvalue),
}

print("\n" + "="*90)
print("3. TRACK 4: WIDE BINARY SCALE-INVARIANT CUTS + SKY-REGION CLUSTER BOOTSTRAP + drv_err CHECK")
print("="*90)
wb = pd.read_parquet(os.path.join(DATA, "wide_binaries_dr4_36reg_exact3d.parquet"))
deg = pd.concat([wb["sid1"], wb["sid2"]]).value_counts()
wb["deg1"] = (wb["sid1"].map(deg) == 1) & (wb["sid2"].map(deg) == 1)
wb["v_circ"] = 29.7847 * np.sqrt(wb["m_tot"] / wb["sep_au"])
wb["reg"] = (wb["sid1"].to_numpy(dtype=np.int64) // (2**49))
base_clean = wb["astrom_clean"] & wb["both_cmd_single"] & wb["has_both_rv"] & wb["deg1"]

wb_out = {}
for cname, cond in [
    ("All has_both_rv (no |dRV| cut)", pd.Series(True, index=wb.index)),
    ("drv_err < 1.5 ONLY (no |dRV| cut!)", wb["drv_err"] < 1.5),
    ("Gold (|dRV|<2.0, no drv_err cap)", wb["drv"].abs() < 2.0),
    ("Gold + drv_err < 1.5", (wb["drv"].abs() < 2.0) & (wb["drv_err"] < 1.5)),
    ("Sep-dep |dRV|<3*sqrt(err^2+vc^2) + err<1.5", (wb["drv"].abs() < 3.0*np.sqrt(wb["drv_err"]**2 + wb["v_circ"]**2)) & (wb["drv_err"] < 1.5)),
    ("Sep-dep |dRV|<3*sqrt(err^2+vc^2) NO err cap", wb["drv"].abs() < 3.0*np.sqrt(wb["drv_err"]**2 + wb["v_circ"]**2)),
]:
    sub = wb[base_clean & cond]
    nb = sub[(sub["sep_au"] >= 200) & (sub["sep_au"] <= 1000)]
    mb = sub[(sub["sep_au"] >= 5000) & (sub["sep_au"] <= 20000)]
    ratio = float(mb["v_tilde"].median() / nb["v_tilde"].median())
    pval = float(stats.mannwhitneyu(mb["v_tilde"], nb["v_tilde"]).pvalue)
    regs = sub["reg"].unique()
    nb_map = {rg: g["v_tilde"].values for rg, g in nb.groupby("reg")}
    mb_map = {rg: g["v_tilde"].values for rg, g in mb.groupby("reg")}
    empty = np.array([], dtype=float)
    rng2 = np.random.default_rng(42)
    boots = []
    for _ in range(1000):
        ch = rng2.choice(regs, size=len(regs), replace=True)
        vn = np.concatenate([nb_map.get(rg, empty) for rg in ch])
        vm = np.concatenate([mb_map.get(rg, empty) for rg in ch])
        if len(vn) and len(vm): boots.append(np.median(vm) / np.median(vn))
    boots = np.array(boots)
    ci = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]
    wb_out[cname] = {"N_newt": int(len(nb)), "N_mond": int(len(mb)), "boost": ratio, "cl_se": float(boots.std()), "cl_ci95": ci, "mw_p": pval}
    print(f"  {cname:44s}: N={len(nb):3d}/{len(mb):2d}, boost={ratio:.3f} +/- {boots.std():.3f} (cl-CI [{ci[0]:.3f},{ci[1]:.3f}]), MW p={pval:.4f}")
out["track4_scale_inv_and_drv_err"] = wb_out

print("\n" + "="*90)
print("4. VAN MAANEN FREE-P SCAN + INTERLEAVED CV + BD+67 381 PA ERR + ORBALTJERK TOP mu^2*plx")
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
X5 = np.column_stack([s, c, pf, s*ty, c*ty])
X7 = np.column_stack([X5, 0.5*s*ty**2, 0.5*c*ty**2])
X9 = np.column_stack([X7, (1/6)*s*ty**3, (1/6)*c*ty**3])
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
print(f"van Maanen 81-transit free-P scan (2-1000d): 7p chi2={chi2_7:.2f} BIC={bic_7:.2f} | best P={best_P:.2f}d chi2={best_ch:.2f} (dchi2={chi2_7-best_ch:.2f}, uncorr p={stats.chi2.sf(chi2_7-best_ch,5):.4f}), BIC(k=12)={best_ch+12*np.log(len(y)):.2f} (dBIC={best_ch+12*np.log(len(y))-bic_7:+.2f})")

il_res = {}
for nm, X in [("5p", X5), ("7p", X7), ("9p", X9)]:
    il_chi2 = []
    for f in range(5):
        te = (np.arange(len(y)) % 5) == f; tr = ~te
        bt = np.linalg.solve((X[tr].T * w[tr]) @ X[tr], (X[tr].T * w[tr]) @ y[tr])
        il_chi2.append(float(np.mean(w[te] * (y[te] - X[te] @ bt)**2)))
    il_res[nm] = float(np.mean(il_chi2))
    print(f"  van Maanen 81-transit INTERLEAVED 5-fold CV {nm}: mean chi2/N = {np.mean(il_chi2):.3f}")
out["track1b_van_maanen"] = {"free_P_best_d": float(best_P), "chi2_7p": chi2_7, "best_chi2_free": best_ch, "bic_7p": bic_7, "bic_free_k12": float(best_ch+12*np.log(len(y))), "interleaved_cv": il_res}

# Check 5p reproduction across all 4 Golden-sample flagships vs official AllSourceAstrometry/GaiaSource!
print("\nRaw-epoch 5p validation across all 4 Golden-sample sources:")
for sid in ep["source_id"].unique():
    ds = make_transits(ep[ep["source_id"] == sid])
    ss, cc, pff, tyy, yy, sigg = np.sin(ds["psi"]), np.cos(ds["psi"]), ds["pf"].values, ds["t_yr"].values, ds["y"].values, ds["sig"].values
    ww = 1.0 / (sigg**2)
    X5s = np.column_stack([ss, cc, pff, ss*tyy, cc*tyy])
    covs = np.linalg.inv((X5s.T * ww) @ X5s); bs = covs @ ((X5s.T * ww) @ yy)
    chi2s = float(np.sum(ww * (yy - X5s @ bs)**2))
    print(f"  source_id={sid} (N_tr={len(ds):3d}): 5p plx={bs[2]:.4f} +/- {np.sqrt(covs[2,2]):.4f} mas, chi2/dof={chi2s/(len(yy)-5):.2f}")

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
    print(f"  BD+67 381 transit half {idx+1} (N={len(sub)}, chi2/dof={sc:.2f}): |a|={np.hypot(ax,ay):.3f}, PA={pa:.1f} +/- {pa_e:.1f} deg")
dpa = float((pas[1]-pas[0]+180)%360 - 180); dpa_e = float(np.hypot(pa_es[0], pa_es[1]))
print(f"  BD+67 381 transit-level PA rotation: {dpa:+.1f} +/- {dpa_e:.1f} deg ({abs(dpa)/dpa_e:.1f} sigma!)")
out["track2_bd67_381_pa"] = {"pa1": pas[0], "pa1_err": pa_es[0], "pa2": pas[1], "pa2_err": pa_es[1], "dpa": dpa, "dpa_err": dpa_e, "z": float(abs(dpa)/dpa_e)}

# OrbitalAlternativeJerk high-mu^2*plx tail (Claude P1-8!)
mo = pd.read_parquet(os.path.join(DATA, "nss_multiple_orbits_400shards.parquet"))
oaj = mo[mo["nss_solution_type"] == "OrbitalAlternativeJerk"].copy() if "nss_solution_type" in mo.columns else mo.copy()
if "pmra" in oaj.columns and "accel_ra" in oaj.columns:
    a_ra_c, a_dec_c = "accel_ra", "accel_dec"
else:
    a_ra_c = next(c for c in oaj.columns if "accel" in c and "ra" in c and "err" not in c)
    a_dec_c = next(c for c in oaj.columns if "accel" in c and "dec" in c and "err" not in c)
mu_o = np.hypot(oaj["pmra"], oaj["pmdec"])
a_o = np.hypot(oaj[a_ra_c], oaj[a_dec_c])
oaj["abs_cos"] = np.abs(oaj["pmra"]*oaj[a_ra_c] + oaj["pmdec"]*oaj[a_dec_c]) / np.maximum(mu_o * a_o, 1e-12)
oaj["mu_plx"] = mu_o * oaj["parallax"].clip(lower=0)
oaj["mu2_plx"] = (mu_o**2) * oaj["parallax"].clip(lower=0)
oaj_res = {}
print("\nOrbitalAlternativeJerk high-PM stratified check (Claude P1-8):")
for nm, sub in [("All OAJ", oaj), ("Top 10% mu*plx", oaj[oaj["mu_plx"]>=oaj["mu_plx"].quantile(0.9)]), ("Top 50 mu*plx", oaj.nlargest(50, "mu_plx")), ("Top 50 mu^2*plx", oaj.nlargest(50, "mu2_plx"))]:
    mc = float(sub["abs_cos"].mean()); se = float(sub["abs_cos"].std(ddof=1)/np.sqrt(len(sub)))
    print(f"  {nm:18s} (N={len(sub):4d}, min_mu_plx={sub['mu_plx'].min():8.1f}): mean|cos|={mc:.4f} +/- {se:.4f} (95% CI [{mc-1.96*se:.4f}, {mc+1.96*se:.4f}], iso=0.6366)")
    oaj_res[nm] = {"N": int(len(sub)), "mean_abs_cos": mc, "se": se, "ci95": [mc-1.96*se, mc+1.96*se]}
out["dead22_oaj_high_pm"] = oaj_res

with open(os.path.join(RES, "remediation_claude_codex_part2.json"), "w") as f:
    json.dump(out, f, indent=2)
print("\nSaved results/remediation_claude_codex_part2.json")
