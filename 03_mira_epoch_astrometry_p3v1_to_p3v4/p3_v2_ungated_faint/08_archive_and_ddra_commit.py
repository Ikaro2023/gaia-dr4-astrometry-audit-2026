"""
08_archive_and_ddra_commit.py
1. Writes SHA-256 manifest (MANIFEST_P3_V2_UNGATED.sha256) and immutable dual-audit bundle
   (P3_V2_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md) containing BOTH verbatim R2 referee reports
   (Claude Opus & ChatGPT gpt-6.1-sol) plus post-audit star-clustered & CI-bracketing verification.
2. Commits the unanimously audited Option B verdict (`NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED`,
   `gaia_dr4_p3v2_ungated_unsat_mira_v1`) to the DDRA cryptographic ledger with ZERO overrides
   and verifies `ddra feedback verify` -> passed: true, issues: [].
"""
import hashlib, json, os, pathlib, subprocess, sys, time

OUT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()

manifest_files = [
    "P3_V2_UNGATED_PREREG_LOCK.json",
    "02_ungated_blind_metadata.parquet",
    "04_ungated_merged_transits.parquet",
    "05_run_locked_p3v2_ungated_analysis.py",
    "05_per_star_ungated.parquet",
    "05_profiles_61pt.npz",
    "05_boot_lrts_155x100.npz",
    "05_locked_p3v2_results.json",
    "05h_post_unblinding_mechanistic_diagnostics.json",
    "07b_post_audit_verification.json",
    "fig_p3v2_ungated_audit.png",
]
m_lines = [f"{sha256(OUT / fn)}  {fn}" for fn in manifest_files]
m_path = OUT / "MANIFEST_P3_V2_UNGATED.sha256"
m_path.write_text("\n".join(m_lines) + "\n", encoding="utf-8")

lock_sha = sha256(OUT / "P3_V2_UNGATED_PREREG_LOCK.json")
bundle_txt = f"""# IMMUTABLE DUAL AUDIT BUNDLE: Gaia DR4 P3-v2 Strictly Ungated & 2MASS-Unsaturated O-Rich Mira Study (2026-12-08)

- **UTC:** {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
- **Strictly Classical:** Yes (zero quantum framing).
- **Pre-Unblinding Lock SHA-256:** `{lock_sha}`
- **Binding Governance Decision (ZERO OVERRIDES — 100% Unanimous Claude Opus + ChatGPT `gpt-6.1-sol`):**
  - **Locked Protocol Verdict:** **`NEGATIVE_NO_UNGATED_2D_SIGNAL`** (narrowly scoped to the locked transit-level 7p+nuisance 2D sky-GP protocol on `G >= 11`, `K_qflg == 'A'`, `theta_R <= 1.35 mas` O-rich DR4 Miras; note XL median CV margin `-0.0001 <= 0` was effectively zero).
  - **DDRA Ledger Classification (Unanimous Option B):** **`NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED`** (`DEVELOPMENT_REVIEW` with explicit protocol closure for transit-level 7p 2D sky GP without FOV/chromatic handling; astrophysical AGB convection is NOT falsified because power at `5–11% theta_R` was ~4%).
  - **Key Audited Numbers & Post-Audit Corrections:**
    - `155/155` fresh O-rich Gaia DR4 Miras (`10,799` matched transits, `0` dropped, `0` overlap with `308` prior stars; determinism `max|dREML|=max|dCV|=max|dBoot|=0.000e+00`, `max|L@L.T-S|=5.33e-15`).
    - Locked gates ALL FAIL: `G1` (`LARGE_A N=61`: `sigma_2D=0.0042` floor, `LRT=0.000`, `p<.05=1/61`, `emp_p_z=1.0000 [Z=-3.92]`, `emp_p_lrt=0.9990`, `CV=-0.0682 [p=1.4e-5]`; note 20,000 MC draws used vs 10,000 locked); `G2` (`N=130`: hierarchical `gamma=+2.161, p=0.531`, `tau=0.050` floor, **CI UNBRACKETED in `[-5, +5]`** per ChatGPT audit `07b`; component specificity reversed `sigma_2D partial rho=-0.062` vs `jit_sum +0.322 [p=2.65e-4]`); `G3` (`34` matched pairs: `sigma_2D` `0.0042` vs `0.0042`, `HL=0.000, p=0.653`, `z_boot HL=+0.012, p=0.969`, vs `jit_sum HL=+0.133 dex, p<1e-4`; residual `BP-RP SMD=2.43`); `XL` zero-gate (`N=16`, `theta_R=1.352`: `sig2D=0.0042`, `p<.05=0/16`, `CV=-0.0001, p=0.744`).
    - **Post-Unblinding Mechanistic Discovery (Provisional, Star-Clustered Verified in `07b`):**
      - Official ESA 2-bit FOV field `(transit_id >> 15) & 0x03` takes ONLY `{{0: 5399, 1: 5400}}` across all `10,799` transits.
      - Star-clustered bootstrap (`10,000` star resamples across `N=130` zero-gate stars): `PFOV->FFOV (106.5m) = -0.4866 ± 0.0201 (Z_clust=-24.16; 129/130 stars < 0, sign p=1.92e-37)`, `FFOV->PFOV (253.5m) = -0.3703 ± 0.0252 (Z_clust=-14.69; 112/130 < 0)`, `Same-FOV 6h = +0.5022 ± 0.0355 (Z_clust=+14.14; 109/121 > 0, p=9.87e-21)`, `Same-FOV 12h = +0.4459 ± 0.0564 (Z_clust=+7.90; 68/80 > 0)`. Excess opposite-FOV variance above the 50% white-noise baseline is `~49%` (`rho = -0.49`), cross-visit corr `= -0.010`, and `corr(dr, dcf_al) = -0.506` (locked 7p design omitted bare `cf_al` and `dC x FOV`; adding bare `cf_al` alone still leaves `PFOV->FFOV = -0.567`).
      - Across `396` stars (`7` cohorts), visit-level `(PFOV-FFOV)/2` RMS rises strongly (non-monotonically at `5.4->6.5`) from `0.045 mas` (Cepheids `BP-RP=3.0`) to `0.302 mas` (`LARGE_A BP-RP=7.5`).
      - **Exploratory visit-collapsed (`PFOV+FFOV` cancelled) check is strictly NON-CONFIRMATORY:** `LARGE_A Z=+3.24 (p=0.0010, sig2D=0.140 ≈ rms_avg=0.144)` and `XL Z=+2.23 (p=0.0153, CV=+0.043 NS)`, yet `LARGE_A` nested CV remains negative (`-0.087, p=0.030`), hierarchical `gamma=+0.10 (p=0.89)` is flat, and white jitter collapses to the `0.003 mas` floor.

## PART A — SHA-256 MANIFEST (`MANIFEST_P3_V2_UNGATED.sha256`)
```text
{chr(10).join(m_lines)}
```

## PART B — POST-AUDIT VERIFICATION (`07b_post_audit_verification.json`)
```json
{(OUT / "07b_post_audit_verification.json").read_text(encoding="utf-8")}
```

## PART C — VERBATIM R2 POST-EXPERIMENT AUDIT (CLAUDE OPUS)
{(OUT / "r2_audit_claude_opus.md").read_text(encoding="utf-8")}

## PART D — VERBATIM R2 POST-EXPERIMENT AUDIT (CHATGPT `gpt-6.1-sol`)
{(OUT / "r2_audit_chatgpt_gpt61.md").read_text(encoding="utf-8")}
"""

b_path = OUT / "P3_V2_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md"
b_path.write_text(bundle_txt, encoding="utf-8")
b_sha = sha256(b_path)
print(f"Wrote immutable P3-v2 audit bundle -> {b_path} | SHA-256 = {b_sha}", flush=True)

def run_ddra(args):
    r = subprocess.run([sys.executable, "-B", "-m", "ddra"] + args, cwd=DDRA_ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout.strip())
    if r.returncode != 0:
        raise RuntimeError(f"DDRA failed: {r.stderr}")
    return r.stdout.strip()

def get_head():
    lines = [json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()]
    return lines[-1]["seq"], lines[-1]["entry_sha"]

prev_seq, head_sha = get_head()
existing = {json.loads(l).get("payload", {}).get("method_id") for l in open(LEDGER, encoding="utf-8") if l.strip()}
mid = "gaia_dr4_p3v2_ungated_unsat_mira_v1"

if mid not in existing:
    run_ddra([
        "feedback", "register-method",
        "--method-id", mid,
        "--title", "Gaia DR4 P3-v2 Ungated & 2MASS-Unsaturated O-Rich Mira 2D-GP Resolution Audit (NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED)",
        "--category", "C02_DATA_HYGIENE_DIAGNOSTICS",
        "--domain", "astro_cosmology",
        "--mechanism", "Locked zero-overlap, zero-astrometry-selection Gaia DR4 study (N=155 fresh O-rich Miras, 10,799 transits; primary N=130 frac(G<11)==0 & K_qflg=='A', plus N=16 XL zero-gate) executing exact 7p nested REML (M3_SUM vs M3_1D_AL), exact 5-fold joint CV, lower-triangular np.linalg.cholesky B=100 bootstrap with 20k MC empirical combination, and multi-start extended-tail hierarchical profile-REML.",
        "--novelty", "Closes the transit-level 7p 2D-sky GP protocol on ungated Gaia DR4 O-rich Miras as unsuccessful (all 3 gates FAIL) while diagnosing a provisional post-unblinding instrumental barrier: a visit-specific opposite-sign PFOV-vs-FFOV residual oscillation (ESA 2-bit field (transit_id>>15)&3; star-clustered PFOV->FFOV rho=-0.487, Z_clust=-24.2, 129/130 stars < 0, p=1.9e-37; Same-FOV 6h rho=+0.502, Z_clust=+14.1, 109/121 > 0) plus 40s intra-transit 9-CCD excess (0.165 vs 0.040 mas).",
        "--claim-boundary", "LOCKED VERDICT = NEGATIVE_NO_UNGATED_2D_SIGNAL (0 overrides); UNANIMOUS OPTION B = NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED. Applies strictly to the locked transit-level 7p+nuisance protocol (omitted bare cf_al & dC x FOV); does NOT falsify AGB convection (~4% power at 5-11% theta_R) or exclude 0.35-0.50 theta_R; XL CV margin (-0.0001<=0) is ~0; H1 95% CI is unbracketed in [-5,+5] (tau=0.05 floor); PFOV-FFOV mechanism & visit-collapsed checks (Z=+3.24, CV=-0.087, gamma p=0.89) are strictly provisional/non-confirmatory.",
        "--callable-ref", str(OUT / "05_run_locked_p3v2_ungated_analysis.py"),
        "--author", "Gemini",
    ])

_, head_sha = get_head()
run_ddra([
    "feedback", "record-feedback",
    "--method-id", mid,
    "--experiment-id", "gaia_dr4_p3v2_ungated_unsat_155miras_20261208",
    "--domain", "astro_cosmology", "--split", "locked_holdout",
    "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.25",
    "--metrics-json", json.dumps({
        "locked_verdict": "NEGATIVE_NO_UNGATED_2D_SIGNAL",
        "ddra_status": "NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED",
        "transit_level_protocol_closed": True,
        "lock_sha256": lock_sha,
        "n_fresh_orich_miras": 155, "n_primary_zg_A": 130, "n_xl_zg": 16, "n_matched_pairs": 34, "n_transits": 10799,
        "determinism_max_err": 0.0, "max_chol_err": 5.33e-15,
        "g1_pass": False, "g1_largeA_sig2d_med": 0.0042, "g1_largeA_emp_p_z": 1.0, "g1_largeA_Z": -3.92, "g1_largeA_emp_p_lrt": 0.999, "g1_largeA_cv_med": -0.0682, "g1_largeA_cv_p": 1.4e-5,
        "g2_pass": False, "g2_gamma_est": 2.161, "g2_gamma_p": 0.5305, "g2_gamma_ci_unbracketed_m5_p5": True, "g2_tau_at_floor": 0.050,
        "g2_partial_rho_sig2d": -0.062, "g2_partial_rho_jit_sum": 0.322, "g2_partial_p_jit_sum": 2.65e-4,
        "g3_pass": False, "g3_hl_logsig": 0.0, "g3_p_sig": 0.6529, "g3_hl_z": 0.012, "g3_p_z": 0.9687, "g3_hl_jit_sum": 0.133, "g3_p_jit_sum": 1e-4,
        "xl_zg_cv_med": -0.0001, "xl_zg_cv_p": 0.7436,
        "post_unblinding_star_clustered_PFOV_FFOV_106m": [-0.4866, 0.0201, -24.16, "129/130_neg", 1.92e-37],
        "post_unblinding_star_clustered_SameFOV_6h": [0.5022, 0.0355, 14.14, "109/121_pos", 9.87e-21],
        "post_unblinding_40s_sig_tr_vs_formal_largeA": [0.1650, 0.0404],
        "post_unblinding_real_noise_power_c0p10": 0.04,
        "exploratory_visit_avg_nonconfirmatory_largeA": {"Z": 3.24, "emp_p_z": 0.0010, "cv_med": -0.0870, "cv_p": 0.0303, "hier_gamma": 0.101, "hier_p": 0.888},
    }),
    "--author", "Gemini", "--auditor", "Claude_Opus+ChatGPT_gpt61_sol_R2_DualAudit",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", str(b_path),
    "--failure-mechanism", "Locked transit-level 7p+nuisance 2D sky GP protocol failed all 3 gates (G1 Z=-3.92, CV=-0.068; G2 gamma p=0.531 unbracketed CI, component specificity reversed to white jitter rho=+0.322; G3 degenerate at floor). Post-unblinding diagnosis: locked 7p model omitted bare colour_factor_al and dC x FOV terms, while ultra-red Gaia DR4 Miras exhibit a ~0.30 mas visit-specific opposite-sign PFOV-FFOV oscillation (star-clustered rho=-0.487, 129/130 stars < 0, p=1.9e-37) that actively anti-correlates consecutive dt=0.074 d same-scan transits, driving LRT to 0 and burying 5-11% theta_R convection at ~4% power.",
    "--lesson", "Do NOT re-run transit-level 7p 2D sky GP on Gaia DR4 ultra-red Miras without explicit FOV/chromatic modeling (bare colour_factor_al, dC x FOV, and exact observation-operator W*y, W*X, W*S*W^T visit-level propagation). Always verify hierarchical CI bracketing explicitly (flag unbracketed flat likelihoods), use star-clustered resampling for multi-transit pair statistics, subtract the 50% white-noise baseline from half-difference RMS ratios, and require an independent fresh sample + pre-registered power target for any visit-level follow-up.",
    "--ledger-chain-head", head_sha,
])

verify_out = run_ddra(["feedback", "verify"])
new_seq, new_head = get_head()
receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "audit_bundle_path": str(b_path), "audit_bundle_sha256": b_sha,
    "manifest_path": str(m_path),
    "method_id": mid,
    "prev_seq": prev_seq, "new_seq": new_seq, "new_chain_head": new_head,
    "verify_output": verify_out,
}
rec_path = OUT / "ddra_p3v2_ungated_receipt.json"
rec_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(f"\nSAVED DDRA RECEIPT -> {rec_path} | seq {prev_seq} -> {new_seq} | head={new_head}", flush=True)
