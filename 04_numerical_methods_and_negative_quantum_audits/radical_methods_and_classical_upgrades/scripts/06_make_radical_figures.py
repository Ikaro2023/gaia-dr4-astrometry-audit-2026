"""
Step 6: Generate Publication-Grade Multi-Panel Figures for All 3 Radical Methods
from verified JSON outputs (read-only) -> figures/ AND side-thread brain artifacts dir.
"""
import json
import shutil
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_radical_methods_20261208")
RES = BASE / "results"
FIG_DIR = BASE / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
ART_DIR = Path(r"C:\Users\OFFICE3\.gemini\antigravity\brain\f41be9d4-5fce-4906-8e25-40209f8b5459")
ART_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "legend.fontsize": 8.2,
    "figure.facecolor": "white",
})


def make_fig1():
    d = json.loads((RES / "03_method1_lcu_qsp_and_nufft.json").read_text(encoding="utf-8"))
    d_aer = json.loads((RES / "03b_method1_signed_lcu_aer.json").read_text(encoding="utf-8"))

    fig, axes = plt.subplots(1, 3, figsize=(15.2, 4.5), dpi=240)

    # Panel A: G1.1 Kapteyn truncation vs eccentricity
    ax = axes[0]
    eccs = [0.30, 0.50, 0.60, 0.70, 0.80, 0.90, 0.95]
    colors = {4: "#94a3b8", 8: "#dc2626", 16: "#ea580c", 32: "#ca8a04", 64: "#16a34a", 128: "#2563eb", 256: "#7c3aed"}
    for H in [4, 8, 16, 32, 64, 128, 256]:
        errs = [max(d["G1_1_kapteyn_truncation"][f"e={e:.2f}"]["by_H"][str(H)]["max_err"], 1e-15) for e in eccs]
        lw = 2.6 if H == 8 else 1.5
        ls = "-" if H != 8 else "--"
        ax.semilogy(eccs, errs, marker="o", ms=4, lw=lw, ls=ls, color=colors[H], label=f"H={H}")
    ax.axhline(1e-3, color="black", ls=":", lw=1.3, label="1e-3 tol")
    ax.set_xlabel("Orbital Eccentricity e")
    ax.set_ylabel("Max Kapteyn Truncation Error")
    ax.set_title("(a) G1.1: H=8 Claim Falsified (Fails e > 0.30)")
    ax.set_ylim(1e-10, 1.0)
    ax.legend(ncol=2, loc="lower right", frameon=True, framealpha=0.9)

    # Panel B: G1.2 G(w) conditioning & factorization failure
    ax = axes[1]
    stars = ["BD13_103_SB", "TYC2694_Alias", "P7_Null_0"]
    labels = ["BD-13 103\n(n=41)", "TYC 2694\n(n=108)", "P7 Null 0\n(n=109)"]
    diag_err = [d["G1_2_G_conditioning_and_factorization"][s]["diag_G_median_rel_err_pct"] for s in stars]
    iso_err = [d["G1_2_G_conditioning_and_factorization"][s]["iso_F2_median_rel_err_pct"] for s in stars]
    kappas = [d["G1_2_G_conditioning_and_factorization"][s]["kappa_max"] for s in stars]
    x = np.arange(len(stars))
    w = 0.35
    b1 = ax.bar(x - w / 2, diag_err, w, color="#f59e0b", edgecolor="#92400e", label="Diag G(w) Approx Error")
    b2 = ax.bar(x + w / 2, iso_err, w, color="#dc2626", edgecolor="#7f1d1d", label="Isotropic |F|^2 Error")
    ax.axhline(5.0, color="black", ls="--", lw=1.2, label="5% Kill Gate (G1.2)")
    for i, kmax in enumerate(kappas):
        ax.text(x[i], max(diag_err[i], iso_err[i]) + 1.2, f"kappa_max\n= {kmax:.0f}", ha="center", va="bottom", fontsize=8, fontweight="bold", color="#7f1d1d")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Median Relative Error in Delta chi^2 (%)")
    ax.set_ylim(0, 34)
    ax.set_title("(b) G1.2: Clean LCU Factorization Killed (3/3)")
    ax.legend(loc="upper right", frameon=True)

    # Panel C: G1.4 Classical Exact-G Schur-NUFFT vs G1.5 Quantum Crossover
    ax = axes[2]
    M_grid = np.logspace(3, 16, 200)
    # Measured CPU NUFFT throughput: ~3.3e5 freqs/s (0.95 s at M=262,144)
    t_nufft = M_grid / 2.75588e5
    # Quantum Exact 1D Profile chi^2 (105.06 s / mark * sqrt(M))
    t_q_exact = 105.062 * np.sqrt(M_grid)
    # Quantum Toy |F|^2 PhaseGrad (wrong statistic!)
    t_q_toy = 0.276 * np.sqrt(M_grid)
    ax.loglog(M_grid, t_nufft, lw=2.4, color="#16a34a", label="Classical Exact-G Schur-NUFFT (CPU)")
    ax.loglog(M_grid, t_q_exact, lw=2.4, color="#dc2626", label="Quantum Exact 1D Profile-chi^2 (10^6 T/s)")
    ax.loglog(M_grid, t_q_toy, lw=1.8, ls="--", color="#9333ea", label="Toy |F|^2 PhaseGrad (wrong stat)")
    # Plot actual measured CPU NUFFT points
    m_meas = [16384, 65536, 262144]
    t_meas = [d["G1_4_exact_G_schur_nufft"]["scaling_cpu"][str(m)]["wall_clock_ms"] / 1000.0 for m in m_meas]
    ax.scatter(m_meas, t_meas, color="#15803d", s=55, zorder=5, edgecolor="white", label="Measured DR4 CPU NUFFT")
    ax.axvline(7.45e14, color="#dc2626", ls=":", lw=1.3)
    ax.text(2.5e14, 1e-2, "M* = 7.45e14\n(DEAD-END)", color="#991b1b", fontsize=8, fontweight="bold", ha="right")
    ax.set_xlabel("Frequency Grid Size M")
    ax.set_ylabel("Wall-Clock Runtime (s)")
    ax.set_title("(c) G1.4/G1.5: Classical NUFFT vs Quantum M*")
    ax.legend(loc="upper left", frameon=True, framealpha=0.9)

    fig.suptitle(
        f"Method #1 Audit: Quantum LCU/QSP = DEAD-END (Aer Signed-LCU Exactness {d_aer['max_block_encoding_err']:.1e}) | Classical Exact-G Schur-NUFFT = Verified Upgrade",
        fontsize=11.5, fontweight="bold", y=1.01,
    )
    fig.tight_layout()
    out1 = FIG_DIR / "fig1_method1_lcu_qsp_vs_schur_nufft.png"
    fig.savefig(out1, bbox_inches="tight")
    shutil.copy2(out1, ART_DIR / out1.name)
    plt.close(fig)
    print(f"Saved {out1}")


def make_fig2():
    d = json.loads((RES / "05_method2_ac_sqd_vs_hci.json").read_text(encoding="utf-8"))
    fig, axes = plt.subplots(1, 3, figsize=(15.2, 4.6), dpi=240)

    # Panel A: G2.4 Magnetic Field Sweep & Singlet-Triplet Crossing
    d_rem2 = json.loads((RES / "05c_method2_remediation.json").read_text(encoding="utf-8"))
    ax = axes[0]
    rows = d["G2_4_magnetic_field_sweep_12q"]["rows"]
    B = [r["B_MG"] for r in rows]
    E0 = [r["E_Sz0_Ha"] for r in rows]
    E1 = [r["E_Sz_m1_Ha"] for r in rows]
    Bc = d_rem2["Bc_exact_brentq_MG"]
    ax.plot(B, E0, "o-", lw=2.2, color="#2563eb", label="Singlet (<S^2>=0, D=225)")
    ax.plot(B, E1, "s-", lw=2.2, color="#dc2626", label="Triplet (<S^2>=2, D=120)")
    if Bc is not None:
        ax.axvline(Bc, color="#0f766e", ls="--", lw=1.5, label=f"Exact Bc = {Bc:.1f} MG")
    gt = d["Gate6_london_giao_gauge_invariance"]
    ax.text(
        0.04, 0.08,
        f"London GIAO shift err:\n  {gt['abs_diff_GIAO_Ha']:.2e} Ha (PASS)\nNaive non-GIAO err:\n  {gt['abs_diff_noGIAO_Ha']:.2e} Ha (FAIL)",
        transform=ax.transAxes, fontsize=7.8,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#f0fdf4", edgecolor="#16a34a", alpha=0.95),
    )
    ax.set_xlabel("Magnetic Field B (MG)")
    ax.set_ylabel("FCI Ground-State Energy (Ha)")
    ax.set_title("(a) G2.4 & Gate 6: Complex-Hermitian Crossing & GIAO")
    ax.legend(loc="upper right", frameon=True)

    # Panel B: G2.3 Real DR4 White Dwarf Astrometric log(g) Kill-Test
    ax = axes[1]
    pa = d["G2_3_astrometric_wd_ac_bounds"]
    names = [
        "Std Spec/Phot\n(benchmark)",
        "Stein 2051 B\n(HST microlens)",
        "van Maanen 2\n(DR4 best v_gr)",
        "LAWD 37\n(McGill+23)",
        "LAWD 96\n(DR4 DAP mag)",
    ]
    vals = [
        0.050,
        pa["published_microlensing_benchmarks"]["Stein_2051B_Sahu2017"]["sigma_logg_dex"],
        pa["van_maanen_2_DZ"]["sigma_logg_full_vgr_dex"],
        pa["published_microlensing_benchmarks"]["LAWD_37_McGill2023"]["sigma_logg_dex"],
        pa["LAWD_96_DAP_magnetic"]["sigma_logg_full_vgr_dex"],
    ]
    bar_cols = ["#16a34a", "#f59e0b", "#ea580c", "#dc2626", "#991b1b"]
    y_pos = np.arange(len(names))
    ax.barh(y_pos, vals, color=bar_cols, edgecolor="black", lw=0.6)
    ax.axvline(0.05, color="#15803d", ls="--", lw=1.4, label="0.05 dex standard")
    for i, v in enumerate(vals):
        ax.text(v + 0.008, y_pos[i], f"{v:.3f} dex", va="center", fontsize=8.3, fontweight="bold")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.set_xlim(0, 0.40)
    ax.set_xlabel("Surface Gravity Uncertainty sigma(log g) [dex]")
    ax.set_title("(b) G2.3: AC Coupling Falsified (0/19 Beat 0.05 dex)")

    # Panel C: G2.5 / Gate 8: 16-qubit Complex-SQD vs Deterministic Classical HCI
    ax = axes[2]
    b16 = d["G2_5_Gates7_8_sqd_vs_classical_hci"]["16q_B100MG_Sz0"]
    fkeys = list(b16["classical_hci"].keys())
    ks = [b16["classical_hci"][fk]["K"] for fk in fkeys]
    hci_e = [max(b16["classical_hci"][fk]["err_Ha"], 1e-12) for fk in fkeys]
    ora_e = [max(b16["ideal_fci_oracle_sqd"]["shots=10000"][fk]["median_err_Ha"], 1e-12) for fk in fkeys]
    aer0 = [max(b16["qiskit_aer_sqd"]["p=0"]["shots=10000"]["subspaces"][fk]["median_err_Ha"], 1e-12) for fk in fkeys]
    aer3 = [max(b16["qiskit_aer_sqd"]["p=1e-03"]["shots=10000"]["subspaces"][fk]["median_err_Ha"], 1e-12) for fk in fkeys]
    aer2 = [max(b16["qiskit_aer_sqd"]["p=1e-02"]["shots=10000"]["subspaces"][fk]["median_err_Ha"], 1e-12) for fk in fkeys]

    ax.semilogy(ks, hci_e, "o-", lw=2.5, color="#16a34a", label="Classical Selected-CI (CIPSI)")
    ax.semilogy(ks, ora_e, "s--", lw=1.8, color="#2563eb", label="Ideal FCI-Oracle SQD (1e4)")
    ax.semilogy(ks, aer0, "^:", lw=1.8, color="#7c3aed", label="Qiskit Aer SQD (p=0)")
    ax.semilogy(ks, aer3, "D-", lw=2.0, color="#ea580c", label="Qiskit Aer SQD (p=1e-3)")
    ax.semilogy(ks, aer2, "X-", lw=2.2, color="#dc2626", label="Qiskit Aer SQD (p=1e-2)")
    ax.axhline(1.6e-3, color="#475569", ls=":", lw=1.2, label="Chem. acc. (1.6 mHa)")
    ax.axhline(4.56e-5, color="#0f172a", ls="-.", lw=1.1, label="Spec. acc. (10 cm^-1)")
    ax.set_xlabel("Matched Subspace Size K (out of D = 784, 16 qubits)")
    ax.set_ylabel("|E - E_FCI| (Ha)")
    ax.set_title("(c) G2.5 / Gate 8: SQD vs Classical HCI (16q, 100 MG)")
    ax.legend(loc="lower left", fontsize=7.3, frameon=True, framealpha=0.92)

    fig.suptitle(
        "Method #2 Audit: Complex-Hermitian GIAO Physics = PASS | AC Coupling & SQD Speedup vs HCI = DEAD-END",
        fontsize=11.5, fontweight="bold", y=1.01,
    )
    fig.tight_layout()
    out2 = FIG_DIR / "fig2_method2_magnetic_sqd_vs_hci.png"
    fig.savefig(out2, bbox_inches="tight")
    shutil.copy2(out2, ART_DIR / out2.name)
    plt.close(fig)
    print(f"Saved {out2}")


def make_fig3():
    d = json.loads((RES / "04_method3_astroqec_and_qso_vtheta.json").read_text(encoding="utf-8"))
    d_rem = json.loads((RES / "04b_method3_remediation.json").read_text(encoding="utf-8"))
    fig, axes = plt.subplots(1, 3, figsize=(15.4, 4.7), dpi=240)

    # Panel A: G3.4 Real DR4 QSO Angular Covariance V(theta) — PROPER 12-HEALPix Delete-Region JK!
    ax = axes[0]
    qso = d_rem["P0_1_P0_2_proper_delete_region_qso_vtheta"]
    bins = qso["bins"]
    mids = [0.5 * (b["theta_lo_deg"] + b["theta_hi_deg"]) for b in bins]
    Vs = [b["V_uas2"] for b in bins]
    se_jk = [b["se_proper_delete_region_jk_uas2"] for b in bins]
    p05 = qso["pooled_lt_0p5deg_proper_jk"]
    ax.errorbar(mids, Vs, yerr=se_jk, fmt="o-", color="#2563eb", ecolor="#1e40af", capsize=4, lw=2.0, label="Real DR4 QSO V(theta) +/- 12-Pix JK")
    ax.axhline(0.0, color="black", ls="--", lw=1.2)
    ax.axhline(100.0, color="#dc2626", ls=":", lw=1.6, label="EDR3 Lindegren ref (100 uas^2)")
    ax.axhline(p05["V_95_one_sided_UL_jk_uas2"], color="#ea580c", ls="-.", lw=1.4, label=f"DR4 <0.5 deg 95% JK UL ({p05['V_95_one_sided_UL_jk_uas2']:.1f})")
    ax.set_xscale("log")
    ax.set_xlabel("Pair Separation theta (deg)")
    ax.set_ylabel("Angular Covariance V(theta) [uas^2]")
    ax.set_title("(a) G3.4: Real DR4 58k-QSO V(theta) (Proper 12-Pix JK)")
    ax.text(
        0.42, 0.05,
        "Illustrative Z2 Sensitivity (<0.5 deg UL):\n  rho=1.0 (cancels):  Z2 = -2.66s\n  rho=0.9 (10% unc.): Z2 = -1.90s\n  EDR3 100 uas^2 NOT excluded (<0.5 deg)",
        transform=ax.transAxes, fontsize=7.2,
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#fff7ed", edgecolor="#ea580c"),
    )
    ax.legend(loc="upper right", fontsize=7.3, frameon=True)

    # Panel B: G3.1 Real Gaia DR4 ZP-v5 Graph Bottlenecks & Diagnostics
    ax = axes[1]
    edges = d["real_zpv5_edge_diagnostics"]
    levs = [e["leverage_h"] for e in edges]
    l2t = [e["L2_studentized_t"] for e in edges]
    l1r = [e["L1_norm_resid"] for e in edges]
    x = np.arange(len(edges))
    ax.bar(x - 0.25, l2t, 0.25, color="#2563eb", label="L2 Standardized |t|")
    ax.bar(x, l1r, 0.25, color="#16a34a", label="L1 LAD |r|/sigma")
    ax2 = ax.twinx()
    ax2.plot(x + 0.15, levs, "D--", color="#dc2626", lw=1.6, ms=6, label="Leverage h_e")
    ax2.set_ylabel("Edge Leverage h_e", color="#dc2626")
    ax2.set_ylim(0, 1.30)
    ax2.spines["top"].set_visible(False)
    ax.set_xticks(x)
    ax.set_xticklabels(["QSO", "8GC", "LMC", "SMC", "WD", "WB", "EB"], fontsize=8.5)
    ax.set_ylabel("Edge Tension Statistic (sigma)")
    ax.set_ylim(0, 4.15)
    ax.set_title("(b) G3.1: Real ZP-v5 (lam=2): h>0.98 Bottlenecks")
    h1, l1_lbl = ax.get_legend_handles_labels()
    h2, l2_lbl = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1_lbl + l2_lbl, loc="upper center", ncol=3, fontsize=7.1, frameon=True)

    # Panel C: G3.5 Two-Edge Simultaneous Corruption (N=1,000 paired: 1-pass L2 vs Seq-Del L2 vs L1 LAD)
    ax = axes[2]
    g35 = d_rem["P1_3_G35_1000_trials_with_seq_deletion_L2"]
    scenarios = [
        ("K3,3 (lam=3)\nAdj Same", "K33_lam3__Adj_SameSign_12uas"),
        ("K6 (lam=5)\nAdj Same", "K6_lam5__Adj_SameSign_12uas"),
        ("K6 (lam=5)\nMixed 12/-9", "K6_lam5__Mixed_12_and_9uas"),
        ("K6 (lam=5)\nDisjoint", "K6_lam5__Disjoint_SameSign_12uas"),
    ]
    l2_1p = [g35[k]["L2_onepass_pct"] for _, k in scenarios]
    l2_sd = [g35[k]["L2_seq_deletion_pct"] for _, k in scenarios]
    l1_v = [g35[k]["L1_LAD_pct"] for _, k in scenarios]
    x = np.arange(len(scenarios))
    w = 0.25
    ax.bar(x - w, l2_1p, w, color="#94a3b8", edgecolor="#334155", label="L2 One-Pass Std.")
    ax.bar(x, l2_sd, w, color="#2563eb", edgecolor="#1e3a8a", label="L2 Seq.-Deletion")
    ax.bar(x + w, l1_v, w, color="#16a34a", edgecolor="#14532d", label="L1 LAD (One-Shot)")
    ax.text(x[0], 4.0, "2k >= lam\n(~0% break)", ha="center", va="bottom", fontsize=7.4, color="#991b1b")
    ax.text(x[1], 101.0, "+43.3 pp vs 1p\n+1.8 pp vs Seq", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#15803d")
    ax.set_xticks(x)
    ax.set_xticklabels([s[0] for s in scenarios], fontsize=8.0)
    ax.set_ylabel("Exact 2-Edge Support Recovery (%, N=1000)")
    ax.set_ylim(0, 122)
    ax.set_title("(c) G3.5: L1 vs 1-Pass & Seq.-Deletion L2 (N=1k)")
    ax.legend(loc="lower right", fontsize=7.4, frameon=True)

    fig.suptitle(
        "Method #3 Audit (Strictly Classical HodgeRank+L1): Proper 12-Pix JK | ZP-v5 Audit | L1 vs Seq-Del L2 | 110D QTDA = Lit. Dead-End",
        fontsize=10.8, fontweight="bold", y=1.01,
    )
    fig.tight_layout()
    out3 = FIG_DIR / "fig3_method3_astroqec_and_dr4_qso_vtheta.png"
    fig.savefig(out3, bbox_inches="tight")
    shutil.copy2(out3, ART_DIR / out3.name)
    plt.close(fig)
    print(f"Saved {out3}")


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
    print("ALL 3 FIGURES GENERATED & COPIED TO SIDE-THREAD ARTIFACT DIR.")
