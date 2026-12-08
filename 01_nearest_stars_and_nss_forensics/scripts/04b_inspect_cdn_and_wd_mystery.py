import os, re, requests
import numpy as np
import pandas as pd

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
S3 = "https://gaia-dr4.eu-1.cdn77-storage.com/"

def list_s3(prefix, max_keys=20):
    r = requests.get(S3, params={"prefix": prefix, "delimiter": "/", "max-keys": max_keys}, timeout=15)
    dirs = re.findall(r"<Prefix>(.*?)</Prefix>", r.text)
    keys = re.findall(r"<Key>(.*?)</Key>", r.text)
    return [d for d in dirs if d != prefix], keys

print("=== 1. ESA DR4 CDN DIRECTORY MAP ===")
for sub in ["All-source/", "GaiaSource/", "GaiaSourceWithRv/", "Golden_sample/", "Non-single_stars/", "Variability/", "SpuriousSignal/", "Extra-galactic/", "Performance_verification/"]:
    dirs, keys = list_s3(f"Gaia/gdr4/{sub}", max_keys=15)
    print(f"  {sub:28s} -> dirs={dirs[:8]} | sample_keys={keys[:3]}")

# Check naming pattern inside GaiaSourceWithRv, All-source, Non-single_stars/NssResolvedPair, Non-single_stars/NssMultipleOrbits, Golden_sample
for p in [
    "Gaia/gdr4/GaiaSource/data/",
    "Gaia/gdr4/Non-single_stars/NssMultipleOrbits/data/",
    "Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit/data/",
    "Gaia/gdr4/Non-single_stars/NssResolvedPair/data/",
    "Gaia/gdr4/Variability/VariCepheid/data/",
    "Gaia/gdr4/Variability/VariLongPeriodVariable/data/",
]:
    _, keys = list_s3(p, max_keys=5)
    print(f"  FILES in {p}: {keys[:3]}")

print("\n=== 2. SOLVING LAWD 37 / WOLF 489 persp_accel_tan MYSTERY ===")
nsd = pd.read_parquet(os.path.join(DATA, "NearestStarsDynamics.parquet"))
for nm in ["LAWD 37", "Wolf 489", "van Maanen's Star", "EGGR 372"]:
    r = nsd[(nsd["common_name"] == nm) & (nsd["model_type"] == "acc")].iloc[0]
    print(f"\n[{nm}] ra={r['ra']:.4f}, dec={r['dec']:.4f}, plx={r['parallax']:.3f}, pmra={r['pmra']:.2f}, pmdec={r['pmdec']:.2f}")
    print(f"  persp_accel_ra={r['persp_accel_ra']:.6f}±{r['persp_accel_ra_error']:.6f}, persp_accel_dec={r['persp_accel_dec']:.6f}±{r['persp_accel_dec_error']:.6f}, persp_tan={r['persp_accel_tan']:.6f}")
    print(f"  accel_ra={r['accel_ra']:.6f}, accel_dec={r['accel_dec']:.6f}, accel_tan={r['accel_tan']:.6f}, accel_tan_snr={r['accel_tan_snr']:.3f}")
    print(f"  rv_spect={r['rv_spect']}, rv_ref='{r['rv_ref']}', rv_spect_type='{r['rv_spect_type']}', grav_shift={r['grav_shift']}, persp_accel_rv={r['persp_accel_rv']}")
    print(f"  gal_vel=({r['gal_vel_u']}, {r['gal_vel_v']}, {r['gal_vel_w']}), deriv_plx={r['derivative_parallax']}")
    # Check angle between persp_accel and pm!
    c_pp = (r["persp_accel_ra"]*r["pmra"] + r["persp_accel_dec"]*r["pmdec"]) / (r["persp_accel_tan"]*r["pm"]) if r["persp_accel_tan"]>0 else np.nan
    print(f"  cos(persp_accel, pm) = {c_pp:+.6f}")

print("\n=== 3. VARI_MICROLENSING: TRUE NON-DEGENERATE (pi_e_err > 1e-4) DIRECT LENS MASSES ===")
ul = pd.read_parquet(os.path.join(DATA, "vari_microlensing.parquet"))
kappa = 8.144
ul["theta_e"] = ul["paczynski3_einstein_radius"]
ul["theta_e_err"] = ul["paczynski3_einstein_radius_error"]
ul["theta_snr"] = ul["theta_e"] / ul["theta_e_err"]
ul["pi_e"] = np.hypot(ul["paczynski2_parallax_east"], ul["paczynski2_parallax_north"])
ul["pi_e_err"] = np.sqrt((ul["paczynski2_parallax_east"]*ul["paczynski2_parallax_east_error"])**2 + (ul["paczynski2_parallax_north"]*ul["paczynski2_parallax_north_error"])**2) / ul["pi_e"]
ul["pi_e_snr"] = ul["pi_e"] / ul["pi_e_err"]
ul["M_lens"] = ul["theta_e"] / (kappa * ul["pi_e"])
ul["M_lens_err"] = ul["M_lens"] * np.hypot(ul["theta_e_err"]/ul["theta_e"], ul["pi_e_err"]/ul["pi_e"])
ul["M_lens_snr"] = ul["M_lens"] / ul["M_lens_err"]

# Count how many rows have corrupted/underflow pi_e_err < 1e-4!
n_underflow = int((ul["pi_e_err"] < 1e-4).sum())
n_zero_e = int((ul["paczynski2_parallax_east_error"] == 0).sum())
n_zero_n = int((ul["paczynski2_parallax_north_error"] == 0).sum())
print(f"VARI_MICROLENSING NUMERICAL AUDIT (N={len(ul)}): pi_e_err < 1e-4: {n_underflow} ({100*n_underflow/len(ul):.1f}%), east_err==0: {n_zero_e}, north_err==0: {n_zero_n}")

flag_neg = ul["paczynski3_flag_negative"].fillna(False).astype(bool)
real_m = ul[(~flag_neg) & (ul["pi_e_err"] > 1e-4) & (ul["paczynski2_parallax_east_error"] > 1e-4) & (ul["paczynski2_parallax_north_error"] > 1e-4) & (ul["paczynski3_chi2_dof"] < 3.0) & (ul["theta_snr"] > 3.0) & (ul["pi_e_snr"] > 2.5)].copy()
print(f"REAL NON-DEGENERATE direct mass measurements (pi_e_err>1e-4, theta_snr>3, pi_e_snr>2.5, chi2<3): N={len(real_m)}")
cols = ["source_id", "paczynski2_g0", "paczynski2_te", "paczynski1_fs_g", "theta_e", "theta_snr", "pi_e", "pi_e_err", "pi_e_snr", "M_lens", "M_lens_err", "M_lens_snr", "paczynski3_chi2_dof"]
print(real_m.sort_values("M_lens", ascending=False)[cols].head(25).to_string(index=False))

# Check if there are massive lenses with M_lens > 3 M_sun and pi_e_err > 1e-4 even if pi_e_snr > 1.5!
real_bh = ul[(~flag_neg) & (ul["pi_e_err"] > 1e-4) & (ul["paczynski3_chi2_dof"] < 5.0) & (ul["theta_snr"] > 3.0) & (ul["M_lens"] > 2.5) & (ul["pi_e_snr"] > 1.5)].copy()
print(f"\nHigh-mass candidates (M_lens > 2.5 Msun, pi_e_err>1e-4, theta_snr>3, pi_e_snr>1.5): N={len(real_bh)}")
print(real_bh.sort_values("M_lens_snr", ascending=False)[cols].head(20).to_string(index=False))
