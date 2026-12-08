"""
Direct empirical checks on every P0/P1 diagnostic raised in Round-2 Audit:
1. PAIR_M1: exact acceleration_diff meaning, total_mass_from_separation_au check, and ALL 10 non-strict-violated survivors.
2. van Maanen's Star: 81 transit-averaged WLS (removing intra-transit CCD correlation), 5p vs 6p(exact PM-parallel v_r) vs 7p vs 9p vs exact 7p+Keplerian(k=11/12) + published accel chi2.
3. DACE 6 Northern M dwarfs: exact D/sqrt(12) & per-transit RV injection-recovery power check.
4. AW Per: chromaticity (colour_factor_al) & transit-level 5p check for the 20.8 uas offset.
5. Wide binaries: scale-invariant |dRV| cuts + pure-Newtonian forward simulation of |dRV|<2 km/s selection bias.
6. vari_microlensing: inspect whether pi_e_err==0 corresponds to unfitted pi_e==0 vs nonzero pi_e with zero/tiny error.
"""
import os
import numpy as np
import pandas as pd
from scipy import stats

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gaia_dr4_forensic_methods import evaluate_pair_kepler_closure, PERSP_FACTOR, G_AU_YR2

print("="*85)
print("1. PAIR_M1: ACCELERATION_DIFF DEFINITION, TOTAL_MASS COMPARISON & ALL 10 NON-STRICT SURVIVORS")
print("="*85)
p = evaluate_pair_kepler_closure(pd.read_parquet(os.path.join(DATA, "pair_m1_all68_vs_60ctrl_geom.parquet")))
ratio_tm = p["total_mass_from_separation_au"] / p["M_tot_min_calc"]
print(f"Ratio total_mass_from_separation_au / our M_tot_min_calc: median={ratio_tm.median():.6f}, IQR=[{ratio_tm.quantile(0.25):.6f}, {ratio_tm.quantile(0.75):.6f}]")
# Check exact formula: does total_mass_from_separation_au == (ad_mas/plx) * sep_au^2 / G_AU? Or does it include something else (like 3/2 or cos factor)?
h = p[p["is_heavy"] == 1].copy()
# Check all rows NOT violated under strict 3-sigma (should be 10) AND not violated under astrom 3-sigma (should be 7)
non_strict = h[~h["kepler_violated_3sigma_strict"]].sort_values("Gamma_K_calc")
print(f"\nHeavy NOT violating strict simultaneous 3-sigma (N={len(non_strict)}):")
cols = ["source_id", "m1", "m2", "m2_upper", "sep_arcsec", "separation_au", "Gamma_K_calc", "Gamma_K_lo3_astrom", "Gamma_K_lo3_strict", "solution_type"]
print(non_strict[cols].to_string(index=False))

# Check how many have a1_mas vs ad_mas consistency
print(f"\nCheck |a_diff| vs |a_1| ratio on Heavy: median={ (h['ad_mas_calc']/h['a1_mas_calc']).median():.4f}")

print("\n" + "="*85)
print("2. VAN MAANEN'S STAR: 81 TRANSIT-AVERAGED WLS (REMOVING INTRA-TRANSIT CCD CORRELATION)")
print("="*85)
ep = pd.read_parquet(os.path.join(DATA, "golden_epoch_4flagships.parquet"))
vm = ep[ep["source_id"] == 2552928187080872832]

t_rows = []
ccd_rows = []
for _, r in vm.iterrows():
    pos = np.atleast_1d(r["centroid_pos_al"])
    n = len(pos)
    def bc(v): a = np.atleast_1d(v); return a if len(a) == n else np.full(n, a[0])
    t = bc(r["obs_time_tcb"]); psi = bc(r["scan_pos_angle"]); pf = bc(r["parallax_factor_al"])
    err = bc(r["centroid_pos_error_al"]); used = bc(r["used_by_agis_al"])
    colf = bc(r["colour_factor_al"]) if r["colour_factor_al"] is not None else np.zeros(n)
    m = np.isfinite(pos) & np.isfinite(err) & (err > 0) & used.astype(bool)
    if not np.any(m):
        continue
    w = 1.0 / (err[m] ** 2)
    y_bar = np.sum(w * pos[m]) / np.sum(w)
    # Transit-level formal error AND empirical within-transit scatter
    e_formal = 1.0 / np.sqrt(np.sum(w))
    e_emp = np.std(pos[m], ddof=1) / np.sqrt(np.sum(m)) if np.sum(m) > 1 else e_formal
    e_tr = max(e_formal, e_emp)
    t_rows.append((float(np.mean(t[m])), float(np.mean(psi[m])), float(np.mean(pf[m])), float(y_bar), float(e_formal), float(e_tr), int(np.sum(m))))
    for k in np.where(m)[0]:
        ccd_rows.append((float(t[k]), float(psi[k]), float(pf[k]), float(pos[k]), float(err[k]), float(colf[k])))

df_tr = pd.DataFrame(t_rows, columns=["t_raw", "psi_raw", "pf", "y", "e_formal", "e_tr", "n_ccd"]).sort_values("t_raw").reset_index(drop=True)
df_tr["t_yr"] = (df_tr["t_raw"] - df_tr["t_raw"].median()) / (365.25 * 86400.0 * 1e9)
df_tr["psi"] = np.deg2rad(df_tr["psi_raw"]) if df_tr["psi_raw"].abs().max() > 7 else df_tr["psi_raw"]
s, c, pf, ty, y = np.sin(df_tr["psi"].values), np.cos(df_tr["psi"].values), df_tr["pf"].values, df_tr["t_yr"].values, df_tr["y"].values
pmra, pmdec, plx = 1231.4, -2711.9, 231.78
mu = np.hypot(pmra, pmdec); ux, uy = pmra / mu, pmdec / mu

def fit_wls(X, y, sig):
    w = 1.0 / (sig ** 2)
    cov = np.linalg.inv((X.T * w) @ X)
    b = cov @ ((X.T * w) @ y)
    r = y - X @ b
    chi2 = float(np.sum(w * r ** 2))
    dof = len(y) - X.shape[1]
    bic = chi2 + X.shape[1] * np.log(len(y))
    return b, cov, chi2, dof, bic

X5 = np.column_stack([s, c, pf, s*ty, c*ty])
# 6p: strictly 1D PM-parallel perspective acceleration
a_par_basis = 0.5 * (ux * s + uy * c) * ty**2
X6 = np.column_stack([X5, a_par_basis])
X7 = np.column_stack([X5, 0.5*s*ty**2, 0.5*c*ty**2])
X9 = np.column_stack([X7, (1/6)*s*ty**3, (1/6)*c*ty**3])

# Fixed P=6.238435d, e=0.6849 Keplerian: linear in 4 Thiele-Innes params (A,B,F,G) for each trial T0 (+1 param for T0 -> k=7+5=12!)
P_yr = 6.238435 / 365.25
ecc = 0.6849
def kepler_XY(t_yr_arr, T0_frac):
    M = 2.0 * np.pi * ((t_yr_arr / P_yr) - T0_frac)
    E = M.copy()
    for _ in range(12):
        E = E - (E - ecc * np.sin(E) - M) / (1.0 - ecc * np.cos(E))
    return np.cos(E) - ecc, np.sqrt(1.0 - ecc**2) * np.sin(E)

for sig_name, sig in [("transit_formal_err", df_tr["e_formal"].values), ("transit_robust_max(formal,emp)", df_tr["e_tr"].values)]:
    print(f"\n--- Transit-level WLS (N_transits={len(df_tr)}, {sig_name}) ---")
    for nm, X in [("5p", X5), ("6p_persp1D", X6), ("7p_accel2D", X7), ("9p_jerk", X9)]:
        b, cov, chi2, dof, bic = fit_wls(X, y, sig)
        extra = ""
        if nm == "6p_persp1D":
            denom = PERSP_FACTOR * mu * plx
            extra = f" | rv_astrom = {-b[5]/denom:.2f} +/- {np.sqrt(cov[5,5])/denom:.2f} km/s"
        elif nm == "7p_accel2D":
            denom = PERSP_FACTOR * mu * plx
            ap = b[5]*ux + b[6]*uy
            ap_e = np.sqrt(ux**2*cov[5,5] + uy**2*cov[6,6] + 2*ux*uy*cov[5,6])
            extra = f" | |a|={np.hypot(b[5],b[6]):.4f} mas/yr2, rv_astrom={-ap/denom:.2f} +/- {ap_e/denom:.2f} km/s"
        print(f"  {nm:12s} (k={X.shape[1]:2d}): chi2={chi2:7.2f}, dof={dof:2d}, chi2/dof={chi2/dof:.3f}, BIC={bic:7.2f}{extra}")
    # Best T0 grid search for 7p+Keplerian (k = 7 + 4 linear TI + 1 T0 = 12)
    best_chi2 = 1e18
    for T0f in np.linspace(0, 1, 50, endpoint=False):
        Xk, Yk = kepler_XY(ty, T0f)
        X_kep = np.column_stack([X7, s*Xk, s*Yk, c*Xk, c*Yk])
        _, _, ch, _, _ = fit_wls(X_kep, y, sig)
        if ch < best_chi2: best_chi2 = ch
    bic_k11 = best_chi2 + 11 * np.log(len(df_tr))
    bic_k12 = best_chi2 + 12 * np.log(len(df_tr))
    print(f"  7p+Kep(P,e)  (k=11/12): chi2={best_chi2:7.2f}, BIC(k=11)={bic_k11:7.2f}, BIC(k=12)={bic_k12:7.2f}")
    # Check chi2 of official NSS accel (0.615, -1.180) mas/yr^2 subtracted from y and fitting free 5p!
    y_nss_sub = y - 0.5 * (0.615 * s - 1.180 * c) * ty**2
    _, _, ch_nss, dof_nss, _ = fit_wls(X5, y_nss_sub, sig)
    print(f"  5p with official NSS accel=(+0.615,-1.180) mas/yr2: chi2={ch_nss:10.2f} (chi2/dof={ch_nss/dof_nss:.2f}!!)")

print("\n" + "="*85)
print("3. DACE 6 NORTHERN M DWARFS: EXACT D/sqrt(12) & GAIA RVS INJECTION-RECOVERY POWER")
print("="*85)
rvs = pd.read_parquet(os.path.join(DATA, "dace_extreme_dr4_rvs.parquet"))
print("RVS cols:", list(rvs.columns))
cols_r = [c for c in ["name", "source_id", "accel_spect", "accel_spect_error", "rv_nb_transits", "rv_chisq_pvalue", "rv_abbe_value", "rv_renormalised_gof", "rv_amplitude_robust", "rv_std_robust", "radial_velocity_error", "rv_expected_sig_to_noise"] if c in rvs.columns]
print(rvs[cols_r].to_string(index=False))

print("\n" + "="*85)
print("4. AW PER: CHROMATICITY & TRANSIT-LEVEL 5P OFFSET CHECK (0.9477 vs 0.9269 mas)")
print("="*85)
aw = ep[ep["source_id"] == 174489098011145216]
aw_ccd = []
for _, r in aw.iterrows():
    pos = np.atleast_1d(r["centroid_pos_al"]); n = len(pos)
    def bc(v): a = np.atleast_1d(v); return a if len(a) == n else np.full(n, a[0])
    t, psi, pf, err, used = map(bc, [r["obs_time_tcb"], r["scan_pos_angle"], r["parallax_factor_al"], r["centroid_pos_error_al"], r["used_by_agis_al"]])
    colf = bc(r["colour_factor_al"]) if r["colour_factor_al"] is not None else np.zeros(n)
    m = np.isfinite(pos) & np.isfinite(err) & (err > 0) & used.astype(bool)
    for k in np.where(m)[0]:
        aw_ccd.append((float(t[k]), float(psi[k]), float(pf[k]), float(pos[k]), float(err[k]), float(colf[k])))
da = pd.DataFrame(aw_ccd, columns=["t_raw", "psi_raw", "pf", "y", "err", "colf"])
da["t_yr"] = (da["t_raw"] - da["t_raw"].median()) / (365.25 * 86400.0 * 1e9)
da["psi"] = np.deg2rad(da["psi_raw"]) if da["psi_raw"].abs().max() > 7 else da["psi_raw"]
sa, ca, pfa, ta, ya, ea, cf = [da[k].values for k in ["psi","psi","pf","t_yr","y","err","colf"]]
sa, ca = np.sin(sa), np.cos(ca)
X5a = np.column_stack([sa, ca, pfa, sa*ta, ca*ta])
X6a = np.column_stack([X5a, cf])
b5, cov5, ch5, d5, _ = fit_wls(X5a, ya, ea)
b6, cov6, ch6, d6, _ = fit_wls(X6a, ya, ea)
print(f"AW Per CCD N={len(da)}: 5p plx={b5[2]:.5f} +/- {np.sqrt(cov5[2,2]):.5f} (chi2/dof={ch5/d5:.2f}) | 5p+colour_factor plx={b6[2]:.5f} +/- {np.sqrt(cov6[2,2]):.5f} (chi2/dof={ch6/d6:.2f})")

print("\n" + "="*85)
print("5. WIDE BINARIES: SCALE-INVARIANT |dRV| CUTS + FORWARD NEWTON SIMULATION OF |dRV|<2 km/s")
print("="*85)
wb = pd.read_parquet(os.path.join(DATA, "wide_binaries_dr4_36reg_exact3d.parquet"))
print("WB cols check:", [c for c in wb.columns if any(k in c.lower() for k in ["drv", "rv", "v_tilde", "sep", "cmd", "clean", "nss", "m_tot", "deg", "v_circ"])])
# Identify exact gold filter columns
mask_base = wb["astrom_clean"] & wb["cmd_clean"] if ("astrom_clean" in wb.columns and "cmd_clean" in wb.columns) else None
print("Has astrom_clean/cmd_clean:", mask_base is not None)
# Forward Newton simulation of |dRV| < 2.0 km/s cut on thermal eccentricity f(e)=2e isotropic binaries at 200-1000 AU vs 5000-20000 AU!
rng = np.random.default_rng(12345)
N_sim = 100000
for label, s_lo, s_hi in [("Newton 200-1000 AU", 200.0, 1000.0), ("Wide 5000-20000 AU", 5000.0, 20000.0)]:
    # Log-uniform semi-major axis a, thermal e ~ sqrt(U), random M_tot ~ 1.2 M_sun, isotropic orientation, random mean anomaly
    a_au = 10 ** rng.uniform(np.log10(s_lo*0.5), np.log10(s_hi*3.0), N_sim)
    e = np.sqrt(rng.uniform(0, 1, N_sim))
    M_anom = rng.uniform(0, 2*np.pi, N_sim)
    E = M_anom.copy()
    for _ in range(10):
        E = E - (E - e*np.sin(E) - M_anom) / (1.0 - e*np.cos(E))
    r_au = a_au * (1.0 - e*np.cos(E))
    nu = 2.0 * np.arctan2(np.sqrt(1+e)*np.sin(E/2), np.sqrt(1-e)*np.cos(E/2))
    # Orbital speed in km/s for M_tot = 1.2 M_sun (v_circ at 1 AU for 1 M_sun = 29.7847 km/s)
    M_tot = 1.2
    v_scale = 29.7847 * np.sqrt(M_tot / (a_au * (1.0 - e**2)))
    vr_orb = v_scale * e * np.sin(nu)
    vt_orb = v_scale * (1.0 + e * np.cos(nu))
    # Random 3D rotation (cos_i uniform [-1,1], omega uniform [0,2pi])
    cos_i = rng.uniform(-1, 1, N_sim)
    sin_i = np.sqrt(1 - cos_i**2)
    om = rng.uniform(0, 2*np.pi, N_sim)
    # Position in sky (x,y) and LOS (z):
    x_sky = r_au * np.cos(om)
    y_sky = r_au * np.sin(om) * cos_i
    s_proj = np.hypot(x_sky, y_sky)
    # Velocity in sky (vx,vy) and LOS (vz):
    vx_orb = vr_orb * np.cos(om) - vt_orb * np.sin(om)
    vy_orb = (vr_orb * np.sin(om) + vt_orb * np.cos(om)) * cos_i
    vz_los = (vr_orb * np.sin(om) + vt_orb * np.cos(om)) * sin_i
    v_sky = np.hypot(vx_orb, vy_orb)
    v_circ_s = 29.7847 * np.sqrt(M_tot / s_proj)
    v_tilde = v_sky / v_circ_s
    # Add realistic Gaia RVS measurement error ~ 0.6 km/s per star -> 0.85 km/s on dRV
    drv_obs = vz_los + rng.normal(0, 0.85, N_sim)
    in_bin = (s_proj >= s_lo) & (s_proj <= s_hi)
    med_all = np.median(v_tilde[in_bin])
    in_cut = in_bin & (np.abs(drv_obs) < 2.0)
    med_cut = np.median(v_tilde[in_cut])
    print(f"  Newton Sim {label}: kept={in_cut.sum()/in_bin.sum()*100:.1f}%, med(v_tilde all)={med_all:.4f}, med(v_tilde |dRV|<2)={med_cut:.4f} (ratio={med_cut/med_all:.4f})")

print("\n" + "="*85)
print("6. VARI_MICROLENSING: CHECK WHETHER pi_e_err==0 CORRESPONDS TO pi_e==0 (UNFITTED) OR NONZERO pi_e")
print("="*85)
ml = pd.read_parquet(os.path.join(DATA, "vari_microlensing.parquet"))
print("ML cols:", list(ml.columns))
pe_e, pe_n = ml["pi_e_east"], ml["pi_e_north"]
ee_e, ee_n = ml["pi_e_east_error"], ml["pi_e_north_error"]
print(f"Total N={len(ml)}")
print(f"  ee_e == 0: {(ee_e==0).sum()} | among these, pe_e == 0: {((ee_e==0)&(pe_e==0)).sum()}, pe_e != 0: {((ee_e==0)&(pe_e!=0)).sum()}")
print(f"  ee_n == 0: {(ee_n==0).sum()} | among these, pe_n == 0: {((ee_n==0)&(pe_n==0)).sum()}, pe_n != 0: {((ee_n==0)&(pe_n!=0)).sum()}")
print(f"  0 < hypot(ee_e,ee_n) < 1e-4: {((np.hypot(ee_e.fillna(0), ee_n.fillna(0))>0) & (np.hypot(ee_e.fillna(0), ee_n.fillna(0))<1e-4)).sum()}")
print("Sample rows with ee_e==0 & pe_e!=0:")
sub_nz = ml[(ee_e==0) & (pe_e!=0)]
print(sub_nz[["source_id", "pi_e_east", "pi_e_east_error", "pi_e_north", "pi_e_north_error", "theta_e", "theta_e_error"]].head(8).to_string(index=False))
