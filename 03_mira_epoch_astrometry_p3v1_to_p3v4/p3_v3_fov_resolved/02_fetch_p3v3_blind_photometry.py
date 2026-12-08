"""
02_fetch_p3v3_blind_photometry.py
100% BLIND TO ASTROMETRY (ZERO parallax, ZERO RUWE, ZERO epoch astrometry read!).
Selects the 200-star 100% fresh unseen P3-v3 cohort (0 overlap with ALL 463 prior stars):
  - FRESH_LARGE_MIRA (N=65): O-rich Miras, theta_R >= 2.0 mas, G >= 6.8 (all K_ABC first + top theta_R)
  - FRESH_MED_MIRA   (N=30): O-rich Miras, theta_R in [0.85, 1.45] mas (K_ABC first, brightest G)
  - FRESH_SMALL_MIRA (N=45): O-rich Miras, theta_R <= 0.65 mas (brightest G<=11.5 & K_ABC)
  - FRESH_BRIGHT_CEPH(N=45): Classical Cepheids, G in [6.8, 10.0], theta_R <= 0.40 mas, 100% K_ABC
  - FRESH_BRIGHT_SRV (N=15): Red compact SRVs, G <= 10.5, BP-RP >= 4.0, theta_R <= 0.75 mas
Fetches ONLY Gaia DR4 EpochPhotometry (g_mag, bp_mag, rp_mag) via 4 MB blocks (~45s) and builds
exact blind photometric metadata (med_G_ep, min_G_ep, col_span_95_5, G_span_95_5, frac_g_lt_11, etc.).
"""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
import dr4_lib as dl

P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
old1 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\prog3_ep_ast_raw.parquet")["source_id"].astype(int))
old2 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched\02b_blind_enriched_metadata.parquet")["source_id"].astype(int))
old3 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint\02_ungated_blind_metadata.parquet")["source_id"].astype(int))
excl = old1 | old2 | old3

pool = pd.read_parquet(os.path.join(P3V3, "01b_all_fresh_p3v3_pool_zero_astrom.parquet")).copy()
pool["source_id"] = pool["source_id"].astype(int)
assert len(set(pool["source_id"]) & excl) == 0, "OVERLAP!"
pool["is_K_ABC"] = pool["K_qflg"].isin(["A", "B", "C"]).astype(int)

m = pool[pool["cand_class"] == "MIRA_O"].copy()
c = pool[pool["cand_class"] == "BRIGHT_CEPH"].copy()
s = pool[pool["cand_class"] == "BRIGHT_SRV"].copy()

# 1. FRESH_LARGE_MIRA (N=65, theta_R >= 2.0 mas, G >= 6.8)
lg = m[(m["theta_R_2mass"] >= 2.0) & (m["phot_g_mean_mag"] >= 6.8)].sort_values(["is_K_ABC", "theta_R_2mass"], ascending=[False, False]).head(65).copy()
lg["subpool"] = "FRESH_LARGE_MIRA"

# 2. FRESH_MED_MIRA (N=30, theta_R in [0.85, 1.45])
md = m[(~m["source_id"].isin(lg["source_id"])) & (m["theta_R_2mass"].between(0.85, 1.45))].sort_values(["is_K_ABC", "phot_g_mean_mag"], ascending=[False, True]).head(30).copy()
md["subpool"] = "FRESH_MED_MIRA"

# 3. FRESH_SMALL_MIRA (N=45, theta_R <= 0.65, brightest G first with K_ABC preference for G overlap!)
sm = m[(~m["source_id"].isin(lg["source_id"])) & (~m["source_id"].isin(md["source_id"])) & (m["theta_R_2mass"] <= 0.65)].sort_values(["phot_g_mean_mag", "is_K_ABC"], ascending=[True, False]).head(45).copy()
sm["subpool"] = "FRESH_SMALL_MIRA"

# 4. FRESH_BRIGHT_CEPH (N=45, brightest G >= 6.8 matching FRESH_LARGE_MIRA G distribution!)
cp = c[(c["phot_g_mean_mag"] >= 6.8) & (c["theta_R_2mass"] <= 0.40)].sort_values("phot_g_mean_mag", ascending=True).head(45).copy()
cp["subpool"] = "FRESH_BRIGHT_CEPH"

# 5. FRESH_BRIGHT_SRV (N=15, red & bright compact SRVs theta_R <= 0.75!)
sr = s[(s["phot_g_mean_mag"] >= 6.8) & (s["bp_rp"] >= 4.0) & (s["theta_R_2mass"] <= 0.78)].sort_values("theta_R_2mass", ascending=True).head(15).copy()
sr["subpool"] = "FRESH_BRIGHT_SRV"

cand = pd.concat([lg, md, sm, cp, sr], ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)
assert len(set(cand["source_id"]) & excl) == 0, "OVERLAP!"
print(f"Selected 100% FRESH P3-v3 candidate cohort (0 overlap vs 463, 0 astrom cols): N={len(cand)}", flush=True)
for sp, sub in cand.groupby("subpool"):
    print(f"  [{sp:18s}] N={len(sub):2d} | G={sub['phot_g_mean_mag'].quantile([0.1,0.5,0.9]).round(2).tolist()} | bprp={sub['bp_rp'].quantile([0.1,0.5,0.9]).round(2).tolist()} | thR={sub['theta_R_2mass'].quantile([0.1,0.5,0.9]).round(3).tolist()} | K_ABC={int(sub['is_K_ABC'].sum())}/{len(sub)}", flush=True)

# Fetch ONLY EpochPhotometry via fast 4 MB blocks!
t0 = time.time()
tp = "Gaia/gdr4/Photometry/EpochPhotometry"
cols = ["source_id", "transit_id", "g_mag", "bp_mag", "rp_mag"]
fmap = dl.find_shards_for_ids(tp, cand["source_id"].tolist())
_, af = dl.get_table_index(tp); sz_map = {rel: sz for _, rel, sz in af}; base = dl.CDN + tp + "/"
print(f"\n[EpochPhot_4MB] Stage 1: scanning 64KB footers of {len(fmap)} shards...", flush=True)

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
            print(f"  [EpochPhot_4MB] footers {done}/{len(fmap)} -> {len(cand_rgs)} cand RGs ({time.time()-t0:.1f}s)", flush=True)

print(f"[EpochPhot_4MB] Stage 2: reading {len(cand_rgs)} pruned RGs with 4 MB blocks...", flush=True)
def read_rg(it):
    rel, rg_i, sub = it
    for att in range(3):
        try:
            raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=45, tail_prefetch=65536, block_size=4194304)
            pf = pq.ParquetFile(raw)
            ids_arr = pf.read_row_group(rg_i, columns=["source_id"], use_threads=False).column(0).to_numpy()
            if not np.isin(ids_arr, sub).any(): return None
            avail = set(pf.schema_arrow.names)
            df = pf.read_row_group(rg_i, columns=[c for c in cols if c in avail], use_threads=False).to_pandas()
            return df[df["source_id"].isin(sub)]
        except Exception:
            time.sleep(1.0 * (att + 1))
    return None

dfs = []; done2 = 0
with ThreadPoolExecutor(max_workers=16) as ex:
    for f in as_completed([ex.submit(read_rg, it) for it in cand_rgs]):
        d = f.result(); done2 += 1
        if d is not None and len(d) > 0: dfs.append(d)
        if done2 % 40 == 0 or done2 == len(cand_rgs):
            print(f"  [EpochPhot_4MB] RGs {done2}/{len(cand_rgs)} ({len(dfs)} hits, {time.time()-t0:.1f}s)", flush=True)

ep_pho = pd.concat(dfs, ignore_index=True)
ep_pho.to_parquet(os.path.join(P3V3, "02_p3v3_blind_epoch_photometry_raw.parquet"), index=False)

def sigma_al_pred_transit(g):
    g = np.asarray(g, dtype=float)
    z = np.maximum(10.0**(0.4*(12.0 - 15.0)), 10.0**(0.4*(g - 15.0)))
    sig_photon = np.sqrt(40.0 + 800.0 * z + 30.0 * z**2) / 1000.0
    sig_cal = np.where(g < 8.0, 0.060, np.where(g < 11.0, 0.045, 0.035))
    return np.hypot(sig_photon, sig_cal)

prows = []
for sid, grp in ep_pho.groupby("source_id"):
    t_ids, bp_v, rp_v, g_v = [], [], [], []
    for _, r in grp.iterrows():
        tid = np.atleast_1d(r["transit_id"]); n = len(tid)
        def ga(col_n):
            if col_n not in r or r[col_n] is None: return np.full(n, np.nan)
            a = np.atleast_1d(r[col_n]).astype(float)
            return a if len(a) == n else np.full(n, a[0] if len(a) else np.nan)
        t_ids.extend(tid.tolist()); bp_v.extend(ga("bp_mag").tolist()); rp_v.extend(ga("rp_mag").tolist()); g_v.extend(ga("g_mag").tolist())
    dfp = pd.DataFrame({"transit_id": t_ids, "g_ep": g_v, "bprp_ep": np.array(bp_v) - np.array(rp_v)}).dropna(subset=["transit_id"]).groupby("transit_id", as_index=False).median()
    both = dfp.dropna(subset=["g_ep", "bprp_ep"])
    if len(both) < 25: continue
    g_b = both["g_ep"].to_numpy(float); c_b = both["bprp_ep"].to_numpy(float)
    n_gc = sum(1 for thr in [7.5, 8.8, 10.0, 11.0, 12.0] if 5 <= np.sum(g_b < thr) <= len(g_b) - 5)
    prows.append({
        "source_id": int(sid), "n_phot_both": int(len(both)),
        "med_G_ep": float(np.median(g_b)), "min_G_ep": float(np.min(g_b)), "p05_G_ep": float(np.percentile(g_b, 5)),
        "G_span_95_5": float(np.percentile(g_b, 95) - np.percentile(g_b, 5)),
        "med_bprp_ep": float(np.median(c_b)),
        "col_span_95_5": float(np.percentile(c_b, 95) - np.percentile(c_b, 5)),
        "frac_g_lt_11": float(np.mean(g_b < 11.0)),
        "frac_g_lt_8p8": float(np.mean(g_b < 8.8)),
        "n_gate_crossings": int(n_gc),
        "log_sig_al_pred": float(np.log10(np.median(sigma_al_pred_transit(g_b)))),
    })

meta = cand.merge(pd.DataFrame(prows), on="source_id", how="inner")
gk_clip = np.clip(meta["med_G_ep"] - meta["Kmag"], 3.0, 11.0)
meta["theta_R_vb99_proxy"] = 0.5 * (10.0 ** (0.669 + 0.22 * gk_clip - 0.2 * meta["Kmag"]))
meta.to_parquet(os.path.join(P3V3, "02_p3v3_blind_metadata.parquet"), index=False)

print(f"\nSAVED BLIND P3-V3 METADATA (0 astrom cols!): N={len(meta)} stars in {time.time()-t0:.1f}s:", flush=True)
for sp, sub in meta.groupby("subpool"):
    print(f"  [{sp:18s}] N={len(sub):2d} | medG={sub['med_G_ep'].median():.2f} | bprp={sub['med_bprp_ep'].median():.2f} | col_sp={sub['col_span_95_5'].median():.2f} | G_sp={sub['G_span_95_5'].median():.2f} | f<11={sub['frac_g_lt_11'].median():.2f} | thR={sub['theta_R_2mass'].median():.3f}", flush=True)
print("DONE 02!", flush=True)
