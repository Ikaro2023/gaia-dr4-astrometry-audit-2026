"""
04_fetch_ungated_epoch_astrometry.py
UNBLINDING STEP (runs strictly AFTER P3_V2_UNGATED_PREREG_LOCK.json is locked & SHA-256 verified!).
Fetches raw Gaia DR4 EpochAstrometryGoldenSample transits for ALL 155 locked ungated O-rich Miras
using 4 MB read-ahead HTTP Range blocks + ONLY the 10 required astrometric columns, collapses 9-CCD rows
via exact AEN-free IVW over used_by_agis_al == True, and merges with cached EpochPhotometry.
"""
import hashlib, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
import dr4_lib as dl

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
LOCK_PATH = os.path.join(OUT, "P3_V2_UNGATED_PREREG_LOCK.json")
EXPECTED_SHA = "7ea2c016aff9c66b23c40bec5b1e478e955bea8ef0237559463a810a1576b589"

raw_lock = open(LOCK_PATH, "rb").read()
actual_sha = hashlib.sha256(raw_lock).hexdigest()
assert actual_sha == EXPECTED_SHA, f"LOCK SHA MISMATCH: {actual_sha}"
lock = json.loads(raw_lock.decode("utf-8"))
target_sids = [int(s) for s in lock["cohorts"]["all_155_target_sids"]]
print(f"VERIFIED P3-V2 LOCK SHA-256 = {actual_sha} | Fetching {len(target_sids)} locked ungated Miras...", flush=True)

ast_raw_path = os.path.join(OUT, "04_ungated_epoch_astrometry_raw.parquet")
if os.path.exists(ast_raw_path):
    ep_ast = pd.read_parquet(ast_raw_path)
    print(f"Loaded cached {ast_raw_path}: {len(ep_ast)} rows across {ep_ast['source_id'].nunique()} stars", flush=True)
else:
    tp = "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample"
    cols = [
        "source_id", "transit_id", "obs_time_tcb", "scan_pos_angle", "parallax_factor_al",
        "centroid_pos_al", "centroid_pos_error_al", "used_by_agis_al", "g_mag", "colour_factor_al"
    ]
    t0 = time.time()
    fmap = dl.find_shards_for_ids(tp, target_sids)
    _, all_f = dl.get_table_index(tp)
    sz_map = {rel: sz for _, rel, sz in all_f}
    base = dl.CDN + tp + "/"
    print(f"[EpochAstro_4MB] Stage 1: scanning 64KB footers of {len(fmap)} shards...", flush=True)

    def scan_f(it):
        rel, sids = it; sids_l = list(sids)
        try:
            raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=15, tail_prefetch=65536)
            pf = pq.ParquetFile(raw); ci = list(pf.schema_arrow.names).index("source_id")
            out = []
            for rg_i in range(pf.num_row_groups):
                st = pf.metadata.row_group(rg_i).column(ci).statistics
                sub = [s for s in sids_l if st.min <= s <= st.max] if (st and st.has_min_max) else sids_l
                if sub: out.append((rel, rg_i, sub))
            return out
        except Exception: return []

    cand_rgs = []; done = 0
    with ThreadPoolExecutor(max_workers=32) as ex:
        for f in as_completed([ex.submit(scan_f, it) for it in fmap.items()]):
            cand_rgs.extend(f.result()); done += 1
            if done % 250 == 0 or done == len(fmap):
                print(f"  [EpochAstro_4MB] footers {done}/{len(fmap)} -> {len(cand_rgs)} cand RGs ({time.time()-t0:.1f}s)", flush=True)

    print(f"[EpochAstro_256KB] Stage 2: reading ONLY {len(cand_rgs)} pruned RGs with 256 KB read-ahead...", flush=True)
    def read_rg(it):
        rel, rg_i, sub = it
        for att in range(3):
            try:
                raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=45, tail_prefetch=65536, block_size=262144)
                pf = pq.ParquetFile(raw)
                ids_arr = pf.read_row_group(rg_i, columns=["source_id"], use_threads=False).column(0).to_numpy()
                if not np.isin(ids_arr, sub).any(): return None
                avail = set(pf.schema_arrow.names)
                use_cols = [c for c in cols if c in avail]
                df = pf.read_row_group(rg_i, columns=use_cols, use_threads=False).to_pandas()
                return df[df["source_id"].isin(sub)]
            except Exception:
                time.sleep(1.0 * (att + 1))
        return None

    dfs = []; done2 = 0
    with ThreadPoolExecutor(max_workers=16) as ex:
        for f in as_completed([ex.submit(read_rg, it) for it in cand_rgs]):
            d = f.result(); done2 += 1
            if d is not None and len(d) > 0: dfs.append(d)
            if done2 % 15 == 0 or done2 == len(cand_rgs):
                print(f"  [EpochAstro_256KB] RGs {done2}/{len(cand_rgs)} ({len(dfs)} hits, {time.time()-t0:.1f}s)", flush=True)

    ep_ast = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
    ep_ast.to_parquet(ast_raw_path, index=False)
    print(f"Saved {ast_raw_path}: {len(ep_ast)} rows across {ep_ast['source_id'].nunique()}/{len(target_sids)} stars in {time.time()-t0:.1f}s!", flush=True)

# Collapse 9-CCD astrometry and merge with cached blind EpochPhotometry
print("\nCollapsing 9-CCD astrometry and merging with cached EpochPhotometry...", flush=True)
ep_pho = pd.read_parquet(os.path.join(OUT, "02_ungated_blind_epoch_photometry_raw.parquet"))
pho_rows = []
for sid, grp in ep_pho.groupby("source_id"):
    t_ids, bp_v, rp_v, g_v = [], [], [], []
    for _, r in grp.iterrows():
        tid = np.atleast_1d(r["transit_id"]); n = len(tid)
        def ga(c):
            if c not in r or r[c] is None: return np.full(n, np.nan)
            a = np.atleast_1d(r[c]).astype(float)
            return a if len(a) == n else np.full(n, a[0] if len(a) else np.nan)
        t_ids.extend(tid.tolist()); bp_v.extend(ga("bp_mag").tolist()); rp_v.extend(ga("rp_mag").tolist()); g_v.extend(ga("g_mag").tolist())
    dfp = pd.DataFrame({"source_id": int(sid), "transit_id": t_ids, "g_ep": g_v, "bprp_ep": np.array(bp_v) - np.array(rp_v)}).dropna(subset=["transit_id"]).groupby(["source_id", "transit_id"], as_index=False).median()
    pho_rows.append(dfp)
pho_tr = pd.concat(pho_rows, ignore_index=True)

ast_parts = []
for sid, grp in ep_ast.groupby("source_id"):
    d = dl.collapse_to_transits(grp, only_agis=True, include_aen=False)
    if len(d) == 0: continue
    d["source_id"] = int(sid)
    ast_parts.append(d)
ast_tr = pd.concat(ast_parts, ignore_index=True)

merged = ast_tr.merge(pho_tr, on=["source_id", "transit_id"], how="inner")
merged = merged.dropna(subset=["y", "sig", "sig_formal", "psi_rad", "pf", "t_days_2010", "t_yr_2017_5", "colour_factor_al", "g_ep", "bprp_ep"]).copy()
merged = merged.sort_values(["source_id", "t_days_2010"]).reset_index(drop=True)
mp = os.path.join(OUT, "04_ungated_merged_transits.parquet")
merged.to_parquet(mp, index=False)
cnts = merged.groupby("source_id").size()
print(f"SAVED {mp}: {len(merged)} matched transits across {len(cnts)} stars ({int((cnts>=25).sum())} stars with >=25 matched transits)!", flush=True)
print("DONE 04!", flush=True)
