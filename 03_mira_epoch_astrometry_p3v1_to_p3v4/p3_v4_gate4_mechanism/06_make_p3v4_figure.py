"""
06_make_p3v4_figure.py
Generates clean, publication-grade 4-panel figure for locked Study P3-v4
(N = 179 fresh unseen Gaia DR4 Golden-Sample stars, strictly classical).
Saves to both p3v4 dir and artifact dir fig6_p3v4_gate4_mechanism_audit.png.
"""
import json, os, shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FixedFormatter

P3V4 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_mira_p3v4_20261208"
ART_DIR = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3"

res = json.load(open(os.path.join(P3V4, "05_locked_p3v4_results.json"), "r", encoding="utf-8"))
df = pd.read_parquet(os.path.join(P3V4, "05_per_star_p3v4.parquet"))

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.2,
    "axes.titlesize": 10.3,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.2,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

fig, axes = plt.subplots(2, 2, figsize=(15.4, 10.8), dpi=220)
fig.subplots_adjust(left=0.055, right=0.98, top=0.875, bottom=0.07, wspace=0.46, hspace=0.35)

fig.suptitle(
    "Study P3-v4 (Locked, Strictly Classical, N = 179 Fresh Unseen Gaia DR4 Stars): Gate-4 Ultra-Red Control & Mechanism Test",
    fontsize=12.0, fontweight="bold", y=0.968, color="#111827"
)
fig.text(
    0.5, 0.928,
    "UNANIMOUS R2 AUDITED VERDICT: INCONCLUSIVE_OR_CONFOUNDED (T1 failed 5 CV sub-conditions; T4b & T5 failed) | Uniform Gate-4×Red PSF Floor Disfavored; Mechanism Unresolved",
    ha="center", va="center", fontsize=8.4, color="#92400e", fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.30", facecolor="#fffbeb", edgecolor="#f59e0b", lw=1.0)
)

PAL = {
    "G4_QUIET_RED_SMALL":  "#0284c7",
    "G4_QUIET_RED_LARGE":  "#0d9488",
    "G4_FRESH_SMALL_MIRA": "#64748b",
    "G4_FRESH_LARGE_MIRA": "#dc2626",
}

# =====================================================================
# PANEL A: 2D Sky-Frame Excess sigma_2D across the 4 Fresh Arms + Post-Hoc θ_R>=2.0 Split
# =====================================================================
ax = axes[0, 0]
order = ["G4_QUIET_RED_SMALL", "G4_QUIET_RED_LARGE", "G4_FRESH_SMALL_MIRA", "G4_FRESH_LARGE_MIRA"]
lbls = ["Quiet Red Small\n(G4, N=50\nθ=1.16)", "Quiet Red Large\n(G4, N=50\nθ=2.37)", "Small Mira\n(N=30\nθ=0.53)", "Large Mira\n(G4, N=49\nθ=1.93)"]
rng = np.random.default_rng(7)

for i, arm in enumerate(order):
    sub = df[df["arm"] == arm]
    vals = sub["sigma_2d_sky"].to_numpy(float)
    st = res["arm_stats"][arm]
    col = PAL[arm]
    xj = i + rng.uniform(-0.18, 0.18, size=len(vals))
    sig_mk = sub["p_boot"].to_numpy(float) <= 0.05 + 1e-9
    ax.scatter(xj[~sig_mk], np.clip(vals[~sig_mk], 0, 1.85), s=17, color=col, alpha=0.35, edgecolors="none", zorder=2)
    ax.scatter(xj[sig_mk], np.clip(vals[sig_mk], 0, 1.85), s=28, color=col, alpha=0.92, edgecolors="#111827", linewidths=0.55, zorder=3)
    q25, med, q75 = np.percentile(vals, [25, 50, 75])
    ax.plot([i, i], [q25, q75], color="#111827", lw=2.3, zorder=4)
    ax.scatter([i], [med], s=60, marker="D", color="white", edgecolor="#111827", linewidths=1.5, zorder=5)
    ez = st["empirical_bootstrap"]["emp_Z"]
    ax.text(i, 2.08, f"Z={ez:+.1f}\nmed={med:.2f}\np≤.05: {st['n_boot_p_le_0p05']}/{st['N']}",
            ha="center", va="top", fontsize=7.3,
            color="#991b1b" if i == 3 else "#111827", fontweight="bold" if i == 3 else "normal",
            bbox=dict(boxstyle="round,pad=0.17", facecolor="#f8fafc", edgecolor="#cbd5e1", lw=0.6))

# Post-unblinding diagnostic split of Large Mira (<2.0 vs >=2.0 mas) cleanly separated by dashed line
ml = df[df["arm"] == "G4_FRESH_LARGE_MIRA"]
for x_p, sub_p, col_p, tag in [
    (4.15, ml[ml["theta_R_midir"] < 2.0],  "#f97316", "Z=+1.8\nmed=0.16\nCV=-0.99"),
    (5.10, ml[ml["theta_R_midir"] >= 2.0], "#991b1b", "Z=+7.2\nmed=0.60\nCV=+1.75"),
]:
    vals = sub_p["sigma_2d_sky"].to_numpy(float)
    xj = x_p + rng.uniform(-0.14, 0.14, size=len(vals))
    sig_mk = sub_p["p_boot"].to_numpy(float) <= 0.05 + 1e-9
    ax.scatter(xj[~sig_mk], np.clip(vals[~sig_mk], 0, 1.85), s=15, color=col_p, alpha=0.35, edgecolors="none", zorder=2)
    ax.scatter(xj[sig_mk], np.clip(vals[sig_mk], 0, 1.85), s=27, color=col_p, alpha=0.92, edgecolors="#111827", linewidths=0.55, zorder=3)
    q25, med, q75 = np.percentile(vals, [25, 50, 75])
    ax.plot([x_p, x_p], [q25, q75], color="#111827", lw=2.3, zorder=4)
    ax.scatter([x_p], [med], s=58, marker="s", color="white", edgecolor="#111827", linewidths=1.5, zorder=5)
    ax.text(x_p, 2.08, tag, ha="center", va="top", fontsize=7.2, color=col_p, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.17", facecolor="#f8fafc", edgecolor="#cbd5e1", lw=0.6))

ax.axvline(3.58, color="#94a3b8", ls="--", lw=1.0)
ax.set_xticks([0, 1, 2, 3, 4.15, 5.10])
ax.set_xticklabels(lbls + ["Post-hoc:\nMira θ<2\n(N=25)", "Post-hoc:\nMira θ≥2\n(N=24)"], fontsize=7.7)
ax.set_xlim(-0.55, 5.65)
ax.set_ylim(-0.07, 2.16)
ax.set_ylabel(r"2D Sky-Frame Excess $\sigma_{\mathrm{2D}}$ (mas)")
ax.set_title("A. Gate-4 Quiet Giants vs Fresh Miras (Locked + θ_R=2 mas Split)")
ax.grid(axis="y", ls=":", alpha=0.45)
ax.text(0.02, 0.65, "◇/□ = median & IQR\nDark edge = boot p ≤ 0.05\n(Values > 1.85 clipped)",
        transform=ax.transAxes, ha="left", va="center", fontsize=7.4, color="#334155",
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#f8fafc", edgecolor="#cbd5e1", lw=0.65))

# =====================================================================
# PANEL B: Lock-Literal Matched Gate-4 Comparisons (Miras vs Quiet Giants)
# =====================================================================
ax = axes[0, 1]
t34 = res["t3_t4_tests"]
comp_bars = [
    ("Overlap G[7,8.7], BP≥4.8, G4:\nLarge Mira (N=22) vs Quiet Small (N=49)",
     t34["mw_large_mira_gt_quiet_small_overlap_G7_8p7_BP4p8_G4"]["med_a"],
     t34["mw_large_mira_gt_quiet_small_overlap_G7_8p7_BP4p8_G4"]["med_b"],
     f"4.5×  (MW p = 1.4e-4)"),
    ("Matched θ≥1.7, BP≥4.8, G[6,8.7], G4:\nLarge Mira (N=20) vs Quiet Large (N=29)",
     t34["mw_large_mira_gt_quiet_large_matched_G6_8p7_th1p7_BP4p8_G4_sig2d"]["med_a"],
     t34["mw_large_mira_gt_quiet_large_matched_G6_8p7_th1p7_BP4p8_G4_sig2d"]["med_b"],
     f"4.2×  (MW p = 0.0082)"),
    ("Dust-Matched r25/12∈[0.41,0.59]:\nLarge Mira (N=12) vs Quiet Large (N=18)",
     t34["mw_large_mira_gt_quiet_large_dust_overlap"]["med_a"],
     t34["mw_large_mira_gt_quiet_large_dust_overlap"]["med_b"],
     f"3.5×  (MW p = 0.0194)"),
    ("AKARI-Only (S09 > 0) Matched:\nLarge Mira (N=18) vs Quiet Large (N=27)",
     t34["mw_large_mira_gt_quiet_large_akari_only"]["med_a"],
     t34["mw_large_mira_gt_quiet_large_akari_only"]["med_b"],
     f"3.4×  (MW p = 0.0311)"),
    ("Overlap G[7,8.7], BP≥4.8, G4:\nQuiet Large (N=14) vs Quiet Small (N=49)",
     t34["mw_quiet_large_gt_small_overlap_G7_8p7_BP4p8_G4"]["med_a"],
     t34["mw_quiet_large_gt_small_overlap_G7_8p7_BP4p8_G4"]["med_b"],
     f"1.5×  (MW p = 0.183 NS)"),
]
yb = np.arange(len(comp_bars))
h = 0.34
for idx, (lbl, va, vb, ptxt) in enumerate(comp_bars):
    c_a = "#dc2626" if idx < 4 else "#0d9488"
    c_b = "#0284c7" if idx in (0, 4) else "#0d9488"
    ax.barh(idx - h/2, va, height=h, color=c_a, alpha=0.88, edgecolor="#111827", lw=0.65, zorder=3)
    ax.barh(idx + h/2, vb, height=h, color=c_b, alpha=0.80, edgecolor="#111827", lw=0.65, zorder=3)
    ax.text(va + 0.012, idx - h/2, f"{va:.3f}", va="center", ha="left", fontsize=7.6, fontweight="bold", color="#111827")
    ax.text(vb + 0.012, idx + h/2, f"{vb:.3f}", va="center", ha="left", fontsize=7.6, color="#334155")
    ax.text(max(va, vb) + 0.115, idx, ptxt, va="center", ha="left", fontsize=7.8,
            color="#991b1b" if idx < 4 else "#475569", fontweight="bold" if idx < 2 else "normal")

ax.set_yticks(yb)
ax.set_yticklabels([r[0] for r in comp_bars], fontsize=7.8)
ax.set_ylim(5.15, -0.58)
ax.set_xlim(0.0, 0.96)
ax.set_xlabel(r"Group Median 2D Sky-Frame Excess $\sigma_{\mathrm{2D}}$ (mas)")
ax.set_title("B. Matched Hardware Gate-4 Comparisons (Mira vs Quiet Ultra-Red)")
ax.grid(axis="x", ls=":", alpha=0.45)
ax.text(0.50, 0.025,
        "Common-support Gate-4 (N=119): SVD partial ρ(is_mira | θ,G,BP,n) = +0.221 (p = 0.018)\n"
        "Within Large Mira (N=49): amplitude confound ρ(col_span | θ,G,n) = −0.002 (p = 0.988)",
        transform=ax.transAxes, ha="center", va="bottom", fontsize=7.4, color="#1e293b",
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#f8fafc", edgecolor="#cbd5e1", lw=0.7))

# =====================================================================
# PANEL C: Log-Log Radius Proxy Scaling — Quiet Gate-4 Giants (N=100) vs Fresh Miras (N=79)
# =====================================================================
ax = axes[1, 0]
floor_y = 0.015
x_line = np.logspace(np.log10(0.22), np.log10(18.0), 120)
ax.fill_between(x_line, 0.04 * x_line, 0.11 * x_line, color="#ccfbf1", alpha=0.55, zorder=0)
ax.plot(x_line, 0.05 * x_line, color="#0f766e", ls=":", lw=1.2, zorder=1)
ax.plot(x_line, 0.19 * x_line, color="#dc2626", ls="--", lw=1.3, zorder=1)

for arm, mk in [("G4_QUIET_RED_SMALL", "o"), ("G4_QUIET_RED_LARGE", "s"), ("G4_FRESH_SMALL_MIRA", "^"), ("G4_FRESH_LARGE_MIRA", "D")]:
    sub = df[df["arm"] == arm]
    th = sub["theta_R_midir"].to_numpy(float)
    s2 = sub["sigma_2d_sky"].to_numpy(float)
    on_fl = s2 <= floor_y
    ax.scatter(th[~on_fl], s2[~on_fl], s=30, marker=mk, color=PAL[arm], alpha=0.82, edgecolor="#111827", lw=0.45, zorder=3)
    if np.any(on_fl):
        ax.scatter(th[on_fl], np.full(int(on_fl.sum()), floor_y), s=22, marker="v", color=PAL[arm], alpha=0.50, edgecolor="none", zorder=3)

ax.axvline(2.0, color="#991b1b", ls=":", lw=1.0, alpha=0.75)
ax.axhline(floor_y, color="#94a3b8", ls=":", lw=0.8)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(0.22, 18.5); ax.set_ylim(0.010, 7.5)
ax.xaxis.set_major_locator(FixedLocator([0.3, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 16.0]))
ax.xaxis.set_major_formatter(FixedFormatter(["0.3", "0.5", "1", "2", "3", "5", "10", "16"]))
ax.set_xlabel(r"Mid-IR Flux-Derived Radius Proxy $\theta_{R,\mathrm{midIR}}$ (AKARI 9μm / IRAS 12μm, mas)")
ax.set_ylabel(r"2D Sky-Frame Excess $\sigma_{\mathrm{2D}}$ (mas)")
ax.set_title("C. Radius-Proxy Scaling: Fresh Miras (N=79) vs Quiet Gate-4 Giants (N=100)")
ax.grid(True, which="major", ls=":", alpha=0.45)

leg_c = [
    Line2D([0], [0], marker="D", color="w", markerfacecolor="#dc2626", markeredgecolor="#111827", ms=6, label="Fresh Large Mira (N=49, γ=+1.39, p=2.3e-6)"),
    Line2D([0], [0], marker="^", color="w", markerfacecolor="#64748b", markeredgecolor="#111827", ms=6, label="Fresh Small Mira (N=30, null)"),
    Line2D([0], [0], marker="s", color="w", markerfacecolor="#0d9488", markeredgecolor="#111827", ms=6, label="Quiet Red Large G4 (N=50, γ=+0.40 NS)"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor="#0284c7", markeredgecolor="#111827", ms=6, label="Quiet Red Small G4 (N=50, null)"),
    Line2D([0], [0], color="#dc2626", ls="--", lw=1.3, label="19% θ_R (Mira θ≥2 mas regime)"),
    Line2D([0], [0], color="#0f766e", ls=":", lw=1.3, label="5% θ_R (4–11% bare-photosphere band)"),
]
ax.legend(handles=leg_c, loc="upper left", fontsize=7.2, frameon=True, facecolor="white", edgecolor="#cbd5e1")
ax.text(0.98, 0.08,
        "Adaptive 201-pt working hier. profile (τ hit 0.005 floor):\n"
        "• Mira-79: γ = +1.39 [+0.62, +1.78] (p = 2.3e-6)\n"
        "• Large-Mira-49 only: γ = +1.39 (p = 3.6e-6)\n"
        "• Quiet-100: γ = +0.40 [−0.06, +1.10] (p = 0.087)",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=7.3, color="#111827",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#f8fafc", edgecolor="#cbd5e1", lw=0.7))

# =====================================================================
# PANEL D: Whole-Visit 5-Fold CV & Sensitivity Slices (Why Locked T1 Failed Full-Arm CV!)
# =====================================================================
ax = axes[1, 1]
t1s = res["t1_details"]["slices"]
cv_rows = [
    ("Quiet Red Small (G4, N=50)",            res["arm_stats"]["G4_QUIET_RED_SMALL"]["cv_hl"],  res["arm_stats"]["G4_QUIET_RED_SMALL"]["cv_hl_ci95"],  "#0284c7"),
    ("Quiet Red Large (G4, N=50)",            res["arm_stats"]["G4_QUIET_RED_LARGE"]["cv_hl"],  res["arm_stats"]["G4_QUIET_RED_LARGE"]["cv_hl_ci95"],  "#0d9488"),
    ("Small Mira (N=30)",                     res["arm_stats"]["G4_FRESH_SMALL_MIRA"]["cv_hl"], res["arm_stats"]["G4_FRESH_SMALL_MIRA"]["cv_hl_ci95"], "#64748b"),
    ("Large Mira ALL (N=49, θ≥1.45)",         res["arm_stats"]["G4_FRESH_LARGE_MIRA"]["cv_hl"], res["arm_stats"]["G4_FRESH_LARGE_MIRA"]["cv_hl_ci95"], "#dc2626"),
    ("Large Mira: NSS-clean (N=46)",          t1s["nss_clean"]["cv_hl"],                        t1s["nss_clean"]["cv_ci95"],                           "#b91c1c"),
    ("Large Mira: min_G≥6.0 (N=36)",          t1s["min_G_ge_6p0"]["cv_hl"],                     t1s["min_G_ge_6p0"]["cv_ci95"],                        "#b91c1c"),
    ("Post-hoc Mira θ<2.0 (N=25)",            -0.987,                                           [-1.723, -0.430],                                      "#f97316"),
    ("Post-hoc Mira θ≥2.0 (N=24)",            +1.750,                                           [+0.052, +5.270],                                      "#7f1d1d"),
]
yp = np.arange(len(cv_rows))
ax.axvline(0.0, color="#111827", ls="--", lw=1.1, zorder=1)
ax.axvspan(-2.2, 0.0, color="#f1f5f9", alpha=0.65, zorder=0)
ax.axhline(5.5, color="#94a3b8", ls=":", lw=1.0)

for idx, (lbl, hl, ci, col) in enumerate(cv_rows):
    ax.plot([ci[0], ci[1]], [idx, idx], color=col, lw=2.5, zorder=3)
    ax.scatter([hl], [idx], s=60, color=col, edgecolor="#111827", lw=0.75, zorder=4)
    tx = max(ci[1], 0.0) + 0.18
    ax.text(tx, idx, f"{hl:+.2f} [{ci[0]:+.2f}, {ci[1]:+.2f}]", va="center", ha="left", fontsize=7.6,
            color="#7f1d1d" if idx == 7 else "#111827", fontweight="bold" if idx in (3, 7) else "normal")

ax.set_yticks(yp)
ax.set_yticklabels([r[0] for r in cv_rows], fontsize=7.9)
ax.invert_yaxis()
ax.set_xlim(-2.0, 9.2)
ax.set_xlabel(r"Whole-Visit 5-Fold CV $\Delta\mathrm{LPD}$ (2D+1D vs 1D+BV; HL ± 95% CI)")
ax.set_title("D. Whole-Visit CV: Full-Arm Dilution vs θ_R ≥ 2.0 mas Threshold")
ax.grid(axis="x", ls=":", alpha=0.45)
ax.text(0.98, 0.96,
        "All 179/179 stars = 5/5 valid visit folds (0 jitter)\n"
        "T1 failed 5 CV sub-conditions (full + 4 slices)\n"
        "Post-hoc θ≥2.0 split (+1.75) is exploratory only",
        transform=ax.transAxes, ha="right", va="top", fontsize=7.4, color="#334155",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#f8fafc", edgecolor="#cbd5e1", lw=0.7))

out_local = os.path.join(P3V4, "fig_p3v4_gate4_mechanism_audit.png")
out_art = os.path.join(ART_DIR, "fig6_p3v4_gate4_mechanism_audit.png")
fig.savefig(out_local, dpi=220)
plt.close(fig)
shutil.copy2(out_local, out_art)
print(f"SAVED {out_local} and copied to {out_art}!", flush=True)
