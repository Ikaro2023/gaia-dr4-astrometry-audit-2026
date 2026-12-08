import os
import numpy as np
import pandas as pd
from scipy import stats

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
ep = pd.read_parquet(os.path.join(DATA, "golden_epoch_4flagships.parquet"))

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
        n = len(pos_arr)
        def bcast(a): return a if len(a) == n else np.full(n, a[0])
        t_arr, psi_arr, pf_arr, err_arr, used_arr, bl_arr, mp_arr = map(bcast, [t_arr, psi_arr, pf_arr, err_arr, used_arr, bl_arr, mp_arr])
        for k in range(n):
            if not (np.isfinite(pos_arr[k]) and np.isfinite(err_arr[k]) and err_arr[k] > 0 and np.isfinite(t_arr[k])):
                continue
            if only_agis and not bool(used_arr[k]):
                continue
            if exclude_blended and (bool(bl_arr[k]) or (np.isfinite(mp_arr[k]) and mp_arr[k] > 0)):
                continue
            rows.append({
                "transit_id": r["transit_id"], "t_raw": float(t_arr[k]),
                "psi_raw": float(psi_arr[k]),
                "pf": float(pf_arr[k]), "y": float(pos_arr[k]), "err": float(err_arr[k]),
                "used": bool(used_arr[k]), "blended": bool(bl_arr[k]),
                "multipeak": float(mp_arr[k]) if np.isfinite(mp_arr[k]) else 0.0,
            })
    d = pd.DataFrame(rows)
    if len(d) == 0: return d
    d["psi_rad"] = np.deg2rad(d["psi_raw"]) if d["psi_raw"].abs().max() > 7.0 else d["psi_raw"]
    # Exact Gaia DR4 epoch centering (use median t_raw for clean polynomial orthogonality, check exact shift!)
    d["t_yr"] = (d["t_raw"] - d["t_raw"].median()) / (365.25 * 86400.0 * 1e9)
    return d

def build_poly(d, order=1):
    s = np.sin(d["psi_rad"].values); c = np.cos(d["psi_rad"].values)
    pf = d["pf"].values; t = d["t_yr"].values
    cols = [s, c, pf, s*t, c*t]
    if order >= 2: cols += [0.5*s*t**2, 0.5*c*t**2]
    if order >= 3: cols += [(1.0/6.0)*s*t**3, (1.0/6.0)*c*t**3]
    return np.column_stack(cols)

def wls(X, y, err):
    w = 1.0 / (err**2)
    cov = np.linalg.inv((X.T * w) @ X)
    b = cov @ ((X.T * w) @ y)
    res = y - X @ b
    chi2 = float(np.sum(w * res**2))
    dof = len(y) - X.shape[1]
    return b, np.sqrt(np.diag(cov)), chi2, dof, chi2 + X.shape[1]*np.log(len(y)), res

print("="*85)
print("A. VAN MAANEN'S STAR: CHECKING ALL 850 OBS (INCLUDING 139 EXCLUDED!) + EXACT J2017.5 REF EPOCH")
print("="*85)
vm_all = flatten_obs(ep[ep["source_id"] == 2552928187080872832], only_agis=False)
vm_agis = vm_all[vm_all["used"]].copy()
vm_excl = vm_all[~vm_all["used"]].copy()
print(f"Total={len(vm_all)}, AGIS_used={len(vm_agis)}, Excluded={len(vm_excl)}")
for lbl, sub in [("AGIS_USED (N=711)", vm_agis), ("ALL_OBS (N=850)", vm_all)]:
    X5 = build_poly(sub, 1); X7 = build_poly(sub, 2)
    b5, se5, c5, d5, bic5, r5 = wls(X5, sub["y"].values, sub["err"].values)
    b7, se7, c7, d7, bic7, r7 = wls(X7, sub["y"].values, sub["err"].values)
    pm = np.hypot(b7[3], b7[4])
    vr_ast = -(b7[5]*b7[3] + b7[6]*b7[4]) / (2.05543e-9 * b7[2] * pm**2)
    vr_err = np.hypot(se7[5]*b7[3], se7[6]*b7[4]) / (2.05543e-9 * b7[2] * pm**2)
    print(f"  [{lbl:18s}] 5p: chi2/dof={c5/d5:.3f}, RMS={np.sqrt(np.mean(r5**2)):.4f} | 7p: chi2/dof={c7/d7:.3f}, dBIC={bic7-bic5:+.1f}")
    print(f"    plx={b7[2]:.4f}±{se7[2]:.4f}, pm=({b7[3]:+.4f},{b7[4]:+.4f}), acc=({b7[5]:+.5f}±{se7[5]:.5f}, {b7[6]:+.5f}±{se7[6]:.5f}) |a|={np.hypot(b7[5],b7[6]):.5f}")
    print(f"    Direct raw-epoch kinematic rv_astrom = {vr_ast:+.2f} ± {vr_err:.2f} km/s (vs NSD -12.03±3.43 km/s!)")
# Check residuals of excluded observations relative to the clean 7p fit!
X7_all = build_poly(vm_all, 2)
b7_ag, *_ = wls(build_poly(vm_agis, 2), vm_agis["y"].values, vm_agis["err"].values)
res_ex = vm_all.loc[~vm_all["used"], "y"].values - X7_all[~vm_all["used"].values] @ b7_ag
print(f"  Excluded 139 CCD obs residuals vs clean 7p fit: med={np.median(res_ex):+.3f} mas, IQR=[{np.quantile(res_ex,0.25):+.3f}, {np.quantile(res_ex,0.75):+.3f}], max|res|={np.max(np.abs(res_ex)):.3f} mas, count(|res|>1 mas)={(np.abs(res_ex)>1).sum()}")
# Wait! Check agis_source_excess_noise column!
print("  agis_source_excess_noise unique values:", ep[ep["source_id"]==2552928187080872832]["agis_source_excess_noise"].unique()[:5])

print("\n" + "="*85)
print("B. PAIR_M1 FLAGSHIP (70.5 pc, m2=7.16 M_sun): CODEX (1) UNBLENDED vs BLENDED RAW EPOCH REFIT!!")
print("="*85)
# Pair vector from primary to secondary: earlier we found sep=0.427" (ra_diff, dec_diff)! Let's load pair_m1_all or check exact PA!
for lbl, sid in [("PRIMARY (484349582303865088, G=8.79)", 484349582303865088), ("SECONDARY (484349376140894592, G=11.53)", 484349376140894592)]:
    d_all = flatten_obs(ep[ep["source_id"] == sid], only_agis=True, exclude_blended=False)
    d_raw = flatten_obs(ep[ep["source_id"] == sid], only_agis=False, exclude_blended=False)
    d_unb = d_all[(~d_all["blended"]) & (d_all["multipeak"] == 0)].copy()
    d_bld = d_all[d_all["blended"] | (d_all["multipeak"] > 0)].copy()
    print(f"\n--- {lbl} ---")
    print(f"  Total CCD={len(d_raw)}, AGIS_used={len(d_all)} ({d_all['transit_id'].nunique()} tr) | UNBLENDED={len(d_unb)} ({d_unb['transit_id'].nunique()} tr) | BLENDED/MP={len(d_bld)} ({d_bld['transit_id'].nunique()} tr)")
    print(f"  Scan angle coverage: UNBLENDED psi range=[{np.rad2deg(d_unb['psi_rad'].min()) if len(d_unb)>0 else np.nan:.1f}, {np.rad2deg(d_unb['psi_rad'].max()) if len(d_unb)>0 else np.nan:.1f}] deg")
    for sub_lbl, df_s in [("ALL AGIS", d_all), ("UNBLENDED ONLY", d_unb), ("BLENDED/MP ONLY", d_bld)]:
        if len(df_s) >= 25 and df_s["transit_id"].nunique() >= 6:
            X5 = build_poly(df_s, 1); X7 = build_poly(df_s, 2)
            b5, se5, c5, d5, bic5, r5 = wls(X5, df_s["y"].values, df_s["err"].values)
            b7, se7, c7, d7, bic7, r7 = wls(X7, df_s["y"].values, df_s["err"].values)
            an = np.hypot(b7[5], b7[6]); ane = np.hypot(se7[5], se7[6])
            pa_a = np.rad2deg(np.arctan2(b7[5], b7[6])) % 360.0
            print(f"    [{sub_lbl:15s}] N={len(df_s):4d} ({df_s['transit_id'].nunique():3d} tr): plx={b7[2]:.3f}±{se7[2]:.3f} | accel=({b7[5]:+.3f}±{se7[5]:.3f}, {b7[6]:+.3f}±{se7[6]:.3f}) |a|={an:.3f}±{ane:.3f} mas/yr^2 (PA={pa_a:.1f} deg)")
            print(f"                      5p chi2/dof={c5/d5:.2f} (RMS={np.sqrt(np.mean(r5**2)):.3f}) -> 7p chi2/dof={c7/d7:.2f} (RMS={np.sqrt(np.mean(r7**2)):.3f}, dBIC={bic7-bic5:+.1f})")
            # Compute Codex projection-safe M2_min_a1 if Primary! (s = 30.1 AU, plx = 14.18 mas)
            if sid == 484349582303865088:
                m2_min = (an / b7[2]) * (30.1**2) / 39.4784176
                print(f"                      >>> Implied projection-safe M2_min (from |a1| alone, s=30.1 AU) = {m2_min:.2f} M_sun!")

print("\n" + "="*85)
print("C. AW PER (174489098011145216): RAW EPOCH 5p SPLIT-HALF & SCAN-ANGLE RESIDUAL CHECK")
print("="*85)
aw = flatten_obs(ep[ep["source_id"] == 174489098011145216], only_agis=True)
t_mid = np.median(aw["t_yr"].values)
for lbl, sub in [("FULL 66m", aw), ("FIRST HALF 33m", aw[aw["t_yr"] <= t_mid]), ("SECOND HALF 33m", aw[aw["t_yr"] > t_mid])]:
    X5 = build_poly(sub, 1); X7 = build_poly(sub, 2)
    b5, se5, c5, d5, bic5, r5 = wls(X5, sub["y"].values, sub["err"].values)
    b7, se7, c7, d7, bic7, r7 = wls(X7, sub["y"].values, sub["err"].values)
    print(f"  [{lbl:16s}] N={len(sub):4d}: 5p plx={b5[2]:.4f}±{se5[2]:.4f} (chi2/dof={c5/d5:.2f}, RMS={np.sqrt(np.mean(r5**2)):.4f}) | 7p plx={b7[2]:.4f}±{se7[2]:.4f}, |a|={np.hypot(b7[5],b7[6]):.4f} (dBIC={bic7-bic5:+.1f})")
