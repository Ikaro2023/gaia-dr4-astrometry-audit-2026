"""
01_scout_independent_gold_membership.py (FAST, BOUNDED, METADATA-ONLY!)
Uses the already-fetched 24,996 LPV + 675 Red Cepheid independent pools PLUS a fast bounded
nearby-LPV query (G < 11.5, plx >= 0.65 -> small indexed slice!) and checks ONLY source_id
presence in EpochAstrometryGoldenSample (ZERO astrometric values read!).
"""
import os, sys, time, json
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
import dr4_lib as dl

OUT_DIR = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched"
old_ast = pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\prog3_ep_ast_raw.parquet")
old_sids = set(old_ast["source_id"].astype(int).unique().tolist())
print(f"Excluding {len(old_sids)} old pilot source_ids.", flush=True)

def parse_first_float(s):
    if pd.isna(s): return np.nan
    st = str(s).strip().strip("{}[]")
    if not st: return np.nan
    try:
        return float(st.split(",")[0])
    except Exception:
        return np.nan

# Load already-saved 24,996 LPVs + 675 Red Cepheids!
df_lpv = pd.read_parquet(os.path.join(OUT_DIR, "pool_lpv_catalog_only.parquet"))
df_ceph = pd.read_parquet(os.path.join(OUT_DIR, "pool_red_cepheid_catalog_only.parquet"))
print(f"Loaded cached pools: LPV={len(df_lpv)}, RedCepheid={len(df_ceph)}", flush=True)

# ALSO add nearby Miras/AGB from step6c_untruncated_2mass_remediated_v2.parquet (700 nearby giants, excl old 42!)
m6c = pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\step6c_untruncated_2mass_remediated_v2.parquet")
m6c = m6c[~m6c["source_id"].isin(old_sids)].copy()
print(f"Loaded m6c nearby 2MASS-verified giants (excl old 42): N={len(m6c)} (amp>0.7: {int((m6c['model_g_amplitude'].fillna(0)>=0.7).sum())}, amp 0.2..0.7: {int(m6c['model_g_amplitude'].fillna(0).between(0.2,0.7).sum())})", flush=True)

# One fast bounded TAP query for bright/nearby Miras (G < 11.0, plx >= 0.65, TOP 5000) to augment df_lpv!
try:
    t0 = time.time()
    q_near = """
    SELECT TOP 5000 g.source_id, g.ra, g.dec, g.parallax, g.parallax_error,
           g.phot_g_mean_mag, g.bp_rp, g.ruwe, g.astrometry_origin, g.astrometric_matched_transits,
           g.ipd_frac_multi_peak, g.phot_bp_mean_mag, g.phot_rp_mean_mag,
           l.model_g_amplitude, l.model_bp_amplitude, l.model_rp_amplitude, l.model_phot_frequency, l.chemical_type
    FROM gaiadr4.vari_long_period_variable AS l
    JOIN gaiadr4.gaia_source AS g ON l.source_id = g.source_id
    WHERE g.phot_g_mean_mag < 11.5
      AND g.bp_rp >= 2.0
      AND g.astrometry_origin = 'all_source_astrometry'
      AND g.parallax >= 0.65
    """
    df_near2 = dl.tap_df(q_near, endpoint=dl.ARI_TAP, timeout=45, retries=1, maxrec=6000)
    print(f"Fast near-LPV query returned {len(df_near2)} rows in {time.time()-t0:.1f}s!", flush=True)
    if len(df_near2):
        for c in ["model_g_amplitude", "model_bp_amplitude", "model_rp_amplitude", "model_phot_frequency"]:
            df_near2[c + "_1"] = df_near2[c].map(parse_first_float)
        df_near2["period_d"] = 1.0 / df_near2["model_phot_frequency_1"].replace(0, np.nan)
        df_near2["est_col_amp"] = np.abs(df_near2["model_bp_amplitude_1"] - df_near2["model_rp_amplitude_1"])
        df_near2 = df_near2[~df_near2["source_id"].isin(old_sids)].copy()
        df_lpv = pd.concat([df_lpv, df_near2], ignore_index=True).drop_duplicates("source_id")
        print(f"Combined unique LPV pool: N={len(df_lpv)}", flush=True)
except Exception as ex:
    print(f"Fast near-LPV query skipped ({ex}); continuing with cached 24,996 LPVs + m6c!", flush=True)

df_lpv = df_lpv[(df_lpv["astrometric_matched_transits"] >= 35) & (df_lpv["ipd_frac_multi_peak"].fillna(0) <= 5)].copy()
df_ceph = df_ceph[(df_ceph["astrometric_matched_transits"] >= 35) & (df_ceph["ipd_frac_multi_peak"].fillna(0) <= 5)].copy()

# Construct cleanly separated candidate sub-pools (purely from catalog metadata):
# 1) NEAR MIRAS: amp_g >= 0.70, P in 100..650 d, plx >= 0.65 (large angular diameter!)
cand_near_mira = df_lpv[(df_lpv["model_g_amplitude_1"] >= 0.70) & (df_lpv["period_d"].between(100, 650)) & (df_lpv["parallax"] >= 0.65)].copy()
# Also include m6c Miras (amp >= 0.70) not already in cand_near_mira!
m6c_mira = m6c[(m6c["model_g_amplitude"].fillna(0) >= 0.70) & (m6c["ipd_frac_multi_peak"].fillna(0) <= 5) & (~m6c["source_id"].isin(cand_near_mira["source_id"]))].copy()
if len(m6c_mira):
    m6c_mira["model_g_amplitude_1"] = m6c_mira["model_g_amplitude"]
    cand_near_mira = pd.concat([cand_near_mira, m6c_mira[["source_id","ra","dec","parallax","parallax_error","phot_g_mean_mag","bp_rp","ruwe","ipd_frac_multi_peak","model_g_amplitude_1"]]], ignore_index=True).drop_duplicates("source_id")

# 2) FAR MIRAS (same Mira pulsation class, amp_g >= 0.70, P in 100..650 d, plx <= 0.40 -> tiny angular diameter!)
cand_far_mira = df_lpv[(df_lpv["model_g_amplitude_1"] >= 0.70) & (df_lpv["period_d"].between(100, 650)) & (df_lpv["parallax"] <= 0.40)].copy()

# 3) NEAR MODERATE-AMP RED LPVs/SRVs (amp_g in 0.25..0.70, bp_rp in 2.2..4.5, plx >= 1.0 -> large angular diameter, overlapping red Cepheid color!)
cand_near_srv = df_lpv[(df_lpv["model_g_amplitude_1"].between(0.25, 0.70)) & (df_lpv["bp_rp"].between(2.2, 4.5)) & (df_lpv["parallax"] >= 1.0)].copy()

# 4) FAR RED LPVs/SRVs (amp_g in 0.25..0.70, bp_rp in 2.2..4.5, plx <= 0.35 -> small angular diameter!)
cand_far_srv = df_lpv[(df_lpv["model_g_amplitude_1"].between(0.25, 0.70)) & (df_lpv["bp_rp"].between(2.2, 4.5)) & (df_lpv["parallax"] <= 0.35)].copy()

# 5) RED CEPHEIDS (bp_rp >= 2.0, amp_g >= 0.15)
cand_red_ceph = df_ceph[(df_ceph["bp_rp"] >= 2.0) & (df_ceph["amp_g_1"].fillna(0) >= 0.15)].copy()

print(f"\nPre-Golden pools (0 overlap with old 42):", flush=True)
for nm, d in [("near_mira", cand_near_mira), ("far_mira", cand_far_mira), ("near_srv", cand_near_srv), ("far_srv", cand_far_srv), ("red_ceph", cand_red_ceph)]:
    print(f"  {nm:10s}: {len(d):4d} | G q10/50/90={d['phot_g_mean_mag'].quantile([0.1,0.5,0.9]).round(2).tolist() if len(d) else []} | bprp={d['bp_rp'].quantile([0.1,0.5,0.9]).round(2).tolist() if len(d) else []}", flush=True)

# Prioritize brighter far_mira/far_srv & red_ceph (higher probability of overlapping near_mira G & Golden Sample!)
# Keep ALL near_mira (<=250), top 250 brightest far_mira (G<=12.8), top 150 brightest near_srv, top 150 far_srv, ALL red_ceph (<=250)
scan_pools = {
    "near_mira": cand_near_mira.sort_values("parallax", ascending=False).head(250).copy(),
    "far_mira":  cand_far_mira.sort_values("phot_g_mean_mag", ascending=True).head(250).copy(),
    "near_srv":  cand_near_srv.sort_values("parallax", ascending=False).head(150).copy(),
    "far_srv":   cand_far_srv.sort_values("phot_g_mean_mag", ascending=True).head(150).copy(),
    "red_ceph":  cand_red_ceph.sort_values("bp_rp", ascending=False).head(250).copy(),
}

all_scan_sids = sorted(set(int(s) for d in scan_pools.values() for s in d["source_id"].tolist()))
print(f"\nScanning EpochAstrometryGoldenSample source_id-only presence for {len(all_scan_sids)} candidates...", flush=True)

table_path = "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample"
fmap = dl.find_shards_for_ids(table_path, all_scan_sids)
_, all_f = dl.get_table_index(table_path)
sz_map = {rel: sz for _, rel, sz in all_f}
base = dl.CDN + table_path + "/"
print(f"  Mapped to {len(fmap)} CDN shards.", flush=True)

t0 = time.time()
def check_shard_presence(item):
    rel, sids = item
    sids_list = list(sids)
    found = set()
    try:
        raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=15, tail_prefetch=65536)
        pf = pq.ParquetFile(raw)
        ci = list(pf.schema_arrow.names).index("source_id")
        for rg_i in range(pf.num_row_groups):
            st = pf.metadata.row_group(rg_i).column(ci).statistics
            if st and st.has_min_max:
                sub = [s for s in sids_list if st.min <= s <= st.max]
                if not sub: continue
            else:
                sub = sids_list
            ids_arr = pf.read_row_group(rg_i, columns=["source_id"], use_threads=False).column(0).to_numpy()
            hits = np.intersect1d(ids_arr, sub)
            for h in hits:
                found.add(int(h))
    except Exception:
        pass
    return found

gold_present = set()
done = 0
with ThreadPoolExecutor(max_workers=24) as ex:
    for h in ex.map(check_shard_presence, fmap.items()):
        gold_present |= h
        done += 1
        if done % 100 == 0 or done == len(fmap):
            print(f"    progress: {done}/{len(fmap)} shards ({len(gold_present)} confirmed, {time.time()-t0:.1f}s)", flush=True)

summary = {}
for name, d in scan_pools.items():
    sub = d[d["source_id"].isin(gold_present)].copy()
    sub.to_parquet(os.path.join(OUT_DIR, f"gold_meta_{name}.parquet"), index=False)
    summary[name] = {
        "scanned": int(len(d)), "in_gold": int(len(sub)),
        "G_q10_50_90": [round(float(x), 2) for x in sub["phot_g_mean_mag"].quantile([0.1, 0.5, 0.9])] if len(sub) else [],
        "bprp_q10_50_90": [round(float(x), 2) for x in sub["bp_rp"].quantile([0.1, 0.5, 0.9])] if len(sub) else [],
        "plx_q10_50_90": [round(float(x), 3) for x in sub["parallax"].quantile([0.1, 0.5, 0.9])] if len(sub) else [],
    }
    print(f"  [{name:10s}] CONFIRMED IN GOLD: {len(sub):3d}/{len(d):3d} | G={summary[name]['G_q10_50_90']} | BP-RP={summary[name]['bprp_q10_50_90']} | plx={summary[name]['plx_q10_50_90']}", flush=True)

with open(os.path.join(OUT_DIR, "01_gold_membership_scout.json"), "w") as f:
    json.dump(summary, f, indent=2)
print("DONE 01!", flush=True)
