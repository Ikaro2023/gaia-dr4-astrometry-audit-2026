import os, sys, math
import numpy as np, pandas as pd
import pyarrow.parquet as pq, requests

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
import dr4_lib as dl

# 1. Check schema of EpochAstrometryGoldenSample for FOV column name!
tp = "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample"
_, af = dl.get_table_index(tp)
raw = dl.CachedHTTPRangeFile(dl.CDN + tp + "/" + af[0][1], length=af[0][2], session=requests.Session(), timeout=15, tail_prefetch=65536)
pf = pq.ParquetFile(raw)
print("Schema cols:", pf.schema_arrow.names, flush=True)

# 2. Check Gaia transit_id bit encoding for FOV! (Standard Gaia DPAC: bits 16..16 or bit 0? Let's test ALL bits 0..62 against PFOV->FFOV 106.5m pairs!)
trans = pd.read_parquet(os.path.join(OUT, "04_ungated_merged_transits.parquet"))
pairs_diff, pairs_same = [], []
for sid, grp in trans.groupby("source_id"):
    grp = grp.sort_values("t_days_2010")
    td = grp["t_days_2010"].to_numpy(float); tid = grp["transit_id"].to_numpy(np.int64)
    for i in range(len(td) - 1):
        dt = td[i+1] - td[i]
        if 0.05 <= dt <= 0.10: pairs_diff.append((tid[i], tid[i+1]))
        elif 0.22 <= dt <= 0.28: pairs_same.append((tid[i], tid[i+1]))

print(f"Found {len(pairs_diff)} PFOV->FFOV (106m) pairs and {len(pairs_same)} SAME-FOV (6h) pairs", flush=True)
for bit in range(63):
    d_flip = np.mean([((a >> bit) & 1) != ((b >> bit) & 1) for a, b in pairs_diff])
    s_same = np.mean([((a >> bit) & 1) == ((b >> bit) & 1) for a, b in pairs_same])
    if d_flip > 0.95 and s_same > 0.95:
        print(f"  EXACT FOV BIT FOUND: bit {bit} | diff_flip={d_flip:.4f}, same_match={s_same:.4f} | PFOV bit val={np.mean([(a>>bit)&1 for a,_ in pairs_diff]):.4f}", flush=True)