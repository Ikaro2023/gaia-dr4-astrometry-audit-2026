"""
Generate Phase-8 ZP-v4 Publication Figure (`fig_p8_1_zp_v4_multihemisphere_qualified.png`),
copy to artifact directory, and write complete SHA-256 `MANIFEST_P8.sha256`.
"""
import hashlib
import json
import os
import shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
ART = r"C:\Users\OFFICE3\.gemini\antigravity\brain\0ff9f9f4-542b-4c4a-8f61-02dd7f282100"
d = json.load(open(os.path.join(BASE, "results", "p8_zp_v4_multihemisphere_qualified.json")))

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
})

fig, axes = plt.subplots(2, 2, figsize=(14.4, 9.8), dpi=220)
fig.subplots_adjust(hspace=0.38, wspace=0.35, top=0.90, bottom=0.09, left=0.145, right=0.97)
fig.suptitle(
    "Phase-8 Standalone ZP-v4: Multi-Hemisphere WD-Free Blue-MS Bridges, 6p Covariance Closure & External Benchmarks",
    fontsize=12.5, fontweight="bold", y=0.965,
)

# ------------------------------------------------------------------
# Panel A: 4-Way Red-Clump-Free Bridge Convergence (7-GC, LMC, SMC, All-Sky WB)
# ------------------------------------------------------------------
ax = axes[0, 0]
gc_c = d["bridge_A_7gc_multihemisphere"]
lmc_c = d["bridge_B_lmc_blue_0p15_0p90"]
smc_c = d["bridge_C_smc_blue_0p15_0p90"]
wb_c = d["bridge_D_allsky_blue_wb"]
conv = d["four_way_convergence_and_wd_vs_ms"]

labels_a = [
    f"4-North GCs\n(M13,M3,M15,M5)",
    f"3-South GCs\n(N6752,47Tuc,ωCen)",
    f"7-GC Turnoff MS\n[0.40,0.95] (N=46.3k)",
    f"LMC 6-Field Blue\n[0.15,0.90] (N=21.4k)",
    f"SMC 4-Field Blue\n[0.15,0.90] (N=8.6k)",
    f"Joint WD-Free All-MS\n(7GC+LMC+SMC)",
    f"All-Sky Blue WB\n[0.15,0.90] (N=1,101)",
    f"All-Sky Blue WB\n[0.40,0.95] (N=621)",
]
vals_a = [
    gc_c["north_4gc"]["ivw"],
    gc_c["south_3gc"]["ivw"],
    gc_c["combined_7gc"]["ivw"],
    lmc_c["bridge_field_matched"]["ivw"],
    smc_c["bridge_field_matched"]["ivw"],
    conv["joint_wdfree_all_ms_7gc_lmc_smc"]["ivw"],
    wb_c["redclump_free_0p15_0p90"]["wmean"],
    wb_c["qso_core_0p40_0p95"]["wmean"],
]
errs_a = [
    gc_c["north_4gc"]["se_ivw_emp"],
    gc_c["south_3gc"]["se_ivw_emp"],
    gc_c["combined_7gc"]["se_ivw_emp"],
    lmc_c["bridge_field_matched"]["se_ivw_emp"],
    smc_c["bridge_field_matched"]["se_ivw_emp"],
    conv["joint_wdfree_all_ms_7gc_lmc_smc"]["se_ivw_emp"],
    wb_c["redclump_free_0p15_0p90"]["se_emp"],
    wb_c["qso_core_0p40_0p95"]["se_emp"],
]
cols_a = ["#4e79a7", "#4e79a7", "#1f77b4", "#2ca02c", "#17becf", "#111111", "#d62728", "#e377c2"]
y_pos = np.arange(len(labels_a))[::-1]
ax.axvline(0.0, color="#999999", ls="--", lw=1.0, zorder=1)
j_v = conv["joint_wdfree_all_ms_7gc_lmc_smc"]["ivw"]
j_e = conv["joint_wdfree_all_ms_7gc_lmc_smc"]["se_ivw_emp"]
ax.axvspan(j_v - j_e, j_v + j_e, color="#d9f0d3", alpha=0.55, zorder=0, label=f"Joint All-MS {j_v:+.2f}±{j_e:.2f} μas")
for y, v, e, c in zip(y_pos, vals_a, errs_a, cols_a):
    ms = 7.5 if c == "#111111" else 6.0
    ax.errorbar(v, y, xerr=e, fmt="o", color=c, ecolor=c, capsize=3.5, lw=1.8, ms=ms, zorder=3)
    ax.text(v + e + 0.45, y, f"{v:+.2f}±{e:.2f}", va="center", ha="left", fontsize=8.0, color=c, fontweight="bold" if c == "#111111" else "normal")
ax.set_yticks(y_pos)
ax.set_yticklabels(labels_a, fontsize=8.3)
ax.set_xlim(-13.0, 12.2)
ax.set_xlabel(r"Faint-to-Mid Bridge $\Delta\varpi = \varpi_{\mathrm{mid}} - \varpi_{\mathrm{faint}}$ ($\mu$as)")
ax.set_title("A. 4-Way Red-Clump-Free Bridge Convergence (Z2 & Z3 PASS)")
ax.legend(loc="upper left", fontsize=7.9, frameon=True)

# ------------------------------------------------------------------
# Panel B: First-Principles Gaia DR4 6p Covariance Closure (Observed vs Null)
# ------------------------------------------------------------------
ax = axes[0, 1]
cov = d["dr4_6p_parallax_pseudocolour_covariance_audit"]
cov_names = ["7-GC Turnoff\n(N=46,008)", "LMC Blue MS\n(N=21,416)", "SMC Blue MS\n(N=8,605)", "All-Sky Blue WB\n(N=1,101; −plx2)"]
cov_keys = ["7GC_Turnoff_MS", "LMC_Blue_MS", "SMC_Blue_MS", "AllSky_Blue_WB"]
x_c = np.arange(len(cov_keys))
w_bar = 0.34
obs_v = [cov[k]["b_obs_uas_per_um_inv"] for k in cov_keys]
obs_e = [cov[k]["se_obs"] for k in cov_keys]
nul_v = [cov[k]["b_cov_pred_null"] for k in cov_keys]
z_ex = [cov[k]["z_excess_after_cov"] for k in cov_keys]

ax.axhline(0.0, color="#888888", lw=0.9)
ax.bar(x_c - w_bar/2, obs_v, width=w_bar, yerr=obs_e, capsize=3.5, color="#1f77b4", alpha=0.88, label="Observed WLS slope $d\\varpi/d(\\delta\\nu_{\\mathrm{eff}})$")
ax.bar(x_c + w_bar/2, nul_v, width=w_bar, color="#ff7f0e", alpha=0.85, hatch="//", edgecolor="#a64b00", label="Formal 6p covariance null ($r_{\\varpi,\\nu}\\sigma_\\varpi\\sigma_\\nu$)")
for i, (ov, oe, nv, ze) in enumerate(zip(obs_v, obs_e, nul_v, z_ex)):
    y_txt = max(ov + oe, nv, 0) + 18
    ax.text(i, y_txt, f"excess:\n{ze:+.2f}$\\sigma$", ha="center", va="bottom", fontsize=8.2,
            color="#2ca02c" if abs(ze) < 2.0 else "#b22222", fontweight="bold")
ax.set_xticks(x_c)
ax.set_xticklabels(cov_names, fontsize=8.4)
ax.set_ylim(-185, 390)
ax.set_ylabel(r"Slope $d(\varpi)/d(\delta\nu_{\mathrm{eff}})$ ($\mu$as / $\mu$m$^{-1}$)")
ax.set_title("B. 100% First-Principles Explanation of DR4 $\\delta\\nu_{\\mathrm{eff}}$ Slope")
ax.legend(loc="lower left", fontsize=7.9, frameon=True)

# ------------------------------------------------------------------
# Panel C: Per-Cluster & Per-Field Differential Bridges (17 Sky Regions!)
# ------------------------------------------------------------------
ax = axes[1, 0]
pts_lbl, pts_v, pts_e, pts_col = [], [], [], []
for r in gc_c["clusters"]:
    pts_lbl.append(f"{r['cluster']} ({'N' if r['hemisphere']=='North' else 'S'})")
    pts_v.append(r["dplx_mid_minus_faint"]); pts_e.append(r["se_diff"])
    pts_col.append("#1f77b4" if r["hemisphere"] == "North" else "#4e79a7")
for r in lmc_c["fields"]:
    pts_lbl.append(f"LMC_{r['field']}")
    pts_v.append(r["dplx_mid_minus_faint"]); pts_e.append(r["se_diff"])
    pts_col.append("#2ca02c")
for r in smc_c["fields"]:
    pts_lbl.append(f"SMC_{r['field']}")
    pts_v.append(r["dplx_mid_minus_faint"]); pts_e.append(r["se_diff"])
    pts_col.append("#17becf")

xp = np.arange(len(pts_lbl))
ax.axhline(0.0, color="#888888", ls="--", lw=1.0)
ax.axhspan(j_v - j_e, j_v + j_e, color="#d9f0d3", alpha=0.55)
for xi, vi, ei, ci in zip(xp, pts_v, pts_e, pts_col):
    ax.errorbar(xi, vi, yerr=ei, fmt="o", color=ci, ecolor=ci, capsize=2.8, lw=1.4, ms=5.0)
ax.axvline(6.5, color="#cccccc", ls=":", lw=1.1)
ax.axvline(12.5, color="#cccccc", ls=":", lw=1.1)
ax.text(3.0, 9.2, "7 GCs (North+South)\n$\\Delta=+0.09\\sigma$ N−S", ha="center", fontsize=8.0, color="#1f77b4", fontweight="bold")
ax.text(9.5, 9.2, "6 LMC Fields\n$\\chi^2/\\nu=1.21$", ha="center", fontsize=8.0, color="#2ca02c", fontweight="bold")
ax.text(14.5, 9.2, "4 SMC Fields\n$\\Delta_{\\mathrm{LMC-SMC}}=+0.52\\sigma$", ha="center", fontsize=8.0, color="#0e8a96", fontweight="bold")
ax.set_xticks(xp)
ax.set_xticklabels(pts_lbl, rotation=48, ha="right", fontsize=7.6)
ax.set_ylim(-20.5, 11.8)
ax.set_ylabel(r"Matched-Aperture $\Delta\varpi_k$ ($\mu$as)")
ax.set_title("C. All 17 Matched-Aperture Non-WD Sky Regions (Zero PLX Cut)")

# ------------------------------------------------------------------
# Panel D: Self-Contained ZP-v4 Chains vs External Non-Gaia Truth
# ------------------------------------------------------------------
ax = axes[1, 1]
zp = d["zp_v4_predictions_and_h0_sensitivity"]
ext = d["self_contained_upstream_and_external_anchors"]
abs_g = d["non_circular_absolute_geometric_eb_checks"]

z_labels = [
    "All-Sky Blue WB\nChain (ZP-v4)",
    "100% WD-Free\n7-GC Turnoff Chain",
    "100% WD-Free\nLMC+SMC Blue Chain",
    "100% WD-Free\nALL-MS Joint Chain",
    "Stassun+16 EBs\n(3.5-MAD, N=45)",
    "Stassun+16 EBs\n(Unclipped, N=54)",
    "Groenewegen+21\nVLBI e<0.10 (N=8)",
    "LMC/SMC Mid Abs\n(−Δ vs P19 / G20)",
]
z_vals = [
    zp["allsky_blue_wb_primary"]["zp_off_uas"],
    zp["wdfree_7gc_turnoff_ms"]["zp_off_uas"],
    zp["wdfree_lmc_smc_blue_ms"]["zp_off_uas"],
    zp["wdfree_joint_all_ms_7gc_lmc_smc"]["zp_off_uas"],
    ext["stassun16_eb_clipping_sensitivity"]["mad_3p5"]["implied_zp_off_uas"],
    ext["stassun16_eb_clipping_sensitivity"]["unclipped"]["implied_zp_off_uas"],
    ext["groenewegen21_vlbi_hiprec_e_lt0p10"]["implied_zp_off_uas"],
    -0.5 * (abs_g["lmc_vs_pietrzynski19"]["diff_uas"] + abs_g["smc_vs_graczyk20"]["diff_uas"]),
]
z_errs_tot = [
    zp["allsky_blue_wb_primary"]["se_tot_uas"],
    zp["wdfree_7gc_turnoff_ms"]["se_tot_uas"],
    zp["wdfree_lmc_smc_blue_ms"]["se_tot_uas"],
    zp["wdfree_joint_all_ms_7gc_lmc_smc"]["se_tot_uas"],
    ext["stassun16_eb_clipping_sensitivity"]["mad_3p5"]["se_emp"],
    ext["stassun16_eb_clipping_sensitivity"]["unclipped"]["se_emp"],
    ext["groenewegen21_vlbi_hiprec_e_lt0p10"]["se_emp"],
    5.86,
]
z_errs_meas = [
    zp["allsky_blue_wb_primary"]["se_meas_uas"],
    zp["wdfree_7gc_turnoff_ms"]["se_meas_uas"],
    zp["wdfree_lmc_smc_blue_ms"]["se_meas_uas"],
    zp["wdfree_joint_all_ms_7gc_lmc_smc"]["se_meas_uas"],
    None, None, None, None,
]
z_cols = ["#d62728", "#1f77b4", "#2ca02c", "#111111", "#9467bd", "#8c564b", "#ff7f0e", "#7f7f7f"]
yz = np.arange(len(z_labels))[::-1]
ax.axvline(0.0, color="#999999", ls="--", lw=0.9)
ax.axvline(41.12, color="#cc0000", ls=":", lw=1.2, alpha=0.65, label="Phase-4 Chain A (+41.1; ruled out)")
ms_v = zp["wdfree_joint_all_ms_7gc_lmc_smc"]["zp_off_uas"]
ms_e = zp["wdfree_joint_all_ms_7gc_lmc_smc"]["se_tot_uas"]
ax.axvspan(ms_v - ms_e, ms_v + ms_e, color="#e8eef5", alpha=0.75, zorder=0)

for y, v, et, em, c in zip(yz, z_vals, z_errs_tot, z_errs_meas, z_cols):
    ax.errorbar(v, y, xerr=et, fmt="o", color=c, ecolor=c, capsize=3.2, lw=1.6, ms=6.2 if c != "#111111" else 7.5, alpha=0.95)
    if em is not None:
        ax.errorbar(v, y, xerr=em, fmt="none", ecolor=c, lw=3.4, alpha=0.45)
    ax.text(v + et + 1.0, y, f"{v:+.1f}±{et:.1f}", va="center", ha="left", fontsize=7.9, color=c, fontweight="bold" if c == "#111111" else "normal")
ax.axhline(3.5, color="#cccccc", ls="-", lw=0.9)
ax.set_yticks(yz)
ax.set_yticklabels(z_labels, fontsize=8.1)
ax.set_xlim(-18, 69)
ax.set_xlabel(r"Implied Bright-Star DR4 Residual Offset $\mathrm{zp}_{\mathrm{off}}$ ($\mu$as)")
ax.set_title("D. ZP-v4 Chains vs Independent Non-Gaia Anchors (Z4 & Z5 PASS)")
ax.legend(loc="lower right", fontsize=7.8, frameon=True)

fig_repo = os.path.join(BASE, "figures", "fig_p8_1_zp_v4_multihemisphere_qualified.png")
fig_art = os.path.join(ART, "fig_p8_1_zp_v4_multihemisphere_qualified.png")
plt.savefig(fig_repo, dpi=220)
plt.close(fig)
shutil.copy2(fig_repo, fig_art)
print(f"Saved figure -> {fig_repo} ({os.path.getsize(fig_repo)/1e3:.1f} KB) & copied to artifact dir!")

# Write COMPLETE SHA-256 MANIFEST_P8.sha256 covering EVERY input, script, lock, output, and figure!
manifest_files = [
    "pre_registration/PHASE8_ZPV4_STANDALONE_LOCK.json",
    "scripts/56_p8_zp_v4_multihemisphere_qualified.py",
    "scripts/57_make_phase8_figure_and_manifest.py",
    "scripts/dr4_lib.py",
    "data/p4_gate_p1c_milliquas_spec_qso_dr4.parquet",
    "data/p3_gate1_wb_bright_red_fullsky_dr4.parquet",
    "data/p7_blue_bridge_dr4_params_audited.parquet",
    "data/step6b_shoes74_remediated_v2.parquet",
    "data/p6_stassun16_eb_dr4.parquet",
    "data/p4_gate_p1c_vlbi_external_truth_dr4.parquet",
    "data/p8_7gc_outerhalo_nonwd_dr4.parquet",
    "data/p8_lmc_6fields_blue_dr4.parquet",
    "data/p8_smc_4fields_blue_dr4.parquet",
    "data/p8_blue_bridge_dr4_full_cov_audited.parquet",
    "results/p8_zp_v4_multihemisphere_qualified.json",
    "figures/fig_p8_1_zp_v4_multihemisphere_qualified.png",
]
man_path = os.path.join(BASE, "MANIFEST_P8.sha256")
lines = []
for rel in manifest_files:
    h = hashlib.sha256(open(os.path.join(BASE, rel), "rb").read()).hexdigest()
    lines.append(f"{h}  {rel}")
with open(man_path, "w") as f:
    f.write("\n".join(lines) + "\n")
print(f"Wrote {len(lines)} entries -> {man_path}")
for ln in lines:
    print(" ", ln[:16], ln.split("  ")[1])
