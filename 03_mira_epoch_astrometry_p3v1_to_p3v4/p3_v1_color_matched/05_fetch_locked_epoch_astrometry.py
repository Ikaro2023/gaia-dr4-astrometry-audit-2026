"""
05_fetch_locked_epoch_astrometry.py
UNBLINDING STEP (executes strictly AFTER P3_COLOR_MATCHED_PREREG_LOCK.json is locked & hashed!).
1) Fixes the N=16->N=15 textual typo in lock metadata (zero cohort/criterion change) and writes final lock SHA-256
   strictly BEFORE opening any astrometry CDN shard.
2) Fetches raw Gaia DR4 EpochAstrometryGoldenSample transits for ALL 266 locked source_ids using
   two-stage 64KB footer pruning + as_completed, and collapses 9-CCD rows via exact AEN-free IVW
   over used_by_agis_al == True (preserving exact per-transit t_days, t_yr, psi_rad, pf, y, sig_formal, sig_tr,
   cf_al, blended_frac, multipeak_frac).
3) Merges with the already-cached EpochPhotometry (instantaneous G(t) and BP-RP(t)) and saves the
   immutable unblinded transit dataset for Step 4.
"""
import hashlib, json, math, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
import dr4_lib as dl

P3DIR = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched"
lock_path = os.path.join(P3DIR, "P3_COLOR_MATCHED_PREREG_LOCK.json")

# 1. Reconcile exact N=15 label in lock before fetching a single astrometry byte!
lock = json.loads(open(lock_path, "r", encoding="utf-8").read())
n_pairs = len(lock["cohorts"]["arm_A1_primary_pairs"])
lock["confirmatory_gates_intersection_union"]["G_MATCH"]["cohort"] = f"Arm A1-Primary (N={n_pairs} O-rich matched Mira pairs)"
lock["confirmatory_gates_intersection_union"]["G_MATCH"]["pass_criteria"][2] = (
    f"Co-primary: paired shift in calibrated z_i > 0 with two-sided Wilcoxon p < 0.01 "
    f"(pre-unblinding synthetic power at c=0.06 is 8% for N={n_pairs} pairs [<80%], so non-pass on G_MATCH alone is pre-declared INCONCLUSIVE/UNDERPOWERED rather than FAIL!)"
)
lock_bytes = json.dumps(lock, indent=2).encode("utf-8")
open(lock_path, "wb").write(lock_bytes)
lock_sha = hashlib.sha256(lock_bytes).hexdigest()
open(os.path.join(P3DIR, "P3_COLOR_MATCHED_PREREG_LOCK.sha256"), "w").write(f"{lock_sha}  P3_COLOR_MATCHED_PREREG_LOCK.json\n")
print(f"FINAL PRE-UNBLINDING LOCK SHA-256 = {lock_sha} (Arm A1-Primary = {n_pairs} pairs, Total targets = {len(lock['cohorts']['all_target_sids'])})", flush=True)

# 2. Fetch raw EpochAstrometryGoldenSample for all 266 locked source_ids!
target_sids = [int(s) for s in lock["cohorts"]["all_target_sids"]]
ast_raw_path = os.path.join(P3DIR, "05_locked_epoch_astrometry_raw.parquet")
if os.path.exists(ast_raw_path):
    ep_ast = pd.read_parquet(ast_raw_path)
    print(f"Loaded existing {ast_raw_path}: {len(ep_ast)} rows, {ep_ast['source_id'].nunique()} stars", flush=True)
else:
    table_path = "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample"
    cols = [
        "source_id", "transit_id", "obs_time_tcb", "scan_pos_angle", "parallax_factor_al",
        "centroid_pos_al", "centroid_pos_error_al", "used_by_agis_al", "g_mag",
        "colour_factor_al", "agis_source_excess_noise", "blended", "multipeak"
    ]
    t0 = time.time()
    fmap = dl.find_shards_for_ids(table_path, target_sids)
    _, all_f = dl.get_table_index(table_path)
    sz_map = {rel: sz for _, rel, sz in all_f}
    base = dl.CDN + table_path + "/"
    print(f"[EpochAstro] Stage 1: scanning 64KB footers across {len(fmap)} shards...", flush=True)

    def scan_footer(item):
        rel, sids = item
        sids_l = list(sids)
        try:
            raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=15, tail_prefetch=65536)
            pf = pq.ParquetFile(raw)
            ci = list(pf.schema_arrow.names).index("source_id")
            hits = []
            for rg_i in range(pf.num_row_groups):
                st = pf.metadata.row_group(rg_i).column(ci).statistics
                if st and st.has_min_max:
                    sub = [s for s in sids_l if st.min <= s <= st.max]
                    if sub: hits.append((rel, rg_i, sub))
                else:
                    hits.append((rel, rg_i, sids_l))
            return hits
        except Exception:
            return []

    cand_rgs = []
    done = 0
    with ThreadPoolExecutor(max_workers=32) as ex:
        for f in as_completed([ex.submit(scan_footer, it) for it in fmap.items()]):
            cand_rgs.extend(f.result())
            done += 1
            if done % 300 == 0 or done == len(fmap):
                print(f"  [EpochAstro] footers {done}/{len(fmap)} -> {len(cand_rgs)} cand RGs ({time.time()-t0:.1f}s)", flush=True)

    print(f"[EpochAstro] Stage 2: reading ONLY {len(cand_rgs)} pruned RGs...", flush=True)
    def read_rg(item):
        rel, rg_i, sub = item
        for att in range(3):
            try:
                raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=45, tail_prefetch=65536)
                pf = pq.ParquetFile(raw)
                ids_arr = pf.read_row_group(rg_i, columns=["source_id"], use_threads=False).column(0).to_numpy()
                if not np.isin(ids_arr, sub).any():
                    return None
                avail = set(pf.schema_arrow.names)
                use_cols = [c for c in cols if c in avail]
                df = pf.read_row_group(rg_i, columns=use_cols, use_threads=False).to_pandas()
                return df[df["source_id"].isin(sub)]
            except Exception:
                time.sleep(1.0 * (att + 1))
        return None

    dfs = []
    done2 = 0
    with ThreadPoolExecutor(max_workers=16) as ex:
        for f in as_completed([ex.submit(read_rg, it) for it in cand_rgs]):
            d = f.result()
            done2 += 1
            if d is not None and len(d) > 0:
                dfs.append(d)
            if done2 % 40 == 0 or done2 == len(cand_rgs):
                print(f"  [EpochAstro] RGs {done2}/{len(cand_rgs)} ({len(dfs)} hits, {time.time()-t0:.1f}s)", flush=True)
    ep_ast = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
    ep_ast.to_parquet(ast_raw_path, index=False)
    print(f"Saved {ast_raw_path}: {len(ep_ast)} rows across {ep_ast['source_id'].nunique()} / {len(target_sids)} stars in {time.time()-t0:.1f}s!", flush=True)

# 3. Collapse 9-CCD raw astrometry per transit (include_aen=False, using exact conservative max(sig_formal, sig_emp) AND storing sig_formal!)
print("\nCollapsing 9-CCD astrometry and merging with cached EpochPhotometry...", flush=True)
ep_pho = pd.read_parquet(os.path.join(P3DIR, "02_blind_epoch_photometry_raw.parquet"))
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
merged_path = os.path.join(P3DIR, "05_locked_merged_transits.parquet")
merged.to_parquet(merged_path, index=False)
counts = merged.groupby("source_id").size()
n_ge25 = int((counts >= 25).sum())
print(f"SAVED {merged_path}: {len(merged)} matched transits across {len(counts)} stars ({n_ge25} stars with >=25 matched transits)!", flush=True)
print("DONE 05!", flush=True)
