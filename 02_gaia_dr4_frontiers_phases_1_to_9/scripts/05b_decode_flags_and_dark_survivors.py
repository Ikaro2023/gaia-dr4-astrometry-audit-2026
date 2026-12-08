import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# 1. Fetch EXACT official Gaia DR4 datamodel descriptions for nss_masses.flag, nss_resolved_pair.physical_flags, bh_two_body_orbit.confidence_level!
q_doc = """
SELECT table_name, column_name, description
FROM tap_schema.columns
WHERE (table_name = 'gaiadr4.nss_masses' AND column_name IN ('flag', 'combination_method', 'fluxratio', 'exoplanet_candidate_hrd_proba'))
   OR (table_name = 'gaiadr4.nss_resolved_pair' AND column_name IN ('physical_flags', 'total_mass_from_separation_au'))
   OR (table_name = 'gaiadr4.bh_two_body_orbit' AND column_name IN ('confidence_level', 'refute_reason', 'special_solution_flag'))
"""
docs = dl.tap_df(q_doc, timeout=30)
print("=== OFFICIAL GAIA DR4 DATAMODEL DESCRIPTIONS ===")
for _, r in docs.iterrows():
    print(f"\n[{r['table_name']}.{r['column_name']}]:\n  {r['description']}")

# 2. Analyze ALL 1,026 orbital dark-companion candidates saved in step5a_nss_dark_candidates_raw.parquet!
dc = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5a_nss_dark_candidates_raw.parquet"))
bh = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5a_bh_two_body_orbit.parquet"))
bh_sids = set(bh["source_id"].astype(int))

print(f"\n=== ALL 1,026 ORBITAL DARK-COMPANION CANDIDATES (m2 > 1.8, m1 < 2.2) ===")
print("flag counts:", dc["flag"].value_counts(dropna=False).to_dict())
print("combination_method counts:", dc["combination_method"].value_counts(dropna=False).to_dict())

dc["dist_pc"] = 1000.0 / dc["parallax"]
dc["m2_err_lo"] = np.maximum(0.05, dc["m2"] - dc["m2_lower"])
dc["m1_err_hi"] = np.maximum(0.05, dc["m1_upper"] - dc["m1"])
f_hi = np.where(dc["fluxratio_upper"].notna() & (dc["fluxratio_upper"] > 0), np.clip(dc["fluxratio_upper"], 1e-4, 1.0), 1.0)
dc["m_lum_max_1star"] = dc["m1"] * (f_hi ** (1.0 / 3.5))
dc["m_lum_max_triple"] = 2.0 * dc["m_lum_max_1star"]
dc["X_dark_1star"] = (dc["m2"] - dc["m_lum_max_1star"]) / np.hypot(dc["m2_err_lo"], dc["m1_err_hi"])
dc["X_dark_triple"] = (dc["m2"] - dc["m_lum_max_triple"]) / np.hypot(dc["m2_err_lo"], 2.0 * dc["m1_err_hi"])
dc["in_bh_table"] = dc["source_id"].isin(bh_sids)

# Check how many bh_two_body_orbit confidence_level==1 (confirmed/gold) & ==2 (candidate) are in dc!
bh_conf = bh.set_index("source_id")["confidence_level"].to_dict()
dc["bh_conf"] = dc["source_id"].map(bh_conf)
print("\nOverlap with bh_two_body_orbit by confidence_level:", dc["bh_conf"].value_counts(dropna=False).to_dict())

# Filter genuinely strong dark companions: significance > 10, gof < 5, m2_lower > 1.4, X_dark_triple > 3.0!
strong = dc[(dc["significance"] > 10) & (dc["gof"] < 5) & (dc["m2_lower"] > 1.4) & (dc["X_dark_triple"] > 3.0)].drop_duplicates("source_id").sort_values("X_dark_triple", ascending=False)
print(f"\nSTRONG DARK REMNANT SURVIVORS (sig>10, gof<5, m2_lo>1.4, X_triple>3): N = {len(strong)}")
print(f"  In bh_two_body_orbit:     {strong['in_bh_table'].sum()}")
print(f"  NOT in bh_two_body_orbit: {(~strong['in_bh_table']).sum()}")
print("\nTOP 25 NEW DARK REMNANT / MASS-GAP CANDIDATES NOT IN bh_two_body_orbit:")
new_d = strong[~strong["in_bh_table"]].copy()
print(new_d.head(25)[["source_id", "combination_method", "flag", "dist_pc", "phot_g_mean_mag", "bp_rp", "period", "eccentricity", "m1", "m2", "m2_lower", "fluxratio", "fluxratio_upper", "significance", "gof", "X_dark_triple"]].to_string())
new_d.to_parquet(os.path.join(dl.DATA_DIR, "step5a_new_dark_survivors_corrected.parquet"), index=False)

# Also check Lower Mass Gap (2.5 - 5.0 M_sun) among ALL strong survivors!
lmg = strong[(strong["m2"] >= 2.5) & (strong["m2"] <= 5.0)]
print(f"\nLOWER MASS GAP (2.5 - 5.0 M_sun) STRONG SURVIVORS: total={len(lmg)}, in_bh={lmg['in_bh_table'].sum()}, NEW={int((~lmg['in_bh_table']).sum())}")
if (~lmg["in_bh_table"]).sum() > 0:
    print(lmg[~lmg["in_bh_table"]].head(20)[["source_id", "combination_method", "flag", "dist_pc", "phot_g_mean_mag", "period", "eccentricity", "m1", "m2", "m2_lower", "significance", "gof", "X_dark_triple"]].to_string())
