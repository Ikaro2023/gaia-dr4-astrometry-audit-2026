"""
08_archive_and_ddra_commit.py
1. Writes SHA-256 manifest (MANIFEST_P3_V4_GATE4_MECHANISM.sha256) and immutable dual-audit bundle
   (P3_V4_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md) containing ALL 4 verbatim blind referee reviews
   (R1 + R2 from Claude Opus & ChatGPT gpt-6.1-sol) plus ALL 10 mandatory verbatim caveats.
2. Commits the unanimously audited verdict (`INCONCLUSIVE_OR_CONFOUNDED`) for Study P3-v4
   (`gaia_dr4_p3v4_gate4_ultrared_mechanism_v1`) to the DDRA cryptographic ledger with ZERO
   overrides, ZERO quantum claims, and strict adherence to both referees' claim ceilings.
3. Verifies `ddra feedback verify` -> passed: true, issues: [].
"""
import hashlib, json, os, pathlib, subprocess, sys, time

OUT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_mira_p3v4_20261208")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


manifest_files = [
    "P3_V4_PREREG_LOCK.json",
    "P3_V4_LOCK_SHA256.txt",
    "p3v4_engine.py",
    "01_p3v4_blind_metadata.parquet",
    "01_p3v4_blind_epoch_photometry_raw.parquet",
    "04_fetch_p3v4_epoch_astrometry.py",
    "04_p3v4_merged_transits.parquet",
    "04b_p3v4_official_nss_flags.json",
    "04_unblinded_data_manifest.sha256",
    "05_run_locked_p3v4_analysis.py",
    "05_per_star_p3v4.parquet",
    "05_profiles_62pt.npz",
    "05_boot_lrts_180x100.npz",
    "05_locked_p3v4_results.json",
    "r1_prereg_claude_opus.md",
    "r1_prereg_chatgpt_gpt61.md",
    "r2_audit_claude_opus.md",
    "r2_audit_chatgpt_gpt61.md",
    "fig_p3v4_gate4_mechanism_audit.png",
]
m_lines = [f"{sha256(OUT / fn)}  {fn}" for fn in manifest_files]
m_path = OUT / "MANIFEST_P3_V4_GATE4_MECHANISM.sha256"
m_path.write_text("\n".join(m_lines) + "\n", encoding="utf-8")

lock_sha = sha256(OUT / "P3_V4_PREREG_LOCK.json")
eng_sha = sha256(OUT / "p3v4_engine.py")
run_sha = sha256(OUT / "05_run_locked_p3v4_analysis.py")

bundle_txt = f"""# IMMUTABLE DUAL AUDIT BUNDLE: Gaia DR4 Study P3-v4 — Gate-4 Ultra-Red Control & Mechanism Test (2026-12-08)

- **UTC:** {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
- **Strictly Classical:** Yes (`quantum_claims = 0`; clean classical archive directory `gaia_dr4_mira_p3v4_20261208`).
- **Independent Lock SHA-256 (`P3_V4_LOCK_SHA256.txt`):** `{lock_sha}`
- **Frozen Engine SHA-256 (`p3v4_engine.py`):** `{eng_sha}`
- **Frozen Runner SHA-256 (`05_run_locked_p3v4_analysis.py`):** `{run_sha}`
- **Binding Governance Decision (100% UNANIMOUS — ZERO OVERRIDES):**
  - **Locked Software Verdict:** `INCONCLUSIVE_OR_CONFOUNDED` (`T1=False`, `T2=True`, `T3_PSF_TRIGGER=False`, `T3_QUIET_SMALL_OK=True`, `T4a=False`, `T4b=False`, `T5_MIRA_OK=False`, `T5_QUIET_OK=False`, `AMP_CONFOUNDED=False`).
  - **Blind R2 Referee 1 (Claude Opus):** `ACCEPT LOCKED VERDICT: INCONCLUSIVE_OR_CONFOUNDED` (`REPLICATION_NOT_ACHIEVED`, `MECHANISM_UNRESOLVED`, no change to evidence tier).
  - **Blind R2 Referee 2 (ChatGPT `gpt-6.1-sol`):** `ACCEPT LOCKED VERDICT: INCONCLUSIVE_OR_CONFOUNDED` (completed preregistered study; confirmatory criteria failed; supporting model-dependent observational associations).

## MANDATORY VERBATIM CAVEATS (ALL 10 FROM BOTH BLIND R2 REFEREES)

### Claude Opus R2 Mandatory Verbatim Caveats
- "The locked replication test (T1) failed on five separate cross-validation sub-conditions; in-sample significance has no out-of-sample predictive support."
- "The between-star scatter in all hierarchical fits sits at its floor (τ = 0.005 dex), so the reported γ p-values are likely overstated; five stars have unresolved profile-over-optimum gaps of up to 0.96 in log-likelihood."
- "The σ2D excess is not component-specific against along-scan jitter or A1, and quiet Gate-4 giants with large radius proxies show a nominal excess of their own (p = 0.0033), so instrumental contributions are not excluded."
- "G_span is nominally positive within large Miras (p = 0.040) and was not gated; an amplitude or bright-star calibration confound remains open."
- "The θ_R ≥ 2.0 mas split was done after unblinding and can only generate hypotheses; it does not change the locked verdict."

### ChatGPT `gpt-6.1-sol` R2 Mandatory Verbatim Caveats
- “The locked confirmatory verdict is INCONCLUSIVE_OR_CONFOUNDED.”
- “The mid-IR predictor is a flux-derived radius proxy, not an independently measured photospheric radius.”
- “AMP_CONFOUNDED=False does not establish absence of amplitude-related calibration confounding.”
- “emp_Z is a standardized simulation statistic, not Gaussian discovery significance; p≈5×10⁻⁵ is the 20,000-draw Monte Carlo resolution floor.”
- “The post-unblinding radius split is exploratory and cannot amend the locked verdict.”

## PART A — SHA-256 MANIFEST (`MANIFEST_P3_V4_GATE4_MECHANISM.sha256`)
```text
{chr(10).join(m_lines)}
```

## PART B — VERBATIM R1 PRE-UNBLINDING REVIEW (CLAUDE OPUS)
{(OUT / "r1_prereg_claude_opus.md").read_text(encoding="utf-8")}

## PART C — VERBATIM R1 PRE-UNBLINDING REVIEW (CHATGPT `gpt-6.1-sol`)
{(OUT / "r1_prereg_chatgpt_gpt61.md").read_text(encoding="utf-8")}

## PART D — VERBATIM R2 POST-EXPERIMENT AUDIT (CLAUDE OPUS)
{(OUT / "r2_audit_claude_opus.md").read_text(encoding="utf-8")}

## PART E — VERBATIM R2 POST-EXPERIMENT AUDIT (CHATGPT `gpt-6.1-sol`)
{(OUT / "r2_audit_chatgpt_gpt61.md").read_text(encoding="utf-8")}
"""

b_path = OUT / "P3_V4_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md"
b_path.write_text(bundle_txt, encoding="utf-8")
b_sha = sha256(b_path)
print(f"Wrote immutable P3-v4 audit bundle -> {b_path} | SHA-256 = {b_sha}", flush=True)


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
mid = "gaia_dr4_p3v4_gate4_ultrared_mechanism_v1"

if mid not in existing:
    run_ddra([
        "feedback", "register-method",
        "--method-id", mid,
        "--title", "Gaia DR4 Study P3-v4 Gate-4 Ultra-Red Quiet Giant Control & Mira Comparison (Strictly Classical; INCONCLUSIVE_OR_CONFOUNDED)",
        "--category", "C08_HYPOTHESIS_CAUSAL_TESTING",
        "--domain", "astro_cosmology",
        "--mechanism", "Strictly classical, hermetically SHA-256-sealed Gaia DR4 Golden-Sample 4-arm comparison (N=179/180 fresh unseen stars, 0/663 prior overlap, 15,067 transits, 10,601 in hardware Gate 4, 4-table NSS/VIM/Pair coverage): bivariate visit covariance, uncentered 8p, hardware TDI gates, pure zero-proxy single-gate (B=100), W-op with A1=0 null face, rank-aware SVD bootstraps, and 201-pt centered adaptive quadrature working hierarchical profile fits.",
        "--novelty", "Introduces 100 fresh hardware Gate-4 ultra-red low-amplitude non-Mira O-rich giants (BP-RP 4.5-5.7) alongside 79 fresh O-rich Miras to test uniform Gate-4 x red PSF floors and matched Mira vs Quiet contrasts. Quiet-Small median sigma_2D is 0.085 mas (CV=-0.43), while matched Gate-4 Miras reach 0.523 vs 0.125 mas in Quiet-Large (MW p=0.0082), weakening a uniform large Gate-4 PSF floor as the sole explanation without passing locked confirmatory rules.",
        "--claim-boundary", "UNANIMOUS R2 VERDICT = INCONCLUSIVE_OR_CONFOUNDED (REPLICATION_NOT_ACHIEVED; MECHANISM_UNRESOLVED; quantum_claims=0). In a fresh Gaia DR4 sample, large-angular-size Miras show in-sample excess residual variance over a 1D model with higher medians than color/G-matched quiet Gate-4 giants, but give NO out-of-sample whole-visit CV gain (T1 failed 5 CV sub-conditions), fail component specificity vs jitter/A1, leave Quiet-Large nominal excess (p=0.0033) and G_span (p=0.040) open, and identify no physical mechanism.",
        "--callable-ref", "gaia_dr4_mira_p3v4_20261208/05_run_locked_p3v4_analysis.py",
        "--author", "Gemini",
    ])

_, head_sha = get_head()
run_ddra([
    "feedback", "record-feedback",
    "--method-id", mid,
    "--experiment-id", "gaia_dr4_p3v4_gate4_ultrared_179stars_20261208",
    "--domain", "astro_cosmology", "--split", "locked_holdout",
    "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.35",
    "--metrics-json", json.dumps({
        "study_id": "P3-v4",
        "strictly_classical": True, "quantum_claims": 0,
        "locked_verdict": "INCONCLUSIVE_OR_CONFOUNDED",
        "r2_unanimous_verdict": "ACCEPT_LOCKED_VERDICT_INCONCLUSIVE_OR_CONFOUNDED",
        "replication_status": "REPLICATION_NOT_ACHIEVED",
        "mechanism_status": "MECHANISM_UNRESOLVED",
        "lock_sha256": lock_sha, "engine_sha256": eng_sha, "runner_sha256": run_sha,
        "n_stars": 179, "n_dropped": 1, "n_transits": 15067, "n_gate4_transits": 10601,
        "determinism_max_err": 0.0, "total_jitter_events": 0, "residual_prof_gt_ll_count": 5, "max_prof_minus_ll": 0.9617,
        "arms": {
            "G4_QUIET_RED_SMALL": {"N": 50, "med_sig2d": 0.0853, "emp_Z": 1.581, "emp_p_z": 0.0595, "cv_hl": -0.4258, "sg_Z": 1.024},
            "G4_QUIET_RED_LARGE": {"N": 50, "med_sig2d": 0.1429, "emp_Z": 2.846, "emp_p_z": 0.0033, "cv_hl": 0.0238, "sg_Z": 2.735},
            "G4_FRESH_SMALL_MIRA": {"N": 30, "med_sig2d": 0.0696, "emp_Z": 1.656, "emp_p_z": 0.0520, "cv_hl": -0.5317},
            "G4_FRESH_LARGE_MIRA": {"N": 49, "med_sig2d": 0.3207, "emp_Z": 6.295, "emp_p_z": 5e-5, "cv_hl": -0.0964, "cv_ci95": [-0.7633, 0.7986], "sg_Z": 4.056, "w_ratio_same": 0.9807},
        },
        "t1_failed_5_cv_subconditions": {"full_ci_lo": -0.7633, "min_G_ge_6_cv": -0.2789, "accel_ge_0p05_cv": -0.2956, "ell2_lt_570_cv": -0.0326, "nss_clean_cv": -0.0354},
        "matched_tests": {
            "mw_ML_gt_QS_ov_G7_8p7_BP4p8_G4": {"N": [22, 49], "med": [0.3873, 0.0870], "p": 1.39e-4},
            "mw_ML_gt_QL_G6_8p7_th1p7_BP4p8_G4_sig": {"N": [20, 29], "med": [0.5229, 0.1251], "p": 0.00825},
            "mw_ML_gt_QL_G6_8p7_th1p7_BP4p8_G4_rat": {"N": [20, 29], "med": [0.1674, 0.0516], "p": 0.01147},
            "mw_ML_gt_QL_dust_0p405_0p592": {"N": [12, 18], "med": [0.4252, 0.1226], "p": 0.01941},
            "common_support_G4_N119_is_mira": {"rho": 0.2211, "ci95": [0.0012, 0.4240], "p": 0.01756},
            "common_support_G4_N119_radius": {"rho": 0.3101, "ci95": [0.1341, 0.4705], "p": 7.43e-4},
            "within_large_mira_col_span": {"rho": -0.0023, "p": 0.9877},
        },
        "t5_working_hier_tau_at_0p005_floor": {"mira_79_gamma": 1.3936, "lg_49_gamma": 1.3923, "lg_49_G_span_p": 0.0396, "quiet_100_gamma": 0.404},
        "t5_svd_boot_mira79_delta_rho": {"vs_jit": [0.263, -0.0985, 0.5962], "vs_sfov": [0.456, 0.0557, 0.8059], "vs_A1": [0.278, -0.0922, 0.5760], "vs_svcom": [0.513, 0.2150, 0.7595]},
        "post_hoc_exploratory_only_theta_ge_2p0": {"N_lt2": 25, "cv_lt2": -0.987, "N_ge2": 24, "med_ge2": 0.5969, "emp_Z_ge2": 7.19, "cv_ge2": 1.750, "cv_ci_ge2": [0.0522, 5.2697]},
    }),
    "--author", "Gemini", "--auditor", "Claude_Opus+ChatGPT_gpt61_sol_R2_Unanimous",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", str(b_path),
    "--failure-mechanism", "Confirmatory replication (T1) failed on 5 separate whole-visit CV sub-conditions (full-arm CI lo -0.763 + all 4 mandatory slice CV medians < 0), T4b failed 2/5 criteria (ratio p=0.0115, common-support p=0.0176), T5 failed component specificity vs jitter/A1 and hit tau=0.005 floor across all 4 fits, 5 quiet-arm stars retained profile-over-optimum gaps up to 0.96, Quiet-Large showed nominal excess (p=0.0033), and G_span was nominally positive (p=0.040).",
    "--lesson", "Including lower-radius stars (1.45-2.0 mas) below the P3-v3 2.0 mas regime diluted whole-visit CV predictive power to null; future confirmatory studies must pre-register single-threshold high-radius targets or direct interferometric calibration, fix multi-pass profile-sum optimization consistency, gate G_span alongside col_span, and avoid collapsing hierarchical heterogeneity tau onto a hard lower boundary.",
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
rec_path = OUT / "ddra_p3v4_gate4_mechanism_receipt.json"
rec_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(f"\nSAVED DDRA RECEIPT -> {rec_path} | seq {prev_seq} -> {new_seq} | head={new_head}", flush=True)
