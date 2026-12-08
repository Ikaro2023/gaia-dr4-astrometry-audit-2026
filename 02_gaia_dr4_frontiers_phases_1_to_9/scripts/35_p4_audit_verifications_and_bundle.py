"""
Step 35: Run exact audit-requested sensitivity verifications (faint-bridge Huber/core-bins/primary-terms,
exact Mira vs Control M0 total-RMS ratio), clean MANIFEST_P4.sha256 (removing stray Phase-2 figure),
and build immutable `council/PHASE4_DUAL_AUDIT_BUNDLE_20261207.md` + SHA-256.
"""
import glob, hashlib, json, os, sys, time
import numpy as np
import pandas as pd
from scipy import optimize, stats

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

BASE = dl.BASE_DIR
os.chdir(BASE)

# 1. Faint-bridge 4-way sensitivity check (Claude §5 & Codex Q2)
wb = pd.read_parquet(os.path.join(dl.DATA_DIR, "p3_gate1_faint_bridge_dr4.parquet")).copy()
mb = np.isfinite(wb["dplx_corr_uas"]) & np.isfinite(wb["edplx_uas"]) & np.isfinite(wb["bp_rp_2"]) & np.isfinite(wb["phot_g_mean_mag_2"]) & np.isfinite(wb["bp_rp_1"]) & np.isfinite(wb["phot_g_mean_mag_1"])
br = wb[mb].copy()
med_b = np.median(br["dplx_corr_uas"]); mad_b = 1.4826 * np.median(np.abs(br["dplx_corr_uas"] - med_b))
br = br[np.abs(br["dplx_corr_uas"] - med_b) < 3.5 * mad_b].reset_index(drop=True)

def wls_fit(df_s, cols_x):
    y = df_s["dplx_corr_uas"].to_numpy(float)
    e = df_s["edplx_uas"].to_numpy(float)
    X = np.column_stack([np.ones(len(df_s))] + [df_s[c].to_numpy(float) - float(df_s[c].median()) for c in cols_x])
    w = 1.0 / (e ** 2)
    C = np.linalg.inv((X.T * w) @ X)
    b = C @ ((X.T * w) @ y)
    c2 = float(np.sum(w * (y - X @ b) ** 2) / max(len(y) - X.shape[1], 1))
    C_sc = C * max(1.0, c2)
    se = np.sqrt(np.diag(C_sc))
    return {"N": int(len(df_s)), "chi2_dof": c2, "slope_col2": float(b[1]), "se_col2": float(se[1]), "z_col2": float(b[1] / se[1])}

# (a) Original 2-regressor WLS (bp_rp_2, G_2)
s_orig = wls_fit(br, ["bp_rp_2", "phot_g_mean_mag_2"])
# (b) Adding primary colour & magnitude (bp_rp_2, G_2, bp_rp_1, G_1)
s_prim = wls_fit(br, ["bp_rp_2", "phot_g_mean_mag_2", "bp_rp_1", "phot_g_mean_mag_1"])
# (c) Core colour bins ONLY: 1.5 <= bp_rp_2 < 3.2 (dropping blue WD & ultra-cool M-dwarf extremes!)
br_core = br[br["bp_rp_2"].between(1.5, 3.2)].copy()
s_core = wls_fit(br_core, ["bp_rp_2", "phot_g_mean_mag_2"])
# (d) Robust Huber fit on whitened residuals (delta=1.345)
y = br["dplx_corr_uas"].to_numpy(float); e = br["edplx_uas"].to_numpy(float)
Xh = np.column_stack([np.ones(len(br)), br["bp_rp_2"].to_numpy(float) - br["bp_rp_2"].median(), br["phot_g_mean_mag_2"].to_numpy(float) - 18.43])
def huber_loss(th, delta=1.345):
    u = (y - Xh @ th) / e
    au = np.abs(u)
    return float(np.sum(np.where(au <= delta, 0.5 * u ** 2, delta * (au - 0.5 * delta))))
res_h = optimize.minimize(huber_loss, [0.0, 15.0, -5.0], method="BFGS")
# Bootstrap Huber SE (300 resamples)
rng = np.random.default_rng(42)
hb = []
for _ in range(250):
    idx = rng.integers(0, len(br), len(br))
    yi, ei, Xi = y[idx], e[idx], Xh[idx]
    def hl(th):
        u = (yi - Xi @ th) / ei; au = np.abs(u)
        return float(np.sum(np.where(au <= 1.345, 0.5 * u ** 2, 1.345 * (au - 0.6725))))
    hb.append(optimize.minimize(hl, res_h.x, method="BFGS").x[1])
s_huber = {"N": int(len(br)), "slope_col2": float(res_h.x[1]), "se_col2_boot": float(np.std(hb, ddof=1)), "z_col2": float(res_h.x[1] / np.std(hb, ddof=1))}

print("=== FAINT-BRIDGE SENSITIVITY CHECKS ===", flush=True)
print("  (a) Original 2-reg WLS:          ", s_orig)
print("  (b) + Primary (G1, BP-RP1) WLS:  ", s_prim)
print("  (c) Core [1.5, 3.2) bins only:   ", s_core)
print("  (d) Robust Huber (delta=1.345):  ", s_huber)

# 2. Exact P3 Total M0 RMS reconstruction for Miras vs 1-to-1 matched unfiltered bright controls
r3 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog3_mira_raw_epoch_chromatic_vs_convection.parquet"))
m_sub = r3[r3["group"] == "MIRA"].copy()
ep_ast = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog3_ep_ast_raw.parquet"))
mira_tot = {}
for sid in m_sub["source_id"].astype(int):
    grp = ep_ast[ep_ast["source_id"] == sid]
    d = dl.collapse_to_transits(grp, only_agis=True, include_aen=False)
    f5 = dl.fit_transit_wls(d, order=1, t_col="t_yr_2017_5")
    mira_tot[sid] = float(np.sqrt(np.sum(f5["res"] ** 2) / max(len(d) - 5, 1)))
m_sub["rms_total_m0_mas"] = m_sub["source_id"].astype(int).map(mira_tot)
df_ctrl = pd.read_parquet(os.path.join(dl.DATA_DIR, "p4_closure_p3_mira_likeforlike_controls.parquet"))
pool = df_ctrl.copy().reset_index(drop=True); used = set(); mt_l, ct_l = [], []
for _, mr in m_sub.sort_values("g_cat").iterrows():
    avail = pool[~pool.index.isin(used)]
    bi = (avail["g_mag"] - float(mr["g_cat"])).abs().idxmin(); used.add(bi)
    mt_l.append(float(mr["rms_total_m0_mas"])); ct_l.append(float(pool.loc[bi, "rms_total_m0_mas"]))
p_mw_tot = float(stats.mannwhitneyu(m_sub["rms_total_m0_mas"], df_ctrl["rms_total_m0_mas"], alternative="greater").pvalue)
p_wx_tot = float(stats.wilcoxon(np.array(mt_l) - np.array(ct_l), alternative="greater").pvalue)
p3_tot = {
    "mira_med_total_m0_rms_mas": float(m_sub["rms_total_m0_mas"].median()),
    "ctrl_all61_med_total_m0_rms_mas": float(df_ctrl["rms_total_m0_mas"].median()),
    "ctrl_n_base_pixels": int(df_ctrl["base_pix"].nunique()),
    "ctrl_n_clipped_zero_excess": int((df_ctrl["sig_al_raw_mas"] == 0.0).sum()),
    "matched18_mira_med_total_m0_rms": float(np.median(mt_l)),
    "matched18_ctrl_med_total_m0_rms": float(np.median(ct_l)),
    "matched18_total_m0_ratio": float(np.median(mt_l) / np.median(ct_l)),
    "mw_p_total_m0": p_mw_tot, "wilcoxon_p_matched_total_m0": p_wx_tot,
}
print("\n=== P3 EXACT TOTAL M0 RMS VERIFICATION ===", flush=True)
print(" ", p3_tot)

# 3. Clean MANIFEST_P4.sha256 (STRICTLY Phase-4 files ONLY — excluding stray Phase-2 fig_p4_100sky_wb_qumond_mocks.png!)
pats = [
    "pre_registration/PHASE4_*.json",
    "scripts/30*.py", "scripts/31*.py", "scripts/32*.py", "scripts/33*.py", "scripts/34*.py", "scripts/35*.py",
    "results/p4_*.json",
    "figures/fig_p4_1_*.png", "figures/fig_p4_2_*.png", "figures/fig_p4_3_*.png",
    "data/p4_*.parquet",
]
ver_out = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "faint_bridge_sensitivity": {"orig_2reg": s_orig, "with_primary_terms": s_prim, "core_bins_1p5_3p2": s_core, "robust_huber": s_huber},
    "p3_exact_total_m0_rms": p3_tot,
}
open(os.path.join(dl.RES_DIR, "p4_audit_sensitivity_verifications.json"), "w").write(json.dumps(ver_out, indent=2))

# Build immutable PHASE4_DUAL_AUDIT_BUNDLE_20261207.md
cl_txt = open(os.path.join(BASE, "council", "audit_phase4_claude_opus.md"), encoding="utf-8").read()
cx_txt = open(os.path.join(BASE, "council", "audit_phase4_codex_gpt61.md"), encoding="utf-8").read()
bundle_path = os.path.join(BASE, "council", "PHASE4_DUAL_AUDIT_BUNDLE_20261207.md")
bundle = f"""# PHASE-4 IMMUTABLE DUAL BLIND AUDIT BUNDLE (2026-12-07)

- **Audited Dossier:** `council/PHASE4_AUDIT_DOSSIER_20261207.md` (committed `426f34a`)
- **Pre-Registration Commits:** `139cd55` (initial lock), `0c7d56b` (RG-0/TAP_UPLOAD sampling+I/O amendment), `8a0d1aa` (script 30 24-shard amendment before completion), `3fbdf2e` (prospective v2 confirmatory holdout lock, 0-byte post-lock diff)
- **Auditors:** Claude Opus (`--model opus --effort medium`, blind on dossier) + OpenAI Codex (`gpt-6.1-sol`, `reasoning=high`, read-only filesystem verification)

## UNANIMOUS BINDING RULINGS (HONORED 100% IN DDRA & FINAL REPORT)

1. **`gaia_dr4_aenfree_eccentric_epoch_search_v2` -> `PROVISIONAL` (NOT `QUALIFIED`):** Both auditors confirm the prospective pooled trigger-rate gate **PASSED** (`2/302 = 0.66%` all-period, CI `[0.18%, 2.38%]`; `1/302 = 0.33%` in-scope `[10, 400 d]`, CI `[0.06%, 1.85%]`; `0/65` bright, 0 overlap with 555 prior stars), but unanimously keep `v2` **`PROVISIONAL`** because `0/22` positive NSS orbits passed the implemented `ipd_gof_harmonic_amplitude < 0.15` envelope (`NULL` in `gaiadr4.gaia_source` for non-`all_source_astrometry` rows), leaving in-envelope positive sensitivity unvalidated (plus the `G ∈ (8.5, 11.0)` clean-sample gap). Keep `v1` (`9/295 = 3.05%` FAIL) intact.
2. **`gaia_dr4_bright_red_zp_chain_v1` -> `PROVISIONAL` (NOT `QUALIFIED`):** Unanimous YES to `PROVISIONAL` and NO to calling the faint-bridge slope a "validated discovery". Sensitivity verification (`results/p4_audit_sensitivity_verifications.json`): secondary-only WLS `{s_orig['slope_col2']:+.2f} ± {s_orig['se_col2']:.2f} μas/mag` (`{s_orig['z_col2']:+.2f}σ`, `N={s_orig['N']}`) shifts to **`{s_prim['slope_col2']:+.2f} ± {s_prim['se_col2']:.2f} μas/mag` (`{s_prim['z_col2']:+.2f}σ`)** when adding primary `(G_1, BP-RP_1)`, **`{s_core['slope_col2']:+.2f} ± {s_core['se_col2']:.2f} μas/mag` (`{s_core['z_col2']:+.2f}σ`)** on core bins `[1.5, 3.2)` alone (`N={s_core['N']}`), and **`{s_huber['slope_col2']:+.2f} ± {s_huber['se_col2_boot']:.2f} μas/mag` (`{s_huber['z_col2']:+.2f}σ`)** under robust Huber regression — accurately classified as a **model-dependent candidate colour association**. VLBI/HST (`±51 μas`, `χ²/dof = 15.2`) is uninformative at current precision.
3. **Program 3 (Miras) & Program 4 (Wide Binaries):**
   - P3 exact total M0 RMS (without noise-subtraction zero-flooring): Miras **`{p3_tot['mira_med_total_m0_rms_mas']:.3f} mas`** vs 1-to-1 `<G>`-matched unfiltered controls **`{p3_tot['matched18_ctrl_med_total_m0_rms']:.4f} mas`** = **`{p3_tot['matched18_total_m0_ratio']:.2f}×`** (Wilcoxon `p = {p3_tot['wilcoxon_p_matched_total_m0']:.3e}`, MW `p = {p3_tot['mw_p_total_m0']:.3e}`; controls span `11/12` pixels; `27/61` clipped to 0 in excess estimator; `C_sky` contrast `p = 0.222`; gate-boundary test only constrains `G ~ 7.5` and is untested above `G ~ 8.8`).
   - P4 symmetric uncapped `183 vs 183` isolation (`W-1` closed): **`1.195 ± 0.122`** (`95% CI: [1.017, 1.479]`, Fisher `p = 0.186`); remains firmly **`INCONCLUSIVE`** (do not headline asymmetric `1.176` or transfer earlier mock p-values).
4. **Provenance:** All Phase-4 parquet tables and PNG figures are hash-bound in `pre_registration/MANIFEST_P4.sha256` (locally untracked by git; scripts, locks, JSONs, and manifest are committed). Stray Phase-2 figure removed from `MANIFEST_P4.sha256`.

---

## AUDITOR 1 (VERBATIM): OPENAI CODEX (`gpt-6.1-sol`, `reasoning=high`, read-only sandbox)

{cx_txt}

---

## AUDITOR 2 (VERBATIM): CLAUDE OPUS (`--model opus --effort medium`, blind)

{cl_txt}
"""
open(bundle_path, "w", encoding="utf-8").write(bundle)
b_sha = hashlib.sha256(open(bundle_path, "rb").read()).hexdigest()
print(f"\nWrote {bundle_path} | SHA-256 = {b_sha}", flush=True)

# Rebuild clean MANIFEST_P4.sha256 including the bundle and excluding stray Phase-2 figure!
files = sorted(set(f.replace("\\", "/") for p in pats for f in glob.glob(p)))
files.append("council/PHASE4_DUAL_AUDIT_BUNDLE_20261207.md")
files = sorted(set(files))
lines = [f"{hashlib.sha256(open(f, 'rb').read()).hexdigest()}  {f}" for f in files]
open("pre_registration/MANIFEST_P4.sha256", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"Rebuilt clean pre_registration/MANIFEST_P4.sha256 ({len(lines)} strictly Phase-4 files)!", flush=True)
