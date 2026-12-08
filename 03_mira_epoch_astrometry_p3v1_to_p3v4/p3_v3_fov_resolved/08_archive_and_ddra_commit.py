"""
08_archive_and_ddra_commit.py
1. Writes SHA-256 manifest (MANIFEST_P3_V3_FOV_RESOLVED.sha256) and immutable dual-audit bundle
   (P3_V3_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md) containing ALL 4 verbatim blind referee reports
   (R1 Pre-Unblinding + R2 Post-Experiment from Claude Opus & ChatGPT gpt-6.1-sol) plus
   07b_post_audit_verification.json and all 10 mandatory verbatim caveats.
2. Commits the conservatively audited split-R2 disposition for Study P3-v3
   (`gaia_dr4_p3v3_fov_resolved_bivariate_mira_v1`) to the DDRA cryptographic ledger with ZERO
   referee overrides and ZERO quantum framing, then verifies `ddra feedback verify` -> passed: true.
"""
import hashlib, json, os, pathlib, subprocess, sys, time

OUT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()

manifest_files = [
    "P3_V3_FOV_RESOLVED_PREREG_LOCK.json",
    "p3v3_engine.py",
    "02b_p3v3_blind_metadata_with_indep_ir.parquet",
    "04_p3v3_merged_transits.parquet",
    "05_run_locked_p3v3_analysis.py",
    "05_per_star_p3v3.parquet",
    "05_profiles_62pt.npz",
    "05_boot_lrts_200x100.npz",
    "05_locked_p3v3_results.json",
    "07b_post_audit_verification.json",
    "r1_prereg_claude_opus.md",
    "r1_prereg_chatgpt_gpt61.md",
    "r2_audit_claude_opus.md",
    "r2_audit_chatgpt_gpt61.md",
    "fig_p3v3_fov_resolved_audit.png",
]
m_lines = [f"{sha256(OUT / fn)}  {fn}" for fn in manifest_files]
m_path = OUT / "MANIFEST_P3_V3_FOV_RESOLVED.sha256"
m_path.write_text("\n".join(m_lines) + "\n", encoding="utf-8")

lock_sha = sha256(OUT / "P3_V3_FOV_RESOLVED_PREREG_LOCK.json")
eng_sha = sha256(OUT / "p3v3_engine.py")

bundle_txt = f"""# IMMUTABLE DUAL AUDIT BUNDLE: Gaia DR4 Study P3-v3 — Bivariate FOV-Resolved 2D Sky-Frame Astrometric Excess in O-Rich Miras (2026-12-08)

- **UTC:** {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
- **Strictly Classical:** Yes (`quantum_claims = 0`; inherited parent archive folder name carries zero scientific meaning).
- **Pre-Unblinding Lock SHA-256:** `{lock_sha}`
- **Frozen Engine SHA-256 (`p3v3_engine.py`):** `{eng_sha}`
- **Binding Governance Decision (ZERO OVERRIDES — Split Blind R2 Audit, Conservative Ceiling Applied):**
  - **Original Locked Software Verdict (preserved unchanged):** `CONFIRMED_2D_SKY_EXCESS` (`G1=True, G2=True, G3=True, plaus=True, sens_agree=True`).
  - **Blind R2 Referee 1 (Claude Opus):** `ACCEPT CONFIRMED_2D_SKY_EXCESS (with mandatory caveats), on condition that Check 1 passes` -> **Check 1 PASSED** (`med_G_ep >= 8.8`: `LARGE N=10 med=0.7542 mas` vs `MED N=14 med=0.1692 mas`, one-sided Mann-Whitney `p = 0.01388 < 0.05`; common observed `G [7.34, 9.87]`: `N=53 vs 29`, `p = 1.01e-6`).
  - **Blind R2 Referee 2 (ChatGPT `gpt-6.1-sol`):** `DOWNGRADE TO INCONCLUSIVE_OR_CONFOUNDED` (`evidence_status = POSITIVE_MODEL_CONDITIONAL_EXCESS_WITH_IMPLEMENTATION_FINDINGS`, `mechanism_status = UNIDENTIFIED`), citing the unimplemented G-overlap filter in the frozen runner, conditional QR rank defect in bootstrap, working hierarchical profile approximation, and unresolved Gate-4 x extreme-colour / shared calibration confounders.
  - **Conservative DDRA Governance Disposition (honoring the stricter referee ceiling with ZERO overrides):** `DEVELOPMENT_REVIEW` | `r2_audited_classification = INCONCLUSIVE_OR_CONFOUNDED (R2_SPLIT: Opus ACCEPT_WITH_CAVEATS [Check 1 PASS p=0.01388]; GPT-6.1 DOWNGRADE)` | `evidence_status = POSITIVE_MODEL_CONDITIONAL_EXCESS_WITH_IMPLEMENTATION_FINDINGS` | `mechanism_status = UNIDENTIFIED`.

## MANDATORY VERBATIM CAVEATS (ALL 10 FROM BOTH BLIND R2 REFEREES)

### Claude Opus R2 Mandatory Verbatim Caveats
- "The detected quantity is a phenomenological sky-plane astrometric excess; this study does not establish its physical mechanism, and convective photocentre motion, unresolved companions, asymmetric circumstellar dust scattering, and Gate-4 × extreme-colour PSF/LSF residuals remain viable contributors."
- "63/65 FRESH_LARGE_MIRA stars are dominated by hardware Gate 4, and no compact control exists in the Gate-4 × BP-RP > 5.5 regime; the within-star single-gate refit excludes gate-transition artefacts but not a gate-constant, colour-dependent calibration residual."
- "The median excess (σ_2D/θ_R ≈ 0.19 using a mid-IR radius proxy that includes 10 µm silicate dust emission) exceeds the 5–11% amplitude of 3D convection models by ~1.7–3.7×; the steep scaling (γ_midIR = 1.54, b_R = 3.46) and positive colour-span dependence are not predicted by photospheric convection alone."
- "Angular-radius dose-response cannot discriminate convection from any phenomenon whose angular amplitude scales as 1/distance; about 25% of significant stars have GP coherence times at the 600 d prior bound, compatible with unmodelled orbital curvature, and the p_accel ≥ 0.01 filter demonstrably retained a probable binary Cepheid."
- "Empirical significances are parametric-bootstrap calibrations under a Gaussian null model; the G2(3) dose-response criterion was evaluated on full subpools rather than the pre-registered overlapping-G subset, and the verdict is contingent on the lock-literal re-evaluation [result: PASS — med_G_ep >= 8.8: LARGE N=10 med=0.7542 mas vs MED N=14 med=0.1692 mas, one-sided Mann-Whitney p = 0.01388 < 0.05; common G [7.34, 9.87]: LARGE N=53 vs MED N=29, p = 1.01e-6]."

### ChatGPT `gpt-6.1-sol` R2 Mandatory Verbatim Caveats
- “The locked software reported CONFIRMED_2D_SKY_EXCESS, but independent R2 review classifies the evidence as INCONCLUSIVE_OR_CONFOUNDED because protocol and inference implementation issues remain unresolved.”
- “The excess is conditional on the adopted covariance model; residual Gate-4–colour systematics and shared calibration errors have not been excluded.”
- “The angular-radius predictors are photometric proxies, and their calibration, saturation, pulsation and circumstellar-emission uncertainties are not fully propagated.”
- “Neither the fitted sky-projected component nor its timescale establishes convective photocentric motion; unresolved binaries and asymmetric circumstellar emission remain viable alternatives.”
- “emp_Z is not a Gaussian discovery significance, and the reported Monte Carlo probability is limited by finite bootstrap calibration and simulation resolution.”

## PART A — SHA-256 MANIFEST (`MANIFEST_P3_V3_FOV_RESOLVED.sha256`)
```text
{chr(10).join(m_lines)}
```

## PART B — POST-AUDIT VERIFICATION OF ALL 6 REFEREE CHECKS (`07b_post_audit_verification.json`)
```json
{(OUT / "07b_post_audit_verification.json").read_text(encoding="utf-8")}
```

## PART C — VERBATIM R1 PRE-UNBLINDING REVIEW (CLAUDE OPUS)
{(OUT / "r1_prereg_claude_opus.md").read_text(encoding="utf-8")}

## PART D — VERBATIM R1 PRE-UNBLINDING REVIEW (CHATGPT `gpt-6.1-sol`)
{(OUT / "r1_prereg_chatgpt_gpt61.md").read_text(encoding="utf-8")}

## PART E — VERBATIM R2 POST-EXPERIMENT AUDIT (CLAUDE OPUS)
{(OUT / "r2_audit_claude_opus.md").read_text(encoding="utf-8")}

## PART F — VERBATIM R2 POST-EXPERIMENT AUDIT (CHATGPT `gpt-6.1-sol`)
{(OUT / "r2_audit_chatgpt_gpt61.md").read_text(encoding="utf-8")}
"""

b_path = OUT / "P3_V3_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md"
b_path.write_text(bundle_txt, encoding="utf-8")
b_sha = sha256(b_path)
print(f"Wrote immutable P3-v3 audit bundle -> {b_path} | SHA-256 = {b_sha}", flush=True)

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
mid = "gaia_dr4_p3v3_fov_resolved_bivariate_mira_v1"

if mid not in existing:
    run_ddra([
        "feedback", "register-method",
        "--method-id", mid,
        "--title", "Gaia DR4 Study P3-v3 Bivariate FOV-Resolved 2D Sky-Frame Excess in O-Rich Miras (Strictly Classical; R2 Split Audit)",
        "--category", "C08_HYPOTHESIS_CAUSAL_TESTING",
        "--domain", "astro_cosmology",
        "--mechanism", "Strictly classical pre-registered Gaia DR4 Golden-Sample epoch-astrometry pipeline (N=200 unseen stars, 15,833 transits, 0/463 overlap, 0 astrometry selection cols): bivariate visit covariance (sfov^2 K_vfov + svcom^2 K_vcom), raw 8p colour_factor_al, physical hardware TDI gates + gate*psi nuisances, exact A2==0 nesting with A1=0 face, whole-visit 5-fold CV, matched-optimizer B=100 Cholesky bootstrap (20k MC), independent AKARI 9um/IRAS 12um radii (140/140 Miras), profile hierarchical fit, single-HW-gate refit, and W-operator cross-check.",
        "--novelty", "Resolves P3-v2 PFOV-vs-FFOV opposite-sign oscillation via bivariate visit covariance and hardware gate modeling, isolating a strong model-conditional 2D sky-frame excess in large O-rich Miras (med sigma_2D=0.505 mas, 34/65 p<=0.05, whole-visit CV HL=+3.13 [+1.15,+6.29], pure single-HW-gate emp_Z=+6.65 med=0.323 mas, W-op ratio=0.890, Gate-4 partial rho=+0.553 p=4.1e-8) while separate compact controls (Ceph N=45, SRV N=15) and Small Miras (N=45) remain calibrated nulls.",
        "--claim-boundary", "LOCKED VERDICT=CONFIRMED_2D_SKY_EXCESS (preserved unchanged); BLIND R2 AUDIT=SPLIT (Claude Opus: ACCEPT_WITH_CAVEATS cond. on Check 1 which PASSED p=0.01388; ChatGPT gpt-6.1-sol: DOWNGRADE TO INCONCLUSIVE_OR_CONFOUNDED). Conservative ceiling (0 overrides): r2_audited_classification=INCONCLUSIVE_OR_CONFOUNDED; evidence_status=POSITIVE_MODEL_CONDITIONAL_EXCESS_WITH_IMPLEMENTATION_FINDINGS; mechanism_status=UNIDENTIFIED; quantum_claims=0. Does NOT prove convection, gamma=1 law, or exclude Gate-4 x red PSF, binaries, or dust.",
        "--callable-ref", "p3_v3_fov_resolved/05_run_locked_p3v3_analysis.py",
        "--author", "Gemini",
    ])

_, head_sha = get_head()
run_ddra([
    "feedback", "record-feedback",
    "--method-id", mid,
    "--experiment-id", "gaia_dr4_p3v3_fov_resolved_200stars_20261208",
    "--domain", "astro_cosmology", "--split", "locked_holdout",
    "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.60",
    "--metrics-json", json.dumps({
        "study_id": "P3-v3",
        "strictly_classical": True,
        "quantum_claims": 0,
        "locked_reported_verdict": "CONFIRMED_2D_SKY_EXCESS",
        "r2_audit_split": {
            "claude_opus": "ACCEPT_WITH_MANDATORY_CAVEATS_CONDITIONAL_CHECK1_PASSED",
            "chatgpt_gpt61_sol": "DOWNGRADE_TO_INCONCLUSIVE_OR_CONFOUNDED",
        },
        "r2_audited_classification": "INCONCLUSIVE_OR_CONFOUNDED",
        "evidence_status": "POSITIVE_MODEL_CONDITIONAL_EXCESS_WITH_IMPLEMENTATION_FINDINGS",
        "mechanism_status": "UNIDENTIFIED",
        "lock_sha256": lock_sha,
        "engine_sha256": eng_sha,
        "n_fresh_stars": 200, "n_transits": 15833, "n_dropped": 0, "cv_5of5_count": 200, "cf_dropped": 0,
        "determinism_max_err": 0.0, "max_chol_err": 5.33e-15,
        "large_mira_N65": {"med_sig2d": 0.5051, "sig2d_over_thIR": 0.1868, "p_le_0p05": "34/65", "emp_Z": 12.376, "emp_p_z": 5e-5, "loso_max_p": 5e-5, "cv_hl": 3.1317, "cv_ci95": [1.1508, 6.2939]},
        "med_mira_N30": {"med_sig2d": 0.1457, "p_le_0p05": "6/30", "emp_Z": 4.472, "emp_p_z": 1e-4, "cv_hl": 0.1481},
        "small_mira_N45": {"med_sig2d": 0.0, "p_le_0p05": "2/45", "emp_Z": -1.792, "emp_p_z": 0.9662, "cv_hl": -0.5331},
        "bright_srv_N15": {"med_sig2d": 0.0005, "p_le_0p05": "1/15", "emp_Z": -0.487, "emp_p_z": 0.6768, "cv_hl": -0.6632},
        "bright_ceph_N45": {"med_sig2d": 0.0004, "p_le_0p05": "4/45", "emp_Z": 0.632, "emp_p_z": 0.2618, "emp_p_sum_lrt": 1e-4, "cv_hl": -0.2689},
        "single_hw_gate_locked_N57": {"emp_Z": 6.654, "emp_p_z": 5e-5, "med_sig2d": 0.3534},
        "single_hw_gate_pure_zero_proxy_N57": {"emp_Z": 6.648, "emp_p_z": 5e-5, "med_sig2d": 0.3227},
        "exact_W_operator_N65": {"med_w_sig2d": 0.4495, "ratio_vs_primary": 0.8899, "med_w_lrt": 1.214},
        "g3_working_hier_midIR": {"gamma": 1.5424, "ci95": [1.1082, 2.0855], "p": 3.00e-12, "tau_dex": 0.0549, "stress_300pt_tf005_gamma": 1.5412},
        "g3_working_hier_2mass": {"gamma": 0.9619, "ci95": [0.4842, 1.5115], "p": 6.76e-5, "tau_dex": 0.160, "stress_300pt_tf005_gamma": 0.9533},
        "g3_svd_boot_delta_rho_rank_loss_0of5000": {"vs_jit": [0.2651, 0.0327, 0.4995], "vs_sfov": [0.6045, 0.3370, 0.8491], "vs_A1": [0.4430, 0.1822, 0.7003], "vs_svcom": [0.4769, 0.2248, 0.6975]},
        "post_audit_check1_lock_literal_medG_ge_8p8": {"N_large": 10, "N_med": 14, "med_large": 0.7542, "med_med": 0.1692, "mw_p": 0.01388, "pass": True},
        "post_audit_check1_common_G_7p34_9p87": {"N_large": 53, "N_med": 29, "mw_p": 1.008e-6},
        "post_audit_check4_excl_ell2_ge_570_N51": {"emp_Z": 10.301, "cv_hl": 3.1376, "cv_ci95": [0.4274, 8.4549], "frac_cv_from_ge570": 0.2264},
        "post_audit_check4_excl_accel_lt_0p05_N49": {"emp_Z": 11.543, "cv_hl": 3.8251, "cv_ci95": [1.5543, 8.2950]},
        "post_audit_check5_partial_rho_within_gate4_N89": {"rho": 0.5528, "ci95": [0.3303, 0.7189], "p": 4.12e-8},
        "post_audit_check5_partial_rho_within_large_N65": {"rho": 0.5884, "ci95": [0.3358, 0.7637], "p": 6.14e-7},
    }),
    "--author", "Gemini", "--auditor", "Claude_Opus+ChatGPT_gpt61_sol_R2_BlindDualAudit",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", str(b_path),
    "--failure-mechanism", "Frozen runner tested G2(3) Mann-Whitney on full subpools instead of overlapping G (Check 1 confirmed lock-literal med_G>=8.8 passes p=0.01388); bootstrap used unpivoted QR (Check 2 confirmed 0/5000 rank loss & identical SVD CIs); G3 uses working profile integration (Check 3 confirmed invariance to 300-pt/tau=0.005); no compact Gate-4 x BP-RP>5.5 control exists to rule out gate-constant chromatic PSF or separate convection from binaries/dust.",
    "--lesson", "Assert every lock-literal subset filter inside the frozen runner pre-unblinding; hash runner and data inputs in the lock alongside engine; use rank-aware SVD/lstsq inside bootstraps; pass actual single hw_gate array (not None) to suppress photometric-threshold fallback in single-gate refits; require interferometric or red-compact Gate-4 PSF controls before claiming physical mechanism.",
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
rec_path = OUT / "ddra_p3v3_fov_resolved_receipt.json"
rec_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(f"\nSAVED DDRA RECEIPT -> {rec_path} | seq {prev_seq} -> {new_seq} | head={new_head}", flush=True)
