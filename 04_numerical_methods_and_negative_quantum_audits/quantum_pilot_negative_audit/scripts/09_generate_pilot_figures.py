"""
09_generate_pilot_figures.py
Generates 2 high-resolution publication-grade multi-panel figures summarizing ALL 3 Pillars:
  Fig 1: FTQC Resource & Crossover Barrier (G1 bit-width sweep, G3 Grover M* vs classical CPU/H100,
         G4 Measured Classical AMS 0.23s vs FTQC QAE 1.1-10.9 yr)
  Fig 2: Live Hardware & Classical Gaia DR4 Upgrades (G5 Quantinuum H2-1E 8/8 real stars,
         G5 Live Real QPU QuTech Tuna-9 40,960 shots + coherent q[1] Z-drift diagnosis,
         G6 P3 Mira vs Cepheid 2D-Sky GP vs Chromaticity ROC AUC=0.9363!)
Saves to BOTH project figures/ AND conversation Artifact Directory for direct report embedding.
"""
import json, pathlib, shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208")
ART = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3")
FIG_DIR = ROOT / "figures"
FIG_DIR.mkdir(exist_ok=True)

d4 = json.loads((ROOT / "results" / "04_p2_xover_quantization_ftqc_ams.json").read_text(encoding="utf-8"))
d5 = json.loads((ROOT / "results" / "05_classical_gaia_dr4_upgrades.json").read_text(encoding="utf-8"))
d7 = json.loads((ROOT / "results" / "07_live_azure_h2e_8gaia_verified.json").read_text(encoding="utf-8"))
d8 = json.loads((ROOT / "results" / "08_live_tuna9_5jobs_verified.json").read_text(encoding="utf-8"))

plt.rcParams.update({"font.size": 9.5, "axes.grid": True, "grid.alpha": 0.28})

# ==============================================================================
# FIGURE 1: PILLAR 1 — QUANTUM BARRIER & FTQC CROSSOVER AUDIT (G1, G3, G4)
# ==============================================================================
fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.7), dpi=180)

# Panel A: G1 Fixed-Point Quantization Sweep on 4 Real Gaia DR4 Stars
ax = axes[0]
bits = [8, 12, 16, 20, 24, 28, 32]
colors = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd"]
labels_short = {
    "I1_BD13_103_SB": "BD-13 103 (SB*, n=41)",
    "I2_TYC2694_Alias": "TYC 2694-66-1 (Alias, n=108)",
    "I3_DL_Del_Mira": "V* DL Del (Mira, n=81)",
    "I7_P7_Null_0": "P7 Null 0 (Clean, n=109)",
}
for idx, (k, v) in enumerate(d4["G1_quantization_audit"].items()):
    errs = [v["by_frac_bits"][str(b)]["max_abs_err_dchi2"] for b in bits]
    ax.semilogy(bits, errs, "o-", color=colors[idx], lw=2, ms=5, label=labels_short.get(k, k))
ax.axhline(0.01, color="k", ls="--", lw=1.4, label="G1 tol = 0.01 $\\Delta\\chi^2$")
ax.axvline(20, color="#d62728", ls=":", lw=1.5, label="$b_{\\mathrm{frac}}^* = 20$ ($b_{\\mathrm{tot}}^*=28$)")
ax.set_title("A. Gate G1: Empirical Fixed-Point Bit Width\n(4 Real Gaia DR4 Stars)", fontweight="bold")
ax.set_xlabel("Fractional Bit Width $b_{\\mathrm{frac}}$")
ax.set_ylabel("Max $|\\Delta(\\Delta\\chi^2)|$ vs float64")
ax.legend(fontsize=7.6, loc="lower left")

# Panel B: G3 FTQC Grover vs Classical Wall-Clock Runtime (n=41, b=28, 21.6M T-gates Gidney)
ax = axes[1]
M_arr = np.logspace(3, 21, 200)
R_cpu = d4["G3_measured_classical_torch_tpl_per_s"]
R_h100 = 3.3e8
T_gid = d4["G3_ftqc_oracle_resources"]["T_count_gidney_optimistic"]
t_cpu = M_arr / R_cpu
t_h100 = M_arr / R_h100
t_q_1e4 = (np.pi / 4.0) * np.sqrt(M_arr) * (T_gid / 1e4)
t_q_1e6 = (np.pi / 4.0) * np.sqrt(M_arr) * (T_gid / 1e6)
t_q_1e8 = (np.pi / 4.0) * np.sqrt(M_arr) * (T_gid / 1e8)

ax.loglog(M_arr, t_cpu, "-", color="#1f77b4", lw=2.3, label=f"Measured Local CPU ({R_cpu/1e3:.0f}k/s)")
ax.loglog(M_arr, t_h100, "-", color="#2ca02c", lw=2.3, label="Single H100 GPU (330M/s)")
ax.loglog(M_arr, t_q_1e4, "--", color="#7f7f7f", lw=1.6, label="FTQC $10^4$ T/s (Babbush)")
ax.loglog(M_arr, t_q_1e6, "--", color="#d62728", lw=2.2, label="FTQC $10^6$ T/s (Optimistic)")
ax.loglog(M_arr, t_q_1e8, ":", color="#ff7f0e", lw=1.8, label="FTQC $10^8$ T/s (Extreme)")
ax.axvspan(1e6, 1e12, color="#e0f3db", alpha=0.35, label="Physical Gaia $M \\in [10^6, 10^{12}]$")
ax.axhline(365.25 * 86400, color="k", ls="-.", lw=0.9, alpha=0.5)
ax.text(2e3, 4.5e7, "1 year", fontsize=8, color="k", alpha=0.7)
ax.set_title("B. Gate G3: Grover FTQC Crossover (DEAD-END)\n($b=28$, $n=41$, 21.6M T/oracle, $M^*_{\\mathrm{H100}}=3.1\\times 10^{19}$)", fontweight="bold")
ax.set_xlabel("Template Bank Size $M$ per Star")
ax.set_ylabel("Wall-Clock Time per Star [s]")
ax.set_ylim(1e-5, 1e14)
ax.legend(fontsize=7.1, loc="lower right")

# Panel C: G4 Classical AMS (0.23s) vs FTQC QAE (1.1 - 10.9 Years!)
ax = axes[2]
cats = ["Classical AMS\n(Measured CPU)\n$p=10^{-7}$", "Classical AMS\n($p=10^{-9}$)", "FTQC QAE\n(Circ-only $10^6$ T/s)\n$p=10^{-7}$", "FTQC QAE\n(Ecc Nested)\n$p=10^{-7}$", "FTQC QAE\n(Ecc Nested)\n$p=10^{-9}$"]
q7 = d4["G4_qae_vs_ams_comparison"]["p=1e-07"]
q9 = d4["G4_qae_vs_ams_comparison"]["p=1e-09"]
vals = [q7["t_classical_AMS_measured_s"], q9["t_classical_AMS_measured_s"], q7["t_QAE_circ_only_1e6Ts_s"], q7["t_QAE_ecc_nested_1e6Ts_s"], q9["t_QAE_ecc_nested_1e6Ts_s"]]
bar_c = ["#2ca02c", "#2ca02c", "#ff7f0e", "#d62728", "#8c1515"]
bars = ax.bar(range(len(vals)), vals, color=bar_c, edgecolor="black", lw=0.8)
ax.set_yscale("log")
ax.set_xticks(range(len(vals)))
ax.set_xticklabels(cats, fontsize=7.5)
ax.set_ylabel("Wall-Clock Time per Schedule [s]")
ax.set_title("C. Gate G4: Rare-Tail FAP ($10^{-7}, 10^{-9}$)\nAMS (0.23 s) Crushes QAE by $10^8\\times$–$10^9\\times$", fontweight="bold")
for b_i, v in zip(bars, vals):
    lbl = f"{v:.2f}s" if v < 10 else (f"{v/86400:.0f}d" if v < 3e7 else f"{v/(365.25*86400):.1f} yr")
    ax.text(b_i.get_x() + b_i.get_width()/2, v * 1.45, lbl, ha="center", va="bottom", fontsize=8, fontweight="bold")
ax.set_ylim(0.05, 5e9)

fig.tight_layout()
p1_repo = FIG_DIR / "fig1_gaia_quantum_xover_and_ams.png"
p1_art = ART / "fig1_gaia_quantum_xover_and_ams.png"
fig.savefig(p1_repo, bbox_inches="tight")
shutil.copy2(p1_repo, p1_art)
plt.close(fig)

# ==============================================================================
# FIGURE 2: PILLAR 2 (H2-1E + REAL TUNA-9) & PILLAR 3 (P3 MIRA VS CEPHEID GP!)
# ==============================================================================
fig, axes = plt.subplots(1, 3, figsize=(16.0, 4.9), dpi=180)

# Panel A: Gate G5 — Azure Quantinuum H2-1E (8/8 Real Gaia DR4 Stars, Prepaid-QROM + Comparator)
ax = axes[0]
insts = d7["per_instance"]
x = np.arange(len(insts))
w = 0.27
u_vals = [r["p_uniform"] for r in insts]
id_vals = [r["p_ideal_exact"] for r in insts]
h2_vals = [r["p_h2e_observed"] for r in insts]
h2_lo = [r["p_h2e_observed"] - r["wilson95"][0] for r in insts]
h2_hi = [r["wilson95"][1] - r["p_h2e_observed"] for r in insts]
short_nm = ["BD-13\n(Long)", "TYC2694\n(G1)", "DL Del\n(G1)", "P6 NSS0\n(G1)", "P7 NSS0\n(Long)", "P7 NSS1\n(G1)", "P7 Null0\n(G1)", "P7 Null1\n(Long)"]
ax.bar(x - w, u_vals, width=w, color="#bdbdbd", edgecolor="k", lw=0.6, label="Uniform Random")
ax.bar(x, id_vals, width=w, color="#9ecae1", edgecolor="k", lw=0.6, label="Ideal QROM+Cmp")
ax.bar(x + w, h2_vals, width=w, color="#1f77b4", edgecolor="k", lw=0.7, yerr=[h2_lo, h2_hi], capsize=2.5, label="Quantinuum H2-1E\n(8/8 PASS, +54.7 pp)")
ax.set_xticks(x)
ax.set_xticklabels(short_nm, fontsize=7.3)
ax.set_ylim(0, 1.15)
ax.set_ylabel("Marked Template Recovery Prob.")
ax.set_title("A. Gate G5: Quantinuum H2-1E Emulator (8/8 Stars)\nPrepaid-QROM + 3-bit Comparator (NOT Speedup!)", fontweight="bold")
ax.legend(fontsize=7.3, loc="lower right")

# Panel B: Gate G5 — Live Real QPU QuTech Delft Tuna-9 (40,960 Shots, 0% Postselection)
ax = axes[1]
t_keys = ["01_uniform_null", "02_bd13_g1_mincz", "03_bd13_g1_swap_std", "04_bd13_g2_mincz", "05_k2of8_exact100_mincz"]
t_lbls = ["Uniform\n0 CZ", "BD-13 G1\n16 CZ\n(q1 drift!)", "BD-13 G1\n24 CZ\n(SWAP)", "BD-13 G2\n32 CZ\n(rephased!)", "K=2/8\n9 CZ\n(Lean 100%)"]
t_obs = [d8["summary"][k]["p_observed"] for k in t_keys]
t_se = [1.96 * d8["summary"][k]["se"] for k in t_keys]
t_id = [d8["summary"][k]["p_ideal"] for k in t_keys]
t_un = [d8["summary"][k]["p_uniform"] for k in t_keys]
xt = np.arange(len(t_keys))
ax.bar(xt - 0.25, t_un, width=0.25, color="#bdbdbd", edgecolor="k", lw=0.6, label="Uniform")
ax.bar(xt, t_id, width=0.25, color="#fdae6b", edgecolor="k", lw=0.6, label="Ideal")
ax.bar(xt + 0.25, t_obs, width=0.25, color="#d95f02", edgecolor="k", lw=0.7, yerr=t_se, capsize=3, label="LIVE Tuna-9 QPU (8192 sh)")
for i, v in enumerate(t_obs):
    ax.text(xt[i] + 0.25, v + t_se[i] + 0.025, f"{100*v:.1f}%", ha="center", fontsize=7.7, fontweight="bold")
ax.set_xticks(xt)
ax.set_xticklabels(t_lbls, fontsize=7.6)
ax.set_ylim(0, 1.15)
ax.set_ylabel("Raw Marked Probability (0% PS)")
ax.set_title("B. LIVE Real QPU QuTech Tuna-9 (40,960 Shots)\n$K=2/8$: 73.3% (+101$\\sigma$) & $+95.6^\\circ$/CCZ q[1] Drift", fontweight="bold")
ax.legend(fontsize=7.3, loc="upper left")

# Panel C: Gate G6 (CLASSICAL!) — P3 Mira vs Compact Cepheid 2D-Sky GP vs Chromaticity Separation
ax = axes[2]
rows_p3 = d5["P3_mira_2dsky_gp_chromatic_cv"]["per_star"]
miras = [r for r in rows_p3 if r["group"] == "MIRA"]
cephs = [r for r in rows_p3 if r["group"] == "CEPHEID"]
ax.scatter([r["dlpd_m2_vs_m0"] for r in cephs], [r["dlpd_m3_vs_m2"] for r in cephs],
           c="#1f77b4", s=65, marker="s", edgecolor="k", lw=0.7, label=f"Compact Cepheids (N={len(cephs)})\nmed Chrom=+12.1, 2D-GP=-0.3")
ax.scatter([r["dlpd_m2_vs_m0"] for r in miras], [r["dlpd_m3_vs_m2"] for r in miras],
           c="#d62728", s=75, marker="o", edgecolor="k", lw=0.7, label=f"Miras (N={len(miras)})\nmed Chrom=-4.1, 2D-GP=+17.7")
ax.axhline(5.0, color="#d62728", ls="--", lw=1.3, label="G6 threshold ($\\Delta$LPD = +5)")
ax.axvline(0.0, color="k", ls=":", lw=1.0, alpha=0.6)
ax.set_xlabel("Pure Chromaticity CV $\\Delta$LPD ($M_2 - M_0$)")
ax.set_ylabel("Pure 2D-Sky Convection GP CV $\\Delta$LPD ($M_3 - M_2$)")
ax.set_title("C. Gate G6 (CLASSICAL): P3 Mira vs Cepheid\n5-Fold Blocked CV (AUC = 0.9363, $p = 4.45\\times 10^{-5}$)", fontweight="bold")
ax.legend(fontsize=7.3, loc="upper right")

fig.tight_layout()
p2_repo = FIG_DIR / "fig2_hardware_h2e_tuna9_and_p3_mira.png"
p2_art = ART / "fig2_hardware_h2e_tuna9_and_p3_mira.png"
fig.savefig(p2_repo, bbox_inches="tight")
shutil.copy2(p2_repo, p2_art)
plt.close(fig)
print("GENERATED BOTH FIGURES:", p1_repo, p2_repo, flush=True)
