import os, sys, json
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

df = pd.read_parquet(os.path.join(dl.DATA_DIR, "p3_gate2c_external_truth_pairm1_holdout.parquet"))
print(f"Total unseen PAIR_M1: N={len(df)} | overall Dyn_OR={df['veto_dyn_or'].sum()}/{len(df)} ({100*df['veto_dyn_or'].mean():.1f}%)", flush=True)

groups = [
    ("MSC (Nc>=3)", df["ext_msc_triple"]),
    ("SB9", df["ext_sb9"]),
    ("NssMultipleOrbits", df["in_nss_mult_orb"]),
    ("NssTwoBodyOrbit (SB/Orb)", df["in_nss_tbo_sb"]),
    ("dRV > 15 km/s", df["rvs_drv_jump"]),
    ("RVS_SB (blended at <1\"?)", df["rvs_inner_sb_any"]),
    ("ALL NON-(MSC|SB9|NSS)", ~(df["ext_msc_triple"] | df["ext_sb9"] | df["in_nss_mult_orb"] | df["in_nss_tbo_sb"])),
    ("sep_as > 1.5\" (unblended RVS)", df["sep_as"] > 1.5),
    ("sep_as 0.5-1.5\"", df["sep_as"].between(0.5, 1.5)),
    ("sep_as < 0.5\" (blended RVS)", df["sep_as"] < 0.5),
    ("m2 >= 1.8 (endogenous H1)", df["m2"] >= 1.8),
    ("m2 in [0.5, 1.5] (endog H2)", df["m2"].between(0.5, 1.5)),
]
forensics = {}
for nm, m in groups:
    sub = df[m]
    k_or = int(sub["veto_dyn_or"].sum())
    k_k = int(sub["veto_kepler_2x"].sum())
    k_g = int(sub["veto_geom"].sum())
    n = len(sub)
    print(f"  {nm:30s}: N={n:3d} | Dyn_OR={k_or:3d} ({100*k_or/max(n,1):5.1f}%) | Kep2x={k_k:3d} ({100*k_k/max(n,1):5.1f}%) | Geom={k_g:3d} ({100*k_g/max(n,1):5.1f}%) | med sep={sub['sep_as'].median():.2f}\" | med plx={sub['parallax'].median():.2f} | med m2={sub['m2'].median():.2f}", flush=True)
    forensics[nm] = {"N": n, "dyn_or_k": k_or, "dyn_or_rate": float(k_or/max(n,1)), "med_sep_as": float(sub["sep_as"].median()) if n else np.nan, "med_plx": float(sub["parallax"].median()) if n else np.nan}

# Check UNBLENDED pairs (sep_as > 1.5"): RVS_SB vs RVS_clean!
unb = df[df["sep_as"] > 1.5]
pos_u = unb[unb["ext_msc_triple"] | unb["ext_sb9"] | unb["rvs_inner_sb_any"] | unb["rvs_drv_jump"] | unb["in_nss_mult_orb"] | unb["in_nss_tbo_sb"]]
neg_u = unb[unb["label_ext_clean_any_rv"]]
print(f"\nUNBLENDED SUBSET (sep_as > 1.5\", N={len(unb)}): Pos={len(pos_u)} (Dyn_OR={pos_u['veto_dyn_or'].sum()}/{len(pos_u)} = {100*pos_u['veto_dyn_or'].mean():.1f}%) vs Neg={len(neg_u)} (Dyn_OR={neg_u['veto_dyn_or'].sum()}/{len(neg_u)} = {100*neg_u['veto_dyn_or'].mean():.1f}%)", flush=True)

# Check why Dyn_OR triggers across ALL 710 pairs: compare Dyn_OR==True vs Dyn_OR==False!
tr = df[df["veto_dyn_or"]]; fl = df[~df["veto_dyn_or"]]
print(f"\nWHAT DRIVES Dyn_OR ACROSS 710 UNSEEN PAIR_M1?", flush=True)
for col in ["parallax", "sep_as", "separation_au", "m1", "m2", "gamma_K", "radius_vector_acceleration_angle", "accel_snr", "ruwe_1", "ruwe_2"]:
    if col in df.columns:
        print(f"  {col:34s}: Dyn_OR=True med={tr[col].median():8.3f} vs False med={fl[col].median():8.3f} (MW p={stats.mannwhitneyu(tr[col].dropna(), fl[col].dropna()).pvalue:.2e})", flush=True)

# Append forensics to p3_gate2c_external_truth_pairm1_holdout.json
jpath = os.path.join(dl.RES_DIR, "p3_gate2c_external_truth_pairm1_holdout.json")
jdat = json.load(open(jpath))
jdat["forensic_breakdown_710"] = forensics
with open(jpath, "w") as f:
    json.dump(jdat, f, indent=2)
