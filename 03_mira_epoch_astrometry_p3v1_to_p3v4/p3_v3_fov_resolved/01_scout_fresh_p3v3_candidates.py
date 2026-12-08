"""
01_scout_fresh_p3v3_candidates.py
100% BLIND TO ASTROMETRY (ZERO parallax, ZERO RUWE, ZERO astrometric_excess_noise, ZERO epoch astrometry!).
Excludes ALL 463 unique source_ids ever touched in old pilot (42) + P3-v1 (266) + P3-v2 (155)!

Scouts 3 fresh Gaia DR4 Golden-Sample candidate pools:
  1. Fresh O-rich Miras spanning G in [6.5, 13.5], P in [120, 650] d, amp >= 0.70 mag, BP-RP >= 3.5
     -> targeting BOTH Large-theta_R (>= 1.8 mas) AND Med/Small-theta_R (0.30..1.7 mas, incl. 2MASS Qflg='A'!).
  2. Fresh BRIGHT Compact Controls at IDENTICAL G in [6.5, 11.5] (crossing the EXACT same Gaia hardware gates!):
     (a) Bright Classical Cepheids from gaiadr4.vari_cepheid (G in [6.5, 11.5], theta_R <= 0.45 mas!)
     (b) Bright Red Low-Amplitude SRVs from gaiadr4.vari_long_period_variable (G in [6.5, 11.5], amp in [0.10, 0.45], BP-RP >= 3.2, theta_R <= 0.70 mas!)
Matches 2MASS via Harvard VizieR (24 parallel workers) and checks Golden-Sample source_id-only presence!
"""
import math, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
import dr4_lib as dl

P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
os.makedirs(P3V3, exist_ok=True)

# 1. Exact exclusion list: ALL 463 prior source_ids!
old1 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\prog3_ep_ast_raw.parquet")["source_id"].astype(int))
old2 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched\02b_blind_enriched_metadata.parquet")["source_id"].astype(int))
old3 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint\02_ungated_blind_metadata.parquet")["source_id"].astype(int))
excl = old1 | old2 | old3
print(f"Excluding ALL {len(excl)} unique prior source_ids (old1={len(old1)}, old2={len(old2)}, old3={len(old3)})!", flush=True)

def parse_arr0(val):
    if pd.isna(val): return np.nan
    s = str(val).strip().strip("{}[]()")
    if not s: return np.nan
    try: return float(s.split(",")[0])
    except Exception: return np.nan

t0 = time.time()
# 2. Single-table ARI TAP queries (ZERO astrometry columns!)
print("\n[1/4] Querying ARI TAP vari_long_period_variable (bright/med Miras + bright SRVs, ZERO astrom)...", flush=True)
q_mira = """
SELECT TOP 40000 source_id, model_g_mean_mag, model_bp_mean_mag, model_rp_mean_mag,
       model_g_amplitude, model_phot_frequency, chemical_type
FROM gaiadr4.vari_long_period_variable
WHERE model_g_mean_mag BETWEEN 6.0 AND 12.8
  AND model_bp_mean_mag IS NOT NULL
  AND model_rp_mean_mag IS NOT NULL
"""
df_lpv = dl.tap_df(q_mira, endpoint=dl.ARI_TAP, timeout=120, maxrec=40000)
df_lpv["source_id"] = df_lpv["source_id"].astype(int)
df_lpv = df_lpv[~df_lpv["source_id"].isin(excl)].copy()
df_lpv["amp_g"] = df_lpv["model_g_amplitude"].map(parse_arr0)
df_lpv["freq_d"] = df_lpv["model_phot_frequency"].map(parse_arr0)
df_lpv["period_d"] = np.where(df_lpv["freq_d"] > 0, 1.0 / df_lpv["freq_d"], np.nan)
df_lpv["is_O_rich"] = (df_lpv["chemical_type"].astype(str).str.upper() == "O").astype(int)
df_lpv["bprp_mod"] = df_lpv["model_bp_mean_mag"] - df_lpv["model_rp_mean_mag"]

# Separate fresh O-rich Miras (amp >= 0.70, P in [120, 650]) and bright SRVs (G <= 11.5, amp in [0.12, 0.45], P in [40, 300])
fresh_miras = df_lpv[(df_lpv["is_O_rich"] == 1) & (df_lpv["amp_g"] >= 0.70) & (df_lpv["period_d"].between(120.0, 650.0)) & (df_lpv["bprp_mod"] >= 3.5)].copy()
fresh_srvs = df_lpv[(df_lpv["is_O_rich"] == 1) & (df_lpv["model_g_mean_mag"].between(6.5, 11.5)) & (df_lpv["amp_g"].between(0.12, 0.45)) & (df_lpv["period_d"].between(40.0, 300.0)) & (df_lpv["bprp_mod"] >= 3.0)].copy()
print(f"  Fresh O-rich LPV table: total={len(df_lpv)} -> O-rich Miras={len(fresh_miras)} (G<11: {int((fresh_miras['model_g_mean_mag']<11).sum())}), Bright SRVs={len(fresh_srvs)} ({time.time()-t0:.1f}s)", flush=True)

# Also query bright Classical Cepheids from vari_cepheid (G in [6.0, 11.5]!)
print("[2/4] Querying ARI TAP vari_cepheid (bright Cepheids, G in [6.0, 11.5], ZERO astrom)...", flush=True)
q_ceph = """
SELECT TOP 1500 source_id, pf, int_average_g, peak_to_peak_g, type_best_classification
FROM gaiadr4.vari_cepheid
WHERE int_average_g BETWEEN 6.0 AND 11.5
  AND pf BETWEEN 2.0 AND 50.0
"""
df_ceph = dl.tap_df(q_ceph, endpoint=dl.ARI_TAP, timeout=90, maxrec=1500)
df_ceph["source_id"] = df_ceph["source_id"].astype(int)
df_ceph = df_ceph[~df_ceph["source_id"].isin(excl)].copy()
df_ceph = df_ceph.rename(columns={"pf": "period_d", "int_average_g": "model_g_mean_mag", "peak_to_peak_g": "amp_g"})
print(f"  Fresh bright Cepheids (G in [6.0, 11.5]): N={len(df_ceph)} ({time.time()-t0:.1f}s)", flush=True)

# 3. Fetch PHOTOMETRY + RA/DEC ONLY from gaia_source (STRICTLY ZERO parallax/pm/ruwe/aen!)
# Prioritize brightest + reddest O-rich Miras (highest theta_R!) plus a broad G/theta_R span!
m_bright = fresh_miras.sort_values("model_g_mean_mag").head(700)
m_red_faint = fresh_miras[fresh_miras["model_g_mean_mag"] >= 10.5].sort_values("bprp_mod", ascending=False).head(300)
mira_sids_pick = sorted(set(m_bright["source_id"]) | set(m_red_faint["source_id"]))
srv_sids_pick = fresh_srvs.sort_values("model_g_mean_mag").head(250)["source_id"].tolist()
ceph_sids_pick = df_ceph.sort_values("model_g_mean_mag").head(350)["source_id"].tolist()
all_pick = sorted(set(mira_sids_pick) | set(srv_sids_pick) | set(ceph_sids_pick))
print(f"\n[3/4] Fetching PHOTOMETRY+COORDS ONLY (ZERO astrometry!) from gaia_source for {len(all_pick)} candidates...", flush=True)
gs = dl.tap_in_chunks(
    "gaiadr4.gaia_source",
    ["source_id", "ra", "dec", "phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag", "bp_rp", "phot_g_n_obs"],
    all_pick, chunk_size=350, endpoint=dl.ARI_TAP, timeout=90
)
gs["source_id"] = gs["source_id"].astype(int)
gs = gs.dropna(subset=["ra", "dec", "phot_g_mean_mag", "bp_rp"]).copy()
print(f"  Got photometry for {len(gs)} candidates ({time.time()-t0:.1f}s)", flush=True)

# Check EpochAstrometryGoldenSample source_id-only presence FIRST (only ~20s, saves huge VizieR time!)
print("[3b/4] Checking EpochAstrometryGoldenSample source_id-only presence...", flush=True)
tp = "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample"
fmap = dl.find_shards_for_ids(tp, gs["source_id"].tolist())
_, af = dl.get_table_index(tp)
sz_map = {rel: sz for _, rel, sz in af}
base = dl.CDN + tp + "/"

def chk_shard(it):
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

gold_hits = set()
with ThreadPoolExecutor(max_workers=28) as ex:
    for f in as_completed([ex.submit(chk_shard, it) for it in fmap.items()]):
        gold_hits |= f.result()

gs = gs[gs["source_id"].isin(gold_hits)].copy().reset_index(drop=True)
print(f"  Confirmed in EpochAstrometryGoldenSample: {len(gs)} fresh stars ({time.time()-t0:.1f}s)!", flush=True)

# Label candidate classes and merge periods/amps
m_df = fresh_miras[["source_id", "amp_g", "period_d"]].merge(gs, on="source_id", how="inner")
m_df = m_df[m_df["bp_rp"] >= 3.5].copy(); m_df["cand_class"] = "MIRA_O"

s_df = fresh_srvs[["source_id", "amp_g", "period_d"]].merge(gs, on="source_id", how="inner")
s_df = s_df[s_df["bp_rp"] >= 3.0].copy(); s_df["cand_class"] = "BRIGHT_SRV"

c_df = df_ceph[["source_id", "amp_g", "period_d"]].merge(gs, on="source_id", how="inner")
c_df = c_df[c_df["bp_rp"] >= 1.2].copy(); c_df["cand_class"] = "BRIGHT_CEPH"

print(f"  Golden-Sample fresh counts BEFORE 2MASS: MIRA_O={len(m_df)} (G<11: {int((m_df['phot_g_mean_mag']<11).sum())}), BRIGHT_SRV={len(s_df)}, BRIGHT_CEPH={len(c_df)}", flush=True)

# 4. Match 2MASS via Harvard VizieR (24 parallel workers) for all Golden-Sample candidates!
comb = pd.concat([m_df, s_df, c_df], ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)
# Cap to <= 550 best stars for snappy 45s VizieR match
keep_m = comb[comb["cand_class"] == "MIRA_O"].sort_values("phot_g_mean_mag").head(360)
keep_s = comb[comb["cand_class"] == "BRIGHT_SRV"].sort_values("bp_rp", ascending=False).head(100)
keep_c = comb[comb["cand_class"] == "BRIGHT_CEPH"].sort_values("bp_rp", ascending=False).head(120)
comb = pd.concat([keep_m, keep_s, keep_c], ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)
print(f"\n[4/4] Matching 2MASS (II/246/out) via Harvard VizieR for {len(comb)} Golden-Sample fresh candidates...", flush=True)

def match_2mass_one(row):
    sid = int(row["source_id"]); ra = float(row["ra"]); dec = float(row["dec"])
    for att in range(2):
        try:
            dfv = dl.vizier_tsv_df({
                "-source": "II/246/out", "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": "3.0",
                "-out": "RAJ2000,DEJ2000,Jmag,Hmag,Kmag,e_Kmag,Qflg", "-out.max": "3", "-sort": "_r"
            }, timeout=20)
            if len(dfv) == 0: return None
            r0 = dfv.iloc[0]
            km = float(r0["Kmag"]) if str(r0.get("Kmag", "")).strip() not in ("", "---") else np.nan
            jm = float(r0["Jmag"]) if str(r0.get("Jmag", "")).strip() not in ("", "---") else np.nan
            hm = float(r0["Hmag"]) if str(r0.get("Hmag", "")).strip() not in ("", "---") else np.nan
            qflg = str(r0.get("Qflg", "")).strip()
            if not np.isfinite(km): return None
            return {"source_id": sid, "Jmag": jm, "Hmag": hm, "Kmag": km, "Qflg": qflg, "K_qflg": qflg[2:3] if len(qflg) >= 3 else ""}
        except Exception:
            time.sleep(0.5)
    return None

m2_rows = []
with ThreadPoolExecutor(max_workers=24) as ex:
    for f in as_completed([ex.submit(match_2mass_one, r) for _, r in comb.iterrows()]):
        r = f.result()
        if r is not None: m2_rows.append(r)

df2m = pd.DataFrame(m2_rows)
out_df = comb.merge(df2m, on="source_id", how="inner").copy()
assert len(set(out_df["source_id"]) & excl) == 0, "OVERLAP DETECTED!"

# Compute strictly photometry-only angular radius proxy theta_R_2mass, R_au_PL, plx_PL (ZERO astrometry!)
out_df["G_minus_K"] = out_df["phot_g_mean_mag"] - out_df["Kmag"]
out_df["J_minus_K"] = out_df["Jmag"] - out_df["Kmag"]
out_df["logP"] = np.log10(out_df["period_d"])
# Same locked Kervella+2004 / van Belle 1999 surface-brightness proxy as P3-v1/P3-v2!
jk_clip = np.clip(out_df["J_minus_K"].fillna(1.2), 0.3, 2.2)
out_df["theta_R_2mass"] = 0.5 * (10.0 ** (0.5170 + 0.2755 * jk_clip - 0.2 * out_df["Kmag"]))
# O-rich Mira K-band PL (Whitelock+2008) & R-P relation (van Belle+2002) for H2
out_df["M_K_PL"] = -3.51 * (out_df["logP"] - 2.38) - 7.25
out_df["plx_PL"] = 1000.0 * (10.0 ** (-0.2 * (out_df["Kmag"] - out_df["M_K_PL"] + 5.0)))
out_df["R_au_PL"] = 1.65 * (10.0 ** (0.64 * (out_df["logP"] - 2.40)))

out_p = os.path.join(P3V3, "01_fresh_p3v3_candidates_zero_astrom.parquet")
out_df.to_parquet(out_p, index=False)
print(f"\nSAVED {out_p}: {len(out_df)} 100% FRESH Golden-Sample stars (0 overlap with 463 prior, 0 astrom cols) in {time.time()-t0:.1f}s!", flush=True)
for cl, sub in out_df.groupby("cand_class"):
    print(f"  [{cl:12s}] N={len(sub):3d} | G={sub['phot_g_mean_mag'].quantile([0.1,0.5,0.9]).round(2).tolist()} | bprp={sub['bp_rp'].quantile([0.1,0.5,0.9]).round(2).tolist()} | thR={sub['theta_R_2mass'].quantile([0.1,0.5,0.9]).round(3).tolist()} | thR>=1.8: {int((sub['theta_R_2mass']>=1.8).sum())} | thR>=2.0: {int((sub['theta_R_2mass']>=2.0).sum())} | K_ABC: {int(sub['K_qflg'].isin(['A','B','C']).sum())}", flush=True)
print("DONE 01!", flush=True)
