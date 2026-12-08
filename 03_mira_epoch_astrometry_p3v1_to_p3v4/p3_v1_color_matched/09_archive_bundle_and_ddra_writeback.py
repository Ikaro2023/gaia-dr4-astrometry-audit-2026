"""
09_archive_bundle_and_ddra_writeback.py
1. Creates SHA-256 manifest (`MANIFEST_P3_COLOR_MATCHED.sha256`) and immutable dual-audit bundle
   (`P3_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md`) containing ALL 4 verbatim blind referee reports
   (R1 pre-unblinding + R2 post-experiment from Claude Opus & ChatGPT gpt-6.1-sol).
2. Records the audited `PROVISIONAL / INCONCLUSIVE` classical Gaia DR4 P3 study into the DDRA
   cryptographic ledger (`D:\\BlobMath\\BlobMath_20261201\\ledgers\\ddra_method_feedback.jsonl`),
   preserving 0 overrides and ALL mandatory caveats verbatim, then runs `ddra feedback verify`.
"""
import hashlib, json, os, pathlib, subprocess, sys, time

P3DIR = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()

manifest_files = [
    "P3_COLOR_MATCHED_PREREG_LOCK.json",
    "02b_blind_enriched_metadata.parquet",
    "05_locked_merged_transits.parquet",
    "06_run_locked_color_matched_p3_analysis.py",
    "06b_fix_bootstrap_cholesky_bug_and_recompute.py",
    "06_per_star_reml_cv_bootstrap.parquet",
    "06_profile_reml_curves_61pt.npz",
    "06_locked_p3_results.json",
    "08_post_audit_repaired_diagnostic.json",
    "fig_p3_color_matched_reml_audit.png",
]
m_lines = [f"{sha256(P3DIR / fn)}  {fn}" for fn in manifest_files]
m_path = P3DIR / "MANIFEST_P3_COLOR_MATCHED.sha256"
m_path.write_text("\n".join(m_lines) + "\n", encoding="utf-8")

lock_sha = sha256(P3DIR / "P3_COLOR_MATCHED_PREREG_LOCK.json")
bundle_txt = f"""# IMMUTABLE DUAL BLIND AUDIT BUNDLE: Gaia DR4 P3 Color-Matched & Nested-REML Mira Study (2026-12-08)

- **UTC:** {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
- **Strictly Classical:** Yes (zero quantum framing).
- **Pre-Unblinding Lock SHA-256:** `{lock_sha}`
- **Binding Governance Decision (ZERO OVERRIDES — 100% Unanimous Claude Opus + ChatGPT `gpt-6.1-sol`):**
  - **Locked Verdict:** **`INCONCLUSIVE`**
  - **DDRA Status:** **`PROVISIONAL / INCONCLUSIVE` (`DEVELOPMENT_REVIEW`)** — neither `CONFIRMED` nor `DEAD-END`.
  - **Key Audited Findings:**
    - `266/266` independent Gaia DR4 Golden-Sample stars (`20,611` matched transits, `>=31` transits/star, zero overlap with 42 old pilot stars).
    - **Gate 1 (`G-GEOM`, `NEAR_MIRA`, N=99):** `FAIL` (binomial `p<0.05` count = `12/99`, `p=0.00394 > 0.001`; recalibrated Stouffer `z=+3.87`, `p=5.5e-5`; excl-binary-like `N=78`: recal `z=+1.62`, `p=0.0526`, `5/78`; median nested CV `dLPD(M3_SUM - M3_1D_AL) = -0.002`; visit-block permutation null median LRT `0.208 > 0.122`).
    - **Gate 2 (`G-MATCH`, `Arm A1-Primary`, N=15 O-rich pairs, pre-declared underpowered at 8–28%):** `FAIL` (`HL dlog10(sig)=+0.641`, Wx `p=0.161`; `q25=0.000`; `HL dz=+0.534`, Wx `p=0.0555`; residual SMDs in `G`, `BP-RP`, `col_span`, `G-K`). Compact control specificity on `61 RED_CEPHEID` PASSED (`2/61`, CP95 upper `0.100 <= 0.20`).
    - **Gate 3 (`G-SCALE`, N=163 Miras):** Original single-start hierarchical fits had proven optimizer non-convergence (`S4b` null beat full fit; `tau` pinned at `0.02` floor; `S4a p=4.88e-8` broke to `0.0373` under ChatGPT's counterexample). Post-audit analytic-gradient multi-start extended-tail diagnostic (`08_post_audit_repaired_diagnostic.json`, asserting `ll_full >= ll_null`) yields interior `tau = 0.191 dex`: `H1 gamma(log10 theta_R) = +1.309` (`[0.709, 1.999]`, `p = 6.10e-5`), `S1a (+spans) = +1.282` (`p = 3.23e-4`, `col_span = -0.071`, `p = 0.62`), `S4a (excl bin) = +1.144` (`p = 2.56e-3`), `S3 (unsat 2MASS, N=75) = +0.526` (`[-0.218, +1.606]`, `p = 0.179`), `H2 b_R = +2.136` (`p = 6.06e-4`), `S4b (excl bin) b_R = +1.286` (`[0.107, 2.796]`, `p = 0.0353`).
    - **Honest Scientific Ceiling:** Linear `col_span`-only confounding is disfavored (`rho = -0.174`, `p = 0.027`), and total astrometric excess amplitude increases strongly with `theta_R` (`rho(sigma_2D)=0.564`, `rho(jit)=0.555`, `rho(A1_AL)=0.343`), but a distinct 2D sky-plane geometric convective signal beyond 1D along-scan/bright-star excess noise is NOT established (per-star nested CV null, unsaturated 2MASS `p = 0.179`).

## PART A — SHA-256 MANIFEST (`MANIFEST_P3_COLOR_MATCHED.sha256`)
```text
{chr(10).join(m_lines)}
```

## PART B — VERBATIM R1 PRE-UNBLINDING REVIEW (CLAUDE OPUS)
{(P3DIR / "r1_prereg_claude_opus.md").read_text(encoding="utf-8")}

## PART C — VERBATIM R1 PRE-UNBLINDING REVIEW (CHATGPT gpt-6.1-sol)
{(P3DIR / "r1_prereg_chatgpt_gpt61.md").read_text(encoding="utf-8")}

## PART D — VERBATIM R2 POST-EXPERIMENT AUDIT (CLAUDE OPUS)
{(P3DIR / "r2_audit_claude_opus.md").read_text(encoding="utf-8")}

## PART E — VERBATIM R2 POST-EXPERIMENT AUDIT (CHATGPT gpt-6.1-sol)
{(P3DIR / "r2_audit_chatgpt_gpt61.md").read_text(encoding="utf-8")}
"""

b_path = P3DIR / "P3_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md"
b_path.write_text(bundle_txt, encoding="utf-8")
b_sha = sha256(b_path)
print(f"Wrote immutable P3 audit bundle -> {b_path} | SHA-256 = {b_sha}", flush=True)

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
mid = "gaia_dr4_p3_color_matched_nested_reml_mira_v1"
if mid not in existing:
    run_ddra([
        "feedback", "register-method",
        "--method-id", mid,
        "--title", "Gaia DR4 P3 Color-Matched & Nested-REML 2D-Sky vs 1D-AL Mira Convection Study (PROVISIONAL / INCONCLUSIVE)",
        "--category", "C02_DATA_HYGIENE_DIAGNOSTICS",
        "--domain", "astro_cosmology",
        "--mechanism", "Pre-registered zero-overlap Gaia DR4 epoch astrometry + photometry study (N=266 stars, 20,611 transits) using exact nested REML (M3_SUM = 1D-AL + 2D-sky over 7p accel + Gaussian-prior chromatic/gate/VIM nuisances), 5-fold joint CV with exact V_*, scan-preserving parametric bootstrap, and 61-pt hierarchical profile-REML.",
        "--novelty", "Disfavors the linear col_span-only artifact hypothesis from the 29-star exploratory pilot (rho=-0.174, p=0.027; FAR_MIRA col_span=2.43 > NEAR_MIRA 2.05) and confirms compact red-Cepheid specificity (2/61 at p<0.01, CP95 upper=0.100), while rigorously exposing why size-scaled total excess noise does not yet establish a distinct per-star 2D sky-plane geometric component.",
        "--claim-boundary", "LOCKED VERDICT = INCONCLUSIVE (0 overrides): G-GEOM failed binomial p<0.001 (12/99, p=0.00394; excl-bin recal Stouffer z=+1.62, p=0.053; nested CV median=-0.002; visit-perm 0.208>0.122); G-MATCH failed (N=15 pairs, underpowered 8-28%, Wx p=0.161, q25=0); original single-start hierarchical H1/H2 fits had proven optimizer non-convergence; post-audit multi-start extended-tail diagnostic confirms H1 (+1.31, p=6.1e-5; excl-bin +1.14, p=2.6e-3) but unsaturated 2MASS N=75 remains non-significant (+0.53, p=0.179) and total jitter scales identically with theta_R (rho=0.555 vs 0.564).",
        "--callable-ref", str(P3DIR / "06_run_locked_color_matched_p3_analysis.py"),
        "--author", "Gemini",
    ])
_, head_sha = get_head()
run_ddra([
    "feedback", "record-feedback",
    "--method-id", mid,
    "--experiment-id", "gaia_dr4_p3_color_matched_nested_reml_266stars_20261208",
    "--domain", "astro_cosmology", "--split", "locked_holdout",
    "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.50",
    "--metrics-json", json.dumps({
        "locked_verdict": "INCONCLUSIVE",
        "lock_sha256": lock_sha,
        "n_independent_stars": 266, "n_matched_transits": 20611, "overlap_with_old_42": 0,
        "g_geom_pass": False, "g_geom_recal_stouffer_z": 3.87, "g_geom_binom_12of99_p": 0.003937,
        "g_geom_excl_bin_recal_z": 1.62, "g_geom_nested_cv_med": -0.002, "g_geom_visit_perm_med_lrt": 0.208,
        "g_match_pass": False, "g_match_15pairs_hl_dlogsig": 0.6409, "g_match_wx_p": 0.1614, "g_match_dz_wx_p": 0.0555,
        "red_cepheid_spec_pass": True, "red_cepheid_p01": "2/61", "red_cepheid_cp95_upper": 0.100,
        "spearman_col_span_vs_sig2d": -0.174, "spearman_thetaR_vs_sig2d": 0.564, "spearman_thetaR_vs_jit": 0.555,
        "post_audit_repaired_H1_gamma": [1.309, 6.10e-5], "post_audit_repaired_S4a_exclbin": [1.144, 2.56e-3],
        "post_audit_repaired_S3_unsat75": [0.526, 0.179], "post_audit_repaired_H2_bR": [2.136, 6.06e-4],
        "post_audit_repaired_S4b_bR_exclbin": [1.286, 0.0353],
    }),
    "--author", "Gemini", "--auditor", "Claude_Opus+ChatGPT_gpt61_sol_R2_BlindAudit",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", str(b_path),
    "--failure-mechanism", "Locked INCONCLUSIVE: G-GEOM missed binomial p<0.001 (12/99, p=0.00394) with null per-star nested CV (-0.002) and visit-perm LRT exceeding observed; G-MATCH underpowered (N=15 pairs, Wx p=0.161); original hierarchical optimizer hit local minima (repaired post-audit); unsaturated 2MASS N=75 non-significant (p=0.179) and white jitter scales with theta_R (rho=0.555) almost identically to sigma_2D (0.564).",
    "--lesson", "Never rely on single-start L-BFGS-B or clip LRT=max(0, 2*(ll_full-ll_null)) without asserting ll_full >= ll_null; always use np.linalg.cholesky (not cho_factor()[0]) for Gaussian simulation; always test total white jitter scaling alongside 2D-sky GP scaling.",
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
rec_path = P3DIR / "ddra_p3_color_matched_receipt.json"
rec_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(f"\nSAVED DDRA RECEIPT -> {rec_path} | seq {prev_seq} -> {new_seq} | head={new_head}", flush=True)
