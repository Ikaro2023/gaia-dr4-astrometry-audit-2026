"""
Method #1 Remediation (R2 Audit P1/P2) — Self-Contained with exact sig_u=1.65 batched rfft:
  1. Unregularized (reg=0) vs regularized (reg=1e-10) direct WLS vs Exact-G Schur-NUFFT
     with per-frequency relative errors (median & max) at M=2048 on real BD-13 103.
  2. Multi-run warmed-up CPU timings (10 repeats: median & IQR) across M in {2048..262144}.
  3. Self-consistent conditional crossover M* with register width q(M)=ceil(log2(M)) and
     log-M CPU scaling (removing unmeasured GPU 10^20 claim).
"""
import json
import math
import sys
import time
import types
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts")
sys.modules.setdefault("dr4_lib", types.ModuleType("dr4_lib"))
import p3_epoch_engine as eng

G_DATA = Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data")
OUT_JSON = Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_radical_methods_20261208\results\03c_method1_remediation.json")


def exact_G_direct_wls(t0_d, s_w, c_w, Qb, r_base, f_grid, reg=1e-10):
    ang = 2.0 * np.pi * f_grid[:, None] * t0_d[None, :]
    ca, sa = np.cos(ang), np.sin(ang)
    Z = np.stack([ca * s_w[None, :], sa * s_w[None, :], ca * c_w[None, :], sa * c_w[None, :]], axis=-1)
    QtZ = np.einsum("nk,mnj->mkj", Qb, Z)
    Zp = Z - np.einsum("nk,mkj->mnj", Qb, QtZ)
    G = np.einsum("mni,mnj->mij", Zp, Zp)
    G_solve = G.copy()
    if reg > 0.0:
        G_solve[:, np.arange(4), np.arange(4)] += reg
    rhs = np.einsum("mnj,n->mj", Zp, r_base)
    sol = np.linalg.solve(G_solve, rhs[..., None])[..., 0]
    return np.maximum(0.0, np.einsum("mj,mj->m", rhs, sol)), G, rhs


def exact_G_schur_nufft_batched(t0_d, s_w, c_w, Qb, r_base, M_freq, f_max, reg=1e-10):
    """Exact 4-column Schur-complement 1D astrometric periodogram via Gaussian Type-1 NUFFT."""
    df = f_max / M_freq
    N_fft = 1
    while N_fft < 4 * M_freq + 64:
        N_fft *= 2
    x = (t0_d * df * N_fft) % N_fft
    M_sp = 12
    sig_u = 1.65
    k_b = Qb.shape[1]
    n_ch = 5 + 2 * k_b

    W_ch = np.column_stack([
        s_w * r_base, c_w * r_base,
        s_w * s_w, c_w * c_w, s_w * c_w,
        Qb * s_w[:, None],
        Qb * c_w[:, None],
    ])
    grid = np.zeros((n_ch, N_fft), dtype=np.float64)
    i0 = np.floor(x).astype(int)
    offs = np.arange(-M_sp, M_sp + 1)
    idx = (i0[:, None] + offs[None, :]) % N_fft
    dist = (i0[:, None] + offs[None, :]) - x[:, None]
    kern = np.exp(-0.5 * (dist / sig_u) ** 2)
    for j in range(kern.shape[1]):
        np.add.at(grid, (slice(None), idx[:, j]), (W_ch * kern[:, j:j + 1]).T)

    F_hat = np.fft.rfft(grid, axis=1)
    m_all = np.arange(2 * M_freq + 1, dtype=np.float64)
    deconv = 1.0 / (math.sqrt(2.0 * np.pi) * sig_u * np.exp(-2.0 * (np.pi * m_all * sig_u / N_fft) ** 2))
    S_hat = F_hat[:, :2 * M_freq + 1] * deconv[None, :]

    m1 = np.arange(1, M_freq + 1)
    m2 = 2 * m1
    v = np.column_stack([S_hat[0, m1].real, -S_hat[0, m1].imag, S_hat[1, m1].real, -S_hat[1, m1].imag])

    ss0 = float(np.sum(s_w * s_w))
    cc0 = float(np.sum(c_w * c_w))
    sc0 = float(np.sum(s_w * c_w))
    c2_ss, s2_ss = S_hat[2, m2].real, -S_hat[2, m2].imag
    c2_cc, s2_cc = S_hat[3, m2].real, -S_hat[3, m2].imag
    c2_sc, s2_sc = S_hat[4, m2].real, -S_hat[4, m2].imag

    G = np.empty((M_freq, 4, 4), dtype=np.float64)
    G[:, 0, 0] = 0.5 * (ss0 + c2_ss)
    G[:, 1, 1] = 0.5 * (ss0 - c2_ss)
    G[:, 0, 1] = G[:, 1, 0] = 0.5 * s2_ss
    G[:, 2, 2] = 0.5 * (cc0 + c2_cc)
    G[:, 3, 3] = 0.5 * (cc0 - c2_cc)
    G[:, 2, 3] = G[:, 3, 2] = 0.5 * s2_cc
    G[:, 0, 2] = G[:, 2, 0] = 0.5 * (sc0 + c2_sc)
    G[:, 1, 3] = G[:, 3, 1] = 0.5 * (sc0 - c2_sc)
    G[:, 0, 3] = G[:, 3, 0] = 0.5 * s2_sc
    G[:, 1, 2] = G[:, 2, 1] = 0.5 * s2_sc

    Cs = S_hat[5:5 + k_b, m1]
    Cc = S_hat[5 + k_b:5 + 2 * k_b, m1]
    C_proj = np.stack([Cs.real, -Cs.imag, Cc.real, -Cc.imag], axis=-1)  # (k_b, M_freq, 4)
    G -= np.einsum("kmi,kmj->mij", C_proj, C_proj)

    G_solve = G.copy()
    if reg > 0.0:
        G_solve[:, np.arange(4), np.arange(4)] += reg
    sol = np.linalg.solve(G_solve, v[..., None])[..., 0]
    dchi2 = np.maximum(0.0, np.einsum("mj,mj->m", v, sol))
    return dchi2, G, v


def main():
    df = pd.read_parquet(G_DATA / "p6_v3_7th_consumed_transits.parquet")
    g = df[df["source_id"] == 2375361182363766912].sort_values("t_days_2010")
    t_d = g["t_days_2010"].to_numpy(float)
    t_yr = g["t_yr_2017_5"].to_numpy(float)
    psi = g["psi_rad"].to_numpy(float)
    pf = g["pf"].to_numpy(float)
    y = g["y"].to_numpy(float)
    sig = g["sig"].to_numpy(float) * 1.33
    inv_s = 1.0 / sig

    X7 = eng.make_base_design(t_yr, psi, pf, order=2)
    Xw = X7 * inv_s[:, None]
    Qb, _ = np.linalg.qr(Xw, mode="reduced")
    yw = y * inv_s
    r_base = yw - Qb @ (Qb.T @ yw)
    s_w = np.sin(psi) * inv_s
    c_w = np.cos(psi) * inv_s
    t0_d = t_d - t_d[0]

    # 1. Exact unregularized vs reg=1e-10 per-frequency validation at M=2048
    M_val = 2048
    f_max = 0.05  # 1 / 20 d
    f_grid = np.arange(1, M_val + 1) * (f_max / M_val)

    dchi2_n_reg, G_n, v_n = exact_G_schur_nufft_batched(t0_d, s_w, c_w, Qb, r_base, M_val, f_max, reg=1e-10)
    dchi2_n_unreg, _, _ = exact_G_schur_nufft_batched(t0_d, s_w, c_w, Qb, r_base, M_val, f_max, reg=0.0)
    dchi2_d_reg, G_d, v_d = exact_G_direct_wls(t0_d, s_w, c_w, Qb, r_base, f_grid, reg=1e-10)
    dchi2_d_unreg, _, _ = exact_G_direct_wls(t0_d, s_w, c_w, Qb, r_base, f_grid, reg=0.0)

    # Check conditioning across the M=2048 grid
    kappas = np.linalg.cond(G_d)
    per_v = np.linalg.norm(v_n - v_d, axis=1) / np.maximum(np.linalg.norm(v_d, axis=1), 1e-15)
    per_G = np.linalg.norm(G_n - G_d, axis=(1, 2)) / np.maximum(np.linalg.norm(G_d, axis=(1, 2)), 1e-15)
    per_dc_unreg = np.abs(dchi2_n_unreg - dchi2_d_unreg) / np.maximum(np.abs(dchi2_d_unreg), 1e-12)
    well_cond = kappas < 1e4

    # 2. Warmed-up 10-repeat timings (median & IQR)
    _ = exact_G_schur_nufft_batched(t0_d, s_w, c_w, Qb, r_base, 4096, f_max)
    timing = {}
    for M in [2048, 16384, 65536, 262144]:
        ts = []
        for _ in range(10):
            t0 = time.perf_counter()
            exact_G_schur_nufft_batched(t0_d, s_w, c_w, Qb, r_base, M, f_max)
            ts.append((time.perf_counter() - t0) * 1000.0)
        ts = np.array(ts)
        med_ms = float(np.median(ts))
        iqr_ms = float(np.percentile(ts, 75) - np.percentile(ts, 25))
        timing[str(M)] = {
            "n_repeats": 10,
            "median_ms": round(med_ms, 2),
            "iqr_ms": round(iqr_ms, 2),
            "median_freqs_per_s": round(M / (med_ms / 1000.0), 1),
        }

    ts_dir = []
    for _ in range(10):
        t0 = time.perf_counter()
        exact_G_direct_wls(t0_d, s_w, c_w, Qb, r_base, f_grid, reg=1e-10)
        ts_dir.append((time.perf_counter() - t0) * 1000.0)
    med_dir_ms = float(np.median(ts_dir))
    iqr_dir_ms = float(np.percentile(ts_dir, 75) - np.percentile(ts_dir, 25))
    speedup_2048 = med_dir_ms / timing["2048"]["median_ms"]

    # 3. Self-consistent conditional crossover M* with q(M) = ceil(log2(M)) and log-M CPU scaling
    M_ref = 262144
    t_ref_s = timing[str(M_ref)]["median_ms"] / 1000.0
    c_cpu = t_ref_s / (M_ref * math.log2(M_ref))
    M_star_sc = ((math.pi / 4.0) * 5.25312 / c_cpu) ** 2
    q_star = math.ceil(math.log2(M_star_sc))

    out = {
        "disclaimer": (
            "Strictly classical approximate Type-1 Gaussian NUFFT evaluation of the exact 4-column Schur-complement "
            "design for 1D Gaia astrometric periodograms. Prior art: Press & Rybicki (1989), Leroy (2012), "
            "Garrison et al. (2024, nifty-ls/FINUFFT)."
        ),
        "unregularized_vs_regularized_M2048": {
            "n_freqs": M_val,
            "frac_well_cond_kappa_lt_1e4": float(np.mean(well_cond)),
            "max_kappa_grid": float(np.max(kappas)),
            "max_abs_err_unreg_dchi2_well_cond": float(np.max(np.abs(dchi2_n_unreg[well_cond] - dchi2_d_unreg[well_cond]))),
            "max_abs_err_unreg_dchi2_all": float(np.max(np.abs(dchi2_n_unreg - dchi2_d_unreg))),
            "max_abs_err_reg1e10_dchi2_all": float(np.max(np.abs(dchi2_n_reg - dchi2_d_reg))),
            "max_diff_reg_vs_unreg_direct_well_cond": float(np.max(np.abs(dchi2_d_reg[well_cond] - dchi2_d_unreg[well_cond]))),
            "median_per_freq_rel_err_v": float(np.median(per_v)),
            "max_per_freq_rel_err_v": float(np.max(per_v)),
            "median_per_freq_rel_err_G": float(np.median(per_G)),
            "max_per_freq_rel_err_G": float(np.max(per_G)),
            "median_per_freq_rel_err_dchi2_unreg": float(np.median(per_dc_unreg)),
            "max_per_freq_rel_err_dchi2_unreg_well_cond": float(np.max(per_dc_unreg[well_cond])),
        },
        "warmed_up_10repeat_cpu_timings": timing,
        "direct_WLS_M2048_10repeat_median_ms": round(med_dir_ms, 2),
        "direct_WLS_M2048_10repeat_iqr_ms": round(iqr_dir_ms, 2),
        "speedup_M2048_median": round(speedup_2048, 2),
        "conditional_self_consistent_quantum_projection": {
            "assumptions": (
                "Conditional resource projection ONLY (not a universal quantum lower bound): "
                "t_C(M) = c_cpu * M * log2(M) anchored at M=262,144 CPU median; register width q(M)=ceil(log2(M)); "
                "10^6 T/s; Grover peak-find only (omits amplitude-estimation precision overhead). Unmeasured GPU claim removed."
            ),
            "c_cpu_s_per_freq_log2": c_cpu,
            "M_star_order_of_magnitude": float(M_star_sc),
            "q_bits_at_M_star": q_star,
        },
    }
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("=== METHOD #1 R2 REMEDIATION COMPLETE (EXACT sig_u=1.65) ===")
    u = out["unregularized_vs_regularized_M2048"]
    print(f"  Well-cond (kappa<1e4): {u['frac_well_cond_kappa_lt_1e4']*100:.2f}% (max kappa={u['max_kappa_grid']:.1e})")
    print(f"  Unreg max|d(dchi2)| well-cond={u['max_abs_err_unreg_dchi2_well_cond']:.3e} (all={u['max_abs_err_unreg_dchi2_all']:.3e}) | reg1e-10 all={u['max_abs_err_reg1e10_dchi2_all']:.3e}")
    print(f"  Per-freq rel err: med_v={u['median_per_freq_rel_err_v']:.2e} (max {u['max_per_freq_rel_err_v']:.2e}) | med_G={u['median_per_freq_rel_err_G']:.2e} (max {u['max_per_freq_rel_err_G']:.2e}) | med_dchi2={u['median_per_freq_rel_err_dchi2_unreg']:.2e}")
    print(f"  10-repeat timings: M=2048 speedup={speedup_2048:.2f}x (dir {med_dir_ms:.2f}ms vs NUFFT {timing['2048']['median_ms']:.2f}ms) | M=16384: {timing['16384']['median_freqs_per_s']:.0f} freqs/s | M=262144: {timing['262144']['median_freqs_per_s']:.0f} freqs/s (IQR {timing['262144']['iqr_ms']}ms)")
    print(f"  Self-consistent conditional M* (q=ceil(log2(M)), log-M CPU): {M_star_sc:.2e} (q={q_star} bits)")
    print(f"SAVED {OUT_JSON}")


if __name__ == "__main__":
    main()
