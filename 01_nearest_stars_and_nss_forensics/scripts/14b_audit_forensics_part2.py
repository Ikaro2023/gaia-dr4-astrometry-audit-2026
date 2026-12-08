"""
Complete remaining P0/P1 empirical checks (Part B):
1. vari_microlensing: exact paczynski2_parallax_east/north vs errors & paczynski3_flag_negative.
2. DACE 6 Northern M dwarfs: exact D/sqrt(12) vs per-transit RVS noise & Monte Carlo injection-recovery p-value for rv_chisq_pvalue + rv_abbe_value!
3. Wide binaries: scale-invariant |dRV| cuts (<3*v_circ, <5 km/s, <10 km/s) on real DR4 data.
4. PAIR_M1: check exact 10th non-strict-violated survivor (1550495567656818560) blending/IPD/RUWE.
"""
import os, sys
import numpy as np
import pandas as pd
from scipy import stats

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("="*85)
print("1. VARI_MICROLENSING: EXACT DIAGNOSTICS ON paczynski2_parallax_*_error == 0")
print("="*85)
ml = pd.read_parquet(os.path.join(DATA, "vari_microlensing.parquet"))
pe_e = ml["paczynski2_parallax_east"]; pe_n = ml["paczynski2_parallax_north"]
ee_e = ml["paczynski2_parallax_east_error"]; ee_n = ml["paczynski2_parallax_north_error"]
err_tot = np.hypot(ee_e.fillna(0), ee_n.fillna(0))
print(f"Total N={len(ml)}")
print(f"  ee_e NaN: {ee_e.isna().sum()}, ee_e == 0: {(ee_e==0).sum()}, among ee_e==0: pe_e==0: {((ee_e==0)&(pe_e==0)).sum()}, pe_e!=0: {((ee_e==0)&(pe_e!=0)).sum()}")
print(f"  ee_n NaN: {ee_n.isna().sum()}, ee_n == 0: {(ee_n==0).sum()}, among ee_n==0: pe_n==0: {((ee_n==0)&(pe_n==0)).sum()}, pe_n!=0: {((ee_n==0)&(pe_n!=0)).sum()}")
print(f"  Both ee_e==0 & ee_n==0: {((ee_e==0)&(ee_n==0)).sum()}")
print(f"  0 < err_tot < 1e-4 (excluding NaN): {((err_tot>0)&(err_tot<1e-4)&ee_e.notna()&ee_n.notna()).sum()}")
print(f"  Min nonzero ee_e: {ee_e[ee_e>0].min():.3e}, 5th pct nonzero ee_e: {ee_e[ee_e>0].quantile(0.05):.3e}")
print("\nSample rows with ee_e==0 & pe_e!=0:")
cols_ml = ["source_id", "paczynski2_parallax_east", "paczynski2_parallax_east_error", "paczynski2_parallax_north", "paczynski2_parallax_north_error", "paczynski2_chi2_dof", "paczynski3_einstein_radius", "paczynski3_einstein_radius_error"]
print(ml[(ee_e==0) & (pe_e!=0)][cols_ml].head(8).to_string(index=False))

print("\n" + "="*85)
print("2. DACE 6 NORTHERN M DWARFS: EXACT D/sqrt(12) + MONTE CARLO INJECTION-RECOVERY POWER")
print("="*85)
rvs = pd.read_parquet(os.path.join(DATA, "dace_extreme_dr4_rvs.parquet"))
m6 = rvs[rvs["accel_spect"] > 50].copy()
rng = np.random.default_rng(42)
for _, r in m6.iterrows():
    nm = r["common_name"]
    a = float(r["accel_spect"])
    nt = int(r["rv_nb_transits"])
    dur_yr = float(r["rv_time_duration"]) / 365.25 if np.isfinite(r["rv_time_duration"]) else 5.5
    drift = a * dur_yr / 1000.0  # km/s over actual rv_time_duration!
    rms_lin = drift / np.sqrt(12.0)
    std_rob = float(r["rv_std_dev_robust"])
    amp_rob = float(r["rv_amplitude_robust"])
    rv_err_single = float(r["radial_velocity_single_error"])
    # Approximate per-transit error ~ rv_err_single * sqrt(nt) (or conservative 1.25x for median)
    # Wait: if rv_chisq_pvalue ~ 0.9999, Gaia's per-transit sigma_t is LARGER than std_rob!
    # Estimate implied sigma_t from std_rob and rv_uwe_robust: uwe = std_rob / sigma_t (approx) => sigma_t ~ std_rob / uwe!
    uwe = float(r["rv_uwe_robust"]) if np.isfinite(r["rv_uwe_robust"]) and r["rv_uwe_robust"] > 0 else np.nan
    sig_t = std_rob / uwe if np.isfinite(uwe) else rv_err_single * np.sqrt(nt)
    # Monte Carlo 5000 realizations of nt uniform epochs over dur_yr with true linear slope `a` + N(0, sig_t^2) noise:
    t_sim = np.sort(rng.uniform(-0.5*dur_yr, 0.5*dur_yr, (5000, nt)), axis=1)
    y_sim = (a / 1000.0) * t_sim + rng.normal(0.0, sig_t, (5000, nt))
    # Compute chi2_p and Abbe under injected linear drift!
    y_c = y_sim - y_sim.mean(axis=1, keepdims=True)
    chi2_sim = np.sum((y_c / sig_t)**2, axis=1)
    p_sim = stats.chi2.sf(chi2_sim, df=nt-1)
    # Abbe = 0.5 * sum((y_{i+1}-y_i)^2) / sum((y_i-ybar)^2)
    num_abbe = 0.5 * np.sum(np.diff(y_sim, axis=1)**2, axis=1)
    den_abbe = np.sum(y_c**2, axis=1)
    abbe_sim = num_abbe / den_abbe
    p_both = np.mean((p_sim >= r["rv_chisq_pvalue"]) & (abbe_sim >= r["rv_abbe_value"]))
    p_chi2_only = np.mean(p_sim >= r["rv_chisq_pvalue"])
    p_abbe_only = np.mean(abbe_sim >= r["rv_abbe_value"])
    snr_drift = rms_lin / (sig_t / np.sqrt(nt))
    print(f"{nm:10s} | a={a:5.1f} m/s/yr | dur={dur_yr:.2f}yr, N={nt:2d} | D={drift:.2f}, D/sqrt12={rms_lin:.3f} vs std_rob={std_rob:.3f} (sig_t~{sig_t:.3f}, uwe={uwe:.2f}) | obs p={r['rv_chisq_pvalue']:.4f}, Abbe={r['rv_abbe_value']:.3f} | P(sim>=obs p)={p_chi2_only:.4f}, P(sim>=obs Abbe)={p_abbe_only:.4f}, P(both)={p_both:.4f}")

print("\n" + "="*85)
print("3. WIDE BINARIES: SCALE-INVARIANT |dRV| CUTS ON REAL DR4 DATA")
print("="*85)
wb = pd.read_parquet(os.path.join(DATA, "wide_binaries_dr4_36reg_exact3d.parquet"))
# Check pair-graph degree==1
deg = pd.concat([wb["source_id_1"], wb["source_id_2"]]).value_counts() if "source_id_1" in wb.columns else None
if deg is not None:
    wb["deg1"] = (wb["source_id_1"].map(deg) == 1) & (wb["source_id_2"].map(deg) == 1)
else:
    wb["deg1"] = True
base_clean = wb["astrom_clean"] & wb["both_cmd_single"] & wb["has_both_rv"] & wb["deg1"]
wb["v_circ"] = 29.7847 * np.sqrt(wb["m_tot"] / wb["sep_au"])
for cname, cond in [
    ("No |dRV| cut (has_both_rv)", pd.Series(True, index=wb.index)),
    ("|dRV| < 10.0 km/s", wb["drv"].abs() < 10.0),
    ("|dRV| < 5.0 km/s", wb["drv"].abs() < 5.0),
    ("|dRV| < 2.0 km/s (Gold)", wb["drv"].abs() < 2.0),
    ("|dRV| < 3*v_circ + 1.5*drv_err (scale-inv)", wb["drv"].abs() < (3.0 * wb["v_circ"] + 1.5 * wb["drv_err"].fillna(0.5))),
    ("|dRV| < 3*v_circ + 2.0*drv_err (scale-inv)", wb["drv"].abs() < (3.0 * wb["v_circ"] + 2.0 * wb["drv_err"].fillna(0.5))),
    ("|dRV| < 2*v_circ + 2.0*drv_err (scale-inv)", wb["drv"].abs() < (2.0 * wb["v_circ"] + 2.0 * wb["drv_err"].fillna(0.5))),
]:
    sub = wb[base_clean & cond]
    n_bin = sub[(sub["sep_au"] >= 200) & (sub["sep_au"] <= 1000)]["v_tilde"]
    m_bin = sub[(sub["sep_au"] >= 5000) & (sub["sep_au"] <= 20000)]["v_tilde"]
    if len(n_bin) >= 5 and len(m_bin) >= 5:
        ratio = m_bin.median() / n_bin.median()
        pval = stats.mannwhitneyu(m_bin, n_bin).pvalue
        print(f"  {cname:42s}: N_newt={len(n_bin):3d} (med={n_bin.median():.4f}), N_mond={len(m_bin):3d} (med={m_bin.median():.4f}) => boost={ratio:.3f}, MW p={pval:.4f}")

print("\n" + "="*85)
print("4. PAIR_M1: CHECK 10TH SURVIVOR 1550495567656818560 IN BLENDING/GAIA DATA")
print("="*85)
bl = pd.read_parquet(os.path.join(DATA, "pair_m1_top30_vs_30ctrl_blending.parquet"))
row10 = bl[bl["source_id"] == 1550495567656818560]
print("In top30 blending:", len(row10))
if len(row10):
    print(row10.to_string())
else:
    # Fetch directly from GaiaSource via gaia_cdn_fast
    import gaia_cdn_fast as g
    p = pd.read_parquet(os.path.join(DATA, "pair_m1_all68_vs_60ctrl_geom.parquet"))
    r10 = p[p["source_id"] == 1550495567656818560].iloc[0]
    ids = [int(r10["source_id"]), int(r10["source_id_secondary"])]
    gs = g.fetch_ids_fast("Gaia/gdr4/GaiaSource", ids, ["source_id", "phot_g_mean_mag", "ruwe", "ipd_frac_multi_peak", "ipd_gof_harmonic_amplitude", "astrometric_excess_noise"])
    print("1550495567656818560 primary & secondary GaiaSource:")
    print(gs.to_string(index=False))
