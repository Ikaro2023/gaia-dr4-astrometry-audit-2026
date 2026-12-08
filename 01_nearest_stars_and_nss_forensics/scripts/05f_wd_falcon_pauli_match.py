import pandas as pd
import numpy as np

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
f10 = pd.read_parquet(f"{DATA}\\vizier_falcon2010.parquet")
p06 = pd.read_parquet(f"{DATA}\\vizier_pauli2006.parquet")
nsd = pd.read_parquet(f"{DATA}\\NearestStarsDynamics.parquet")
wds = nsd[(nsd["model_type"] == "lin") & (nsd["objtype"] == "WD")].copy()

print("Falcon+2010 unique WDs:", f10["Name"].nunique(), "rows:", len(f10))
print("Pauli+2006 unique WDs:", p06["Name"].nunique(), "rows:", len(p06))
f10["Adp-V"] = pd.to_numeric(f10["Adp-V"], errors="coerce")
f10["e_Adp-V"] = pd.to_numeric(f10["e_Adp-V"], errors="coerce")
f10["_RA"] = pd.to_numeric(f10["_RA"], errors="coerce")
f10["_DE"] = pd.to_numeric(f10["_DE"], errors="coerce")
p06["RV"] = pd.to_numeric(p06["RV"], errors="coerce")
p06["e_RV"] = pd.to_numeric(p06["e_RV"], errors="coerce")
p06["_RA"] = pd.to_numeric(p06["_RA"], errors="coerce")
p06["_DE"] = pd.to_numeric(p06["_DE"], errors="coerce")

f10_g = f10.groupby("Name").agg(
    n_obs=("Adp-V", "count"),
    v_app=("Adp-V", "mean"),
    v_app_std=("Adp-V", "std"),
    e_v=("e_Adp-V", "median"),
    ra=("_RA", "first"),
    dec=("_DE", "first"),
).reset_index()

print("\n=== CROSS-MATCH OF NSD 19 WDs WITH FALCON+2010 & PAULI+2006 ===")
for _, w in wds.sort_values("rv_astrom_error").iterrows():
    df_f = f10_g[np.hypot((f10_g["ra"] - w["ra"]) * np.cos(np.deg2rad(w["dec"])), f10_g["dec"] - w["dec"]) < 0.08]
    df_p = p06[np.hypot((p06["_RA"] - w["ra"]) * np.cos(np.deg2rad(w["dec"])), p06["_DE"] - w["dec"]) < 0.08]
    f_str = f"F10:{df_f.iloc[0]['Name']} v_app={df_f.iloc[0]['v_app']:+.2f}±{df_f.iloc[0]['e_v']:.2f} (n={df_f.iloc[0]['n_obs']})" if len(df_f) > 0 else ""
    p_str = f"P06:{df_p.iloc[0]['Name']} RV_corr={df_p.iloc[0]['RV']:+.1f}±{df_p.iloc[0]['e_RV']:.1f}" if len(df_p) > 0 else ""
    if f_str or p_str:
        print(f"{w['common_name']:18s} | rv_astrom={w['rv_astrom']:+7.2f}±{w['rv_astrom_error']:5.2f} | grav_pred={w['grav_shift']:5.2f} | {f_str:44s} | {p_str}")

# Normalize names to join Falcon+2010 with Pauli+2006!
f10_g["key"] = f10_g["Name"].astype(str).str.replace(" ", "", regex=False).str.upper()
p06["key"] = p06["Name"].astype(str).str.replace(" ", "", regex=False).str.upper()
m_fp = f10_g.merge(p06[["key", "RV", "e_RV", "pmRA", "pmDE", "Dist"]], on="key", how="inner")
m_fp["pm"] = np.hypot(pd.to_numeric(m_fp["pmRA"], errors="coerce"), pd.to_numeric(m_fp["pmDE"], errors="coerce"))
m_fp["Dist"] = pd.to_numeric(m_fp["Dist"], errors="coerce")
m_fp["persp_sens"] = m_fp["pm"] / m_fp["Dist"]
m_fp["v_gr_spy"] = m_fp["v_app"] - m_fp["RV"]
print(f"\nFalcon+2010 ∩ Pauli+2006 overlap: N={len(m_fp)} DA WDs! Top 20 by pm/Dist:")
print(m_fp.sort_values("persp_sens", ascending=False)[["Name", "Dist", "pm", "persp_sens", "v_app", "e_v", "RV", "v_gr_spy", "ra", "dec"]].head(20).to_string(index=False))
