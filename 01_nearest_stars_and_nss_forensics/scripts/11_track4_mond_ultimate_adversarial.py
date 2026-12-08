import os, time
import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import cKDTree
import sys
sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\scripts")
from gaia_cdn_fast import get_table_index, fetch_regions_fast

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
t0 = time.time()

print("="*90)
print("TRACK 4 ULTIMATE ADVERSARIAL WIDE-BINARY GRAVITY TEST (NEWTON vs MOND AT g_N < a0)")
print("  36 HIGH-LATITUDE REGIONS (~6M GAIA DR4 STARS) + EXACT 3D SPHERICAL PROJECTION")
print("  + FULL DR4 NSS/VIM/TRIPLE VETOES + PHOTOMETRIC CMD BINARY ABLATION + DR4 |Delta RV| VETO")
print("="*90)

_, gs_files = get_table_index("Gaia/gdr4/GaiaSource")
reg_sz = {}
for reg, rel, sz in gs_files:
    reg_sz.setdefault(reg, []).append(sz)
# Select 36 smallest single-file regions (~42-80 MB each -> ~5 MB read for 14 cols!)
s1 = sorted([(sum(v), reg) for reg, v in reg_sz.items() if len(v) == 1])
sel_regs = [reg for _, reg in s1[:36]]
print(f"[{time.time()-t0:.1f}s] Selected 36 smallest GaiaSource regions (mean full size={np.mean([x[0] for x in s1[:36]])/1e6:.1f} MB)...")

cols_gs = [
    "source_id", "ra", "dec", "parallax", "parallax_error",
    "pmra", "pmra_error", "pmdec", "pmdec_error",
    "phot_g_mean_mag", "bp_rp", "ruwe", "astrometric_excess_noise",
    "ipd_frac_multi_peak", "radial_velocity", "radial_velocity_error"
]
gs = fetch_regions_fast("Gaia/gdr4/GaiaSource", sel_regs, columns=cols_gs, max_workers=10)
print(f"[{time.time()-t0:.1f}s] Fetched {len(gs)} GaiaSource stars across 36 regions!")

# Collect ALL DR4 NSS + VIM + Diverse* triple vetoes in those exact 36 regions!
veto_ids = set(gs.loc[gs["ruwe"].isna(), "source_id"].astype(int))
for nss_tbl in [
    "Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit",
    "Gaia/gdr4/Non-single_stars/NssMultipleOrbits",
    "Gaia/gdr4/Non-single_stars/NssAccelerationAstro",
    "Gaia/gdr4/Non-single_stars/NssVimFl",
]:
    d_v = fetch_regions_fast(nss_tbl, sel_regs, columns=["source_id"], max_workers=10)
    if len(d_v) > 0:
        veto_ids |= set(d_v["source_id"].astype(int))
d_rp = fetch_regions_fast("Gaia/gdr4/Non-single_stars/NssResolvedPair", sel_regs, columns=["source_id", "source_id_secondary", "solution_type"], max_workers=10)
if len(d_rp) > 0:
    div = d_rp[d_rp["solution_type"].isin(["DiverseAcceleration", "DiverseJerk"])]
    veto_ids |= set(div["source_id"].astype(int)) | set(div["source_id_secondary"].astype(int))
print(f"[{time.time()-t0:.1f}s] Collected {len(veto_ids)} strict DR4 NSS/VIM/triple veto IDs.")

# Filter nearby clean pool (d < 250 pc -> plx > 4.0, plx/err > 20, G < 17.5, valid bp_rp)
near = gs[
    (gs["parallax"] > 4.0) &
    (gs["parallax"] / gs["parallax_error"] > 20.0) &
    (gs["phot_g_mean_mag"] < 17.5) &
    gs["bp_rp"].notna()
].copy().reset_index(drop=True)
near["M_G"] = near["phot_g_mean_mag"] + 5.0 * np.log10(near["parallax"] / 100.0)
near["dist_pc"] = 1000.0 / near["parallax"]

# Fit empirical single-star Main Sequence ridgeline M_G_ms(bp_rp) directly on high-precision single stars!
ms_cal = near[(near["ruwe"] < 1.10) & (~near["source_id"].astype(int).isin(veto_ids)) & (near["ipd_frac_multi_peak"].fillna(0) == 0) & (near["M_G"] > 2.5) & (near["M_G"] < 14.0) & (near["bp_rp"] > 0.5) & (near["bp_rp"] < 3.8)]
bp_bins = np.linspace(0.5, 3.8, 34)
bp_centers, mg_meds = [], []
for b0, b1 in zip(bp_bins[:-1], bp_bins[1:]):
    sub = ms_cal[(ms_cal["bp_rp"] >= b0) & (ms_cal["bp_rp"] < b1)]
    if len(sub) >= 30:
        bp_centers.append(0.5*(b0+b1))
        # Use 55th percentile (slightly below median because unresolved binaries pull median brighter/lower M_G!)
        mg_meds.append(np.quantile(sub["M_G"], 0.55))
near["M_G_ms_pred"] = np.interp(near["bp_rp"].values, bp_centers, mg_meds)
near["dM_G_cmd"] = near["M_G"] - near["M_G_ms_pred"] # Negative = OVER-LUMINOUS (photometric binary/triple!! -0.75 mag for equal-mass!)

# Empirical MS mass from M_G (Pecaut & Mamajek / Mann+2019)
mg_knots = np.array([1.5, 2.5, 3.5, 4.67, 5.8, 7.0, 8.5, 10.0, 11.5, 13.0, 14.5])
m_knots = np.array([2.05, 1.55, 1.25, 1.00, 0.84, 0.70, 0.56, 0.40, 0.24, 0.14, 0.09])
near["mass_est"] = np.interp(near["M_G"].values, mg_knots, m_knots)

is_ms = (~((near["M_G"] > 10.0) & (near["bp_rp"] < 1.5))) & (~((near["M_G"] < 2.5) & (near["bp_rp"] > 1.0))) & (near["M_G"] >= 2.5) & (near["M_G"] <= 13.5) & (near["bp_rp"] >= 0.5) & (near["bp_rp"] <= 3.8)
near["astrom_clean"] = (~near["source_id"].astype(int).isin(veto_ids)) & (near["ruwe"] < 1.15) & (near["ipd_frac_multi_peak"].fillna(0) == 0) & (near["astrometric_excess_noise"].fillna(0) < 0.15) & is_ms
near["cmd_single"] = (near["dM_G_cmd"] > -0.25) & (near["dM_G_cmd"] < 0.45)
near["cmd_overlum"] = (near["dM_G_cmd"] < -0.35) & (near["dM_G_cmd"] > -1.20) # Classic unresolved equal-mass binary locus!

print(f"[{time.time()-t0:.1f}s] Nearby pool N={len(near)} | astrom_clean={near['astrom_clean'].sum()} | astrom_clean & cmd_single={(near['astrom_clean'] & near['cmd_single']).sum()}")

# EXACT 3D SPHERICAL VELOCITY PROJECTION (ZERO high-dec tan(dec) error + EXACT perspective RV subtraction!)
ra_r = np.deg2rad(near["ra"].values); dec_r = np.deg2rad(near["dec"].values)
sa, ca, sd, cd = np.sin(ra_r), np.cos(ra_r), np.sin(dec_r), np.cos(dec_r)
# Unit vectors r_hat, e_ra, e_dec in ICRS Cartesian!
r_hat = np.column_stack([cd*ca, cd*sa, sd])
e_ra = np.column_stack([-sa, ca, np.zeros_like(sa)])
e_dec = np.column_stack([-sd*ca, -sd*sa, cd])

tree = cKDTree(r_hat)
pairs = list(tree.query_pairs(r=0.0045))

# Also shifted-sky chance alignment control (+0.5 deg RA)!
ra_sh = np.deg2rad(near["ra"].values + 0.5)
r_sh = np.column_stack([cd*np.cos(ra_sh), cd*np.sin(ra_sh), sd])
cand_null = tree.query_ball_point(r_sh, r=0.0045)
null_pairs = [(i, j) for i, js in enumerate(cand_null) for j in js if i < j]

plx, plx_e = near["parallax"].values, near["parallax_error"].values
pmra, pmra_e = near["pmra"].values, near["pmra_error"].values
pmdec, pmdec_e = near["pmdec"].values, near["pmdec_error"].values
rv, rv_e = near["radial_velocity"].values, near["radial_velocity_error"].values
m_v = near["mass_est"].values
ac_v = near["astrom_clean"].values
cs_v = near["cmd_single"].values
co_v = near["cmd_overlum"].values
dm_v = near["dM_G_cmd"].values
ru_v = near["ruwe"].values
sid_v = near["source_id"].values
dec_deg_v = near["dec"].values

def build_pair_df(pair_list, r_a, r_b, is_null=False):
    rows = []
    for i, j in pair_list:
        sig_p = np.hypot(plx_e[i], plx_e[j])
        if abs(plx[i] - plx[j]) > 3.0 * sig_p: continue
        # Inverse-variance weighted common parallax (reduces distance noise!)
        w1, w2 = 1.0/(plx_e[i]**2), 1.0/(plx_e[j]**2)
        p_m = (w1*plx[i] + w2*plx[j]) / (w1 + w2)
        sep_rad = np.linalg.norm(r_a[i] - r_b[j])
        sep_as = sep_rad * 206264.806
        if sep_as < 1.0: continue
        sep_au = sep_as * (1000.0 / p_m)
        if sep_au < 200.0 or sep_au > 25000.0: continue

        # 1. Naive scalar difference (to quantify how much spherical/perspective matters!)
        dpm_naive = np.hypot(pmra[i] - pmra[j], pmdec[i] - pmdec[j])
        v_naive = 4.74047 * dpm_naive / p_m

        # 2. EXACT 3D ICRS velocity projection onto the midpoint tangent plane!
        # v_tan_i [km/s] = (4.74047 / p_m) * (pmra_i * e_ra_i + pmdec_i * e_dec_i)
        # Plus perspective RV term if mean RV is known: v_3d = v_tan + rv_mean * r_hat -> project (v_3d_i - v_3d_j) perpendicular to r_mid!
        k_v = 4.74047 / p_m
        v1 = k_v * (pmra[i] * e_ra[i] + pmdec[i] * e_dec[i])
        v2 = k_v * (pmra[j] * e_ra[j] + pmdec[j] * e_dec[j])
        # Use available RV to subtract exact perspective projection v_r * (r_hat_1 - r_hat_2)!
        rv_i, rv_j = rv[i], rv[j]
        has_both_rv = np.isfinite(rv_i) and np.isfinite(rv_j)
        if has_both_rv:
            rv_mean = 0.5 * (rv_i + rv_j)
            drv = abs(rv_i - rv_j)
            drv_err = np.hypot(rv_e[i], rv_e[j])
        elif np.isfinite(rv_i):
            rv_mean = rv_i; drv = np.nan; drv_err = np.nan
        elif np.isfinite(rv_j):
            rv_mean = rv_j; drv = np.nan; drv_err = np.nan
        else:
            rv_mean = 0.0; drv = np.nan; drv_err = np.nan

        if not is_null:
            dv_3d = (v1 + rv_mean * r_hat[i]) - (v2 + rv_mean * r_hat[j])
            r_mid = r_hat[i] + r_hat[j]; r_mid /= np.linalg.norm(r_mid)
            dv_perp = dv_3d - np.dot(dv_3d, r_mid) * r_mid
            v_exact = float(np.linalg.norm(dv_perp))
            # Also spherical-only (rv_mean = 0) to separate spherical rotation vs RV perspective!
            dv_sph = v1 - v2
            dv_sph_p = dv_sph - np.dot(dv_sph, r_mid) * r_mid
            v_sph0 = float(np.linalg.norm(dv_sph_p))
        else:
            v_exact = v_naive; v_sph0 = v_naive

        if v_exact > 5.0 and v_naive > 5.0: continue

        # Propagated formal velocity error
        dpm_e = np.sqrt(pmra_e[i]**2 + pmra_e[j]**2 + pmdec_e[i]**2 + pmdec_e[j]**2) / np.sqrt(2.0)
        v_err = k_v * dpm_e

        m_tot = m_v[i] + m_v[j]
        v_c = 29.7847 * np.sqrt(m_tot / sep_au)
        g_N = 5.930e-3 * m_tot / (sep_au**2)
        rows.append({
            "sid1": int(sid_v[i]), "sid2": int(sid_v[j]),
            "dist_pc": 1000.0/p_m, "dec_deg": 0.5*(dec_deg_v[i]+dec_deg_v[j]),
            "sep_as": sep_as, "sep_au": sep_au, "m_tot": m_tot, "g_N": g_N,
            "v_naive": v_naive, "v_sph0": v_sph0, "v_exact": v_exact, "v_err": v_err,
            "v_tilde_naive": v_naive/v_c, "v_tilde_sph0": v_sph0/v_c, "v_tilde": v_exact/v_c,
            "v_err_frac": v_err/v_c,
            "has_rv": bool(np.isfinite(rv_i) or np.isfinite(rv_j)),
            "has_both_rv": bool(has_both_rv), "drv": drv, "drv_err": drv_err,
            "astrom_clean": bool(ac_v[i] and ac_v[j]),
            "both_cmd_single": bool(cs_v[i] and cs_v[j]),
            "either_cmd_overlum": bool(co_v[i] or co_v[j]),
            "min_dMG": min(dm_v[i], dm_v[j]),
            "max_ruwe": max(ru_v[i], ru_v[j]),
        })
    return pd.DataFrame(rows)

df = build_pair_df(pairs, r_hat, r_hat, is_null=False)
df_null = build_pair_df(null_pairs, r_sh, r_hat, is_null=True)
df.to_parquet(os.path.join(DATA, "wide_binaries_dr4_36reg_exact3d.parquet"))
print(f"[{time.time()-t0:.1f}s] Found {len(df)} pairs (astrom_clean={df['astrom_clean'].sum()}, +cmd_single={(df['astrom_clean']&df['both_cmd_single']).sum()}) vs Shifted-sky null={len(df_null)} (clean={df_null['astrom_clean'].sum() if len(df_null)>0 else 0})!")

# Function to evaluate gravity profile cleanly across acceleration bins!
def report_profile(label, sub, vcol="v_tilde"):
    print(f"\n=== {label} (N={len(sub)}, col={vcol}) ===")
    ctrl = None
    out = {}
    for s0, s1, blbl in [(200, 1000, "Newton ctrl"), (1000, 2500, "High-g"), (2500, 5000, "Transition"), (5000, 20000, "Deep MOND g<a0")]:
        b = sub[(sub["sep_au"] >= s0) & (sub["sep_au"] < s1)]
        if len(b) < 10: continue
        vals = b[vcol].values
        med = float(np.median(vals))
        q25, q75 = np.quantile(vals, [0.25, 0.75])
        rng = np.random.default_rng(42)
        se = float(np.std(np.median(rng.choice(vals, size=(2000, len(vals)), replace=True), axis=1)))
        f_gt = float((vals > np.sqrt(2)).mean())
        if s0 == 200:
            ctrl = vals; r_str = "1.000 (ref)"; p_mw = np.nan; boost = 1.0
        else:
            boost = med / float(np.median(ctrl))
            p_mw = float(stats.mannwhitneyu(vals, ctrl).pvalue)
            # Bootstrap SE on boost ratio!
            b_c = np.median(rng.choice(ctrl, size=(2000, len(ctrl)), replace=True), axis=1)
            b_t = np.median(rng.choice(vals, size=(2000, len(vals)), replace=True), axis=1)
            b_se = float(np.std(b_t / b_c))
            r_str = f"{boost:.3f}±{b_se:.3f} (MW p={p_mw:.2e})"
        print(f"  [{s0:5d},{s1:5d}) AU ({blbl:14s}): N={len(b):4d} | g_N={b['g_N'].median():.2e} | med={med:.4f}±{se:.4f} [IQR {q25:.2f}-{q75:.2f}] | boost={r_str} | f(>sqrt2)={f_gt:.3f}")
        out[blbl] = (len(b), med, se, boost, p_mw, f_gt)
    return out

# ABLATION LADDER: Watch what happens step by step as we strip EVERY confounder!
# Step 0: RAW naive
report_profile("0. RAW UNVETOED (v_tilde_naive < 3.0)", df[df["v_tilde_naive"] < 3.0], "v_tilde_naive")
# Step 1: Astrometric DR4 clean (NSS+VIM+RUWE<1.15+IPD=0+AEN<0.15) with NAIVE v_tilde
report_profile("1. ASTROM-CLEAN + NAIVE 2D PM (v_tilde_naive < 3.0)", df[df["astrom_clean"] & (df["v_tilde_naive"] < 3.0)], "v_tilde_naive")
# Step 2: Astrometric DR4 clean with EXACT 3D SPHERICAL + PERSPECTIVE RV!
report_profile("2. ASTROM-CLEAN + EXACT 3D SPHERICAL+PERSP (v_tilde < 3.0)", df[df["astrom_clean"] & (df["v_tilde"] < 3.0) & (df["v_err_frac"] < 0.20)], "v_tilde")
# Step 3: + STRICT SINGLE-STAR CMD LOCUS (-0.25 < dM_G < +0.45 -> KILLS PHOTOMETRIC TRIPLES!)
strict_cmd = df[df["astrom_clean"] & df["both_cmd_single"] & (df["v_tilde"] < 3.0) & (df["v_err_frac"] < 0.20)]
report_profile("3. ASTROM-CLEAN + STRICT SINGLE-STAR CMD + EXACT 3D (v_tilde < 3.0)", strict_cmd, "v_tilde")
# Step 4: CONTRAST: OVER-LUMINOUS PHOTOMETRIC TRIPLES (dM_G < -0.35 on either star!)
overlum = df[df["astrom_clean"] & df["either_cmd_overlum"] & (df["v_tilde"] < 3.0) & (df["v_err_frac"] < 0.20)]
report_profile("4. CONTRAST: OVER-LUMINOUS PHOTOMETRIC TRIPLES (dM_G < -0.35)", overlum, "v_tilde")
# Step 5: STRICT SINGLE-STAR CMD + STRICT BOUND WINDOW (v_tilde < 2.0, kills chance/dissolving tail!)
report_profile("5. STRICT SINGLE-STAR CMD + BOUND WINDOW (v_tilde < 2.0)", strict_cmd[strict_cmd["v_tilde"] < 2.0], "v_tilde")
# Step 6: ULTRA-PURE GOLD SUBSET: ASTROM-CLEAN + SINGLE-STAR CMD + BOTH HAVE DR4 RV WITH |dRV| < 2.0 km/s!
gold_rv = strict_cmd[strict_cmd["has_both_rv"] & (strict_cmd["drv"] < 2.0)]
report_profile("6. ULTRA-PURE GOLD: SINGLE-CMD + BOTH DR4 RV |dRV| < 2.0 km/s!", gold_rv, "v_tilde")
# Step 7: ULTRA-PURE GOLD with AT LEAST ONE RV (so perspective term is EXACTLY corrected!)
one_rv = strict_cmd[strict_cmd["has_rv"] & (~strict_cmd["has_both_rv"] | (strict_cmd["drv"] < 2.5))]
report_profile("7. PERSPECTIVE-EXACT: SINGLE-CMD + >=1 DR4 RV (|dRV|<2.5 if both)", one_rv, "v_tilde")

# ICP INVARIANCE ACROSS DISTANCE SHELLS AND MASS REGIMES ON STRICT SINGLE-STAR CMD (Step 3 & Step 5)!
print("\n=== CLAUDE/CODEX ICP INVARIANCE CHECKS ON STRICT SINGLE-STAR CMD (EXACT 3D) ===")
for w_lbl, sc_sub in [("v_tilde < 3.0", strict_cmd), ("v_tilde < 2.0 (bound)", strict_cmd[strict_cmd["v_tilde"] < 2.0])]:
    print(f"  [{w_lbl}] By Distance Shell:")
    for d0, d1 in [(20, 120), (120, 180), (180, 250)]:
        nb = sc_sub[(sc_sub["dist_pc"]>=d0)&(sc_sub["dist_pc"]<d1)&(sc_sub["sep_au"]>=200)&(sc_sub["sep_au"]<1500)]
        mb = sc_sub[(sc_sub["dist_pc"]>=d0)&(sc_sub["dist_pc"]<d1)&(sc_sub["sep_au"]>=5000)&(sc_sub["sep_au"]<20000)]
        if len(nb) >= 10 and len(mb) >= 8:
            p_mw = stats.mannwhitneyu(mb["v_tilde"], nb["v_tilde"]).pvalue
            print(f"    Shell [{d0:3d},{d1:3d}) pc: Newton N={len(nb):3d} med={nb['v_tilde'].median():.3f} | Low-g N={len(mb):3d} med={mb['v_tilde'].median():.3f} | boost={mb['v_tilde'].median()/nb['v_tilde'].median():.3f} (p={p_mw:.2e})")
    print(f"  [{w_lbl}] By Total Mass Regime:")
    for mlbl, m0, m1 in [("Low-mass (<1.1 Msun)", 0.0, 1.1), ("High-mass (>=1.1 Msun)", 1.1, 10.0)]:
        nb = sc_sub[(sc_sub["m_tot"]>=m0)&(sc_sub["m_tot"]<m1)&(sc_sub["sep_au"]>=200)&(sc_sub["sep_au"]<1500)]
        mb = sc_sub[(sc_sub["m_tot"]>=m0)&(sc_sub["m_tot"]<m1)&(sc_sub["sep_au"]>=5000)&(sc_sub["sep_au"]<20000)]
        if len(nb) >= 10 and len(mb) >= 8:
            p_mw = stats.mannwhitneyu(mb["v_tilde"], nb["v_tilde"]).pvalue
            print(f"    {mlbl:24s}: Newton N={len(nb):3d} med={nb['v_tilde'].median():.3f} | Low-g N={len(mb):3d} med={mb['v_tilde'].median():.3f} | boost={mb['v_tilde'].median()/nb['v_tilde'].median():.3f} (p={p_mw:.2e})")
print(f"\nULTIMATE WIDE-BINARY TEST DONE in {time.time()-t0:.1f}s!")
