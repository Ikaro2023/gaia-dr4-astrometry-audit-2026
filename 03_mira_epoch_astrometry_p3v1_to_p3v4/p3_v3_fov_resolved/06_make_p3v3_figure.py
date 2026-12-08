"""
06_make_p3v3_figure.py
Generate clean, publication-grade 4-panel figure for locked Study P3-v3
(200 fresh unseen Gaia DR4 Golden-Sample stars, strictly classical).
Saves to both p3_v3_fov_resolved\fig_p3v3_fov_resolved_audit.png and the
artifact directory fig5_p3v3_fov_resolved_audit.png.
"""
import json, os, shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FixedFormatter

P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
ART_DIR = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3"

res = json.load(open(os.path.join(P3V3, "05_locked_p3v3_results.json"), "r", encoding="utf-8"))
df = pd.read_parquet(os.path.join(P3V3, "05_per_star_p3v3.parquet"))

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.3,
    "axes.titlesize": 10.4,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.3,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

fig, axes = plt.subplots(2, 2, figsize=(15.0, 10.8), dpi=220)
fig.subplots_adjust(left=0.06, right=0.98, top=0.875, bottom=0.07, wspace=0.40, hspace=0.34)

fig.suptitle(
    "Study P3-v3 (Locked, Strictly Classical, N = 200 Fresh Unseen Gaia DR4 Stars): Bivariate FOV-Resolved 2D Sky-Frame Excess",
    fontsize=12.2, fontweight="bold", y=0.968, color="#111827"
)
fig.text(
    0.5, 0.928,
    "Locked Output: CONFIRMED_2D_SKY_EXCESS (Lock-literal G2(3) p=0.014 PASS) | Blind R2 Audit: SPLIT (Opus ACCEPT w/ caveats; GPT-6.1 DOWNGRADE) — Mechanism Unresolved",
    ha="center", va="center", fontsize=8.8, color="#92400e", fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.30", facecolor="#fffbeb", edgecolor="#f59e0b", lw=1.0)
)

PAL = {
    "FRESH_BRIGHT_CEPH": "#3b82f6",
    "FRESH_BRIGHT_SRV":  "#6366f1",
    "FRESH_SMALL_MIRA":  "#64748b",
    "FRESH_MED_MIRA":    "#f59e0b",
    "FRESH_LARGE_MIRA":  "#dc2626",
}

# =====================================================================
# PANEL A: 2D Sky-Frame Amplitude sigma_2D across all 5 fresh cohorts + Single-Gate & W-Op
# =====================================================================
ax = axes[0, 0]
order = ["FRESH_BRIGHT_CEPH", "FRESH_BRIGHT_SRV", "FRESH_SMALL_MIRA", "FRESH_MED_MIRA", "FRESH_LARGE_MIRA"]
short_lbl = ["Bright Ceph\n(N=45)", "Bright SRV\n(N=15)", "Small Mira\n(N=45)", "Med Mira\n(N=30)", "Large Mira\n(N=65)"]
rng = np.random.default_rng(42)

positions = np.arange(len(order))
for i, sp in enumerate(order):
    sub = df[df["subpool"] == sp]
    vals = sub["sigma_2d_sky"].to_numpy(float)
    st = res["subpool_stats"][sp]
    col = PAL[sp]
    xj = i + rng.uniform(-0.18, 0.18, size=len(vals))
    sig_mk = sub["p_boot"].to_numpy(float) <= 0.05 + 1e-9
    ax.scatter(xj[~sig_mk], np.clip(vals[~sig_mk], 0, 2.22), s=17, color=col, alpha=0.35, edgecolors="none", zorder=2)
    ax.scatter(xj[sig_mk], np.clip(vals[sig_mk], 0, 2.22), s=28, color=col, alpha=0.92, edgecolors="#111827", linewidths=0.55, zorder=3)
    q25, med, q75 = np.percentile(vals, [25, 50, 75])
    ax.plot([i, i], [q25, q75], color="#111827", lw=2.3, zorder=4)
    ax.scatter([i], [med], s=60, marker="D", color="white", edgecolor="#111827", linewidths=1.5, zorder=5)
    ez = st["empirical_bootstrap"]["emp_Z"]
    pf = f"{st['n_boot_p_le_0p05']}/{st['N']}"
    ax.text(i, 2.53, f"Z={ez:+.1f}\np≤.05: {pf}", ha="center", va="top", fontsize=7.5,
            color="#111827" if i < 4 else "#991b1b", fontweight="bold" if i >= 3 else "normal",
            bbox=dict(boxstyle="round,pad=0.17", facecolor="#f8fafc", edgecolor="#cbd5e1", lw=0.6))

sg_vals = df.loc[(df["subpool"] == "FRESH_LARGE_MIRA") & df["sg_elig"], "sg_sig2d"].to_numpy(float)
w_vals = df.loc[(df["subpool"] == "FRESH_LARGE_MIRA") & df["w_valid"], "w_sigma2d"].to_numpy(float)
for x_p, vals_p, col_p, top_lbl in [
    (5.05, sg_vals, "#9f1239", f"Z=+6.7\nmed={np.median(sg_vals):.2f}"),
    (5.95, w_vals,  "#0f766e", f"ratio=0.89\nmed={np.median(w_vals):.2f}"),
]:
    q25, med, q75 = np.percentile(vals_p, [25, 50, 75])
    xj = x_p + rng.uniform(-0.14, 0.14, size=len(vals_p))
    ax.scatter(xj, np.clip(vals_p, 0, 2.22), s=15, color=col_p, alpha=0.38, edgecolors="none", zorder=2)
    ax.plot([x_p, x_p], [q25, q75], color="#111827", lw=2.3, zorder=4)
    ax.scatter([x_p], [med], s=58, marker="s", color="white", edgecolor="#111827", linewidths=1.5, zorder=5)
    ax.text(x_p, 2.53, top_lbl, ha="center", va="top", fontsize=7.4, color=col_p, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.17", facecolor="#f8fafc", edgecolor="#cbd5e1", lw=0.6))

ax.axvline(4.52, color="#94a3b8", ls="--", lw=1.0)
ax.set_xticks(list(positions) + [5.05, 5.95])
ax.set_xticklabels(short_lbl + ["Large:\n1-Gate\n(N=57)", "Large:\nW-Op\n(N=65)"], fontsize=7.9)
ax.set_xlim(-0.55, 6.50)
ax.set_ylim(-0.08, 2.62)
ax.set_ylabel(r"2D Sky-Frame Excess $\sigma_{\mathrm{2D}}$ (mas)")
ax.set_title("A. Cohort Calibration, Controls & Dose-Response")
ax.grid(axis="y", ls=":", alpha=0.45)
ax.text(0.02, 0.67,
        "◇ / □ = median & IQR\nDark outline = boot p ≤ 0.05\n(Values > 2.22 mas clipped to top)",
        transform=ax.transAxes, ha="left", va="center", fontsize=7.6, color="#334155",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#f8fafc", edgecolor="#cbd5e1", lw=0.7))

# =====================================================================
# PANEL B: Whole-Visit 5-Fold Blocked CV Delta-LPD (Hodges-Lehmann + 95% CI)
# =====================================================================
ax = axes[0, 1]
cv_rows = [
    ("Bright Ceph (N=45)",              res["subpool_stats"]["FRESH_BRIGHT_CEPH"]["cv_hl"], res["subpool_stats"]["FRESH_BRIGHT_CEPH"]["cv_hl_ci95"], PAL["FRESH_BRIGHT_CEPH"]),
    ("Bright SRV (N=15)",               res["subpool_stats"]["FRESH_BRIGHT_SRV"]["cv_hl"],  res["subpool_stats"]["FRESH_BRIGHT_SRV"]["cv_hl_ci95"],  PAL["FRESH_BRIGHT_SRV"]),
    ("Small Mira (N=45)",               res["subpool_stats"]["FRESH_SMALL_MIRA"]["cv_hl"],  res["subpool_stats"]["FRESH_SMALL_MIRA"]["cv_hl_ci95"],  PAL["FRESH_SMALL_MIRA"]),
    ("Med Mira (N=30)",                 res["subpool_stats"]["FRESH_MED_MIRA"]["cv_hl"],    res["subpool_stats"]["FRESH_MED_MIRA"]["cv_hl_ci95"],    PAL["FRESH_MED_MIRA"]),
    ("Large Mira (N=65, Primary)",      res["subpool_stats"]["FRESH_LARGE_MIRA"]["cv_hl"],  res["subpool_stats"]["FRESH_LARGE_MIRA"]["cv_hl_ci95"],  PAL["FRESH_LARGE_MIRA"]),
    ("Large Mira: Accel p≥0.01 (N=60)", res["g1_details"]["accel_ge_0p01"]["cv_hl"],        res["g1_details"]["accel_ge_0p01"]["cv_ci"],             "#b91c1c"),
    ("Large Mira: |P-365|≥40d (N=41)",  res["g1_details"]["non_1yr_alias"]["cv_hl"],        res["g1_details"]["non_1yr_alias"]["cv_ci"],             "#991b1b"),
]
y_pos = np.arange(len(cv_rows))
ax.axvline(0.0, color="#111827", ls="--", lw=1.2, zorder=1)
ax.axvspan(-2.2, 0.0, color="#f1f5f9", alpha=0.65, zorder=0)

for idx, (lbl, hl, ci, col) in enumerate(cv_rows):
    ax.plot([ci[0], ci[1]], [idx, idx], color=col, lw=2.6, zorder=3)
    ax.scatter([hl], [idx], s=66, color=col, edgecolor="#111827", linewidths=0.8, zorder=4)
    txt_x = max(ci[1], 0.0) + 0.30
    ax.text(txt_x, idx, f"{hl:+.2f} [{ci[0]:+.2f}, {ci[1]:+.2f}]",
            va="center", ha="left", fontsize=8.0, color="#111827", fontweight="bold" if idx >= 4 else "normal")

ax.set_yticks(y_pos)
ax.set_yticklabels([r[0] for r in cv_rows], fontsize=8.3)
ax.invert_yaxis()
ax.set_xlim(-2.0, 15.6)
ax.set_xlabel(r"Whole-Visit 5-Fold CV $\Delta\mathrm{LPD}$ (2D+1D vs 1D+BV; Hodges–Lehmann ± 95% CI)")
ax.set_title("B. Out-of-Sample Whole-Visit Predictive Gain (Zero Visit Leakage)")
ax.grid(axis="x", ls=":", alpha=0.45)
ax.text(0.98, 0.96,
        "All 200/200 stars = 5/5 valid visit folds\nCompact controls & Small Miras strictly < 0\nLarge Miras & filtered slices strictly > +1.15",
        transform=ax.transAxes, ha="right", va="top", fontsize=7.8, color="#065f46",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#ecfdf5", edgecolor="#10b981", lw=0.7))

# =====================================================================
# PANEL C: Independent Unsaturated Mid-IR Radius Scaling (N = 140 Fresh Miras)
# =====================================================================
ax = axes[1, 0]
mir = df[df["subpool"].str.contains("MIRA")].copy()
th = mir["theta_R_midir_indep"].to_numpy(float)
s2 = mir["sigma_2d_sky"].to_numpy(float)
is_g4 = mir["dom_hw_gate"].to_numpy(int) == 4
floor_y = 0.012
s2_plot = np.where(s2 > floor_y, s2, floor_y)

x_line = np.logspace(np.log10(0.25), np.log10(9.0), 120)
ax.fill_between(x_line, 0.05 * x_line, 0.25 * x_line, color="#fef3c7", alpha=0.65, zorder=0)
ax.plot(x_line, 0.15 * x_line, color="#d97706", ls="--", lw=1.2, zorder=1)

gam_ir = res["g3_hierarchical"]["G3_H1_midIR_prim_140"]["coefficients"]["log10_thetaR_midir"]["estimate"]
y_fit = 0.5051 * (x_line / 2.441) ** gam_ir
ax.plot(x_line, y_fit, color="#991b1b", lw=2.0, zorder=2)

for sp in ["FRESH_SMALL_MIRA", "FRESH_MED_MIRA", "FRESH_LARGE_MIRA"]:
    mk_sp = (mir["subpool"].to_numpy() == sp)
    for g4_flag, mk_shape in [(True, "o"), (False, "^")]:
        mk = mk_sp & (is_g4 == g4_flag)
        if not np.any(mk): continue
        on_fl = (s2[mk] <= floor_y)
        ax.scatter(th[mk][~on_fl], s2_plot[mk][~on_fl], s=32 if g4_flag else 40, marker=mk_shape,
                   color=PAL[sp], alpha=0.84, edgecolor="#111827", linewidths=0.45, zorder=3)
        if np.any(on_fl):
            ax.scatter(th[mk][on_fl], np.full(int(on_fl.sum()), floor_y), s=24, marker="v",
                       color=PAL[sp], alpha=0.55, edgecolor="none", zorder=3)

ax.axhline(floor_y, color="#94a3b8", ls=":", lw=0.9)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(0.26, 9.0); ax.set_ylim(0.007, 5.2)
ax.xaxis.set_major_locator(FixedLocator([0.3, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0]))
ax.xaxis.set_major_formatter(FixedFormatter(["0.3", "0.5", "1", "2", "3", "5", "8"]))
ax.set_xlabel(r"Independent Unsaturated Mid-IR Radius $\theta_{R,\mathrm{midIR}}$ (AKARI 9μm / IRAS 12μm, mas)")
ax.set_ylabel(r"2D Sky-Frame Excess $\sigma_{\mathrm{2D}}$ (mas)")
ax.set_title(r"C. Independent Mid-IR Radius Scaling ($N = 140$ Fresh O-Rich Miras)")
ax.grid(True, which="major", ls=":", alpha=0.45)

leg_elems = [
    Line2D([0], [0], marker="o", color="w", markerfacecolor="#dc2626", markeredgecolor="#111827", ms=6, label="Large / Med / Small Mira (● Gate 4)"),
    Line2D([0], [0], marker="^", color="w", markerfacecolor="#f59e0b", markeredgecolor="#111827", ms=6.5, label="Non-Gate-4 dominant (▲, N=51)"),
    Line2D([0], [0], marker="v", color="w", markerfacecolor="#64748b", ms=6, label="Boundary floor (σ_2D ≤ 0.012 mas)"),
    Line2D([0], [0], color="#991b1b", lw=2.0, label="Hier. mid-IR γ = +1.54 [1.11, 2.09]"),
    Line2D([0], [0], color="#d97706", ls="--", lw=1.3, label="3D RHD 5%–25% band (15% dashed)"),
]
ax.legend(handles=leg_elems, loc="upper left", fontsize=7.5, frameon=True, facecolor="white", edgecolor="#cbd5e1")
ax.text(0.98, 0.09,
        "Co-primary bracketed Profile-REML:\n"
        "• Mid-IR: γ = +1.54 (p = 3.0e-12)\n"
        "• 2MASS:  γ = +0.96 [0.48, 1.51] (p = 6.8e-5)\n"
        "• BP–RP [4.5, 5.8] (N=85): ρ = +0.635 (p = 6.7e-11)",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=7.6, color="#111827",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#f8fafc", edgecolor="#cbd5e1", lw=0.7))

# =====================================================================
# PANEL D: 5,000-Bootstrap Component Specificity (Partial Spearman rho & Delta-rho)
# =====================================================================
ax = axes[1, 1]
cb = res["g3_component_specificity_boot5k"]
comp_items = [
    (r"2D Sky Excess ($\sigma_{\mathrm{2D}}$)",          cb["jit_sum"]["rho_sig2d"],  "#dc2626", f"ρ = {cb['jit_sum']['rho_sig2d']:+.3f} (p = 7.7e-9)"),
    (r"White Jitter ($\sigma_{\mathrm{jit}}$)",           cb["jit_sum"]["rho_comp"],   "#475569", f"ρ = {cb['jit_sum']['rho_comp']:+.3f} | Δρ = {cb['jit_sum']['delta_rho']:+.3f} [{cb['jit_sum']['ci95_delta_rho'][0]:+.2f}, {cb['jit_sum']['ci95_delta_rho'][1]:+.2f}]"),
    (r"1D AL Red Noise ($A_{1,\mathrm{AL}}$)",            cb["A1_al"]["rho_comp"],     "#64748b", f"ρ = {cb['A1_al']['rho_comp']:+.3f} | Δρ = {cb['A1_al']['delta_rho']:+.3f} [{cb['A1_al']['ci95_delta_rho'][0]:+.2f}, {cb['A1_al']['ci95_delta_rho'][1]:+.2f}]"),
    (r"Visit Common-Mode ($\sigma_{\mathrm{v,com}}$)",    cb["svcom_sum"]["rho_comp"], "#64748b", f"ρ = {cb['svcom_sum']['rho_comp']:+.3f} | Δρ = {cb['svcom_sum']['delta_rho']:+.3f} [{cb['svcom_sum']['ci95_delta_rho'][0]:+.2f}, {cb['svcom_sum']['ci95_delta_rho'][1]:+.2f}]"),
    (r"Visit Opp-FOV ($\sigma_{\mathrm{v,FOV}}$)",        cb["sfov_sum"]["rho_comp"],  "#0284c7", f"ρ = {cb['sfov_sum']['rho_comp']:+.3f} | Δρ = {cb['sfov_sum']['delta_rho']:+.3f} [{cb['sfov_sum']['ci95_delta_rho'][0]:+.2f}, {cb['sfov_sum']['ci95_delta_rho'][1]:+.2f}]"),
]
yc = np.arange(len(comp_items))
ax.axvline(0.0, color="#111827", ls="--", lw=1.1, zorder=1)
ax.barh(yc, [it[1] for it in comp_items], height=0.50, color=[it[2] for it in comp_items],
        alpha=0.86, edgecolor="#111827", linewidth=0.7, zorder=3)

for idx, (lbl, r_val, col, ann) in enumerate(comp_items):
    x_text = max(r_val, 0.0) + 0.025
    ax.text(x_text, idx, ann, va="center", ha="left", fontsize=8.0,
            color="#991b1b" if idx == 0 else "#1e293b", fontweight="bold" if idx == 0 else "normal")

ax.set_yticks(yc)
ax.set_yticklabels([it[0] for it in comp_items], fontsize=8.4)
ax.set_ylim(5.65, -0.58)
ax.set_xlim(-0.24, 1.24)
ax.set_xlabel(r"Partial Spearman $\rho(\mathrm{component},\ \log_{10}\theta_{R,\mathrm{midIR}}\mid 6\ \mathrm{controls})$")
ax.set_title("D. Component Specificity (5,000-Bootstrap Δρ > 0 vs ALL 4 Null Terms)")
ax.grid(axis="x", ls=":", alpha=0.45)
ax.text(0.50, 0.025,
        "Controls: log σ_AL,pred, frac_hw_gated, col_span, G_span, log P, log10(N_tr) (VIF = 5.54)\nALL 4 bootstrap Δρ = ρ(σ_2D) − ρ(comp) 95% CIs strictly > 0 (PASS)",
        transform=ax.transAxes, ha="center", va="bottom", fontsize=7.5, color="#065f46",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#ecfdf5", edgecolor="#10b981", lw=0.7))

out_local = os.path.join(P3V3, "fig_p3v3_fov_resolved_audit.png")
out_art = os.path.join(ART_DIR, "fig5_p3v3_fov_resolved_audit.png")
fig.savefig(out_local, dpi=220)
plt.close(fig)
shutil.copy2(out_local, out_art)
print(f"SAVED {out_local} and copied to {out_art}!", flush=True)
