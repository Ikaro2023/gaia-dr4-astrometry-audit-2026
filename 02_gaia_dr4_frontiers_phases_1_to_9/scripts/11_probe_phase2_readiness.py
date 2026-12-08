import sys, time
import pandas as pd
sys.path.insert(0, r'C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts')
import dr4_lib as dl

t0 = time.time()
q_tbl = dl.tap_df("SELECT table_name FROM TAP_SCHEMA.tables WHERE schema_name='gaiadr4'", timeout=20, retries=1)
print("ALL ARI gaiadr4 tables:", sorted(q_tbl["table_name"].tolist()), flush=True)

t1 = time.time()
q_pm = dl.tap_df("""
SELECT COUNT(*) AS n_all,
       SUM(CASE WHEN m2 BETWEEN 1.8 AND 3.0 THEN 1 ELSE 0 END) AS n_mid,
       SUM(CASE WHEN m2 BETWEEN 0.5 AND 1.5 THEN 1 ELSE 0 END) AS n_ctrl,
       SUM(CASE WHEN m2 > 3.0 THEN 1 ELSE 0 END) AS n_heavy
FROM gaiadr4.nss_masses
WHERE combination_method = 'PAIR_M1'
""", timeout=25, retries=1)
print("2) PAIR_M1 pool:", q_pm.to_dict(orient="records"), f"({time.time()-t1:.1f}s)", flush=True)

m6c = pd.read_parquet(dl.DATA_DIR + r"\step6c_untruncated_2mass_remediated_v2.parquet")
mira26 = m6c[(m6c["model_g_amplitude"].notna()) & (m6c["model_g_amplitude"] > 1.0) & (m6c["theta_R_2mass"] > 0.5)]["source_id"].astype(int).tolist()
srv_hi = m6c[(m6c["model_g_amplitude"].notna()) & (m6c["model_g_amplitude"] <= 1.0) & (m6c["theta_R_2mass"] > 2.0)]["source_id"].astype(int).tolist()[:50]
g_m = dl.find_shards_for_ids("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample", mira26)
e_m = dl.find_shards_for_ids("Gaia/gdr4/Astrometry/EpochAstrometry", mira26)
ep_m = dl.find_shards_for_ids("Gaia/gdr4/Photometry/EpochPhotometry", mira26)
g_s = dl.find_shards_for_ids("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample", srv_hi)
print(f"3) 26 Miras shards: Golden={sum(len(v) for v in g_m.values())} ({len(g_m)} files), EpochAstro={sum(len(v) for v in e_m.values())} ({len(e_m)} files), EpochPhot={sum(len(v) for v in ep_m.values())} ({len(ep_m)} files) | 50 big SRVs Golden={sum(len(v) for v in g_s.values())}", flush=True)
