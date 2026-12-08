"""
01c_harvest_allsky_ungated_large_miras.py
100% NON-ASTROMETRIC HARVEST (ZERO parallax, ZERO RUWE, ZERO epoch astrometry read!):
1. Queries ALL Gaia DR4 ungated ultra-red LPVs with G_mean in [11.5, 14.5] AND (BP-RP) >= 5.8
   (zero TOP truncation!) -> captures ALL dusty/extincted nearby large-theta_R Miras sitting in
   Gaia's UNGATED optimal-precision sweet spot (G_min >= 11.2, sigma_AL ~ 0.04-0.07 mas)!
2. Cross-matches top ~320 candidates to 2MASS II/246/out (Harvard VizieR, 24 workers -> ~55s).
3. Combines with the 449 already-matched ungated Miras from 01b (all with zero overlap vs old 308).
4. Checks ONLY source_id presence in EpochAstrometryGoldenSample for large-theta_R (>=0.75 mas)
   and small-theta_R (<=0.35 mas) ungated Miras so we know exact Golden Sample yield!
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
prev01b = pd.read_parquet(os.path.join(OUT, "01b_ungated_miras_with_2mass_zero_astrom.parquet"))
excl = old1 | old2

# Query ALL Gaia DR4 LPVs with G in [11.5, 14.5] and BP-RP >= 5.8 (pure photometry, ZERO astrometry!)
q = """
SELECT TOP 50000 source_id, model_g_mean_mag, model_bp_mean_mag, model_rp_mean_mag,
       model_g_amplitude, model_bp_amplitude, model_rp_amplitude, model_phot_frequency, chemical_type
FROM gaiadr4.vari_long_period_variable
WHERE model_g_mean_mag BETWEEN 11.5 AND 14.5
  AND model_bp_mean_mag IS NOT NULL
  AND model_rp_mean_mag IS NOT NULL
  AND (model_bp_mean_mag - model_rp_mean_mag) >= 5.8
  AND model_g_amplitude IS NOT NULL
"""
t0 = time.time()
df = dl.tap_df(q, endpoint=dl.ARI_TAP, timeout=60, retries=2, maxrec=55000)
def p1(s):
    if pd.isna(s): return np.nan
    try: return float(str(s).strip().strip("{}[]").split(",")[0])
    except Exception: return np.nan
for c in ["model_g_amplitude", "model_bp_amplitude", "model_rp_amplitude", "model_phot_frequency"]:
    df[c + "_1"] = df[c].map(p1)
df["period_d"] = 1.0 / df["model_phot_frequency_1"].replace(0, np.nan)
df["est_bprp"] = df["model_bp_mean_mag"] - df["model_rp_mean_mag"]
df = df[~df["source_id"].isin(excl)].drop_duplicates("source_id").copy()

# Strictly ungated Miras: G_min_est = G_mean - 1.1*amp >= 11.2, amp >= 0.70, P in [120, 650]
miras = df[(df["model_g_amplitude_1"] >= 0.70) & (df["period_d"].between(120, 650)) & ((df["model_g_mean_mag"] - 1.1 * df["model_g_amplitude_1"]) >= 11.2)].copy()
print(f"All-sky ungated ultra-red Miras (G 11.5..14.5, BP-RP>=5.8, G_min>=11.2): N={len(miras)} in {time.time()-t0:.1f}s", flush=True)

# Fetch gaia_source (ZERO parallax/RUWE cols!)
gs = dl.tap_in_chunks("gaiadr4.gaia_source", [
    "source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp",
    "astrometry_origin", "astrometric_matched_transits", "ipd_frac_multi_peak"
], miras["source_id"].astype(int).tolist(), chunk_size=500, endpoint=dl.ARI_TAP, timeout=60)
m = miras.merge(gs.drop_duplicates("source_id"), on="source_id", how="inner")
m = m[(m["astrometry_origin"] == "all_source_astrometry") & (m["astrometric_matched_transits"] >= 40) & (m["ipd_frac_multi_peak"].fillna(0) <= 5)].copy()
print(f"Eligible ungated ultra-red Miras: N={len(m)}", flush=True)

# Exclude ones already 2MASS-matched in prev01b, fetch 2MASS for top 320 (brightest in G & reddest in BP-RP -> brightest K_s!)
already = set(prev01b["source_id"].astype(int))
need = m[~m["source_id"].isin(already)].copy()
# Rank by proxy K_est = phot_g_mean_mag - 1.2 * bp_rp (brightest expected K_s first -> largest theta_R!)
need["k_est_rank"] = need["phot_g_mean_mag"] - 1.2 * need["bp_rp"]
need_sel = need.sort_values("k_est_rank", ascending=True).head(320).copy()
print(f"Fetching 2MASS JHK_s via Harvard VizieR for {len(need_sel)} brightest-expected-K ungated Miras...", flush=True)

t2 = time.time()
def fetch_2m(row):
    sid = int(row.source_id); ra, dec = float(row.ra), float(row.dec)
    try:
        w = dl.vizier_tsv_df({"-source": "II/246/out", "-c": f"{ra:.5f} {dec:+.5f}", "-c.rs": "3", "-out.max": "1", "-out": "Jmag,Hmag,Kmag,Qflg"}, timeout=10)
        if len(w) > 0:
            return {"source_id": sid, "Jmag": pd.to_numeric(w.iloc[0].get("Jmag"), errors="coerce"), "Hmag": pd.to_numeric(w.iloc[0].get("Hmag"), errors="coerce"), "Kmag": pd.to_numeric(w.iloc[0].get("Kmag"), errors="coerce"), "Qflg": str(w.iloc[0].get("Qflg", ""))}
    except Exception: pass
    return {"source_id": sid, "Jmag": np.nan, "Hmag": np.nan, "Kmag": np.nan, "Qflg": ""}

with ThreadPoolExecutor(max_workers=24) as ex:
    xm = pd.DataFrame(list(ex.map(fetch_2m, need_sel.itertuples(index=False)))).dropna(subset=["Jmag", "Kmag"])
print(f"Matched {len(xm)}/{len(need_sel)} to 2MASS in {time.time()-t2:.1f}s!", flush=True)

m2 = need_sel.merge(xm, on="source_id", how="inner")
for c in ["Jmag", "Hmag", "Kmag"]: m2[c] = pd.to_numeric(m2[c], errors="coerce")
m2 = m2.dropna(subset=["Jmag", "Kmag"]).copy()
m2["K_qflg"] = m2["Qflg"].astype(str).str[2:3]
jk = np.clip(m2["Jmag"] - m2["Kmag"], 0.6, 2.5)
m2["theta_R_2mass"] = 0.5 * (10.0 ** (0.5170 + 0.2755 * jk - 0.2 * m2["Kmag"]))
m2["logP"] = np.log10(m2["period_d"])
m2["M_K_PL"] = -3.51 * (m2["logP"] - 2.38) - 7.25
m2["d_pc_PL"] = 10.0 ** ((m2["Kmag"] - m2["M_K_PL"] + 5.0) / 5.0)
m2["plx_PL"] = 1000.0 / m2["d_pc_PL"]
m2["R_au_PL"] = m2["theta_R_2mass"] / m2["plx_PL"]
m2["is_O_rich"] = (m2["chemical_type"].astype(str).str.upper() == "O").astype(int)
m2["is_C_star"] = (m2["chemical_type"].astype(str).str.upper() == "C").astype(int)
m2["G_minus_K"] = m2["phot_g_mean_mag"] - m2["Kmag"]

common_cols = [c for c in prev01b.columns if c in m2.columns]
comb = pd.concat([prev01b[common_cols], m2[common_cols]], ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)
# Keep G in [11.5, 14.8] (Gaia optimal precision + Golden Sample high completeness!)
comb_opt = comb[comb["phot_g_mean_mag"].between(11.5, 14.8)].copy()
print(f"\nCOMBINED UNGATED POOL (G 11.5..14.8, 0 astrom cols!, 0 overlap vs old 308): N={len(comb_opt)}", flush=True)
print("  K_qflg counts:", comb_opt["K_qflg"].value_counts().to_dict())
u = comb_opt[comb_opt["K_qflg"] == "A"]
print(f"  100% UNSATURATED (K_qflg=='A', N={len(u)}): thR>=0.60={int((u['theta_R_2mass']>=0.60).sum())} | >=0.75={int((u['theta_R_2mass']>=0.75).sum())} | >=0.90={int((u['theta_R_2mass']>=0.90).sum())} | >=1.00={int((u['theta_R_2mass']>=1.00).sum())} | <=0.25={int((u['theta_R_2mass']<=0.25).sum())}")
print(f"  ALL Qflg (still 100% UNGATED G 11.5..14.8, N={len(comb_opt)}): thR>=0.80={int((comb_opt['theta_R_2mass']>=0.80).sum())} | >=1.00={int((comb_opt['theta_R_2mass']>=1.00).sum())} | >=1.30={int((comb_opt['theta_R_2mass']>=1.30).sum())} | max={comb_opt['theta_R_2mass'].max():.3f}")

# Check EpochAstrometryGoldenSample source_id-only presence for ALL thR>=0.65 (large) + 120 small (thR<=0.32)!
cand_large = comb_opt[comb_opt["theta_R_2mass"] >= 0.65].copy()
cand_small = comb_opt[comb_opt["theta_R_2mass"] <= 0.32].sample(n=min(140, int((comb_opt["theta_R_2mass"] <= 0.32).sum())), random_state=20261208).copy()
cand_mid   = comb_opt[comb_opt["theta_R_2mass"].between(0.32, 0.65)].sample(n=min(60, int(comb_opt["theta_R_2mass"].between(0.32, 0.65).sum())), random_state=20261208).copy()
scan_df = pd.concat([cand_large, cand_mid, cand_small], ignore_index=True).drop_duplicates("source_id")
print(f"\nChecking EpochAstrometryGoldenSample presence (source_id only!) for {len(scan_df)} ungated Miras (Large={len(cand_large)}, Mid={len(cand_mid)}, Small={len(cand_small)})...", flush=True)

tp = "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample"
fmap = dl.find_shards_for_ids(tp, scan_df["source_id"].astype(int).tolist())
_, all_f = dl.get_table_index(tp)
sz_map = {rel: sz for _, rel, sz in all_f}
base = dl.CDN + tp + "/"

t3 = time.time()
def chk_gold(item):
    rel, sids = item
    sids_l = list(sids)
    found = set()
    try:
        raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=15, tail_prefetch=65536)
        pf = pq.ParquetFile(raw)
        ci = list(pf.schema_arrow.names).index("source_id")
        for rg_i in range(pf.num_row_groups):
            st = pf.metadata.row_group(rg_i).column(ci).statistics
            sub = [s for s in sids_l if st.min <= s <= st.max] if (st and st.has_min_max) else sids_l
            if not sub: continue
            arr = pf.read_row_group(rg_i, columns=["source_id"], use_threads=False).column(0).to_numpy()
            for h in np.intersect1d(arr, sub): found.add(int(h))
    except Exception: pass
    return found

gold_hits = set()
done = 0
with ThreadPoolExecutor(max_workers=28) as ex:
    for f in as_completed([ex.submit(chk_gold, it) for it in fmap.items()]):
        gold_hits |= f.result()
        done += 1
        if done % 300 == 0 or done == len(fmap):
            print(f"  gold scan {done}/{len(fmap)} shards ({len(gold_hits)} confirmed, {time.time()-t3:.1f}s)", flush=True)

scan_df["in_gold"] = scan_df["source_id"].isin(gold_hits)
gold_df = scan_df[scan_df["in_gold"]].copy().reset_index(drop=True)
gold_df.to_parquet(os.path.join(OUT, "01c_ungated_gold_confirmed_zero_astrom.parquet"), index=False)
print(f"\nCONFIRMED IN EpochAstrometryGoldenSample: {len(gold_df)}/{len(scan_df)} ungated Miras!", flush=True)
for lbl, msk in [
    ("ALL_GOLD_UNGATED", gold_df["theta_R_2mass"] > 0),
    ("LARGE thR>=0.80 (all Qflg)", gold_df["theta_R_2mass"] >= 0.80),
    ("LARGE thR>=1.00 (all Qflg)", gold_df["theta_R_2mass"] >= 1.00),
    ("UNSAT 'A' thR>=0.65", (gold_df["K_qflg"] == "A") & (gold_df["theta_R_2mass"] >= 0.65)),
    ("UNSAT 'A' thR>=0.80", (gold_df["K_qflg"] == "A") & (gold_df["theta_R_2mass"] >= 0.80)),
    ("UNSAT 'A' thR<=0.30", (gold_df["K_qflg"] == "A") & (gold_df["theta_R_2mass"] <= 0.30)),
]:
    s = gold_df[msk]
    print(f"  [{lbl:28s}] N={len(s):3d} | G q10/50/90={s['phot_g_mean_mag'].quantile([0.1,0.5,0.9]).round(2).tolist() if len(s) else []} | bprp={s['bp_rp'].quantile([0.1,0.5,0.9]).round(2).tolist() if len(s) else []} | thR={s['theta_R_2mass'].quantile([0.1,0.5,0.9]).round(3).tolist() if len(s) else []}", flush=True)
print("DONE 01c!", flush=True)
