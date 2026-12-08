"""Generate 3 publication-grade Phase-4 qualification & audit-closure figures and copy to artifact dir."""
import json, os, shutil, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

ART_DIR = r"C:\Users\OFFICE3\.gemini\antigravity\brain\0ff9f9f4-542b-4c4a-8f61-02dd7f282100"
plt.rcParams.update({
    "font.size": 9.5, "axes.titlesize": 10.5, "axes.titleweight": "bold",
    "axes.labelsize": 9.5, "legend.fontsize": 8.2, "figure.dpi": 160,
})

# ==========================================================================================
# FIG P4-1: GATE P2-D (v1 + PROSPECTIVE v2 CONFIRMATORY QUALIFICATION)
# ==========================================================================================
j2 = json.load(open(os.path.join(dl.RES_DIR, "p4_gate_p2d_epoch_qualified.json")))
j2v2 = json.load(open(os.path.join(dl.RES_DIR, "p4_v2_ipd_clean_confirmatory_holdout.json")))
df_v1 = pd.read_parquet(os.path.join(dl.DATA_DIR, "p4_gate_p2d_all_trials.parquet"))
df_ipd = pd.read_parquet(os.path.join(dl.DATA_DIR, "p4_gate_p2d_real295_forensic_ipd.parquet"))
df_v2 = pd.read_parquet(os.path.join(dl.DATA_DIR, "p4_v2_confirmatory_holdout_trials.parquet"))

fig, axs = plt.subplots(2, 2, figsize=(13.5, 9.6))

# Panel A: Null & Real-Star Empirical FPR across ALL cohorts (with 95% Wilson CI & 2.5% / 5.0% bounds!)
ax = axs[0, 0]
labels_fpr = [
    "Sys-Matched\n1.33x Nulls\n(N=300)",
    "v1 Real\nNo-IPD\n(N=295)",
    "v1 Post-Hoc\nIPD-Clean\n(N=229)",
    "v2 Prosp.\nAll-P\n(N=302)",
    "v2 Prosp.\n[10-400d]\n(N=302)",
    "v2 Prosp.\nBright\n(N=65)",
]
def wci(k, n):
    z = 1.95996; p = k/n; den = 1+z*z/n; c = (p+z*z/(2*n))/den; h = z*np.sqrt((p*(1-p)+z*z/(4*n))/n)/den
    return 100*p, 100*max(0, c-h), 100*min(1, c+h)
vals_kn = [(5, 300), (9, 295), (0, 229), (2, 302), (1, 302), (0, 65)]
cols_bar = ["#2563eb", "#dc2626", "#94a3b8", "#16a34a", "#15803d", "#059669"]
xs = np.arange(len(vals_kn))
ps, lo_e, hi_e = [], [], []
for k, n in vals_kn:
    p, lo, hi = wci(k, n)
    ps.append(p); lo_e.append(p - lo); hi_e.append(hi - p)
ax.bar(xs, ps, color=cols_bar, alpha=0.85, edgecolor="black", lw=0.7)
ax.errorbar(xs, ps, yerr=[lo_e, hi_e], fmt="none", ecolor="black", capsize=4, lw=1.2)
ax.axhline(2.5, color="#b45309", ls="--", lw=1.3, label="Pre-reg FPR ceiling (2.5%)")
ax.axhline(5.0, color="#dc2626", ls=":", lw=1.3, label="Pre-reg upper-95% CI ceiling (5.0%)")
for x, (k, n), p, he in zip(xs, vals_kn, ps, hi_e):
    ax.text(x, p + he + 0.25, f"{k}/{n}\n({p:.2f}%)", ha="center", va="bottom", fontsize=7.8, fontweight="bold")
ax.set_xticks(xs); ax.set_xticklabels(labels_fpr, fontsize=7.6)
ax.set_ylabel("Empirical False Positive Rate [%]")
ax.set_ylim(0, 8.2)
ax.set_title("(a) Gate P2-D FPR: Matched Nulls, v1 Fail & Prospective v2 PASS")
ax.legend(loc="upper right", frameon=True)
ax.grid(axis="y", alpha=0.25)

# Panel B: Forensic IPD Harmonic Amplitude Separation on v1 (9/9 >= 0.175) vs Prospective v2!
ax = axs[0, 1]
nt1 = df_ipd[~df_ipd["det"]]; tr1 = df_ipd[df_ipd["det"]]
s2 = df_v2[df_v2["regime"].isin(["clean_single_ipd", "bright_single_ipd"])]
ax.scatter(nt1["ipd_gof_harmonic_amplitude"], nt1["dbic_ecc"], s=14, alpha=0.35, color="#64748b", label=f"v1 Non-det (N={len(nt1)})")
ax.scatter(tr1["ipd_gof_harmonic_amplitude"], tr1["dbic_ecc"], s=52, marker="X", color="#dc2626", edgecolor="black", lw=0.6, zorder=5, label="v1 Triggered (9/9 ipd_ha ≥ 0.175)")
ax.scatter(s2["ipd_ha"], s2["dbic_ecc"], s=16, alpha=0.45, color="#16a34a", label=f"v2 Prospective IPD-clean (N={len(s2)}, 2/302)")
ax.axhline(10.0, color="black", ls="--", lw=1.1, label="Locked thr = +10.0")
ax.axvline(0.15, color="#15803d", ls="-.", lw=1.3, label="v2 Envelope: ipd_ha < 0.15")
ax.set_xlim(-0.02, 1.55); ax.set_ylim(-35, 160)
ax.set_xlabel("Gaia DR4 ipd_gof_harmonic_amplitude")
ax.set_ylabel("Production ΔBIC_ecc (k_sys = 1.33)")
ax.set_title("(b) Discovery & Prospective Closure of the RUWE<1.2 IPD Loophole")
ax.legend(loc="upper right", fontsize=7.6)
ax.grid(alpha=0.25)

# Panel C: 43/43 = 100% Blind Known NSS Orbit Period Recovery (v1 21/21 + v2 22/22!)
ax = axs[1, 0]
ko1 = df_v1[(df_v1["kind"] == "real_star_obs") & (df_v1["regime"] == "known_nss_orbit")]
ko2 = df_v2[df_v2["regime"] == "known_nss_orbit"]
ax.plot([8, 420], [8, 420], "k--", lw=1.0, alpha=0.6, label="1:1 Exact Period")
ax.fill_between([8, 420], [8*0.95, 420*0.95], [8*1.05, 420*1.05], color="#bbf7d0", alpha=0.4, label="±5% Band")
ax.scatter(ko1["P_true"], ko1["P_ecc_best"], s=48, color="#2563eb", edgecolor="black", lw=0.6, label="v1 Known NSS (21/21 det, 100% <5%)")
ax.scatter(ko2["P_true"], ko2["P_ecc_best"], s=48, marker="^", color="#16a34a", edgecolor="black", lw=0.6, label="v2 Known NSS (22/22 det, 95.5% <5%)")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(9, 420); ax.set_ylim(9, 420)
ax.set_xlabel("Published Gaia DR4 NSS Orbital Period P_true [days]")
ax.set_ylabel("Blind Recovered Period P_ecc_best [days]")
ax.set_title("(c) Blind Real-Star Positive Validation: 43/43 (100%) NSS Orbits")
ax.legend(loc="upper left", fontsize=7.8)
ax.grid(True, which="both", alpha=0.22)

# Panel D: Empirical-Residual Kepler Injections (Clean + Bright + Real vMa 2!)
ax = axs[1, 1]
snr_bins = [(1.2, 1.8), (1.8, 2.5), (2.5, 3.5), (3.5, 5.0), (5.0, 7.6)]
sc_x = [0.5*(a+b) for a, b in snr_bins]
for kname, lbl, col, mk in [
    ("emp_inj_clean_10_400", "Clean 10-400d (98.7% @ ≥2.5)", "#2563eb", "o"),
    ("emp_inj_bright_10_400", "Bright 10-400d (100% @ ≥2.5)", "#ea580c", "s"),
]:
    sub = df_v1[df_v1["kind"] == kname]
    ys = [100*sub[sub["snr_eff"].between(a, b)]["det"].mean() for a, b in snr_bins]
    ax.plot(sc_x, ys, f"-{mk}", color=col, lw=2.0, ms=6, label=lbl)
# Overlay real van Maanen 2 empirical-residual points!
vm = j2["real_vma2_empirical_residual_power"]
a0s = [0.05, 0.10, 0.15, 0.20]
vm_med_sig = float(df_v1[df_v1["regime"] == "vMa2"]["med_sig_eff_mas"].iloc[0])
vm_snrs = [a / vm_med_sig for a in a0s]
ax.plot(vm_snrs, [100*vm["circ"][f"a0_{a:.2f}mas"]["power"] for a in a0s], "--^", color="#7c3aed", lw=1.6, label="Real vMa 2 Emp.Res (e=0)")
ax.plot(vm_snrs, [100*vm["ecc0685"][f"a0_{a:.2f}mas"]["power"] for a in a0s], ":v", color="#be185d", lw=1.6, label="Real vMa 2 Emp.Res (e=0.685)")
ax.axvline(2.5, color="black", ls="--", lw=1.0, alpha=0.6)
ax.axhline(80.0, color="#16a34a", ls=":", lw=1.2, label="80% Power Gate")
ax.set_xlabel("Effective Signal-to-Noise SNR_eff = α₀ / median(1.33 · σ_tr)")
ax.set_ylabel("Blind Detection Power [%]")
ax.set_ylim(-3, 106); ax.set_xlim(0.7, 7.2)
ax.set_title("(d) Empirical-Residual Kepler Injections (Zero Synthetic Gaussian Noise)")
ax.legend(loc="lower right", fontsize=7.6)
ax.grid(alpha=0.25)

fig.suptitle("Phase-4 Gate P2-D & Prospective v2 Confirmatory Qualification (k_sys = 1.33, ΔBIC_ecc > 10.0)", fontsize=12.5, fontweight="bold", y=0.995)
fig.tight_layout(rect=[0, 0, 1, 0.975])
p1 = os.path.join(dl.FIG_DIR, "fig_p4_1_gate_p2d_v1_and_v2_qualified.png")
fig.savefig(p1, dpi=180); shutil.copy2(p1, os.path.join(ART_DIR, os.path.basename(p1)))
plt.close(fig)

# ==========================================================================================
# FIG P4-2: GATE P1-C (MILLIQUAS QSOs, 3.2-SIGMA FAINT-BRIDGE CHROMATIC DISCOVERY & VLBI/H0)
# ==========================================================================================
j1 = json.load(open(os.path.join(dl.RES_DIR, "p4_gate_p1c_bright_zp_qualified.json")))
q_mq = pd.read_parquet(os.path.join(dl.DATA_DIR, "p4_gate_p1c_milliquas_spec_qso_dr4.parquet"))
wb_br = pd.read_parquet(os.path.join(dl.DATA_DIR, "p3_gate1_faint_bridge_dr4.parquet"))

fig, axs = plt.subplots(1, 3, figsize=(15.0, 4.8))

# Panel A: Milliquas Spectroscopic QSOs z_QSO(G)
ax = axs[0]
gbins = [(15.0, 17.5), (17.5, 18.4), (18.4, 19.0), (19.0, 19.5), (19.5, 20.5)]
gx, gy, ge = [], [], []
for lo, hi in gbins:
    sub = q_mq[q_mq["phot_g_mean_mag"].between(lo, hi)]
    x = sub["plx_corr_uas"].to_numpy(); e = sub["e_uas"].to_numpy()
    med = np.median(x); mad = 1.4826*np.median(np.abs(x-med))
    keep = np.abs(x-med) < 3.5*mad; x, e = x[keep], e[keep]
    w = 1/e**2; wm = np.sum(w*x)/np.sum(w); c2 = np.sum(w*(x-wm)**2)/max(len(x)-1,1)
    gx.append(sub["phot_g_mean_mag"].median()); gy.append(wm); ge.append(np.sqrt(1/np.sum(w)*max(1,c2)))
ax.errorbar(gx, gy, yerr=ge, fmt="o", color="#2563eb", capsize=4, lw=1.6, ms=6, label="Milliquas Spec QSOs (N=1,396)")
gg = np.linspace(15.5, 20.3, 50)
zq0, zq_se = j1["p1_c1_milliquas_spec_qso"]["z_qso_fit_at_G18p43"]
sl, sl_se = j1["p1_c1_milliquas_spec_qso"]["slope_G_uas_per_mag"]
ax.plot(gg, zq0 + sl*(gg - 18.43), "-", color="#1d4ed8", lw=1.8, label=f"z(18.43) = {zq0:+.2f}±{zq_se:.2f} μas\n(χ²/dof = 0.97)")
ax.axhline(0, color="gray", ls=":", lw=1.0)
ax.axvline(18.43, color="#b45309", ls="--", lw=1.0, alpha=0.7, label="Bridge Node G=18.43")
ax.set_xlabel("Gaia DR4 G Magnitude")
ax.set_ylabel("QSO Residual Parallax π_corr [μas]")
ax.set_title("(a) 100% Pure Spectroscopic Milliquas QSOs")
ax.legend(loc="lower left", fontsize=7.8); ax.grid(alpha=0.25)

# Panel B: THE DISCOVERY — 3.2-Sigma Faint-Bridge Chromatic Slope in Gaia DR4!
ax = axs[1]
cbins = [(0.0, 1.5), (1.5, 2.2), (2.2, 2.7), (2.7, 3.2), (3.2, 5.0)]
wb_br["dplx_raw_uas"] = (wb_br["parallax_1"] - wb_br["parallax_2"]) * 1000.0
cx, cy_c, ce_c, cy_r = [], [], [], []
for lo, hi in cbins:
    sub = wb_br[wb_br["bp_rp_2"].between(lo, hi) & wb_br["dplx_corr_uas"].notna()]
    x = sub["dplx_corr_uas"].to_numpy(); e = sub["edplx_uas"].to_numpy(); xr = sub["dplx_raw_uas"].to_numpy()
    med = np.median(x); mad = 1.4826*np.median(np.abs(x-med))
    keep = np.abs(x-med) < 3.5*mad; x, e, xr = x[keep], e[keep], xr[keep]
    w = 1/e**2; wm = np.sum(w*x)/np.sum(w); wr = np.sum(w*xr)/np.sum(w); c2 = np.sum(w*(x-wm)**2)/max(len(x)-1,1)
    cx.append(sub["bp_rp_2"].median()); cy_c.append(wm); ce_c.append(np.sqrt(1/np.sum(w)*max(1,c2))); cy_r.append(wr)
ax.errorbar(cx, cy_c, yerr=ce_c, fmt="o-", color="#dc2626", capsize=4, lw=1.8, ms=6, label="DR4 Bias-Corrected Δπ_corr")
ax.plot(cx, cy_r, "s--", color="#64748b", lw=1.3, ms=5, alpha=0.8, label="Raw Uncorrected Δπ_raw")
cc = np.linspace(0.2, 3.6, 50)
a_br, se_br = j1["p1_c2_bridge_and_plane"]["bridge_wls_at_qso_node"]
csl, csl_se = j1["p1_c2_bridge_and_plane"]["bridge_col_slope_uas_per_mag"]
qcol = j1["p1_c1_milliquas_spec_qso"]["med_bprp"]
ax.plot(cc, a_br + csl*(cc - qcol), ":", color="#991b1b", lw=1.6, label=f"WLS Slope: {csl:+.1f}±{csl_se:.1f} μas/mag (3.2σ!)")
ax.axvline(qcol, color="#2563eb", ls="-.", lw=1.2, label=f"Milliquas QSO med BP-RP={qcol:.2f}")
ax.axhline(0, color="gray", ls=":", lw=0.9)
ax.set_xlabel("Faint Secondary Colour (BP - RP)₂ [mag]")
ax.set_ylabel("Δπ = π_mid(13.5) − π_faint(18.4) [μas]")
ax.set_title("(b) Discovery: 3.2σ DR4 Faint-Bridge Chromatic Slope")
ax.legend(loc="upper left", fontsize=7.4); ax.grid(alpha=0.25)

# Panel C: External ZP Chain vs VLBI/HST Truth & Implied SH0ES H0!
ax = axs[2]
h0_A = j1["p1_c4_external_shoes_h0"]["core65_chain_A_transferred"]
h0_B = j1["p1_c4_external_shoes_h0"]["core65_chain_B_direct"]
h0_V = j1["p1_c4_external_shoes_h0"]["core65_direct_vlbi_anchor"]
names_h = ["Planck\nΛCDM", "SH0ES\n(R22)", "Chain B\nDirect+5col", "Direct VLBI\nG<13 (N=46)", "Chain A\nCol-Extrap"]
vals_h = [67.4, 73.04, h0_B["H0_mw"], h0_V["H0_mw"], h0_A["H0_mw"]]
errs_h = [0.5, 1.04, h0_B["H0_full_se"], h0_V["H0_full_se"], h0_A["H0_full_se"]]
cols_h = ["#475569", "#0f766e", "#2563eb", "#7c3aed", "#dc2626"]
y_pos = np.arange(len(names_h))
ax.errorbar(vals_h, y_pos, xerr=errs_h, fmt="o", capsize=4, lw=1.8, ms=6, ecolor="black", color="#1e293b")
for yp, vh, eh, ch in zip(y_pos, vals_h, errs_h, cols_h):
    ax.scatter([vh], [yp], s=65, color=ch, zorder=5, edgecolor="black", lw=0.6)
    ax.text(vh, yp + 0.18, f"{vh:.2f}±{eh:.2f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold")
ax.axvspan(67.4-0.5, 67.4+0.5, color="#cbd5e1", alpha=0.45)
ax.axvspan(73.04-1.04, 73.04+1.04, color="#ccfbf1", alpha=0.45)
ax.set_yticks(y_pos); ax.set_yticklabels(names_h, fontsize=8.0)
ax.set_xlabel("Hubble Constant H₀ [km s⁻¹ Mpc⁻¹]")
ax.set_xlim(63.5, 86.0); ax.set_ylim(-0.5, 4.7)
ax.set_title("(c) Chromatic Ambiguity in External SH0ES H₀")
ax.grid(axis="x", alpha=0.25)

fig.suptitle("Phase-4 Gate P1-C: Milliquas QSOs, 3.2σ DR4 Faint-Bridge Chromaticity & VLBI Cross-Check", fontsize=12.2, fontweight="bold", y=0.995)
fig.tight_layout(rect=[0, 0, 1, 0.96])
p2 = os.path.join(dl.FIG_DIR, "fig_p4_2_gate_p1c_milliquas_chromatic_vlbi.png")
fig.savefig(p2, dpi=180); shutil.copy2(p2, os.path.join(ART_DIR, os.path.basename(p2)))
plt.close(fig)

# ==========================================================================================
# FIG P4-3: PROGRAM 3 LIKE-FOR-LIKE RAW CONTROLS & PROGRAM 4 SYMMETRIC G<21 ISOLATION
# ==========================================================================================
j34 = json.load(open(os.path.join(dl.RES_DIR, "p4_closures_p3_likeforlike_and_p4_symmetric.json")))
df_mira = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog3_mira_raw_epoch_chromatic_vs_convection.parquet"))
df_mira = df_mira[df_mira["group"] == "MIRA"]
df_ctrl = pd.read_parquet(os.path.join(dl.DATA_DIR, "p4_closure_p3_mira_likeforlike_controls.parquet"))
df_p4 = pd.read_parquet(os.path.join(dl.DATA_DIR, "p4_closure_p4_symmetric_g21_isolation.parquet"))

fig, axs = plt.subplots(1, 3, figsize=(15.0, 4.7))

# Panel A: Exact Like-for-Like Raw-Epoch 1D-AL RMS vs G (Miras vs UNFILTERED Bright Controls!)
ax = axs[0]
c_red = df_ctrl[df_ctrl["bp_rp"] >= 1.2]; c_blu = df_ctrl[df_ctrl["bp_rp"] < 1.2]
ax.scatter(c_blu["g_mag"], np.maximum(c_blu["sig_al_raw_mas"], 0.002), s=28, alpha=0.65, color="#3b82f6", label=f"Unfilt Bright Blue Ctrl (N={len(c_blu)})")
ax.scatter(c_red["g_mag"], np.maximum(c_red["sig_al_raw_mas"], 0.002), s=32, alpha=0.75, color="#f59e0b", edgecolor="black", lw=0.4, label=f"Unfilt Bright RED Ctrl (N={len(c_red)})")
ax.scatter(df_mira["g_cat"], df_mira["sig_al_achrom"], s=58, marker="D", color="#dc2626", edgecolor="black", lw=0.6, zorder=5, label=f"18 Miras Post-M1 (med=0.605 mas)")
ax.set_yscale("log")
ax.set_ylim(0.0015, 3.5); ax.set_xlim(5.2, 9.2)
ax.set_xlabel("Mean Gaia DR4 G Magnitude")
ax.set_ylabel("Exact Raw-Epoch 1D-AL Excess RMS [mas]")
ax.set_title("(a) P3 Raw Epochs: 42.8× Excess (No RUWE Cut)", fontsize=9.6)
ax.legend(loc="lower right", fontsize=7.6); ax.grid(True, which="both", alpha=0.22)

# Panel B: Mira Residual RMS across Instantaneous G(t) Gate-Boundary Regimes!
ax = axs[1]
gb = j34["closure_P3B_mira_gate_boundary_diagnostic"]["gate_bins"]
gkeys = ["<7.5_bright_gated", "7.5_8.8_gate45", "8.8_10.0_gate78", "10.0_11.5_gate10"]
glbls = ["G(t)<7.5\n(N=1338)", "7.5–8.8\n(N=198)", "8.8–10.0\n(N=43)", "10.0–11.5\n(N=3)"]
r0s = [gb[k]["rms_r0_mas"] for k in gkeys]
r1s = [gb[k]["rms_r1_mas"] for k in gkeys]
m1s = [gb[k]["med_abs_r1_mas"] for k in gkeys]
s_tr = [gb[k]["med_sig_tr_mas"] for k in gkeys]
xg = np.arange(len(gkeys))
ax.bar(xg - 0.18, r0s, width=0.34, color="#fca5a5", edgecolor="black", lw=0.6, label="Raw M0 RMS")
ax.bar(xg + 0.18, r1s, width=0.34, color="#dc2626", edgecolor="black", lw=0.6, label="Post-M1 Achrom RMS")
ax.plot(xg, m1s, "ko-", lw=1.6, ms=5, label="Median |r₁|")
ax.plot(xg, s_tr, "s--", color="#2563eb", lw=1.4, ms=5, label="Transit Error σ_tr")
ax.set_xticks(xg); ax.set_xticklabels(glbls, fontsize=8.0)
ax.set_ylabel("Along-Scan Residual Amplitude [mas]")
ax.set_ylim(0, 1.32)
ax.set_title("(b) P3 Residuals vs G(t) Gates (ρ=-0.09, p=0.10)", fontsize=9.6)
ax.legend(loc="upper left", fontsize=7.5); ax.grid(axis="y", alpha=0.25)

# Panel C: Program 4 Symmetric Uncapped 30 kAU Dual-Centered G<21 Isolation!
ax = axs[2]
p4 = j34["closure_P4_symmetric_uncapped_g21"]
r_cats = ["183 vs 183\nBefore G<21", "SYMMETRIC Clean\n(162 vs 168)", "Wide Clean vs\nFull Ctrl (963)"]
r_vals = [p4["ratio_183_vs_183_before"]["ratio"], p4["ratio_symmetric_clean_both_sides"]["ratio"], p4["ratio_wide_clean_vs_full_ctrl"]["ratio"]]
r_errs = [p4["ratio_183_vs_183_before"]["se"], p4["ratio_symmetric_clean_both_sides"]["se"], p4["ratio_wide_clean_vs_full_ctrl"]["se"]]
xr = np.arange(len(r_cats))
ax.bar(xr, r_vals, yerr=r_errs, capsize=5, color=["#94a3b8", "#2563eb", "#0f766e"], alpha=0.85, edgecolor="black", lw=0.7)
ax.axhline(1.00, color="black", ls="--", lw=1.2, label="Newton Pure Binary (1.00)")
ax.axhline(1.19, color="#dc2626", ls=":", lw=1.3, label="QUMOND + EFE (~1.19)")
for xi, rv, re in zip(xr, r_vals, r_errs):
    ax.text(xi, rv + re + 0.025, f"{rv:.3f}±{re:.3f}", ha="center", va="bottom", fontsize=8.2, fontweight="bold")
ax.set_xticks(xr); ax.set_xticklabels(r_cats, fontsize=8.2)
ax.set_ylabel("Wide (5–30 kAU) / Control Median ṽ Ratio")
ax.set_ylim(0.80, 1.48)
ax.set_title("(c) P4 Symmetric Uncapped G<21 Isolation", fontsize=9.6)
ax.legend(loc="lower right", fontsize=7.6); ax.grid(axis="y", alpha=0.25)

fig.suptitle("Phase-4 Audit Closures: Program 3 Like-for-Like Raw-Epoch Controls & Program 4 Symmetric G<21 Isolation", fontsize=12.0, fontweight="bold", y=0.995)
fig.tight_layout(rect=[0, 0, 1, 0.955])
p3 = os.path.join(dl.FIG_DIR, "fig_p4_3_p3_likeforlike_and_p4_symmetric.png")
fig.savefig(p3, dpi=180); shutil.copy2(p3, os.path.join(ART_DIR, os.path.basename(p3)))
plt.close(fig)
print("Generated & copied ALL 3 Phase-4 figures successfully!", flush=True)
