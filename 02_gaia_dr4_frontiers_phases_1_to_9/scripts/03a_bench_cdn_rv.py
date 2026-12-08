import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl
import pyarrow.parquet as pq

reg_map, all_files = dl.get_table_index("Gaia/gdr4/GaiaSourceWithRv")
print(f"GaiaSourceWithRv: {len(all_files)} shards, sample0={all_files[0]}")
url0 = dl.CDN + "Gaia/gdr4/GaiaSourceWithRv/" + all_files[0][1]
t0 = time.time()
raw = dl.CachedHTTPRangeFile(url0, length=all_files[0][2])
pf = pq.ParquetFile(raw)
names = list(pf.schema_arrow.names)
print("Total cols:", len(names), "rows:", pf.metadata.num_rows)
want = [
    "source_id", "ra", "dec", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error",
    "pmra_pmdec_corr", "phot_g_mean_mag", "bp_rp", "ag", "ebpminrp", "teff", "mh",
    "ruwe", "astrometric_excess_noise", "ipd_frac_multi_peak", "ipd_gof_harmonic_amplitude",
    "blended", "unreliable_astrometry", "astrometry_origin",
    "radial_velocity", "radial_velocity_error", "rv_nb_transits", "rv_renormalised_gof",
    "rv_assumed_sb2", "fraction_double_lined"
]
use = [c for c in want if c in set(names)]
missing = [c for c in want if c not in set(names)]
print("Missing:", missing)
df0 = pf.read(columns=use).to_pandas()
sub0 = df0[(df0["parallax"] > 4.0) & (df0["parallax"] / df0["parallax_error"] > 20) & (df0["ruwe"] < 1.3)]
print(f"Columnar read took {time.time()-t0:.2f}s! rows={len(df0):,}, d<250pc clean={len(sub0):,}")
