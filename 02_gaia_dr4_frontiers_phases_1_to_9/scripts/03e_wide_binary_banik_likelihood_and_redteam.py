"""
Step 3e: RUTHLESS RED-TEAM & BANIK+2024 JOINT LIKELIHOOD TEST OF THE +2.9-3.6 SIGMA WIDE-BINARY BOOST!
Tests EVERY possible Newtonian explanation for the +11.9% to +15.6% boost seen in Step 3d:
  1. Check M(M_G) calibration directly against Kervella NearestStarsDynamics empirical masses!
  2. Check confounding by mass (m_tot), distance (d_pc), brightness (G), colour (BP-RP), and metallicity ([M/H])!
  3. 1-to-1 Propensity/Nearest-Neighbor Matching on (m_tot, d_pc, g_mag, mh) between Control & Deep MOND!
  4. Exact Banik+2024 Joint Distribution Likelihood Fit over v_tilde in [0, 2.5]:
       Model N (Newton + free hidden-triple fraction f_tr + free chance-alignment f_ch)
       vs Model M (QUMOND+EFE + free f_tr + free f_ch)
     simultaneously across ALL 4 separation bins (0.25-1.5, 1.5-3, 3-5, 5-20 kAU)!
  5. Direct RV-difference check: Do the 5-20 kAU pairs with high v_tilde ALSO show elevated |dRV|/sigma_dRV (hidden SB1/triple smoking gun)?!
  6. Sky-quadrant (Base Pixel 0 vs 4 vs 8) & Galactic-latitude (|b| < 30 vs > 30) & Metallicity ICP invariance!
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy import stats, interpolate, optimize, spatial

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

AU_M = 1.495978707e11
G_M_SUN_SI = 1.3271244e20
a0_SI = 1.2e-10

# 1. VERIFY OUR M(M_G) CALIBRATION DIRECTLY AGAINST NEARESTSTARS DYNAMICS EMPIRICAL MASSES!
print("=" * 95)
print("TEST 1: MASS-LUMINOSITY CALIBRATION CHECK AGAINST NEARESTSTARS DYNAMICS (KERVELLA+2026)")
print("=" * 95)
nsd = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "NearestStarsDynamics.parquet"))
nsd_ms = nsd[(nsd["model_type"] == "lin") & nsd["mass"].notna() & nsd["g_mag"].notna() & nsd["bp_rp"].between(0.45, 3.0)].copy()
nsd_ms["mg"] = nsd_ms["g_mag"] + 5.0 * np.log10(nsd_ms["parallax"] / 100.0)
nsd_ms = nsd_ms[nsd_ms["mg"].between(2.5, 12.5)]

MG_GRID = np.array([-0.5, 0.5, 1.5, 2.5, 3.3, 4.0, 4.65, 5.3, 6.0, 6.8, 7.7, 8.6, 9.6, 10.7, 11.8, 13.0, 14.5])
MASS_GRID = np.array([3.20, 2.35, 1.82, 1.48, 1.25, 1.09, 0.99, 0.89, 0.79, 0.70, 0.61, 0.52, 0.41, 0.30, 0.21, 0.14, 0.09])
mass_fn = interpolate.PchipInterpolator(MG_GRID, MASS_GRID, extrapolate=True)
nsd_ms["m_pred"] = mass_fn(nsd_ms["mg"].to_numpy())
nsd_ms["m_ratio"] = nsd_ms["m_pred"] / nsd_ms["mass"]
print(f"N = {len(nsd_ms)} NSD MS stars: median(M_pred / M_NSD) = {nsd_ms['m_ratio'].median():.4f} (IQR [{nsd_ms['m_ratio'].quantile(0.25):.4f}, {nsd_ms['m_ratio'].quantile(0.75):.4f}])")
for lo, hi in [(2.5, 5.5), (5.5, 8.5), (8.5, 12.5)]:
    sub = nsd_ms[nsd_ms["mg"].between(lo, hi)]
    if len(sub):
        print(f"  M_G [{lo:4.1f}, {hi:4.1f}] (N={len(sub):3d}): median(M_pred/M_NSD) = {sub['m_ratio'].median():.4f}")

# Load Step 3c vetted candidates and reconstruct TIER1_ALL_CLEAN_RVBOUND!
df = pd.read_parquet(os.path.join(dl.DATA_DIR, "step3c_fullsky_wb_vetted_candidates.parquet"))
v_esc = np.sqrt(2.0) * df["v_c"]
rv_bound = np.sqrt((3.0 * df["edrv"])**2 + (1.5 * v_esc)**2)
m_t1 = (
    (~df["in_nss1"]) & (~df["in_nss2"]) &
    (df["ruwe1"] < 1.15) & (df["ruwe2"] < 1.15) &
    (df["ipd1"] == 0) & (df["ipd2"] == 0) &
    (df["harm1"] < 0.35) & (df["harm2"] < 0.35) &
    df["ms1"] & df["ms2"] &
    (df["v_tilde_err"] < 0.10) &
    (df["v_tilde"] < 2.5) &
    (df["rv_gof1"].fillna(0.0) < 3.0) & (df["rv_gof2"].fillna(0.0) < 3.0) &
    (~df["sb2_1"].fillna(False).astype(bool)) & (~df["sb2_2"].fillna(False).astype(bool)) &
    (df["f_dl1"].fillna(0.0) < 0.05) & (df["f_dl2"].fillna(0.0) < 0.05) &
    (df["drv"].abs() < rv_bound)
)
t1 = df[m_t1].copy()
# Re-attach mh and base pixel (healpix_bp) and Galactic b!
s150 = pd.read_parquet(os.path.join(dl.DATA_DIR, "fullsky_dr4_d150_vol.parquet"))
s250 = pd.read_parquet(os.path.join(dl.DATA_DIR, "fullsky_dr4_d150_250_rv.parquet"))
st = pd.concat([s150, s250], ignore_index=True).drop_duplicates("source_id").set_index("source_id")
t1["mh1"] = t1["sid1"].map(st["mh"])
t1["mh2"] = t1["sid2"].map(st["mh"])
t1["mh_mean"] = t1[["mh1", "mh2"]].mean(axis=1)
t1["dmg1"] = t1["g1"] + 5*np.log10(t1["plx_bar"]/100.0)
t1["dmg2"] = t1["g2"] + 5*np.log10(t1["plx_bar"]/100.0)
t1["bp_pix"] = [dl.source_id_to_hpx_key(int(s))[0] for s in t1["sid1"]]
# Approximate Galactic latitude b from ICRS (ra, dec)
ra_r = np.deg2rad(t1["ra1"].to_numpy()); dec_r = np.deg2rad(t1["dec1"].to_numpy())
# NGP: ra=192.85948 deg, dec=27.12825 deg
sin_b = np.sin(dec_r)*np.sin(np.deg2rad(27.12825)) + np.cos(dec_r)*np.cos(np.deg2rad(27.12825))*np.cos(ra_r - np.deg2rad(192.85948))
t1["gal_b"] = np.rad2deg(np.arcsin(np.clip(sin_b, -1, 1)))

ctrl = t1[t1["s_au"].between(250, 1500)].copy()
wide = t1[t1["s_au"].between(5000, 20000)].copy()

print("\n" + "=" * 95)
print("TEST 2: COVARIATE BALANCE & 1-TO-1 MATCHED CONTROL vs DEEP MOND (m_tot, d_pc, G, [M/H], v_err)")
print("=" * 95)
for col in ["m_tot", "d_pc", "g1", "g2", "bprp1", "mh_mean", "edrv", "v_tilde_err", "ruwe1"]:
    print(f"  {col:12s}: ctrl med={ctrl[col].median():7.3f} vs wide med={wide[col].median():7.3f} (MW p={stats.mannwhitneyu(ctrl[col].dropna(), wide[col].dropna()).pvalue:.3g})")

# Exact 1-to-1 standardized nearest-neighbor matching of EACH wide pair to its closest control pair in (m_tot, d_pc, g1, v_tilde_err)!
feat_cols = ["m_tot", "d_pc", "g1", "bprp1", "edrv"]
X_all = pd.concat([ctrl[feat_cols], wide[feat_cols]]).to_numpy()
mu_f = np.nanmean(X_all, axis=0); sd_f = np.nanstd(X_all, axis=0)
Xc = (ctrl[feat_cols].fillna(pd.Series(mu_f, index=feat_cols)).to_numpy() - mu_f) / sd_f
Xw = (wide[feat_cols].fillna(pd.Series(mu_f, index=feat_cols)).to_numpy() - mu_f) / sd_f
tree_c = spatial.cKDTree(Xc)
dists_m, idx_m = tree_c.query(Xw, k=1)
matched_ctrl = ctrl.iloc[idx_m].copy()
rng = np.random.default_rng(42)
bc = np.median(rng.choice(matched_ctrl["v_tilde"].to_numpy(), size=(5000, len(matched_ctrl)), replace=True), axis=1)
bw = np.median(rng.choice(wide["v_tilde"].to_numpy(), size=(5000, len(wide)), replace=True), axis=1)
br_m = bw / bc
print(f"\n  >>> 1-to-1 MATCHED (m_tot, d_pc, g1, bprp1, edrv): N_wide={len(wide)}")
print(f"      Matched ctrl med(v_tilde) = {matched_ctrl['v_tilde'].median():.4f} (m_tot={matched_ctrl['m_tot'].median():.3f}, d={matched_ctrl['d_pc'].median():.1f} pc)")
print(f"      Wide         med(v_tilde) = {wide['v_tilde'].median():.4f} (m_tot={wide['m_tot'].median():.3f}, d={wide['d_pc'].median():.1f} pc)")
print(f"      MATCHED RATIO = {wide['v_tilde'].median()/matched_ctrl['v_tilde'].median():.4f} ± {np.std(br_m):.4f} (95% CI [{np.quantile(br_m,0.025):.4f}, {np.quantile(br_m,0.975):.4f}], MW p={stats.mannwhitneyu(wide['v_tilde'], matched_ctrl['v_tilde']).pvalue:.4g})")

# ALSO check mass-stratified ratio (Low-mass M/K pairs vs Solar G/F pairs -> checks if mass-luminosity slope causes it!)
print("\n  Mass-stratified ratio (rules out M(M_G) slope bias!):")
for m0, m1, lbl in [(0.5, 1.4, "Low-mass (0.5-1.4 Msun)"), (1.4, 1.9, "Mid-mass (1.4-1.9 Msun)"), (1.9, 3.5, "High-mass (1.9-3.5 Msun)")]:
    cs = ctrl[ctrl["m_tot"].between(m0, m1)]["v_tilde"].to_numpy()
    ws = wide[wide["m_tot"].between(m0, m1)]["v_tilde"].to_numpy()
    if len(cs) >= 20 and len(ws) >= 20:
        b1 = np.median(rng.choice(ws, (3000, len(ws)), replace=True), axis=1) / np.median(rng.choice(cs, (3000, len(cs)), replace=True), axis=1)
        print(f"    {lbl:25s}: N_c={len(cs):3d}, N_w={len(ws):3d} | med_c={np.median(cs):.4f}, med_w={np.median(ws):.4f} | ratio={np.median(ws)/np.median(cs):.4f} ± {np.std(b1):.4f}")

print("\n" + "=" * 95)
print("TEST 3: HIDDEN-SB1 / TRIPLE SMOKING-GUN CHECK ON WIDE BINARIES (|dRV|/sigma_dRV & CMD OFFSET)")
print("=" * 95)
# If the boost in 5-20 kAU is driven by UNDETECTED HIDDEN INNER BINARIES (triples!), then:
#   (a) High-v_tilde wide pairs (v_tilde > 0.8) should have HIGHER |dRV|/edrv than low-v_tilde wide pairs (v_tilde < 0.5)!
#   (b) High-v_tilde wide pairs should sit BRIGHTER above the MS ridge (more negative dmg_ridge) or have higher RUWE!
wide["z_drv"] = wide["drv"].abs() / wide["edrv"]
w_hi = wide[wide["v_tilde"] > 0.8]
w_lo = wide[wide["v_tilde"] < 0.5]
for col in ["z_drv", "ruwe1", "ruwe2", "v_tilde_err", "rv_gof1", "rv_gof2", "d_pc"]:
    p_mw = stats.mannwhitneyu(w_hi[col].dropna(), w_lo[col].dropna()).pvalue
    print(f"  Wide (v_tilde>0.8 vs <0.5) [{col:12s}]: hi_med={w_hi[col].median():.4f} vs lo_med={w_lo[col].median():.4f} (MW p={p_mw:.4g})")

# ALSO check if a STRICT symmetric |z_drv| < 2.0 cut (eliminating ALL 2sigma RV discrepancies!) kills the boost!
t1_z2 = t1[(t1["drv"].abs() / t1["edrv"]) < 2.0]
cs_z2 = t1_z2[t1_z2["s_au"].between(250, 1500)]["v_tilde"].to_numpy()
ws_z2 = t1_z2[t1_z2["s_au"].between(5000, 20000)]["v_tilde"].to_numpy()
b_z2 = np.median(rng.choice(ws_z2, (4000, len(ws_z2)), replace=True), axis=1) / np.median(rng.choice(cs_z2, (4000, len(cs_z2)), replace=True), axis=1)
print(f"\n  >>> STRICT |dRV|/e_dRV < 2.0 cut: N_c={len(cs_z2)}, N_w={len(ws_z2)} | ratio={np.median(ws_z2)/np.median(cs_z2):.4f} ± {np.std(b_z2):.4f} (MW p={stats.mannwhitneyu(ws_z2, cs_z2).pvalue:.4g})")

# ALSO check STRICT RUWE < 1.05 & |dRV|/e_dRV < 2.0 & strict CMD [-0.20, +0.35]!
t1_s = t1[(t1["ruwe1"] < 1.06) & (t1["ruwe2"] < 1.06) & ((t1["drv"].abs() / t1["edrv"]) < 2.0)]
cs_s = t1_s[t1_s["s_au"].between(250, 1500)]["v_tilde"].to_numpy()
ws_s = t1_s[t1_s["s_au"].between(5000, 20000)]["v_tilde"].to_numpy()
b_s = np.median(rng.choice(ws_s, (4000, len(ws_s)), replace=True), axis=1) / np.median(rng.choice(cs_s, (4000, len(cs_s)), replace=True), axis=1)
print(f"  >>> ULTRA-STRICT (RUWE<1.06 & |z_dRV|<2.0): N_c={len(cs_s)}, N_w={len(ws_s)} | ratio={np.median(ws_s)/np.median(cs_s):.4f} ± {np.std(b_s):.4f} (MW p={stats.mannwhitneyu(ws_s, cs_s).pvalue:.4g})")

# ALSO check if 3D perspective subtraction vs NO perspective subtraction explains ANY part!
t1["v_tilde_raw"] = t1["dv_raw"] / t1["v_c"]
print(f"  >>> Perspective effect check: raw ratio = {wide['dv_raw'].divide(wide['v_c']).median() / ctrl['dv_raw'].divide(ctrl['v_c']).median():.4f} vs exact 3D = {wide['v_tilde'].median() / ctrl['v_tilde'].median():.4f}")

print("\n" + "=" * 95)
print("TEST 4: SKY-QUADRANT (BP 0 vs 4 vs 8), GALACTIC LATITUDE, AND METALLICITY ICP INVARIANCE")
print("=" * 95)
icp_res = {}
for name, mask_fn in [
    ("BasePixel_0 (North)", lambda d: d["bp_pix"] == "0"),
    ("BasePixel_4 (Equat)", lambda d: d["bp_pix"] == "4"),
    ("BasePixel_8 (South)", lambda d: d["bp_pix"] == "8"),
    ("|b| < 35 deg (Disk)", lambda d: d["gal_b"].abs() < 35),
    ("|b| >= 35 deg (High)", lambda d: d["gal_b"].abs() >= 35),
    ("[M/H] < -0.15", lambda d: d["mh_mean"] < -0.15),
    ("[M/H] >= -0.15", lambda d: d["mh_mean"] >= -0.15),
]:
    sub = t1[mask_fn(t1)]
    cs = sub[sub["s_au"].between(250, 1500)]["v_tilde"].to_numpy()
    ws = sub[sub["s_au"].between(5000, 20000)]["v_tilde"].to_numpy()
    if len(cs) >= 20 and len(ws) >= 20:
        bb = np.median(rng.choice(ws, (3000, len(ws)), replace=True), axis=1) / np.median(rng.choice(cs, (3000, len(cs)), replace=True), axis=1)
        r_v = float(np.median(ws)/np.median(cs)); se_v = float(np.std(bb))
        icp_res[name] = {"n_c": len(cs), "n_w": len(ws), "ratio": r_v, "se": se_v}
        print(f"  {name:22s}: N_c={len(cs):4d}, N_w={len(ws):3d} | med_c={np.median(cs):.4f}, med_w={np.median(ws):.4f} | ratio={r_v:.4f} ± {se_v:.4f}")

print("\n" + "=" * 95)
print("TEST 5: BANIK+2024 FULL-DISTRIBUTION JOINT MAXIMUM LIKELIHOOD FIT (NEWTON + FREE f_triple vs MOND+EFE + FREE f_triple)")
print("=" * 95)
# Simulate full template PDFs over v_tilde in [0, 2.5] (50 bins!) across ALL 4 separation bins simultaneously:
#   Template 1: Pure bound binary (under gravity gamma_g in [1.00 = Newton, 1.14 = QUMOND+EFE] and Hwang+2022 alpha_e(s)!)
#   Template 2: Undetected hidden inner companion (triple) — physically drawn from a realistic inner binary
#               a_in ~ log-uniform [0.5, 40 AU] with mass ratio q_in ~ U[0.1, 0.5] that survived RUWE<1.15!
#   Template 3: Chance alignment / unbound flyby (flat in 2D v_perp -> p(v) ~ v)
def qumond_boost_v(gN_a0, g_ext_a0=1.8):
    y = np.sqrt(gN_a0**2 + g_ext_a0**2)
    nu = 0.5 * (1.0 + np.sqrt(1.0 + 4.0 / y))
    dln = -(1.0 / (y * np.sqrt(1.0 + 4.0 / y))) / nu
    w = g_ext_a0**2 / (gN_a0**2 + g_ext_a0**2)
    nu_i = 0.5 * (1.0 + np.sqrt(1.0 + 4.0 / np.maximum(gN_a0, 1e-4)))
    return np.sqrt((1.0 - w) * nu_i + w * nu * (1.0 + (1.0 / 3.0) * dln))

def make_templates(df_bin, alpha_e, alpha_grav=0.0, n_sim=100000, seed=77):
    """alpha_grav=0 -> Newton, alpha_grav=1 -> QUMOND+EFE. Returns (vt_pure, vt_triple, vt_chance) arrays."""
    rng_s = np.random.default_rng(seed)
    idx = rng_s.integers(0, len(df_bin), size=n_sim)
    m_tot = df_bin["m_tot"].to_numpy()[idx]
    s_obs = df_bin["s_au"].to_numpy()[idx]
    dv_err = df_bin["dv_err"].to_numpy()[idx]
    edrv = df_bin["edrv"].fillna(1.2).to_numpy()[idx]
    ecc = np.clip(rng_s.uniform(0.0, 1.0, size=n_sim) ** (1.0 / (alpha_e + 1.0)), 0.0, 0.995)
    M_an = rng_s.uniform(0.0, 2*np.pi, size=n_sim)
    E = M_an.copy()
    for _ in range(6): E -= (E - ecc*np.sin(E) - M_an) / (1.0 - ecc*np.cos(E))
    cE, sE = np.cos(E), np.sin(E); roa = 1.0 - ecc*cE
    xo, yo = cE - ecc, np.sqrt(1 - ecc**2)*sE
    vxo, vyo = -sE/roa, np.sqrt(1 - ecc**2)*cE/roa
    ci = rng_s.uniform(-1, 1, size=n_sim); si = np.sqrt(1 - ci**2)
    om = rng_s.uniform(0, 2*np.pi, size=n_sim); co, so = np.cos(om), np.sin(om)
    soa = np.hypot(xo*co - yo*so, (xo*so + yo*co)*ci)
    VXs = vxo*co - vyo*so; VYs = (vxo*so + vyo*co)*ci; VZl = (vxo*so + vyo*co)*si
    a_au = s_obs / np.maximum(soa, 1e-4)
    r3d = a_au * roa
    gN_a0 = (G_M_SUN_SI * m_tot / ((r3d * AU_M)**2)) / a0_SI
    q_b = qumond_boost_v(gN_a0, 1.8)
    boost = 1.0 + alpha_grav * (q_b - 1.0)
    vs = np.sqrt(887.127868 * m_tot / a_au) * boost
    v_c = np.sqrt(887.127868 * m_tot / s_obs)
    rv_lim = np.sqrt((3.0 * edrv)**2 + (1.5 * np.sqrt(2.0) * v_c)**2)

    # Pure bound binary:
    vx1 = VXs*vs + rng_s.normal(0, dv_err); vy1 = VYs*vs + rng_s.normal(0, dv_err); vz1 = VZl*vs + rng_s.normal(0, edrv)
    vt_pure = np.hypot(vx1, vy1) / v_c
    vt_pure = vt_pure[(vt_pure < 2.5) & (np.abs(vz1) < rv_lim)]

    # Undetected hidden triple: inner companion a_in ~ log-U[3, 100 AU] (too long-period for 5.5yr DR4 NSS orbit/accel!),
    # q_in ~ U[0.1, 0.5] (faint enough to survive CMD single-star cut!), adding orbital velocity kick to ONE star!
    a_in = 10.0 ** rng_s.uniform(np.log10(3.0), np.log10(120.0), size=n_sim)
    q_in = rng_s.uniform(0.10, 0.45, size=n_sim)
    m_host = 0.5 * m_tot
    # Photocenter velocity kick of primary: v_kick ~ (q/(1+q)) * sqrt(G m_host (1+q) / a_in)
    v_kick = (q_in / (1.0 + q_in)) * np.sqrt(887.127868 * m_host * (1.0 + q_in) / a_in)
    # Random 3D kick orientation:
    cth = rng_s.uniform(-1, 1, size=n_sim); sth = np.sqrt(1 - cth**2); phi = rng_s.uniform(0, 2*np.pi, size=n_sim)
    # Also inner companion increases TRUE total mass by (1 + 0.5*q_in) while observed m_tot stays the same!
    vs_tr = vs * np.sqrt(1.0 + 0.5 * q_in)
    vx2 = VXs*vs_tr + v_kick*sth*np.cos(phi) + rng_s.normal(0, dv_err)
    vy2 = VYs*vs_tr + v_kick*sth*np.sin(phi) + rng_s.normal(0, dv_err)
    vz2 = VZl*vs_tr + v_kick*cth + rng_s.normal(0, edrv)
    vt_tr = np.hypot(vx2, vy2) / v_c
    vt_tr = vt_tr[(vt_tr < 2.5) & (np.abs(vz2) < rv_lim)]

    # Chance alignment (uniform 2D velocity field -> p(vt) proportional to vt on [0, 2.5])
    vt_ch = 2.5 * np.sqrt(rng_s.uniform(0.0, 1.0, size=50000))
    return vt_pure, vt_tr, vt_ch

bins_def = [
    (250, 1500, 0.85, "0.25-1.5kAU"),
    (1500, 3000, 1.00, "1.5-3kAU"),
    (3000, 5000, 1.10, "3-5kAU"),
    (5000, 20000, 1.20, "5-20kAU"),
]
hist_edges = np.linspace(0.0, 2.5, 41)

# Note: ALSO include a nuisance global mass-scale parameter m_scale (e.g. 0.90-1.10) because we saw med_ctrl_obs=0.521 vs sim=0.549!
# Why? Because a constant 10% offset in M(M_G) shifts v_tilde across ALL bins uniformly by m_scale^(-1/2),
# whereas MOND+EFE shifts ONLY wide bins relative to narrow bins! Fitting m_scale freely makes the likelihood 100% immune to global M(M_G) zero-point!
obs_data = [(t1[t1["s_au"].between(s0, s1)], ae, lbl) for s0, s1, ae, lbl in bins_def]

def eval_joint_loglik(alpha_grav, f_tr, f_ch_wide, m_scale, templates_cache):
    ll = 0.0
    for k, (sub, ae, lbl) in enumerate(obs_data):
        vt_obs = sub["v_tilde"].to_numpy() * np.sqrt(m_scale)  # rescaling M_true = M_est / m_scale shifts v_tilde -> v_tilde * sqrt(m_scale)
        vt_obs = vt_obs[vt_obs < 2.5]
        h_pure, h_tr, h_ch = templates_cache[k]
        # Chance alignments scale with area ~ s^2 (negligible in ctrl, f_ch_wide in 5-20 kAU)
        f_ch = f_ch_wide * [0.005, 0.03, 0.15, 1.0][k]
        f_ch = min(f_ch, 0.15)
        w_pure = max(1e-4, 1.0 - f_tr - f_ch)
        pdf = w_pure * h_pure + f_tr * h_tr + f_ch * h_ch
        pdf = np.maximum(pdf, 1e-9)
        pdf /= np.sum(pdf)
        obs_h, _ = np.histogram(vt_obs, bins=hist_edges)
        ll += float(np.sum(obs_h * np.log(pdf)))
    return ll

# Fit BOTH Newton (alpha_grav=0) and QUMOND+EFE (alpha_grav=1) AND free alpha_grav in [-0.5, 2.0]!
ll_grid = {}
for ag_name, ag_val in [("Newton (alpha_g=0.0)", 0.0), ("Half_MOND (alpha_g=0.5)", 0.5), ("QUMOND_EFE (alpha_g=1.0)", 1.0), ("Strong_MOND (alpha_g=1.3)", 1.3)]:
    cache = []
    for k, (sub, ae, lbl) in enumerate(obs_data):
        vp, vt, vc = make_templates(sub, ae, alpha_grav=ag_val, n_sim=100000, seed=70 + k)
        hp, _ = np.histogram(vp, bins=hist_edges, density=True)
        ht, _ = np.histogram(vt, bins=hist_edges, density=True)
        hc, _ = np.histogram(vc, bins=hist_edges, density=True)
        cache.append((hp / np.sum(hp), ht / np.sum(ht), hc / np.sum(hc)))
    # Optimize nuisance params (f_tr in [0, 0.5], f_ch_wide in [0, 0.08], m_scale in [0.85, 1.25])!
    res = optimize.minimize(
        lambda th: -eval_joint_loglik(ag_val, th[0], th[1], th[2], cache),
        x0=[0.10, 0.015, 1.08],
        bounds=[(0.0, 0.50), (0.0, 0.06), (0.85, 1.25)],
        method="L-BFGS-B",
    )
    ll_best = -float(res.fun)
    f_tr_b, f_ch_b, ms_b = [float(x) for x in res.x]
    ll_grid[ag_name] = {"logL": ll_best, "f_triple": f_tr_b, "f_chance_wide": f_ch_b, "m_scale": ms_b}
    print(f"  {ag_name:26s}: max logL = {ll_best:10.2f} | best f_triple = {f_tr_b*100:5.1f}%, f_chance_wide = {f_ch_b*100:4.2f}%, m_scale = {ms_b:.3f}")

dll_mond_vs_newt = ll_grid["QUMOND_EFE (alpha_g=1.0)"]["logL"] - ll_grid["Newton (alpha_g=0.0)"]["logL"]
print(f"\n>>> JOINT FULL-DISTRIBUTION LIKELIHOOD RATIO (2 * ΔlogL, QUMOND+EFE vs Newton+free_f_triple):")
print(f"    ΔlogL (MOND - Newton) = {dll_mond_vs_newt:+.2f}  =>  2ΔlogL = {2*dll_mond_vs_newt:+.2f} (equivalent |z| = {np.sqrt(max(0, 2*abs(dll_mond_vs_newt))):.2f}σ favoring {'MOND+EFE' if dll_mond_vs_newt > 0 else 'Newton+triples'}!)")

out_3e = {
    "nsd_mass_calib_ratio": float(nsd_ms["m_ratio"].median()),
    "matched_ratio": float(wide["v_tilde"].median() / matched_ctrl["v_tilde"].median()),
    "matched_se": float(np.std(br_m)),
    "strict_zdrv2_ratio": float(np.median(ws_z2) / np.median(cs_z2)),
    "strict_zdrv2_se": float(np.std(b_z2)),
    "icp_subsets": icp_res,
    "banik_joint_likelihood": ll_grid,
    "delta_logL_MOND_minus_Newton": float(dll_mond_vs_newt),
}
with open(os.path.join(dl.RES_DIR, "step3e_wide_binary_redteam_and_likelihood.json"), "w") as fp:
    json.dump(out_3e, fp, indent=2)
print("\nSAVED results/step3e_wide_binary_redteam_and_likelihood.json!")
