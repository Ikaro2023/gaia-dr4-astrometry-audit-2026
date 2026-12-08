"""
Canonical Frozen Phase-3 Production Engine (`scripts/p3_epoch_engine.py`)
Used IDENTICALLY for:
  1) AEN-free multi-regime split-half / time-block / scan-direction calibration (include_aen=False strictly!)
  2) Full production-grid eccentric Keplerian orbit search (N_P=300 Rayleigh-matched frequency grid +
     top-5 peak exact eccentric Thiele-Innes refinement over e in {0.0, 0.25, 0.50, 0.70} x 16 T0 phases,
     exact 7*ln(N) BIC penalty!) on ALL 600 nulls (5p Gauss, 7p Accel, Student-t5, Correlated Red+Blend Wobble),
     ALL 400 random Keplerian injections, and REAL 91-transit van Maanen 2 epochs.
  3) Frozen single composite PAIR_M1 dynamical veto `Dyn_OR` (Kepler_2x_MC with 100,000 draws OR Geom_Angle;
     Veto_Blend permanently retired as DEAD-42).
  4) Frozen 4-harmonic conservative scan-law alias veto ([63.0, 91.3, 126.0, 182.6 d] +/- 5%).
"""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# Canonical Rayleigh-matched frequency grid for Gaia DR4 (~2008 d baseline):
# f in [1/1800, 1/6.0] d^-1, 300 linearly spaced frequencies -> df = 5.56e-4 d^-1 (~1.1 / T_DR4)
F_GRID_PROD = np.linspace(1.0 / 1800.0, 1.0 / 6.0, 300)
P_GRID_PROD = 1.0 / F_GRID_PROD
ECC_GRID_PROD = np.array([0.0, 0.25, 0.50, 0.70])
PHI0_GRID_PROD = np.linspace(0.0, 2.0 * np.pi, 16, endpoint=False)

ALIAS_HARMONICS_4 = (63.0, 91.3, 126.0, 182.6)
ALIAS_TOL_FRAC = 0.05


def collapse_transits_aen_free(raw_df):
    """Strictly AEN-free transit collapse (include_aen=False, only_agis=True)."""
    return dl.collapse_to_transits(raw_df, only_agis=True, include_aen=False)


def make_base_design(t_yr, psi, pf, order=2):
    s = np.sin(psi); c = np.cos(psi)
    cols = [s, c, pf, s * t_yr, c * t_yr]
    if order >= 2:
        cols += [0.5 * s * (t_yr ** 2), 0.5 * c * (t_yr ** 2)]
    return np.column_stack(cols)


def kepler_al_signal(t_days, psi, P, e, T0, a0_mas, inc, omega, Omega):
    """Exact 3D Thiele-Innes Keplerian along-scan astrometric displacement [mas]."""
    M = 2.0 * np.pi * (((t_days - T0) / P) % 1.0)
    E = M.copy()
    for _ in range(7):
        E = E - (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
    X_ell = np.cos(E) - e
    Y_ell = np.sqrt(max(1.0 - e * e, 1e-12)) * np.sin(E)
    cO, sO = np.cos(Omega), np.sin(Omega)
    co, so = np.cos(omega), np.sin(omega)
    ci = np.cos(inc)
    A = a0_mas * (co * cO - so * sO * ci)
    B = a0_mas * (co * sO + so * cO * ci)
    F = a0_mas * (-so * cO - co * sO * ci)
    G = a0_mas * (-so * sO + co * cO * ci)
    dra_s = B * X_ell + G * Y_ell
    ddec = A * X_ell + F * Y_ell
    return dra_s * np.sin(psi) + ddec * np.cos(psi)


def _solve_ecc_anomaly(M, e):
    if e < 1e-6:
        return M
    E = M + e * np.sin(M)
    for _ in range(5):
        E = E - (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
    return E


def production_eccentric_orbit_search(t_days, t_yr, psi, pf, y_obs, sig_obs, order_base=2, top_k=5):
    """
    Canonical Production Eccentric Keplerian Orbit Search (EXACT SAME EXECUTABLE FOR NULLS & SIGNALS!):
      Stage 1: Orthogonalize weighted observations against baseline (5p or 7p) via QR decomposition,
               then scan ALL 300 Rayleigh-matched frequencies F_GRID_PROD with circular 4-parameter
               Thiele-Innes linear model (exact WLS dchi2 at every frequency).
      Stage 2: Pick top_k=5 local frequency peaks and perform EXACT eccentric Thiele-Innes linear WLS
               over ECC_GRID_PROD={0.0, 0.25, 0.50, 0.70} x 16 mean-anomaly phases PHI0_GRID_PROD
               (also refining +/-0.4*df around each peak frequency at e>0).
      BIC penalties:
        - Circular scan alone: k_add = 5 (4 TI linear + P) -> dbic_circ = dchi2_circ - 5 * ln(n)
        - Full eccentric scan: k_add = 7 (4 TI linear + P, e, T0) -> dbic_ecc = dchi2_ecc - 7 * ln(n)
    """
    n = len(y_obs)
    sw = 1.0 / np.asarray(sig_obs, float)
    Xb = make_base_design(t_yr, psi, pf, order=order_base)
    Xbw = Xb * sw[:, None]
    yw = np.asarray(y_obs, float) * sw
    Qb, _ = np.linalg.qr(Xbw, mode="reduced")
    r_base = yw - Qb @ (Qb.T @ yw)
    chi2_base = float(np.dot(r_base, r_base))

    s_w = np.sin(psi) * sw
    c_w = np.cos(psi) * sw
    t0_d = t_days - t_days[0]

    # Stage 1: Full 300-frequency circular scan
    dchi2_circ_arr = np.empty(len(F_GRID_PROD), dtype=float)
    for idx, freq in enumerate(F_GRID_PROD):
        ang = 2.0 * np.pi * freq * t0_d
        ca = np.cos(ang); sa = np.sin(ang)
        Z = np.column_stack([s_w * ca, s_w * sa, c_w * ca, c_w * sa])
        Zp = Z - Qb @ (Qb.T @ Z)
        # Exact projection via normal eqs (4x4) with tiny ridge for near-singular phase gaps
        G = Zp.T @ Zp
        G.flat[::5] += 1e-10
        rhs = Zp.T @ r_base
        try:
            sol = np.linalg.solve(G, rhs)
            dc2 = float(np.dot(rhs, sol))
        except np.linalg.LinAlgError:
            dc2 = 0.0
        dchi2_circ_arr[idx] = dc2 if dc2 > 0.0 else 0.0

    # Pick top_k distinct peaks (at least 2 grid indices apart)
    order_idx = np.argsort(dchi2_circ_arr)[::-1]
    peaks = []
    for idx in order_idx:
        if all(abs(idx - p) >= 2 for p in peaks):
            peaks.append(int(idx))
            if len(peaks) >= top_k:
                break

    best_circ_idx = peaks[0]
    dchi2_circ_best = float(dchi2_circ_arr[best_circ_idx])
    p_circ_best = float(P_GRID_PROD[best_circ_idx])

    # Stage 2: Exact eccentric Thiele-Innes refinement around top_k peaks
    dchi2_ecc_best = dchi2_circ_best
    p_ecc_best = p_circ_best
    e_ecc_best = 0.0
    df_step = float(F_GRID_PROD[1] - F_GRID_PROD[0])

    for pk in peaks:
        f_center = float(F_GRID_PROD[pk])
        # Evaluate center frequency + +/-0.4*df_step micro-refinement for e > 0
        f_cands = [f_center, max(1.0 / 2000.0, f_center - 0.4 * df_step), min(1.0 / 5.5, f_center + 0.4 * df_step)]
        for fc in f_cands:
            base_phase = 2.0 * np.pi * fc * t0_d
            for e_val in ECC_GRID_PROD[1:]:
                sq = np.sqrt(1.0 - e_val * e_val)
                for phi0 in PHI0_GRID_PROD:
                    M = (base_phase - phi0) % (2.0 * np.pi)
                    E = _solve_ecc_anomaly(M, e_val)
                    X_e = np.cos(E) - e_val
                    Y_e = sq * np.sin(E)
                    Z = np.column_stack([s_w * X_e, s_w * Y_e, c_w * X_e, c_w * Y_e])
                    Zp = Z - Qb @ (Qb.T @ Z)
                    G = Zp.T @ Zp
                    G.flat[::5] += 1e-10
                    rhs = Zp.T @ r_base
                    try:
                        sol = np.linalg.solve(G, rhs)
                        dc2 = float(np.dot(rhs, sol))
                    except np.linalg.LinAlgError:
                        dc2 = 0.0
                    if dc2 > dchi2_ecc_best:
                        dchi2_ecc_best = dc2
                        p_ecc_best = 1.0 / fc
                        e_ecc_best = float(e_val)

    ln_n = float(np.log(max(n, 2)))
    return {
        "chi2_base": chi2_base,
        "dchi2_circ": dchi2_circ_best,
        "dbic_circ": float(dchi2_circ_best - 5.0 * ln_n),
        "P_circ_best": p_circ_best,
        "dchi2_ecc": float(dchi2_ecc_best),
        "dbic_ecc": float(dchi2_ecc_best - 7.0 * ln_n),
        "P_ecc_best": float(p_ecc_best),
        "e_ecc_best": float(e_ecc_best),
    }


def eval_frozen_pairm1_dyn_or(df_pairs, n_mc=100000, seed=20261207):
    """
    Frozen Single Composite PAIR_M1 Dynamical Veto (`Dyn_OR`):
      Kepler_2x_MC (100,000 draws, 2x error inflation, p(Gamma_K <= 1) < 0.00135)
      OR Geom_Angle (radius_vector_acceleration_angle > 30 deg OR accelerations_angle < 150 deg).
    NOTE: Veto_Blend is permanently retired (DEAD-42) and NOT included.
    """
    rng = np.random.default_rng(seed)
    df = df_pairs.copy()
    if "sep_as" not in df.columns:
        df["sep_as"] = df["separation_au"] * df["parallax"] / 1000.0
    df["m_tot"] = df["m1"] + df["m2"]
    df["gamma_K"] = df["total_mass_from_separation_au"] / np.maximum(df["m_tot"], 1e-6)

    p_le1_x2 = []
    for _, r in df.iterrows():
        plx = float(r["parallax"]); eplx = 2.0 * float(r["parallax_error"])
        sep_as = float(r["sep_as"])
        m1 = float(r["m1"]); m2 = float(r["m2"])
        em1 = 2.0 * float(0.5 * (r["m1_upper"] - r["m1_lower"])) if pd.notna(r.get("m1_upper")) and pd.notna(r.get("m1_lower")) else 0.2 * m1
        em2 = 2.0 * float(0.5 * (r["m2_upper"] - r["m2_lower"])) if pd.notna(r.get("m2_upper")) and pd.notna(r.get("m2_lower")) else 0.2 * m2
        ara = float(r["acceleration_ra_diff"]); eara = 2.0 * float(r["acceleration_ra_diff_error"])
        adec = float(r["acceleration_dec_diff"]); eadec = 2.0 * float(r["acceleration_dec_diff_error"])
        ara_d = rng.normal(ara, eara, n_mc)
        adec_d = rng.normal(adec, eadec, n_mc)
        plx_d = np.maximum(rng.normal(plx, eplx, n_mc), 1e-4)
        mt_d = np.maximum(rng.normal(m1 + m2, np.hypot(em1, em2), n_mc), 0.05)
        gk_d = (np.hypot(ara_d, adec_d) * (sep_as ** 2) * 1e6 / (plx_d ** 3 * dl.G_AU_YR2)) / mt_d
        p_le1_x2.append(float(np.mean(gk_d <= 1.0)))

    df["p_gk_le1_x2_100k"] = p_le1_x2
    df["veto_kepler_2x"] = df["p_gk_le1_x2_100k"] < 0.00135
    df["veto_geom"] = (df["radius_vector_acceleration_angle"] > 30.0) | (df["accelerations_angle"] < 150.0)
    df["veto_dyn_or"] = df["veto_kepler_2x"] | df["veto_geom"]
    df["veto_dyn_and"] = df["veto_kepler_2x"] & df["veto_geom"]
    return df


def eval_frozen_alias_veto_4harm(periods_days):
    """Frozen conservative 4-harmonic Gaia scan-law alias veto ([63.0, 91.3, 126.0, 182.6 d] +/- 5%)."""
    p = np.asarray(periods_days, float)
    flag = np.zeros(len(p), dtype=bool)
    for h in ALIAS_HARMONICS_4:
        flag |= (np.abs(p - h) / h) <= ALIAS_TOL_FRAC
    return flag
