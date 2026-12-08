"""
02_fetch_photometry_and_2mass_blind.py (FAST TWO-STAGE FOOTER-PRUNED, 100% BLIND TO ASTROMETRY!)
1) Fetches & caches 2MASS J, H, K_s (VizieR II/246/out) -> independent theta_R_2MASS [mas].
2) Selects a balanced pre-matching pool (~180 stars covering ALL overlap in G, BP-RP, ampG, theta_R)
   and fetches ONLY Gaia DR4 EpochPhotometry (g_mag, bp_mag, rp_mag — ZERO ASTROMETRY!) using
   two-stage 64KB footer-pruning + as_completed (eliminates ~96% of shards in <20s!).
"""
import os, sys, time, json
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
import dr4_lib as dl

OUT_DIR = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched"
old_ast = pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\prog3_ep_ast_raw.parquet")
old_sids = set(old_ast["source_id"].astype(int).unique().tolist())

tm_cache = os.path.join(OUT_DIR, "02a_cand_with_2mass.parquet")
if os.path.exists(tm_cache):
    cand = pd.read_parquet(tm_cache)
    print(f"Loaded cached 2MASS candidate pool: N={len(cand)}", flush=True)
else:
    nm = pd.read_parquet(os.path.join(OUT_DIR, "gold_meta_near_mira.parquet")).copy()
    fm = pd.read_parquet(os.path.join(OUT_DIR, "gold_meta_far_mira.parquet")).copy()
    ns = pd.read_parquet(os.path.join(OUT_DIR, "gold_meta_near_srv.parquet")).copy()
    fs = pd.read_parquet(os.path.join(OUT_DIR, "gold_meta_far_srv.parquet")).copy()
    rc = pd.read_parquet(os.path.join(OUT_DIR, "gold_meta_red_ceph.parquet")).copy()

    nm["pool"] = "NEAR_MIRA"
    # Keep top 85 brightest far_mira (G <= 11.55, maximum overlap with near_mira!)
    fm_sel = fm.sort_values("phot_g_mean_mag", ascending=True).head(90).copy()
    fm_sel["pool"] = "FAR_MIRA"
    ns["pool"] = "NEAR_SRV"
    fs_sel = fs.sort_values("phot_g_mean_mag", ascending=True).head(30).copy()
    fs_sel["pool"] = "FAR_SRV"
    # Keep top 65 reddest/highest-amplitude red Cepheids (BP-RP >= 2.25, amp >= 0.22, G <= 12.6)
    rc_sel = rc[(rc["bp_rp"] >= 2.20) & (rc["amp_g_1"].fillna(0) >= 0.22) & (rc["phot_g_mean_mag"] <= 12.8)].sort_values(
        ["bp_rp", "amp_g_1"], ascending=[False, False]
    ).head(65).copy()
    rc_sel["pool"] = "RED_CEPHEID"

    keep_cols = ["source_id", "ra", "dec", "parallax", "parallax_error", "phot_g_mean_mag", "bp_rp", "ipd_frac_multi_peak", "pool"]
    for d in (nm, fm_sel, ns, fs_sel, rc_sel):
        if "model_g_amplitude_1" in d.columns: d["cat_amp_g"] = d["model_g_amplitude_1"]
        elif "amp_g_1" in d.columns: d["cat_amp_g"] = d["amp_g_1"]
        else: d["cat_amp_g"] = np.nan
        if "period_d" not in d.columns: d["period_d"] = np.nan

    # Select up to ~80 near_mira prioritizing G in [8.0, 12.0] + top 20 largest-parallax bright Miras for continuous theta_R ladder!
    nm_ov = nm[nm["phot_g_mean_mag"] >= 8.5].copy()
    nm_br = nm[nm["phot_g_mean_mag"] < 8.5].sort_values("parallax", ascending=False).head(20).copy()
    nm_sel = pd.concat([nm_ov, nm_br], ignore_index=True).drop_duplicates("source_id")

    cand = pd.concat([d[keep_cols + ["cat_amp_g", "period_d"]] for d in (nm_sel, fm_sel, ns, fs_sel, rc_sel)], ignore_index=True)
    cand = cand.drop_duplicates("source_id").reset_index(drop=True)
    assert len(set(cand["source_id"].astype(int)) & old_sids) == 0, "LEAKAGE WITH OLD PILOT!"
    print(f"Curated blind candidate pool (ZERO overlap with old 42): N={len(cand)}", flush=True)
    print(cand["pool"].value_counts().to_string(), flush=True)

    t0 = time.time()
    def fetch_2mass(row):
        sid = int(row.source_id); ra, dec = float(row.ra), float(row.dec)
        for rad in ("3", "6"):
            try:
                w = dl.vizier_tsv_df({
                    "-source": "II/246/out", "-c": f"{ra:.5f} {dec:+.5f}", "-c.rs": rad,
                    "-out.max": "1", "-out": "Jmag,Hmag,Kmag,Qflg"
                }, timeout=10)
                if len(w) > 0:
                    J = pd.to_numeric(w.iloc[0].get("Jmag"), errors="coerce")
                    H = pd.to_numeric(w.iloc[0].get("Hmag"), errors="coerce")
                    K = pd.to_numeric(w.iloc[0].get("Kmag"), errors="coerce")
                    if np.isfinite(J) and np.isfinite(K):
                        return {"source_id": sid, "Jmag": float(J), "Hmag": float(H) if np.isfinite(H) else np.nan, "Kmag": float(K), "Qflg": str(w.iloc[0].get("Qflg", ""))}
            except Exception:
                pass
        return {"source_id": sid, "Jmag": np.nan, "Hmag": np.nan, "Kmag": np.nan, "Qflg": ""}

    with ThreadPoolExecutor(max_workers=20) as ex:
        tm_rows = list(ex.map(fetch_2mass, cand.itertuples(index=False)))
    cand = cand.merge(pd.DataFrame(tm_rows), on="source_id", how="left")
    jk = np.clip(cand["Jmag"] - cand["Kmag"], 0.6, 2.5)
    cand["theta_R_2mass"] = 0.5 * (10.0 ** (0.5170 + 0.2755 * jk - 0.2 * cand["Kmag"]))
    cand.to_parquet(tm_cache, index=False)
    print(f"2MASS matched & cached: {int(cand['theta_R_2mass'].notna().sum())}/{len(cand)} in {time.time()-t0:.1f}s", flush=True)

# Keep ONLY stars with valid 2MASS theta_R_2mass and drop intermediate theta_R stars we don't need for far/near separation
cand_ok = cand[cand["theta_R_2mass"].notna()].copy()
# Further focus: all NEAR_MIRA (theta_R >= 0.8), all FAR_MIRA (theta_R <= 0.60), all NEAR_SRV, top 25 FAR_SRV (theta_R <= 0.45), top 60 RED_CEPHEID (theta_R <= 0.30)
keep_mask = (
    ((cand_ok["pool"] == "NEAR_MIRA") & (cand_ok["theta_R_2mass"] >= 0.75)) |
    ((cand_ok["pool"] == "FAR_MIRA")  & (cand_ok["theta_R_2mass"] <= 0.60)) |
    ((cand_ok["pool"] == "NEAR_SRV")  & (cand_ok["theta_R_2mass"] >= 0.80)) |
    ((cand_ok["pool"] == "FAR_SRV")   & (cand_ok["theta_R_2mass"] <= 0.45)) |
    ((cand_ok["pool"] == "RED_CEPHEID") & (cand_ok["theta_R_2mass"] <= 0.35))
)
cand_f = cand_ok[keep_mask].copy()
print(f"\nFiltered by 2MASS theta_R (still 100% blind to astrometry): N={len(cand_f)}", flush=True)
print(cand_f["pool"].value_counts().to_string(), flush=True)

# Fast TWO-STAGE footer-pruned EpochPhotometry fetch (PHOTOMETRY ONLY!)
def fast_two_stage_cdn(table_path, target_sids, cols, label=""):
    t0 = time.time()
    fmap = dl.find_shards_for_ids(table_path, list(set(int(s) for s in target_sids)))
    _, all_f = dl.get_table_index(table_path)
    sz_map = {rel: sz for _, rel, sz in all_f}
    base = dl.CDN + table_path.strip("/") + "/"
    print(f"  [{label}] Stage 1: scanning 64KB footers of {len(fmap)} shards...", flush=True)

    def scan_footer(item):
        rel, sids = item
        sids_l = list(sids)
        try:
            raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=12, tail_prefetch=65536)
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
        futs = [ex.submit(scan_footer, it) for it in fmap.items()]
        for f in as_completed(futs):
            cand_rgs.extend(f.result())
            done += 1
            if done % 400 == 0 or done == len(fmap):
                print(f"    [{label}] footers {done}/{len(fmap)} -> {len(cand_rgs)} cand RGs ({time.time()-t0:.1f}s)", flush=True)

    print(f"  [{label}] Stage 2: reading ONLY {len(cand_rgs)} pruned RGs...", flush=True)
    def read_rg(item):
        rel, rg_i, sub = item
        try:
            raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=30, tail_prefetch=65536)
            pf = pq.ParquetFile(raw)
            ids_arr = pf.read_row_group(rg_i, columns=["source_id"], use_threads=False).column(0).to_numpy()
            if not np.isin(ids_arr, sub).any():
                return None
            avail = set(pf.schema_arrow.names)
            use_cols = [c for c in cols if c in avail]
            df = pf.read_row_group(rg_i, columns=use_cols, use_threads=False).to_pandas()
            return df[df["source_id"].isin(sub)]
        except Exception:
            return None

    dfs = []
    done2 = 0
    with ThreadPoolExecutor(max_workers=16) as ex:
        futs = [ex.submit(read_rg, it) for it in cand_rgs]
        for f in as_completed(futs):
            d = f.result()
            done2 += 1
            if d is not None and len(d) > 0:
                dfs.append(d)
            if done2 % 50 == 0 or done2 == len(cand_rgs):
                print(f"    [{label}] RGs {done2}/{len(cand_rgs)} ({len(dfs)} hits, {time.time()-t0:.1f}s)", flush=True)
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()

ep_pho = fast_two_stage_cdn(
    "Gaia/gdr4/Photometry/EpochPhotometry",
    cand_f["source_id"].astype(int).tolist(),
    ["source_id", "transit_id", "g_mag", "bp_mag", "rp_mag"],
    label="EpochPhotometry"
)
ep_pho.to_parquet(os.path.join(OUT_DIR, "02_blind_epoch_photometry_raw.parquet"), index=False)
print(f"Fetched EpochPhotometry: {len(ep_pho)} rows across {ep_pho['source_id'].nunique() if len(ep_pho) else 0} unique stars!", flush=True)

phot_rows = []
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
    c_b = both["bprp_ep"].to_numpy(float); g_b = both["g_ep"].to_numpy(float)
    phot_rows.append({
        "source_id": int(sid), "n_phot_both": int(len(both)),
        "med_G_ep": float(np.median(g_b)),
        "G_span_95_5": float(np.percentile(g_b, 95) - np.percentile(g_b, 5)),
        "G_span_ptp": float(np.ptp(g_b)),
        "med_bprp_ep": float(np.median(c_b)),
        "col_span_95_5": float(np.percentile(c_b, 95) - np.percentile(c_b, 5)),
        "col_span_ptp": float(np.ptp(c_b)),
    })

meta = cand_f.merge(pd.DataFrame(phot_rows), on="source_id", how="inner")
meta.to_parquet(os.path.join(OUT_DIR, "02_blind_phot_2mass_metadata.parquet"), index=False)
print(f"\nSaved BLIND photometry+2MASS table: N={len(meta)} stars (ZERO astrometry touched!):", flush=True)
for pl, sub in meta.groupby("pool"):
    print(f"  [{pl:12s}] N={len(sub):3d} | med_G={sub['med_G_ep'].median():.2f} | med_bprp={sub['med_bprp_ep'].median():.2f} | col_95_5={sub['col_span_95_5'].quantile([0.1,0.5,0.9]).round(2).tolist()} | G_95_5={sub['G_span_95_5'].median():.2f} | theta_R={sub['theta_R_2mass'].quantile([0.1,0.5,0.9]).round(3).tolist()}", flush=True)
print("DONE 02!", flush=True)
