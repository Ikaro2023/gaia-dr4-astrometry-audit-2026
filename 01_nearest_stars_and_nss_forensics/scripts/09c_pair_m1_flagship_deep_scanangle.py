import os
import numpy as np
import pandas as pd

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
ep = pd.read_parquet(os.path.join(DATA, "golden_epoch_4flagships.parquet"))

# Check exact PA of pair 484349582303865088 -> 484349376140894592 from NssResolvedPair (if saved) or from ra0/dec0 of ep!
r1 = ep[ep["source_id"] == 484349582303865088].iloc[0]
r2 = ep[ep["source_id"] == 484349376140894592].iloc[0]
# Check if ra0/dec0 exist in ep or compute from pair_m1_all68_vs_60ctrl_geom.parquet!
p_geom = os.path.join(DATA, "pair_m1_all68_vs_60ctrl_geom.parquet")
if os.path.exists(p_geom):
    pg = pd.read_parquet(p_geom)
    row_p = pg[pg["source_id"] == 484349582303865088].iloc[0]
    dra_mas = float(row_p["ra_diff"]) * np.cos(np.deg2rad(float(row_p["dec_primary"]))) * 3.6e6
    ddec_mas = float(row_p["dec_diff"]) * 3.6e6
    sep_mas = float(row_p["separation"])
    pa_pair_deg = float(np.rad2deg(np.arctan2(dra_mas, ddec_mas)) % 360.0)
    print(f"PAIR_M1 Flagship (484349582303865088 -> 484349376140894592):")
    print(f"  ra={row_p['ra_primary']:.5f}, dec={row_p['dec_primary']:.5f}, plx={row_p['parallax']:.4f} mas (d={1000/row_p['parallax']:.2f} pc)")
    print(f"  sep={sep_mas:.2f} mas ({row_p['separation_au']:.2f} AU), dr=({dra_mas:+.2f}, {ddec_mas:+.2f}) mas, PA_pair={pa_pair_deg:.2f} deg")
    print(f"  NSS accel1=({row_p['acceleration_ra_primary']:+.4f}, {row_p['acceleration_dec_primary']:+.4f}), accel_diff=({row_p['acceleration_ra_diff']:+.4f}, {row_p['acceleration_dec_diff']:+.4f})")
    print(f"  NSS pm_diff=({row_p['pmra_diff']:+.3f}, {row_p['pmdec_diff']:+.3f}) mas/yr, m1={row_p['m1']:.3f}, m2={row_p['m2']:.3f} [{row_p['m2_lower']:.2f}, {row_p['m2_upper']:.2f}], flag={row_p['flag_mass']}")
else:
    # Fallback from our Round-0 primary accel PA ~ 337 deg!
    sep_mas = 427.0
    pa_pair_deg = 337.0
    print(f"Using fallback sep={sep_mas} mas, PA_pair={pa_pair_deg} deg")

def flatten(df_src):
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
            if bool(used_arr[k]) and np.isfinite(pos_arr[k]) and np.isfinite(err_arr[k]) and err_arr[k] > 0:
                rows.append({"tid": r["transit_id"], "t_raw": float(t_arr[k]), "psi_raw": float(psi_arr[k]), "pf": float(pf_arr[k]), "y": float(pos_arr[k]), "err": float(err_arr[k]), "bl": bool(bl_arr[k]), "mp": float(mp_arr[k]) if np.isfinite(mp_arr[k]) else 0.0})
    d = pd.DataFrame(rows)
    d["psi_rad"] = np.deg2rad(d["psi_raw"]) if d["psi_raw"].abs().max() > 7.0 else d["psi_raw"]
    d["t_yr"] = (d["t_raw"] - d["t_raw"].median()) / (365.25 * 86400.0 * 1e9)
    # AL projection of pair separation! Gaia AL axis points along PA = psi!
    # So AL separation between the two stars = |sep_mas * cos(psi - PA_pair)|!
    d["al_sep_mas"] = np.abs(sep_mas * np.cos(d["psi_rad"] - np.deg2rad(pa_pair_deg)))
    return d

def fit_7p(d, label, is_prim=False):
    if len(d) < 30 or d["tid"].nunique() < 8:
        print(f"    [{label:28s}] N={len(d)} ({d['tid'].nunique()} tr) - too few")
        return None
    s = np.sin(d["psi_rad"].values); c = np.cos(d["psi_rad"].values)
    pf = d["pf"].values; t = d["t_yr"].values
    X5 = np.column_stack([s, c, pf, s*t, c*t])
    X7 = np.column_stack([s, c, pf, s*t, c*t, 0.5*s*t**2, 0.5*c*t**2])
    w = 1.0 / (d["err"].values**2)
    b5 = np.linalg.lstsq(X5*np.sqrt(w)[:,None], d["y"].values*np.sqrt(w), rcond=None)[0]
    r5 = d["y"].values - X5 @ b5
    cov7 = np.linalg.inv((X7.T * w) @ X7)
    b7 = cov7 @ ((X7.T * w) @ d["y"].values)
    se7 = np.sqrt(np.diag(cov7))
    r7 = d["y"].values - X7 @ b7
    an = np.hypot(b7[5], b7[6]); ane = np.hypot(se7[5], se7[6])
    pa_a = np.rad2deg(np.arctan2(b7[5], b7[6])) % 360.0
    cos_pair = np.cos(np.deg2rad(pa_a - pa_pair_deg))
    m2_str = f" | M2_min={(an/b7[2])*(30.1**2)/39.4784:.2f} Msun" if is_prim else ""
    print(f"    [{label:28s}] N={len(d):4d} ({d['tid'].nunique():3d} tr) | plx={b7[2]:.3f}±{se7[2]:.3f} | a=({b7[5]:+.3f},{b7[6]:+.3f}) |a|={an:.3f}±{ane:.3f} (PA={pa_a:5.1f}°, cos={cos_pair:+.3f}) | RMS: {np.sqrt(np.mean(r5**2)):.3f}->{np.sqrt(np.mean(r7**2)):.3f}{m2_str}")
    return b7, r7

for lbl, sid, is_p in [("PRIMARY (484349582303865088, G=8.79)", 484349582303865088, True), ("SECONDARY (484349376140894592, G=11.53)", 484349376140894592, False)]:
    d = flatten(ep[ep["source_id"] == sid])
    print(f"\n=== {lbl} ===")
    print(f"  AL separation quantiles [mas]: {np.round(np.quantile(d['al_sep_mas'], [0.1, 0.25, 0.5, 0.75, 0.9]), 1)}")
    fit_7p(d, "ALL AGIS", is_p)
    fit_7p(d[d["al_sep_mas"] > 300.0], "WELL-RESOLVED |d_AL|>300mas", is_p)
    fit_7p(d[d["al_sep_mas"] > 200.0], "RESOLVED |d_AL|>200mas", is_p)
    fit_7p(d[d["al_sep_mas"] < 200.0], "BLENDED-AL |d_AL|<200mas", is_p)
    # Also test SPLIT-HALF TIME (First 33m vs Second 33m) for consistency!
    tmid = d["t_yr"].median()
    fit_7p(d[d["t_yr"] <= tmid], "FIRST HALF 33m", is_p)
    fit_7p(d[d["t_yr"] > tmid], "SECOND HALF 33m", is_p)
    # Check if 7p residuals correlate with |d_AL| (the signature of PSF blending!)
    res_out = fit_7p(d, "CHECK_RES", is_p)
    if res_out is not None:
        _, r7 = res_out
        from scipy import stats
        rho, p = stats.spearmanr(d["al_sep_mas"], np.abs(r7))
        print(f"    >>> Spearman(|7p_res|, |d_AL|): rho={rho:+.4f} (p={p:.2e}) | med|r7| at |d_AL|<150: {np.median(np.abs(r7[d['al_sep_mas']<150])):.3f} mas vs |d_AL|>300: {np.median(np.abs(r7[d['al_sep_mas']>300])):.3f} mas")
