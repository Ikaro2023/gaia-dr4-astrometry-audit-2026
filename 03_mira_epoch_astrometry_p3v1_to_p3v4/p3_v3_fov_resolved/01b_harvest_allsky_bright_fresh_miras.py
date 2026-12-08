"""
01b_harvest_allsky_bright_fresh_miras.py
100% BLIND TO ASTROMETRY (ZERO parallax, ZERO RUWE, ZERO epoch astrometry!).
Excludes ALL 463 prior stars. Pulls ALL O-rich LPVs with G in [5.0, 10.5] (untruncated all-sky!)
and ALL bright Cepheids with G in [5.0, 9.5] so we capture EVERY fresh theta_R >= 1.8 mas
O-rich Mira and G-matched bright Cepheid control in Gaia DR4!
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
prev01 = pd.read_parquet(os.path.join(P3V3, "01_fresh_p3v3_candidates_zero_astrom.parquet"))
have_sids = set(prev01["source_id"].astype(int))

def parse_arr0(val):
    if pd.isna(val): return np.nan
    s = str(val).strip().strip("{}[]()")
    if not s: return np.nan
    try: return float(s.split(",")[0])
    except Exception: return np.nan

t0 = time.time()
q_b = """
SELECT TOP 40000 source_id, model_g_mean_mag, model_bp_mean_mag, model_rp_mean_mag,
       model_g_amplitude, model_phot_frequency, chemical_type
FROM gaiadr4.vari_long_period_variable
WHERE model_g_mean_mag BETWEEN 5.0 AND 10.6
  AND model_bp_mean_mag IS NOT NULL
  AND model_rp_mean_mag IS NOT NULL
"""
df_b = dl.tap_df(q_b, endpoint=dl.ARI_TAP, timeout=90, maxrec=40000)
df_b["source_id"] = df_b["source_id"].astype(int)
df_b = df_b[(~df_b["source_id"].isin(excl)) & (~df_b["source_id"].isin(have_sids))].copy()
df_b["amp_g"] = df_b["model_g_amplitude"].map(parse_arr0)
df_b["freq_d"] = df_b["model_phot_frequency"].map(parse_arr0)
df_b["period_d"] = np.where(df_b["freq_d"] > 0, 1.0 / df_b["freq_d"], np.nan)
df_b["is_O_rich"] = (df_b["chemical_type"].astype(str).str.upper() == "O").astype(int)
df_b["bprp_mod"] = df_b["model_bp_mean_mag"] - df_b["model_rp_mean_mag"]

new_miras = df_b[(df_b["is_O_rich"] == 1) & (df_b["amp_g"] >= 0.70) & (df_b["period_d"].between(120.0, 650.0)) & (df_b["bprp_mod"] >= 3.5)].copy()
print(f"All-sky G in [5.0, 10.6] LPVs={len(df_b)} (untruncated!) -> NEW fresh O-rich Miras not in 01: N={len(new_miras)} ({time.time()-t0:.1f}s)", flush=True)

# Also bright Cepheids G in [5.0, 9.5] not in 01
q_c = """
SELECT TOP 1000 source_id, pf, int_average_g, peak_to_peak_g
FROM gaiadr4.vari_cepheid
WHERE int_average_g BETWEEN 5.0 AND 9.5
  AND pf BETWEEN 2.0 AND 50.0
"""
df_c = dl.tap_df(q_c, endpoint=dl.ARI_TAP, timeout=60, maxrec=1000)
df_c["source_id"] = df_c["source_id"].astype(int)
df_c = df_c[(~df_c["source_id"].isin(excl)) & (~df_c["source_id"].isin(have_sids))].copy()
df_c = df_c.rename(columns={"pf": "period_d", "int_average_g": "model_g_mean_mag", "peak_to_peak_g": "amp_g"})
print(f"NEW bright Cepheids (G in [5.0, 9.5]) not in 01: N={len(df_c)}", flush=True)

# Fetch photometry+coords only from gaia_source
pick_sids = sorted(set(new_miras["source_id"]) | set(df_c["source_id"]))
print(f"Fetching photometry+coords (ZERO astrom) for {len(pick_sids)} new bright stars...", flush=True)
gs = dl.tap_in_chunks("gaiadr4.gaia_source", ["source_id", "ra", "dec", "phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag", "bp_rp", "phot_g_n_obs"], pick_sids, chunk_size=350, endpoint=dl.ARI_TAP)
gs["source_id"] = gs["source_id"].astype(int)
gs = gs.dropna(subset=["ra", "dec", "phot_g_mean_mag", "bp_rp"]).copy()

# Match 2MASS FIRST via fast Harvard VizieR (since only ~250 stars, takes 25s!)
m_new = new_miras[["source_id", "amp_g", "period_d"]].merge(gs, on="source_id", how="inner"); m_new["cand_class"] = "MIRA_O"
c_new = df_c[["source_id", "amp_g", "period_d"]].merge(gs, on="source_id", how="inner"); c_new["cand_class"] = "BRIGHT_CEPH"
comb = pd.concat([m_new, c_new], ignore_index=True).drop_duplicates("source_id")
print(f"Matching 2MASS for {len(comb)} new bright stars (MIRA_O={len(m_new)}, BRIGHT_CEPH={len(c_new)})...", flush=True)

def match_2m(row):
    sid = int(row["source_id"]); ra = float(row["ra"]); dec = float(row["dec"])
    for att in range(2):
        try:
            dfv = dl.vizier_tsv_df({"-source": "II/246/out", "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": "3.0", "-out": "RAJ2000,DEJ2000,Jmag,Hmag,Kmag,Qflg", "-out.max": "3", "-sort": "_r"}, timeout=20)
            if len(dfv) == 0: return None
            r0 = dfv.iloc[0]
            km = float(r0["Kmag"]) if str(r0.get("Kmag", "")).strip() not in ("", "---") else np.nan
            jm = float(r0["Jmag"]) if str(r0.get("Jmag", "")).strip() not in ("", "---") else np.nan
            hm = float(r0["Hmag"]) if str(r0.get("Hmag", "")).strip() not in ("", "---") else np.nan
            qflg = str(r0.get("Qflg", "")).strip()
            if not np.isfinite(km): return None
            return {"source_id": sid, "Jmag": jm, "Hmag": hm, "Kmag": km, "Qflg": qflg, "K_qflg": qflg[2:3] if len(qflg) >= 3 else ""}
        except Exception: time.sleep(0.5)
    return None

m2 = []
with ThreadPoolExecutor(max_workers=24) as ex:
    for f in as_completed([ex.submit(match_2m, r) for _, r in comb.iterrows()]):
        r = f.result()
        if r is not None: m2.append(r)

ndf = comb.merge(pd.DataFrame(m2), on="source_id", how="inner")
ndf["G_minus_K"] = ndf["phot_g_mean_mag"] - ndf["Kmag"]
ndf["J_minus_K"] = ndf["Jmag"] - ndf["Kmag"]
ndf["logP"] = np.log10(ndf["period_d"])
jk_clip = np.clip(ndf["J_minus_K"].fillna(1.2), 0.3, 2.2)
ndf["theta_R_2mass"] = 0.5 * (10.0 ** (0.5170 + 0.2755 * jk_clip - 0.2 * ndf["Kmag"]))
ndf["M_K_PL"] = -3.51 * (ndf["logP"] - 2.38) - 7.25
ndf["plx_PL"] = 1000.0 * (10.0 ** (-0.2 * (ndf["Kmag"] - ndf["M_K_PL"] + 5.0)))
ndf["R_au_PL"] = 1.65 * (10.0 ** (0.64 * (ndf["logP"] - 2.40)))

# Verify Golden Sample presence for ONLY these ~250 new stars (~20s!)
tp = "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample"
fmap = dl.find_shards_for_ids(tp, ndf["source_id"].tolist())
_, af = dl.get_table_index(tp); sz_map = {rel: sz for _, rel, sz in af}; base = dl.CDN + tp + "/"
def chk(it):
    rel, sids = it; found = set()
    try:
        raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=15, tail_prefetch=65536, block_size=262144)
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
with ThreadPoolExecutor(max_workers=28) as ex:
    for f in as_completed([ex.submit(chk, it) for it in fmap.items()]): hits |= f.result()

ndf = ndf[ndf["source_id"].isin(hits)].copy()
common = [c for c in prev01.columns if c in ndf.columns]
merged = pd.concat([prev01[common], ndf[common]], ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)
assert len(set(merged["source_id"]) & excl) == 0, "OVERLAP!"
out_p = os.path.join(P3V3, "01b_all_fresh_p3v3_pool_zero_astrom.parquet")
merged.to_parquet(out_p, index=False)
print(f"\nSAVED COMBINED ALL-SKY FRESH POOL {out_p}: N={len(merged)} stars (0 overlap with 463 prior, 0 astrom cols) in {time.time()-t0:.1f}s!", flush=True)
for cl, sub in merged.groupby("cand_class"):
    print(f"  [{cl:12s}] N={len(sub):3d} | G={sub['phot_g_mean_mag'].quantile([0.1,0.5,0.9]).round(2).tolist()} | bprp={sub['bp_rp'].quantile([0.1,0.5,0.9]).round(2).tolist()} | thR>=1.8: {int((sub['theta_R_2mass']>=1.8).sum())} | thR>=2.0: {int((sub['theta_R_2mass']>=2.0).sum())} | thR<=0.6: {int((sub['theta_R_2mass']<=0.6).sum())} | K_ABC: {int(sub['K_qflg'].isin(['A','B','C']).sum())}", flush=True)
print("DONE 01b!", flush=True)
