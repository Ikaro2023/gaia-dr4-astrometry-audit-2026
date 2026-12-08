"""
Generate Phase-9 Blind ZP-v5 Publication Figure (`fig_p9_1_zp_v5_blind_discovery.png`),
copy to artifact directory, and write strict-LF `MANIFEST_P9.sha256` (21 git-tracked files).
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
d9 = json.load(open(os.path.join(BASE, "results", "p9_zp_v5_blind_replication_qualified.json")))
d8 = json.load(open(os.path.join(BASE, "results", "p8_zp_v4_multihemisphere_qualified.json")))

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.3,
    "axes.titlesize": 10.4,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
})

fig, axes = plt.subplots(2, 2, figsize=(14.4, 9.8), dpi=220)
fig.subplots_adjust(hspace=0.38, wspace=0.33, top=0.90, bottom=0.09, left=0.11, right=0.97)
fig.suptitle(
    "Phase-9 Blind ZP-v5: 56k All-Sky 12/12 DR4 QSOs, Floor-Free Magellanic Closure & Replicated 3.4σ Chromatic Split",
    fontsize=12.0, fontweight="bold", y=0.965,
)

# Panel A: 12/12 HEALPix Balanced All-Sky Gaia DR4 QSOs (N=56,284!)
ax = axes[0, 0]
q12 = d9["allsky_12pix_dr4_qso_and_local_patch_closure"]
pix_r = q12["allsky_12pix_per_pixel"]
px = np.array([r["base_pix"] for r in pix_r])
pv = np.array([r["wmean"] for r in pix_r])
pe = np.array([r["se_emp"] for r in pix_r])
ivw_v = q12["allsky_12pix_combined"]["ivw"]
ivw_e = q12["allsky_12pix_combined"]["se_ivw_emp"]
c2_pix = q12["allsky_12pix_combined"]["chi2_dof"]

ax.axhline(0.0, color="#999999", ls="--", lw=1.0)
ax.axhspan(ivw_v - ivw_e, ivw_v + ivw_e, color="#cfe8cf", alpha=0.75, label=f"12/12 DR4 QSOs: {ivw_v:+.2f}±{ivw_e:.2f} μas ($\\chi^2/\\nu$={c2_pix:.2f})")
ax.axhline(ivw_v, color="#1b7837", lw=1.6)
ax.axhspan(-6.59 - 3.10, -6.59 + 3.10, color="#fddbc7", alpha=0.45, label="P4 Northern Milliquas (N=1,396): −6.59±3.10 μas")
ax.axhline(-6.59, color="#b2182b", ls=":", lw=1.4)
ax.errorbar(px, pv, yerr=pe, fmt="o", color="#1b7837", ecolor="#1b7837", capsize=3.2, lw=1.6, ms=5.8, zorder=4)
ax.set_xticks(px)
ax.set_xlabel("Base HEALPix Pixel (0–11; 1,936–8,469 QSOs/pixel, N=56,284)")
ax.set_ylabel(r"Corrected QSO Parallax $z_{\mathrm{QSO}}$ ($\mu$as)")
ax.set_ylim(-11.5, 8.8)
ax.set_title("A. 12/12 All-Sky Balanced DR4 QSOs vs Northern Milliquas")
ax.legend(loc="lower left", fontsize=7.8, frameon=True)

# Panel B: Floor-Free Local-Patch Magellanic QSO vs Geometric EB Closure (Z4 PASS!)
ax = axes[0, 1]
fl = q12["floor_free_lmc_closure"]
fs = q12["floor_free_smc_closure"]
x_loc = np.array([0.0, 1.0])
w_b = 0.28
ax.axhline(0.0, color="#999999", ls="--", lw=0.9)
ax.bar(x_loc - w_b/2, [fl["pred_mid_offset_uas"], fs["pred_mid_offset_uas"]], width=w_b,
       yerr=[fl["se_pred"], fs["se_pred"]], capsize=4, color="#1f77b4", alpha=0.88,
       label="Local QSO ($r<12^\\circ$) + Blind Cloud Bridge")
ax.bar(x_loc + w_b/2, [fl["obs_mid_minus_pietrzynski19_uas"], fs["obs_mid_minus_graczyk20_uas"]], width=w_b,
       yerr=[fl["se_obs"], fs["se_obs"]], capsize=4, color="#ff7f0e", alpha=0.88,
       label="Observed Blind Mid RGB − Geometric EB Truth")
ax.text(0.0, 6.2, f"LMC gap (ZERO floor):\n{fl['gap_obs_minus_pred_uas']:+.2f}±{fl['se_gap_no_floor']:.2f} μas ({fl['z_no_floor']:+.2f}$\\sigma$)",
        ha="center", fontsize=8.4, color="#1b7837", fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", fc="#eef7ee", ec="#1b7837", lw=0.8))
ax.text(1.0, 8.1, f"SMC gap (ZERO floor):\n{fs['gap_obs_minus_pred_uas']:+.2f}±{fs['se_gap_no_floor']:.2f} μas ({fs['z_no_floor']:+.2f}$\\sigma$)",
        ha="center", fontsize=8.4, color="#1b7837", fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", fc="#eef7ee", ec="#1b7837", lw=0.8))
ax.set_xticks(x_loc)
ax.set_xticklabels(["Brand-New LMC (6 Fields)\nvs Pietrzyński+19 (20.16)", "Brand-New SMC (4 Fields)\nvs Graczyk+20 (16.02)"], fontsize=8.8)
ax.set_ylim(-2.2, 10.6)
ax.set_ylabel(r"Mid-Tier Parallax Offset $\varpi_{\mathrm{mid}} - \varpi_{\mathrm{EB}}$ ($\mu$as)")
ax.set_title("B. Floor-Free Local-Patch Magellanic Closure (Opus #6 Solved; Z4 PASS)")
ax.legend(loc="lower right", fontsize=7.9, frameon=True)

# Panel C: Replicated 3.4σ Chromatic/Population Split (Why Z2 Honestly Failed!)
ax = axes[1, 0]
pts_c = [
    ("P9 LMC-New (6 fields) Pure Blue MS", 0.16, d9["bridge_B_lmc_6newfields_purebluems"]["bridge_field_matched"]["ivw"], d9["bridge_B_lmc_6newfields_purebluems"]["bridge_field_matched"]["se_ivw_emp"], "#2ca02c", "o"),
    ("P8 LMC (6 fields) Blue MS", 0.18, d8["bridge_B_lmc_blue_0p15_0p90"]["bridge_field_matched"]["ivw"], d8["bridge_B_lmc_blue_0p15_0p90"]["bridge_field_matched"]["se_ivw_emp"], "#74c476", "s"),
    ("P9 SMC-New (4 fields) Pure Blue MS", 0.20, d9["bridge_C_smc_4newfields_2stratum"]["bridge_field_matched"]["ivw"], d9["bridge_C_smc_4newfields_2stratum"]["bridge_field_matched"]["se_ivw_emp"], "#17becf", "o"),
    ("All-Sky Clean Blue WB (WD, N=1,098)", 0.43, d9["bridge_D_clean_allsky_blue_wb"]["redclump_free_0p15_0p90"]["wmean"], d9["bridge_D_clean_allsky_blue_wb"]["redclump_free_0p15_0p90"]["se_emp"], "#d62728", "D"),
    ("P9 8-New-GC Pure Dwarf MS (N=15.5k)", 0.72, d9["bridge_A_8newgc_dwarfms"]["combined_8newgc"]["ivw"], d9["bridge_A_8newgc_dwarfms"]["combined_8newgc"]["se_ivw_emp"], "#1f77b4", "o"),
    ("P8 7-GC Turnoff MS (N=46.3k)", 0.78, d8["bridge_A_7gc_multihemisphere"]["combined_7gc"]["ivw"], d8["bridge_A_7gc_multihemisphere"]["combined_7gc"]["se_ivw_emp"], "#6baed6", "s"),
    ("P9 SMC-New Evolved RC/RGB (N=45k)", 0.85, d9["bridge_C_smc_4newfields_2stratum"]["stratum2_evolved_rc_rgb_diagnostic"]["bridge_field_matched"]["ivw"], d9["bridge_C_smc_4newfields_2stratum"]["stratum2_evolved_rc_rgb_diagnostic"]["bridge_field_matched"]["se_ivw_emp"], "#9467bd", "^"),
]
ax.axhline(0.0, color="#999999", ls="--", lw=1.0)
for lbl, cx, vy, ey, col, mk in pts_c:
    ax.errorbar(cx, vy, yerr=ey, fmt=mk, color=col, ecolor=col, capsize=3.5, lw=1.7, ms=6.8, label=lbl, zorder=4)
ax.annotate("P9 blind Z2 FAIL:\n8NewGC − LMC-New\n= −6.10±2.29 μas (−2.66σ)\n(P8+P9 comb: 3.4σ!)",
            xy=(0.72, -3.19), xytext=(0.30, -9.4),
            arrowprops=dict(arrowstyle="->", color="#b2182b", lw=1.3),
            fontsize=8.1, color="#b2182b", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", fc="#fff0f0", ec="#b2182b", lw=0.8))
ax.set_xlim(0.05, 0.96)
ax.set_ylim(-10.8, 6.8)
ax.set_xlabel(r"Faint-Star Dereddened Colour $(G_{\mathrm{BP}} - G_{\mathrm{RP}})_0$ (mag)")
ax.set_ylabel(r"Matched-Aperture Bridge $\Delta\varpi = \varpi_{\mathrm{mid}} - \varpi_{\mathrm{faint}}$ ($\mu$as)")
ax.set_title("C. Replicated Chromatic/Population Split (Z2 = False; PROVISIONAL)")
ax.legend(loc="upper right", fontsize=7.1, frameon=True, ncol=1)

# Panel D: Self-Contained ZP-v5 Chains (12/12 DR4 QSO vs Milliquas & EBs)
ax = axes[1, 1]
ch = d9["zp_v5_chains_and_h0_sensitivity"]
ext = d9["external_benchmarks_self_contained"]
z_labels = [
    "12/12 DR4-QSO +\nBlind Pure-MS (ZP-v5)",
    "12/12 DR4-QSO +\nClean Blue-WB",
    "Milliquas-QSO +\nBlind Pure-MS",
    "Milliquas-QSO +\nClean Blue-WB",
    "Stassun+16 EBs\n(3.5-MAD, N=45)",
    "Stassun+16 EBs\n(Unclipped, N=54)",
    "Groenewegen+21\nVLBI e<0.10 (N=8)",
]
z_vals = [
    ch["primary_12pix_dr4_qso_plus_blind_pure_ms"]["zp_off_uas"],
    ch["12pix_dr4_qso_plus_clean_blue_wb"]["zp_off_uas"],
    ch["milliquas_qso_plus_blind_pure_ms"]["zp_off_uas"],
    ch["milliquas_qso_plus_clean_blue_wb"]["zp_off_uas"],
    ext["stassun16_eb_clipping_sensitivity"]["mad_3p5"]["implied_zp_off_uas"],
    ext["stassun16_eb_clipping_sensitivity"]["unclipped"]["implied_zp_off_uas"],
    ext["groenewegen21_vlbi_hiprec_e_lt0p10"]["implied_zp_off_uas"],
]
z_et = [
    ch["primary_12pix_dr4_qso_plus_blind_pure_ms"]["se_tot_uas"],
    ch["12pix_dr4_qso_plus_clean_blue_wb"]["se_tot_uas"],
    ch["milliquas_qso_plus_blind_pure_ms"]["se_tot_uas"],
    ch["milliquas_qso_plus_clean_blue_wb"]["se_tot_uas"],
    ext["stassun16_eb_clipping_sensitivity"]["mad_3p5"]["se_emp"],
    ext["stassun16_eb_clipping_sensitivity"]["unclipped"]["se_emp"],
    ext["groenewegen21_vlbi_hiprec_e_lt0p10"]["se_emp"],
]
z_em = [
    ch["primary_12pix_dr4_qso_plus_blind_pure_ms"]["se_meas_uas"],
    ch["12pix_dr4_qso_plus_clean_blue_wb"]["se_meas_uas"],
    ch["milliquas_qso_plus_blind_pure_ms"]["se_meas_uas"],
    ch["milliquas_qso_plus_clean_blue_wb"]["se_meas_uas"],
    None, None, None,
]
z_cols = ["#1b7837", "#2ca02c", "#1f77b4", "#d62728", "#9467bd", "#8c564b", "#ff7f0e"]
yz = np.arange(len(z_labels))[::-1]
ax.axvline(0.0, color="#777777", ls="--", lw=1.0)
ax.axvline(41.12, color="#cc0000", ls=":", lw=1.2, alpha=0.65, label="P4 Chain A (+41.1; ruled out)")
p_v, p_e = z_vals[0], z_et[0]
ax.axvspan(p_v - p_e, p_v + p_e, color="#e5f5e0", alpha=0.75, zorder=0)
for y, v, et, em, c in zip(yz, z_vals, z_et, z_em, z_cols):
    ax.errorbar(v, y, xerr=et, fmt="o", color=c, ecolor=c, capsize=3.2, lw=1.6, ms=6.8 if c == "#1b7837" else 6.0)
    if em is not None:
        ax.errorbar(v, y, xerr=em, fmt="none", ecolor=c, lw=3.6, alpha=0.45)
    ax.text(v + et + 1.0, y, f"{v:+.1f}±{et:.1f}", va="center", ha="left", fontsize=8.0, color=c, fontweight="bold" if c == "#1b7837" else "normal")
ax.axhline(2.5, color="#cccccc", lw=0.9)
ax.set_yticks(yz)
ax.set_yticklabels(z_labels, fontsize=8.1)
ax.set_xlim(-14, 68)
ax.set_xlabel(r"Implied Bright-Star DR4 Residual Offset $\mathrm{zp}_{\mathrm{off}}$ ($\mu$as)")
ax.set_title("D. Balanced 12/12 DR4 QSOs Shift $\\mathrm{zp}_{\\mathrm{off}} \\approx +0.6$ to $+6.5$ $\\mu$as")
ax.legend(loc="upper right", fontsize=7.8, frameon=True)

fig_repo = os.path.join(BASE, "figures", "fig_p9_1_zp_v5_blind_discovery.png")
fig_art = os.path.join(ART, "fig_p9_1_zp_v5_blind_discovery.png")
plt.savefig(fig_repo, dpi=220)
plt.close(fig)
shutil.copy2(fig_repo, fig_art)
print(f"Saved figure -> {fig_repo} ({os.path.getsize(fig_repo)/1e3:.1f} KB) & copied to artifact dir!")

manifest_files = [
    "pre_registration/PHASE9_ZPV5_STANDALONE_LOCK.json",
    "scripts/60_p9_zp_v5_blind_replication_qualified.py",
    "scripts/61_make_phase9_figure_and_manifest.py",
    "scripts/dr4_lib.py",
    "data/p4_gate_p1c_milliquas_spec_qso_dr4.parquet",
    "data/p3_gate1_wb_bright_red_fullsky_dr4.parquet",
    "data/p8_blue_bridge_dr4_full_cov_audited.parquet",
    "data/step6b_shoes74_remediated_v2.parquet",
    "data/p6_stassun16_eb_dr4.parquet",
    "data/p4_gate_p1c_vlbi_external_truth_dr4.parquet",
    "data/p7_lmc_6fields_nonwd_dr4.parquet",
    "data/p8_7gc_outerhalo_nonwd_dr4.parquet",
    "data/p8_lmc_6fields_blue_dr4.parquet",
    "data/p8_smc_4fields_blue_dr4.parquet",
    "data/p9_8newgc_dwarfms_dr4.parquet",
    "data/p9_lmc_6newfields_purebluems_dr4.parquet",
    "data/p9_smc_4newfields_2stratum_dr4.parquet",
    "data/p9_allsky_12pix_dr4_qso.parquet",
    "data/p9_magellanic_local_dr4_qso.parquet",
    "results/p9_zp_v5_blind_replication_qualified.json",
    "figures/fig_p9_1_zp_v5_blind_discovery.png",
]
man_path = os.path.join(BASE, "MANIFEST_P9.sha256")
lines = []
for rel in manifest_files:
    h = hashlib.sha256(open(os.path.join(BASE, rel), "rb").read()).hexdigest()
    lines.append(f"{h}  {rel}")
with open(man_path, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")
print(f"Wrote {len(lines)} LF entries -> {man_path}")
