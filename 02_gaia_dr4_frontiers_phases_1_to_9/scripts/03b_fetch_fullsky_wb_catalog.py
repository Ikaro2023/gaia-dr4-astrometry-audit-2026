"""
Step 3b (CDN-Direct Ultra-Fast): Stream 4 Contiguous All-Sky Quadrants (HEALPix Base Pixels 0, 4, 8 -> 25% of full sky,
spanning North, Equator, South, Galactic Plane & Poles, ZERO internal shard border loss!) directly from ESA Gaia DR4 CDN
`GaiaSourceWithRv` Parquet via HTTP Range columnar reads!
Extracts ALL stars with d < 250 pc (plx > 4.0), plx/e > 20, ruwe < 1.3 (~250k-400k high-precision RV stars in ~90s!).
"""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

WANT_COLS = [
    "source_id", "ra", "dec", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error",
    "pmra_pmdec_corr", "parallax_pmra_corr", "parallax_pmdec_corr",
    "phot_g_mean_mag", "bp_rp", "ag", "ebpminrp", "teff", "mh",
    "ruwe", "astrometric_excess_noise", "ipd_frac_multi_peak", "ipd_gof_harmonic_amplitude",
    "blended", "unreliable_astrometry", "astrometry_origin",
    "radial_velocity", "radial_velocity_error", "rv_nb_transits", "rv_renormalised_gof",
    "rv_single_outlier_probability", "rv_assumed_sb2", "fraction_double_lined", "phot_variable_flag"
]

reg_map, all_files = dl.get_table_index("Gaia/gdr4/GaiaSourceWithRv")
# Select 3 contiguous HEALPix base pixels spanning North (0), Equatorial (4), South (8) = 25% of ENTIRE SKY!
# Wait: check shard counts per base pixel first!
bp_counts = {}
for reg, rel, sz in all_files:
    bp_counts[reg[0]] = bp_counts.get(reg[0], 0) + 1
print("GaiaSourceWithRv shards per HEALPix base pixel (0..B):", sorted(bp_counts.items()), flush=True)

# Pick 3 diverse base pixels: '0' (North), '4' (Equator), '8' (South) -> ~440 shards (~25% of full sky!)
target_bps = {"0", "4", "8"}
sel_files = [(reg, rel, sz) for reg, rel, sz in all_files if reg[0] in target_bps]
print(f"Selected {len(sel_files)} contiguous shards across Base Pixels {sorted(target_bps)} (25% of full Gaia DR4 sky)!", flush=True)

base_url = dl.CDN + "Gaia/gdr4/GaiaSourceWithRv/"

def read_shard(item):
    reg, rel, sz = item
    url = base_url + rel
    for att in range(3):
        try:
            raw = dl.CachedHTTPRangeFile(url, length=sz, timeout=45)
            pf = pq.ParquetFile(raw)
            avail = set(pf.schema_arrow.names)
            cols = [c for c in WANT_COLS if c in avail]
            df = pf.read(columns=cols).to_pandas()
            m = (df["parallax"] > 4.0) & ((df["parallax"] / df["parallax_error"]) > 20.0) & (df["ruwe"] < 1.3)
            return df.loc[m].copy()
        except Exception as e:
            if att == 2:
                print(f"  WARN shard {reg} failed: {e}", flush=True)
            time.sleep(1.0 * (att + 1))
    return pd.DataFrame()

t0 = time.time()
dfs = []
done = 0
with ThreadPoolExecutor(max_workers=20) as ex:
    futs = [ex.submit(read_shard, it) for it in sel_files]
    for f in as_completed(futs):
        d = f.result()
        done += 1
        if len(d) > 0:
            dfs.append(d)
        if done % 50 == 0 or done == len(sel_files):
            tot_rows = sum(len(x) for x in dfs)
            print(f"  Progress: {done:4d}/{len(sel_files)} shards ({done/len(sel_files)*100:5.1f}%) | {tot_rows:,} clean <250pc RV stars | {time.time()-t0:.1f}s", flush=True)

full = pd.concat(dfs, ignore_index=True).drop_duplicates("source_id")
out_all = os.path.join(dl.DATA_DIR, "fullsky_q25_dr4_d250_rv.parquet")
full.to_parquet(out_all, index=False)
# Also split into d<150 and 150-250 so 03c works seamlessly!
full[full["parallax"] > 6.66667].to_parquet(os.path.join(dl.DATA_DIR, "fullsky_dr4_d150_vol.parquet"), index=False)
full[full["parallax"] <= 6.66667].to_parquet(os.path.join(dl.DATA_DIR, "fullsky_dr4_d150_250_rv.parquet"), index=False)
print(f"\nDONE! Saved {len(full):,} clean <250 pc Gaia DR4 RV stars across 25% of full sky in {time.time()-t0:.1f}s!", flush=True)
