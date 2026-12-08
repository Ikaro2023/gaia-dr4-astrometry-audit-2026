"""
04_fetch_p3v3_epoch_astrometry.py
UNBLINDING STEP — runs STRICTLY AFTER P3_V3_FOV_RESOLVED_PREREG_LOCK.json is frozen & SHA-256 verified!
Fetches raw Gaia DR4 EpochAstrometryGoldenSample for ALL 200 locked fresh P3-v3 stars INCLUDING
physical hardware telemetry columns (`gates`, `g_class`, `blended`, `multipeak`, `nu_eff_used_in_astrometry`).
Uses 2 MB read-ahead HTTP Range blocks + 24 workers, collapses 9-CCD rows via exact AEN-free IVW over
used_by_agis_al == True while extracting per-transit physical hardware `hw_gate` (mode over AGIS CCDs)
and `hw_g_class`, and merges with cached blind EpochPhotometry.
"""
import hashlib, json, os, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
import dr4_lib as dl

P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
LOCK_PATH = os.path.join(P3V3, "P3_V3_FOV_RESOLVED_PREREG_LOCK.json")
EXPECTED_LOCK_SHA = "61a1816293d3e495ae4c325aed76e74966712191fd9f0bf73c1a541f35e7711c"

raw_lock = open(LOCK_PATH, "rb").read()
actual_sha = hashlib.sha256(raw_lock).hexdigest()
assert actual_sha == EXPECTED_LOCK_SHA, f"LOCK SHA MISMATCH: {actual_sha}"
lock = json.loads(raw_lock.decode("utf-8"))
target_sids = [int(s) for s in lock["cohorts"]["all_200_target_sids"]]
print(f"VERIFIED P3-V3 LOCK SHA-256 = {actual_sha} | Unblinding {len(target_sids)} locked fresh stars (with hardware gates & g_class)...", flush=True)

ast_raw_path = os.path.join(P3V3, "04_p3v3_epoch_astrometry_raw.parquet")
if os.path.exists(ast_raw_path):
    ep_ast = pd.read_parquet(ast_raw_path)
    print(f"Loaded cached {ast_raw_path}: {len(ep_ast)} rows across {ep_ast['source_id'].nunique()} stars", flush=True)
else:
    tp = "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample"
    cols = [
        "source_id", "transit_id", "obs_time_tcb", "scan_pos_angle", "parallax_factor_al",
        "centroid_pos_al", "centroid_pos_error_al", "used_by_agis_al", "g_mag", "colour_factor_al",
        "gates", "g_class", "blended", "multipeak", "nu_eff_used_in_astrometry",
    ]
    t0 = time.time()
    fmap = dl.find_shards_for_ids(tp, target_sids)
    _, af = dl.get_table_index(tp)
    sz_map = {rel: sz for _, rel, sz in af}
    base = dl.CDN + tp + "/"
    print(f"[EpochAstro_2MB] Stage 1: scanning 64KB footers of {len(fmap)} shards...", flush=True)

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
            if done % 300 == 0 or done == len(fmap):
                print(f"  [EpochAstro_2MB] footers {done}/{len(fmap)} -> {len(cand_rgs)} cand RGs ({time.time()-t0:.1f}s)", flush=True)

    print(f"[EpochAstro_2MB] Stage 2: reading ONLY {len(cand_rgs)} pruned RGs with 2 MB read-ahead (24 workers)...", flush=True)
    def read_rg(it):
        rel, rg_i, sub = it
        for att in range(3):
            try:
                raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=60, tail_prefetch=65536, block_size=2097152)
                pf = pq.ParquetFile(raw)
                ids_arr = pf.read_row_group(rg_i, columns=["source_id"], use_threads=False).column(0).to_numpy()
                if not np.isin(ids_arr, sub).any(): return None
                avail = set(pf.schema_arrow.names)
                use_cols = [c for c in cols if c in avail]
                df = pf.read_row_group(rg_i, columns=use_cols, use_threads=False).to_pandas()
                return df[df["source_id"].isin(sub)]
            except Exception:
                time.sleep(1.5 * (att + 1))
        return None

    dfs = []; done2 = 0
    with ThreadPoolExecutor(max_workers=24) as ex:
        for f in as_completed([ex.submit(read_rg, it) for it in cand_rgs]):
            d = f.result(); done2 += 1
            if d is not None and len(d) > 0: dfs.append(d)
            if done2 % 20 == 0 or done2 == len(cand_rgs):
                print(f"  [EpochAstro_2MB] RGs {done2}/{len(cand_rgs)} ({len(dfs)} hits, {time.time()-t0:.1f}s)", flush=True)

    ep_ast = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
    ep_ast.to_parquet(ast_raw_path, index=False)
    print(f"Saved {ast_raw_path}: {len(ep_ast)} rows across {ep_ast['source_id'].nunique()}/{len(target_sids)} stars in {time.time()-t0:.1f}s!", flush=True)

# Collapse 9-CCD astrometry + extract exact physical hardware gates & g_class per transit!
print("\nCollapsing 9-CCD astrometry (with physical hardware gates, g_class, nu_eff) & merging EpochPhotometry...", flush=True)
ep_pho = pd.read_parquet(os.path.join(P3V3, "02_p3v3_blind_epoch_photometry_raw.parquet"))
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

# Extract per-transit hardware telemetry (hw_gate mode over AGIS CCDs, hw_g_class, nu_eff_used)
hw_rows = []
for _, r in ep_ast.iterrows():
    tid = int(r["transit_id"]); sid = int(r["source_id"])
    g_arr = r["gates"] if ("gates" in r and r["gates"] is not None) else []
    u_arr = r["used_by_agis_al"] if ("used_by_agis_al" in r and r["used_by_agis_al"] is not None) else []
    g_l = np.atleast_1d(g_arr); u_l = np.atleast_1d(u_arr)
    if len(g_l) == len(u_l) and len(g_l) > 0:
        valid_g = [int(x) for x, u in zip(g_l, u_l) if bool(u) and pd.notna(x)]
    else:
        valid_g = [int(x) for x in g_l if pd.notna(x)]
    hw_gate = int(Counter(valid_g).most_common(1)[0][0]) if valid_g else -1
    hw_g_class = int(r["g_class"]) if ("g_class" in r and pd.notna(r["g_class"])) else -1
    nu_eff = float(r["nu_eff_used_in_astrometry"]) if ("nu_eff_used_in_astrometry" in r and pd.notna(r["nu_eff_used_in_astrometry"])) else np.nan
    hw_rows.append({"source_id": sid, "transit_id": tid, "hw_gate": hw_gate, "hw_g_class": hw_g_class, "nu_eff_used": nu_eff})
hw_df = pd.DataFrame(hw_rows).drop_duplicates(["source_id", "transit_id"])

ast_parts = []
for sid, grp in ep_ast.groupby("source_id"):
    d = dl.collapse_to_transits(grp, only_agis=True, include_aen=False)
    if len(d) == 0: continue
    d["source_id"] = int(sid)
    ast_parts.append(d)
ast_tr = pd.concat(ast_parts, ignore_index=True)
ast_tr = ast_tr.merge(hw_df, on=["source_id", "transit_id"], how="left")

merged = ast_tr.merge(pho_tr, on=["source_id", "transit_id"], how="inner")
merged = merged.dropna(subset=["y", "sig", "sig_formal", "psi_rad", "pf", "t_days_2010", "t_yr_2017_5", "colour_factor_al", "g_ep", "bprp_ep", "hw_gate"]).copy()
merged["hw_gate"] = merged["hw_gate"].astype(int)
merged["hw_g_class"] = merged["hw_g_class"].fillna(-1).astype(int)
merged = merged.sort_values(["source_id", "t_days_2010"]).reset_index(drop=True)
mp = os.path.join(P3V3, "04_p3v3_merged_transits.parquet")
merged.to_parquet(mp, index=False)
cnts = merged.groupby("source_id").size()
print(f"SAVED {mp}: {len(merged)} matched transits across {len(cnts)} stars ({int((cnts>=25).sum())} stars >= 25 transits)!", flush=True)
print(f"Hardware gates value counts across all transits: {merged['hw_gate'].value_counts().head(10).to_dict()}", flush=True)
print(f"Hardware g_class value counts across all transits: {merged['hw_g_class'].value_counts().head(10).to_dict()}", flush=True)
print("DONE 04!", flush=True)
