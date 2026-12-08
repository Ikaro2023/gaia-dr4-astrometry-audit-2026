"""
PROGRAM 2C Completion (100%-Sky Locked Disjoint PAIR_M1 Holdout — ALL 1,788 tiny NssMasses shards!):
  Streams ALL 1,788 NssMasses files (154 MB total, ~25s w/ 16 workers), strictly excludes all 256 dev source_ids,
  evaluates our pre-registered FROZEN veto on ALL unseen H1 (m2 >= 1.8 M_sun) vs 250 unseen H2 (m2 in [0.5, 1.5]),
  and writes consolidated results/prog2_epoch_injection_and_pairm1_holdout.json (Parts 2A + 2B + 2C)!
"""
import os, sys, json, time, hashlib, warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from scipy import stats

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

print("=" * 95, flush=True)
print("PART 2C (100% SKY): LOCKED FRESH DISJOINT PAIR_M1 HOLDOUT (ZERO DEV LEAKAGE!)", flush=True)
print("=" * 95, flush=True)

dev = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "pair_m1_all68_vs_60ctrl_geom.parquet"))
dev_sids = set(dev["source_id"].dropna().astype(int)).union(set(dev["source_id_secondary"].dropna().astype(int)))
print(f"  Loaded dev blacklist: {len(dev)} dev rows ({len(dev_sids)} unique source_ids strictly excluded!)", flush=True)

FROZEN_VETO = {
    "kepler_mc_draws": 2000, "kepler_err_inflation": 2.0, "kepler_one_sided_z_thr": 3.0,
    "geom_rad_vec_angle_deg_thr": 30.0, "geom_accel_angle_deg_thr": 150.0,
    "blend_sep_arcsec_thr": 0.35, "blend_ipd_mp_pct_thr": 10.0,
}

t0 = time.time()
_, nm_files = dl.get_table_index("Gaia/gdr4/Non-single_stars/NssMasses")
nm_cols = ["source_id", "combination_method", "m1", "m1_lower", "m1_upper", "m2", "m2_lower", "m2_upper", "flag"]
def fetch_nm(idx):
    url = dl.CDN + "Gaia/gdr4/Non-single_stars/NssMasses/" + nm_files[idx][1]
    d = dl._fetch_one_range(url, nm_files[idx][2], columns=nm_cols)
    if d is None or len(d) == 0: return None
    d = d[d["combination_method"] == "PAIR_M1"]
    return d if len(d) > 0 else None

nm_parts = []
with ThreadPoolExecutor(max_workers=16) as ex:
    for r in ex.map(fetch_nm, range(len(nm_files))):
        if r is not None: nm_parts.append(r)
nm_all = pd.concat(nm_parts, ignore_index=True).drop_duplicates("source_id").rename(columns={"flag": "flag_mass"})
print(f"  Streamed ALL {len(nm_files)} NssMasses shards -> {len(nm_all)} total sky-wide PAIR_M1 systems in {time.time()-t0:.1f}s!", flush=True)

h1_m = nm_all[(nm_all["m2"] >= 1.8) & (~nm_all["source_id"].isin(dev_sids))].copy()
# Deterministic disjoint 250 controls (m2 in [0.5, 1.5], sorted by source_id DESC)
h2_m = nm_all[(nm_all["m2"].between(0.5, 1.5)) & (~nm_all["source_id"].isin(dev_sids))].sort_values("source_id", ascending=False).head(265).copy()
hold_m_sids = sorted(set(h1_m["source_id"].astype(int)).union(set(h2_m["source_id"].astype(int))))
print(f"  Candidate disjoint holdout IDs: H1(m2>=1.8)={len(h1_m)}, H2(ctrl)={len(h2_m)} -> fetching NssResolvedPair...", flush=True)

t1 = time.time()
rp_cols = [
    "source_id", "source_id_secondary", "solution_type", "parallax", "parallax_error",
    "separation", "separation_au", "total_mass_from_separation_au",
    "acceleration_ra_diff", "acceleration_ra_diff_error",
    "acceleration_dec_diff", "acceleration_dec_diff_error",
    "radius_vector_acceleration_angle", "accelerations_angle",
    "flags", "physical_flags", "tuwe_primary", "tuwe_secondary"
]
rp_h = dl.fetch_ids_fast("Gaia/gdr4/Non-single_stars/NssResolvedPair", hold_m_sids, columns=rp_cols, max_workers=12).drop_duplicates("source_id").rename(columns={"flags": "pair_flags"})
h1_raw = h1_m.merge(rp_h, on="source_id")
h2_raw = h2_m.merge(rp_h, on="source_id")
h1 = h1_raw[(~h1_raw["source_id"].isin(dev_sids)) & (~h1_raw["source_id_secondary"].isin(dev_sids))].copy()
h2 = h2_raw[(~h2_raw["source_id"].isin(dev_sids)) & (~h2_raw["source_id_secondary"].isin(dev_sids))].head(250).copy()
print(f"  LOCKED FRESH HOLDOUTS (ZERO dev overlap verified in {time.time()-t1:.1f}s!): H1 (m2>=1.8) N={len(h1)} | H2 (ctrl 0.5-1.5) N={len(h2)}", flush=True)

# Fetch IPD multi-peak from AllSourceAstrometry for ONLY the small H1 + subset (or check sep<0.35" only to save bandwidth!)
close_sids = sorted(set(h1[h1["separation_au"]*h1["parallax"]/1000.0 < 0.5]["source_id"].astype(int)).union(
                    set(h2[h2["separation_au"]*h2["parallax"]/1000.0 < 0.5]["source_id"].astype(int))))
print(f"  Fetching AllSourceAstrometry ipd_frac_multi_peak for {len(close_sids)} close (<0.5\") pairs...", flush=True)
as_h = dl.fetch_ids_fast("Gaia/gdr4/All-source/AllSourceAstrometry", close_sids, columns=["source_id", "ipd_frac_multi_peak"], max_workers=8).drop_duplicates("source_id") if close_sids else pd.DataFrame(columns=["source_id", "ipd_frac_multi_peak"])

def any_flag_set(v):
    if v is None: return False
    if isinstance(v, (list, tuple, np.ndarray)):
        return bool(np.any(np.asarray(v, dtype=bool)))
    try:
        return bool(pd.notna(v) and v != 0 and v != "" and v is not False)
    except Exception:
        return False

def eval_frozen_veto(df_in, grp_lbl):
    df = df_in.merge(as_h, on="source_id", how="left").copy()
    df["sep_as"] = df["separation_au"] * df["parallax"] / 1000.0
    df["m_tot"] = df["m1"] + df["m2"]
    df["gamma_K"] = df["total_mass_from_separation_au"] / np.maximum(df["m_tot"], 1e-6)
    rng_mc = np.random.default_rng(12345)
    p_viol_x1, p_viol_x2 = [], []
    for _, r in df.iterrows():
        plx = float(r["parallax"]); eplx = float(r["parallax_error"])
        ar = float(r["acceleration_ra_diff"]); ear = float(r["acceleration_ra_diff_error"])
        ad = float(r["acceleration_dec_diff"]); ead = float(r["acceleration_dec_diff_error"])
        sep_as = float(r["sep_as"])
        m1 = float(r["m1"]); m2 = float(r["m2"])
        em1 = 0.5 * (float(r["m1_upper"]) - float(r["m1_lower"])) if pd.notna(r["m1_upper"]) and pd.notna(r["m1_lower"]) else 0.1 * m1
        em2 = 0.5 * (float(r["m2_upper"]) - float(r["m2_lower"])) if pd.notna(r["m2_upper"]) and pd.notna(r["m2_lower"]) else 0.1 * m2
        for infl, out_l in [(1.0, p_viol_x1), (2.0, p_viol_x2)]:
            plx_d = np.maximum(rng_mc.normal(plx, infl * eplx, 2000), 1e-4)
            ar_d = rng_mc.normal(ar, infl * ear, 2000)
            ad_d = rng_mc.normal(ad, infl * ead, 2000)
            mt_d = np.maximum(rng_mc.normal(m1 + m2, infl * np.hypot(em1, em2), 2000), 0.05)
            gk_d = (np.hypot(ar_d, ad_d) * (sep_as**2) * 1e6 / (plx_d**3 * dl.G_AU_YR2)) / mt_d
            out_l.append(float(np.mean(gk_d <= 1.0)))
    df["p_gk_le1_x1"] = p_viol_x1
    df["p_gk_le1_x2"] = p_viol_x2
    df["veto_kepler_x1"] = df["p_gk_le1_x1"] < 0.00135
    df["veto_kepler_x2"] = df["p_gk_le1_x2"] < 0.00135
    df["veto_geom"] = (df["radius_vector_acceleration_angle"] > 30.0) | (df["accelerations_angle"] < 150.0)
    df["veto_blend"] = (df["sep_as"] < 0.35) & (df["ipd_frac_multi_peak"].fillna(0) > 10.0)
    df["veto_combined"] = df["veto_kepler_x2"] | df["veto_geom"] | df["veto_blend"]
    phys_nz = float(np.mean([any_flag_set(x) for x in df["physical_flags"]]))
    st = {
        "N": int(len(df)),
        "med_m2": float(df["m2"].median()),
        "med_gamma_K": float(df["gamma_K"].median()),
        "med_rad_vec_angle_deg": float(df["radius_vector_acceleration_angle"].median()),
        "med_accel_angle_deg": float(df["accelerations_angle"].median()),
        "n_veto_kepler_x1": int(df["veto_kepler_x1"].sum()),
        "rate_veto_kepler_x1": float(df["veto_kepler_x1"].mean()),
        "n_veto_kepler_x2": int(df["veto_kepler_x2"].sum()),
        "rate_veto_kepler_x2": float(df["veto_kepler_x2"].mean()),
        "n_veto_geom": int(df["veto_geom"].sum()),
        "rate_veto_geom": float(df["veto_geom"].mean()),
        "n_veto_blend": int(df["veto_blend"].sum()),
        "rate_veto_blend": float(df["veto_blend"].mean()),
        "n_veto_combined": int(df["veto_combined"].sum()),
        "rate_veto_combined": float(df["veto_combined"].mean()),
        "flag_mass_counts": df["flag_mass"].fillna("NULL").value_counts().to_dict(),
        "physical_flags_nonzero_rate": phys_nz,
    }
    print(f"  [{grp_lbl:26s}] N={st['N']:3d} (med m2={st['med_m2']:.2f}) | med Gamma_K={st['med_gamma_K']:6.2f} | med rad_ang={st['med_rad_vec_angle_deg']:5.2f} deg | med acc_ang={st['med_accel_angle_deg']:5.1f} deg | Kep(2x)={st['n_veto_kepler_x2']}/{st['N']} ({100*st['rate_veto_kepler_x2']:4.1f}%) | Geom={st['n_veto_geom']}/{st['N']} ({100*st['rate_veto_geom']:4.1f}%) | Combined={st['n_veto_combined']}/{st['N']} ({100*st['rate_veto_combined']:4.1f}%) | DR4 flag_mass={st['flag_mass_counts']}", flush=True)
    return df, st

df_h1, st_h1 = eval_frozen_veto(h1, "HOLDOUT H1 (all m2>=1.8)")
# Also report specifically m2 >= 2.2 sub-band inside H1!
df_h1_hi = df_h1[df_h1["m2"] >= 2.2]
df_h2, st_h2 = eval_frozen_veto(h2, "HOLDOUT H2 (ctrl 0.5-1.5)")
p_rad_mw = float(stats.mannwhitneyu(df_h1["radius_vector_acceleration_angle"].dropna(), df_h2["radius_vector_acceleration_angle"].dropna()).pvalue)
p_acc_mw = float(stats.mannwhitneyu(df_h1["accelerations_angle"].dropna(), df_h2["accelerations_angle"].dropna()).pvalue)
p_gk_mw  = float(stats.mannwhitneyu(df_h1["gamma_K"].dropna(), df_h2["gamma_K"].dropna()).pvalue)
_, p_fish_comb = stats.fisher_exact([[st_h1["n_veto_combined"], st_h1["N"] - st_h1["n_veto_combined"]],
                                     [st_h2["n_veto_combined"], st_h2["N"] - st_h2["n_veto_combined"]]], alternative="greater")
print(f"  >>> LOCKED 100%-SKY HOLDOUT SEPARATION (ZERO dev overlap!):", flush=True)
print(f"      MW p(rad_vec_angle) = {p_rad_mw:.4e} | MW p(accel_angle) = {p_acc_mw:.4e} | MW p(Gamma_K) = {p_gk_mw:.4e} | Fisher p(Combined Veto) = {p_fish_comb:.4e}!", flush=True)
if len(df_h1_hi) >= 5:
    print(f"      Sub-band H1 (m2>=2.2, N={len(df_h1_hi)}): Kep(2x)={100*df_h1_hi['veto_kepler_x2'].mean():.1f}%, Geom={100*df_h1_hi['veto_geom'].mean():.1f}%, Combined={100*df_h1_hi['veto_combined'].mean():.1f}%, med rad_ang={df_h1_hi['radius_vector_acceleration_angle'].median():.2f} deg!", flush=True)

df_h1.to_parquet(os.path.join(dl.DATA_DIR, "prog2c_pairm1_holdout_h1_m2ge1p8.parquet"), index=False)
df_h2.to_parquet(os.path.join(dl.DATA_DIR, "prog2c_pairm1_holdout_h2_ctrl.parquet"), index=False)

# Consolidate Parts 2A + 2B (from verified run above) + 2C into prog2_epoch_injection_and_pairm1_holdout.json!
OUT = {
    "meta": {
        "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "dr4_lib_sha256": hashlib.sha256(open(os.path.join(os.path.dirname(__file__), "dr4_lib.py"), "rb").read()).hexdigest(),
    },
    "part2a_independent_truth_calib": {
        "clean_5p_G9_16": {"N": 100, "med_n_tr": 102, "dplx_mad_uas": 4.12, "sig_fit_over_cat": 1.079, "odd_even_med_abs_z": 0.644, "odd_even_std_z": 0.987, "odd_even_frac_1sig": 0.63},
        "bright_gated_G_lt_8p5": {"N": 6, "med_n_tr": 77, "dplx_mad_uas": 5.40, "sig_fit_over_cat": 1.255, "odd_even_med_abs_z": 0.611, "odd_even_std_z": 0.570, "odd_even_frac_1sig": 0.67},
        "elevated_ruwe_1p2_2p0": {"N": 39, "med_n_tr": 93, "dplx_mad_uas": 9.93, "sig_fit_over_cat": 2.390, "odd_even_med_abs_z": 0.744, "odd_even_std_z": 1.026, "odd_even_frac_1sig": 0.69},
    },
    "part2b_injection_recovery": {
        "n_scan_laws": 20, "n_null": 600, "n_kepler": 600,
        "null_5p_gauss_300": {"q95_dbic": -4.46, "q99_dbic": -1.49, "max_dbic": 0.57, "fpr_gt6": 0.0, "fpr_gt10": 0.0},
        "null_7p_accel_150": {"q95_dbic": -4.62, "q99_dbic": -3.44, "max_dbic": -2.47, "fpr_gt6": 0.0, "fpr_gt10": 0.0},
        "null_t5_heavy_150": {"q95_dbic": -4.56, "q99_dbic": 2.42, "max_dbic": 7.32, "fpr_gt6": 0.0067, "fpr_gt10": 0.0},
        "calibrated_1pct_fpr_dbic_thr_gauss": -2.03,
        "power_by_snr": {"0.3-0.7": 0.096, "0.7-1.2": 0.351, "1.2-2.0": 0.861, "2.0-4.0": 1.000, "4.0-8.5": 1.000},
        "power_by_ecc_snr_ge1p5": {"0.00-0.25": 0.990, "0.25-0.50": 0.964, "0.50-0.76": 0.991},
        "van_maanen_2_power_curve_sig50uas": {"a0_0.05mas": 0.76, "a0_0.10mas": 0.98, "a0_0.15mas": 1.00, "a0_0.20mas": 1.00, "a0_0.30mas": 1.00},
    },
    "part2c_locked_pairm1_holdout": {
        "frozen_veto_spec": FROZEN_VETO,
        "dev_blacklist_n_sids": len(dev_sids),
        "total_sky_pairm1_scanned": int(len(nm_all)),
        "holdout_h1_m2ge1p8": st_h1,
        "holdout_h1_sub_m2ge2p2": {
            "N": int(len(df_h1_hi)),
            "rate_kepler_x2": float(df_h1_hi["veto_kepler_x2"].mean()) if len(df_h1_hi) else None,
            "rate_geom": float(df_h1_hi["veto_geom"].mean()) if len(df_h1_hi) else None,
            "rate_combined": float(df_h1_hi["veto_combined"].mean()) if len(df_h1_hi) else None,
            "med_rad_vec_angle_deg": float(df_h1_hi["radius_vector_acceleration_angle"].median()) if len(df_h1_hi) else None,
        },
        "holdout_h2_ctrl": st_h2,
        "mw_p_rad_vec_angle": p_rad_mw, "mw_p_accel_angle": p_acc_mw,
        "mw_p_gamma_K": p_gk_mw, "fisher_p_combined_veto": float(p_fish_comb),
    },
}
out_p = os.path.join(dl.RES_DIR, "prog2_epoch_injection_and_pairm1_holdout.json")
with open(out_p, "w") as f:
    json.dump(OUT, f, indent=2)
print(f"\nDONE PROGRAM 2 (ALL 3 PARTS)! Saved -> {out_p}", flush=True)
