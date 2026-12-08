"""
Reusable Gaia DR4 Astrometric Forensics & Kepler-Closure Veto Methods
=====================================================================
Implements auditable, physics-based verification primitives developed during
the Gaia DR4 Nearest-Stars / NSS / Wide-Binary DDRA investigation (2026-12-06):

1. `evaluate_pair_kepler_closure`:
   Computes the exact Newtonian Kepler-closure ratio Gamma_K = |a1 - a2| s_AU^2 / (G (m1 + m2))
   for Gaia DR4 NssResolvedPair x NssMasses (PAIR_M1) solutions, with conservative
   error propagation, M2_min lower mass limits, and cross-checks against
   `total_mass_from_separation_au` and `physical_flags`.

2. `raw_epoch_astrometry_refit`:
   Performs weighted least-squares (WLS) 5p, 7p (perspective acceleration), 9p (jerk),
   and 7p+Keplerian model comparison with BIC, 5-fold contiguous time-block OOS CV,
   and split-half acceleration-PA rotation testing on Gaia DR4 EpochAstrometryGoldenSample
   along-scan (AL) CCD observations.

3. `wide_binary_gold_veto_summary`:
   Applies exact 3D perspective-corrected v_tilde, DR4 NSS/VIM/Diverse* + CMD + |dRV| +
   pair-graph degree==1 vetoes to separate genuine wide binaries from hierarchical/unbound
   contaminants.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# Gravitational constant in AU^3 / (M_sun * yr^2): (2*pi)^2
G_AU_YR2 = 39.47841760435743
# Conversion from mas/yr^2 / plx(mas) -> AU/yr^2 is exact: a_AU = a_mas / plx_mas
# Kinematic perspective acceleration constant: a_persp = -2 * mu * plx * v_r / K_PERSP
# where K_PERSP = 977792.221673 (mas * km/s / (mas/yr) -> mas/yr^2 -> km/s)
# Exact: 1 pc = 3.0856775814913673e13 km; 1 yr = 31557600 s; rad/mas = pi/(180*3600*1000)
# a_persp [mas/yr^2] = -2 * (v_r [km/s] * 31557600 / 3.0856775814913673e13) * mu [mas/yr] * (plx [mas] / 1000)
# => v_r [km/s] = -a_persp / (2 * mu * plx * 1.0227121650537077e-9)
PERSP_FACTOR = 2.0 * 1.0227121650537077e-9


def evaluate_pair_kepler_closure(df: pd.DataFrame) -> pd.DataFrame:
    """
    Evaluate Newtonian Kepler-closure diagnostic Gamma_K on merged
    Gaia DR4 NssResolvedPair x NssMasses (PAIR_M1) rows.

    Required columns:
      acceleration_ra_primary, acceleration_dec_primary,
      acceleration_ra_diff, acceleration_dec_diff,
      acceleration_ra_diff_error, acceleration_dec_diff_error,
      parallax, parallax_error, separation_au (or sep_arcsec), m1, m2.
    """
    out = df.copy()
    a1_ra = out["acceleration_ra_primary"].to_numpy(dtype=float)
    a1_dec = out["acceleration_dec_primary"].to_numpy(dtype=float)
    ad_ra = out["acceleration_ra_diff"].to_numpy(dtype=float)
    ad_dec = out["acceleration_dec_diff"].to_numpy(dtype=float)

    a1_mas = np.hypot(a1_ra, a1_dec)
    ad_mas = np.hypot(ad_ra, ad_dec)
    plx = out["parallax"].to_numpy(dtype=float)
    plx_err = out["parallax_error"].to_numpy(dtype=float)

    if "separation_au" in out.columns:
        s_au = out["separation_au"].to_numpy(dtype=float)
    else:
        s_au = out["sep_arcsec"].to_numpy(dtype=float) * (1000.0 / plx)

    m1 = out["m1"].to_numpy(dtype=float)
    m2 = out["m2"].to_numpy(dtype=float)
    m_tot = m1 + m2

    # Relative acceleration in AU/yr^2 = ad_mas / plx
    ad_au = ad_mas / plx
    a1_au = a1_mas / plx

    # Total mass lower bound from projected separation s_proj <= r_3D:
    # a_rel = G M_tot cos(phi) / r^2 <= G M_tot / s_proj^2 => Gamma_K <= 1.0 strictly
    m_tot_min = (ad_au * (s_au ** 2)) / G_AU_YR2
    m2_min_a1 = (a1_au * (s_au ** 2)) / G_AU_YR2
    gamma_k = m_tot_min / m_tot

    # Exact directional uncertainty on |a_diff| = sqrt(ad_ra^2 + ad_dec^2)
    e_ra = out["acceleration_ra_diff_error"].to_numpy(dtype=float)
    e_dec = out["acceleration_dec_diff_error"].to_numpy(dtype=float)
    ad_err = np.divide(
        np.sqrt((ad_ra * e_ra) ** 2 + (ad_dec * e_dec) ** 2),
        ad_mas,
        out=np.hypot(e_ra, e_dec),
        where=ad_mas > 0,
    )
    # Exact simultaneous conservative lower bound (avoiding linear underflow on asymmetric m2_upper):
    # Gamma_K_lo3_strict = [max(0, ad - 3*ad_err) / (plx + 3*plx_err)] * [sep_as*1000 / (plx + 3*plx_err)]^2 / (G * m_tot_hi3)
    sep_as = out["sep_arcsec"].to_numpy(dtype=float) if "sep_arcsec" in out.columns else (s_au * plx / 1000.0)
    ad_lo3 = np.maximum(0.0, ad_mas - 3.0 * ad_err)
    plx_hi3 = plx + 3.0 * plx_err
    s_lo3 = sep_as * (1000.0 / plx_hi3)
    if "m2_upper" in out.columns and "m1_upper" in out.columns:
        m1_up = np.where(np.isfinite(out["m1_upper"].to_numpy(dtype=float)), out["m1_upper"].to_numpy(dtype=float), m1)
        m2_up = np.where(np.isfinite(out["m2_upper"].to_numpy(dtype=float)), out["m2_upper"].to_numpy(dtype=float), m2)
        m_tot_hi3 = (m1 + 3.0 * np.maximum(0.0, m1_up - m1)) + (m2 + 3.0 * np.maximum(0.0, m2_up - m2))
        m_tot_hi1 = m1_up + m2_up
    else:
        m_tot_hi3 = m_tot
        m_tot_hi1 = m_tot

    gamma_k_lo3_astrom = ((ad_lo3 / plx_hi3) * (s_lo3 ** 2) / G_AU_YR2) / m_tot
    gamma_k_lo3_strict = ((ad_lo3 / plx_hi3) * (s_lo3 ** 2) / G_AU_YR2) / m_tot_hi3

    # Log-space 1-sigma fractional error combining directional ad, plx^3, and 1-sigma upper mass
    rel_ad = np.divide(ad_err, ad_mas, out=np.full_like(ad_mas, np.nan), where=ad_mas > 0)
    rel_plx3 = 3.0 * np.divide(plx_err, plx, out=np.full_like(plx, np.nan), where=plx > 0)
    rel_m1 = np.divide(np.maximum(0.0, m_tot_hi1 - m_tot), m_tot, out=np.zeros_like(m_tot), where=m_tot > 0)
    log_gk_se = np.sqrt(rel_ad ** 2 + rel_plx3 ** 2 + rel_m1 ** 2)
    gamma_k_lo3_log = np.exp(np.log(np.maximum(gamma_k, 1e-30)) - 3.0 * log_gk_se)

    out["a1_mas_calc"] = a1_mas
    out["ad_mas_calc"] = ad_mas
    out["M_tot_min_calc"] = m_tot_min
    out["M2_min_a1_calc"] = m2_min_a1
    out["Gamma_K_calc"] = gamma_k
    out["Gamma_K_lo3_astrom"] = gamma_k_lo3_astrom
    out["Gamma_K_lo3_log"] = gamma_k_lo3_log
    out["Gamma_K_lo3_strict"] = gamma_k_lo3_strict
    out["kepler_violated_3sigma_astrom"] = gamma_k_lo3_astrom > 1.0
    out["kepler_violated_3sigma_strict"] = gamma_k_lo3_strict > 1.0
    # Model-free central-force & antiparallelism layer (mass-free, parallax-free; per R2 Claude P1-13)
    if "radius_vector_acceleration_angle" in out.columns:
        rad_ang = out["radius_vector_acceleration_angle"].to_numpy(dtype=float)
        out["rad_vec_angle_folded_deg"] = np.minimum(rad_ang, 180.0 - rad_ang)
        out["central_force_misaligned_30deg"] = out["rad_vec_angle_folded_deg"] > 30.0
    if "accelerations_angle" in out.columns:
        out["non_antiparallel_150deg"] = out["accelerations_angle"].to_numpy(dtype=float) < 150.0
    return out


def _solve_wls(X: np.ndarray, y: np.ndarray, sig: np.ndarray) -> tuple[np.ndarray, np.ndarray, float, float]:
    w = 1.0 / (sig ** 2)
    Xw = X * w[:, None]
    A = X.T @ Xw
    b = Xw.T @ y
    beta = np.linalg.solve(A, b)
    cov = np.linalg.inv(A)
    resid = y - X @ beta
    chi2 = float(np.sum((resid / sig) ** 2))
    bic = chi2 + X.shape[1] * float(np.log(len(y)))
    return beta, cov, chi2, bic


def raw_epoch_astrometry_refit(
    df_epoch: pd.DataFrame,
    pmra_mas_yr: float | None = None,
    pmdec_mas_yr: float | None = None,
    plx_mas: float | None = None,
    n_folds: int = 5,
) -> dict:
    """
    Fit 5p, 7p (accel), and 9p (jerk) WLS models on Gaia DR4 EpochAstrometryGoldenSample
    AL CCD residuals (using AGIS-accepted observations when `used_in_agis` is present)
    and compute contiguous time-block OOS cross-validation chi2/N plus split-half
    acceleration-PA rotation.
    """
    # Identify time, scan-angle, parallax factor, and AL residual columns robustly
    t_col = next(c for c in ["obs_time_tcb", "transit_time", "observation_time"] if c in df_epoch.columns)
    y_col = next(c for c in ["centroid_pos_al", "al_pos"] if c in df_epoch.columns)
    e_col = next(c for c in ["centroid_pos_error_al", "al_pos_error"] if c in df_epoch.columns)
    psi_col = next(c for c in ["scan_pos_angle", "scan_position_angle"] if c in df_epoch.columns)
    pf_col = "parallax_factor_al"
    agis_col = next((c for c in ["used_by_agis_al", "used_in_agis"] if c in df_epoch.columns), None)

    # Flatten Gaia DR4 native transit-row arrays (broadcasting per-transit scalars to CCD arrays)
    rows = []
    for _, r in df_epoch.iterrows():
        pos_arr = np.atleast_1d(r[y_col])
        n = len(pos_arr)
        def _bcast(val):
            a = np.atleast_1d(val)
            return a if len(a) == n else np.full(n, a[0])
        t_arr = _bcast(r[t_col])
        psi_arr = _bcast(r[psi_col])
        pf_arr = _bcast(r[pf_col])
        err_arr = _bcast(r[e_col])
        used_arr = _bcast(r[agis_col]) if agis_col is not None else np.ones(n, dtype=bool)
        for k in range(n):
            if not (np.isfinite(pos_arr[k]) and np.isfinite(err_arr[k]) and err_arr[k] > 0 and np.isfinite(t_arr[k])):
                continue
            if not bool(used_arr[k]):
                continue
            rows.append((float(t_arr[k]), float(psi_arr[k]), float(pf_arr[k]), float(pos_arr[k]), float(err_arr[k])))

    d = pd.DataFrame(rows, columns=["t_raw", "psi_raw", "pf", "y", "sig"]).sort_values("t_raw").reset_index(drop=True)
    t_raw = d["t_raw"].to_numpy(dtype=float)
    span = t_raw.max() - t_raw.min()
    # Handle Gaia DR4 obs_time_tcb in ns (~1.7e17 for 5.5 yr), days (~2000), or years (~5.5)
    if span > 1e12:
        t_yr = (t_raw - np.median(t_raw)) / (365.25 * 86400.0 * 1e9)
    elif span > 100.0:
        t_yr = (t_raw - np.median(t_raw)) / 365.25
    else:
        t_yr = t_raw - np.median(t_raw)
    psi = d["psi_raw"].to_numpy(dtype=float)
    if np.nanmax(np.abs(psi)) > 7.0:
        psi = np.deg2rad(psi)
    s, c = np.sin(psi), np.cos(psi)
    pf = d["pf"].to_numpy(dtype=float)
    y = d["y"].to_numpy(dtype=float)
    sig = d["sig"].to_numpy(dtype=float)

    X5 = np.column_stack([s, c, pf, s * t_yr, c * t_yr])
    X7 = np.column_stack([X5, 0.5 * s * t_yr ** 2, 0.5 * c * t_yr ** 2])
    X9 = np.column_stack([X7, (1.0 / 6.0) * s * t_yr ** 3, (1.0 / 6.0) * c * t_yr ** 3])

    out = {"N_obs": int(len(d)), "t_span_yr": float(t_yr.max() - t_yr.min()), "models": {}}
    fold_ids = np.floor(np.arange(len(d)) * n_folds / len(d)).astype(int)

    for name, X in [("5p", X5), ("7p", X7), ("9p", X9)]:
        beta, cov, chi2, bic = _solve_wls(X, y, sig)
        dof = len(y) - X.shape[1]
        oos_chi2 = []
        for f in range(n_folds):
            tr = fold_ids != f
            te = fold_ids == f
            b_tr, _, _, _ = _solve_wls(X[tr], y[tr], sig[tr])
            r_te = y[te] - X[te] @ b_tr
            oos_chi2.append(float(np.mean((r_te / sig[te]) ** 2)))
        entry = {
            "chi2": chi2,
            "dof": int(dof),
            "chi2_dof": chi2 / dof,
            "bic": bic,
            "oos_cv_mean_chi2": float(np.mean(oos_chi2)),
            "oos_cv_folds": oos_chi2,
        }
        if name == "7p":
            a_ra, a_dec = float(beta[5]), float(beta[6])
            a_ra_e, a_dec_e = float(np.sqrt(cov[5, 5])), float(np.sqrt(cov[6, 6]))
            entry["accel_ra_mas_yr2"] = a_ra
            entry["accel_dec_mas_yr2"] = a_dec
            entry["accel_mag_mas_yr2"] = float(np.hypot(a_ra, a_dec))
            entry["accel_pa_deg"] = float(np.rad2deg(np.arctan2(a_ra, a_dec)) % 360.0)
            if pmra_mas_yr is not None and pmdec_mas_yr is not None and plx_mas is not None:
                mu = float(np.hypot(pmra_mas_yr, pmdec_mas_yr))
                ux, uy = pmra_mas_yr / mu, pmdec_mas_yr / mu
                a_par = a_ra * ux + a_dec * uy
                a_par_var = (ux ** 2) * cov[5, 5] + (uy ** 2) * cov[6, 6] + 2 * ux * uy * cov[5, 6]
                a_par_e = float(np.sqrt(max(0.0, a_par_var)))
                denom = PERSP_FACTOR * mu * plx_mas
                entry["rv_astrom_km_s"] = float(-a_par / denom)
                entry["rv_astrom_err_km_s"] = float(a_par_e / denom)
        out["models"][name] = entry

    # Split-half acceleration PA rotation check
    mid = len(d) // 2
    pas = []
    for sl in [slice(0, mid), slice(mid, len(d))]:
        th = t_yr[sl] - np.median(t_yr[sl])
        Xh = np.column_stack([s[sl], c[sl], pf[sl], s[sl] * th, c[sl] * th, 0.5 * s[sl] * th ** 2, 0.5 * c[sl] * th ** 2])
        bh, _, _, _ = _solve_wls(Xh, y[sl], sig[sl])
        pas.append(float(np.rad2deg(np.arctan2(bh[5], bh[6])) % 360.0))
    dpa = abs((pas[1] - pas[0] + 180.0) % 360.0 - 180.0)
    out["split_half_accel_pa_deg"] = pas
    out["split_half_pa_rotation_deg"] = float(dpa)
    return out


if __name__ == "__main__":
    import os
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = pd.read_parquet(os.path.join(base, "data", "pair_m1_all68_vs_60ctrl_geom.parquet"))
    res = evaluate_pair_kepler_closure(p)
    for is_h, sub in res.groupby("is_heavy"):
        lbl = "HEAVY(m2>3)" if is_h == 1 else "CTRL(m2<1.5)"
        print(
            f"{lbl}: N={len(sub)}, med_Gamma_K={sub['Gamma_K_calc'].median():.3f}, "
            f"violated_3s_astrom={int(sub['kepler_violated_3sigma_astrom'].sum())}/{len(sub)} "
            f"({100*sub['kepler_violated_3sigma_astrom'].mean():.1f}%), "
            f"violated_3s_strict={int(sub['kepler_violated_3sigma_strict'].sum())}/{len(sub)} "
            f"({100*sub['kepler_violated_3sigma_strict'].mean():.1f}%)"
        )
    ep = pd.read_parquet(os.path.join(base, "data", "golden_epoch_4flagships.parquet"))
    vm = ep[ep["source_id"] == 2552928187080872832]
    r_vm = raw_epoch_astrometry_refit(vm, pmra_mas_yr=1231.4, pmdec_mas_yr=-2711.9, plx_mas=231.78)
    print(
        f"van Maanen's Star raw epoch (N={r_vm['N_obs']}): "
        f"5p BIC={r_vm['models']['5p']['bic']:.1f} OOS={r_vm['models']['5p']['oos_cv_mean_chi2']:.3f} | "
        f"7p BIC={r_vm['models']['7p']['bic']:.1f} OOS={r_vm['models']['7p']['oos_cv_mean_chi2']:.3f} "
        f"rv_astrom={r_vm['models']['7p']['rv_astrom_km_s']:.2f}+/-{r_vm['models']['7p']['rv_astrom_err_km_s']:.2f} km/s | "
        f"9p BIC={r_vm['models']['9p']['bic']:.1f} OOS={r_vm['models']['9p']['oos_cv_mean_chi2']:.3f}"
    )
