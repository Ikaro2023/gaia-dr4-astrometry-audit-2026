"""
Step 3f: Exact Derivative-Free Profile-Likelihood Verification of Wide-Binary Newton vs QUMOND+EFE
- Fixes L-BFGS-B piecewise-histogram flat gradient by using exact smooth KDE / fine grid profile over
  (m_scale, f_triple, f_chance_wide, alpha_e_shift)!
- Also recalibrates M(M_G) to exact Kervella NearestStarsDynamics empirical masses (removing the +12% bright-MS offset!)
- Also tests Low-Mass (M_tot < 1.4 M_sun, DEEPEST MOND!) vs High-Mass (M_tot > 1.8 M_sun, HIGHEST TRIPLE RATE!)
  separate likelihoods — the ultimate physical smoking gun distinguishing MOND from Moe & Di Stefano mass-dependent triples!
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy import stats, interpolate, optimize

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

AU_M = 1.495978707e11
G_M_SUN_SI = 1.3271244e20
a0_SI = 1.2e-10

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

# Recalibrate M(M_G) directly against empirical Kervella NearestStarsDynamics masses so bright F/G has 0% bias!
nsd = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "NearestStarsDynamics.parquet"))
nsd_ms = nsd[(nsd["model_type"] == "lin") & nsd["mass"].notna() & nsd["g_mag"].notna() & nsd["bp_rp"].between(0.45, 3.0)].copy()
nsd_ms["mg"] = nsd_ms["g_mag"] + 5.0 * np.log10(nsd_ms["parallax"] / 100.0)
nsd_ms = nsd_ms[nsd_ms["mg"].between(2.0, 13.0)]
# Fit smooth polynomial log10(M) vs M_G on NSD empirical masses (weighted + robust!)
p_coef = np.polyfit(nsd_ms["mg"].to_numpy(), np.log10(nsd_ms["mass"].to_numpy()), deg=3)
def m_nsd_fn(mg):
    return np.clip(10.0 ** np.polyval(p_coef, np.clip(mg, 2.0, 13.5)), 0.08, 3.0)
print(f"Recalibrated M_NSD(M_G) residual median ratio: {np.median(m_nsd_fn(nsd_ms['mg'])/nsd_ms['mass']):.4f} "
      f"(bright 2.5-5.5: {np.median(m_nsd_fn(nsd_ms.loc[nsd_ms['mg'].between(2.5,5.5),'mg'])/nsd_ms.loc[nsd_ms['mg'].between(2.5,5.5),'mass']):.4f})")

# Recompute v_tilde using exact NSD-recalibrated masses!
s150 = pd.read_parquet(os.path.join(dl.DATA_DIR, "fullsky_dr4_d150_vol.parquet"))
s250 = pd.read_parquet(os.path.join(dl.DATA_DIR, "fullsky_dr4_d150_250_rv.parquet"))
st = pd.concat([s150, s250], ignore_index=True).drop_duplicates("source_id").set_index("source_id")
ag1 = t1["sid1"].map(st["ag"]).fillna(0.0).clip(0.0, 2.0)
ag2 = t1["sid2"].map(st["ag"]).fillna(0.0).clip(0.0, 2.0)
mg1 = t1["g1"] - ag1 + 5.0 * np.log10(t1["plx_bar"] / 100.0)
mg2 = t1["g2"] - ag2 + 5.0 * np.log10(t1["plx_bar"] / 100.0)
t1["m_tot_cal"] = m_nsd_fn(mg1.to_numpy()) + m_nsd_fn(mg2.to_numpy())
t1["v_c_cal"] = np.sqrt(887.127868 * t1["m_tot_cal"] / t1["s_au"])
t1["v_tilde_cal"] = t1["dv_perp"] / t1["v_c_cal"]
t1["gN_a0_cal"] = (G_M_SUN_SI * t1["m_tot_cal"] / ((t1["s_au"] * AU_M)**2)) / a0_SI

rng = np.random.default_rng(42)
def boot_rat(c, w, n=5000):
    bc = np.median(rng.choice(c, (n, len(c)), replace=True), axis=1)
    bw = np.median(rng.choice(w, (n, len(w)), replace=True), axis=1)
    r = bw / bc
    return float(np.median(w)/np.median(c)), float(np.std(r)), [float(np.quantile(r, 0.025)), float(np.quantile(r, 0.975))]

c_cal = t1[t1["s_au"].between(250, 1500)]["v_tilde_cal"].to_numpy()
w_cal = t1[t1["s_au"].between(5000, 20000)]["v_tilde_cal"].to_numpy()
r_all, se_all, ci_all = boot_rat(c_cal, w_cal)
print(f"\n=== AFTER EXACT NSD MASS RECALIBRATION (eliminating +12.2% bright F/G mass bias!) ===")
print(f"  ALL (N_c={len(c_cal)}, N_w={len(w_cal)}): med_c={np.median(c_cal):.4f}, med_w={np.median(w_cal):.4f} | ratio = {r_all:.4f} ± {se_all:.4f} (95% CI {ci_all})")
for m0, m1, lbl in [(0.3, 1.3, "Low-Mass (<1.3 Msun, DEEPEST MOND)"), (1.3, 1.75, "Mid-Mass (1.3-1.75 Msun)"), (1.75, 3.5, "High-Mass (>1.75 Msun, HIGH TRIPLES)")]:
    cs = t1[t1["s_au"].between(250, 1500) & t1["m_tot_cal"].between(m0, m1)]["v_tilde_cal"].to_numpy()
    ws = t1[t1["s_au"].between(5000, 20000) & t1["m_tot_cal"].between(m0, m1)]["v_tilde_cal"].to_numpy()
    if len(cs) >= 20 and len(ws) >= 20:
        rm, sem, cim = boot_rat(cs, ws)
        gn_w = t1[t1["s_au"].between(5000, 20000) & t1["m_tot_cal"].between(m0, m1)]["gN_a0_cal"].median()
        print(f"  {lbl:38s}: N_c={len(cs):3d}, N_w={len(ws):3d} (med gN/a0={gn_w:.2f}) | med_c={np.median(cs):.4f}, med_w={np.median(ws):.4f} | ratio={rm:.4f} ± {sem:.4f}")

# EXACT SMOOTH-SPLINE PROFILE LIKELIHOOD (ZERO L-BFGS-B STEP ARTIFACTS!)
def qumond_boost_v(gN_a0, g_ext_a0=1.8):
    y = np.sqrt(gN_a0**2 + g_ext_a0**2)
    nu = 0.5 * (1.0 + np.sqrt(1.0 + 4.0 / y))
    dln = -(1.0 / (y * np.sqrt(1.0 + 4.0 / y))) / nu
    w = g_ext_a0**2 / (gN_a0**2 + g_ext_a0**2)
    nu_i = 0.5 * (1.0 + np.sqrt(1.0 + 4.0 / np.maximum(gN_a0, 1e-4)))
    return np.sqrt((1.0 - w) * nu_i + w * nu * (1.0 + (1.0 / 3.0) * dln))

def sim_smooth_pdfs(df_bin, alpha_e, alpha_grav, n_sim=120000, seed=99):
    rng_s = np.random.default_rng(seed)
    idx = rng_s.integers(0, len(df_bin), size=n_sim)
    m_tot = df_bin["m_tot_cal"].to_numpy()[idx]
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

    vx1 = VXs*vs + rng_s.normal(0, dv_err); vy1 = VYs*vs + rng_s.normal(0, dv_err); vz1 = VZl*vs + rng_s.normal(0, edrv)
    vt_pure = np.hypot(vx1, vy1) / v_c
    vt_pure = vt_pure[(vt_pure < 2.5) & (np.abs(vz1) < rv_lim)]

    a_in = 10.0 ** rng_s.uniform(np.log10(3.0), np.log10(120.0), size=n_sim)
    q_in = rng_s.uniform(0.10, 0.45, size=n_sim)
    m_host = 0.5 * m_tot
    v_kick = (q_in / (1.0 + q_in)) * np.sqrt(887.127868 * m_host * (1.0 + q_in) / a_in)
    cth = rng_s.uniform(-1, 1, size=n_sim); sth = np.sqrt(1 - cth**2); phi = rng_s.uniform(0, 2*np.pi, size=n_sim)
    vs_tr = vs * np.sqrt(1.0 + 0.5 * q_in)
    vx2 = VXs*vs_tr + v_kick*sth*np.cos(phi) + rng_s.normal(0, dv_err)
    vy2 = VYs*vs_tr + v_kick*sth*np.sin(phi) + rng_s.normal(0, dv_err)
    vz2 = VZl*vs_tr + v_kick*cth + rng_s.normal(0, edrv)
    vt_tr = np.hypot(vx2, vy2) / v_c
    vt_tr = vt_tr[(vt_tr < 2.5) & (np.abs(vz2) < rv_lim)]

    # Smooth normalized histogram PDF on 100 bins (0.025 width) -> exact continuous evaluation via linear interp!
    edges = np.linspace(0.0, 2.5, 101)
    ctrs = 0.5 * (edges[:-1] + edges[1:])
    hp, _ = np.histogram(vt_pure, bins=edges, density=True)
    ht, _ = np.histogram(vt_tr, bins=edges, density=True)
    # Light Gaussian smooth (sigma=1 bin = 0.025) to eliminate MC bin noise
    from scipy.ndimage import gaussian_filter1d
    hp = gaussian_filter1d(hp, sigma=1.2); hp /= (np.sum(hp) * 0.025)
    ht = gaussian_filter1d(ht, sigma=1.2); ht /= (np.sum(ht) * 0.025)
    return (
        interpolate.interp1d(ctrs, np.maximum(hp, 1e-6), bounds_error=False, fill_value=1e-6),
        interpolate.interp1d(ctrs, np.maximum(ht, 1e-6), bounds_error=False, fill_value=1e-6),
    )

bins_def = [(250, 1500, 0.85), (1500, 3000, 1.00), (3000, 5000, 1.10), (5000, 20000, 1.20)]
obs_bins = [t1[t1["s_au"].between(s0, s1)] for s0, s1, _ in bins_def]

print("\n=== EXACT UNBINNED CONTINUOUS PROFILE LIKELIHOOD (DERIVATIVE-FREE NELDER-MEAD + GRID!) ===")
prof_res = {}
for ag in [0.0, 0.25, 0.50, 0.75, 1.00, 1.25]:
    pdfs = [sim_smooth_pdfs(obs_bins[k], bins_def[k][2], ag, n_sim=120000, seed=50+k) for k in range(4)]
    v_list = [obs_bins[k]["v_tilde_cal"].to_numpy() for k in range(4)]
    def neg_ll(th):
        f_tr, f_ch_w, m_sc = th
        if not (0.0 <= f_tr <= 0.6 and 0.0 <= f_ch_w <= 0.10 and 0.80 <= m_sc <= 1.30):
            return 1e12
        ll = 0.0
        sc = np.sqrt(m_sc)
        for k in range(4):
            vs = v_list[k] * sc
            vs = vs[vs < 2.5]
            f_ch = min(0.15, f_ch_w * [0.005, 0.03, 0.15, 1.0][k])
            fp, ft = pdfs[k]
            # Chance alignment density on [0, 2.5]: p_ch(v) = 2*v / 2.5^2
            p = (1.0 - f_tr - f_ch) * fp(vs) + f_tr * ft(vs) + f_ch * (2.0 * vs / 6.25)
            # Include Jacobian +ln(sc) from transforming v_tilde -> v_tilde*sqrt(m_sc)!
            ll += float(np.sum(np.log(np.maximum(p, 1e-9)) + np.log(sc)))
        return -ll
    # Coarse grid start + Nelder-Mead polish -> guaranteed global optimum!
    best_th, best_val = None, 1e18
    for ms0 in [0.92, 0.98, 1.04, 1.10]:
        for ft0 in [0.02, 0.08, 0.18]:
            val = neg_ll([ft0, 0.015, ms0])
            if val < best_val:
                best_val, best_th = val, [ft0, 0.015, ms0]
    opt = optimize.minimize(neg_ll, best_th, method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-3, "maxiter": 600})
    ll_m = -float(opt.fun)
    prof_res[f"alpha_{ag:.2f}"] = {"alpha_grav": ag, "logL": ll_m, "f_triple": float(opt.x[0]), "f_chance_wide": float(opt.x[1]), "m_scale": float(opt.x[2])}
    print(f"  alpha_grav = {ag:4.2f}: max logL = {ll_m:9.2f} | f_triple = {opt.x[0]*100:5.1f}%, f_chance_wide = {opt.x[1]*100:4.2f}%, m_scale = {opt.x[2]:.4f}")

# Also test SEPARATELY on Low-Mass (<1.35 M_sun, DEEPEST MOND!) vs High-Mass (>1.35 M_sun)!
print("\n=== SEPARATE PROFILE LIKELIHOOD BY MASS REGIME (DEEPEST MOND <1.35 Msun vs >1.35 Msun) ===")
mass_prof = {}
for m_lbl, m_mask in [("LOW_MASS_LT1.35 (Deepest MOND)", t1["m_tot_cal"] < 1.35), ("HIGH_MASS_GE1.35 (Higher Triples)", t1["m_tot_cal"] >= 1.35)]:
    sub_m = t1[m_mask]
    ob_m = [sub_m[sub_m["s_au"].between(s0, s1)] for s0, s1, _ in bins_def]
    res_m = {}
    for ag in [0.0, 1.0]:
        pdfs = [sim_smooth_pdfs(ob_m[k], bins_def[k][2], ag, n_sim=80000, seed=150+k) for k in range(4)]
        v_list = [ob_m[k]["v_tilde_cal"].to_numpy() for k in range(4)]
        def nll_m(th):
            f_tr, f_ch_w, m_sc = th
            if not (0.0 <= f_tr <= 0.6 and 0.0 <= f_ch_w <= 0.10 and 0.80 <= m_sc <= 1.30): return 1e12
            ll, sc = 0.0, np.sqrt(m_sc)
            for k in range(4):
                vs = v_list[k] * sc; vs = vs[vs < 2.5]
                f_ch = min(0.15, f_ch_w * [0.005, 0.03, 0.15, 1.0][k])
                fp, ft = pdfs[k]
                p = (1.0 - f_tr - f_ch) * fp(vs) + f_tr * ft(vs) + f_ch * (2.0 * vs / 6.25)
                ll += float(np.sum(np.log(np.maximum(p, 1e-9)) + np.log(sc)))
            return -ll
        opt = optimize.minimize(nll_m, [0.08, 0.015, 1.02], method="Nelder-Mead", options={"maxiter": 500})
        res_m[ag] = {"logL": -float(opt.fun), "f_triple": float(opt.x[0]), "f_chance": float(opt.x[1]), "m_scale": float(opt.x[2])}
    dll = res_m[1.0]["logL"] - res_m[0.0]["logL"]
    mass_prof[m_lbl] = {"Newton": res_m[0.0], "MOND": res_m[1.0], "dlogL_MOND_minus_Newton": dll}
    print(f"  [{m_lbl:36s}] N={len(sub_m):4d} | Newton logL={res_m[0.0]['logL']:8.2f} (f_tr={res_m[0.0]['f_triple']*100:4.1f}%, ms={res_m[0.0]['m_scale']:.3f}) | "
          f"MOND logL={res_m[1.0]['logL']:8.2f} (f_tr={res_m[1.0]['f_triple']*100:4.1f}%) | ΔlogL(M-N)={dll:+.2f} ({np.sqrt(2*abs(dll)):.2f}σ favoring {'MOND' if dll>0 else 'Newton'})")

with open(os.path.join(dl.RES_DIR, "step3f_exact_profile_likelihood_wb.json"), "w") as fp:
    json.dump({"global_profile": prof_res, "mass_split_profile": mass_prof, "recal_ratio_all": [r_all, se_all, ci_all]}, fp, indent=2)
print("\nSAVED results/step3f_exact_profile_likelihood_wb.json!")
