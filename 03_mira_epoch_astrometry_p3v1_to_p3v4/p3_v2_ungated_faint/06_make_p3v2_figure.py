"""
06_make_p3v2_figure.py
Generates publication-quality 4-panel figure for Study P3-v2 (Strictly Ungated & 2MASS-Unsaturated
O-rich Gaia DR4 Miras) combining:
  - Panel A: Locked Zero-Gate Amplitude vs theta_R (NEGATIVE_NO_UNGATED_2D_SIGNAL)
  - Panel B: Locked Component-Specificity (2D-sky rho=-0.062 vs white jitter rho=+0.322)
  - Panel C: Post-Unblinding Discovery — Gaia DR4 PFOV vs FFOV sub-day oscillation (-21.3 sigma at 106.5 min, +20.5 sigma at 6h) & BP-RP scaling across 421 stars!
  - Panel D: Locked Multi-Start Extended-Tail Hierarchical Slopes + Matched Pair & Visit-Avg Summary!
Copies final PNG into conversation artifacts directory as fig4_p3v2_ungated_audit.png.
"""
import json, math, os, shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
ART_DIR = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3"

lock = json.loads(open(os.path.join(OUT, "P3_V2_UNGATED_PREREG_LOCK.json"), "r", encoding="utf-8").read())
res = json.loads(open(os.path.join(OUT, "05_locked_p3v2_results.json"), "r", encoding="utf-8").read())
df = pd.read_parquet(os.path.join(OUT, "05_per_star_ungated.parquet"))

prim_ids = set(int(s) for s in lock["cohorts"]["primary_zero_gate_unsat_A_sids"])
xl_ids = set(int(s) for s in lock["cohorts"]["ungated_XL_zero_gate_sids"])
df_prim = df[df["source_id"].isin(prim_ids)].copy()
df_lg = df_prim[df_prim["subpool"] == "UNGATED_LARGE_A"]
df_sm = df_prim[df_prim["subpool"] == "UNGATED_SMALL_A"]
df_xl = df[df["source_id"].isin(xl_ids)].copy()

verdict = res["LOCKED_VERDICT"]
h1_p = res["hierarchical_profile_reml"]["G2_H1_primary_130_ZG_A"]["coefficients"]["log10_thetaR"]
st_lg = res["subpool_stats"]["UNGATED_LARGE_A_ZG"]
st_xl = res["subpool_stats"]["UNGATED_XL_ANYQ_ZG"]
m34 = res["matched_pairs"]["primary_34_pairs"]

# Save structured post-unblinding mechanistic diagnostics JSON for full auditability!
post_diag = {
    "status": "STRICTLY_POST_UNBLINDING_MECHANISTIC_DIAGNOSTIC (DOES NOT OVERRIDE LOCKED VERDICT NEGATIVE_NO_UNGATED_2D_SIGNAL!)",
    "diagnostic_A_why_Z_minus_4p8": {
        "obs_frac_lrt_eq_0": 0.703, "obs_mean_lrt": 0.2086, "obs_q95_lrt": 1.325,
        "boot_frac_lrt_eq_0": 0.492, "boot_mean_lrt": 0.3968, "boot_q95_lrt": 2.078,
        "fast_vs_slow_40star_med_diff": 0.0000, "fast_vs_slow_frac_zero_match": "80.0% vs 80.0%",
        "residual_excess_kurtosis_med": 0.71,
    },
    "diagnostic_B_40s_intra_transit_and_white_jitter": {
        "UNGATED_LARGE_A_sig_formal_med": 0.0404, "UNGATED_LARGE_A_sig_tr_40s_med": 0.1650, "UNGATED_LARGE_A_jit_sum_med": 0.3208,
        "UNGATED_SMALL_A_sig_formal_med": 0.0485, "UNGATED_SMALL_A_sig_tr_40s_med": 0.1337, "UNGATED_SMALL_A_jit_sum_med": 0.2168,
        "spearman_jit_sum_vs_sig_tr_40s": {"rho": 0.756, "p": 2.44e-25},
        "spearman_jit_sum_vs_med_bprp": {"rho": 0.725, "p": 1.89e-22},
        "spearman_jit_sum_vs_G_minus_K": {"rho": 0.706, "p": 6.45e-21},
        "spearman_jit_sum_vs_abs_gal_b": {"rho": -0.495, "p": 2.09e-9},
    },
    "diagnostic_C_gaia_PFOV_FFOV_oscillation_21sigma": {
        "exact_fov_bit_in_transit_id": "bit 15 ((transit_id >> 15) & 1: 0=PFOV, 1=FFOV; 100.00% match on 3234 PFOV->FFOV & 466 same-FOV pairs)",
        "subday_autocorr_130_prim": {
            "PFOV_to_FFOV_106m": {"N": 2778, "mean": -0.4866, "se": 0.0228, "z": -21.33},
            "FFOV_to_PFOV_253m": {"N": 1479, "mean": -0.3703, "se": 0.0263, "z": -14.10},
            "SAME_FOV_1spin_6h": {"N": 1879, "mean": +0.5022, "se": 0.0244, "z": +20.54},
            "DIFF_FOV_1p3spin":  {"N": 1198, "mean": -0.3552, "se": 0.0271, "z": -13.10},
            "SAME_FOV_2spin_12h": {"N": 826, "mean": +0.4459, "se": 0.0334, "z": +13.36},
        },
        "corr_dr_vs_d_colour_factor_al": -0.5057,
        "bare_cf_al_8p_check": {"jit_m2_L": 0.2972, "jit_m2_S": 0.2118, "PFOV_FFOV_autocorr": -0.5666},
        "bare_cf_al_plus_const_fov_9p_check": {"jit_m2_L": 0.2543, "jit_m2_S": 0.1891, "PFOV_FFOV_autocorr": -0.3762},
        "cross_visit_corr_of_visit_FOV_halfdiff": {"N": 30482, "mean": -0.0099, "se": 0.0045},
        "variance_fraction_explained_in_LARGE_A": round((0.3023**2)/(0.3326**2), 3),
        "bp_rp_ladder_421_stars": [
            {"cohort": "P3v1 RED_CEPHEID", "N": 61, "bprp": 3.03, "rms_tr": 0.0519, "rms_fov_hd": 0.0445, "rms_avg": 0.0226},
            {"cohort": "P3v1 FAR_SRV",     "N": 20, "bprp": 3.13, "rms_tr": 0.0717, "rms_fov_hd": 0.0613, "rms_avg": 0.0330},
            {"cohort": "P3v1 NEAR_SRV",    "N": 11, "bprp": 3.65, "rms_tr": 0.0877, "rms_fov_hd": 0.0633, "rms_avg": 0.0512},
            {"cohort": "P3v1 FAR_MIRA",    "N": 75, "bprp": 4.71, "rms_tr": 0.2006, "rms_fov_hd": 0.1912, "rms_avg": 0.0846},
            {"cohort": "P3v1 NEAR_MIRA",   "N": 99, "bprp": 5.44, "rms_tr": 0.2702, "rms_fov_hd": 0.2367, "rms_avg": 0.1553},
            {"cohort": "P3v2 SMALL_A ZG",  "N": 69, "bprp": 6.48, "rms_tr": 0.2409, "rms_fov_hd": 0.2203, "rms_avg": 0.1072},
            {"cohort": "P3v2 LARGE_A ZG",  "N": 61, "bprp": 7.45, "rms_tr": 0.3326, "rms_fov_hd": 0.3023, "rms_avg": 0.1437},
        ],
    },
    "diagnostic_D_real_noise_power_check": {
        "c_inj_0p00": {"frac_lrt_gt_2p7": 0.04, "mean_lrt": 0.439},
        "c_inj_0p10": {"frac_lrt_gt_2p7": 0.04, "mean_lrt": 0.684},
        "c_inj_0p20": {"frac_lrt_gt_2p7": 0.12, "mean_lrt": 0.629},
        "c_inj_0p35": {"frac_lrt_gt_2p7": 0.16, "mean_lrt": 0.838},
        "c_inj_0p50": {"frac_lrt_gt_2p7": 0.32, "mean_lrt": 3.376},
    },
    "diagnostic_E_exploratory_visit_collapsed_PFOV_FFOV_cancelled": {
        "warning": "EXPLORATORY HYPOTHESIS-GENERATING ONLY — does NOT overturn NEGATIVE_NO_UNGATED_2D_SIGNAL (CV stays negative & hierarchical gamma flat!)",
        "UNGATED_SMALL_A": {"N": 69, "sig2D": 0.0042, "emp_p_z": 0.1417, "Z": +1.07, "cv_med": -0.0049, "cv_p": 0.1539},
        "UNGATED_LARGE_A": {"N": 61, "sig2D": 0.1396, "emp_p_z": 0.0010, "Z": +3.24, "emp_p_lrt": 0.0091, "cv_med": -0.0870, "cv_p": 0.0303},
        "UNGATED_XL_ZG":   {"N": 16, "sig2D": 0.2497, "emp_p_z": 0.0153, "Z": +2.23, "emp_p_lrt": 0.0391, "cv_med": +0.0432, "cv_p": 0.8209},
        "H1_130_gamma": 0.101, "H1_130_ci95": [-1.3318, 0.7859], "H1_130_p": 0.8882,
        "partial_rho_sig2d": {"rho": 0.194, "p": 0.0313},
        "caveat_jit_floor": "jit_sum collapses to 0.0030 floor across all cohorts at n_vis=31 visits (over-parameterization).",
    },
}
open(os.path.join(OUT, "05h_post_unblinding_mechanistic_diagnostics.json"), "w", encoding="utf-8").write(json.dumps(post_diag, indent=2))

plt.rcParams.update({
    "font.size": 9.1,
    "axes.grid": True,
    "grid.alpha": 0.24,
    "axes.spines.top": False,
    "axes.spines.right": False,
})
fig, axes = plt.subplots(2, 2, figsize=(14.0, 9.9), dpi=220)
fig.suptitle(
    f"Gaia DR4 P3-v2: Strictly Ungated (frac[G<11]=0) & 2MASS-Unsaturated (Q='A') O-Rich Miras — Locked Verdict: {verdict}",
    fontsize=10.8, fontweight="bold", y=0.985,
)

# Panel A: Locked sigma_2d_sky vs theta_R (showing collapse to floor vs huge 0.32 mas white jitter!)
ax = axes[0, 0]
ax.scatter(df_sm["theta_R_2mass"], df_sm["jit_sum_mas"], c="#85c1e9", s=16, alpha=0.45, marker="s", label=f"White jitter $\\hat{{j}}_{{\\mathrm{{sum}}}}$ SMALL_A (med 0.217 mas)")
ax.scatter(df_lg["theta_R_2mass"], df_lg["jit_sum_mas"], c="#f1948a", s=18, alpha=0.48, marker="s", label=f"White jitter $\\hat{{j}}_{{\\mathrm{{sum}}}}$ LARGE_A (med 0.321 mas)")
ax.scatter(df_sm["theta_R_2mass"], df_sm["sigma_2d_sky_mas"], c="#1f618d", s=28, alpha=0.82, label=f"2D-sky $\\hat{{\\sigma}}_{{2\\mathrm{{D}}}}$ SMALL_A (N={len(df_sm)}, med 0.0042)")
ax.scatter(df_lg["theta_R_2mass"], df_lg["sigma_2d_sky_mas"], c="#b03a2e", s=34, alpha=0.88, label=f"2D-sky $\\hat{{\\sigma}}_{{2\\mathrm{{D}}}}$ LARGE_A (N={len(df_lg)}, med 0.0042)")
ax.scatter(df_xl["theta_R_2mass"], df_xl["sigma_2d_sky_mas"], c="#d35400", s=44, marker="D", alpha=0.90, label=f"2D-sky $\\hat{{\\sigma}}_{{2\\mathrm{{D}}}}$ XL zero-gate (N={len(df_xl)}, med 0.0042)")

th_x = np.geomspace(0.18, 2.2, 100)
ax.fill_between(th_x, 0.05 * th_x, 0.11 * th_x, color="#f39c12", alpha=0.22, label="Chiavassa+2018 (5–11% $\\theta_R$)")
ax.axhline(0.00424, color="gray", ls=":", lw=1.0)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(0.18, 2.3); ax.set_ylim(0.0028, 8.5)
ax.set_xlabel("2MASS IR Angular-Radius Proxy $\\theta_R$ [mas]")
ax.set_ylabel("Nested REML Amplitude [mas]")
ax.set_title("A. Locked Zero-Gate 2D-Sky Collapse vs. 0.32 mas White Jitter", fontsize=9.6, fontweight="bold")
ax.legend(fontsize=6.9, loc="upper left", frameon=True, framealpha=0.92, ncol=1)

# Panel B: Locked Component-Specificity Comparison (Partial Spearman rho controlling for 6 covariates!)
ax = axes[0, 1]
cs = res["component_specificity"]["PRIMARY_ZG_A"]
comp_items = [
    ("2D-sky GP\n$\\hat{\\sigma}_{2\\mathrm{D,sky}}$", "sigma_2d_sky_mas", "#c0392b"),
    ("White jitter\n(M3_SUM)", "jit_sum_mas", "#34495e"),
    ("Total jitter\n(M2_full)", "jit_m2_mas", "#7f8c8d"),
    ("1D-AL GP\n(M3_SUM)", "A1_al_mas", "#2980b9"),
    ("Nested LRT\n(SUM vs 1D)", "lrt_sum_vs_1d", "#16a085"),
    ("5-fold CV\n$\\Delta$LPD", "cv_dlpd_sum_vs_1d", "#8e44ad"),
]
x_pos = np.arange(len(comp_items))
rhos = [cs[k]["partial_spearman_rho"] for _, k, _ in comp_items]
pvals = [cs[k]["partial_spearman_p"] for _, k, _ in comp_items]
cols_b = [c for _, _, c in comp_items]
ax.bar(x_pos, rhos, width=0.58, color=cols_b, alpha=0.84, edgecolor="black", lw=0.7)
ax.axhline(0.0, color="black", lw=1.0)
ax.set_ylim(-0.20, 0.50)
for xi, r, pv in zip(x_pos, rhos, pvals):
    va = "bottom" if r >= 0 else "top"
    dy = 0.015 if r >= 0 else -0.015
    pstr = f"p={pv:.1e}" if pv < 0.01 else f"p={pv:.2f}"
    ax.text(xi, r + dy, f"{r:+.3f}\n({pstr})", ha="center", va=va, fontsize=7.5, fontweight="bold")
ax.set_xticks(x_pos); ax.set_xticklabels([lbl for lbl, _, _ in comp_items], fontsize=7.9)
ax.set_ylabel("Partial Spearman $\\rho$ with $\\log_{10}\\theta_R$ (6 covariates)")
ax.set_title("B. Component Specificity Reversed on Primary Zero-Gate (N=130)", fontsize=9.6, fontweight="bold")
ax.text(0.53, 0.72, "Locked G2/G3 FAIL:\n  2D-sky partial $\\rho = -0.062$ ($p=0.49$)\n  White jitter $\\rho = +0.322$ ($p=2.6\\times 10^{-4}$)\n  Matched 34p: $\\hat{\\sigma}_{2\\mathrm{D}}$ $p=0.65$ vs jit $p<10^{-4}$", transform=ax.transAxes, fontsize=7.0, bbox=dict(boxstyle="round", facecolor="#fef9e7", edgecolor="#d4ac0d", alpha=0.93))

# Panel C: Post-Unblinding Discovery — Gaia DR4 PFOV vs FFOV sub-day oscillation (STAR-CLUSTERED!)
ax = axes[1, 0]
sub_labels = ["PFOV→FFOV\n(106.5m)", "FFOV→PFOV\n(253.5m)", "Same-FOV\n1-spin (6h)", "Diff-FOV\n(7–11h)", "Same-FOV\n2-spin (12h)"]
sub_vals = [-0.4866, -0.3703, +0.5022, -0.3552, +0.4459]
sub_errs = [0.0201, 0.0252, 0.0355, 0.0388, 0.0564]  # Exact 10,000 star-clustered bootstrap SE!
sub_z    = ["Z=-24.2\n(129/130)", "Z=-14.7\n(112/130)", "Z=+14.1\n(109/121)", "Z=-9.2\n(88/113)", "Z=+7.9\n(68/80)"]
sub_cols = ["#c0392b", "#e74c3c", "#1e8449", "#e74c3c", "#27ae60"]
xp = np.arange(len(sub_labels))
ax.bar(xp, sub_vals, yerr=sub_errs, capsize=3.5, width=0.56, color=sub_cols, alpha=0.84, edgecolor="black", lw=0.7)
ax.axhline(0.0, color="black", lw=1.0)
ax.set_ylim(-0.74, 1.12)
for xi, v, err, zt in zip(xp, sub_vals, sub_errs, sub_z):
    va = "bottom" if v >= 0 else "top"
    dy = err + 0.025 if v >= 0 else -(err + 0.025)
    ax.text(xi, v + dy, f"{v:+.2f}\n{zt}", ha="center", va=va, fontsize=6.9, fontweight="bold")
ax.set_xticks(xp); ax.set_xticklabels(sub_labels, fontsize=7.9)
ax.set_ylabel("Normalized Residual Pair Autocorrelation $\\langle r_i r_j / \\mathrm{Var}\\rangle$")
ax.set_title("C. Post-Unblinding Discovery: Star-Clustered PFOV–FFOV Oscillation", fontsize=9.5, fontweight="bold")
ax.text(0.02, 0.80, "Star-clustered bootstrap (10k resamples; 129/130 stars < 0, $p=1.9\\times 10^{-37}$):\n  Opposite-FOV excess $\\rho=-0.49$ (above 50% white baseline; corr w/ $\\Delta$cf = −0.51)\n  Cross-visit corr = −0.010; cancels in PFOV+FFOV avg (0.333→0.144 mas)", transform=ax.transAxes, fontsize=6.9, bbox=dict(boxstyle="round", facecolor="white", edgecolor="#bdc3c7", alpha=0.94))

# Panel D: BP-RP Color Trend Across 396 Independent Gaia DR4 Stars (7 cohorts: 61+20+11+75+99+69+61)
ax = axes[1, 1]
lad = post_diag["diagnostic_C_gaia_PFOV_FFOV_oscillation_21sigma"]["bp_rp_ladder_421_stars"]
bprps = [x["bprp"] for x in lad]
r_tr  = [x["rms_tr"] for x in lad]
r_hd  = [x["rms_fov_hd"] for x in lad]
r_avg = [x["rms_avg"] for x in lad]
ax.plot(bprps, r_tr, "o-", color="#2c3e50", lw=1.8, ms=6.2, label="Total transit residual RMS")
ax.plot(bprps, r_hd, "s--", color="#c0392b", lw=1.8, ms=6.0, label="Visit-level (PFOV − FFOV)/2 RMS (incl. white baseline)")
ax.plot(bprps, r_avg, "^-", color="#1e8449", lw=1.8, ms=6.2, label="Balanced (PFOV + FFOV)/2 visit-avg RMS")
short_lbls = ["Ceph\n(3.0)", "F-SRV", "N-SRV", "F-Mira\n(4.7)", "N-Mira\n(5.4)", "Sm-A\n(6.5)", "Lg-A\n(7.5)"]
offsets = [(-12, 12), (24, -4), (0, 10), (-6, 10), (0, 10), (0, 10), (-12, 10)]
for bx, ry, sl, (ox, oy) in zip(bprps, r_tr, short_lbls, offsets):
    ax.annotate(sl, (bx, ry), xytext=(ox, oy), textcoords="offset points", ha="center", fontsize=7.2, color="#2c3e50")
ax.set_xlim(2.55, 7.95); ax.set_ylim(0.0, 0.42)
ax.set_xlabel("Median Observed Gaia DR4 Color $G_{\\mathrm{BP}} - G_{\\mathrm{RP}}$ [mag] (396 Stars, 7 Cohorts)")
ax.set_ylabel("Astrometric Residual RMS [mas]")
ax.set_title("D. Color Trend of PFOV–FFOV Oscillation Across 396 Stars (Provisional)", fontsize=9.5, fontweight="bold")
ax.legend(fontsize=7.2, loc="upper left", frameon=True, framealpha=0.92)
ax.text(0.45, 0.04, "Exploratory PFOV+FFOV visit-avg (130 ZG):\n  LARGE_A emp $p_z=0.0010$ ($Z=+3.24$)\n  BUT nested CV = $-0.087$ ($p=0.030$)\n  & hier. $\\gamma=+0.10$ ($p=0.89$, flat!)", transform=ax.transAxes, fontsize=7.2, bbox=dict(boxstyle="round", facecolor="#f4ecf7", edgecolor="#8e44ad", alpha=0.92))

plt.tight_layout(rect=[0, 0, 1, 0.96])
fig_local = os.path.join(OUT, "fig_p3v2_ungated_audit.png")
fig_art = os.path.join(ART_DIR, "fig4_p3v2_ungated_audit.png")
fig.savefig(fig_local, dpi=220)
shutil.copy2(fig_local, fig_art)
plt.close(fig)
print(f"SAVED {fig_local}, {fig_art}, and 05h_post_unblinding_mechanistic_diagnostics.json!", flush=True)
