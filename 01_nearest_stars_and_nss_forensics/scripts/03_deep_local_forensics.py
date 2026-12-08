import os, json
import numpy as np
import pandas as pd
from scipy import stats

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
RES = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\results"
os.makedirs(RES, exist_ok=True)

nsd = pd.read_parquet(os.path.join(DATA, "NearestStarsDynamics.parquet"))
print("="*85)
print("1. KERVELLA NSD: MODEL TYPES, WHITE DWARFS & GRAVITATIONAL REDSHIFT (CLAUDE H1)")
print("="*85)
print(f"NSD shape: {nsd.shape}, model_type: {nsd['model_type'].value_counts(dropna=False).to_dict()}")
lin = nsd[nsd["model_type"] == "lin"].copy()
acc = nsd[nsd["model_type"] == "acc"].copy()
jrk = nsd[nsd["model_type"] == "jrk"].copy()
print("multiplicity:", acc["multiplicity"].value_counts(dropna=False).to_dict())
print("objtype:", acc["objtype"].value_counts(dropna=False).head(12).to_dict())
print("rv_spect_type:", acc["rv_spect_type"].value_counts(dropna=False).to_dict())
print("rv_ref top 10:", acc["rv_ref"].value_counts(dropna=False).head(10).to_dict())

# White Dwarfs in NSD: inspect rv_spect, rv_astrom, grav_shift, conv_shift, mass, radius, accel_tan, persp_accel_tan!
wd_mask = acc["objtype"].astype(str).str.contains("WD|White", case=False, na=False) | acc["sptype"].astype(str).str.match(r"^D[ABCOQZ]", na=False)
wds = acc[wd_mask].copy()
print(f"\nALL WHITE DWARFS in NSD (N={len(wds)}):")
wd_cols = ["source_id", "common_name", "sptype", "multiplicity", "parallax", "pm", "rv_spect", "rv_spect_tot_error", "rv_ref", "rv_astrom", "rv_astrom_error", "grav_shift", "conv_shift", "mass", "radius", "accel_tan", "accel_tan_snr", "persp_accel_tan", "hg_pma_snr"]
print(wds[[c for c in wd_cols if c in wds.columns]].sort_values("accel_tan_snr", ascending=False).to_string(index=False))

# Check lin model rv_astrom for WDs too! (since lin model has tighter/different rv_astrom? Let's compare!)
wds_lin = lin[lin["source_id"].isin(wds["source_id"])].copy()
print("\nWDs in LIN model (rv_astrom, chi2, gof, grav_shift):")
print(wds_lin[["common_name", "sptype", "rv_spect", "rv_astrom", "rv_astrom_error", "grav_shift", "mass", "radius", "chi2", "gof"]].sort_values("rv_astrom_error").to_string(index=False))

# Check ALL stars with rv_astrom_error < 10 km/s & rv_spect present: compare rv_astrom vs rv_spect!
both_rv = lin[lin["rv_spect"].notna() & lin["rv_astrom"].notna() & (lin["rv_astrom_error"] > 0)].copy()
both_rv["rv_diff"] = both_rv["rv_spect"] - both_rv["rv_astrom"]
both_rv["rv_diff_err"] = np.hypot(both_rv["rv_spect_tot_error"].fillna(0), both_rv["rv_astrom_error"])
both_rv["rv_diff_z"] = both_rv["rv_diff"] / both_rv["rv_diff_err"]
print(f"\nStars with BOTH rv_spect and rv_astrom in LIN model: N={len(both_rv)}")
print(f"  Mean (rv_spect - rv_astrom): {both_rv['rv_diff'].mean():+.3f}, median: {both_rv['rv_diff'].median():+.3f} km/s")
print("  Top 12 largest |z| discrepancies between rv_spect and rv_astrom:")
print(both_rv.reindex(both_rv["rv_diff_z"].abs().sort_values(ascending=False).index)[["common_name", "sptype", "multiplicity", "rv_spect", "rv_astrom", "rv_astrom_error", "grav_shift", "rv_diff", "rv_diff_z", "rv_ref", "hg_pma_snr"]].head(12).to_string(index=False))

print("\n" + "="*85)
print("2. DACE 5-SIGMA POSITIVE ACCEL_SPECT ROOT-CAUSE TEST (CLAUDE c1/c2/c3 + HEMISPHERE)")
print("="*85)
valid_as = acc[acc["accel_spect"].notna() & acc["accel_spect_error"].notna() & (acc["accel_spect_error"] > 0)].copy()
valid_as["as_snr"] = valid_as["accel_spect"] / valid_as["accel_spect_error"]
# Single vs multiple
single_as = valid_as[valid_as["multiplicity"].astype(str).str.lower().isin(["single", "s", "1"])].copy()
if len(single_as) == 0:
    # check exact values
    single_as = valid_as[valid_as["multiplicity"] == valid_as["multiplicity"].value_counts().index[0]].copy()
print(f"ALL accel_spect: N={len(valid_as)}, pos={(valid_as['accel_spect']>0).sum()} ({100*(valid_as['accel_spect']>0).mean():.1f}%), binom_p={stats.binomtest((valid_as['accel_spect']>0).sum(), len(valid_as)).pvalue:.3e}")
print(f"SINGLE accel_spect (mult='{single_as['multiplicity'].iloc[0]}'): N={len(single_as)}, pos={(single_as['accel_spect']>0).sum()} ({100*(single_as['accel_spect']>0).mean():.1f}%), binom_p={stats.binomtest((single_as['accel_spect']>0).sum(), len(single_as)).pvalue:.3e}")

print("\n--- Breakdown by rv_ref (ALL & SINGLE) ---")
for lbl, df_sub in [("ALL", valid_as), ("SINGLE", single_as)]:
    print(f"  [{lbl}]")
    for ref, grp in df_sub.groupby("rv_ref", dropna=False):
        if len(grp) >= 3:
            npos = int((grp["accel_spect"] > 0).sum())
            p = stats.binomtest(npos, len(grp)).pvalue
            print(f"    rv_ref={str(ref):25s}: N={len(grp):3d} | pos={npos:3d} ({100*npos/len(grp):5.1f}%, p={p:.3e}) | med={grp['accel_spect'].median():+.3f} m/s/yr")

print("\n--- Breakdown by Declination Hemisphere (HARPS dec<=+15 vs North dec>+15) ---")
for lbl, df_sub in [("ALL", valid_as), ("SINGLE", single_as)]:
    print(f"  [{lbl}]")
    for hlbl, hsub in [("South (dec<=+15)", df_sub[df_sub["dec"]<=15]), ("North (dec>+15)", df_sub[df_sub["dec"]>15]), ("Deep South (dec<0)", df_sub[df_sub["dec"]<0]), ("High North (dec>+25)", df_sub[df_sub["dec"]>25])]:
        npos = int((hsub["accel_spect"] > 0).sum())
        p = stats.binomtest(npos, len(hsub)).pvalue if len(hsub)>0 else np.nan
        hi5p = int((hsub["as_snr"] > 5).sum())
        hi5n = int((hsub["as_snr"] < -5).sum())
        print(f"    {hlbl:20s}: N={len(hsub):3d} | pos={npos:3d} ({100*npos/max(len(hsub),1):5.1f}%, p={p:.3e}) | med={hsub['accel_spect'].median():+.3f} | >5sig: +{hi5p}/-{hi5n}")

print("\n--- Claude c1 Test: Inverse-Variance Weighted Regression accel_spect ~ beta * persp_accel_rv + alpha ---")
# Units check! What are units of accel_spect vs persp_accel_rv?
print("Sample values of accel_spect vs persp_accel_rv (top 10 highest persp_accel_rv):")
print(single_as.sort_values("persp_accel_rv", ascending=False)[["common_name", "dec", "g_mag", "n_rv_spec", "rv_ref", "accel_spect", "accel_spect_error", "as_snr", "persp_accel_rv", "accel_tan_snr"]].head(12).to_string(index=False))

# Check quiet subset (|accel_spect| < 5 m/s/yr and accel_tan_snr < 2) AND full single subset
for qlbl, qdf in [("SINGLE ALL", single_as), ("SINGLE |as|<5 & atan_snr<2", single_as[(single_as["accel_spect"].abs()<5) & (single_as["accel_tan_snr"]<2)]), ("SINGLE |as|<2 & atan_snr<2", single_as[(single_as["accel_spect"].abs()<2) & (single_as["accel_tan_snr"]<2)])]:
    m = qdf["persp_accel_rv"].notna() & qdf["accel_spect"].notna() & (qdf["accel_spect_error"] > 0)
    x = qdf.loc[m, "persp_accel_rv"].values
    y = qdf.loc[m, "accel_spect"].values
    s = qdf.loc[m, "accel_spect_error"].values
    w = 1.0 / (s**2)
    # WLS with intercept
    X = np.column_stack([np.ones_like(x), x])
    cov = np.linalg.inv(X.T @ (w[:, None] * X))
    beta = cov @ (X.T @ (w * y))
    se = np.sqrt(np.diag(cov))
    # Also OLS and Huber/Theil-Sen robust slope!
    ts = stats.theilslopes(y, x)
    # Also weighted regression through origin
    b0 = np.sum(w * x * y) / np.sum(w * x * x)
    se0 = np.sqrt(1.0 / np.sum(w * x * x))
    # Test if persp_accel_rv is in m/s/yr (check Barnard's star!)
    print(f"  [{qlbl:28s}] N={len(x):3d}: WLS alpha={beta[0]:+.4f}±{se[0]:.4f}, beta={beta[1]:+.4f}±{se[1]:.4f} | no-int beta={b0:+.4f}±{se0:.4f} | Theil-Sen slope={ts.slope:+.4f} [{ts.low_slope:+.4f}, {ts.high_slope:+.4f}]")

print("\n--- Top 15 SINGLE stars by |accel_spect SNR| (checking Claude c3 geometric impossibility!) ---")
single_as["expected_atan_if_iso"] = single_as["accel_spect"].abs() / 1000.0 * single_as["parallax"] / 4.74047 # mas/yr^2
print(single_as.reindex(single_as["as_snr"].abs().sort_values(ascending=False).index)[["source_id", "common_name", "sptype", "dec", "g_mag", "n_rv_spec", "rv_ref", "accel_spect", "accel_spect_error", "as_snr", "expected_atan_if_iso", "accel_tan", "accel_tan_snr", "hg_pma_snr"]].head(15).to_string(index=False))

print("\n" + "="*85)
print("3. FULL 10-PC CROSS-CATALOG AUDIT: NSD (359 stars) vs OFFICIAL DR4 CATALOGS")
print("="*85)
nsd_ids = set(acc["source_id"].astype(int))
catalogs = {
    "GaiaExoplanetCandidates": "GaiaExoplanetCandidates.parquet",
    "BhTwoBodyOrbit": "BhTwoBodyOrbit.parquet",
    "ResolvedPairOrbit": "ResolvedPairOrbit.parquet",
    "K1A0": "NssOrbitalAlternativeValidationCriteriaK1A0.parquet",
    "K1A23": "NssOrbitalAlternativeValidationCriteriaK1A23.parquet",
    "K2A0": "NssOrbitalAlternativeValidationCriteriaK2A0.parquet",
    "RvConstrainedSingle": "RvConstrainedSingleSystems.parquet",
    "RvConstrainedMultiple": "RvConstrainedMultipleSystems.parquet",
    "RvCombinedOrbital": "RvCombinedOrbitalSolutions.parquet",
    "AstrometricSatellite": "AstrometricSatelliteDetections.parquet",
}
for cname, fname in catalogs.items():
    p = os.path.join(DATA, fname)
    if not os.path.exists(p): continue
    df = pd.read_parquet(p)
    id_cols = [c for c in df.columns if "source_id" in c.lower()]
    matches = set()
    for ic in id_cols:
        matches |= (set(df[ic].dropna().astype(int)) & nsd_ids)
    print(f"  {cname:25s}: total={len(df):6d} | NSD overlaps={len(matches)}")
    if matches and len(matches) <= 40:
        for sid in sorted(matches):
            row_n = acc[acc["source_id"].astype(int) == sid].iloc[0]
            dsub = df[df[id_cols[0]].astype(int) == sid]
            if len(dsub) == 0 and len(id_cols) > 1:
                dsub = df[df[id_cols[1]].astype(int) == sid]
            extra = ""
            for ec in ["period", "eccentricity", "exoplanet_candidate_hrd_proba", "solution_type", "m1", "m2", "flags", "white_dwarf_candidate", "confidence_level"]:
                if ec in dsub.columns:
                    extra += f" {ec}={dsub.iloc[0][ec]}"
            print(f"    -> {sid} ({row_n['common_name']:18s} {str(row_n['sptype']):8s}): NSD atan={row_n['accel_tan']:.4f} (SNR={row_n['accel_tan_snr']:.1f}), mult={row_n['multiplicity']} |{extra}")

print("\n" + "="*85)
print("4. CLAUDE TEST (a1) REPULSIVE-CONFIGURATION DECOY ON 217,522 RESOLVED PAIRS!")
print("="*85)
rp15 = pd.read_parquet(os.path.join(DATA, "nss_resolved_pair_sample15.parquet"))
print(f"Loaded nss_resolved_pair_sample15: N={len(rp15)}, solution_types: {rp15['solution_type'].value_counts().to_dict()}")
# Vector from primary to secondary: dr = (ra_diff * cos(dec), dec_diff) -- check sign convention of ra_diff, dec_diff!
# Note: in Gaia nss_resolved_pair, ra_diff = (ra2 - ra1)*cos(dec) or ra2 - ra1 (mas or deg?) Let's check!
print("Sample ra_diff, dec_diff, separation, accel_ra_primary, accel_ra_diff:")
print(rp15[["separation", "separation_au", "ra_diff", "dec_diff", "acceleration_ra_primary", "acceleration_dec_primary", "acceleration_ra_diff", "acceleration_dec_diff", "curvature_relative_motion_significance"]].dropna().head(5).to_string(index=False))

# Compute radial component of relative acceleration a_diff = a2 - a1 along r_diff = r2 - r1!
# Under Newton's gravity: a1 points TOWARD star 2 (+r_diff), a2 points TOWARD star 1 (-r_diff), so a_diff = a2 - a1 points OPPOSITE to r_diff (cos(a_diff, r_diff) = -1, ATTRACTIVE)!
# If cos(a_diff, r_diff) > 0, the pair is REPULSIVE (anti-gravity)!
m_curv = rp15["ra_diff"].notna() & rp15["dec_diff"].notna() & rp15["acceleration_ra_diff"].notna() & rp15["acceleration_dec_diff"].notna() & (rp15["separation"] > 0)
sub_rp = rp15[m_curv].copy()
# Check unit of ra_diff vs separation
r_norm = np.hypot(sub_rp["ra_diff"], sub_rp["dec_diff"])
a_diff_norm = np.hypot(sub_rp["acceleration_ra_diff"], sub_rp["acceleration_dec_diff"])
a1_norm = np.hypot(sub_rp["acceleration_ra_primary"], sub_rp["acceleration_dec_primary"])
a2_ra = sub_rp["acceleration_ra_primary"] + sub_rp["acceleration_ra_diff"]
a2_dec = sub_rp["acceleration_dec_primary"] + sub_rp["acceleration_dec_diff"]
a2_norm = np.hypot(a2_ra, a2_dec)

sub_rp["cos_adiff_r"] = (sub_rp["acceleration_ra_diff"]*sub_rp["ra_diff"] + sub_rp["acceleration_dec_diff"]*sub_rp["dec_diff"]) / (a_diff_norm * r_norm)
sub_rp["cos_a1_r"] = (sub_rp["acceleration_ra_primary"]*sub_rp["ra_diff"] + sub_rp["acceleration_dec_primary"]*sub_rp["dec_diff"]) / (a1_norm * r_norm)
sub_rp["cos_a2_r"] = (a2_ra*sub_rp["ra_diff"] + a2_dec*sub_rp["dec_diff"]) / (a2_norm * r_norm)
sub_rp["a_diff_snr"] = sub_rp["curvature_relative_motion_significance"]

print(f"\nPairs with relative acceleration measured: N={len(sub_rp)}")
print("Check sign convention (for ALL pairs with curv_sig > 5 and sep > 1.5 arcsec):")
hi_clean = sub_rp[(sub_rp["a_diff_snr"] > 5) & (sub_rp["separation"] > 1.5)]
print(f"  N={len(hi_clean)} | cos(a_diff, r) < -0.5: {(hi_clean['cos_adiff_r'] < -0.5).sum()} | cos(a_diff, r) > +0.5: {(hi_clean['cos_adiff_r'] > 0.5).sum()}")
print(f"  cos(a1, r) > +0.5: {(hi_clean['cos_a1_r'] > 0.5).sum()} | cos(a1, r) < -0.5: {(hi_clean['cos_a1_r'] < -0.5).sum()}")
print(f"  cos(a2, r) < -0.5: {(hi_clean['cos_a2_r'] < -0.5).sum()} | cos(a2, r) > +0.5: {(hi_clean['cos_a2_r'] > 0.5).sum()}")

print("\nREPULSIVE-CONFIGURATION DECOY RATIO R(s) = N_attractive / N_repulsive BY SEPARATION BIN:")
print("  (Strict both-star test: attractive = cos(a1,r)>+0.9 & cos(a2,r)<-0.9; repulsive = cos(a1,r)<-0.9 & cos(a2,r)>+0.9)")
print("  (Relative-accel test:   attractive = cos(a_diff,r)<-0.9; repulsive = cos(a_diff,r)>+0.9)")
bins = [(0.0, 0.5), (0.5, 0.8), (0.8, 1.2), (1.2, 2.0), (2.0, 5.0), (5.0, 20.0)]
for sig_cut in [3.0, 5.0, 10.0]:
    print(f"\n  --- curvature_relative_motion_significance > {sig_cut} ---")
    for s0, s1 in bins:
        b = sub_rp[(sub_rp["separation"] >= s0) & (sub_rp["separation"] < s1) & (sub_rp["a_diff_snr"] > sig_cut)]
        n_att_rel = int((b["cos_adiff_r"] < -0.9).sum())
        n_rep_rel = int((b["cos_adiff_r"] > +0.9).sum())
        n_att_2 = int(((b["cos_a1_r"] > +0.9) & (b["cos_a2_r"] < -0.9)).sum())
        n_rep_2 = int(((b["cos_a1_r"] < -0.9) & (b["cos_a2_r"] > +0.9)).sum())
        r_rel = n_att_rel / max(n_rep_rel, 1)
        r_2 = n_att_2 / max(n_rep_2, 1)
        print(f"    sep [{s0:4.1f}, {s1:4.1f})\": N={len(b):5d} | rel: att={n_att_rel:4d}, rep={n_rep_rel:4d}, R={r_rel:6.2f} | both-star: att={n_att_2:4d}, rep={n_rep_2:4d}, R={r_2:6.2f}")

print("\n" + "="*85)
print("5. WHITE DWARF EXOPLANET CANDIDATES & SCAN-LAW ALIASING IN K1A0 / K1A23 / EXOPLANETS")
print("="*85)
exo = pd.read_parquet(os.path.join(DATA, "GaiaExoplanetCandidates.parquet"))
k1a0 = pd.read_parquet(os.path.join(DATA, "NssOrbitalAlternativeValidationCriteriaK1A0.parquet"))
k1a23 = pd.read_parquet(os.path.join(DATA, "NssOrbitalAlternativeValidationCriteriaK1A23.parquet"))
print(f"GaiaExoplanetCandidates: N={len(exo)}, cols={list(exo.columns)}")
print(f"K1A0: N={len(k1a0)}, WD={k1a0['white_dwarf_candidate'].sum() if 'white_dwarf_candidate' in k1a0.columns else 'N/A'}, overlap with Exo={len(set(k1a0['source_id']) & set(exo['source_id']))}")
print(f"K1A23: N={len(k1a23)}, WD={k1a23['white_dwarf_candidate'].sum() if 'white_dwarf_candidate' in k1a23.columns else 'N/A'}, overlap with Exo={len(set(k1a23['source_id']) & set(exo['source_id']))}")
if "white_dwarf_candidate" in k1a0.columns:
    wd_exo_k1a0 = k1a0[k1a0["white_dwarf_candidate"] == True].merge(exo, on="source_id", how="inner")
    print(f"  WD candidates in K1A0 ∩ GaiaExoplanetCandidates: N={len(wd_exo_k1a0)}")
if "white_dwarf_candidate" in k1a23.columns:
    wd_exo_k1a23 = k1a23[k1a23["white_dwarf_candidate"] == True].merge(exo, on="source_id", how="inner")
    print(f"  WD candidates in K1A23 ∩ GaiaExoplanetCandidates: N={len(wd_exo_k1a23)}")
    if len(wd_exo_k1a23) > 0:
        print(wd_exo_k1a23[["source_id", "exoplanet_candidate_hrd_proba", "solution_type"] + [c for c in wd_exo_k1a23.columns if "period" in c.lower() or "mass" in c.lower()][:4]].head(10).to_string(index=False))

print("\n" + "="*85)
print("6. BRIGHT SOURCE EPOCH ASTROMETRY (49 BRIGHTEST STARS) & RESOLVED PAIR ORBIT (480)")
print("="*85)
bsa = pd.read_parquet(os.path.join(DATA, "bright_source_astrometry.parquet"))
bse = pd.read_parquet(os.path.join(DATA, "bright_source_epoch_all.parquet"))
rows_bs = []
for sid, grp in bse.groupby("source_id"):
    vals = []
    for arr in grp["centroid_pos_al"]:
        if arr is not None and len(arr) > 0:
            a = np.asarray(arr, dtype=float)
            a = a[np.isfinite(a)]
            if len(a) > 0: vals.append(np.median(a))
    vals = np.array(vals)
    if len(vals) >= 3:
        med = np.median(vals)
        mad = np.median(np.abs(vals - med))
        mx = np.max(np.abs(vals - med))
        n_gt100 = int(np.sum(np.abs(vals - med) > 100.0))
        rows_bs.append({"source_id": sid, "n_tr": len(vals), "mad_mas": mad, "max_dev_mas": mx, "n_gt100mas": n_gt100})
df_bs = pd.DataFrame(rows_bs).merge(bsa[["source_id", "ra", "dec", "parallax", "parallax_error"]], on="source_id", how="left")
print("Top 12 Brightest Stars by max_dev_mas:")
print(df_bs.sort_values("max_dev_mas", ascending=False).head(12).to_string(index=False))

rpo = pd.read_parquet(os.path.join(DATA, "ResolvedPairOrbit.parquet"))
print(f"\nResolvedPairOrbit: N={len(rpo)}, cols={list(rpo.columns)}")
if "m1" in rpo.columns and "m2" in rpo.columns:
    rpo["m_tot"] = rpo["m1"].fillna(0) + rpo["m2"].fillna(0)
    print("Top 12 highest m_tot in ResolvedPairOrbit:")
    c_r = [c for c in ["source_id", "source_id_secondary", "period", "eccentricity", "m1", "m2", "m_tot", "flags"] if c in rpo.columns]
    print(rpo.sort_values("m_tot", ascending=False)[c_r].head(12).to_string(index=False))

print("\n" + "="*85)
print("7. CEPHEIDS VIM (32) CHROMATICITY CHECK (CLAUDE d2) + MICROLENSING PACZYNSKI3 TOP CLEAN")
print("="*85)
cep = pd.read_parquet(os.path.join(DATA, "cepheids_vim_complete.parquet"))
print(f"cepheids_vim_complete: N={len(cep)}, cols={list(cep.columns)}")
ul = pd.read_parquet(os.path.join(DATA, "vari_microlensing.parquet"))
print(f"vari_microlensing: N={len(ul)}, cols={list(ul.columns)}")
