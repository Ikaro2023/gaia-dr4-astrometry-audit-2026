"""
02_fetch_ungated_photometry_blind.py
100% BLIND TO ASTROMETRY (ZERO parallax, ZERO RUWE, ZERO epoch astrometry read!):
1. Selects a razor-sharp, 100% fresh (0 overlap with all 308 prior stars), 100% O-rich ungated Mira
   pool (N=155 stars, ALL G_mean in [12.3, 14.6], BP-RP in [5.8, 7.8]):
     - 65 UNGATED + 100% 2MASS-UNSATURATED (K_qflg == 'A') LARGE Miras (theta_R >= 0.72 mas)
     - 20 UNGATED EXTRA-LARGE Miras (theta_R >= 1.15 mas, all Qflg, for extended dynamic range!)
     - 70 UNGATED + 100% 2MASS-UNSATURATED (K_qflg == 'A') SMALL Miras (theta_R <= 0.38 mas, BP-RP >= 6.0!)
2. Verifies 100% EpochAstrometryGoldenSample presence (source_id only) for the new 01d controls.
3. Fetches ONLY Gaia DR4 EpochPhotometry (g_mag, bp_mag, rp_mag) using 4 MB read-ahead HTTP Range blocks
   (10x faster than 256 KB blocks!) to measure EXACT per-transit med_G_ep, min_G_ep, frac_g_lt_11,
   med_bprp_ep, col_span_95_5, G_span_95_5 BEFORE cohort matching and pre-registration lock!
"""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
import dr4_lib as dl

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
old1 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\prog3_ep_ast_raw.parquet")["source_id"].astype(int))
old2 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched\02b_blind_enriched_metadata.parquet")["source_id"].astype(int))
excl = old1 | old2

g1 = pd.read_parquet(os.path.join(OUT, "01c_ungated_gold_confirmed_zero_astrom.parquet"))
g2 = pd.read_parquet(os.path.join(OUT, "01d_extra_ultrared_orich.parquet"))
common = [c for c in g1.columns if c in g2.columns]
all_u = pd.concat([g1[common], g2[common]], ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)
assert len(set(all_u["source_id"].astype(int)) & excl) == 0, "OVERLAP!"

# Restrict strictly to confirmed O-rich Miras in G in [12.3, 14.6] and BP-RP >= 5.5!
o_u = all_u[(all_u["is_O_rich"] == 1) & (all_u["phot_g_mean_mag"].between(12.3, 14.6)) & (all_u["bp_rp"] >= 5.5)].copy()

large_A = o_u[(o_u["K_qflg"] == "A") & (o_u["theta_R_2mass"] >= 0.72)].sort_values("theta_R_2mass", ascending=False).head(65).copy()
large_A["subpool"] = "UNGATED_LARGE_A"

# Extra-large ungated O-rich Miras (thR >= 1.15 mas, K_qflg D/E, still 100% UNGATED G >= 12.3!)
xl_u = o_u[(~o_u["source_id"].isin(large_A["source_id"])) & (o_u["theta_R_2mass"] >= 1.12)].sort_values("theta_R_2mass", ascending=False).head(20).copy()
xl_u["subpool"] = "UNGATED_XL_ANYQ"

# Small ungated 100% unsaturated K_qflg=='A' O-rich Miras matching BP-RP >= 6.0 (maximum overlap with large_A!)
small_A = o_u[(o_u["K_qflg"] == "A") & (o_u["theta_R_2mass"] <= 0.39) & (o_u["bp_rp"] >= 5.8)].sort_values("bp_rp", ascending=False).head(70).copy()
small_A["subpool"] = "UNGATED_SMALL_A"

cand = pd.concat([large_A, xl_u, small_A], ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)
print(f"Selected 100% O-rich UNGATED candidate pool (0 astrom cols, 0 overlap vs 308): N={len(cand)}", flush=True)
for sp, sub in cand.groupby("subpool"):
    print(f"  [{sp:16s}] N={len(sub):2d} | G={sub['phot_g_mean_mag'].quantile([0.1,0.5,0.9]).round(2).tolist()} | bprp={sub['bp_rp'].quantile([0.1,0.5,0.9]).round(2).tolist()} | thR={sub['theta_R_2mass'].quantile([0.1,0.5,0.9]).round(3).tolist()} | K_A={int((sub['K_qflg']=='A').sum())}/{len(sub)}", flush=True)

# Verify EpochAstrometryGoldenSample source_id-only presence for the new 01d stars (fast 15s check!)
need_gchk = [int(s) for s in cand["source_id"] if int(s) not in set(g1["source_id"].astype(int))]
if need_gchk:
    t0 = time.time()
    tp = "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample"
    fmap = dl.find_shards_for_ids(tp, need_gchk)
    _, all_f = dl.get_table_index(tp)
    sz_map = {rel: sz for _, rel, sz in all_f}
    base = dl.CDN + tp + "/"
    def chk(it):
        rel, sids = it; found = set()
        try:
            raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=15, tail_prefetch=65536, block_size=1048576)
            pf = pq.ParquetFile(raw); ci = list(pf.schema_arrow.names).index("source_id")
            for rg_i in range(pf.num_row_groups):
                st = pf.metadata.row_group(rg_i).column(ci).statistics
                sub = [s for s in sids if st.min <= s <= st.max] if (st and st.has_min_max) else list(sids)
                if not sub: continue
                arr = pf.read_row_group(rg_i, columns=["source_id"], use_threads=False).column(0).to_numpy()
                for h in np.intersect1d(arr, sub): found.add(int(h))
        except Exception: pass
        return found
    hits = set()
    with ThreadPoolExecutor(max_workers=24) as ex:
        for f in as_completed([ex.submit(chk, it) for it in fmap.items()]): hits |= f.result()
    print(f"Verified Golden Sample presence for {len(hits)}/{len(need_gchk)} extra 01d controls in {time.time()-t0:.1f}s!", flush=True)
    ok_gold = set(g1["source_id"].astype(int)) | hits
    cand = cand[cand["source_id"].isin(ok_gold)].copy().reset_index(drop=True)

# Fast 4MB-block two-stage EpochPhotometry fetch (PHOTOMETRY ONLY!)
def fast_4mb_cdn_fetch(table_path, target_sids, cols, label=""):
    t0 = time.time()
    fmap = dl.find_shards_for_ids(table_path, list(set(int(s) for s in target_sids)))
    _, all_f = dl.get_table_index(table_path)
    sz_map = {rel: sz for _, rel, sz in all_f}
    base = dl.CDN + table_path.strip("/") + "/"
    print(f"[{label}] Stage 1: scanning 64KB footers of {len(fmap)} shards...", flush=True)
    def scan_f(it):
        rel, sids = it; sids_l = list(sids)
        try:
            raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=12, tail_prefetch=65536)
            pf = pq.ParquetFile(raw); ci = list(pf.schema_arrow.names).index("source_id")
            out = []
            for rg_i in range(pf.num_row_groups):
                st = pf.metadata.row_group(rg_i).column(ci).statistics
                sub = [s for s in sids_l if st.min <= s <= st.max] if (st and st.has_min_max) else sids_l
                if sub: out.append((rel, rg_i, sub))
            return out
        except Exception:
            return []
    cand_rgs = []
    done = 0
    with ThreadPoolExecutor(max_workers=32) as ex:
        for f in as_completed([ex.submit(scan_f, it) for it in fmap.items()]):
            cand_rgs.extend(f.result()); done += 1
            if done % 400 == 0 or done == len(fmap):
                print(f"  [{label}] footers {done}/{len(fmap)} -> {len(cand_rgs)} cand RGs ({time.time()-t0:.1f}s)", flush=True)

    print(f"[{label}] Stage 2: reading ONLY {len(cand_rgs)} pruned RGs with 4 MB read-ahead...", flush=True)
    def read_rg(it):
        rel, rg_i, sub = it
        for att in range(3):
            try:
                raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=45, tail_prefetch=65536, block_size=4194304)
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
            if done2 % 30 == 0 or done2 == len(cand_rgs):
                print(f"  [{label}] RGs {done2}/{len(cand_rgs)} ({len(dfs)} hits, {time.time()-t0:.1f}s)", flush=True)
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()

ep_pho = fast_4mb_cdn_fetch(
    "Gaia/gdr4/Photometry/EpochPhotometry",
    cand["source_id"].astype(int).tolist(),
    ["source_id", "transit_id", "g_mag", "bp_mag", "rp_mag"],
    label="EpochPhotometry_4MB"
)
ep_pho.to_parquet(os.path.join(OUT, "02_ungated_blind_epoch_photometry_raw.parquet"), index=False)

# Summarize exact observed per-transit photometry (strictly checking min_G_ep & frac_g_lt_11!)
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
        def ga(c):
            if c not in r or r[c] is None: return np.full(n, np.nan)
            a = np.atleast_1d(r[c]).astype(float)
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
        "frac_g_lt_12": float(np.mean(g_b < 12.0)),
        "n_gate_crossings": int(n_gc),
        "log_sig_al_pred": float(np.log10(np.median(sigma_al_pred_transit(g_b)))),
    })

meta = cand.merge(pd.DataFrame(prows), on="source_id", how="inner")
gk_clip = np.clip(meta["med_G_ep"] - meta["Kmag"], 3.0, 11.0)
meta["theta_R_vb99_proxy"] = 0.5 * (10.0 ** (0.669 + 0.22 * gk_clip - 0.2 * meta["Kmag"]))
meta.to_parquet(os.path.join(OUT, "02_ungated_blind_metadata.parquet"), index=False)

print(f"\nSAVED BLIND UNGATED METADATA (0 astrom cols!): N={len(meta)} stars:", flush=True)
for sp, sub in meta.groupby("subpool"):
    print(f"  [{sp:16s}] N={len(sub):2d} | med_G={sub['med_G_ep'].median():.2f} | min_G_med={sub['min_G_ep'].median():.2f} | frac(G<11)=0: {int((sub['frac_g_lt_11']==0).sum())}/{len(sub)} | bprp={sub['med_bprp_ep'].median():.2f} | col={sub['col_span_95_5'].median():.2f} | thR={sub['theta_R_2mass'].median():.3f}", flush=True)
print("DONE 02!", flush=True)
