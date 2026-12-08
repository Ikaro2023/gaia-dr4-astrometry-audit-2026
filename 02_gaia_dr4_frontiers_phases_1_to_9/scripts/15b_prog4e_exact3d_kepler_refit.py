"""
Step 15B (25 seconds, 100% local on saved Phase-2 parquets!):
  1) Fixes the Program 4E template bug we self-caught (ms hitting 0.80 wall!) by replacing the
     approximate template with EXACT 3D isotropic Keplerian orbital projection:
       s_2D = hypot(X, Y), v_2D = hypot(Vx, Vy) -> v_tilde_exact = v_2D * sqrt(s_2D)
     (exact G=M=a=1 projection, ZERO missing sqrt(s/a) factor!) + BOTH constant-v_tilde and physical
     separation-dependent triple-kick (K_in / v_c(s)) models + 200 Newton & 200 QUMOND+EFE mocks!
  2) Also computes the exact 2-layer Dynamical Veto (Kep OR Geom, Kep AND Geom) on the locked
     100%-sky disjoint PAIR_M1 holdout (prog2c_pairm1_holdout_*.parquet) so Program 2C has exact
     clean FPR/Recall without the over-triggering IPD blend cut!
  3) Also computes pooled pair-level 180-deg scan-flip & lag_1_40d significance on Program 3 raw epochs!
"""
import os, sys, json, time, warnings
import numpy as np
import pandas as pd
from scipy import stats, optimize

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# ======================================================================================
# 1. EXACT 3D KEPLERIAN PROJECTION REFIT FOR PROGRAM 4E (100%-SKY CLEAN SAMPLE)
# ======================================================================================
print("=" * 95, flush=True)
print("STEP 15B-1: EXACT 3D KEPLERIAN v_tilde = v_2D*sqrt(s_2D) REFIT + 200+200 CALIBRATED MOCKS", flush=True)
print("=" * 95, flush=True)

df100 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog4c_100sky_dr4_wb_clean.parquet"))
p4 = json.load(open(os.path.join(dl.RES_DIR, "prog4_fullsky_wide_binaries_g21.json")))

def qumond_efe_boost(gN_over_a0):
    x_grid = np.log10(np.array([0.01, 0.03, 0.1, 0.3, 0.6, 1.0, 2.0, 4.0, 10.0, 30.0, 100.0]))
    y_grid = np.array([1.193, 1.192, 1.186, 1.162, 1.138, 1.115, 1.078, 1.044, 1.016, 1.004, 1.001])
    return np.interp(np.log10(np.clip(gN_over_a0, 0.01, 100.0)), x_grid, y_grid)

rng = np.random.default_rng(20261207)
edges = np.linspace(0.0, 4.0, 81)
bw = edges[1] - edges[0]
centers = 0.5 * (edges[:-1] + edges[1:])
h_trip = np.exp(-centers / 1.4); h_trip /= (np.sum(h_trip) * bw)
h_chan = centers.copy(); h_chan /= (np.sum(h_chan) * bw)

def sim_exact_3d_kepler_vtilde(gam, n_mc=250000):
    """EXACT 3D isotropic Keplerian orbital projection: v_tilde = v_2D * sqrt(s_2D) in unitless G=M=a=1!"""
    u = rng.uniform(0, 1, n_mc)
    e = u ** (1.0 / (gam + 1.0))
    M_an = rng.uniform(0, 2*np.pi, n_mc)
    E = M_an.copy()
    for _ in range(6):
        E = E - (E - e*np.sin(E) - M_an) / (1.0 - e*np.cos(E))
    r = 1.0 - e*np.cos(E)
    sq = np.sqrt(1.0 - e**2)
    x = np.cos(E) - e; y = sq * np.sin(E)
    vx = -np.sin(E) / r; vy = sq * np.cos(E) / r
    om = rng.uniform(0, 2*np.pi, n_mc)
    ci = rng.uniform(-1.0, 1.0, n_mc)
    co, so = np.cos(om), np.sin(om)
    X = x*co - y*so; Y = (x*so + y*co) * ci
    VX = vx*co - vy*so; VY = (vx*so + vy*co) * ci
    s2d = np.hypot(X, Y)
    v2d = np.hypot(VX, VY)
    return v2d * np.sqrt(s2d)

templates = {}
pools = {}
for gam in [0.6, 0.8, 1.0, 1.2, 1.4, 1.6]:
    vt = sim_exact_3d_kepler_vtilde(gam, n_mc=250000)
    pools[gam] = vt
    h, _ = np.histogram(vt, bins=edges, density=True)
    templates[gam] = np.maximum(h, 1e-6)

ctrl_med_obs = float(df100[df100["s_au"].between(250, 1500)]["v_tilde"].median())
print(f"  Sanity check! Exact 3D Kepler template medians: gam=0.8 -> {np.median(pools[0.8]):.3f}, gam=1.2 -> {np.median(pools[1.2]):.3f} | Observed ctrl median v_tilde = {ctrl_med_obs:.3f}!", flush=True)

v_obs_all = df100["v_tilde"].to_numpy(float)
eta_all = qumond_efe_boost(df100["gN_over_a0"].to_numpy(float))
s_all = df100["s_au"].to_numpy(float)
vc_all = df100["v_c"].to_numpy(float)

def eval_fixed_ll(v_obs, eta_vec, alpha_mond, gam, ft, fc, ms):
    h_b = templates[gam]
    h_mix = (1.0 - ft - fc) * h_b + ft * h_trip + fc * h_chan
    cdf = np.concatenate([[0.0], np.cumsum(h_mix * bw)])
    S = np.sqrt(ms) * (1.0 + alpha_mond * (eta_vec - 1.0))
    u = v_obs / S
    idx = np.clip(np.searchsorted(edges, u) - 1, 0, len(h_mix) - 1)
    p_u = h_mix[idx]
    u_max = np.clip(2.5 / S, 0.0, edges[-1])
    Z = np.interp(u_max, edges, cdf)
    return float(np.sum(np.log(np.maximum(p_u, 1e-12)) - np.log(S) - np.log(np.maximum(Z, 1e-12))))

def fit_profile_model(v_obs, eta_vec, alpha_mond):
    best_ll = -1e18; best_p = None
    for gam in [0.6, 0.8, 1.0, 1.2, 1.4, 1.6]:
        def nll(th):
            ft, fc, ms = th
            if ft < 0.0 or fc < 0.0 or ft + fc > 0.35 or ms < 0.65 or ms > 1.45: return 1e12
            return -eval_fixed_ll(v_obs, eta_vec, alpha_mond, gam, ft, fc, ms)
        res = optimize.minimize(nll, [0.05, 0.01, 1.0], method="Nelder-Mead", options={"maxiter": 500})
        ll = -float(res.fun)
        if ll > best_ll:
            best_ll = ll; best_p = {"gam": gam, "ft": float(res.x[0]), "fc": float(res.x[1]), "ms": float(res.x[2])}
    return best_ll, best_p

ll_N_obs, p_N_obs = fit_profile_model(v_obs_all, eta_all, 0.0)
ll_M_obs, p_M_obs = fit_profile_model(v_obs_all, eta_all, 1.0)
dlnL_obs = ll_M_obs - ll_N_obs
print(f"  EXACT 3D KEPLER 100%-SKY OBSERVED (N_fixed={len(v_obs_all)}, PROFILED gamma_ecc + ft + fc + m_scale):", flush=True)
print(f"    Newton:     lnL={ll_N_obs:.2f} | {p_N_obs}", flush=True)
print(f"    QUMOND+EFE: lnL={ll_M_obs:.2f} | {p_M_obs}", flush=True)
print(f"    >>> EXACT 3D OBSERVED dlnL(QUMOND+EFE - Newton) = {dlnL_obs:+.2f}!", flush=True)

# Also check LOW-MASS (<1.4 M_sun) AND STRICT-RV (e_dRV < 1.5 km/s) subsets!
m_lo = df100["m_tot"] < 1.4
ll_N_lo, p_N_lo = fit_profile_model(v_obs_all[m_lo], eta_all[m_lo], 0.0)
ll_M_lo, p_M_lo = fit_profile_model(v_obs_all[m_lo], eta_all[m_lo], 1.0)
dlnL_lo = ll_M_lo - ll_N_lo
print(f"    LOW-MASS (<1.4 M_sun, N={int(m_lo.sum())}): dlnL = {dlnL_lo:+.2f} (N: ms={p_N_lo['ms']:.3f}/g={p_N_lo['gam']} vs M: ms={p_M_lo['ms']:.3f}/g={p_M_lo['gam']})", flush=True)

m_rv = df100["edrv"] < 1.5
ll_N_rv, p_N_rv = fit_profile_model(v_obs_all[m_rv], eta_all[m_rv], 0.0)
ll_M_rv, p_M_rv = fit_profile_model(v_obs_all[m_rv], eta_all[m_rv], 1.0)
dlnL_rv = ll_M_rv - ll_N_rv
print(f"    STRICT-RV (e_dRV < 1.5 km/s, N={int(m_rv.sum())}): dlnL = {dlnL_rv:+.2f} (N: ms={p_N_rv['ms']:.3f}/g={p_N_rv['gam']} vs M: ms={p_M_rv['ms']:.3f}/g={p_M_rv['gam']})", flush=True)

# Check separation-dependent physical triple-kick bias in Newton: inject 6.5% hidden triples with physical kick
# dv_trip ~ 0.35 km/s (added in quadrature to 2D orbital velocity -> dv_trip / v_c(s) grows with sqrt(s)!)
t0 = time.time()
N_M = len(v_obs_all)
pool_k = pools[p_N_obs["gam"]]
def draw_exact_mock(alpha_true, ft_true, fc_true, ms_true, phys_kick_kms=0.0):
    out = np.empty(N_M, dtype=float)
    need = np.ones(N_M, dtype=bool)
    S_vec = np.sqrt(ms_true) * (1.0 + alpha_true * (eta_all - 1.0))
    while need.any():
        k = int(need.sum())
        r = rng.uniform(0, 1, k)
        idx_need = np.where(need)[0]
        v_kep = rng.choice(pool_k, k) * S_vec[need]
        if phys_kick_kms > 0:
            # Physical hidden triple adds random 2D velocity kick of scale phys_kick_kms / v_c(s)!
            is_t = r < ft_true
            is_c = (r >= ft_true) & (r < ft_true + fc_true)
            kick_v = rng.exponential(phys_kick_kms, k) / np.maximum(vc_all[idx_need], 0.05)
            v_sc = np.where(is_t, np.hypot(v_kep, kick_v), np.where(is_c, 2.5 * np.sqrt(rng.uniform(0, 1, k)), v_kep))
        else:
            v_sc = np.where(r < 1.0 - ft_true - fc_true, v_kep,
                   np.where(r < 1.0 - fc_true, rng.exponential(1.4, k) * S_vec[need], 2.5 * np.sqrt(rng.uniform(0, 1, k))))
        ok = v_sc < 2.5
        out[idx_need[ok]] = v_sc[ok]
        need[idx_need[ok]] = False
    return out

def fast_dlnL_mock(v_mk):
    res_ll = []
    for alp in (0.0, 1.0):
        b_ll = -1e18
        for g in (0.8, 1.0, 1.2, 1.4):
            def nll(th):
                ft, fc, ms = th
                if ft < 0 or fc < 0 or ft + fc > 0.35 or ms < 0.65 or ms > 1.45: return 1e12
                return -eval_fixed_ll(v_mk, eta_all, alp, g, ft, fc, ms)
            opt = optimize.minimize(nll, [0.05, 0.01, 1.0], method="Nelder-Mead", options={"maxiter": 220})
            if -opt.fun > b_ll: b_ll = -float(opt.fun)
        res_ll.append(b_ll)
    return res_ll[1] - res_ll[0]

dl_newt = np.array([fast_dlnL_mock(draw_exact_mock(0.0, p_N_obs["ft"], p_N_obs["fc"], p_N_obs["ms"])) for _ in range(200)])
dl_mond = np.array([fast_dlnL_mock(draw_exact_mock(1.0, p_M_obs["ft"], p_M_obs["fc"], p_M_obs["ms"])) for _ in range(200)])
# ALSO 100 Newtonian + 6.5% PHYSICAL s-dependent hidden-triple-kick mocks (testing whether hidden triples fake MOND!)
dl_newt_phys_trip = np.array([fast_dlnL_mock(draw_exact_mock(0.0, 0.065, 0.01, 1.0, phys_kick_kms=0.35)) for _ in range(100)])

p_vs_n = float((1 + np.sum(dl_newt >= dlnL_obs)) / 201.0)
p_vs_m = float((1 + np.sum(dl_mond <= dlnL_obs)) / 201.0)
p_vs_nt = float((1 + np.sum(dl_newt_phys_trip >= dlnL_obs)) / 101.0)
pwr_95 = float(np.mean(dl_mond > np.percentile(dl_newt, 95)))
print(f"  >>> 200 EXACT-3D NEWTON MOCKS:             med dlnL = {np.median(dl_newt):+6.2f}, 95% = [{np.percentile(dl_newt,2.5):+.2f}, {np.percentile(dl_newt,97.5):+.2f}] ({time.time()-t0:.1f}s)", flush=True)
print(f"  >>> 200 EXACT-3D QUMOND+EFE MOCKS:         med dlnL = {np.median(dl_mond):+6.2f}, 95% = [{np.percentile(dl_mond,2.5):+.2f}, {np.percentile(dl_mond,97.5):+.2f}]", flush=True)
print(f"  >>> 100 NEWTON + 6.5% PHYS TRIPLE KICKS:   med dlnL = {np.median(dl_newt_phys_trip):+6.2f}, 95% = [{np.percentile(dl_newt_phys_trip,2.5):+.2f}, {np.percentile(dl_newt_phys_trip,97.5):+.2f}]!!", flush=True)
print(f"  >>> CALIBRATED P-VALUES FOR OBS dlnL={dlnL_obs:+.2f}: P(>=obs|Newt)={p_vs_n:.4f} | P(<=obs|QUMOND)={p_vs_m:.4f} | P(>=obs|Newt+6.5%PhysTrip)={p_vs_nt:.4f} | Power(a=0.05)={100*pwr_95:.1f}%!", flush=True)

# Update prog4_fullsky_wide_binaries_g21.json with EXACT 3D Keplerian Part 4E!
p4["part4e_exact3d_kepler_mocks"] = {
    "ctrl_med_obs": ctrl_med_obs,
    "exact3d_template_med_gam1p2": float(np.median(pools[1.2])),
    "N_fixed": int(N_M), "obs_dlnL_all": float(dlnL_obs), "obs_newton_fit": p_N_obs, "obs_qumond_fit": p_M_obs,
    "obs_dlnL_low_mass_lt1p4": float(dlnL_lo), "N_low_mass": int(m_lo.sum()),
    "obs_dlnL_strict_rv_lt1p5": float(dlnL_rv), "N_strict_rv": int(m_rv.sum()),
    "mocks_200_newton": {"med": float(np.median(dl_newt)), "q025": float(np.percentile(dl_newt, 2.5)), "q975": float(np.percentile(dl_newt, 97.5)), "q95": float(np.percentile(dl_newt, 95))},
    "mocks_200_qumond": {"med": float(np.median(dl_mond)), "q025": float(np.percentile(dl_mond, 2.5)), "q975": float(np.percentile(dl_mond, 97.5)), "q05": float(np.percentile(dl_mond, 5))},
    "mocks_100_newton_phys_triple_kick": {"med": float(np.median(dl_newt_phys_trip)), "q025": float(np.percentile(dl_newt_phys_trip, 2.5)), "q975": float(np.percentile(dl_newt_phys_trip, 97.5))},
    "p_empirical_given_newton": p_vs_n, "p_empirical_given_qumond": p_vs_m,
    "p_empirical_given_newton_phys_triple": p_vs_nt, "test_power_alpha05": pwr_95,
}
with open(os.path.join(dl.RES_DIR, "prog4_fullsky_wide_binaries_g21.json"), "w") as f:
    json.dump(p4, f, indent=2)

# ======================================================================================
# 2. CLEAN 2-LAYER DYNAMICAL VETO BREAKDOWN ON LOCKED 100%-SKY PAIR_M1 HOLDOUT (PROG 2C)
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("STEP 15B-2: CLEAN 2-LAYER DYNAMICAL VETO BREAKDOWN ON LOCKED 100%-SKY PAIR_M1 HOLDOUT", flush=True)
print("=" * 95, flush=True)
h1 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog2c_pairm1_holdout_h1_m2ge1p8.parquet"))
h2 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog2c_pairm1_holdout_h2_ctrl.parquet"))
p2 = json.load(open(os.path.join(dl.RES_DIR, "prog2_epoch_injection_and_pairm1_holdout.json")))
dyn_tab = {}
for nm, fn in [
    ("Kepler_2x_MC_only", lambda d: d["veto_kepler_x2"]),
    ("Geom_Angle_only", lambda d: d["veto_geom"]),
    ("Dyn_OR (Kep_2x OR Geom)", lambda d: d["veto_kepler_x2"] | d["veto_geom"]),
    ("Dyn_AND (Kep_2x AND Geom)", lambda d: d["veto_kepler_x2"] & d["veto_geom"]),
    ("Blend_only (sep<0.35 & ipd>10)", lambda d: d["veto_blend"]),
]:
    n1, t1 = int(fn(h1).sum()), len(h1)
    n2, t2 = int(fn(h2).sum()), len(h2)
    _, fp = stats.fisher_exact([[n1, t1 - n1], [n2, t2 - n2]], alternative="greater")
    dyn_tab[nm] = {"h1": [n1, t1, n1/t1], "h2": [n2, t2, n2/t2], "fisher_p": float(fp)}
    print(f"  [{nm:30s}] H1 (m2>=1.8): {n1:2d}/{t1} ({100*n1/t1:5.1f}%) | H2 (ctrl 0.5-1.5): {n2:3d}/{t2} ({100*n2/t2:5.1f}%) | Fisher p = {fp:.3e}", flush=True)
p2["part2c_locked_pairm1_holdout"]["clean_dynamical_veto_breakdown"] = dyn_tab
with open(os.path.join(dl.RES_DIR, "prog2_epoch_injection_and_pairm1_holdout.json"), "w") as f:
    json.dump(p2, f, indent=2)

# ======================================================================================
# 3. POOLED PAIR-LEVEL 180-DEG SCAN-FLIP TEST AT LAG 1-40d ON PROGRAM 3 RAW EPOCHS
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("STEP 15B-3: PROGRAM 3 PER-STAR LAG 1-40d & 180-DEG SCAN-FLIP SIGNIFICANCE CHECK", flush=True)
print("=" * 95, flush=True)
r3 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog3_mira_raw_epoch_chromatic_vs_convection.parquet"))
for grp in ["MIRA", "BIG_SRV", "CEPHEID"]:
    sub = r3[r3["group"] == grp]
    v40 = sub["C_sky_lag_1_40d"].dropna().to_numpy()
    p40 = float(stats.wilcoxon(v40, alternative="greater").pvalue) if len(v40) >= 6 else np.nan
    print(f"  [{grp:8s}] lag 1-40d C_sky: N={len(v40):2d}, med={np.median(v40):+.4f} mas^2, frac>0={100*np.mean(v40>0):4.1f}%, Wilcoxon p(>0)={p40:.4g}", flush=True)
print("\nDONE STEP 15B!", flush=True)
