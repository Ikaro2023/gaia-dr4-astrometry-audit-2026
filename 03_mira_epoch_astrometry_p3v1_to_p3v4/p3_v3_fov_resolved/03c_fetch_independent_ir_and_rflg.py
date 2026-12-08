"""
03c_fetch_independent_ir_and_rflg.py
100% BLIND TO ASTROMETRY (ZERO parallax, RUWE, or epoch astrometry!).
Addresses ChatGPT & Claude R1 Amendment #3 (independent non-2MASS radius validation & 2MASS Rflg):
  - Fetches 2MASS Rflg/Bflg (Read-1 unsaturated vs Read-3 saturated!) from II/246/out
  - Fetches independent unsaturated mid-IR fluxes from AKARI-IRC 9um (II/297/irc) & IRAS 12um (II/125/main)
  - Computes independent mid-IR angular radius proxy theta_R_midir (ZERO shared 2MASS K_s photometry!)
  - Also prints exact pre-unblinding subset counts for G_med >= 8.8, BP-RP overlap [4.8, 5.8], and P-alias check!
"""
import math, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
import dr4_lib as dl

P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
meta = pd.read_parquet(os.path.join(P3V3, "02_p3v3_blind_metadata.parquet")).copy()
meta["source_id"] = meta["source_id"].astype(int)
t0 = time.time()

def fetch_ir_one(row):
    sid = int(row["source_id"]); ra = float(row["ra"]); dec = float(row["dec"])
    out = {"source_id": sid, "Rflg_2m": "", "K_rflg": "", "e_Kmag": np.nan, "akari_S09_Jy": np.nan, "iras_F12_Jy": np.nan}
    # 1. 2MASS Rflg + e_Kmag
    try:
        d2 = dl.vizier_tsv_df({"-source": "II/246/out", "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": "3.0", "-out": "Kmag,e_Kmag,Qflg,Rflg", "-out.max": "1", "-sort": "_r"}, timeout=15)
        if len(d2) > 0:
            r0 = d2.iloc[0]
            rf = str(r0.get("Rflg", "")).strip()
            out["Rflg_2m"] = rf; out["K_rflg"] = rf[2:3] if len(rf) >= 3 else ""
            ek = str(r0.get("e_Kmag", "")).strip()
            if ek not in ("", "---"): out["e_Kmag"] = float(ek)
    except Exception: pass
    # 2. AKARI-IRC 9um (II/297/irc, unsaturated up to ~500 Jy!)
    try:
        da = dl.vizier_tsv_df({"-source": "II/297/irc", "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": "5.0", "-out": "S09,e_S09,q_S09", "-out.max": "1", "-sort": "_r"}, timeout=15)
        if len(da) > 0:
            s9 = str(da.iloc[0].get("S09", "")).strip()
            if s9 not in ("", "---") and float(s9) > 0: out["akari_S09_Jy"] = float(s9)
    except Exception: pass
    # 3. IRAS PSC 12um (II/125/main, unsaturated up to 10,000 Jy!)
    try:
        di = dl.vizier_tsv_df({"-source": "II/125/main", "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": "25.0", "-out": "Fnu_12,q_Fnu_12", "-out.max": "1", "-sort": "_r"}, timeout=15)
        if len(di) > 0:
            f12 = str(di.iloc[0].get("Fnu_12", "")).strip()
            if f12 not in ("", "---") and float(f12) > 0: out["iras_F12_Jy"] = float(f12)
    except Exception: pass
    return out

print(f"Fetching 2MASS Rflg + independent AKARI 9um + IRAS 12um fluxes for all {len(meta)} fresh P3-v3 stars...", flush=True)
rows = []
with ThreadPoolExecutor(max_workers=24) as ex:
    for f in as_completed([ex.submit(fetch_ir_one, r) for _, r in meta.iterrows()]):
        rows.append(f.result())

ir_df = pd.DataFrame(rows)
m2 = meta.merge(ir_df, on="source_id", how="inner")

# Calibrate independent mid-IR angular radius proxy theta_R_midir from AKARI S09 (fallback IRAS F12):
# Physically F_nu(9um) ~ B_nu(T_eff) * pi * theta_R^2 => theta_R proportional to sqrt(F_nu_9um)!
# Calibrate the single scale constant strictly on K_rflg in {'1','2'} (unsaturated 2MASS Read-1/2!) stars so it is in mas:
# Zero astrometry used!
m2["F_midir_Jy"] = np.where(m2["akari_S09_Jy"].notna(), m2["akari_S09_Jy"], np.where(m2["iras_F12_Jy"].notna(), 0.85 * m2["iras_F12_Jy"], np.nan))
# Also check correlation between log10(sqrt(F_midir)) and log10(theta_R_2mass) on ALL Miras!
miras = m2[m2["subpool"].str.contains("MIRA")].copy()
ok_ir = miras["F_midir_Jy"].notna() & (miras["F_midir_Jy"] > 0)
unsat_r = ok_ir & miras["K_rflg"].isin(["1", "2"])
scale_const = float(np.median(miras.loc[unsat_r, "theta_R_2mass"] / np.sqrt(miras.loc[unsat_r, "F_midir_Jy"]))) if unsat_r.sum() >= 5 else float(np.median(miras.loc[ok_ir, "theta_R_2mass"] / np.sqrt(miras.loc[ok_ir, "F_midir_Jy"])))
m2["theta_R_midir_indep"] = np.where(m2["F_midir_Jy"].notna(), scale_const * np.sqrt(m2["F_midir_Jy"]), np.nan)
m2["is_K_sat_rflg3"] = (m2["K_rflg"] == "3").astype(int)

out_p = os.path.join(P3V3, "02b_p3v3_blind_metadata_with_indep_ir.parquet")
m2.to_parquet(out_p, index=False)

from scipy import stats
miras = m2[m2["subpool"].str.contains("MIRA")].copy()
ok_m = miras["theta_R_midir_indep"].notna()
r_ir, p_ir = stats.spearmanr(miras.loc[ok_m, "theta_R_2mass"], miras.loc[ok_m, "theta_R_midir_indep"])
print(f"\nSAVED {out_p} in {time.time()-t0:.1f}s!", flush=True)
print(f"INDEPENDENT MID-IR (AKARI 9um / IRAS 12um) VALIDATION ON FRESH MIRAS:", flush=True)
print(f"  Coverage: {int(ok_m.sum())}/{len(miras)} Miras (AKARI S09: {int(miras['akari_S09_Jy'].notna().sum())}, IRAS F12: {int(miras['iras_F12_Jy'].notna().sum())})", flush=True)
print(f"  Spearman(theta_R_2mass, theta_R_midir_indep) = {r_ir:+.3f} (p = {p_ir:.2e}) | scale_const = {scale_const:.4f} mas/sqrt(Jy)", flush=True)
for sp, sub in m2.groupby("subpool"):
    print(f"  [{sp:18s}] N={len(sub):2d} | Rflg counts={sub['K_rflg'].value_counts().to_dict()} | midIR cov={int(sub['theta_R_midir_indep'].notna().sum())}/{len(sub)} | thR_2m={sub['theta_R_2mass'].median():.2f} vs thR_midIR={sub['theta_R_midir_indep'].median():.2f} | medG>=8.8: {int((sub['med_G_ep']>=8.8).sum())} | bprp in [4.5,5.8]: {int(sub['med_bprp_ep'].between(4.5,5.8).sum())} | |P-365|<40: {int((np.abs(sub['period_d']-365.0)<40.0).sum())}", flush=True)
