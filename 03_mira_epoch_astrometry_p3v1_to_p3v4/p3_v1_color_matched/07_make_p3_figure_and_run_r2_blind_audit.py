"""
07_make_p3_figure_and_run_r2_blind_audit.py
1. Generates publication-grade 4-panel figure summarizing the locked P3 color-matched study
   (saved to p3_color_matched/fig_p3_color_matched_reml_audit.png AND copied to conversation artifacts).
2. Builds the complete R2 post-experiment audit dossier (disclosing the Cholesky bootstrap bug fix,
   locked INCONCLUSIVE verdict, every sensitivity S1-S7, binary-like & 1D-AL/jitter sanity checks)
   and runs STRICTLY BLIND parallel adversarial audits with Claude Opus and ChatGPT (gpt-6.1-sol).
"""
import json, os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208"
P3DIR = os.path.join(BASE, "p3_color_matched")
ART_DIR = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3"
SCRATCH = os.path.join(ART_DIR, "scratch")
os.makedirs(SCRATCH, exist_ok=True)

res = json.loads(open(os.path.join(P3DIR, "06_locked_p3_results.json"), "r", encoding="utf-8").read())
df = pd.read_parquet(os.path.join(P3DIR, "06_per_star_reml_cv_bootstrap.parquet"))

# ==============================================================================
# 1. GENERATE 4-PANEL PUBLICATION FIGURE
# ==============================================================================
plt.rcParams.update({"font.size": 9.5, "axes.grid": True, "grid.alpha": 0.25, "axes.spines.top": False, "axes.spines.right": False})
fig, axes = plt.subplots(2, 2, figsize=(13.2, 9.6), dpi=220)
fig.suptitle("Gaia DR4 P3 Color-Matched & Nested-REML Mira Convection Audit (266 Independent Stars, 0 Overlap, Locked Verdict: INCONCLUSIVE)", fontsize=11.5, fontweight="bold", y=0.985)

# Panel A: All-Star Hierarchical Scaling (sigma_2D_sky vs 2MASS theta_R, colored by pool/binary flag)
ax = axes[0, 0]
mira_c = df[df["pool"].isin(["NEAR_MIRA", "FAR_MIRA"]) & df["period_d"].notna()].copy()
fm = mira_c[mira_c["pool"] == "FAR_MIRA"]
nm_clean = mira_c[(mira_c["pool"] == "NEAR_MIRA") & (~mira_c["flag_binary_like"])]
nm_bin = mira_c[(mira_c["pool"] == "NEAR_MIRA") & (mira_c["flag_binary_like"])]
rc = df[df["pool"] == "RED_CEPHEID"]

ax.scatter(rc["theta_R_2mass"], rc["sigma_2d_sky_mas"], c="#7f8c8d", s=20, alpha=0.55, marker="^", label=f"RED_CEPHEID (N={len(rc)}, 2/61 p<.01)")
ax.scatter(fm["theta_R_2mass"], fm["sigma_2d_sky_mas"], c="#2980b9", s=28, alpha=0.70, label=f"FAR_MIRA (N={len(fm)}, med col=2.43)")
ax.scatter(nm_clean["theta_R_2mass"], nm_clean["sigma_2d_sky_mas"], c="#c0392b", s=34, alpha=0.82, label=f"NEAR_MIRA clean (N={len(nm_clean)}, col=2.05)")
ax.scatter(nm_bin["theta_R_2mass"], nm_bin["sigma_2d_sky_mas"], facecolors="none", edgecolors="#8e44ad", s=62, lw=1.4, label=f"NEAR_MIRA binary-like (N={len(nm_bin)})")

th_x = np.geomspace(0.15, 6.0, 100)
ax.fill_between(th_x, 0.05 * th_x, 0.11 * th_x, color="#f39c12", alpha=0.18, label="Chiavassa+2018 (5–11% $\\theta_R$)")
ax.plot(th_x, 0.10 * th_x, "--", color="#d35400", lw=1.2)
ax.axhline(0.00424, color="gray", ls=":", lw=1.0, label="Lower bound ($\\sqrt{2}\\times 0.003$ mas)")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(0.05, 7.5); ax.set_ylim(0.0028, 7.0)
ax.set_xlabel("2MASS IR Surface-Brightness Angular-Radius Proxy $\\theta_R$ [mas]")
ax.set_ylabel("Nested REML 2D-Sky GP Amplitude $\\hat{\\sigma}_{2\\mathrm{D,sky}}$ [mas]")
ax.set_title("A. Hierarchical Profile-REML Scaling (H1: $\\gamma_{\\theta}=+1.15$, $p=2.2\\times 10^{-5}$)", fontsize=10, fontweight="bold")
ax.legend(fontsize=7.3, loc="upper left", frameon=True, framealpha=0.88)

# Panel B: Killing the col_span Confound! (sigma_2D_sky vs col_span_95_5 for NEAR vs FAR Miras)
ax = axes[0, 1]
ax.scatter(fm["col_span_95_5"], fm["sigma_2d_sky_mas"], c="#2980b9", s=30, alpha=0.75, label=f"FAR_MIRA ($\\theta_R=0.42$ mas, med col=2.43)")
ax.scatter(nm_clean["col_span_95_5"], nm_clean["sigma_2d_sky_mas"], c="#c0392b", s=34, alpha=0.82, label=f"NEAR_MIRA clean ($\\theta_R=1.74$ mas, col=2.05)")
ax.scatter(nm_bin["col_span_95_5"], nm_bin["sigma_2d_sky_mas"], facecolors="none", edgecolors="#8e44ad", s=62, lw=1.4, label="NEAR_MIRA binary-like")
ax.set_yscale("log"); ax.set_ylim(0.0028, 7.0); ax.set_xlim(0.7, 4.3)
ax.set_xlabel("Observed Gaia DR4 Epoch Color Swing `col_span` (p95−p05) [mag]")
ax.set_ylabel("Nested REML $\\hat{\\sigma}_{2\\mathrm{D,sky}}$ [mas]")
ax.set_title("B. `col_span` Confound Refuted ($\\rho=-0.174$, $p=0.027$; FAR > NEAR in col!)", fontsize=10, fontweight="bold")
ax.text(0.03, 0.06, "S1a (all 163 Miras w/ col_span):\n  $\\gamma(\\log\\theta_R)=+1.12$ ($p=2.9\\times 10^{-4}$)\n  $\\gamma(\\mathrm{col\\_span})=-0.17$ ($p=0.10$)\nNEAR vs FAR $\\sigma_{2\\mathrm{D}}$ MW $p=9.7\\times 10^{-9}$", transform=ax.transAxes, fontsize=8, bbox=dict(boxstyle="round", facecolor="#fef9e7", edgecolor="#d4ac0d", alpha=0.92))
ax.legend(fontsize=7.6, loc="upper right", frameon=True, framealpha=0.88)

# Panel C: Cholesky-Fixed Bootstrap Calibrated z_mid & G-MATCH Arm A1-Primary (15 pairs)
ax = axes[1, 0]
pools_ord = ["RED_CEPHEID", "FAR_SRV", "FAR_MIRA", "NEAR_MIRA", "NEAR_MIRA\n($\\theta_R\\geq 2$)", "NEAR_SRV"]
z_lists = [
    df[df["pool"] == "RED_CEPHEID"]["z_boot"].to_numpy(),
    df[df["pool"] == "FAR_SRV"]["z_boot"].to_numpy(),
    df[df["pool"] == "FAR_MIRA"]["z_boot"].to_numpy(),
    df[df["pool"] == "NEAR_MIRA"]["z_boot"].to_numpy(),
    df[(df["pool"] == "NEAR_MIRA") & (df["theta_R_2mass"] >= 2.0)]["z_boot"].to_numpy(),
    df[df["pool"] == "NEAR_SRV"]["z_boot"].to_numpy(),
]
colors = ["#95a5a6", "#5dade2", "#2980b9", "#e74c3c", "#922b21", "#e67e22"]
bp = ax.boxplot(z_lists, positions=range(len(pools_ord)), widths=0.52, patch_artist=True, showfliers=False, medianprops=dict(color="black", lw=1.8))
for patch, col in zip(bp["boxes"], colors):
    patch.set_facecolor(col); patch.set_alpha(0.65)
rng_j = np.random.default_rng(7)
for idx, (zv, col) in enumerate(zip(z_lists, colors)):
    xj = idx + rng_j.uniform(-0.16, 0.16, size=len(zv))
    ax.scatter(xj, zv, c=col, s=12, alpha=0.55, edgecolors="none")
ax.axhline(0.0, color="black", ls="--", lw=1.0)
ax.axhline(1.645, color="#c0392b", ls=":", lw=1.1, label="One-sided $p=0.05$ ($z=1.645$)")
ax.set_xticks(range(len(pools_ord))); ax.set_xticklabels(pools_ord, fontsize=8.3)
ax.set_ylabel("Parametric Bootstrap Calibrated $z_{\\mathrm{mid}}$ (`M3_SUM` vs `M3_1D_AL`)")
ax.set_title("C. Nested Sky-vs-AL Bootstrap Calibration (Cholesky-Fixed)", fontsize=10, fontweight="bold")
ax.text(0.02, 0.78, "G-GEOM NEAR_MIRA (N=99):\n  Stouffer $z=+3.90$ ($p=4.7\\times 10^{-5}$)\n  $p<.05$: 12/99 (binom $p=0.0039$, >0.001)\n  Excl-bin (N=78): $z=+1.92$ ($p=0.027$)\n  $\\theta_R\\geq 2$ mas (N=37): $z=+6.05$ ($p=7.4\\times 10^{-10}$)", transform=ax.transAxes, fontsize=7.6, bbox=dict(boxstyle="round", facecolor="white", edgecolor="#bdc3c7", alpha=0.9))
ax.legend(fontsize=7.6, loc="lower right")

# Panel D: Forest Plot of Hierarchical EIV Slopes Across ALL Locked Models & Sensitivities!
ax = axes[1, 1]
h1 = res["gate_3_G_SCALE"]["H1_primary_thetaR"]["coefficients"]["log10_thetaR"]
h2_r = res["gate_3_G_SCALE"]["H2_mechanistic_R_vs_d"]["coefficients"]["log10_R_PL"]
h2_d = res["gate_3_G_SCALE"]["H2_mechanistic_R_vs_d"]["coefficients"]["log10_plx_PL"]
sens = res["gate_3_G_SCALE"]["sensitivities"]

items = [
    ("H1: $\\gamma(\\log\\theta_R)$ [163 Miras]", h1["estimate"], h1["ci95"], "#c0392b"),
    ("S1a: H1 + col_span + G_span [163]", sens["S1a_H1_plus_col_and_G_spans"]["coefficients"]["log10_thetaR"]["estimate"], sens["S1a_H1_plus_col_and_G_spans"]["coefficients"]["log10_thetaR"]["ci95"], "#c0392b"),
    ("S2a: H1 O-rich only [130]", sens["S2a_H1_Orich_only"]["coefficients"]["log10_thetaR"]["estimate"], sens["S2a_H1_Orich_only"]["coefficients"]["log10_thetaR"]["ci95"], "#c0392b"),
    ("S4a: H1 excl binary-like [131]", sens["S4a_H1_excl_binary_like"]["coefficients"]["log10_thetaR"]["estimate"], sens["S4a_H1_excl_binary_like"]["coefficients"]["log10_thetaR"]["ci95"], "#e67e22"),
    ("S3: H1 2MASS unsat ABC [75]", sens["S3_H1_2MASS_unsaturated_ABC"]["coefficients"]["log10_thetaR"]["estimate"], sens["S3_H1_2MASS_unsaturated_ABC"]["coefficients"]["log10_thetaR"]["ci95"], "#7f8c8d"),
    ("S6: H1 van Belle 99 proxy [163]", sens["S6_H1_vanBelle99_proxy"]["coefficients"]["log10_thetaR_vb99"]["estimate"], sens["S6_H1_vanBelle99_proxy"]["coefficients"]["log10_thetaR_vb99"]["ci95"], "#c0392b"),
    ("S7: H1 all LPVs + spans [205]", sens["S7_H1_all_205_LPVs"]["coefficients"]["log10_thetaR"]["estimate"], sens["S7_H1_all_205_LPVs"]["coefficients"]["log10_thetaR"]["ci95"], "#c0392b"),
    ("H2: $b_R(\\log R_{\\mathrm{PL}})$ [163 Miras]", h2_r["estimate"], h2_r["ci95"], "#2980b9"),
    ("H2: $b_d(\\log\\varpi_{\\mathrm{PL}})$ [163 Miras]", h2_d["estimate"], h2_d["ci95"], "#2980b9"),
    ("S4b: $b_R$ excl binary-like [131]", sens["S4b_H2_excl_binary_like"]["coefficients"]["log10_R_PL"]["estimate"], sens["S4b_H2_excl_binary_like"]["coefficients"]["log10_R_PL"]["ci95"], "#8e44ad"),
]
y_pos = np.arange(len(items))[::-1]
ax.axvline(0.0, color="black", lw=1.0, ls="--")
ax.axvspan(0.5, 1.5, color="#f39c12", alpha=0.14, label="Physical slope window [0.5, 1.5]")
for yp, (lbl, est, ci, col) in zip(y_pos, items):
    ax.errorbar(est, yp, xerr=[[est - ci[0]], [ci[1] - est]], fmt="o", color=col, capsize=3.5, lw=1.6, ms=5.5)
ax.set_yticks(y_pos); ax.set_yticklabels([x[0] for x in items], fontsize=8.0)
ax.set_xlabel("Hierarchical Profile-REML Slope Estimate & 95% Profile-Likelihood CI")
ax.set_title("D. All-Star Hierarchical EIV Slopes & Binary-Exclusion Sensitivity", fontsize=10, fontweight="bold")
ax.set_xlim(-1.0, 3.8)
ax.legend(fontsize=7.6, loc="lower right")

plt.tight_layout(rect=[0, 0, 1, 0.96])
fig_local = os.path.join(P3DIR, "fig_p3_color_matched_reml_audit.png")
fig_art = os.path.join(ART_DIR, "fig3_p3_color_matched_reml_audit.png")
fig.savefig(fig_local, dpi=220)
shutil.copy2(fig_local, fig_art)
plt.close(fig)
print(f"Saved figure -> {fig_local} and {fig_art}", flush=True)

# ==============================================================================
# 2. BUILD R2 POST-EXPERIMENT AUDIT DOSSIER & RUN STRICTLY BLIND DUAL AUDIT!
# ==============================================================================
r2_dossier = """# Round-2 Blind Post-Experiment Adversarial Audit Dossier: Gaia DR4 P3 Color-Matched & Nested-REML Mira Study

**Strictly classical astrophysics study — ZERO quantum claims.**
You are auditing a completed, pre-registered, zero-overlap independent Gaia DR4 epoch-astrometry study (`N = 266` stars, `20,611` matched transits, zero overlap with the 42 old pilot stars).

## Key Files You Can Inspect (Read-Only)
- Pre-unblinding lock: `P3_COLOR_MATCHED_PREREG_LOCK.json` (SHA-256 = `43e7e4763a7d584b6101dc17750b1232232d69b0a1fbb0645a14199dff9b5ae9`)
- Pre-unblinding blind reviews: `r1_prereg_claude_opus.md`, `r1_prereg_chatgpt_gpt61.md`
- Execution & bug-fix scripts: `06_run_locked_color_matched_p3_analysis.py`, `06b_fix_bootstrap_cholesky_bug_and_recompute.py`
- Final results JSON: `06_locked_p3_results.json`
- Per-star table (`266` rows): `06_per_star_reml_cv_bootstrap.parquet`

## Transparent Summary of What Ran, One Objective Bug Fix, and Exact Locked Verdict

1. **Zero-overlap verification & determinism:** `266/266` locked stars fetched (`20,611` matched transits, `>=25` per star, `0` dropped pairs). Double-run determinism self-test passed with `max|dREML| = 0.00e+00`, `max|dCV| = 0.00e+00`, `max|dz_boot| = 0.00e+00` (pinned single-threaded float64 BLAS).
2. **Objective bug-fix disclosure (`06b`):** The first run of `06` used `scipy.linalg.cho_factor(S_1d, lower=True)[0]` without zeroing the upper triangle, corrupting simulated null datasets (`boot_lrt_q95 ~ 22-92`) and producing `z = -inf` at `LRT = 0`. Script `06b` fixed ONLY that Cholesky bug (`np.linalg.cholesky(S_1d + 1e-10*I)`) and added finite mid-p `z_mid` (while retaining exact `p_boot = (1 + #{>=})/(B+1)` for all exceedance counts), leaving ALL real-data REML fits, 61-pt profile curves, CV LPDs, and hierarchical models 100% untouched (old buggy columns are preserved alongside fixed columns in the parquet for auditability). After fixing Cholesky, null calibration across all three control pools is textbook-exact (`boot_lrt_q95 = 1.57–1.70`, `frac_zero = 48.7–50.8%`).
3. **EXACT LOCKED OVERALL VERDICT: `INCONCLUSIVE`** (we do NOT override the locked intersection–union rule!):
   - **Gate 1 (`G-GEOM`, `NEAR_MIRA`, `N=99`):** `PASS = False` (2 of 3 sub-criteria passed, 1 narrowly missed):
     - Stouffer `z_mid = +3.90` (`p = 4.74e-5 < 0.001` — PASS)
     - Population median `sigma_2D_sky / theta_R = 10.18%` (`95% CI [6.54%, 12.79%]` in `[2%, 15%]` — PASS)
     - Calibrated `p_boot < 0.05` count: `12/99 (12.1%)`, binomial `p = 0.00394` (`> 0.001` — FAIL; needs `>=14/99`)
     - Excluding `21` binary-like stars (`N=78`): Stouffer `z = +1.92` (`p = 0.0273`), `5/78 (6.4%)` at `p < 0.05`, `med sigma_2D/theta_R = 7.73%`.
     - Descriptive large-size slice (`theta_R >= 2.0 mas`): `N=37` all -> Stouffer `z = +6.05` (`p = 7.36e-10`), `9/37` (`p = 6.75e-5`), `med sig2D/thR = 13.41%`; excluding binary-like (`N=25`) -> Stouffer `z = +3.82` (`p = 6.69e-5`), `3/25`, `med sig2D/thR = 11.80%`.
     - Note also: visit-block permutation null median LRT (`0.208`) actually exceeded raw `NEAR_MIRA` median LRT (`0.122`), and 5-fold joint CV `dLPD(M3_SUM - M3_1D_AL)` median on all 99 `NEAR_MIRA` was `-0.002` (rising to `+0.87 / +1.51` on `CV(2D-1D)` only for `theta_R >= 2.0 mas`).
   - **Gate 2 (`G-MATCH`, `Arm A1-Primary`, `N=15` O-rich matched Mira pairs, pre-declared underpowered at `8–28%` power before unblinding):** `PASS = False`:
     - All 15 pairs (`col_span` = `2.10` Large vs `2.48` Small!): `7` Large > Small, `1` Small > Large, `7` ties at lower bound (`HL dlog10(sig2D) = +0.641`, Wx `p = 0.161`, sign `p = 0.070`; `HL dz = +0.534`, Wx `p = 0.0555`; `dLRT` Wx `p = 0.0687`).
     - Excluding binary-like pairs (`11` pairs): `6` vs `0` non-tied pairs, `HL dlog10(sig2D) = +0.836` (`Wx p = 0.03125`), `HL dz = +0.579` (`Wx p = 0.0195`).
     - **Compact Specificity (`61 RED_CEPHEID`, `med BP-RP = 3.03`):** `PASS = True` (`2/61 = 3.3%` at `p < 0.01`, CP95 upper `= 0.100 <= 0.20`; `4/61 = 6.6%` at `p < 0.05`).
   - **Gate 3 (`G-SCALE`, All-Star 61-pt Hierarchical Profile-REML, `N=163` Miras, ZERO outcome selection):** `PASS = True` on full cohort, **with a critical binary-exclusion sensitivity failure on `b_R`:**
     - `H1`: `gamma(log10 theta_R) = +1.151` (`95% CI [0.651, 1.635]`, `p = 2.18e-5`) — survives `col_span+G_span` (`+1.120`, `p = 2.93e-4`, while `col_span = -0.174`, `p = 0.10`), O-rich only (`+1.500`, `p = 1.03e-4`), excluding binary-like (`+0.790`, `p = 4.88e-8`), van Belle 99 proxy (`+0.846`, `p = 4.01e-5`), and all `205` LPVs (`+1.156`, `p = 2.58e-5`, `col_span = -0.227`, `p = 0.017`). In unsaturated 2MASS `Qflg in {A,B,C}` (`N=75`, removing large bright nearby Miras): `+0.464` (`95% CI [-0.008, +1.031]`, `p = 0.098`).
     - `H2` (mechanistic `R_PL` vs `plx_PL`): on all `163` Miras, `b_R = +2.447` (`p = 6.35e-7`) and `b_d = +0.878` (`p = 4.62e-3`). **HOWEVER**, excluding the `32` binary-like stars (`S4b`, `N=131`), `b_d` stays `+0.934` (`p = 0.018`), **while `b_R` collapses to `+0.605` (`95% CI [-0.670, +1.952]`, `p = 1.0`)!**
   - **Important sanity check disclosed transparently:** On the `163` Miras, not only `sigma_2D_sky` (`Spearman = +0.564`, `p = 4.8e-15`), also `jit_sum` (`+0.555`, `p = 1.6e-14`) and `A1_al` (`+0.343`, `p = 7.2e-6`) correlate positively with `theta_R` (whereas `col_span` correlates *negatively* with `sigma_2D_sky`, `rho = -0.174`, `p = 0.027`).

## Audit Questions (Be ruthless, concise, and independent — do NOT inspect any other referee's R2 output!)
1. **Protocol Integrity & Bug-Fix Audit:** Does the `06b` Cholesky bug fix preserve pre-registration validity? Check whether there are any hidden bugs in the hierarchical EIV likelihood (`fit_hierarchical_profile`), `p_mid` / Stouffer calculation, or `06_locked_p3_results.json`.
2. **Scientific Interpretation Audit:** What EXACTLY has been established vs. NOT established? Specifically:
   - Is the old pilot's `col_span` artifact hypothesis now cleanly refuted?
   - Why did `H1` (`gamma_theta = +0.79`, `p = 4.9e-8` excl binaries) and `NEAR vs FAR` (`MW p = 8.1e-10` excl binaries) show a huge effect while nested `M3_SUM vs M3_1D_AL` per-star CV (`-0.002`) and `S4b b_R` (`+0.605`, `p = 1.0`) did not?
   - What is the **honest, audit-safe DDRA ledger status** (`PROVISIONAL / INCONCLUSIVE` vs `DEAD-END` vs `CONFIRMED`)?
3. **Mandatory Verbatim Caveats:** Provide 4–6 concise verbatim caveat sentences that MUST appear in the final report and DDRA record.
"""

dossier_path = os.path.join(P3DIR, "07_r2_post_experiment_audit_dossier.md")
open(dossier_path, "w", encoding="utf-8").write(r2_dossier)

prompt_audit = (
    "You are a ruthless, strictly blind independent referee auditing a completed pre-registered "
    "Gaia DR4 astrophysics study. Do NOT read any file matching `*r2_audit*` (strict blindness). "
    "You may inspect files inside `p3_color_matched/` (`06_locked_p3_results.json`, `06_run_locked_color_matched_p3_analysis.py`, "
    "`06b_fix_bootstrap_cholesky_bug_and_recompute.py`, `P3_COLOR_MATCHED_PREREG_LOCK.json`) to verify code & numbers. "
    "Keep your report crisp, deeply quantitative, and brutally honest.\n\n" + r2_dossier
)

tmp_claude = os.path.join(SCRATCH, "p3_r2_audit_claude_opus.md")
tmp_codex = os.path.join(SCRATCH, "p3_r2_audit_chatgpt_gpt61.md")

def run_claude():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\.local\bin\claude.exe",
        "-p", "--no-session-persistence",
        "--tools", "Read,Glob,Grep",
        "--allowedTools", "Read,Glob,Grep",
        "--permission-mode", "dontAsk",
        "--model", "opus", "--effort", "high", "--output-format", "text",
    ]
    proc = subprocess.run(cmd, cwd=P3DIR, input=prompt_audit, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=420)
    open(tmp_claude, "w", encoding="utf-8", newline="\n").write(proc.stdout)
    return ("claude_opus", proc.returncode, len(proc.stdout), round(time.time() - t0, 1), proc.stderr[:200])

def run_codex():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=medium",
        "--sandbox", "read-only", "--skip-git-repo-check", "-C", P3DIR, "-o", tmp_codex, "-",
    ]
    proc = subprocess.run(cmd, input=prompt_audit, cwd=P3DIR, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=420)
    sz = os.path.getsize(tmp_codex) if os.path.exists(tmp_codex) else 0
    return ("chatgpt_gpt61", proc.returncode, sz, round(time.time() - t0, 1), proc.stderr[:200])

print("Launching STRICTLY BLIND R2 post-experiment dual audit (Claude Opus + ChatGPT gpt-6.1-sol)...", flush=True)
with ThreadPoolExecutor(max_workers=2) as ex:
    for res_t in [f.result() for f in [ex.submit(run_claude), ex.submit(run_codex)]]:
        print("DONE:", res_t, flush=True)

shutil.copy2(tmp_claude, os.path.join(P3DIR, "r2_audit_claude_opus.md"))
shutil.copy2(tmp_codex, os.path.join(P3DIR, "r2_audit_chatgpt_gpt61.md"))
print("Saved both blind R2 post-experiment audits!", flush=True)
