import os
import numpy as np
import pandas as pd
from scipy import stats, optimize
import sys
sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\scripts")
from gaia_cdn_fast import fetch_ids_fast

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"

targets = [
    2552928187080872832, # van Maanen's Star
    174489098011145216,  # AW Per (VIM Cepheid)
    484349582303865088,  # PAIR_M1 Flagship primary (70.5 pc, m2=7.16)
    484349376140894592,  # PAIR_M1 Flagship secondary
]
cols_ep = [
    "source_id", "transit_id", "obs_time_tcb", "scan_pos_angle", "parallax_factor_al",
    "centroid_pos_al", "centroid_pos_error_al", "used_by_agis_al", "multipeak", "blended", "g_mag",
    "colour_factor_al", "agis_source_excess_noise"
]
print("Fetching EpochAstrometryGoldenSample for van Maanen's Star, AW Per, & PAIR_M1 flagship (both components)...")
ep = fetch_ids_fast("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample", targets, columns=cols_ep, max_workers=4)
print(f"Fetched {len(ep)} transit rows total! Per source:", ep["source_id"].value_counts().to_dict())
ep.to_parquet(os.path.join(DATA, "golden_epoch_4flagships.parquet"))

# Helper: flatten CCD array columns inside each transit row OR compute per-transit weighted average!
def flatten_obs(df_src, only_agis=True, exclude_blended=False):
    rows = []
    for _, r in df_src.iterrows():
        t_arr = np.atleast_1d(r["obs_time_tcb"])
        psi_arr = np.atleast_1d(r["scan_pos_angle"])
        pf_arr = np.atleast_1d(r["parallax_factor_al"])
        pos_arr = np.atleast_1d(r["centroid_pos_al"])
        err_arr = np.atleast_1d(r["centroid_pos_error_al"])
        used_arr = np.atleast_1d(r["used_by_agis_al"])
        bl_arr = np.atleast_1d(r["blended"]) if r["blended"] is not None else np.zeros(len(pos_arr), dtype=bool)
        mp_arr = np.atleast_1d(r["multipeak"]) if r["multipeak"] is not None else np.zeros(len(pos_arr))
        g_arr = np.atleast_1d(r["g_mag"]) if r["g_mag"] is not None else np.full(len(pos_arr), np.nan)
        n = len(pos_arr)
        # Broadcast scalar transit properties if needed
        def bcast(a): return a if len(a) == n else np.full(n, a[0])
        t_arr, psi_arr, pf_arr, err_arr, used_arr, bl_arr, mp_arr, g_arr = map(bcast, [t_arr, psi_arr, pf_arr, err_arr, used_arr, bl_arr, mp_arr, g_arr])
        for k in range(n):
            if not (np.isfinite(pos_arr[k]) and np.isfinite(err_arr[k]) and err_arr[k] > 0 and np.isfinite(t_arr[k])):
                continue
            if only_agis and not bool(used_arr[k]):
                continue
            if exclude_blended and (bool(bl_arr[k]) or (np.isfinite(mp_arr[k]) and mp_arr[k] > 0)):
                continue
            rows.append({
                "transit_id": r["transit_id"], "t_raw": float(t_arr[k]),
                "psi_deg": float(psi_arr[k]), "pf": float(pf_arr[k]),
                "y": float(pos_arr[k]), "err": float(err_arr[k]),
                "blended": bool(bl_arr[k]), "multipeak": float(mp_arr[k]) if np.isfinite(mp_arr[k]) else 0.0,
                "g_mag": float(g_arr[k]) if np.isfinite(g_arr[k]) else np.nan
            })
    d = pd.DataFrame(rows)
    if len(d) == 0:
        return d
    # Check time units! Gaia DR4 obs_time_tcb is typically BJD-2455197.5 (days) or Julian years or ns!
    t_span = d["t_raw"].max() - d["t_raw"].min()
    if t_span > 1e12: # nanoseconds!
        d["t_yr"] = (d["t_raw"] - d["t_raw"].median()) / (365.25 * 86400.0 * 1e9)
        d["t_day"] = (d["t_raw"] - d["t_raw"].min()) / (86400.0 * 1e9)
    elif t_span > 500: # days! (5.5 yr ~ 2000 days!)
        # Gaia DR4 ref epoch 2017.5 = JD 2457936.875 -> BJD - 2455197.5 = 2739.375 days!
        d["t_yr"] = (d["t_raw"] - 2739.375) / 365.25
        d["t_day"] = d["t_raw"]
    else: # years!
        d["t_yr"] = d["t_raw"] - 2017.5 if d["t_raw"].median() > 1900 else d["t_raw"]
        d["t_day"] = d["t_yr"] * 365.25
    # Check scan_pos_angle units (deg vs rad)!
    if d["psi_deg"].abs().max() <= 7.0:
        d["psi_rad"] = d["psi_deg"]
    else:
        d["psi_rad"] = np.deg2rad(d["psi_deg"])
    return d

def wls_fit(X, y, err):
    w = 1.0 / (err**2)
    XtW = X.T * w
    cov = np.linalg.inv(XtW @ X)
    beta = cov @ (XtW @ y)
    res = y - X @ beta
    chi2 = float(np.sum(w * res**2))
    dof = len(y) - X.shape[1]
    se = np.sqrt(np.diag(cov))
    # BIC using Gaussian log-likelihood: chi2 + k * ln(N)
    bic = chi2 + X.shape[1] * np.log(len(y))
    return beta, se, chi2, dof, bic, res

def build_poly_design(d, order=1):
    # Gaia AL convention: delta_eta = dRA* sin(psi) + dDec cos(psi) + plx * pf + ...
    s = np.sin(d["psi_rad"].values)
    c = np.cos(d["psi_rad"].values)
    pf = d["pf"].values
    t = d["t_yr"].values
    cols = [s, c, pf, s*t, c*t] # 5p: dRA, dDec, plx, pmRA, pmDec
    if order >= 2:
        cols += [0.5*s*t**2, 0.5*c*t**2] # +2p: acc_ra, acc_dec
    if order >= 3:
        cols += [(1.0/6.0)*s*t**3, (1.0/6.0)*c*t**3] # +2p: jerk_ra, jerk_dec
    return np.column_stack(cols)

def solve_kepler(M, e):
    E = M.copy()
    for _ in range(10):
        E = E - (E - e*np.sin(E) - M) / (1.0 - e*np.cos(E))
    return E

# =====================================================================================
# 1. VAN MAANEN'S STAR (2552928187080872832): CLAUDE (b2) & CODEX (2) RAW EPOCH REFIT!
# =====================================================================================
print("\n" + "="*85)
print("1. VAN MAANEN'S STAR (2552928187080872832): RAW GAIA DR4 EPOCH ASTROMETRY REFIT!")
print("="*85)
vm_all = flatten_obs(ep[ep["source_id"] == 2552928187080872832], only_agis=True)
vm_raw = flatten_obs(ep[ep["source_id"] == 2552928187080872832], only_agis=False)
print(f"van Maanen's Star CCD obs: total={len(vm_raw)}, used_by_agis_al={len(vm_all)}, unique transits={vm_all['transit_id'].nunique()}")
print(f"  t_raw range: [{vm_all['t_raw'].min():.2f}, {vm_all['t_raw'].max():.2f}], span t_yr={vm_all['t_yr'].max()-vm_all['t_yr'].min():.3f} yr")
print(f"  y (centroid_pos_al) range: [{vm_all['y'].min():.2f}, {vm_all['y'].max():.2f}] mas, med err={vm_all['err'].median():.4f} mas")
print(f"  blended frac={vm_all['blended'].mean():.3f}, multipeak>0 frac={(vm_all['multipeak']>0).mean():.3f}")

# Fit 5p, 7p, 9p on AGIS-used observations!
for name, order in [("5p (linear)", 1), ("7p (accel)", 2), ("9p (accel+jerk)", 3)]:
    X = build_poly_design(vm_all, order=order)
    b, se, chi2, dof, bic, res = wls_fit(X, vm_all["y"].values, vm_all["err"].values)
    rms = np.sqrt(np.mean(res**2))
    print(f"  [{name:16s}] chi2={chi2:8.1f}, dof={dof}, chi2_dof={chi2/dof:.3f}, BIC={bic:8.1f}, RMS={rms:.4f} mas")
    print(f"     plx={b[2]:.4f}±{se[2]:.4f}, pm=({b[3]:+.4f}±{se[3]:.4f}, {b[4]:+.4f}±{se[4]:.4f})")
    if order >= 2:
        an = np.hypot(b[5], b[6])
        print(f"     accel=({b[5]:+.5f}±{se[5]:.5f}, {b[6]:+.5f}±{se[6]:.5f}) |a|={an:.5f} mas/yr^2")
    if order >= 3:
        print(f"     jerk =({b[7]:+.5f}±{se[7]:.5f}, {b[8]:+.5f}±{se[8]:.5f}) mas/yr^3")

# Check per-transit residual outliers (>5 sigma in 7p fit!) — could a background star crossing explain everything?!
X7 = build_poly_design(vm_all, order=2)
b7, se7, chi2_7, dof_7, bic_7, res7 = wls_fit(X7, vm_all["y"].values, vm_all["err"].values)
vm_all["res7"] = res7
vm_all["z7"] = res7 / vm_all["err"]
tr_grp = vm_all.groupby("transit_id").agg(t_yr=("t_yr","mean"), n_ccd=("y","count"), med_res=("res7","median"), max_z=("z7", lambda x: np.max(np.abs(x))), blended=("blended","any"), mp=("multipeak","max"))
print(f"\n  van Maanen's Star top 10 worst residual transits (out of {len(tr_grp)} transits):")
print(tr_grp.sort_values("max_z", ascending=False).head(10).to_string())

# Also fit 7p + Keplerian at FIXED NSS period P=6.238435d, e=0.684913, T0=1.898213 (linear in Thiele-Innes A,B,F,G!) AND profile over T0!
P_nss = 6.238435
e_nss = 0.684913
t_d = vm_all["t_day"].values
s_psi = np.sin(vm_all["psi_rad"].values)
c_psi = np.cos(vm_all["psi_rad"].values)
best_bic_kep = 1e18
best_kep_info = None
for order, lbl_o in [(1, "5p+Kep(6.238d)"), (2, "7p+Kep(6.238d)"), (3, "9p+Kep(6.238d)")]:
    X_base = build_poly_design(vm_all, order=order)
    best_c2 = 1e18
    best_b = None
    best_phase = 0.0
    for phase in np.linspace(0, P_nss, 40, endpoint=False):
        M = 2*np.pi * ((t_d - phase) / P_nss)
        E = solve_kepler(M, e_nss)
        X_orb = np.cos(E) - e_nss
        Y_orb = np.sqrt(1 - e_nss**2) * np.sin(E)
        # AL projection: (B*X + G*Y)*sin(psi) + (A*X + F*Y)*cos(psi)
        X_k = np.column_stack([X_base, X_orb*c_psi, X_orb*s_psi, Y_orb*c_psi, Y_orb*s_psi])
        b, se, c2, dof, bic, res = wls_fit(X_k, vm_all["y"].values, vm_all["err"].values)
        if c2 < best_c2:
            best_c2 = c2; best_b = (b, se, c2, dof, bic, res); best_phase = phase
    b, se, c2, dof, bic, res = best_b
    # Note: 3 extra nonlinear params (P, e, T0) -> add 3*ln(N) to BIC!
    bic_full = c2 + (X_base.shape[1] + 7) * np.log(len(vm_all))
    A, B, F, G = b[-4], b[-3], b[-2], b[-1]
    a0 = np.sqrt(0.5*(A**2+B**2+F**2+G**2 + np.sqrt(max(0,(A**2+B**2+F**2+G**2)**2 - 4*(A*G-B*F)**2))))
    acc_str = f"accel=({b[5]:+.4f}, {b[6]:+.4f}) |a|={np.hypot(b[5],b[6]):.4f}" if order >= 2 else ""
    print(f"  [{lbl_o:16s}] chi2={c2:8.1f}, chi2_dof={c2/dof:.3f}, BIC_full={bic_full:8.1f} (dBIC vs 7p={bic_full-bic_7:+.1f}), a0={a0:.4f} mas {acc_str}")

# 5-fold contiguous time-block out-of-sample CV comparing 5p, 7p, 9p, 7p+Kep(6.238d)!
print("\n  --- CODEX (2) 5-FOLD CONTIGUOUS TIME-BLOCK OUT-OF-SAMPLE CV (van Maanen's Star) ---")
tr_sorted = sorted(vm_all["transit_id"].unique(), key=lambda tid: vm_all.loc[vm_all["transit_id"]==tid, "t_yr"].mean())
folds = np.array_split(tr_sorted, 5)
cv_res = {k: [] for k in ["5p", "7p", "9p", "7p+Kep(6.238d)"]}
for f_i, val_tids in enumerate(folds):
    val_m = vm_all["transit_id"].isin(val_tids).values
    tr_m = ~val_m
    y_tr, e_tr = vm_all["y"].values[tr_m], vm_all["err"].values[tr_m]
    y_va, e_va = vm_all["y"].values[val_m], vm_all["err"].values[val_m]
    for nm, ord_i in [("5p", 1), ("7p", 2), ("9p", 3)]:
        X_all = build_poly_design(vm_all, order=ord_i)
        b, *_ = wls_fit(X_all[tr_m], y_tr, e_tr)
        pred = X_all[val_m] @ b
        cv_res[nm].append(float(np.mean(((y_va - pred)/e_va)**2)))
    # 7p+Kep with T0 tuned strictly on train fold!
    X_base = build_poly_design(vm_all, order=2)
    best_tr = 1e18; best_va = np.nan
    for phase in np.linspace(0, P_nss, 24, endpoint=False):
        M = 2*np.pi * ((t_d - phase) / P_nss)
        E = solve_kepler(M, e_nss)
        Xo = np.cos(E) - e_nss; Yo = np.sqrt(1 - e_nss**2) * np.sin(E)
        Xk = np.column_stack([X_base, Xo*c_psi, Xo*s_psi, Yo*c_psi, Yo*s_psi])
        b, _, c2_tr, *_ = wls_fit(Xk[tr_m], y_tr, e_tr)
        if c2_tr < best_tr:
            best_tr = c2_tr
            best_va = float(np.mean(((y_va - Xk[val_m] @ b)/e_va)**2))
    cv_res["7p+Kep(6.238d)"].append(best_va)
for nm, vals in cv_res.items():
    print(f"    {nm:16s}: mean OOS reduced chi2 = {np.mean(vals):8.3f} (per fold: {[round(v,2) for v in vals]})")

# =====================================================================================
# 2. AW PER (174489098011145216): CLAUDE (d1) SPLIT-HALF VIM DIRECTION & PARALLAX REFIT!
# =====================================================================================
print("\n" + "="*85)
print("2. AW PER (174489098011145216): CLAUDE (d1) SPLIT-HALF VIM DIRECTION & PARALLAX REFIT!")
print("="*85)
aw = flatten_obs(ep[ep["source_id"] == 174489098011145216], only_agis=True)
aw = aw[aw["g_mag"].notna()].copy()
print(f"AW Per CCD obs with g_mag: N={len(aw)}, unique transits={aw['transit_id'].nunique()}, G range=[{aw['g_mag'].min():.3f}, {aw['g_mag'].max():.3f}]")
if len(aw) > 40:
    g0 = np.median(aw["g_mag"].values)
    # VIM flux factor: f_vim = (F0 / F(t)) - 1 = 10^(0.4*(G(t) - G0)) - 1
    aw["f_vim"] = 10.0**(0.4 * (aw["g_mag"].values - g0)) - 1.0
    def fit_vim(df_sub, label):
        s = np.sin(df_sub["psi_rad"].values); c = np.cos(df_sub["psi_rad"].values)
        pf = df_sub["pf"].values; t = df_sub["t_yr"].values; fv = df_sub["f_vim"].values
        X5 = np.column_stack([s, c, pf, s*t, c*t])
        Xv = np.column_stack([s, c, pf, s*t, c*t, s*fv, c*fv])
        b5, se5, c5, d5, bic5, _ = wls_fit(X5, df_sub["y"].values, df_sub["err"].values)
        bv, sev, cv, dv, bicv, _ = wls_fit(Xv, df_sub["y"].values, df_sub["err"].values)
        D_ra, D_dec = bv[5], bv[6]
        D_norm = np.hypot(D_ra, D_dec)
        pa_deg = np.rad2deg(np.arctan2(D_ra, D_dec)) % 360.0
        print(f"  [{label:16s}] N={len(df_sub):4d}: 5p plx={b5[2]:.4f}±{se5[2]:.4f} (chi2/dof={c5/d5:.2f}) | VIM plx={bv[2]:.4f}±{sev[2]:.4f} (chi2/dof={cv/dv:.2f}) | dplx={(bv[2]-b5[2])*1000:+.1f} uas | D=({D_ra:+.3f},{D_dec:+.3f}) |D|={D_norm:.3f} mas, PA={pa_deg:.1f} deg, dBIC={bicv-bic5:+.1f}")
        return D_ra, D_dec, bv[2] - b5[2]
    d_full = fit_vim(aw, "FULL 66m")
    t_mid = np.median(aw["t_yr"].values)
    d_h1 = fit_vim(aw[aw["t_yr"] <= t_mid], "FIRST HALF 33m")
    d_h2 = fit_vim(aw[aw["t_yr"] > t_mid], "SECOND HALF 33m")
    cos_dpa = (d_h1[0]*d_h2[0] + d_h1[1]*d_h2[1]) / (np.hypot(d_h1[0], d_h1[1]) * np.hypot(d_h2[0], d_h2[1]))
    print(f"  >>> CLAUDE (d1) SPLIT-HALF VIM STABILITY: cos(Delta PA) = {cos_dpa:+.4f} (1.0 = real companion, 0.0 = artifact!)")

# =====================================================================================
# 3. PAIR_M1 FLAGSHIP (484349582303865088 & 484349376140894592): CODEX (1) UNBLENDED vs BLENDED REFIT!
# =====================================================================================
print("\n" + "="*85)
print("3. PAIR_M1 FLAGSHIP (70.5 pc, m2=7.16 M_sun): CODEX (1) UNBLENDED vs BLENDED EPOCH REFIT!")
print("="*85)
for lbl, sid in [("PRIMARY (484349582303865088, G=8.79)", 484349582303865088), ("SECONDARY (484349376140894592, G=11.53)", 484349376140894592)]:
    d_all = flatten_obs(ep[ep["source_id"] == sid], only_agis=True, exclude_blended=False)
    d_unb = flatten_obs(ep[ep["source_id"] == sid], only_agis=True, exclude_blended=True)
    d_bld = d_all[d_all["blended"] | (d_all["multipeak"] > 0)]
    print(f"\n--- {lbl} ---")
    print(f"  AGIS obs: ALL={len(d_all)} ({d_all['transit_id'].nunique()} tr) | UNBLENDED={len(d_unb)} ({d_unb['transit_id'].nunique() if len(d_unb)>0 else 0} tr) | BLENDED/MP={len(d_bld)} ({d_bld['transit_id'].nunique() if len(d_bld)>0 else 0} tr)")
    for sub_lbl, df_s in [("ALL AGIS", d_all), ("UNBLENDED ONLY", d_unb), ("BLENDED ONLY", d_bld)]:
        if len(df_s) >= 25 and df_s["transit_id"].nunique() >= 6:
            X5 = build_poly_design(df_s, order=1)
            X7 = build_poly_design(df_s, order=2)
            b5, se5, c5, d5, bic5, _ = wls_fit(X5, df_s["y"].values, df_s["err"].values)
            b7, se7, c7, d7, bic7, _ = wls_fit(X7, df_s["y"].values, df_s["err"].values)
            an = np.hypot(b7[5], b7[6])
            an_e = np.hypot(se7[5], se7[6])
            print(f"    [{sub_lbl:15s}] N={len(df_s):4d}: plx={b7[2]:.3f}±{se7[2]:.3f} | accel=({b7[5]:+.3f}±{se7[5]:.3f}, {b7[6]:+.3f}±{se7[6]:.3f}) |a|={an:.3f}±{an_e:.3f} mas/yr^2 | 5p chi2/dof={c5/d5:.2f} -> 7p chi2/dof={c7/d7:.2f} (dBIC={bic7-bic5:+.1f})")
        else:
            print(f"    [{sub_lbl:15s}] N={len(df_s):4d} (too few transits for 7p fit!)")
