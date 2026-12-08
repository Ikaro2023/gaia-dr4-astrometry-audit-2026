"""
Step 19: Build Immutable Phase-2 Dual-Auditor & Empirical Remediation Bundle
(`council/PHASE2_DUAL_AUDIT_BUNDLE_20261207.md`), compute exact SHA-256 hashes,
execute strictly governed DDRA ledger writeback (unanimous PROVISIONAL retention for both
methods + unanimously warranted, strictly scoped DEAD-38), verify the full SHA-256 chain
via `python -B -m ddra feedback verify`, and save `results/ddra_phase2_writeback_receipt.json`.
"""
import hashlib
import json
import os
import subprocess
import sys
import time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
RES = os.path.join(BASE, "results")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

dr4_lib_path = os.path.join(BASE, "scripts", "dr4_lib.py")
dr4_lib_sha = hashlib.sha256(open(dr4_lib_path, "rb").read()).hexdigest()

dossier_txt = open(os.path.join(COUNCIL, "PHASE2_AUDIT_DOSSIER_20261207.md"), "r", encoding="utf-8").read()
claude_txt = open(os.path.join(COUNCIL, "audit_phase2_claude_opus.md"), "r", encoding="utf-8").read()
codex_txt = open(os.path.join(COUNCIL, "audit_phase2_codex_gpt61.md"), "r", encoding="utf-8").read()
rem = json.load(open(os.path.join(RES, "phase2_audit_remediations.json"), "r", encoding="utf-8"))

bundle_path = os.path.join(COUNCIL, "PHASE2_DUAL_AUDIT_BUNDLE_20261207.md")
bundle_text = f"""# Gaia DR4 Frontiers Phase-2 (Programs 1–4) — Immutable Dual-Auditor & Empirical Remediation Bundle

- **Date (UTC):** {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
- **Workspace:** `{BASE}`
- **Current `dr4_lib.py` SHA-256:** `{dr4_lib_sha}` (I/O optimization only: `block_size=256KB`, `use_threads=False`; zero astrometric-math edits relative to Phase-1; version drift explicitly documented per Codex P1).
- **Blind Independent Auditors (Run in Parallel via `scripts/17_run_phase2_blind_council.py`):**
  1. **Claude Opus** (`--model opus --effort high --tools ""`, 20,504 bytes, 414.8 s, dossier-only blind review)
  2. **OpenAI Codex** (`gpt-6.1-sol`, `model_reasoning_effort=high`, 17,612 bytes, 337.5 s, read-only code+parquet+ESA-doc blind review)
- **Strict Unanimous Governance Applied:**
  - `gaia_dr4_kepler_closure_and_epoch_veto_v1`: **REMAINS `PROVISIONAL`** (both auditors unanimous). `Veto_Blend` retired immediately as **`DEAD-38`**.
  - `gaia_dr4_parallax_bias_and_alias_veto_v1`: **REMAINS `PROVISIONAL`** (both auditors unanimous).
  - **`DEAD-38`** (`IPD multi-peak >10% + sep < 0.35" standalone contamination veto on resolved PAIR_M1 visual binaries`): **RECORDED** (unanimously warranted, strictly scoped to resolved `PAIR_M1` pairs; does NOT ban IPD flags on unresolved photocenters).
  - **Technical Erratum (NOT added as `DEAD-39` per Claude's registry-hygiene ruling):** Omitting the joint position-velocity `sqrt(s/a)` factor in projected wide-binary templates biases control medians high by ~12% and drives `m_scale` into its lower bound; fixed via exact 3D projection `v_tilde = v_2D * sqrt(s_2D)`.

---

## PART A — COMPLETE PHASE-2 EMPIRICAL P0/P1 REMEDIATION LOG (`scripts/18` & `18b`)

### R1 (Program 1 — Bright-Star ZP & Truly External Fixed-ZP H0)
- **DR4 Bitmask `95` Resolved (Codex ESA doc check + local check):** All 896 WB primaries and secondaries have `astrometric_params = 95`, which is the standard Gaia DR4 6-parameter AGIS solution (DR4 drops the DR3 5p/6p split).
- **Colour-Domain Overlap Quantified:** WB SH0ES box (`N=182` untrimmed) has `med BP-RP = 1.139`, `max BP-RP = 1.811`. Core65 SH0ES Cepheids span `[0.92, 2.42]` (`med = 1.419`): **`89.2%` sit at `<= 1.81` and `95.4%` at `<= 2.00`** (only 3/65 exceed `2.00`).
- **QSO G-Bin Homogeneity:** `chi2 = 4.49` on `3 dof` (`p = 0.213`) — no significant bump at `G = 18.5–19.5`.
- **Open Clusters (Probe 1C) Dropped as Quantitative ZP Calibrator** (`chi2/dof = 13–78`).
- **Truly External (Fixed-ZP, ZERO Cepheid ZP Fitting!) MW-Anchor-Rescaled H0 (propagating `+-6.0 uas` unmeasured faint-anchor bridge systematic + `~0.90 km/s/Mpc` external ladder floor):**
  - Core65 Box (`zp = -8.65 +- 3.59 stat`, zero bridge): `H0_MW = 72.71 +- 0.65` (full ladder `+-1.11`).
  - Core65 Box **with `+-6.0 uas` faint-bridge systematic (`+-6.99 uas` total)**: **`H0_MW = 72.71 +- 1.09` (full ladder `+-1.41`)**.
  - **Colour-Domain-Restricted Core65 (`BP-RP <= 2.0`, `N=62`, ZERO extrapolation)**: **`H0_MW = 72.73 +- 1.08` (full ladder `+-1.41`)**.
  - **Red K-Giant WB Bin (`1.3–2.0`, `zp = -17.31 +- 8.28 uas` incl. bridge)**: **`H0_MW = 71.45 +- 1.28` (full ladder `+-1.56`)**.
  - Prior-informed joint fit (`72.52 +- 0.57` MW-only) explicitly relabeled from "External" to **"Prior-Informed Joint MW-Anchor Rescaling"**.
  - Agreement with SH0ES free-ZP including `+-6 uas` bridge: Box vs Core65 `z = +0.41s` (All71 `+0.85s`); K-giant red bin vs Core65 `z = -0.55s` (non-falsifying compatibility, conditional on unmeasured faint transfer `z_F - z_Q`).

### R2 (Program 2 — DDRA R2 Qualification Audit & 100k-MC / Baseline Lift)
- **Code Discrepancies Acknowledged (Codex P0 catches):** (1) `13_prog2:85` called `include_aen=True` on split-half calibration (so Part 2A does NOT yet qualify an AEN-free error model); (2) `fast_orbit_veto_scan` ran a 120-period circular scan with `5 ln(n)` and no eccentric refinement; (3) `van Maanen 2` power curve used a surrogate scan law rather than actual vMa2 transits; (4) `13b` carried hard-coded Part 2A/2B summaries rather than loading retained per-star/per-trial tables; (5) H2 covered `6/12` base pixels vs `12/12` in H1, and `H1` (`m2 >= 1.8`) vs `H2` (`0.5–1.5`) labels are endogenous to `PAIR_M1` accelerations (`parallax` alone gives `AUROC = 0.905`).
- **100,000-Draw MC Verification (`P2-P1-4`):** Recomputing `Kepler_2x_MC` with `N_MC = 100,000` draws gives **identical counts to the single star**: `H1 = 38/47 (80.9%)`, `H2 = 27/250 (10.8%)`, Fisher `p = 4.987e-22`.
- **Trivial Acceleration-S/N Baseline Lift (`P2-P1-6`):** `AUROC(gamma_K) = 0.812`, `AUROC(rad_vec_angle) = 0.798`, `AUROC(trivial_accel_SNR) = 0.760`. At matched `10.8%` H2 trigger rate, trivial accel-S/N triggers only `29.8%` of H1 vs `80.9%` for `Kepler_2x_MC` (`+51.1` pp lift!).
- **Wilson 95% CIs on Proxy-Group Trigger Rates:** `Dyn_OR`: H1 `[67.5, 89.6]%`, H2 `[8.9, 17.1]%`; `Dyn_AND`: H1 `[45.3, 72.4]%`, H2 `[4.9, 11.6]%`. `Blend` reverse-direction Fisher `p (H2 > H1) = 1.328e-4` (`64.0%` vs `34.0%`).
- **Governance Decision:** Unanimously keep `gaia_dr4_kepler_closure_and_epoch_veto_v1` at **`PROVISIONAL`**; retire `Veto_Blend` as **`DEAD-38`**.

### R3 (Program 3 — Mira Raw-Epoch Chromaticity, Partial Spearman Collapse, & `M K M^T` Forward Injections)
- **Minimum Lag Verified (`P3-P0-2`):** `min(dt) = 1.000 d` across all `<75 d` pairs — ZERO `106.5-min` FoV-pair contamination.
- **Nested F-Test & Adjusted R² (`P3-P0-1`):** `M1` vs `M0` is statistically significant, NOT pure overfitting:
  - `18 Miras`: weighted `med R^2_w = 21.9%`, **`med Adj-R^2 = 16.5%`**, `F`-test `p < 0.05` on `12/18` stars (`med p = 0.0163`).
  - `12 Cepheids`: `med R^2_w = 36.0%`, **`med Adj-R^2 = 33.1%`**, `F`-test `p < 0.05` on `12/12` stars (`med p = 3.01e-6`).
  - **63.8% Reconciliation (`P3-P1-4`):** Ratio-of-medians (`0.047 -> 0.034`) = `46.4%`, whereas median-of-per-star-ratios = `63.8%`.
- **Brightness-Confound Collapse of 2D Scaling (`P3-P1-2`):** Raw `Spearman(theta_K, sig_2D) = +0.507 (p = 0.032)` on 18 Miras **collapses to `rho = +0.104 (p = 0.690)` controlling for `<G>`** (`rho = +0.135, p = 0.632` controlling for `<G>, dG, N_tr`)! `BIG_SRV` (missing `EpochPhotometry`) dropped from all comparisons.
- **200-Trial `M K M^T` Forward Injections through Exact `M1 + 180-deg Scan-Flip`:**
  - White noise (`0.60 mas`): `mean med_C_sky(<75 d) = -0.0035`, `q95 = +0.0204 mas^2` (`0/200 >= 0.0458`); multi-lag bias near zero (`-0.0008..-0.0028`).
  - Red sky-fixed OU (`tau = 60 d, sigma_1D = 0.45 mas`, true `0.2025 mas^2`): heavily attenuated by `M1` to `+0.0283 mas^2`, reproducing the negative long-lag overshoot (`lag 1–40d: +0.0368, 40–100d: +0.0084, 100–220d: -0.0072, 220–500d: -0.0142, >500d: -0.0031`), proving the observed negative long-lag crossing is a `M K M^T` fit artefact!
- **Downgraded Honest Conclusion:** Sky-fixed convective jitter is **NOT statistically detected** (`p_Wilcoxon = 0.091`, Mira vs Cepheid `p = 0.626`), the `6.0%` ratio is NOT a calibrated Chiavassa+2018 confirmation, and the raw `theta_K` correlation is confounded by `<G>`.

### R4 (Program 4 — Bug-Free Identical-Grid Mocks, True 2D Vector Triple Kicks, & Mass-Prior Degeneracy Collapse)
- **Corrected Selected-Sample Triple Survivor Fraction (Codex P0):** `f_0 * s / (f_0 * s + 1 - f_0)` gives **`9.89%` (ctrl), `8.92%` (mid), `7.89%` (wide)** (not parent-population `7.14% / 6.36% / 5.57%`).
- **Audited Primary Differential Ladder vs `Newton (3–10 a_0)` (`P4-P0-3`):**
  - `DEEP (<0.30) / Newt(3–10) = 1.082 +- 0.099` (`+0.83s` vs Newton `1.000`, `-0.51s` vs QUMOND `1.132`).
  - `MOND Trans (0.3–1.0) / Newt(3–10) = 1.081 +- 0.134` (`+0.60s` / `-0.15s`). **100% non-diagnostic!**
- **Bug-Free 500 Mocks on Unified Grid (`gamma in {{0.4..2.2}}`, Identical Optimizer, Own QUMOND `gamma` Pool, Exact Chance Scaling, & TRUE 2D Vector Triple Kicks with Random Angle `phi ~ U(0, 2pi)` at `8.5%` Selected-Sample Fraction):**
  - Free `m_s` observed `dlnL = +3.26` (`Newton: gam=1.2, ms=0.951`; `QUMOND: gam=1.4, ms=0.877`).
  - `200` Pure Newton mocks: `med = -5.40` (`95% [-12.71, +0.95]`), `P(>= +3.26) = 0.0100`.
  - `100` Newton + `8.5%` True 2D-Vector-Triple mocks: `med = -2.94` (`95% [-10.17, +3.34]`), `P(>= +3.26) = 0.0396`.
  - `200` QUMOND+EFE mocks (own `gam=1.4`): `med = +7.00` (`95% [-1.57, +16.74]`), `P(<= +3.26) = 0.1940`.
  - Test power at `alpha = 0.05`: `95.0%` vs Pure Newton, `84.5%` vs Realistic Newton + Vector-Triples.
  - **CRITICAL MASS-PRIOR COLLAPSE (`P4-P1-1`):** Imposing a realistic Gaussian mass-scale prior `m_s ~ N(1.0, 0.05)` collapses `dlnL` from `+3.26` -> **`+0.67`** (`Newton: ms=0.950`, `QUMOND: ms=0.928`), well inside BOTH Newtonian+Triples and QUMOND nulls!
- **Honest Conclusion:** Neither Newton+Triples nor QUMOND+EFE is excluded; the `4B` single-shard `90"` isolation check does NOT establish full-catalog `G<21` isolation, and El-Badry DR3->DR4 selection + separation-dependent `gamma(s)` + mass calibration remain required for a decisive gravity test.

---

## PART B — FULL PHASE-2 AUDIT DOSSIER SUBMITTED BLINDLY

{dossier_txt}

---

## PART C — VERBATIM BLIND AUDIT #1: CLAUDE OPUS (`--model opus --effort high`)

{claude_txt}

---

## PART D — VERBATIM BLIND AUDIT #2: OPENAI CODEX (`gpt-6.1-sol`, `high`)

{codex_txt}
"""

with open(bundle_path, "w", encoding="utf-8") as f:
    f.write(bundle_text)
bundle_sha = hashlib.sha256(bundle_text.encode("utf-8")).hexdigest()
print(f"Wrote immutable Phase-2 dual-audit bundle: {bundle_path} ({len(bundle_text)} bytes)")
print(f"Bundle SHA-256: {bundle_sha}")

with open(LEDGER, "r", encoding="utf-8") as f:
    prev_lines = [json.loads(l) for l in f if l.strip()]
prev_seq = prev_lines[-1]["seq"]
head_sha = prev_lines[-1]["entry_sha"]
print(f"Live DDRA ledger head before writeback: seq={prev_seq}, sha={head_sha}")


def run_ddra(args):
    cmd = [sys.executable, "-B", "-m", "ddra"] + args
    print("\n>>> RUNNING:", " ".join(args[:4]), "...")
    r = subprocess.run(cmd, cwd=DDRA_ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout.strip())
    if r.stderr.strip():
        print("STDERR:", r.stderr.strip())
    if r.returncode != 0:
        raise RuntimeError(f"DDRA command failed (rc={r.returncode}): {args[:4]}")
    return r.stdout.strip()


def refresh_head():
    with open(LEDGER, "r", encoding="utf-8") as f:
        return json.loads([l for l in f if l.strip()][-1])["entry_sha"]


# 1. Phase-2 DEV feedback on gaia_dr4_kepler_closure_and_epoch_veto_v1 (REMAINS PROVISIONAL per unanimous audit!)
m_p2 = {
    "dr4_lib_sha256": dr4_lib_sha,
    "split_half_clean_n": 100,
    "split_half_clean_std_z": 0.987,
    "split_half_include_aen_caveat": True,
    "inject_null_n": 600,
    "inject_fpr_dbic_gt10": 0.0,
    "inject_exec_note": "120_circular_periods_5lnN_no_ecc_refinement",
    "pairm1_holdout_dev_overlap": 0,
    "pairm1_h1_n": 47,
    "pairm1_h2_n": 250,
    "pairm1_kepler_2x_100k_mc_h1": 38,
    "pairm1_kepler_2x_100k_mc_h2": 27,
    "pairm1_kepler_2x_fisher_p": 4.987e-22,
    "pairm1_geom_h1": 28,
    "pairm1_geom_h2": 23,
    "pairm1_dyn_or_h1_rate": 38 / 47,
    "pairm1_dyn_or_h2_rate": 31 / 250,
    "pairm1_trivial_accel_snr_h1_at_10p8": 0.298,
    "pairm1_blend_h1_rate": 16 / 47,
    "pairm1_blend_h2_rate": 160 / 250,
    "pairm1_blend_rev_fisher_p": 1.328e-4,
    "auditors_governance_verdict": "REMAIN_PROVISIONAL_RETIRE_BLEND",
}
fm_p2 = (
    "Remains PROVISIONAL per unanimous Claude Opus + Codex audit. 100k-MC Kepler_2x (80.9% H1 vs 10.8% H2, "
    "p=5.0e-22, +51.1pp lift over accel-SNR) and Geom (59.6% vs 9.2%) strongly separate proxy groups while "
    "Blend failed (64% H2 vs 34% H1 -> retired as DEAD-38). Blocking gates: (1) 13_prog2:85 used include_aen=True; "
    "(2) injection used 120-period circular 5ln(n) scan without eccentric refinement; (3) H1/H2 labels are "
    "endogenous to PAIR_M1 accelerations; (4) removing Blend post-holdout requires a fresh locked evaluation."
)
assert len(fm_p2) < 590, f"fm_p2 len={len(fm_p2)}"

run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_kepler_closure_and_epoch_veto_v1",
    "--experiment-id", "gaia_dr4_frontiers_p2_20261207_r2_audit_dev",
    "--domain", "astro_cosmology",
    "--split", "dev",
    "--disposition", "DEVELOPMENT_REVIEW",
    "--reward", "0.65",
    "--metrics-json", json.dumps(m_p2),
    "--beats-baseline",
    "--author", "Gemini",
    "--auditor", "Claude_Opus_high+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", bundle_sha,
    "--audit-artifact-ref", bundle_path,
    "--failure-mechanism", fm_p2,
    "--lesson", (
        "Retire IPD blend cut on resolved PAIR_M1 (DEAD-38). Qualification requires AEN-free split/time-block "
        "calibration (N>=30 bright), production-identical eccentric+t5+blend null scans, externally adjudicated "
        "truth labels (ORB6/SB2/HGCA), and one frozen composite pre-registered under git before holdout."
    ),
    "--ledger-chain-head", head_sha,
])
head_sha = refresh_head()

# 2. Phase-2 DEV feedback on gaia_dr4_parallax_bias_and_alias_veto_v1 (REMAINS PROVISIONAL per unanimous audit!)
m_p1 = {
    "qso_n": 5104,
    "qso_corr_wmean_uas": 8.79,
    "qso_corr_se_uas": 3.00,
    "qso_gbin_chi2_dof3": 4.49,
    "qso_gbin_p": 0.213,
    "wb_clean_n": 896,
    "wb_shoes_box_n": 174,
    "wb_shoes_box_max_bprp": 1.811,
    "wb_shoes_box_dplx_uas": -0.14,
    "wb_shoes_box_se_uas": 1.97,
    "wb_kgiant_1p3_2p0_dplx_uas": 8.52,
    "wb_kgiant_1p3_2p0_se_uas": 4.85,
    "dr4_astrometric_params_standard": 95,
    "core65_frac_bprp_le_2p0": 0.954,
    "zp_off_pred_box_uas": -8.65,
    "zp_off_pred_box_se_stat_uas": 3.59,
    "zp_off_pred_box_se_with_6uas_bridge": 6.99,
    "h0_truly_external_core65_box": 72.71,
    "h0_truly_external_core65_mw_se": 1.09,
    "h0_truly_external_core65_full_ladder_se": 1.41,
    "h0_truly_external_bprp_le2p0": 72.73,
    "h0_truly_external_kgiant_bracket": 71.45,
    "h0_prior_informed_joint_core65": 72.52,
    "oc_probe_rejected_chi2_dof": "13-78",
    "auditors_governance_verdict": "REMAIN_PROVISIONAL",
}
fm_p1 = (
    "Remains PROVISIONAL per unanimous Claude Opus + Codex audit. 5,104 QSOs (+8.79+/-3.00 uas) + 896 WBs "
    "(-0.14+/-1.97 uas; K-giant 1.3-2.0 bin +8.52+/-4.85) give truly external fixed-ZP H0=72.71+/-1.09 MW "
    "(+/-1.41 full ladder, incl. +/-6 uas unmeasured faint-bridge sys; BP-RP<=2.0 72.73; K-giant bracket 71.45). "
    "Open Clusters rejected (chi2/dof=13-78); astrometric_params=95 confirmed as standard DR4 6p AGIS. "
    "Missing gates: measured QSO-to-WB faint bridge, BP-RP>2.0 calibrators, spatial covariance, alias holdout."
)
assert len(fm_p1) < 590, f"fm_p1 len={len(fm_p1)}"

run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_parallax_bias_and_alias_veto_v1",
    "--experiment-id", "gaia_dr4_frontiers_p2_20261207_bright_zp_dev",
    "--domain", "astro_cosmology",
    "--split", "dev",
    "--disposition", "DEVELOPMENT_REVIEW",
    "--reward", "0.72",
    "--metrics-json", json.dumps(m_p1),
    "--beats-baseline",
    "--author", "Gemini",
    "--auditor", "Claude_Opus_high+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", bundle_sha,
    "--audit-artifact-ref", bundle_path,
    "--failure-mechanism", fm_p1,
    "--lesson", (
        "Never equate prior-informed joint ZP fits with truly external fixed-ZP H0; always propagate the "
        "unmeasured QSO-to-secondary faint transfer systematic (+/-6 uas) and colour-domain boundary (BP-RP<=1.81 "
        "in WB calibrators), drop high-chi2/dof open clusters as ZP calibrators, and report full ladder SE."
    ),
    "--ledger-chain-head", head_sha,
])

# 3. Record unanimously warranted, strictly scoped DEAD-38!
de38_mech = (
    "Using sep < 0.35 arcsec AND ipd_frac_multi_peak > 10% as a standalone contamination/anomaly veto on "
    "resolved Gaia DR4 PAIR_M1 visual binaries is structurally confounded because normal resolved close pairs "
    "naturally produce multi-peak IPD signals. On 297 unseen 100%-sky PAIR_M1 pairs (zero dev overlap), it "
    "triggered on 160/250 (64.0%) of normal-mass proxy controls (H2: 0.5-1.5 M_sun) vs only 16/47 (34.0%) of "
    "high-mass anomalous proxy pairs (H1: m2>=1.8 M_sun; reverse Fisher p=1.33e-4), inflating OR-composite H2 rate to 73.6%."
)
assert len(de38_mech) < 590, f"de38_mech len={len(de38_mech)}"

run_ddra([
    "feedback", "record-dead-end",
    "--dead-end-id", "DEAD-38",
    "--title", "Standalone IPD Multi-Peak (>10%) + sep < 0.35 arcsec Blend Veto on Resolved PAIR_M1 Pairs",
    "--domain", "astro_cosmology",
    "--failure-mechanism", de38_mech,
    "--evidence", (
        "gaia_dr4_frontiers_20261207/scripts/13b + 15b + 18b (prog2c_pairm1_holdout_h1/h2.parquet, N=47 H1 vs "
        "N=250 H2, zero overlap with 256 dev IDs); unanimously warranted & scoped by Claude Opus + Codex."
    ),
    "--firewall", (
        "Do NOT apply sep<0.35 arcsec & ipd_frac_multi_peak>10% as a contamination veto on resolved PAIR_M1 "
        "visual binaries (keep IPD blend checks strictly for unresolved single-source photocenter solutions)."
    ),
    "--related-method", "gaia_dr4_kepler_closure_and_epoch_veto_v1",
])

# 4. Verify entire SHA-256 hash chain!
verify_out = run_ddra(["feedback", "verify"])

with open(LEDGER, "r", encoding="utf-8") as f:
    final_lines = [json.loads(l) for l in f if l.strip()]

receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "dr4_lib_sha256": dr4_lib_sha,
    "audit_bundle_path": bundle_path,
    "audit_bundle_sha256": bundle_sha,
    "prev_ledger_seq": prev_seq,
    "prev_ledger_head": prev_lines[-1]["entry_sha"],
    "new_ledger_seq": final_lines[-1]["seq"],
    "new_ledger_head": final_lines[-1]["entry_sha"],
    "total_entries": len(final_lines),
    "entries_added_seq": [e["seq"] for e in final_lines if e["seq"] > prev_seq],
    "dead_ends_added": ["DEAD-38"],
    "errata_documented_not_dead_end": ["approx_wide_binary_vtilde_omitting_sqrt_s_over_a"],
    "verify_output": verify_out,
}
rec_path = os.path.join(RES, "ddra_phase2_writeback_receipt.json")
with open(rec_path, "w", encoding="utf-8") as f:
    json.dump(receipt, f, indent=2)

print(f"\nSAVED PHASE-2 CRYPTOGRAPHIC RECEIPT -> {rec_path}")
print(f"NEW LEDGER HEAD: seq={receipt['new_ledger_seq']}, sha={receipt['new_ledger_head']}")
