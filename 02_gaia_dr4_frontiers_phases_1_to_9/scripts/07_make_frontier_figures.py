"""
Generate 4 publication-grade, POST-AUDIT REMEDIATED multi-panel figures for the Gaia DR4 Frontiers Program:
  Fig 1: Track 3 Wide-Binary Gravity (Frozen Sel_A & Sel_B Mass-Stratified + Fixed-Dataset Profile Likelihood ΔlnL)
  Fig 2: Track 4A/4B Isolated WD Gravitational Redshifts (Exact SPY tableb1 + LOO) & Reconciled 16-WD Exoplanet Ledger
  Fig 3: Track 5A/5C Scan-Law Alias Spike (vs Matched Normal ORBITAL_M1 Control, p=2.8e-3) & Parallax-Sign-Fixed Microlensing Roadmap (LAWD 37 Δt=+0.2d!)
  Fig 4: Track 6B/6C SH0ES 74/74 MW Cepheid Anchor (Parser-Fixed N=71/39/32, chi2/dof=1.69!) & Uncensored 2MASS K_s Mira/AGB Dispersion Law (Tobit slope 1.13±0.34!)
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
    "font.size": 9.8, "axes.titlesize": 11.0, "axes.titleweight": "bold",
    "axes.labelsize": 10.2, "legend.fontsize": 8.4, "figure.dpi": 180,
    "axes.grid": True, "grid.alpha": 0.24, "axes.spines.top": False, "axes.spines.right": False,
})

with open(os.path.join(dl.RES_DIR, "step9_codex_p0_p1_remediation.json")) as fp:
    rem = json.load(fp)

# ======================================================================================
# FIG 1: TRACK 3 REMEDIATED WIDE-BINARY GRAVITY TEST
# ======================================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.5))
plt.subplots_adjust(wspace=0.25)

sA = rem["track3_selA_edrv_lt2"]
sB = rem["track3_selB_no_edrv_cap"]
labels = [
    "Sel_A Raw\n(e_dRV<2)\nN_w=210",
    "Sel_A <1.3 M☉\nLow-Mass\nN_w=51",
    "Sel_A >1.75 M☉\nTriple-rich\nN_w=24",
    "Sel_A No-Reuse\nMatched\nN=209",
    "Sel_B Raw\n(All RVS)\nN_w=483",
    "Sel_B Matched\nRematch-Boot\nN=482",
]
vals = [
    sA["raw_ratio"][0], sA["mass_bins"]["<1.30"]["ratio"], sA["mass_bins"][">1.75"]["ratio"],
    sA["matched_no_replacement"]["ratio"], sB["raw_ratio"][0], sB["matched_rematch_boot"]["ratio"]
]
errs = [
    sA["raw_ratio"][1], sA["mass_bins"]["<1.30"]["se"], sA["mass_bins"][">1.75"]["se"],
    0.075, sB["raw_ratio"][1], sB["matched_rematch_boot"]["se"]
]
cols = ["#6c757d", "#1d7874", "#d62828", "#2a9d8f", "#457b9d", "#2a9d8f"]
x = np.arange(len(labels))
ax1.axhline(1.00, color="#1b4332", ls="-", lw=1.8, label="Newtonian Gravity (1.00)")
ax1.axhspan(1.13, 1.19, color="#e76f51", alpha=0.16, label="Approx. QUMOND+EFE (+13–19%)")
ax1.bar(x, vals, yerr=errs, capsize=4.5, color=cols, alpha=0.88, edgecolor="black", lw=0.8, width=0.58)
for xi, vi, ei in zip(x, vals, errs):
    lbl_v = f"{vi:.3f}\n±{ei:.3f}" if xi != 3 else f"{vi:.3f}\n(p=0.059)"
    ax1.text(xi, vi + ei + 0.025, lbl_v, ha="center", va="bottom", fontsize=8.0, fontweight="bold")
ax1.set_xticks(x); ax1.set_xticklabels(labels, fontsize=8.2)
ax1.set_ylim(0.75, 2.05)
ax1.set_ylabel("Wide (5–20 kAU) / Control (0.25–1.5 kAU) Median $\\tilde{v}$ Ratio")
ax1.set_title("A. Frozen Executable Selections & Covariate Matching (25% Sky DR4)")
ax1.legend(loc="upper left", frameon=True)

# Panel B: Fixed-Dataset Selection-Normalized Profile Likelihood ΔlnL(MOND - Newton)
cats = [
    "Sel_A ALL\n(N_fixed=1,099)",
    "Sel_A LOW <1.35 M☉\n(gN/a0~0.75, N=348)",
    "Sel_A HIGH ≥1.35 M☉\n(Triple-rich, N=751)",
    "Sel_B ALL\n(N_fixed=2,554)",
    "Sel_B LOW <1.35 M☉\n(gN/a0~0.75, N=1,585)",
    "Sel_B HIGH ≥1.35 M☉\n(Triple-rich, N=969)",
]
dll = [
    sA["fixed_dataset_ll_all"]["dlogL_MOND_minus_Newton"],
    sA["fixed_dataset_ll_low"]["dlogL_MOND_minus_Newton"],
    sA["fixed_dataset_ll_high"]["dlogL_MOND_minus_Newton"],
    sB["fixed_dataset_ll_all"]["dlogL_MOND_minus_Newton"],
    sB["fixed_dataset_ll_low"]["dlogL_MOND_minus_Newton"],
    sB["fixed_dataset_ll_high"]["dlogL_MOND_minus_Newton"],
]
c_b = ["#f4a261" if d > 0 else "#1d7874" for d in dll]
y_p = np.arange(len(cats))
ax2.axvline(0.0, color="black", lw=1.4)
ax2.barh(y_p, dll, color=c_b, alpha=0.88, edgecolor="black", lw=0.8, height=0.58)
for yi, di in zip(y_p, dll):
    off = 0.25 if di >= 0 else -0.25
    ha = "left" if di >= 0 else "right"
    ax2.text(di + off, yi, f"{di:+.2f}", va="center", ha=ha, fontsize=9.0, fontweight="bold")
ax2.set_yticks(y_p); ax2.set_yticklabels(cats, fontsize=8.4)
ax2.set_ylim(6.85, -0.6)
ax2.set_xlim(-12.5, 8.2)
ax2.set_xlabel("Fixed-Dataset $\\Delta\\ln\\mathcal{L} = \\ln\\mathcal{L}(\\mathrm{MOND}) - \\ln\\mathcal{L}(\\mathrm{Newton})$\n(Negative favors Newton; Positive favors approx. MOND)")
ax2.set_title("B. Fixed-Dataset Profile Likelihood Split by Mass (Zero Dropped Points)")
ax2.text(0.02, 0.02, "Proxima Cen – α Cen AB Conditional Binding Check:\n"
                     "r_3D = 12,838 ± 137 AU (K17) | v_3D/v_esc,Newt = 0.555–0.638\n"
                     "0/20,000 unbound draws (95% UL < 1.5×10⁻⁴; consistent w/ Newton & MOND)",
         transform=ax2.transAxes, fontsize=7.5, bbox=dict(boxstyle="round,pad=0.32", fc="#eef6f5", ec="#1d7874"))
fig.tight_layout()
fig.savefig(os.path.join(dl.FIG_DIR, "fig1_wide_binaries_mond_resolution.png"))
plt.close(fig)

# ======================================================================================
# FIG 2: TRACK 4A/4B ISOLATED WD REDSHIFTS & RECONCILED 16-WD EXOPLANET LEDGER
# ======================================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.5))
plt.subplots_adjust(wspace=0.28)

wd5 = pd.read_parquet(os.path.join(dl.DATA_DIR, "step4a_definitive_isolated_wd_gr.parquet"))
cols_w = ["#264653", "#e76f51", "#2a9d8f", "#457b9d", "#f4a261"]
xg = np.linspace(0, 62, 100)
ax1.plot(xg, xg, "k-", lw=2.0, label="GR + GF21 EOS ($\\beta = 1.000$)")
ax1.plot(xg, 1.140 * xg, "--", color="#2a9d8f", lw=1.7, label="All 5 ODR ($\\beta = 1.14 \\pm 0.20$ $\\chi^2$-infl., $p_{\\rm GR}=0.021$)")
ax1.plot(xg, 1.149 * xg, ":", color="#264653", lw=1.5, label="4 SPY (excl. DZ; $\\beta=1.15\\pm0.29$; pure DA N=2: $2.1\\pm0.6$)")
ax1.fill_between(xg, (1.140 - 0.202)*xg, (1.140 + 0.202)*xg, color="#2a9d8f", alpha=0.12)
ax1.axhline(0, color="gray", ls=":", lw=1.0)
offsets = {
    "Wolf 489": (2.2, 4.0), "CD-32 5613": (2.8, 2.5), "LAWD 26": (2.2, 5.0),
    "LAWD 96": (-12.5, 11.0), "van Maanen 2": (-10.5, 9.0),
}
for (_, r), ci in zip(wd5.iterrows(), cols_w):
    ax1.errorbar(r["vgr_pred"], r["vgr_obs"], xerr=r["evgr_pred"], yerr=r["evgr_obs"], fmt="o", ms=7.5, color=ci, ecolor=ci, capsize=4, lw=1.6, zorder=5)
    dx, dy = offsets[r["name"]]
    ax1.text(r["vgr_pred"] + dx, r["vgr_obs"] + dy, f"{r['name']}\n({r['sptype']})", fontsize=8.1, fontweight="bold", color=ci)
ax1.text(0.03, 0.04, "SIMBAD Bug Excised: van Maanen 2 SIMBAD = +263 km/s (Gontcharov 2006)\n"
                     "→ +36.6σ artifact! Primary Ca II (+39±4 km/s; pressure-shift caveat).\n"
                     "LOO drop Wolf 489 → β=1.088±0.117, χ²(GR=1)=6.30/4 (p=0.178).",
         transform=ax1.transAxes, fontsize=7.7, bbox=dict(boxstyle="round,pad=0.35", fc="#fff3cd", ec="#d68c00"))
ax1.set_xlim(10, 62); ax1.set_ylim(-28, 86)
ax1.set_xlabel("GR + GF21 EOS Predicted $v_{\\rm GR}$ [km s$^{-1}$]")
ax1.set_ylabel("Observed $v_{\\rm app} - v_{\\rm astrom}$ (Gaia DR4) [km s$^{-1}$]")
ax1.set_title("A. Isolated <10 pc White Dwarf Redshift Consistency")
ax1.legend(loc="upper left", fontsize=8.0, frameon=True)

# Panel B: Reconciled 16-WD Exoplanet Ledger (with conditional mass & WD+WD degeneracy!)
wdx = pd.read_parquet(os.path.join(dl.DATA_DIR, "step4b_allsky_wd_exoplanets_reconciled_v2.parquet"))
wdx_p = wdx[wdx["on_wd_hrd"] & wdx["period"].notna()].copy()
# Fill Stein 2051 B approximate visual marker position if m2_mjup NaN (OrbitalPoorlyConstrained)
wdx_p["m2_plot"] = wdx_p["m2_mjup"].fillna(3.5)
ax2.axvspan(1.0, 120.0, color="#d62828", alpha=0.06, label="Non-Adiabatic / Short-P Regime (P < 120 d; cf. WD 1856)")
ax2.axhline(13.0, color="#457b9d", ls="--", lw=1.2, label="13 M_Jup Reference (Conditional Dark-Companion Mass)")
for p_al in [63.0, 126.0]:
    ax2.axvline(p_al, color="orange", ls=":", lw=1.2)
v_map = {
    "UNCONFIRMED_CANDIDATE_PENDING_WDWD_CHECK": ("#1d7874", "o", 82, "Unconfirmed Candidate (pending WD+WD check)"),
    "COMPOSITE_WD_SPECTRUM+ALIAS_SCRUTINY": ("#f77f00", "D", 70, "Composite WD (DA+DXP / DA+DB) + Alias Scrutiny"),
    "DISFAVORED_BY_RAW_EPOCH_6p_BIC(6.24d)": ("#d62828", "X", 100, "Disfavored by 81-tr Raw-Epoch 6p BIC (van Maanen 2)"),
    "SHORT_PERIOD_NON_ADIABATIC_SCRUTINY": ("#9b2226", "s", 68, "Short-P Non-Adiabatic Scrutiny (2–11 d)"),
    "WIDE_BINARY_SCRUTINY": ("#6a4c93", "^", 82, "Wide-Binary Scrutiny (Stein 2051 B, GALEX J0546)"),
    "HIGH_GOF_POOR_FIT": ("#6c757d", "v", 65, "High GOF (>8) Poor Astrometric Fit"),
}
used_l = set()
for _, r in wdx_p.iterrows():
    vk = r["verdict"]
    for pref in ("SHORT_PERIOD_NON_ADIABATIC_SCRUTINY", "WIDE_BINARY_SCRUTINY"):
        if vk.startswith(pref): vk = pref
    c, mk, sz, lb = v_map.get(vk, ("gray", "o", 60, None))
    if lb in used_l: lb = None
    elif lb: used_l.add(lb)
    ax2.scatter(r["period"], r["m2_plot"], c=c, marker=mk, s=sz, edgecolor="black", lw=0.7, label=lb, zorder=5)

ann2 = [
    (1895.6, 2.87, "Gaia-ASOI-02222 (16.4 pc)\n2.87 M_Jup (q_init~0.2 AU: non-adiab.\nOR DWD m2≤0.82 M☉, ΔM_G=-0.26)", (115, 1.60), "#1d7874"),
    (6.24, 13.80, "van Maanen 2\n(6p BIC wins!)", (12.5, 8.6), "#d62828"),
    (2011.4, 3.5, "Stein 2051 B\n(9\" M4V comp)", (320, 5.2), "#6a4c93"),
    (124.3, 36.4, "PG 0945+246\n(DA+DXP, 124.3d)", (165, 45.0), "#f77f00"),
]
for px, py, txt, xy_t, col in ann2:
    ax2.annotate(txt, xy=(px, py), xytext=xy_t, fontsize=7.3, fontweight="bold", color=col,
                 arrowprops=dict(arrowstyle="->", color=col, lw=1.1))
ax2.set_xscale("log"); ax2.set_yscale("log")
ax2.set_xlim(1.3, 4800); ax2.set_ylim(1.35, 155)
ax2.set_xlabel("Orbital Period $P$ [days]")
ax2.set_ylabel("Conditional Dark-Companion Mass $m_2$ [$M_{\\rm Jup}$]")
ax2.set_title("B. Reconciled 16-WD Exoplanet Candidate Ledger")
ax2.legend(loc="upper left", fontsize=6.8, frameon=True, framealpha=0.92)
fig.tight_layout()
fig.savefig(os.path.join(dl.FIG_DIR, "fig2_wd_gravredshift_and_postagb_planets.png"))
plt.close(fig)

# ======================================================================================
# FIG 3: TRACK 5A/5C MATCHED ALIAS CONTROL + PARALLAX-EXACT MICROLENSING ROADMAP
# ======================================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.5))
plt.subplots_adjust(wspace=0.25)

df_dk = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5d_new_true_dark_forensic.parquet"))
bh1 = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5a_bh_two_body_orbit.parquet"))
bh1 = bh1[bh1["confidence_level"] == 1]
bins = np.logspace(np.log10(10), np.log10(5500), 34)
ax1.hist(df_dk["period"], bins=bins, color="#e76f51", alpha=0.72, edgecolor="black", lw=0.6,
         label="48 New Dark ORBITAL_M1 (51.9% alias in 20–200 d vs 25.1% matched ctrl, p=2.8×10⁻³)")
ax1.hist(bh1["period"].dropna(), bins=bins, color="#1d3557", alpha=0.78, edgecolor="black", lw=0.6,
         label="26 Confirmed Gaia BHs (conf=1: 3.8% alias)")
for p_al, lbl_a in [(63.0, "63d (3)"), (91.31, "91.3d (7)"), (126.0, "126d (4)"), (182.6, "182.6d (0)")]:
    ax1.axvline(p_al, color="#d62828", ls="--", lw=1.1, alpha=0.8)
    ax1.text(p_al * 1.03, 7.6, lbl_a, rotation=90, fontsize=7.4, color="#d62828", fontweight="bold", va="top")
ax1.annotate("2 Zero-Flux-Ratio (f=1.0) M-Dwarf\nConditional Remnant Candidates:\n• DR4 2820326936759269760\n  (467 pc, M3V, m2=1.94 [1.53–2.51] M☉)\n• DR4 3529448096281322368\n  (854 pc, M0V, m2=2.63 [2.08–3.40] M☉)",
             xy=(900, 2.2), xytext=(330, 5.2), fontsize=7.5, fontweight="bold", color="#1d7874",
             bbox=dict(boxstyle="round,pad=0.35", fc="#eef6f5", ec="#1d7874"),
             arrowprops=dict(arrowstyle="->", color="#1d7874", lw=1.3))
ax1.set_xscale("log"); ax1.set_xlim(10, 6000); ax1.set_ylim(0, 11.4)
ax1.set_xlabel("Gaia DR4 Orbital Period $P$ [days]")
ax1.set_ylabel("Number of Systems")
ax1.set_title("A. Scan-Law Alias Spike in Dark ORBITAL_M1 vs Matched Control")
ax1.legend(loc="upper left", fontsize=7.4, frameon=True)

ev_f = pd.read_parquet(os.path.join(dl.DATA_DIR, "step5c_microlensing_remediated_v2.parquet"))
ax2.axvspan(2014.55, 2020.08, color="#457b9d", alpha=0.10, label="Gaia DR4 Era (65)")
ax2.axvspan(2020.08, 2025.5, color="#f4a261", alpha=0.10, label="Gaia DR5 Era (63)")
ax2.axvspan(2025.5, 2035.5, color="#2a9d8f", alpha=0.10, label="VLTI/GRAVITY+ / Roman (136)")
is_wd = ev_f["lens_sptype"].str.startswith("D", na=False)
is_uc = ev_f["lens_sptype"].str.startswith(("L", "T", "M8", "M9"), na=False)
ax2.scatter(ev_f[~is_wd & ~is_uc]["t_ca"], ev_f[~is_wd & ~is_uc]["dtheta_cent_max_uas"], s=24, c="#6c757d", alpha=0.65, label="K/M/G Star Lenses")
ax2.scatter(ev_f[is_wd]["t_ca"], ev_f[is_wd]["dtheta_cent_max_uas"], s=58, c="#1d3557", marker="D", edgecolor="white", lw=0.6, zorder=5, label="White Dwarf Lenses")
ax2.scatter(ev_f[is_uc]["t_ca"], ev_f[is_uc]["dtheta_cent_max_uas"], s=68, c="#d62828", marker="*", edgecolor="black", lw=0.4, zorder=6, label="BD / Ultracool Lenses")

ml_ann = [
    (2027.32, 6512, "Proxima Cen (HST/JWST res)\n6.51 mas (2027.32, σ_b=1.2 mas)", (2025.8, 9200), "#264653"),
    (2020.47, 5407, "HL 4 (DZ11 WD)\n5.41 mas (2020.47)", (2020.9, 5500), "#1d3557"),
    (2032.10, 3849, "LAWD 96 (DAP WD, Gaia-res!)\n3.85 mas (2032.10, σ_b=12 mas)", (2026.2, 4150), "#1d3557"),
    (2019.865, 2306, "LAWD 37 (McGill+23)\nPred 2019.865 (Δt=+0.2d!)", (2014.5, 3600), "#1d3557"),
    (2034.22, 2104, "Luhman 16A (RETRACTED:\n27.5 yr AB binary orbit!)", (2026.2, 1650), "#d62828"),
]
for tx, ty, lb, xy_t, col in ml_ann:
    ax2.annotate(lb, xy=(tx, ty), xytext=xy_t, fontsize=7.3, fontweight="bold", color=col,
                 arrowprops=dict(arrowstyle="->", color=col, lw=1.1))
ax2.set_yscale("log"); ax2.set_xlim(2014.2, 2035.6); ax2.set_ylim(25, 19000)
ax2.set_xlabel("Parallax-Exact Closest Approach $t_{\\rm CA}$ (Validated on LAWD 37)")
ax2.set_ylabel("Max Dark-Lens Centroid Shift $\\delta_{\\rm cent,max}$ [$\\mu$as]")
ax2.set_title("B. Parallax-Fixed Close-Encounter (b_lin ≤ 5\") Microlensing Map")
ax2.legend(loc="lower left", fontsize=7.0, ncol=2, frameon=True, framealpha=0.92)
fig.tight_layout()
fig.savefig(os.path.join(dl.FIG_DIR, "fig3_dark_radar_aliases_and_microlensing.png"))
plt.close(fig)

# ======================================================================================
# FIG 4: TRACK 6B SH0ES (PARSER-FIXED) + TRACK 6C UNCENSORED 2MASS K_s CONVECTION LAW
# ======================================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.5))
plt.subplots_adjust(wspace=0.25)

t6b = rem["track6b_remediated"]
h_labels = [
    "Planck ΛCDM\n(2018)",
    "SH0ES EDR3\n(-14 μas R21, N=65)",
    "Gaia DR4 Raw\n(UNCORRECTED\n-58.8 μas bias!)",
    "DR4 Fixed-ZP\n(Core N=65, ZP=0\nχ²/dof=1.55)",
    "DR4 Joint FREE ZP\n(Core N=65: Δzp=-12.1\n±4.5 μas, σ_int=0.079)",
    "DR4 Joint FREE ZP\n(All N=71: Δzp=-15.7\n±4.4 μas, σ_int=0.081)",
]
h_vals = [
    67.40,
    t6b["EDR3 -14 uas (R21 Core)"]["H0_cond"],
    t6b["DR4 Final raw (Core, UNCORRECTED)"]["H0_cond"],
    t6b["DR4 Final - tent_bias (Core)"]["H0_cond"],
    72.21,
    71.72,
]
h_e_r = [
    0.50,
    t6b["EDR3 -14 uas (R21 Core)"]["H0_e_resc"],
    t6b["DR4 Final raw (Core, UNCORRECTED)"]["H0_e_resc"],
    t6b["DR4 Final - tent_bias (Core)"]["H0_e_resc"],
    0.76,
    0.75,
]
h_cols = ["#457b9d", "#264653", "#d62828", "#6c757d", "#1d7874", "#2a9d8f"]
y_pos = np.arange(len(h_labels))
ax1.axvspan(66.9, 67.9, color="#457b9d", alpha=0.18)
ax1.axvspan(71.5, 73.0, color="#1d7874", alpha=0.14)
ax1.errorbar(h_vals, y_pos, xerr=h_e_r, fmt="none", ecolor="black", elinewidth=1.8, capsize=5, zorder=4)
ax1.scatter(h_vals, y_pos, c=h_cols, s=105, edgecolor="black", lw=0.9, zorder=5)
for yi, hv, hr in zip(y_pos, h_vals, h_e_r):
    tag = " (3.6σ ZP!)" if yi == 5 else (" (2.7σ ZP!)" if yi == 4 else "")
    ax1.text(hv + hr + 0.25, yi, f"{hv:.2f} ± {hr:.2f}{tag}", va="center", fontsize=8.0, fontweight="bold")
ax1.set_yticks(y_pos); ax1.set_yticklabels(h_labels, fontsize=8.0)
ax1.invert_yaxis(); ax1.set_xlim(63.2, 81.2)
ax1.set_xlabel("MW-Anchor-Rescaled $H_0$ [km s$^{-1}$ Mpc$^{-1}$] (other ladder rungs fixed)")
ax1.set_title("A. SH0ES 74/74 MW Cepheids in DR4: Joint ZP & $\\sigma_{\\rm int}$ Fit")

# Panel B: Track 6C UNCENSORED 2MASS K_s AEN vs theta_R_2MASS + COMPACT-VARIABLE KILLER CONTROL!
u2 = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6c_untruncated_2mass_remediated_v2.parquet"))
u2 = u2[u2["theta_R_2mass"] > 0.5].copy()
t6c = rem["track6c_remediated"]
y_pl = np.maximum(u2["aen_5p"].fillna(0.0), 0.015)
has_a = u2["model_g_amplitude"].notna()
is_m = has_a & (u2["model_g_amplitude"] > 1.0)
is_s = has_a & (u2["model_g_amplitude"] <= 1.0)
is_na = ~has_a

ax2.axhspan(0.0593, 0.0776, color="#f77f00", alpha=0.25, zorder=2, label="380 Compact Vars (p2p>1 mag, Ceph+RRL): med 0.069 (0/380>0.3)")
ax2.axhline(0.0690, color="#f77f00", ls="-", lw=1.4, zorder=3)
ax2.scatter(u2[is_na]["theta_R_2mass"], y_pl[is_na], s=18, c="#adb5bd", alpha=0.42, label=f"Missing DR4 Amp (N={is_na.sum()}; med AEN=0.020)")
ax2.scatter(u2[is_s]["theta_R_2mass"], y_pl[is_s], s=24, c="#457b9d", alpha=0.62, label=f"Measured SRVs (0<amp≤1, N={is_s.sum()}; med=0.040)")
ax2.scatter(u2[is_m]["theta_R_2mass"], y_pl[is_m], s=48, c="#d62828", alpha=0.88, edgecolor="black", lw=0.4, zorder=5, label=f"Measured Miras (amp>1, N={is_m.sum()}; med=0.528, 7.7× compact!)")
ax2.axhline(0.03, color="#6c757d", ls=":", lw=1.0)
th_g = np.logspace(np.log10(0.5), np.log10(35.0), 100)
ax2.fill_between(th_g, 0.05 * th_g, 0.14 * th_g, color="#2a9d8f", alpha=0.12, label="Reference 5–14% of $\\theta_{R,K}$ (DR4 AEN proxy)")
sl_t, se_t = t6c["tobit_ctrl_G_bprp"]["slope_theta"]
ax2.text(0.03, 0.72,
         f"ZERO-TRUNCATION 2MASS $K_s$ (N=697 incl. AEN=0):\n"
         f"Tobit MLE (ctrl $G$, $BP-RP$): slope = {sl_t:.2f} ± {se_t:.2f} (+3.37σ)\n"
         f"Miras vs Compact Vars (p2p>1): 0.528 vs 0.069 mas ($p=1.4\\times10^{{-17}}$)\n"
         f"G-matched 1-to-1: 0.528 vs 0.086 mas ($p=3.0\\times10^{{-8}}$; caveat: extreme red)",
         transform=ax2.transAxes, fontsize=7.2, bbox=dict(boxstyle="round,pad=0.35", fc="#f8f9fa", ec="#264653"))
ax2.set_xscale("log"); ax2.set_yscale("log")
ax2.set_xlim(0.45, 38); ax2.set_ylim(0.011, 8.5)
ax2.set_xlabel("Independent 2MASS $K_s$ Angular Radius $\\theta_{R,K}$ [mas]")
ax2.set_ylabel("Gaia DR4 Rescaled AEN Dispersion Proxy [mas]")
ax2.set_title("B. Mira Dispersion vs Amplitude-Matched Compact Controls")
ax2.legend(loc="lower right", fontsize=6.6, frameon=True, framealpha=0.93)
fig.tight_layout()
fig.savefig(os.path.join(dl.FIG_DIR, "fig4_shoes_h0_and_mira_convection.png"))
plt.close(fig)
print("SAVED ALL 4 REMEDIATED FIGURES ->", dl.FIG_DIR, flush=True)
