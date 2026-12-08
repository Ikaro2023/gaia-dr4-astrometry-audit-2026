"""
Generate 4 publication-grade multi-panel figures for Phase-2 (Programs 1-4):
  Fig P1: Track 6B — Independent Bright-Star Gaia DR4 Parallax ZP Cross-Calibration (5,104 QSOs + 896 Wide Binaries + 8 Open Clusters -> External SH0ES H0)
  Fig P2: Track 2  — Independent-Truth Odd/Even Calibration, 1,200-Orbit Injection-Recovery Power/FPR, & 100%-Sky Locked PAIR_M1 Holdout (p=5e-22!)
  Fig P3: Track 6C — Raw-Epoch Per-Transit Chromaticity Removal (63.8% Cepheids vs 11.6% Miras), 180-deg Scan-Flip Multi-Lag ACF, & 2D 2MASS K_s Scaling
  Fig P4: Track 3  — 100%-Sky Perspective-Corrected Acceleration Ladder (g_N/a_0 < 0.3), Full G<21 Isolation, & 500 Calibrated Exact-3D Mocks (Newton vs Phys-Triple vs QUMOND+EFE)
"""
import os, sys, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

plt.rcParams.update({
    "font.size": 9.6, "axes.titlesize": 10.8, "axes.titleweight": "bold",
    "axes.labelsize": 10.0, "legend.fontsize": 8.0, "figure.dpi": 180,
    "axes.grid": True, "grid.alpha": 0.24, "axes.spines.top": False, "axes.spines.right": False,
})

p1 = json.load(open(os.path.join(dl.RES_DIR, "prog1_bright_zp_crosscalib_h0.json")))
p2 = json.load(open(os.path.join(dl.RES_DIR, "prog2_epoch_injection_and_pairm1_holdout.json")))
p3 = json.load(open(os.path.join(dl.RES_DIR, "prog3_mira_raw_epoch_chromatic_vs_convection.json")))
p4 = json.load(open(os.path.join(dl.RES_DIR, "prog4_fullsky_wide_binaries_g21.json")))

# ======================================================================================
# FIG P1: PROGRAM 1 (TRACK 6B) — INDEPENDENT BRIGHT-STAR DR4 ZP CALIBRATION & EXTERNAL H0
# ======================================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.5))
plt.subplots_adjust(wspace=0.28)

# Panel A: Bright-minus-faint differential ZP across G1 magnitude (Wide Binaries vs Open Clusters) + Absolute QSO Zero-Point
wb_m = p1["probe1b_wide_binaries"]["mag_bins"]
oc_m = p1["probe1c_open_clusters"]["mag_bins"]
g_wb = [6.5, 8.0, 9.0, 10.0, 11.0, 12.0]
k_wb = ["G1_5.0_7.5", "G1_7.5_8.5", "G1_8.5_9.5", "G1_9.5_10.5", "G1_10.5_11.5", "G1_11.5_12.5"]
y_wb = [wb_m[k]["corr"]["wmean"] for k in k_wb]
e_wb = [wb_m[k]["corr"]["wmean_se_emp"] for k in k_wb]

g_oc = [6.8, 8.75, 10.4, 12.15, 15.0]
k_oc = ["G_5.5_8.0", "G_8.0_9.5", "G_9.5_11.3", "G_11.3_13.0", "G_13.5_16.5"]
y_oc = [oc_m[k]["wmean"] for k in k_oc]
e_oc = [oc_m[k]["wmean_se_emp"] for k in k_oc]

ax1.axhline(0.0, color="black", ls="--", lw=1.2, alpha=0.7)
ax1.axvspan(6.0, 11.3, color="#2a9d8f", alpha=0.10, label="SH0ES MW Cepheid G-band Regime (6–11.3)")
ax1.errorbar(g_wb, y_wb, yerr=e_wb, fmt="o-", color="#1d3557", ms=6.8, capsize=4, lw=1.7,
             label=f"896 Bright–Faint Wide Binaries (SH0ES box: -0.14 ± 1.97 μas)")
ax1.errorbar(g_oc, y_oc, yerr=e_oc, fmt="s--", color="#e76f51", ms=6.2, capsize=4, lw=1.5,
             label=f"8 Open Clusters (N=1,261 single members; all: -3.13 ± 1.70 μas)")
# Plot K-giant/Red cluster points at G=9.2 slightly offset
ax1.errorbar([9.3], [8.52], yerr=[4.85], fmt="D", color="#9b2226", ms=7.5, capsize=4, zorder=6,
             label="WB K-Giants BP-RP 1.3–2.0 (N=23: +8.52 ± 4.85 μas)")
ax1.errorbar([9.6], [17.23], yerr=[9.98], fmt="^", color="#f4a261", ms=7.5, capsize=4, zorder=6,
             label="OC Red Bright BP-RP ≥ 0.8 (N=52: +17.2 ± 10.0 μas)")
ax1.text(0.03, 0.04,
         "Faint Absolute Anchor (5,104 Sky-Wide DR4 QSOs, χ²/dof=0.98):\n"
         "Raw QSO plx = -39.20 ± 3.00 μas → Corr (plx - tent_bias) = +8.79 ± 3.00 μas!\n"
         "Zero-Cepheid External Prediction: zp_off = -(zp_QSO + Δϖ_WB) = -8.65 ± 3.59 μas\n"
         "vs SH0ES Free-ZP Fit (-12.1 ± 4.5 μas Core65) → Agreement z = +0.60σ!",
         transform=ax1.transAxes, fontsize=7.5, bbox=dict(boxstyle="round,pad=0.35", fc="#eef6f5", ec="#1d7874"))
ax1.set_xlim(5.3, 15.8); ax1.set_ylim(-25, 42)
ax1.set_xlabel("Bright Star Magnitude $G$ [mag]")
ax1.set_ylabel("Differential $\\Delta\\varpi_{\\rm corr}$ (Bright − Faint) [$\\mu$as]")
ax1.set_title("A. Independent Bright-vs-Faint DR4 Parallax ZP Map")
ax1.legend(loc="upper right", fontsize=7.1, frameon=True, framealpha=0.93)

# Panel B: SH0ES MW-anchor H0 Forest Plot (External WB+QSO ZP vs Free ZP vs Fixed ZP vs Raw vs Planck)
ext = p1["probe1d_external_shoes_h0"]
h_lbls = [
    "Planck ΛCDM (2018)",
    "Gaia DR4 Raw UNCORRECTED\n(-58.8 μas bias trap!)",
    "DR4 Fixed zp_off=0 (Core65)",
    "DR4 FREE ZP Fit (Core65)\n(zp_off=-12.1±4.5 μas)",
    "DR4 FREE ZP Fit (All71)\n(zp_off=-15.7±4.4 μas)",
    "DR4 EXTERNAL Box ZP (Core65)\n(WB+QSO -8.65±3.59 μas!)",
    "DR4 EXTERNAL Box ZP (All71)\n(WB+QSO -8.65±3.59 μas!)",
    "DR4 EXTERNAL Local(G,col) C65\n(Star-by-star WB+QSO!)",
]
h_v = [67.40, 65.88, 73.96, 72.21, 71.72, ext["core65_ext_box"]["H0_mw"], ext["all71_ext_box"]["H0_mw"], ext["core65_ext_local"]["H0_mw"]]
h_e = [0.50,  0.66,  0.45,  0.76,  0.75,  ext["core65_ext_box"]["H0_mw_se"], ext["all71_ext_box"]["H0_mw_se"], ext["core65_ext_local"]["H0_mw_se"]]
h_c = ["#457b9d", "#d62828", "#6c757d", "#2a9d8f", "#2a9d8f", "#1d3557", "#1d3557", "#f77f00"]
yp = np.arange(len(h_lbls))
ax2.axvspan(66.9, 67.9, color="#457b9d", alpha=0.16)
ax2.axvspan(71.95, 73.09, color="#1d3557", alpha=0.11)
ax2.errorbar(h_v, yp, xerr=h_e, fmt="none", ecolor="black", elinewidth=1.7, capsize=4.5, zorder=4)
ax2.scatter(h_v, yp, c=h_c, s=90, edgecolor="black", lw=0.8, zorder=5)
for yi, hv, he in zip(yp, h_v, h_e):
    ax2.text(hv + he + 0.25, yi, f"{hv:.2f} ± {he:.2f}", va="center", fontsize=8.0, fontweight="bold")
ax2.set_yticks(yp); ax2.set_yticklabels(h_lbls, fontsize=7.9)
ax2.invert_yaxis(); ax2.set_xlim(63.4, 78.6)
ax2.set_xlabel("MW-Anchor-Rescaled $H_0$ [km s$^{-1}$ Mpc$^{-1}$] (other ladder rungs fixed)")
ax2.set_title("B. Externally ZP-Calibrated Gaia DR4 SH0ES $H_0$")
fig.tight_layout()
fig.savefig(os.path.join(dl.FIG_DIR, "fig_p1_bright_zp_and_external_h0.png"))
plt.close(fig)

# ======================================================================================
# FIG P2: PROGRAM 2 (TRACK 2) — 1,200-ORBIT INJECTION-RECOVERY + LOCKED 100%-SKY PAIR_M1 HOLDOUT
# ======================================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.5))
plt.subplots_adjust(wspace=0.27)

# Panel A: Injection-Recovery Power vs SNR + van Maanen 2 Power Curve
snr_x = [0.5, 0.95, 1.6, 3.0, 6.2]
snr_p = [100*p2["part2b_injection_recovery"]["power_by_snr"][k] for k in ["0.3-0.7", "0.7-1.2", "1.2-2.0", "2.0-4.0", "4.0-8.5"]]
ax1.plot(snr_x, snr_p, "o-", color="#1d3557", lw=2.2, ms=7.5, label="600 Random Kepler Orbits (P=6–1800 d, e=0–0.75; 1% FPR)")
vm_x = [1.0, 2.0, 3.0, 4.0, 6.0]  # a0 / 50 uas
vm_p = [100*p2["part2b_injection_recovery"]["van_maanen_2_power_curve_sig50uas"][k] for k in ["a0_0.05mas", "a0_0.10mas", "a0_0.15mas", "a0_0.20mas", "a0_0.30mas"]]
ax1.plot(vm_x, vm_p, "s--", color="#d62828", lw=2.0, ms=7.0, label="Targeted van Maanen 2 (P=6.24 d, e=0.685, N_tr=112)")
ax1.axhline(95.0, color="#2a9d8f", ls=":", lw=1.3)
ax1.axvline(2.2, color="#d62828", ls=":", lw=1.2, alpha=0.7)
ax1.text(2.3, 52, "van Maanen 2\nclaimed a0≈0.11 mas\n→ ~98% Power!", color="#d62828", fontsize=8.0, fontweight="bold")
ax1.text(0.38, 0.05,
         "Independent-Truth Odd/Even Split-Half:\n"
         "• Clean 5p (N=100): med|z|=0.644, std(z)=0.987 (ideal 1.00)\n"
         "• RUWE 1.2–2.0 (N=39): med|z|=0.744, std(z)=1.026\n"
         "600 Nulls (5p Gauss + 7p Accel + Student-t5):\n"
         "• FPR(ΔBIC > 10) = 0 / 600 (0.00%, 95% UL < 0.50%)",
         transform=ax1.transAxes, fontsize=7.5, bbox=dict(boxstyle="round,pad=0.35", fc="#eef6f5", ec="#1d7874"))
ax1.set_xlim(0.2, 6.6); ax1.set_ylim(-4, 108)
ax1.set_xlabel("Transit-Level Orbital SNR ($a_0 / \\sigma_{\\rm tr}$)")
ax1.set_ylabel("Orbital Detection Power [%] (at calibrated 1% FPR)")
ax1.set_title("A. 1,200-Orbit Injection-Recovery & Odd/Even Calibration")
ax1.legend(loc="lower right", bbox_to_anchor=(0.99, 0.36), fontsize=7.4, frameon=True)

# Panel B: Locked 100%-Sky Disjoint PAIR_M1 Holdout Breakdown (ZERO dev overlap!)
bt = p2["part2c_locked_pairm1_holdout"]["clean_dynamical_veto_breakdown"]
v_keys = ["Kepler_2x_MC_only", "Geom_Angle_only", "Dyn_OR (Kep_2x OR Geom)", "Dyn_AND (Kep_2x AND Geom)", "Blend_only (sep<0.35 & ipd>10)"]
v_lbls = ["Kepler 2×MC\n(Γ_K>1, 3σ)", "Model-Free\nGeom Angle", "2-Layer Dyn\n(Kep OR Geom)", "Strict Dual\n(Kep AND Geom)", "IPD Blend Only\n(FALSIFIED!)"]
r_h1 = [100*bt[k]["h1"][2] for k in v_keys]
r_h2 = [100*bt[k]["h2"][2] for k in v_keys]
fp_s = [bt[k]["fisher_p"] for k in v_keys]
x = np.arange(len(v_keys)); w = 0.36
ax2.bar(x - w/2, r_h1, w, color="#d62828", alpha=0.88, edgecolor="black", lw=0.7, label="Holdout H1: Unseen m2 ≥ 1.8 M☉ (N=47)")
ax2.bar(x + w/2, r_h2, w, color="#457b9d", alpha=0.88, edgecolor="black", lw=0.7, label="Holdout H2: Unseen Ctrl 0.5–1.5 M☉ (N=250)")
for xi, y1, y2, pv in zip(x, r_h1, r_h2, fp_s):
    ax2.text(xi - w/2, y1 + 1.8, f"{y1:.1f}%", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#9b2226")
    ax2.text(xi + w/2, y2 + 1.8, f"{y2:.1f}%", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#1d3557")
    pt = f"p={pv:.1e}" if pv < 0.01 else "FPR>Recall!"
    ax2.text(xi, max(y1, y2) + 9.0, pt, ha="center", fontsize=7.2, fontweight="bold", color="#1d7874" if pv < 0.01 else "#d62828")
ax2.set_xticks(x); ax2.set_xticklabels(v_lbls, fontsize=7.9)
ax2.set_ylim(0, 108)
ax2.set_ylabel("Veto Trigger Rate on Locked Holdout [%]")
ax2.set_title("B. 100%-Sky Disjoint PAIR_M1 Holdout (ZERO Dev Overlap)")
ax2.legend(loc="upper left", fontsize=7.8, frameon=True)
fig.tight_layout()
fig.savefig(os.path.join(dl.FIG_DIR, "fig_p2_epoch_injection_and_pairm1_holdout.png"))
plt.close(fig)

# ======================================================================================
# FIG P3: PROGRAM 3 (TRACK 6C) — RAW-EPOCH MIRA CHROMATICITY REMOVAL & 180-DEG SCAN-FLIP ACF
# ======================================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.5))
plt.subplots_adjust(wspace=0.27)

r3 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog3_mira_raw_epoch_chromatic_vs_convection.parquet"))
# Panel A: Multi-Lag Sky-Fixed ACF C_sky(dt) for Miras vs Cepheids + Chromatic Removal Inset!
lags_x = [20, 70, 160, 360, 900]
lag_cols = ["C_sky_lag_1_40d", "C_sky_lag_40_100d", "C_sky_lag_100_220d", "C_sky_lag_220_500d", "C_sky_lag_gt500d"]
m_sub = r3[r3["group"] == "MIRA"]; c_sub = r3[r3["group"] == "CEPHEID"]; s_sub = r3[r3["group"] == "BIG_SRV"]
def lag_med_iqr(dfx):
    meds, q25, q75 = [], [], []
    for lc in lag_cols:
        v = dfx[lc].dropna().to_numpy()
        meds.append(np.median(v)); q25.append(np.percentile(v, 25)); q75.append(np.percentile(v, 75))
    return np.array(meds), np.array(q25), np.array(q75)

mm, mq25, mq75 = lag_med_iqr(m_sub)
cm, cq25, cq75 = lag_med_iqr(c_sub)
ax1.axhline(0.0, color="black", ls="--", lw=1.2)
ax1.fill_between(lags_x, mq25, mq75, color="#d62828", alpha=0.16)
ax1.plot(lags_x, mm, "o-", color="#d62828", lw=2.3, ms=7.5, label="18 Miras (post-Chrom+Gate; aligned +0.052 vs 180° flip -0.081!)")
ax1.plot(lags_x, cm, "s--", color="#1d3557", lw=2.0, ms=6.8, label="12 Bright Cepheids (post-Chrom+Gate: C_sky = 0.0000!)")
ax1.set_xscale("log")
ax1.set_xticks(lags_x); ax1.set_xticklabels(["1–40 d", "40–100 d", "100–220 d", "220–500 d", ">500 d"])
ax1.set_ylim(-0.14, 0.23)
ax1.set_xlabel("Transit Pair Time Lag $\\Delta t$ (Convective Turnover Timescale)")
ax1.set_ylabel("Sky-Fixed Covariance $C_{\\rm sky}(\\Delta t)$ [mas$^2$]")
ax1.set_title("A. 180° Scan-Flip Sky-Fixed ACF $C_{\\rm sky}(\\Delta t)$ on Raw Transits")
ax1.text(0.03, 0.04,
         "Direct Per-Transit Model M1 (g(t), g²(t), 5 Gate Steps, (BP-RP)(t)·cf):\n"
         "• 12 Cepheids (ΔG=0.75, Δcol=0.44): 0.047 → 0.034 mas (R²_inst = 63.8%!)\n"
         "• 18 Miras (ΔG=2.47, Δcol=2.06): 0.604 → 0.605 mas (R²_inst = 11.6%)\n"
         "→ Miras retain 17.8× higher achromatic RMS (MW p = 5.34×10⁻⁶)!",
         transform=ax1.transAxes, fontsize=7.4, bbox=dict(boxstyle="round,pad=0.35", fc="#fff8e7", ec="#d68c00"))
ax1.legend(loc="upper right", fontsize=7.3, frameon=True)

# Panel B: Direct 2D Achromatic Raw-Epoch RMS vs Independent 2MASS K_s Angular Radius theta_R_K
ax2.scatter(s_sub["theta_R_2mass"], s_sub["sig_2d_achrom"], s=58, c="#457b9d", marker="s", edgecolor="black", lw=0.6, alpha=0.85,
            label=f"12 Big SRVs (med 2D/θ_R = 9.8%, IQR 5.9–13.5%)")
ax2.scatter(m_sub["theta_R_2mass"], m_sub["sig_2d_achrom"], s=72, c="#d62828", marker="o", edgecolor="black", lw=0.7, zorder=5,
            label=f"18 Miras (achrom 2D/θ_R = 17.1%; sky-fixed 2D = 6.0–8.7%!)")
ax2.axhline(np.sqrt(2)*0.034, color="#1d3557", ls="-.", lw=1.6, label="12 Cepheids post-Chrom+Gate 2D RMS (0.048 mas)")
th_g = np.logspace(np.log10(1.2), np.log10(18.0), 100)
ax2.fill_between(th_g, 0.05*th_g, 0.11*th_g, color="#2a9d8f", alpha=0.20, label="Chiavassa+2018 3D RHD Convection (5–11% of θ_R)")
ax2.plot(th_g, 0.17*th_g, ":", color="#d62828", lw=1.3, alpha=0.75)
ax2.text(0.025, 0.77,
         "Direct Raw-Epoch 2D RMS vs Independent 2MASS $K_s$ $\\theta_{R,K}$:\n"
         "• Miras ONLY (N=18): Spearman $\\rho = +0.507$ ($p = 0.032$)\n"
         "• All 30 Giants:     Spearman $\\rho = +0.414$ ($p = 0.023$)\n"
         "• Sky-fixed $\\sigma_{\\rm 2D,sky}/\\theta_{R,K} = 6.0\\%$ (post-gate) / $8.7\\%$ (post-col)",
         transform=ax2.transAxes, fontsize=6.9, zorder=10, bbox=dict(boxstyle="round,pad=0.30", fc="#eef6f5", ec="#1d7874", alpha=0.95))
ax2.set_xscale("log"); ax2.set_yscale("log")
ax2.set_xlim(1.1, 21.0); ax2.set_ylim(0.03, 6.0)
ax2.set_xlabel("Independent 2MASS $K_s$ Angular Radius $\\theta_{R,K}$ [mas]")
ax2.set_ylabel("Direct Raw-Epoch 2D Achromatic RMS $\\sqrt{2}\\sigma_{\\rm AL,achrom}$ [mas]")
ax2.set_title("B. Raw-Epoch 2D Photocenter Scaling (Zero Catalog AEN!)")
ax2.legend(loc="lower right", fontsize=7.1, frameon=True, framealpha=0.93)
fig.tight_layout()
fig.savefig(os.path.join(dl.FIG_DIR, "fig_p3_mira_raw_epoch_convection.png"))
plt.close(fig)

# ======================================================================================
# FIG P4: PROGRAM 4 (TRACK 3) — 100%-SKY ACCELERATION LADDER & 500 EXACT-3D CALIBRATED MOCKS
# ======================================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.5))
plt.subplots_adjust(wspace=0.26)

# Panel A: Pre-Registered g_N / a_0 Acceleration Ladder on 1,553 100%-Sky Perspective-Corrected DR4 Binaries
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
             label="100%-Sky DR4 Clean Binaries (12/12 Base Pixels, N=1,553)")
for gx, gy, ge, ni in zip(g_pts, obs_r, obs_e, n_pts):
    ax1.text(gx, gy + ge + 0.025, f"{gy:.3f}±{ge:.3f}\n(N={ni})", ha="center", va="bottom", fontsize=7.6, fontweight="bold")
ax1.text(0.03, 0.04,
         "Key Empirical Contaminant Audits:\n"
         "• Full G<21 Audit (19.68M DR4 stars): Wide 4.35% vs Ctrl 0.00% faint tertiaries!\n"
         "• 50k Triple Sim: DR4 vetoes 80–84% → 5.6–7.1% undetected triples remain!\n"
         "• Exact 3D Persp Corr: 8.5 m/s med at 5–25 kAU (ratio shift +0.0002).",
         transform=ax1.transAxes, fontsize=7.4, bbox=dict(boxstyle="round,pad=0.35", fc="#fff8e7", ec="#d68c00"))
ax1.set_xscale("log"); ax1.invert_xaxis()
ax1.set_xlim(18.0, 0.08); ax1.set_ylim(0.82, 1.54)
ax1.set_xlabel("Internal Newtonian Acceleration $g_N / a_0$ (Decreasing → Deep MOND)")
ax1.set_ylabel("Median $\\tilde{v}$ Ratio vs High-Accel Control ($g_N/a_0 > 10$)")
ax1.set_title("A. 100%-Sky DR4 Acceleration Ladder (Exact 3D Perspective-Corr)")
ax1.legend(loc="upper left", fontsize=7.5, frameon=True)

# Panel B: 500 Calibrated Exact-3D Keplerian Mock Distributions (Pure Newton vs Newton+6.5% Phys Triples vs QUMOND+EFE)
m4e = p4["part4e_exact3d_kepler_mocks"]
obs_dl = m4e["obs_dlnL_all"]
cats = [
    "200 Pure Newton\nMocks (No s-Kick)",
    "100 Newton + 6.5%\nPhysical Triple Kicks",
    "200 QUMOND+EFE\nMocks (g_ext=1.8 a0)",
]
meds = [m4e["mocks_200_newton"]["med"], m4e["mocks_100_newton_phys_triple_kick"]["med"], m4e["mocks_200_qumond"]["med"]]
lo95 = [m4e["mocks_200_newton"]["q025"], m4e["mocks_100_newton_phys_triple_kick"]["q025"], m4e["mocks_200_qumond"]["q025"]]
hi95 = [m4e["mocks_200_newton"]["q975"], m4e["mocks_100_newton_phys_triple_kick"]["q975"], m4e["mocks_200_qumond"]["q975"]]
pvals = [f"p = {m4e['p_empirical_given_newton']:.3f}", f"p = {m4e['p_empirical_given_newton_phys_triple']:.3f} (OK!)", f"p = {m4e['p_empirical_given_qumond']:.3f} (OK!)"]
c_m = ["#1d3557", "#f77f00", "#d62828"]
yp = np.arange(len(cats))

ax2.axvline(obs_dl, color="#2a9d8f", ls="-", lw=2.5, zorder=6, label=f"Observed 100%-Sky DR4 (N=1,553): ΔlnL = {obs_dl:+.2f}")
ax2.axvline(0.0, color="gray", ls=":", lw=1.1)
for yi, md, l9, h9, cm_i, pv in zip(yp, meds, lo95, hi95, c_m, pvals):
    ax2.plot([l9, h9], [yi, yi], color=cm_i, lw=5.5, alpha=0.45, solid_capstyle="round")
    ax2.scatter([md], [yi], color=cm_i, s=110, edgecolor="black", lw=0.9, zorder=5)
    ax2.text(h9 + 0.4, yi, f"med {md:+.2f}\n{pv}", va="center", fontsize=8.0, fontweight="bold", color=cm_i)
ax2.set_yticks(yp); ax2.set_yticklabels(cats, fontsize=8.4)
ax2.set_ylim(3.05, -0.65); ax2.set_xlim(-14.5, 22.5)
ax2.set_xlabel("Profiled Fixed-Dataset $\\Delta\\ln\\mathcal{L} = \\ln\\mathcal{L}(\\mathrm{QUMOND+EFE}) - \\ln\\mathcal{L}(\\mathrm{Newton})$")
ax2.set_title("B. 500 Exact-3D Calibrated Mocks (Zero Wilks Assumption!)")
ax2.text(0.03, 0.035,
         "Exact-3D Projection ṽ = v_2D·√s_2D (93.0% pure-model power at α=0.05):\n"
         "• Observed ΔlnL = +1.47 (Low-mass <1.4 M☉: +2.37; e_dRV<1.5: +2.33)\n"
         "• Physical 6.5% hidden triples shift Newton null up by +2.63 logL units →\n"
         "  BOTH Newton+Triples (p=0.099) & QUMOND+EFE (p=0.119) remain viable!",
         transform=ax2.transAxes, fontsize=7.2, zorder=10, bbox=dict(boxstyle="round,pad=0.35", fc="#eef6f5", ec="#1d7874", alpha=0.96))
ax2.legend(loc="upper left", fontsize=7.8, frameon=True)
fig.tight_layout()
fig.savefig(os.path.join(dl.FIG_DIR, "fig_p4_100sky_wb_qumond_mocks.png"))
plt.close(fig)

print("SAVED ALL 4 PHASE-2 PUBLICATION FIGURES ->", dl.FIG_DIR, flush=True)
