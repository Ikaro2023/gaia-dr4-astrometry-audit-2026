"""
01_build_p3v4_blind_sample.py
100% STRICTLY CLASSICAL. 100% BLIND TO ASTROMETRY (ZERO parallax, pm, RUWE, AEN, IPD, NSS, or epoch astrometry!).
ZERO OVERLAP WITH ALL 663 PRIOR STARS (42 old + 266 P3-v1 + 155 P3-v2 + 200 P3-v3).

Constructs the 2x2 factorial fresh unseen Gaia DR4 Golden-Sample cohort (N = 180 stars):
  - G4_QUIET_RED_SMALL  (N = 50): Fresh G in [6.5, 8.7] (Gate-4), BP-RP >= 4.5, low-amp non-Mira (amp_g < 0.25, not SIMBAD Mi*), small-mod theta_R_midIR <= 1.35 mas
  - G4_QUIET_RED_LARGE  (N = 50): Fresh G in [5.6, 8.7] (Gate-4), BP-RP >= 4.5, low-amp non-Mira (amp_g < 0.25, not SIMBAD Mi*), large theta_R_midIR >= 1.95 mas
  - G4_FRESH_LARGE_MIRA (N = 50): Fresh O-rich Miras (0/663 overlap), G <= 9.8, top 50 by theta_R_midIR (>= 1.45 mas)
  - G4_FRESH_SMALL_MIRA (N = 30): Fresh O-rich Miras (0/663 overlap), theta_R_midIR <= 0.72 mas (small-radius Mira null replication)
"""
import math, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
import dr4_lib as dl

P3V4 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_mira_p3v4_20261208"
os.makedirs(P3V4, exist_ok=True)
t0 = time.time()

# 1. Exact exclusion set: ALL 663 unique prior stars!
old1 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\prog3_ep_ast_raw.parquet")["source_id"].astype(int))
old2 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched\02b_blind_enriched_metadata.parquet")["source_id"].astype(int))
old3 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint\02_ungated_blind_metadata.parquet")["source_id"].astype(int))
old4 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved\02b_p3v3_blind_metadata_with_indep_ir.parquet")["source_id"].astype(int))
EXCL = old1 | old2 | old3 | old4
assert len(EXCL) == 663, f"Expected 663 prior stars, got {len(EXCL)}"
print(f"Verified strict exclusion of ALL {len(EXCL)} prior source_ids!", flush=True)

meta_p3 = pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved\02b_p3v3_blind_metadata_with_indep_ir.parquet")
p3_ir = meta_p3[np.isfinite(meta_p3["akari_S09_Jy"]) & (meta_p3["akari_S09_Jy"] > 0)]
C_MIDIR = float(np.median(p3_ir["theta_R_midir_indep"] / np.sqrt(p3_ir["akari_S09_Jy"])))
print(f"Fixed P3-v3 mid-IR radius constant C_MIDIR = {C_MIDIR:.5f} mas / sqrt(Jy)", flush=True)

# 2. Load blind Gate-4 ultra-red Golden-Sample pool (ZERO astrometry!)
g4_pool = pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3\scratch\blind_gate4_ultrared_enriched.parquet").copy()
sim_g4 = pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3\scratch\blind_gate4_ultrared_simbad.parquet")[["source_id", "main_id", "otype", "sp_type"]].drop_duplicates("source_id")
g4_pool["source_id"] = g4_pool["source_id"].astype(int)
g4_pool = g4_pool[~g4_pool["source_id"].isin(EXCL)].merge(sim_g4, on="source_id", how="left")
g4_pool["F_mid"] = np.where(np.isfinite(g4_pool["S09"]) & (g4_pool["S09"] > 0), g4_pool["S09"], g4_pool["F12"] * 1.15)
g4_pool["theta_R_midir"] = C_MIDIR * np.sqrt(g4_pool["F_mid"])
g4_pool["r25_12"] = g4_pool["F25"] / g4_pool["F12"]
g4_pool["r18_09"] = g4_pool["S18"] / g4_pool["S09"]

# Cache SIMBAD otype checks for remaining Gate-4 quiet candidates
sim_cache = os.path.join(P3V4, "01a_simbad_otype_cache.parquet")
if os.path.exists(sim_cache):
    sd = pd.read_parquet(sim_cache)
    g4_pool = g4_pool.merge(sd, on="source_id", how="left")
    for c in ["main_id", "otype", "sp_type"]:
        g4_pool[c] = g4_pool[c].fillna(g4_pool[c + "_2"])
        g4_pool = g4_pool.drop(columns=[c + "_2"])
else:
    need_sim = g4_pool[(g4_pool["bp_rp"] >= 4.5) & g4_pool["otype"].isna() & (g4_pool["amp_g"].notna()) & (g4_pool["amp_g"] < 0.25)].copy()
    print(f"Checking SIMBAD otype for {len(need_sim)} remaining Gate-4 quiet candidates...", flush=True)
    def qsim(r):
        try:
            q = f"SELECT TOP 1 main_id, otype, sp_type FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r['ra']:.5f}, {r['dec']:.5f}, 0.003)) = 1"
            d = dl.simbad_tap_df(q, timeout=15)
            if len(d) > 0:
                return int(r["source_id"]), str(d.iloc[0]["main_id"]), str(d.iloc[0]["otype"]), str(d.iloc[0]["sp_type"])
        except Exception: pass
        return int(r["source_id"]), "", "", ""
    with ThreadPoolExecutor(max_workers=14) as ex:
        srows = list(ex.map(qsim, [r for _, r in need_sim.iterrows()]))
    sd = pd.DataFrame(srows, columns=["source_id", "main_id_2", "otype_2", "sp_type_2"])
    sd.to_parquet(sim_cache, index=False)
    g4_pool = g4_pool.merge(sd, on="source_id", how="left")
    for c in ["main_id", "otype", "sp_type"]:
        g4_pool[c] = g4_pool[c].fillna(g4_pool[c + "_2"])
        g4_pool = g4_pool.drop(columns=[c + "_2"])

quiet_all = g4_pool[
    (g4_pool["bp_rp"] >= 4.5) &
    (g4_pool["amp_g"].between(0.03, 0.249)) &
    (~g4_pool["otype"].fillna("").isin(["Mi*", "Mi?", "OH*", "C*", "C*?"])) &
    (g4_pool["chemical_type"].fillna("O").astype(str).str.upper() != "C") &
    np.isfinite(g4_pool["theta_R_midir"]) &
    np.isfinite(g4_pool["Kmag"])
].copy()

arm1 = quiet_all[quiet_all["theta_R_midir"] <= 1.35].sort_values("bp_rp", ascending=False).head(50).copy()
arm1["arm"] = "G4_QUIET_RED_SMALL"

arm2 = quiet_all[(quiet_all["theta_R_midir"] >= 1.95) & (~quiet_all["source_id"].isin(arm1["source_id"]))].sort_values("bp_rp", ascending=False).head(50).copy()
arm2["arm"] = "G4_QUIET_RED_LARGE"
print(f"  Arm 1 G4_QUIET_RED_SMALL: N={len(arm1)} (med G={arm1['phot_g_mean_mag'].median():.2f}, BP-RP={arm1['bp_rp'].median():.2f}, thIR={arm1['theta_R_midir'].median():.2f}, amp={arm1['amp_g'].median():.2f})", flush=True)
print(f"  Arm 2 G4_QUIET_RED_LARGE: N={len(arm2)} (med G={arm2['phot_g_mean_mag'].median():.2f}, BP-RP={arm2['bp_rp'].median():.2f}, thIR={arm2['theta_R_midir'].median():.2f}, amp={arm2['amp_g'].median():.2f})", flush=True)

# 3. Assemble ALL fresh unseen O-rich Miras from 01b (unused) + g4_pool (amp>=0.70 OR SIMBAD Mi* with chemical_type != C)!
p01b = pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved\01b_all_fresh_p3v3_pool_zero_astrom.parquet")
p01b["source_id"] = p01b["source_id"].astype(int)
rem_mira_01b = p01b[(p01b["cand_class"] == "MIRA_O") & (~p01b["source_id"].isin(EXCL))].copy()

used_q = set(arm1["source_id"]) | set(arm2["source_id"])
g4_mira_cand = g4_pool[
    ((g4_pool["amp_g"] >= 0.70) | (g4_pool["otype"] == "Mi*")) &
    (g4_pool["chemical_type"].fillna("O").astype(str).str.upper() != "C") &
    (~g4_pool["otype"].fillna("").isin(["C*", "C*?", "S*"])) &
    (~g4_pool["source_id"].isin(used_q))
].copy()
# Include ALL remaining 01b Miras with theta_R_2mass >= 1.35 (G <= 10.0) + small Miras <= 0.75 (brightest 70)!
lg_01b_cand = rem_mira_01b[(rem_mira_01b["phot_g_mean_mag"] <= 10.0) & (rem_mira_01b["theta_R_2mass"] >= 1.35)].copy()
sm_01b_cand = rem_mira_01b[rem_mira_01b["theta_R_2mass"] <= 0.75].sort_values("phot_g_mean_mag").head(70).copy()

need_ir_mira = pd.concat([
    lg_01b_cand[["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "Kmag", "period_d", "amp_g", "theta_R_2mass"]],
    sm_01b_cand[["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "Kmag", "period_d", "amp_g", "theta_R_2mass"]],
]).drop_duplicates("source_id").reset_index(drop=True)

ir_cache = os.path.join(P3V4, "01b_mira_ir_cache.parquet")
if os.path.exists(ir_cache):
    ir_df = pd.read_parquet(ir_cache)
else:
    print(f"\nFetching AKARI (S09,S18) + IRAS (F12,F25) + 2MASS (Rflg,Qflg) for {len(need_ir_mira)} fresh 01b Mira candidates...", flush=True)
    def q_ir_all(r):
        c = f"{r['ra']:.6f} {r['dec']:+.6f}"
        res = {"source_id": int(r["source_id"]), "S09": np.nan, "S18": np.nan, "F12": np.nan, "F25": np.nan, "Qflg": "", "Rflg": ""}
        try:
            d = dl.vizier_tsv_df({"-source": "II/246/out", "-c": c, "-c.rs": "5", "-out.max": "1", "-out": "Qflg,Rflg"}, timeout=15)
            if len(d) > 0:
                res["Qflg"] = str(d.iloc[0].get("Qflg", "")).strip()
                res["Rflg"] = str(d.iloc[0].get("Rflg", "")).strip()
        except Exception: pass
        try:
            d = dl.vizier_tsv_df({"-source": "II/297/irc", "-c": c, "-c.rs": "10", "-out.max": "1", "-out": "S09,S18"}, timeout=15)
            if len(d) > 0:
                for k in ["S09", "S18"]:
                    try: res[k] = float(d.iloc[0][k])
                    except Exception: pass
        except Exception: pass
        try:
            d = dl.vizier_tsv_df({"-source": "II/125/main", "-c": c, "-c.rs": "25", "-out.max": "1", "-out": "Fnu_12,Fnu_25"}, timeout=15)
            if len(d) > 0:
                try: res["F12"] = float(d.iloc[0]["Fnu_12"])
                except Exception: pass
                try: res["F25"] = float(d.iloc[0]["Fnu_25"])
                except Exception: pass
        except Exception: pass
        return res
    with ThreadPoolExecutor(max_workers=20) as ex:
        ir_df = pd.DataFrame(list(ex.map(q_ir_all, [r for _, r in need_ir_mira.iterrows()])))
    ir_df.to_parquet(ir_cache, index=False)

need_ir_mira = need_ir_mira.merge(ir_df, on="source_id", how="left")
need_ir_mira["F_mid"] = np.where(np.isfinite(need_ir_mira["S09"]) & (need_ir_mira["S09"] > 0), need_ir_mira["S09"], need_ir_mira["F12"] * 1.15)
need_ir_mira["theta_R_midir"] = C_MIDIR * np.sqrt(need_ir_mira["F_mid"])
need_ir_mira["r25_12"] = need_ir_mira["F25"] / need_ir_mira["F12"]
need_ir_mira["r18_09"] = need_ir_mira["S18"] / need_ir_mira["S09"]

cols_keep = ["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "Kmag", "Qflg", "Rflg", "S09", "S18", "F12", "F25", "theta_R_midir", "r25_12", "r18_09", "period_d", "amp_g"]
for d_tmp in [g4_mira_cand, need_ir_mira, arm1, arm2]:
    for c in cols_keep:
        if c not in d_tmp.columns: d_tmp[c] = np.nan

# Arm 3: G4_FRESH_LARGE_MIRA (N=50): top 50 fresh O-rich Miras by theta_R_midir (>= 1.40 mas, G <= 9.8)!
all_fresh_lg_mira = pd.concat([g4_mira_cand[cols_keep], need_ir_mira[cols_keep]]).drop_duplicates("source_id")
all_fresh_lg_mira = all_fresh_lg_mira[
    np.isfinite(all_fresh_lg_mira["theta_R_midir"]) &
    (all_fresh_lg_mira["theta_R_midir"] >= 1.40) &
    (all_fresh_lg_mira["phot_g_mean_mag"] <= 9.8) &
    ((all_fresh_lg_mira["amp_g"] >= 0.70) | (all_fresh_lg_mira["amp_g"].isna()))
].sort_values("theta_R_midir", ascending=False)
arm3 = all_fresh_lg_mira.head(50).copy()
arm3["arm"] = "G4_FRESH_LARGE_MIRA"

# Arm 4: G4_FRESH_SMALL_MIRA (N=30): small-radius O-rich Miras (theta_R_midir <= 0.72 mas, amp >= 0.70)!
all_fresh_sm_mira = need_ir_mira[
    np.isfinite(need_ir_mira["theta_R_midir"]) &
    (need_ir_mira["theta_R_midir"] <= 0.72) &
    (~need_ir_mira["source_id"].isin(arm3["source_id"])) &
    (need_ir_mira["amp_g"] >= 0.70)
].sort_values("phot_g_mean_mag").head(30).copy()
arm4 = all_fresh_sm_mira[cols_keep].copy()
arm4["arm"] = "G4_FRESH_SMALL_MIRA"

print(f"  Arm 3 G4_FRESH_LARGE_MIRA: N={len(arm3)} (avail={len(all_fresh_lg_mira)}, med G={arm3['phot_g_mean_mag'].median():.2f}, BP-RP={arm3['bp_rp'].median():.2f}, thIR={arm3['theta_R_midir'].median():.2f}, min_thIR={arm3['theta_R_midir'].min():.2f})", flush=True)
print(f"  Arm 4 G4_FRESH_SMALL_MIRA: N={len(arm4)} (med G={arm4['phot_g_mean_mag'].median():.2f}, BP-RP={arm4['bp_rp'].median():.2f}, thIR={arm4['theta_R_midir'].median():.2f})", flush=True)

sel = pd.concat([arm1[cols_keep + ["arm"]], arm2[cols_keep + ["arm"]], arm3[cols_keep + ["arm"]], arm4[cols_keep + ["arm"]]], ignore_index=True)
sel["source_id"] = sel["source_id"].astype(int)
assert len(sel) == sel["source_id"].nunique(), "Duplicate source_ids across arms!"
assert len(set(sel["source_id"]) & EXCL) == 0, "OVERLAP WITH PRIOR 663 STARS!"
print(f"\nTOTAL FRESH P3-V4 SELECTED SAMPLE: N = {len(sel)} (0/663 prior overlap verified!)", flush=True)

# 4. Fetch BLIND EpochPhotometry from exact ESA CDN path ("Gaia/gdr4/Photometry/EpochPhotometry")!
ep_pho_path = os.path.join(P3V4, "01_p3v4_blind_epoch_photometry_raw.parquet")
tp = "Gaia/gdr4/Photometry/EpochPhotometry"
cols = ["source_id", "transit_id", "g_mag", "bp_mag", "rp_mag"]
fmap = dl.find_shards_for_ids(tp, sel["source_id"].tolist())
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
ep_pho.to_parquet(ep_pho_path, index=False)
print(f"Saved {ep_pho_path}: {len(ep_pho)} rows across {ep_pho['source_id'].nunique()}/{len(sel)} stars ({time.time()-t0:.1f}s)!", flush=True)

# Summarize blind epoch photometry per star (ZERO astrometry!)
ep_rows = []
for sid, grp in ep_pho.groupby("source_id"):
    g_l, bp_l, rp_l = [], [], []
    for _, r in grp.iterrows():
        n = len(np.atleast_1d(r["transit_id"]))
        def ga(c):
            if c not in r or r[c] is None: return np.full(n, np.nan)
            a = np.atleast_1d(r[c]).astype(float)
            return a if len(a) == n else np.full(n, a[0] if len(a) else np.nan)
        g_l.extend(ga("g_mag").tolist()); bp_l.extend(ga("bp_mag").tolist()); rp_l.extend(ga("rp_mag").tolist())
    g_a = np.array(g_l, float); c_a = np.array(bp_l, float) - np.array(rp_l, float)
    mk = np.isfinite(g_a) & np.isfinite(c_a)
    g_a, c_a = g_a[mk], c_a[mk]
    if len(g_a) < 10: continue
    log_sig_pred = float(np.median(0.2 * np.maximum(g_a - 12.0, 0.0)))
    ep_rows.append({
        "source_id": int(sid), "n_ep_pho": int(len(g_a)),
        "med_G_ep": float(np.median(g_a)), "min_G_ep": float(np.percentile(g_a, 5)),
        "med_bprp_ep": float(np.median(c_a)),
        "col_span_95_5": float(np.percentile(c_a, 95) - np.percentile(c_a, 5)),
        "G_span_95_5": float(np.percentile(g_a, 95) - np.percentile(g_a, 5)),
        "frac_g_lt_8p8": float(np.mean(g_a < 8.8)),
        "frac_g_lt_11": float(np.mean(g_a < 11.0)),
        "log_sig_al_pred": log_sig_pred,
    })
ep_df = pd.DataFrame(ep_rows)
meta = sel.merge(ep_df, on="source_id", how="inner").copy()
meta["K_qflg"] = meta["Qflg"].astype(str).str[2:3]
meta["K_rflg"] = meta["Rflg"].astype(str).str[2:3]
meta["is_K_sat_rflg3"] = (meta["K_rflg"] == "3").astype(int)
meta["logP"] = np.log10(np.clip(meta["period_d"].fillna(150.0), 10.0, 2000.0))
meta["log10_thetaR_midir"] = np.log10(meta["theta_R_midir"])
meta = meta.sort_values(["arm", "source_id"]).reset_index(drop=True)

meta_path = os.path.join(P3V4, "01_p3v4_blind_metadata.parquet")
meta.to_parquet(meta_path, index=False)
print(f"\nSAVED {meta_path}: {len(meta)}/{len(sel)} stars with complete blind photometry + mid-IR radii!", flush=True)
print("\n=== BLIND P3-V4 2x2 FACTORIAL COHORT BALANCE TABLE (ZERO ASTROMETRY!) ===")
print(meta.groupby("arm").agg(
    N=("source_id", "count"),
    med_G=("med_G_ep", "median"),
    min_G=("min_G_ep", "median"),
    med_bprp=("med_bprp_ep", "median"),
    col_span=("col_span_95_5", "median"),
    G_span=("G_span_95_5", "median"),
    f_lt88=("frac_g_lt_8p8", "median"),
    med_thIR=("theta_R_midir", "median"),
    med_amp=("amp_g", "median"),
    med_r25_12=("r25_12", "median"),
    n_bprp_ge5=("med_bprp_ep", lambda s: int((s >= 5.0).sum())),
).round(3).to_string(), flush=True)
print(f"\nDONE 01 in {time.time()-t0:.1f}s!", flush=True)
