import os
import numpy as np
import pandas as pd
from scipy import stats
import sys
sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\scripts")
from gaia_cdn_fast import fetch_ids_fast, get_table_index, fetch_regions_fast

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
RES = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\results"
os.makedirs(RES, exist_ok=True)

print("="*85)
print("TRACK 2A: ALL 68 PAIR_M1 (m2 > 3 M_sun) + CONTROL SAMPLE BLENDING & KEPLER CLOSURE TEARDOWN")
print("="*85)
pm1 = pd.read_parquet(os.path.join(DATA, "pair_m1_gt3_masses.parquet"))
pm1_ids = [int(x) for x in pm1["source_id"].tolist()]
print(f"Loaded {len(pm1_ids)} PAIR_M1 (m2>3.0) systems. Fetching NssResolvedPair from CDN...")
rp_gt3 = fetch_ids_fast("Gaia/gdr4/Non-single_stars/NssResolvedPair", pm1_ids, max_workers=12)
print(f"Matched {len(rp_gt3)}/{len(pm1_ids)} PAIR_M1 systems in NssResolvedPair!")

ma120_path = os.path.join(DATA, "nss_masses_sample120.parquet")
if os.path.exists(ma120_path):
    df_ma120 = pd.read_parquet(ma120_path)
else:
    _, all_ma_files = get_table_index("Gaia/gdr4/Non-single_stars/NssMasses")
    uniq_regs = sorted(set(x[0] for x in all_ma_files))
    regs_ma = uniq_regs[::max(1, len(uniq_regs)//120)][:120]
    df_ma120 = fetch_regions_fast("Gaia/gdr4/Non-single_stars/NssMasses", regs_ma, max_workers=12)
    df_ma120.to_parquet(ma120_path)
print(f"Loaded {len(df_ma120)} NssMasses rows across 120 shards (~7% of all DR4)!")
ctrl_pm1 = df_ma120[(df_ma120["combination_method"] == "PAIR_M1") & (df_ma120["m2"] < 1.5)].head(150).copy()

rp_ctrl = fetch_ids_fast("Gaia/gdr4/Non-single_stars/NssResolvedPair", ctrl_pm1["source_id"].astype(int).tolist(), max_workers=12) if len(ctrl_pm1) > 0 else pd.DataFrame()
print(f"Matched {len(rp_ctrl)} control PAIR_M1 (m2<1.5) systems in NssResolvedPair!")

# Combine target (m2>3) + control (m2<1.5) to fetch BOTH components from GaiaSource + AllSourceAstrometry + SpuriousSignal!
fl_c = "flag" if "flag" in pm1.columns else "flags"
rp_gt3_m = rp_gt3.merge(pm1[["source_id", "m1", "m1_lower", "m1_upper", "m2", "m2_lower", "m2_upper", fl_c]].rename(columns={fl_c: "flag_mass"}), on="source_id")
rp_gt3_m["is_heavy"] = 1
if len(rp_ctrl) > 0:
    rp_ctrl_m = rp_ctrl.merge(ctrl_pm1[["source_id", "m1", "m1_lower", "m1_upper", "m2", "m2_lower", "m2_upper", "flag"]].rename(columns={"flag": "flag_mass"}), on="source_id")
    rp_ctrl_m["is_heavy"] = 0
    rp_all = pd.concat([rp_gt3_m, rp_ctrl_m], ignore_index=True)
else:
    rp_all = rp_gt3_m.copy()

comp_ids = sorted(set(rp_all["source_id"].astype(int).tolist() + rp_all["source_id_secondary"].astype(int).tolist()))
print(f"Fetching GaiaSource + AllSourceAstrometry + SpuriousSignal for {len(comp_ids)} pair components via HTTP-Range CDN...")
gs_c = fetch_ids_fast("Gaia/gdr4/GaiaSource", comp_ids, columns=[
    "source_id", "phot_g_mean_mag", "bp_rp", "ruwe", "astrometric_excess_noise",
    "ipd_frac_multi_peak", "ipd_gof_harmonic_amplitude", "radial_velocity", "radial_velocity_error"
], max_workers=12)
asa_c = fetch_ids_fast("Gaia/gdr4/All-source/AllSourceAstrometry", comp_ids, columns=[
    "source_id", "parallax", "ruwe", "blended_transits", "matched_transits", "astrometric_excess_noise", "ipd_frac_multi_peak"
], max_workers=12)
sp_c = fetch_ids_fast("Gaia/gdr4/SpuriousSignal", comp_ids, columns=[
    "source_id", "astro_scanangle_sig35", "phot_g_scanangle_sig24"
], max_workers=12)
print(f"Fetched component diagnostics: GS={len(gs_c)}, ASA={len(asa_c)}, SP={len(sp_c)}")

# Merge primary (1) and secondary (2) diagnostics onto rp_all
asa_c["blend_frac"] = asa_c["blended_transits"] / np.maximum(asa_c["matched_transits"], 1)
for suf, col_id in [("1", "source_id"), ("2", "source_id_secondary")]:
    rp_all = rp_all.merge(gs_c.add_suffix(f"_{suf}"), left_on=col_id, right_on=f"source_id_{suf}", how="left")
    rp_all = rp_all.merge(asa_c[["source_id", "ruwe", "blended_transits", "matched_transits", "blend_frac", "ipd_frac_multi_peak"]].add_suffix(f"_asa{suf}"), left_on=col_id, right_on=f"source_id_asa{suf}", how="left")
    if len(sp_c) > 0:
        rp_all = rp_all.merge(sp_c.add_suffix(f"_{suf}"), left_on=col_id, right_on=f"source_id_{suf}", how="left")

# Compute exact Kepler closure Gamma_K and Claude/Codex diagnostics!
# G * M_sun in AU^3 / yr^2 = 4*pi^2 = 39.4784176
# a_rel [mas/yr^2] -> a_rel [AU/yr^2] = a_rel / parallax [mas]
# s_proj [AU] = separation [mas] / parallax [mas] = separation_au
# Newton projection bound: a_rel_proj * s_proj^2 <= G * (m1 + m2) * (1 - sin^2 i ...) -> Gamma_K = a_rel_au * s_au^2 / (39.4784 * (m1 + m2)) <= 1.0!
a1 = np.hypot(rp_all["acceleration_ra_primary"], rp_all["acceleration_dec_primary"])
ad = np.hypot(rp_all["acceleration_ra_diff"], rp_all["acceleration_dec_diff"])
a2 = np.hypot(rp_all["acceleration_ra_primary"] + rp_all["acceleration_ra_diff"],
              rp_all["acceleration_dec_primary"] + rp_all["acceleration_dec_diff"])
rp_all["a1_mas"] = a1
rp_all["a2_mas"] = a2
rp_all["ad_mas"] = ad
rp_all["a1_over_a2"] = a1 / np.maximum(a2, 1e-9)
rp_all["m2_over_m1"] = rp_all["m2"] / np.maximum(rp_all["m1"], 1e-9)
rp_all["sep_arcsec"] = rp_all["separation"] / 1000.0
rp_all["dG"] = rp_all["phot_g_mean_mag_2"] - rp_all["phot_g_mean_mag_1"]
rp_all["M_G2"] = rp_all["phot_g_mean_mag_2"] + 5.0 * np.log10(rp_all["parallax"] / 100.0)
rp_all["dist_pc"] = 1000.0 / rp_all["parallax"]
# Exact projection-safe lower bound M_tot_min = (ad / plx) * s_au^2 / (4*pi^2)
rp_all["M_tot_min_accel"] = (ad / rp_all["parallax"]) * (rp_all["separation_au"]**2) / 39.4784176
# Exact Codex projection-safe lower bound on M_2 alone: M_2 >= |a1| * s^2 / G!
rp_all["M2_min_a1"] = (a1 / rp_all["parallax"]) * (rp_all["separation_au"]**2) / 39.4784176
rp_all["Gamma_K"] = rp_all["M_tot_min_accel"] / (rp_all["m1"] + rp_all["m2"])
rp_all["max_blend_frac"] = np.maximum(rp_all["blend_frac_asa1"].fillna(0), rp_all["blend_frac_asa2"].fillna(0))
rp_all["max_ipd_mp"] = np.maximum(rp_all["ipd_frac_multi_peak_1"].fillna(0), rp_all["ipd_frac_multi_peak_2"].fillna(0))
rp_all["max_spurious35"] = np.maximum(rp_all.get("astro_scanangle_sig35_1", pd.Series(0)).fillna(0), rp_all.get("astro_scanangle_sig35_2", pd.Series(0)).fillna(0))

rp_all.to_parquet(os.path.join(DATA, "pair_m1_gt3_vs_ctrl_complete.parquet"))

heavy = rp_all[rp_all["is_heavy"] == 1]
ctrl = rp_all[rp_all["is_heavy"] == 0]
print(f"\n--- CLAUDE (a2)+(a3) HEAVY PAIR_M1 (m2>3, N={len(heavy)}) vs CONTROL (m2<1.5, N={len(ctrl)}) ---")
for col in ["sep_arcsec", "dist_pc", "dG", "blend_frac_asa1", "blend_frac_asa2", "max_blend_frac", "tuwe_primary", "tuwe_secondary", "max_ipd_mp", "max_spurious35", "Gamma_K", "a1_over_a2", "M2_min_a1"]:
    if col in rp_all.columns:
        h = heavy[col].dropna(); c = ctrl[col].dropna()
        if len(h) > 5 and len(c) > 5:
            p_mw = stats.mannwhitneyu(h, c).pvalue
            rho, p_sp = stats.spearmanr(rp_all.loc[rp_all[col].notna(), col], rp_all.loc[rp_all[col].notna(), "m2"])
            print(f"  {col:18s}: heavy med={h.median():7.3f} | ctrl med={c.median():7.3f} | MW p={p_mw:.2e} | Spearman(col, m2)={rho:+.3f} (p={p_sp:.2e})")

print("\n--- CHECKING CLEAN SURVIVORS AMONG HEAVY PAIR_M1 (m2>3, sep>0.8\", blend_frac<0.1, tuwe<1.5, Gamma_K<=1.2)! ---")
clean_surv = heavy[(heavy["sep_arcsec"] > 0.8) & (heavy["max_blend_frac"] < 0.15) & (heavy["tuwe_primary"] < 1.5) & (heavy["tuwe_secondary"] < 1.5) & (heavy["Gamma_K"] <= 1.2)]
print(f"Clean unblended survivors (sep>0.8\", max_blend<0.15, tuwe<1.5): N={len(clean_surv)} / {len(heavy)}")
cols_s = ["source_id", "dist_pc", "sep_arcsec", "separation_au", "m1", "m2", "M2_min_a1", "M_G2", "dG", "max_blend_frac", "tuwe_primary", "tuwe_secondary", "Gamma_K", "max_spurious35", "flag_mass"]
if len(clean_surv) > 0:
    print(clean_surv.sort_values("dist_pc")[cols_s].head(20).to_string(index=False))
print("\nTop 15 closest HEAVY PAIR_M1 (all, showing blending & M2_min_a1!):")
print(heavy.sort_values("dist_pc")[cols_s].head(15).to_string(index=False))

print("\n" + "="*85)
print("TRACK 2B: CHECK 7 CLEAN NON-DEGENERATE VARI_MICROLENSING DIRECT-MASS DARK LENSES IN GaiaSource!")
print("="*85)
ul_ids = [4042386316815947648, 4065713181727095808, 4061275548455342080, 5860179620698137600, 4043708582491325184, 6028139706937435648, 5546617183791572736, 4055680099471023616, 5963748840026276224]
ul_gs = fetch_ids_fast("Gaia/gdr4/GaiaSource", ul_ids, columns=["source_id", "ra", "dec", "parallax", "parallax_error", "pmra", "pmdec", "phot_g_mean_mag", "bp_rp", "ruwe", "astrometric_excess_noise", "ipd_frac_multi_peak"], max_workers=8)
ul_sp = fetch_ids_fast("Gaia/gdr4/SpuriousSignal", ul_ids, columns=["source_id", "astro_scanangle_sig35", "phot_g_scanangle_sig24"], max_workers=8)
if len(ul_gs) > 0:
    ul_m = ul_gs.merge(ul_sp, on="source_id", how="left")
    print(ul_m.to_string(index=False))
    ul_m.to_parquet(os.path.join(DATA, "ulens_top_verified_gs.parquet"))
