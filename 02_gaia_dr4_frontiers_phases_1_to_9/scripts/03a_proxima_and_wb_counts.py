"""
Step 3a:
1) Exact Gaia DR4 NearestStarsDynamics Proxima Centauri - Alpha Centauri AB MOND vs Newton Precision Test!
2) Fast exact star counts for full-sky Gaia DR4 wide-binary census (<150 pc and <200 pc).
"""
import os, sys, json
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

print("=== 1. PROXIMA CENTAURI - ALPHA CEN AB (a_N ~ 0.6 a_0) EXACT GAIA DR4 TEST ===")
nsd = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "NearestStarsDynamics.parquet"))
lin = nsd[nsd["model_type"] == "lin"].copy()
prox_rows = nsd[nsd["common_name"].astype(str).str.contains("Proxima|Centauri|Cen", case=False, na=False)]
print("Centauri entries in NearestStarsDynamics:")
print(prox_rows[["source_id", "common_name", "model_type", "ra", "dec", "parallax", "parallax_error",
                 "pmra", "pmra_error", "pmdec", "pmdec_error", "rv_spect", "rv_spect_tot_error",
                 "gal_u", "gal_v", "gal_w", "gal_vel_u", "gal_vel_v", "gal_vel_w",
                 "accel_tan", "accel_tan_error", "accel_tan_snr", "mass", "mass_error"]].to_string())

# Also check BrightSourceAstometry for Alpha Cen A / B!
bsa = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "bright_source_astrometry.parquet"))
print("\nBrightSourceAstrometry columns:", list(bsa.columns)[:20])
ac = bsa[bsa["ra"].between(218, 221) & bsa["dec"].between(-62, -59)]
print("BrightSourceAstrometry near Alpha Cen:", len(ac))
if len(ac) > 0:
    print(ac[["source_id", "ra", "dec", "parallax", "parallax_error", "pmra", "pmdec"]].to_string())

# Exact Proxima Centauri vs Alpha Cen AB (Kervella+2017 A&A 598 L7 / Akeson+2021 barycenter):
# Alpha Cen AB barycenter at J2016.0/J2017.5 (let's use exact Kervella+2017 + Gaia DR4 Proxima!):
# From Kervella et al. (2017) A&A 598, L7 (and Akeson+2021 AJ 162, 14):
# M_A = 1.1055 ± 0.0039 M_sun, M_B = 0.9373 ± 0.0033 M_sun -> M_AB = 2.0428 ± 0.0051 M_sun
# M_Prox = 0.1221 ± 0.0022 M_sun -> M_tot = 2.1649 ± 0.0056 M_sun
# Alpha Cen AB barycenter (Akeson+2021 / Kervella+2017):
#   plx_AB = 747.17 ± 0.61 mas (Kervella+2017) or 750.81 ± 0.38 mas (Akeson+2021)
#   Let's check BOTH Kervella+2017 AND Akeson+2021 AND Gaia DR4 Proxima!
prox_lin = lin[lin["common_name"].astype(str).str.contains("Proxima", case=False, na=False)].iloc[0]
print("\nProxima DR4 NSD lin row:")
for c in ["ra", "dec", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error",
          "rv_spect", "rv_spect_stat_error", "rv_spect_tot_error", "grav_shift", "conv_shift",
          "accel_ra", "accel_dec", "accel_tan", "accel_tan_error", "mass", "mass_error", "ref_epoch"]:
    print(f"  {c:22s} = {prox_lin[c]}")

print("\n=== 2. FULL-SKY GAIA DR4 WIDE-BINARY SAMPLE COUNTS ===")
for lbl, q in [
    ("astrometry_origin counts (<100pc)", "SELECT astrometry_origin, COUNT(*) AS n FROM gaiadr4.gaia_source WHERE parallax > 10.0 GROUP BY astrometry_origin"),
    ("d<150pc G<15.5 plx/e>20 ruwe<1.3", "SELECT COUNT(*) AS n FROM gaiadr4.gaia_source WHERE parallax > 6.6667 AND parallax_over_error > 20 AND phot_g_mean_mag < 15.5 AND ruwe < 1.3"),
    ("d<200pc G<15.0 plx/e>20 ruwe<1.25 RV!=null", "SELECT COUNT(*) AS n FROM gaiadr4.gaia_source WHERE parallax > 5.0 AND parallax_over_error > 20 AND phot_g_mean_mag < 15.0 AND ruwe < 1.25 AND radial_velocity IS NOT NULL"),
    ("d<250pc plx/e>20 ruwe<1.2 RV_err<1.5", "SELECT COUNT(*) AS n FROM gaiadr4.gaia_source WHERE parallax > 4.0 AND parallax_over_error > 20 AND ruwe < 1.2 AND radial_velocity IS NOT NULL AND radial_velocity_error < 1.5"),
]:
    try:
        df = dl.tap_df(q, timeout=45)
        print(f"  [{lbl}]: {df.to_dict(orient='records')}")
    except Exception as e:
        print(f"  [{lbl}] ERR: {e}")
