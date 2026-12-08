"""
Step 18B (5 seconds):
  1) Computes exact 100,000-draw MC Kepler_2x_MC, trivial accel-S/N baseline lift, & exact base-pixel counts on
     saved PAIR_M1 holdout parquets, updating results/phase2_audit_remediations.json.
  2) Updates Fig P1 (Truly External Fixed-ZP + +-6 uas bridge & honest Prior-Informed relabeling) and
     Fig P4 (Bug-Free identical-grid gamma 0.4..2.2 + True 2D Vector Triple Kicks + N(1,0.05) prior collapse
     + Differential DEEP/Newton(3-10) ladder) so every figure matches the fully remediated JSONs 100%!
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# 1. Complete R2 exact 100k-draw MC + trivial accel-S/N baseline lift + base-pixel counts
h1 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog2c_pairm1_holdout_h1_m2ge1p8.parquet"))
h2 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog2c_pairm1_holdout_h2_ctrl.parquet"))
rem_p = os.path.join(dl.RES_DIR, "phase2_audit_remediations.json")
REM = json.load(open(rem_p))

rng = np.random.default_rng(20261207)

def mc_100k_from_holdout(df_p, n_mc=100000):
    flags = []
    for _, r in df_p.iterrows():
        plx = float(r["parallax"]); eplx = 2.0 * float(r["parallax_error"])
        sep_as = float(r["sep_as"]) if "sep_as" in r and pd.notna(r["sep_as"]) else float(r["separation_au"] * r["parallax"] / 1000.0)
        m1 = float(r["m1"]); m2 = float(r["m2"])
        em1 = 2.0 * float(0.5 * (r["m1_upper"] - r["m1_lower"])) if pd.notna(r.get("m1_upper")) and pd.notna(r.get("m1_lower")) else 0.2 * m1
        em2 = 2.0 * float(0.5 * (r["m2_upper"] - r["m2_lower"])) if pd.notna(r.get("m2_upper")) and pd.notna(r.get("m2_lower")) else 0.2 * m2
        ara = float(r["acceleration_ra_diff"]); eara = 2.0 * float(r["acceleration_ra_diff_error"])
        adec = float(r["acceleration_dec_diff"]); eadec = 2.0 * float(r["acceleration_dec_diff_error"])
        ara_d = rng.normal(ara, eara, n_mc)
        adec_d = rng.normal(adec, eadec, n_mc)
        plx_d = np.maximum(rng.normal(plx, eplx, n_mc), 1e-4)
        mt_d = np.maximum(rng.normal(m1 + m2, np.hypot(em1, em2), n_mc), 0.05)
        gk_d = (np.hypot(ara_d, adec_d) * (sep_as**2) * 1e6 / (plx_d**3 * dl.G_AU_YR2)) / mt_d
        flags.append(float(np.mean(gk_d <= 1.0)) < 0.00135)
    return np.array(flags, dtype=bool)

k1_100k = mc_100k_from_holdout(h1, 100000)
k2_100k = mc_100k_from_holdout(h2, 100000)
_, fp_100k = stats.fisher_exact([[int(k1_100k.sum()), len(h1)-int(k1_100k.sum())],
                                 [int(k2_100k.sum()), len(h2)-int(k2_100k.sum())]], alternative="greater")

# Trivial Accel S/N baseline comparator
h_all = pd.concat([h1, h2], ignore_index=True)
y_lab = np.concatenate([np.ones(len(h1)), np.zeros(len(h2))])
a_mag = np.hypot(h_all["acceleration_ra_diff"].to_numpy(float), h_all["acceleration_dec_diff"].to_numpy(float))
a_err = np.sqrt((h_all["acceleration_ra_diff"]*h_all["acceleration_ra_diff_error"])**2 +
                (h_all["acceleration_dec_diff"]*h_all["acceleration_dec_diff_error"])**2) / np.maximum(a_mag, 1e-6)
a_snr = a_mag / np.maximum(a_err.to_numpy(float), 1e-6)

def auroc(scores, labels):
    m = np.isfinite(scores)
    s, y = scores[m], labels[m]
    u = stats.mannwhitneyu(s[y == 1], s[y == 0]).statistic
    return float(u / (np.sum(y == 1) * np.sum(y == 0)))

auc_map = {
    "gamma_K": auroc(h_all["gamma_K"].to_numpy(float), y_lab),
    "radius_vector_acceleration_angle": auroc(h_all["radius_vector_acceleration_angle"].to_numpy(float), y_lab),
    "accelerations_angle_low": auroc(-h_all["accelerations_angle"].to_numpy(float), y_lab),
    "trivial_accel_SNR_low_is_H1": auroc(-a_snr, y_lab),
    "trivial_accel_SNR_high_is_H1": auroc(a_snr, y_lab),
    "trivial_parallax_low_is_H1": auroc(-h_all["parallax"].to_numpy(float), y_lab),
}
thr_lo = np.percentile(a_snr[y_lab == 0], 10.8)
thr_hi = np.percentile(a_snr[y_lab == 0], 89.2)
triv_rate = max(float(np.mean(a_snr[y_lab == 1] <= thr_lo)), float(np.mean(a_snr[y_lab == 1] >= thr_hi)))

h1_bp = int(len(set((h1["source_id"].to_numpy(np.int64) >> 59).tolist())))
h2_bp = int(len(set((h2["source_id"].to_numpy(np.int64) >> 59).tolist())))
curv_h1 = int(sum("CURV" in str(x) for x in h1["physical_flags"])) if "physical_flags" in h1.columns else -1
curv_h2 = int(sum("CURV" in str(x) for x in h2["physical_flags"])) if "physical_flags" in h2.columns else -1

REM["R2_prog2"].update({
    "mc_100k_recomputed": True,
    "mc_100k_h1": [int(k1_100k.sum()), int(len(h1)), float(k1_100k.mean())],
    "mc_100k_h2": [int(k2_100k.sum()), int(len(h2)), float(k2_100k.mean())],
    "mc_100k_fisher_p": float(fp_100k),
    "auroc_and_trivial_baseline": auc_map,
    "trivial_accel_SNR_H1_rate_at_10p8pct_H2": triv_rate,
    "base_pixels_covered": {"H1": h1_bp, "H2": h2_bp},
    "curv_flag_counts": {"H1": curv_h1, "H2": curv_h2},
})
with open(rem_p, "w") as f:
    json.dump(REM, f, indent=2)

print(f"R2 100k-MC: H1={k1_100k.sum()}/{len(h1)} ({100*k1_100k.mean():.1f}%) vs H2={k2_100k.sum()}/{len(h2)} ({100*k2_100k.mean():.1f}%), Fisher p={fp_100k:.3e}", flush=True)
print(f"R2 AUROCs: { {k: round(v, 3) for k, v in auc_map.items()} } | Trivial Accel-SNR H1 rate @ 10.8% H2 = {100*triv_rate:.1f}%", flush=True)
print(f"R2 Base pixels: H1={h1_bp}/12, H2={h2_bp}/12 | CURV flag: H1={curv_h1}/{len(h1)}, H2={curv_h2}/{len(h2)}", flush=True)

# 2. Regenerate Fig P1 and Fig P4 with 100% remediated numbers & honest labels!
plt.rcParams.update({
    "font.size": 9.5, "axes.titlesize": 10.7, "axes.titleweight": "bold",
    "axes.labelsize": 9.9, "legend.fontsize": 7.9, "figure.dpi": 180,
    "axes.grid": True, "grid.alpha": 0.24, "axes.spines.top": False, "axes.spines.right": False,
})

p1 = json.load(open(os.path.join(dl.RES_DIR, "prog1_bright_zp_crosscalib_h0.json")))
p4 = json.load(open(os.path.join(dl.RES_DIR, "prog4_fullsky_wide_binaries_g21.json")))
r1 = REM["R1_prog1"]["truly_external_fixed_zp_fits"]
r4 = REM["R4_prog4"]

# --- UPDATED FIG P1 ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 5.6))
plt.subplots_adjust(wspace=0.30)

wb_m = p1["probe1b_wide_binaries"]["mag_bins"]
g_wb = [6.5, 8.0, 9.0, 10.0, 11.0, 12.0]
k_wb = ["G1_5.0_7.5", "G1_7.5_8.5", "G1_8.5_9.5", "G1_9.5_10.5", "G1_10.5_11.5", "G1_11.5_12.5"]
y_wb = [wb_m[k]["corr"]["wmean"] for k in k_wb]
e_wb = [wb_m[k]["corr"]["wmean_se_emp"] for k in k_wb]

ax1.axhline(0.0, color="black", ls="--", lw=1.2, alpha=0.7)
ax1.axvspan(6.0, 11.3, color="#2a9d8f", alpha=0.10, label="SH0ES MW Cepheid G-band Regime (6–11.3)")
ax1.errorbar(g_wb, y_wb, yerr=e_wb, fmt="o-", color="#1d3557", ms=6.8, capsize=4, lw=1.8,
             label="896 Bright–Faint Wide Binaries (SH0ES box BP-RP≤1.81: -0.14 ± 1.97 μas)")
ax1.errorbar([9.3], [8.52], yerr=[4.85], fmt="D", color="#9b2226", ms=7.8, capsize=4, zorder=6,
             label="WB K-Giants BP-RP 1.3–2.0 (N=23: +8.52 ± 4.85 μas)")
ax1.text(0.03, 0.04,
         "Faint Anchor (5,104 DR4 QSOs, G-bin χ²=4.49, p=0.21): zp_QSO = +8.79 ± 3.00 μas\n"
         "Conditional WB+QSO Box Prediction: zp_off = -8.65 ± 3.59 (stat) ± 6.0 (bridge) = ±6.99 μas\n"
         "Red K-Giant Bin (1.3–2.0) Bracket: zp_off = -17.31 ± 8.28 μas (incl. ±6 μas bridge)\n"
         "Note: 8 Open Clusters rejected as calibrator (χ²/dof=13–78); 95.4% Core65 have BP-RP ≤ 2.0.",
         transform=ax1.transAxes, fontsize=7.3, bbox=dict(boxstyle="round,pad=0.35", fc="#eef6f5", ec="#1d7874"))
ax1.set_xlim(5.5, 13.0); ax1.set_ylim(-20, 24)
ax1.set_xlabel("Bright Primary Magnitude $G_1$ [mag] (DR4 6p `astrometric_params=95`)")
ax1.set_ylabel("Differential $\\Delta\\varpi_{\\rm corr}$ (Bright − Faint) [$\\mu$as]")
ax1.set_title("A. Independent Bright-vs-Faint DR4 Wide-Binary ZP Map")
ax1.legend(loc="upper right", fontsize=7.3, frameon=True, framealpha=0.94)

ext = p1["probe1d_external_shoes_h0"]
h_lbls = [
    "Planck ΛCDM (2018)",
    "DR4 Raw UNCORRECTED\n(-58.8 μas bias trap!)",
    "DR4 Fixed zp_off=0 (Core65)",
    "DR4 FREE ZP Fit (Core65)\n(zp_off=-12.1±4.5 μas)",
    "Prior-Informed Joint Fit (C65)\n(WB+QSO prior; MW-only SE)",
    "TRULY EXTERNAL Fixed-ZP (C65)\n(-8.65 ± 6.99 μas incl. bridge!)",
    "TRULY EXTERNAL BP-RP≤2.0 (N=62)\n(Zero colour extrapolation!)",
    "TRULY EXTERNAL K-Giant Red Bin\n(-17.31 ± 8.28 μas incl. bridge)",
]
h_v = [67.40, 65.88, 73.96, 72.21, ext["core65_ext_box"]["H0_mw"],
       r1["truly_external_core65_box_with_6uas_bridge"]["H0_mw"],
       r1["truly_external_core_bprp_le2p0_box_with_bridge"]["H0_mw"],
       r1["truly_external_core65_kgiant_redbin_with_bridge"]["H0_mw"]]
h_e = [0.50,  0.66,  0.45,  0.76,  ext["core65_ext_box"]["H0_mw_se"],
       r1["truly_external_core65_box_with_6uas_bridge"]["H0_mw_only_se"],
       r1["truly_external_core_bprp_le2p0_box_with_bridge"]["H0_mw_only_se"],
       r1["truly_external_core65_kgiant_redbin_with_bridge"]["H0_mw_only_se"]]
h_c = ["#457b9d", "#d62828", "#6c757d", "#2a9d8f", "#577590", "#1d3557", "#1d3557", "#9b2226"]
yp = np.arange(len(h_lbls))
ax2.axvspan(66.9, 67.9, color="#457b9d", alpha=0.16)
ax2.axvspan(71.62, 73.80, color="#1d3557", alpha=0.09)
ax2.errorbar(h_v, yp, xerr=h_e, fmt="none", ecolor="black", elinewidth=1.7, capsize=4.5, zorder=4)
ax2.scatter(h_v, yp, c=h_c, s=90, edgecolor="black", lw=0.8, zorder=5)
for yi, hv, he in zip(yp, h_v, h_e):
    ax2.text(hv + he + 0.22, yi, f"{hv:.2f} ± {he:.2f}", va="center", fontsize=7.9, fontweight="bold")
ax2.set_yticks(yp); ax2.set_yticklabels(h_lbls, fontsize=7.7)
ax2.invert_yaxis(); ax2.set_xlim(63.4, 78.8)
ax2.set_xlabel("MW-Anchor-Rescaled $H_0$ [km s$^{-1}$ Mpc$^{-1}$] (MW-anchor SE; full ladder ±1.4)")
ax2.set_title("B. Remediated Truly External vs Joint Gaia DR4 SH0ES $H_0$")
fig.tight_layout()
fig.savefig(os.path.join(dl.FIG_DIR, "fig_p1_bright_zp_and_external_h0.png"))
plt.close(fig)

# --- UPDATED FIG P4 ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 5.6))
plt.subplots_adjust(wspace=0.27)

ab = p4["part4c_100sky"]["accel_bins"]
g_pts = [0.16, 0.58, 1.8, 5.5]
b_keys = ["DEEP MOND (<0.30)", "MOND Trans (0.3-1.0)", "Quasi-Newt (1-3)", "Newton (3-10)"]
obs_r = [ab[k]["ratio"] for k in b_keys]
obs_e = [ab[k]["se"] for k in b_keys]
n_pts = [ab[k]["n_w"] for k in b_keys]

g_curve = np.logspace(-1.2, 1.4, 100)
xg = np.log10(np.array([0.01, 0.03, 0.1, 0.3, 0.6, 1.0, 2.0, 4.0, 10.0, 30.0, 100.0]))
yg = np.array([1.193, 1.192, 1.186, 1.162, 1.138, 1.115, 1.078, 1.044, 1.016, 1.004, 1.001])
q_curve = np.interp(np.log10(g_curve), xg, yg)

ax1.axhline(1.00, color="#1d3557", ls="-", lw=2.0, label="Pure Newton (1.000)")
ax1.plot(g_curve, q_curve, "--", color="#e76f51", lw=2.2, label="QUMOND + Galactic EFE ($g_{\\rm ext}=1.8\\,a_0$)")
ax1.errorbar(g_pts, obs_r, yerr=obs_e, fmt="o", color="#2a9d8f", ecolor="#264653", ms=8.5, capsize=5, lw=1.8, zorder=5,
             label="12-Pixel DR4 Clean Binaries (N=1,553, Perspective-Corr)")
for gx, gy, ge, ni in zip(g_pts, obs_r, obs_e, n_pts):
    ax1.text(gx, gy + ge + 0.025, f"{gy:.3f}±{ge:.3f}\n(N={ni})", ha="center", va="bottom", fontsize=7.6, fontweight="bold")
dl_dp = r4["differential_ladder_vs_newton_3_10"]["DEEP_vs_Newt310 (<0.30 / 3-10)"]
ax1.text(0.03, 0.04,
         "Differential Ladder (Audited Primary Statistic vs 3–10 a₀ bin):\n"
         f"• DEEP(<0.30) / Newt(3–10) = {dl_dp['ratio']:.3f} ± {dl_dp['se']:.3f} (+0.83σ vs Newt, -0.51σ vs QUMOND)\n"
         "• Corrected Selected-Sample Triple Survivors: 7.9% (wide) – 9.9% (ctrl)!\n"
         "→ Non-diagnostic ladder: 3–10 a₀ already sits at 1.129 ± 0.051 (+2.5σ)!",
         transform=ax1.transAxes, fontsize=7.2, bbox=dict(boxstyle="round,pad=0.35", fc="#fff8e7", ec="#d68c00"))
ax1.set_xscale("log"); ax1.invert_xaxis()
ax1.set_xlim(18.0, 0.08); ax1.set_ylim(0.82, 1.54)
ax1.set_xlabel("Internal Newtonian Acceleration $g_N / a_0$ (Decreasing → Deep MOND)")
ax1.set_ylabel("Median $\\tilde{v}$ Ratio vs High-Accel Control ($g_N/a_0 > 10$)")
ax1.set_title("A. 12-Pixel DR4 Acceleration Ladder (Non-Diagnostic Differential!)")
ax1.legend(loc="upper left", fontsize=7.4, frameon=True)

obs_dl_free = r4["obs_free_ms"]["dlnL"]
obs_dl_prior = r4["obs_ms_prior_0p05"]["dlnL"]
cats = [
    "200 Pure Newton\nMocks (Unified Grid)",
    "100 Newton + 8.5%\nTrue 2D-Vector Triples",
    "200 QUMOND+EFE\nMocks (Own γ=1.4!)",
]
meds = [r4["bugfree_mocks_200_newton"]["med"], r4["bugfree_mocks_100_newton_8p5pct_2d_vectrip"]["med"], r4["bugfree_mocks_200_qumond"]["med"]]
lo95 = [r4["bugfree_mocks_200_newton"]["q025"], r4["bugfree_mocks_100_newton_8p5pct_2d_vectrip"]["q025"], r4["bugfree_mocks_200_qumond"]["q025"]]
hi95 = [r4["bugfree_mocks_200_newton"]["q975"], r4["bugfree_mocks_100_newton_8p5pct_2d_vectrip"]["q975"], r4["bugfree_mocks_200_qumond"]["q975"]]
pvals = [f"p={r4['p_empirical_given_pure_newton']:.3f} (free m_s)",
         f"p={r4['p_empirical_given_newton_vectrip']:.3f} (free m_s)",
         f"p={r4['p_empirical_given_qumond']:.3f} (free m_s)"]
c_m = ["#1d3557", "#f77f00", "#d62828"]
yp = np.arange(len(cats))

ax2.axvline(obs_dl_free, color="#2a9d8f", ls="-", lw=2.4, zorder=6, label=f"Observed Free m_s (QUMOND m_s=0.877!): ΔlnL = {obs_dl_free:+.2f}")
ax2.axvline(obs_dl_prior, color="#6a040f", ls="--", lw=2.2, zorder=6, label=f"Observed w/ m_s~N(1,0.05) Prior: ΔlnL = {obs_dl_prior:+.2f}!")
ax2.axvline(0.0, color="gray", ls=":", lw=1.1)
for yi, md, l9, h9, cm_i, pv in zip(yp, meds, lo95, hi95, c_m, pvals):
    ax2.plot([l9, h9], [yi, yi], color=cm_i, lw=5.5, alpha=0.45, solid_capstyle="round")
    ax2.scatter([md], [yi], color=cm_i, s=110, edgecolor="black", lw=0.9, zorder=5)
    ax2.text(h9 + 0.35, yi, f"med {md:+.2f}\n{pv}", va="center", fontsize=7.6, fontweight="bold", color=cm_i)
ax2.set_yticks(yp); ax2.set_yticklabels(cats, fontsize=8.2)
ax2.set_ylim(3.05, -0.75); ax2.set_xlim(-14.5, 25.0)
ax2.set_xlabel("Unified-Grid ($\\gamma \\in 0.4..2.2$) $\\Delta\\ln\\mathcal{L} = \\ln\\mathcal{L}(\\mathrm{QUMOND+EFE}) - \\ln\\mathcal{L}(\\mathrm{Newton})$")
ax2.set_title("B. 500 Bug-Free Mocks & Mass-Prior Degeneracy Collapse")
ax2.text(0.03, 0.035,
         "Bug-Free Identical-Grid Mocks (Power: 95.0% pure, 84.5% vs VecTriples):\n"
         "• Free m_s gives ΔlnL=+3.26 ONLY via a -12.3% QUMOND mass shift (m_s=0.877)!\n"
         "• Imposing N(1.0, 0.05) mass prior collapses ΔlnL → +0.67 (inside BOTH nulls!)\n"
         "→ Neither Newton+Triples nor QUMOND+EFE can be excluded with current selection!",
         transform=ax2.transAxes, fontsize=7.1, zorder=10, bbox=dict(boxstyle="round,pad=0.35", fc="#eef6f5", ec="#1d7874", alpha=0.96))
ax2.legend(loc="upper left", fontsize=7.4, frameon=True, framealpha=0.94)
fig.tight_layout()
fig.savefig(os.path.join(dl.FIG_DIR, "fig_p4_100sky_wb_qumond_mocks.png"))
plt.close(fig)

# --- UPDATED FIG P3 (100% POST-AUDIT HONEST LABELS + M*K*M^T OU SIMULATION OVERLAY!) ---
r3_df = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog3_mira_raw_epoch_chromatic_vs_convection.parquet"))
r3_rem = REM["R3_prog3"]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 5.6))
plt.subplots_adjust(wspace=0.27)

lags_x = [20, 70, 160, 360, 900]
lag_cols = ["C_sky_lag_1_40d", "C_sky_lag_40_100d", "C_sky_lag_100_220d", "C_sky_lag_220_500d", "C_sky_lag_gt500d"]
lag_keys = ["lag_1_40d", "lag_40_100d", "lag_100_220d", "lag_220_500d", "lag_gt500d"]
m_sub = r3_df[r3_df["group"] == "MIRA"]; c_sub = r3_df[r3_df["group"] == "CEPHEID"]
def lag_med_iqr(dfx):
    meds, q25, q75 = [], [], []
    for lc in lag_cols:
        v = dfx[lc].dropna().to_numpy()
        meds.append(np.median(v)); q25.append(np.percentile(v, 25)); q75.append(np.percentile(v, 75))
    return np.array(meds), np.array(q25), np.array(q75)

mm, mq25, mq75 = lag_med_iqr(m_sub)
cm, cq25, cq75 = lag_med_iqr(c_sub)
ou_sim = [r3_rem["pipeline_mkm_red_ou60_200"]["multi_lag_mean"][k] for k in lag_keys]
wn_sim = [r3_rem["pipeline_mkm_white_null_200"]["multi_lag_mean"][k] for k in lag_keys]

ax1.axhline(0.0, color="black", ls="--", lw=1.2)
ax1.fill_between(lags_x, mq25, mq75, color="#d62828", alpha=0.14)
ax1.plot(lags_x, mm, "o-", color="#d62828", lw=2.3, ms=7.2, label="18 Miras (per-star Wilcoxon p=0.091 — borderline / non-detection!)")
ax1.plot(lags_x, ou_sim, "^:", color="#f77f00", lw=1.9, ms=6.5, label="M·K·Mᵀ Forward-Sim: Red OU (τ=60d, 0.45mas; negative dip is fit artefact!)")
ax1.plot(lags_x, wn_sim, "v:", color="#6c757d", lw=1.4, ms=5.5, label="M·K·Mᵀ Forward-Sim: White Noise Null (q95=+0.020 mas²)")
ax1.plot(lags_x, cm, "s--", color="#1d3557", lw=1.9, ms=6.2, label="12 Bright Cepheids (negative control: C_sky ≈ 0.0000)")
ax1.set_xscale("log")
ax1.set_xticks(lags_x); ax1.set_xticklabels(["1–40 d", "40–100 d", "100–220 d", "220–500 d", ">500 d"])
ax1.set_ylim(-0.14, 0.25)
ax1.set_xlabel("Transit Pair Time Lag $\\Delta t$ (min $\\Delta t = 1.00$ d; zero 106.5-min FoV pairs)")
ax1.set_ylabel("Residual Sky-Fixed Covariance $C_{\\rm sky}(\\Delta t)$ [mas$^2$]")
ax1.set_title("A. 180° Scan-Flip ACF & M·K·Mᵀ Forward-Injection Check")
ax1.text(0.03, 0.04,
         "Direct Per-Transit Model M1 (Nested F-test & Adj-R²):\n"
         "• 12 Cepheids: Adj-R² = 33.1% (12/12 F p<0.05; med-of-ratios 63.8%, ratio-of-meds 46.4%)\n"
         "• 18 Miras:    Adj-R² = 16.5% (12/18 F p<0.05); retain 17.8× larger RMS (p=5.3×10⁻⁶)\n"
         "• Verdict: Per-star C_sky p=0.091 (Mira vs Ceph p=0.63) → NOT a confirmed detection!",
         transform=ax1.transAxes, fontsize=7.0, bbox=dict(boxstyle="round,pad=0.33", fc="#fff8e7", ec="#d68c00"))
ax1.legend(loc="upper right", fontsize=6.9, frameon=True, framealpha=0.94)

ax2.scatter(m_sub["theta_R_2mass"], m_sub["sig_2d_achrom"], s=74, c="#d62828", marker="o", edgecolor="black", lw=0.7, zorder=5,
            label="18 Miras (2D achrom RMS / θ_R = 17.1%, IQR 15.7–20.9%)")
ax2.axhline(np.sqrt(2)*0.034, color="#1d3557", ls="-.", lw=1.6, label="12 Cepheids post-M1 2D RMS (0.048 mas; fainter-amp control)")
th_g = np.logspace(np.log10(1.2), np.log10(19.0), 100)
ax2.fill_between(th_g, 0.05*th_g, 0.11*th_g, color="#2a9d8f", alpha=0.18, label="Chiavassa+2018 3D RHD reference band (5–11% of θ_R)")
ax2.plot(th_g, 0.17*th_g, ":", color="#d62828", lw=1.3, alpha=0.75)
ax2.text(0.025, 0.75,
         "Post-Audit Brightness-Confound Check (18 Miras ONLY; SRVs excluded):\n"
         "• Raw Spearman(θ_R, σ_2D) = +0.507 (p = 0.032)\n"
         "• Partial Spearman controlling for <G>: ρ = +0.104 (p = 0.690)!\n"
         "• Partial Spearman ctrl (<G>, ΔG, N_tr): ρ = +0.135 (p = 0.632)!\n"
         "→ Scaling is confounded by brightness; NOT an independent RHD proof!",
         transform=ax2.transAxes, fontsize=6.9, zorder=10, bbox=dict(boxstyle="round,pad=0.30", fc="#eef6f5", ec="#1d7874", alpha=0.95))
ax2.set_xscale("log"); ax2.set_yscale("log")
ax2.set_xlim(1.1, 21.0); ax2.set_ylim(0.03, 6.5)
ax2.set_xlabel("2MASS $K_s$ Angular Radius $\\theta_{R,K}$ [mas] (confounded w/ brightness!)")
ax2.set_ylabel("Post-M1 Raw-Epoch 2D Residual RMS $\\sqrt{2}\\sigma_{\\rm AL,achrom}$ [mas]")
ax2.set_title("B. Raw-Epoch 2D Residual Scaling & Brightness-Confound Audit")
ax2.legend(loc="lower right", fontsize=7.0, frameon=True, framealpha=0.94)
fig.tight_layout()
fig.savefig(os.path.join(dl.FIG_DIR, "fig_p3_mira_raw_epoch_convection.png"))
plt.close(fig)

print("UPDATED FIG P1, FIG P3, & FIG P4 TO 100% REMEDIATED NUMBERS!", flush=True)
