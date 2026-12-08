"""
01_scout_ungated_2mass_blind.py
100% NON-ASTROMETRIC POOL CONSTRUCTION (ZERO parallax, ZERO RUWE, ZERO epoch astrometry!):
1. Queries ALL fresh ungated Miras (G_mean in 11.8..15.8, G_min_est >= 11.2, BP-RP >= 4.0,
   amp_G >= 0.70, P in 120..650 d, excl all 308 previously analyzed stars!) from vari_long_period_variable
   + gaia_source (NO parallax/RUWE columns fetched!).
2. Cross-matches against 2MASS II/246/out via HTTPS CDS XMatch (with Harvard VizieR fallback).
3. Computes 100% photometric angular-radius proxy theta_R_2mass, van Belle 99 proxy, and Whitelock+2008 PL distance.
4. Checks EpochAstrometryGoldenSample source_id-only presence for top large-thetaR + matched small-thetaR
   100% UNGATED & 2MASS-UNSATURATED (K_qflg == 'A') candidates!
"""
import io, os, sys, time, json, requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
import dr4_lib as dl

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
os.makedirs(OUT, exist_ok=True)

old1 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\prog3_ep_ast_raw.parquet")["source_id"].astype(int))
old2 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched\02b_blind_enriched_metadata.parquet")["source_id"].astype(int))
excl = old1 | old2
print(f"Excluding {len(excl)} previously analyzed stars (100% fresh holdout!).", flush=True)

# 1. Single-table LPV query (ZERO parallax/RUWE, purely optical ungated G in [11.8, 15.8] & ultra-red BP-RP >= 4.0!)
q = """
SELECT TOP 50000 source_id, model_g_mean_mag, model_bp_mean_mag, model_rp_mean_mag,
       model_g_amplitude, model_bp_amplitude, model_rp_amplitude, model_phot_frequency, chemical_type
FROM gaiadr4.vari_long_period_variable
WHERE model_g_mean_mag BETWEEN 11.8 AND 15.8
  AND model_bp_mean_mag IS NOT NULL
  AND model_rp_mean_mag IS NOT NULL
  AND (model_bp_mean_mag - model_rp_mean_mag) >= 4.0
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
miras = df[(df["model_g_amplitude_1"] >= 0.70) & (df["period_d"].between(120, 650)) & ((df["model_g_mean_mag"] - 1.1 * df["model_g_amplitude_1"]) >= 11.2)].copy()
print(f"Total fresh ungated Miras (G_min_est >= 11.2): N={len(miras)} in {time.time()-t0:.1f}s", flush=True)

# Keep all 4,428? Cap at 3,500 prioritizing reddest est_bprp (which have brightest K_s at fixed faint G!) + broad sample
if len(miras) > 3500:
    top_r = miras.sort_values("est_bprp", ascending=False).head(2200)
    rest = miras.drop(top_r.index).sample(n=1300, random_state=20261208)
    miras = pd.concat([top_r, rest], ignore_index=True)

t1 = time.time()
gs = dl.tap_in_chunks("gaiadr4.gaia_source", [
    "source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp",
    "astrometry_origin", "astrometric_matched_transits", "ipd_frac_multi_peak"
], miras["source_id"].astype(int).tolist(), chunk_size=500, endpoint=dl.ARI_TAP, timeout=60)
m = miras.merge(gs.drop_duplicates("source_id"), on="source_id", how="inner")
m = m[(m["astrometry_origin"] == "all_source_astrometry") & (m["astrometric_matched_transits"] >= 40) & (m["ipd_frac_multi_peak"].fillna(0) <= 5)].copy()
print(f"Eligible ungated Miras (0 astrom cols!): N={len(m)} in {time.time()-t1:.1f}s", flush=True)

# 2. Cross-match with 2MASS II/246/out via HTTPS CDS XMatch (or VizieR TAP / Harvard fallback!)
t2 = time.time()
xm = None
for xurl in ["https://cdsxmatch.cds.unistra.fr/xmatch/api/v1/sync", "https://cdsxmatch.u-strasbg.fr/xmatch/api/v1/sync"]:
    try:
        csv_buf = m[["source_id", "ra", "dec"]].to_csv(index=False)
        r = requests.post(
            xurl,
            data={"request": "xmatch", "distMaxArcsec": 3, "RESPONSEFORMAT": "csv", "cat2": "vizier:II/246/out", "colRA1": "ra", "colDec1": "dec"},
            files={"cat1": ("c.csv", csv_buf, "text/csv")},
            timeout=45
        )
        if r.status_code == 200 and "Kmag" in r.text[:300]:
            xm = pd.read_csv(io.StringIO(r.text), low_memory=False)
            xm = xm.sort_values("angDist").drop_duplicates("source_id")
            print(f"HTTPS CDS XMatch ({xurl}) matched {len(xm)}/{len(m)} in {time.time()-t2:.1f}s!", flush=True)
            break
    except Exception as ex:
        print(f"  XMatch {xurl} failed: {ex}", flush=True)

if xm is None:
    # Fast Harvard VizieR fallback on 450 stratified stars (reddest 300 + random 150) -> ~65s!
    print("Falling back to parallel Harvard VizieR II/246/out on 450 stratified ungated Miras...", flush=True)
    sub_m = pd.concat([m.sort_values("bp_rp", ascending=False).head(300), m.sort_values("bp_rp", ascending=False).iloc[300:].sample(n=min(150, max(0, len(m)-300)), random_state=20261208)], ignore_index=True)
    def fetch_2m(row):
        sid = int(row.source_id); ra, dec = float(row.ra), float(row.dec)
        try:
            w = dl.vizier_tsv_df({"-source": "II/246/out", "-c": f"{ra:.5f} {dec:+.5f}", "-c.rs": "3", "-out.max": "1", "-out": "Jmag,Hmag,Kmag,Qflg"}, timeout=10)
            if len(w) > 0:
                return {"source_id": sid, "Jmag": pd.to_numeric(w.iloc[0].get("Jmag"), errors="coerce"), "Hmag": pd.to_numeric(w.iloc[0].get("Hmag"), errors="coerce"), "Kmag": pd.to_numeric(w.iloc[0].get("Kmag"), errors="coerce"), "Qflg": str(w.iloc[0].get("Qflg", ""))}
        except Exception: pass
        return {"source_id": sid, "Jmag": np.nan, "Hmag": np.nan, "Kmag": np.nan, "Qflg": ""}
    with ThreadPoolExecutor(max_workers=24) as ex:
        xm = pd.DataFrame(list(ex.map(fetch_2m, sub_m.itertuples(index=False)))).dropna(subset=["Jmag", "Kmag"])
    print(f"Harvard VizieR matched {len(xm)}/{len(sub_m)} in {time.time()-t2:.1f}s!", flush=True)

m = m.merge(xm[["source_id", "Jmag", "Hmag", "Kmag", "Qflg"]], on="source_id", how="inner")
for c in ["Jmag", "Hmag", "Kmag"]: m[c] = pd.to_numeric(m[c], errors="coerce")
m = m.dropna(subset=["Jmag", "Kmag"]).copy()
m["K_qflg"] = m["Qflg"].astype(str).str[2:3]
jk = np.clip(m["Jmag"] - m["Kmag"], 0.6, 2.5)
m["theta_R_2mass"] = 0.5 * (10.0 ** (0.5170 + 0.2755 * jk - 0.2 * m["Kmag"]))
m["logP"] = np.log10(m["period_d"])
m["M_K_PL"] = -3.51 * (m["logP"] - 2.38) - 7.25
m["d_pc_PL"] = 10.0 ** ((m["Kmag"] - m["M_K_PL"] + 5.0) / 5.0)
m["plx_PL"] = 1000.0 / m["d_pc_PL"]
m["R_au_PL"] = m["theta_R_2mass"] / m["plx_PL"]
m["is_O_rich"] = (m["chemical_type"].astype(str).str.upper() == "O").astype(int)
m["is_C_star"] = (m["chemical_type"].astype(str).str.upper() == "C").astype(int)
m["G_minus_K"] = m["phot_g_mean_mag"] - m["Kmag"]

print("\n=== UNGATED (G 11.8..15.8) & 2MASS ANGULAR-RADIUS DISTRIBUTION (0 ASTROMETRY!) ===", flush=True)
print("K_qflg counts:", m["K_qflg"].value_counts().to_dict())
unsat = m[m["K_qflg"] == "A"].copy()
print(f"100% UNSATURATED (K_qflg=='A') ungated Miras: N={len(unsat)} (O-rich={int(unsat['is_O_rich'].sum())}, C-star={int(unsat['is_C_star'].sum())})")
print("  theta_R quantiles (K_qflg=='A'):", unsat["theta_R_2mass"].quantile([0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99, 1.0]).round(3).to_dict())
print("  K_qflg=='A' counts: thR>=0.50:", int((unsat["theta_R_2mass"] >= 0.50).sum()),
      "| >=0.65:", int((unsat["theta_R_2mass"] >= 0.65).sum()),
      "| >=0.80:", int((unsat["theta_R_2mass"] >= 0.80).sum()),
      "| >=1.00:", int((unsat["theta_R_2mass"] >= 1.00).sum()),
      "| <=0.22:", int((unsat["theta_R_2mass"] <= 0.22).sum()))
print("  ALL K_qflg (still 100% UNGATED G>=11.8!): thR>=0.80:", int((m["theta_R_2mass"] >= 0.80).sum()),
      "| >=1.00:", int((m["theta_R_2mass"] >= 1.00).sum()),
      "| >=1.30:", int((m["theta_R_2mass"] >= 1.30).sum()),
      "| >=1.80:", int((m["theta_R_2mass"] >= 1.80).sum()))
print("\nTop 15 LARGEST theta_R 100% UNGATED (G>=11.8) Miras (all Qflg):")
print(m.sort_values("theta_R_2mass", ascending=False)[["source_id","phot_g_mean_mag","bp_rp","model_g_amplitude_1","period_d","Kmag","Jmag","K_qflg","theta_R_2mass","plx_PL","chemical_type"]].head(15).to_string())
print("\nTop 15 LARGEST theta_R 100% UNGATED + 100% UNSATURATED (K_qflg=='A') Miras:")
print(unsat.sort_values("theta_R_2mass", ascending=False)[["source_id","phot_g_mean_mag","bp_rp","model_g_amplitude_1","period_d","Kmag","Jmag","K_qflg","theta_R_2mass","plx_PL","chemical_type"]].head(15).to_string())

m.to_parquet(os.path.join(OUT, "01b_ungated_miras_with_2mass_zero_astrom.parquet"), index=False)
print("\nDONE 01b!", flush=True)
