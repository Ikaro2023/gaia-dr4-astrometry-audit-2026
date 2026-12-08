import os
import numpy as np
import pandas as pd
from scipy import stats

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"

print("="*85)
print("A. 32 VIM CEPHEIDS: CHROMATICITY LEAKAGE + HAUSMAN VARIANCE (CLAUDE d2 & CODEX d)")
print("="*85)
cep = pd.read_parquet(os.path.join(DATA, "cepheids_vim_complete.parquet"))
# Nested estimators: sigma_Hausman = sqrt(|sigma_vim^2 - sigma_5p^2|)
cep["sig_vim_uas"] = cep["vim_plx_err"] * 1000.0
cep["sig_5p_uas"] = cep["parallax_error"] * 1000.0
cep["sig_hausman_uas"] = np.sqrt(np.abs(cep["sig_vim_uas"]**2 - cep["sig_5p_uas"]**2))
cep["sig_quad_uas"] = np.hypot(cep["sig_vim_uas"], cep["sig_5p_uas"])
cep["z_hausman"] = cep["dplx_uas"] / cep["sig_hausman_uas"]
cep["z_quad"] = cep["dplx_uas"] / cep["sig_quad_uas"]
cep["z_5p"] = cep["dplx_uas"] / cep["sig_5p_uas"]
for col in ["peak_to_peak_g", "bp_rp", "astro_scanangle_sig35", "phot_g_scanangle_sig24", "ruwe", "p_use", "phot_g_mean_mag"]:
    m = cep[col].notna() & cep["vim_d"].notna() & cep["dplx_uas"].notna()
    if m.sum() >= 10:
        r_d, p_d = stats.spearmanr(cep.loc[m, col], cep.loc[m, "vim_d"])
        r_p, p_p = stats.spearmanr(cep.loc[m, col], cep.loc[m, "dplx_uas"].abs())
        r_s, p_s = stats.spearmanr(cep.loc[m, col], cep.loc[m, "dplx_uas"])
        print(f"  {col:24s}: |D_VIM| rho={r_d:+.3f} (p={p_d:.3e}) | |dplx| rho={r_p:+.3f} (p={p_p:.3e}) | signed dplx rho={r_s:+.3f} (p={p_s:.3e})")
print("\nTop 12 VIM Cepheids by |dplx_uas| (with Hausman Z vs Quad Z vs 5p Z):")
print(cep.reindex(cep["dplx_uas"].abs().sort_values(ascending=False).index)[["source_id", "phot_g_mean_mag", "bp_rp", "peak_to_peak_g", "p_use", "ruwe", "vim_d", "vim_sig", "dplx_uas", "sig_5p_uas", "sig_vim_uas", "z_hausman", "z_quad", "astro_scanangle_sig35"]].head(12).to_string(index=False))

print("\n" + "="*85)
print("B. RESOLVED PAIR ORBIT (480 ORBITS) MASS ANOMALIES & MROnly SYSTEMATICS")
print("="*85)
rpo = pd.read_parquet(os.path.join(DATA, "ResolvedPairOrbit.parquet"))
rpo["m_tot"] = rpo["mass_primary"].fillna(0) + rpo["mass_secondary"].fillna(0)
rpo["M_G1"] = rpo["phot_g_mag_primary"] + 5*np.log10(rpo["parallax"]/100.0)
rpo["M_G2"] = rpo["phot_g_mag_secondary"] + 5*np.log10(rpo["parallax"]/100.0)
print("Flag counts:", rpo["flag"].value_counts(dropna=False).to_dict())
print(rpo.groupby("flag")[["mass_primary", "mass_secondary", "m_tot", "period", "gof"]].agg(["count", "median", "mean"]).to_string())
# Main-sequence rough mass from M_G (Pecaut & Mamajek rough fit for sanity check):
# M_G=4.7 -> 1.0 Msun, M_G=7.0 -> 0.7, M_G=10 -> 0.4, M_G=2.0 -> 1.8, M_G=0.0 -> 3.0
def approx_ms_mass(mg):
    return np.clip(10**(-0.115 * (mg - 4.7)), 0.08, 15.0)
rpo["m1_phot_approx"] = approx_ms_mass(rpo["M_G1"])
rpo["m2_phot_approx"] = approx_ms_mass(rpo["M_G2"])
rpo["m1_excess"] = rpo["mass_primary"] - rpo["m1_phot_approx"]
rpo["m2_excess"] = rpo["mass_secondary"] - rpo["m2_phot_approx"]
rpo["max_dark_excess"] = np.maximum(rpo["m1_excess"], rpo["m2_excess"])
print("\nTop 15 ResolvedPairOrbit by dark mass excess (M_dyn - M_phot_approx):")
print(rpo.sort_values("max_dark_excess", ascending=False)[["source_id", "source_id_secondary", "parallax", "period", "eccentricity", "mass_primary", "m1_phot_approx", "mass_secondary", "m2_phot_approx", "M_G1", "M_G2", "gof", "flag"]].head(15).to_string(index=False))

print("\n" + "="*85)
print("C. VARI_MICROLENSING (1,360): JOINT PACZYNSKI2 (pi_E) + PACZYNSKI3 (theta_E) DIRECT MASSES!")
print("="*85)
ul = pd.read_parquet(os.path.join(DATA, "vari_microlensing.parquet"))
# Exact microlensing mass formula: M_L [M_sun] = theta_E [mas] / (kappa * pi_E), where kappa = 8.144 mas / M_sun!
kappa = 8.144
ul["theta_e"] = ul["paczynski3_einstein_radius"]
ul["theta_e_err"] = ul["paczynski3_einstein_radius_error"]
ul["theta_snr"] = ul["theta_e"] / ul["theta_e_err"]
ul["pi_e"] = np.hypot(ul["paczynski2_parallax_east"], ul["paczynski2_parallax_north"])
# Propagate pi_E error: sigma(pi_E) = sqrt((piE_E*sig_E)^2 + (piE_N*sig_N)^2) / pi_E
ul["pi_e_err"] = np.sqrt((ul["paczynski2_parallax_east"]*ul["paczynski2_parallax_east_error"])**2 + (ul["paczynski2_parallax_north"]*ul["paczynski2_parallax_north_error"])**2) / ul["pi_e"]
ul["pi_e_snr"] = ul["pi_e"] / ul["pi_e_err"]
ul["M_lens"] = ul["theta_e"] / (kappa * ul["pi_e"])
ul["M_lens_err"] = ul["M_lens"] * np.hypot(ul["theta_e_err"]/ul["theta_e"], ul["pi_e_err"]/ul["pi_e"])
ul["M_lens_snr"] = ul["M_lens"] / ul["M_lens_err"]
ul["M_lens_3sig_lo"] = ul["M_lens"] - 3.0 * ul["M_lens_err"]
# Also compute proper motion mu_rel = theta_E / t_E [mas/yr]
ul["mu_rel_masyr"] = ul["theta_e"] / (ul["paczynski2_te"] / 365.25)

# Clean filter: BOTH theta_E SNR > 3 AND pi_E SNR > 3 AND chi2_dof < 3 AND flag_negative == False!
flag_neg = ul["paczynski3_flag_negative"].fillna(False).astype(bool)
clean_mass = ul[(~flag_neg) & (ul["paczynski3_chi2_dof"] < 3.0) & (ul["paczynski2_chi2_dof"] < 3.0) & (ul["theta_snr"] > 3.0) & (ul["pi_e_snr"] > 3.0) & (ul["paczynski2_te"] > 20)].copy()
print(f"Total vari_microlensing={len(ul)} | Clean BOTH theta_E>3sig & pi_E>3sig & chi2_dof<3 & tE>20d: N={len(clean_mass)}")
print("Top 20 clean joint (theta_E + pi_E) direct mass measurements sorted by M_lens:")
cols_ul = ["source_id", "paczynski2_g0", "paczynski2_te", "paczynski1_fs_g", "theta_e", "theta_snr", "pi_e", "pi_e_snr", "M_lens", "M_lens_err", "M_lens_snr", "paczynski3_chi2_dof", "paczynski2_chi2_dof", "paczynski3_varpi_source"]
print(clean_mass.sort_values("M_lens", ascending=False)[cols_ul].head(20).to_string(index=False))

# Check our 4 earlier candidates specifically!
cand4 = [4090664875897133440, 4058624355438550400, 4061275548455342080, 4040709973745011712]
print("\nExact Paczynski2 + Paczynski3 values for our 4 earlier candidates:")
print(ul[ul["source_id"].isin(cand4)][cols_ul].to_string(index=False))

print("\n" + "="*85)
print("D. WIDE-BINARY GRAVITY (NEWTON vs MOND) PRELIMINARY CHECK ON 217,522 DR4 PAIRS!")
print("="*85)
rp15 = pd.read_parquet(os.path.join(DATA, "nss_resolved_pair_sample15.parquet"))
# Clean wide-binary sample: ResolvedPairFixed / ResolvedPairLinear (NO Diverse* / accel triples!), parallax > 4 (d < 250 pc), plx/err > 20, tuwe1 < 1.2, tuwe2 < 1.2!
wb = rp15[
    rp15["solution_type"].isin(["ResolvedPairFixed", "ResolvedPairLinear"]) &
    (rp15["parallax"] > 4.0) &
    (rp15["parallax"] / rp15["parallax_error"] > 20.0) &
    (rp15["tuwe_primary"] < 1.2) & (rp15["tuwe_secondary"] < 1.2) &
    (rp15["separation_au"] > 100.0) & (rp15["separation_au"] < 30000.0)
].copy()
# Relative sky-plane velocity v_perp [km/s] = 4.74047 * hypot(pmra_diff, pmdec_diff) / parallax
wb["dpm"] = np.hypot(wb["pmra_diff"], wb["pmdec_diff"])
wb["dpm_err"] = np.sqrt((wb["pmra_diff"]*wb["pmra_diff_error"])**2 + (wb["pmdec_diff"]*wb["pmdec_diff_error"])**2) / np.maximum(wb["dpm"], 1e-9)
wb["v_rel_kms"] = 4.74047 * wb["dpm"] / wb["parallax"]
wb["v_rel_err"] = 4.74047 * wb["dpm_err"] / wb["parallax"]
# Characteristic circular velocity for M_tot = 1.5 M_sun (rough before photometry): v_c = sqrt(G*1.5 / s) = 29.78 * sqrt(1.5 / s_au)
wb["v_tilde_rough"] = wb["v_rel_kms"] / (29.7847 * np.sqrt(1.5 / wb["separation_au"]))
wb["dist_pc"] = 1000.0 / wb["parallax"]
print(f"Clean wide-binary sample in 15 shards (d<250pc, tuwe<1.2, Fixed/Linear): N={len(wb)}")
print("Distribution across separation_au bins (checking v_rel_kms * sqrt(s_au) scaling — constant for Newton, rises for MOND above ~3000 AU!):")
wb["v_sqrt_s"] = wb["v_rel_kms"] * np.sqrt(wb["separation_au"])
for s0, s1 in [(100, 300), (300, 700), (700, 1500), (1500, 3000), (3000, 6000), (6000, 15000), (15000, 30000)]:
    b = wb[(wb["separation_au"] >= s0) & (wb["separation_au"] < s1) & (wb["v_rel_kms"] < 5.0)]
    if len(b) >= 5:
        med = b["v_sqrt_s"].median()
        q25, q75 = np.quantile(b["v_sqrt_s"], [0.25, 0.75])
        med_err = b["v_rel_err"].median()
        frac_bound = (b["v_tilde_rough"] < 1.414).mean()
        print(f"  s [{s0:5d}, {s1:5d}) AU: N={len(b):5d} | med(v*sqrt(s))={med:6.2f} [IQR {q25:5.2f}–{q75:5.2f}] | med_v_err={med_err:.4f} km/s | frac(v_tilde<sqrt2)={frac_bound:.3f}")

print("\n" + "="*85)
print("E. KERVELLA NSD: EXACT ORIGIN OF persp_accel_tan ON 14 rv_spect=NaN WHITE DWARFS!")
print("="*85)
nsd = pd.read_parquet(os.path.join(DATA, "NearestStarsDynamics.parquet"))
for nm in ["LAWD 37", "LAWD 26", "Wolf 489", "van Maanen's Star", "CD-32 5613", "EGGR 372", "HL 4"]:
    sub = nsd[nsd["common_name"] == nm]
    print(f"\n--- {nm} ---")
    for _, r in sub.iterrows():
        # Exact vr implied by persp_accel_tan: a [mas/yr^2] = 2.05543e-9 * plx [mas] * pm [mas/yr] * |v_r| [km/s]
        dot_p = r["persp_accel_ra"]*r["pmra"] + r["persp_accel_dec"]*r["pmdec"]
        vr_p = -np.sign(dot_p) * r["persp_accel_tan"] / (2.05543e-9 * r["parallax"] * r["pm"]) if pd.notna(r["persp_accel_tan"]) else np.nan
        print(f"  model={r['model_type']}: rv_spect={r['rv_spect']}, rv_astrom={r['rv_astrom']}±{r['rv_astrom_error']}, grav_shift={r['grav_shift']:.2f}, vr_in_persp={vr_p:+.2f} km/s, persp_tan={r['persp_accel_tan']:.5f}±{r['persp_accel_tan_error']:.5f}, atan={r['accel_tan']} (SNR={r['accel_tan_snr']})")
