import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

print("=== PROBING STEP 3 SAMPLE SIZES & SCHEMAS ON ESA TAP ===")
queries = [
    ("d<150pc G<15.5 RUWE<1.3 NSS=0", "SELECT COUNT(*) AS n FROM gaiadr4.gaia_source WHERE parallax > 6.6667 AND parallax_over_error > 20 AND phot_g_mean_mag < 15.5 AND ruwe < 1.3 AND non_single_star = 0"),
    ("d<200pc G<15.0 RUWE<1.3 NSS=0 RV!=null", "SELECT COUNT(*) AS n FROM gaiadr4.gaia_source WHERE parallax > 5.0 AND parallax_over_error > 20 AND phot_g_mean_mag < 15.0 AND ruwe < 1.3 AND non_single_star = 0 AND radial_velocity IS NOT NULL"),
    ("d<250pc RV_err<1.5 RUWE<1.2 NSS=0", "SELECT COUNT(*) AS n FROM gaiadr4.gaia_source WHERE parallax > 4.0 AND parallax_over_error > 20 AND ruwe < 1.2 AND non_single_star = 0 AND radial_velocity IS NOT NULL AND radial_velocity_error < 1.5"),
    ("nss_multiplicity cols", "SELECT column_name, datatype FROM tap_schema.columns WHERE table_name = 'gaiadr4.nss_multiplicity'"),
    ("gaia_gap cols", "SELECT column_name, datatype FROM tap_schema.columns WHERE table_name = 'gaiadr4.gaia_gap'"),
    ("vari_compact_companion cols", "SELECT column_name, datatype FROM tap_schema.columns WHERE table_name = 'gaiadr4.vari_compact_companion'"),
    ("bh_two_body_orbit cols", "SELECT column_name, datatype FROM tap_schema.columns WHERE table_name = 'gaiadr4.bh_two_body_orbit'"),
]
for lbl, q in queries:
    try:
        df = dl.tap_df(q, timeout=40)
        if len(df) <= 5:
            print(f"[{lbl}]: {df.to_dict(orient='records')}")
        else:
            print(f"[{lbl}] ({len(df)} cols): {list(df['column_name'])}")
    except Exception as e:
        print(f"[{lbl}] ERR: {e}")
