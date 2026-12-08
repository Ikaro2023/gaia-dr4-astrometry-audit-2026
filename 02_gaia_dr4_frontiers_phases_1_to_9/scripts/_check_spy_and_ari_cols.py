import requests, io, pandas as pd
# 1. Check exact SPY tableb1 rows for Wolf 489 (WD1334+039), CD-32 5613 (WD0839-327), LAWD 26 (WD0752-676), LAWD 96 (WD2359-434)!
for label, coord in [
    ("Wolf 489",   "204.1328 +03.6794"),
    ("CD-32 5613", "130.3853 -32.9428"),
    ("LAWD 26",    "118.2882 -67.7924"),
    ("LAWD 96",    "000.5446 -43.1654"),
    ("van Maanen", "012.2912 +05.3886"),
]:
    r = requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
                     params={"-source": "J/A+A/638/A131/tableb1", "-c": coord, "-c.rs": "60", "-out.max": "20"}, timeout=20)
    lines = [ln for ln in r.text.splitlines() if not ln.startswith("#") and ln.strip()]
    print(f"=== SPY tableb1 near {label} ===")
    for ln in lines[:10]:
        print(" ", ln[:150])
# 2. Check ARI nss_two_body_orbit exact columns for 05f!
r2 = requests.post("https://gaia.ari.uni-heidelberg.de/tap/sync",
                   data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":"SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.nss_two_body_orbit'"}, timeout=20)
cols = [c.strip() for c in r2.text.splitlines()[1:]]
print("\nARI nss_two_body_orbit missing check:", [x for x in ["solution_type","parallax","parallax_error","efficiency","largest_gap_in_phase","n_edge_observations","astrometric_n_good_obs_al","bootstrap_probability","highest_peaks_ratio","tuwe","a_thiele_innes","semi_major_axis","inclination"] if x not in cols])
r3 = requests.post("https://gaia.ari.uni-heidelberg.de/tap/sync",
                   data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":"SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.gaia_source'"}, timeout=20)
cols_g = [c.strip() for c in r3.text.splitlines()[1:]]
print("ARI gaia_source missing check:", [x for x in ["ra","dec","phot_g_mean_mag","bp_rp","ag","ebpminrp","phot_bp_rp_excess_factor","ipd_gof_harmonic_amplitude","ipd_frac_multi_peak","ruwe","teff","logg"] if x not in cols_g])
