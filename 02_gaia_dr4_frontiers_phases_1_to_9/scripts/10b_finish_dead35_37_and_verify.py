"""
Step 10B: Finish recording DEAD-35..DEAD-37 (<600 char failure_mechanism), verify full SHA-256 hash chain,
and write results/ddra_frontiers_writeback_receipt.json.
"""
import json, os, subprocess, sys, time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
RES = os.path.join(BASE, "results")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")
bundle_path = os.path.join(COUNCIL, "FRONTIERS_DUAL_AUDIT_BUNDLE_20261207.md")
bundle_sha = "fe5853bd004a4ae82f948e40242087fe81010bb8844c44f142bc8ee9a1deed59"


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


dead_ends = [
    (
        "DEAD-35",
        "Pooled Wide-Binary Median-v_tilde Ratio & Variable-Dataset Truncated Likelihood as Gravity Test",
        (
            "In 25%-sky DR4 RV wide binaries (Sel_A N=1,099 / Sel_B N=2,554), the pooled 5-20 kAU median-v_tilde "
            "boost (+11.5%) is mass-dependent and contamination-driven (1.56x at >1.75 M_sun vs 0.97-1.11x at "
            "<1.30 M_sun; no-replacement matched 1.06-1.08, p>0.053). Truncating v_obs*sqrt(m_scale)<2.5 inside "
            "the likelihood changes sample size N(m_scale); uncalibrated rv_chisq_pvalue<0.01 drops 64.4% of pairs; "
            "30+30 mocks confirm low single-sample power (med dlnL -0.53 Newton vs +1.33 MOND at N=500)."
        ),
        "gaia_dr4_frontiers_20261207/scripts/09 + 09b (step9_codex_p0_p1_remediation.json, step9b_claude_unique_remediation.json); Codex P0-1/P0-2 & Claude P0-3a/P0-3b.",
        "Freeze one executable selection (omit uncalibrated rv_chisq_pvalue<0.01), use fixed-dataset likelihood with analytic -0.5*ln(m_scale)-ln(Z), calibrate dlnL on mocks, and require G<21 isolation + perspective correction.",
    ),
    (
        "DEAD-36",
        "Uncorrected Gaia DR4 Parallaxes or Fixed-Zero-Point Single-Parameter ABL Fits for Cepheid H0",
        (
            "Using raw DR4 parallaxes on SH0ES MW Cepheids without subtracting tentative_parallax_bias (-58.8 uas) "
            "biases H0 by -10.9% (65.88+/-0.66, chi2/dof=4.07). Fixing post-correction zp_off=0 (giving conditional "
            "H0=73.96+/-0.36) understates error ~4x and misses a genuine 2.7-3.6 sigma bright-Cepheid residual: "
            "joint (M_W0, zp_off, sigma_int) MLE finds zp_off=-12.1+/-4.5 uas (Core65, MW-rescaled H0=72.21+/-0.76) "
            "and -15.7+/-4.4 uas (All71, H0=71.72+/-0.75)."
        ),
        "gaia_dr4_frontiers_20261207/scripts/09 + 09b (step6b_shoes74_remediated_v2.parquet, 74/74 Riess+2021 Cepheids, 500 QSOs); Codex P0-9 & Claude P0-6B.",
        "Always apply plx_dr4 - tentative_parallax_bias, exclude NaN-bias and flagged outliers a priori, fit (M_W0, zp_off, sigma_int) jointly, and state H0 as MW-anchor rescaling unless extragalactic rungs are propagated.",
    ),
    (
        "DEAD-37",
        "Catalog-Level <10 pc Activity-Jitter Correlation & Truncated Optical-BC_G Mira H_p ICP Tests",
        (
            "Correlating DR4 rotation activity with astrometric jitter on <10 pc stars (N=56, rho=+0.101) has zero "
            "power (starspot shifts <=few uas). Truncated optical-BC_G theta_R(G,BP-RP) is collinear with (G,BP-RP) "
            "and H_p~(theta_R*d)^2 creates d-tautology. Compact Cepheids+RR Lyrae (N=1,527) prove real instrumental "
            "amplitude/color AEN (rho=+0.519, p=6.2e-106), though capped at 0.069 mas (0/380>0.3 vs 26/26 Miras at "
            "0.528 mas, p=1.4e-17); raw-epoch chromatic modeling at BP-RP=4-7 remains required."
        ),
        "gaia_dr4_frontiers_20261207/scripts/06a + 09 + 09c (step6c_untruncated_2mass_remediated_v2.parquet N=700, step9c_compact_variable_controls.parquet N=1,527); Codex P0-7/P0-8 & Claude P0-6C.",
        "Never truncate on AEN, never regress on optical BC_G radii while controlling (G,BP-RP), never run ICP on d-dependent proxies, and benchmark giant AEN against matched compact variables plus raw-epoch chromatic models.",
    ),
]

for de_id, title, mech, ev, fw in dead_ends:
    assert len(mech) < 590, f"{de_id} too long: {len(mech)}"
    run_ddra([
        "feedback", "record-dead-end",
        "--dead-end-id", de_id,
        "--title", title,
        "--domain", "astro_cosmology",
        "--failure-mechanism", mech,
        "--evidence", ev,
        "--firewall", fw,
        "--related-method", "gaia_dr4_parallax_bias_and_alias_veto_v1",
    ])

verify_out = run_ddra(["feedback", "verify"])

with open(LEDGER, "r", encoding="utf-8") as f:
    final_lines = [json.loads(l) for l in f if l.strip()]

receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "audit_bundle_path": bundle_path,
    "audit_bundle_sha256": bundle_sha,
    "prev_ledger_seq": 57,
    "prev_ledger_head": "8054322c7f1ab5519042685ef749f29499e8e1e0a6e6a27f55f07b4f33d89dc6",
    "new_ledger_seq": final_lines[-1]["seq"],
    "new_ledger_head": final_lines[-1]["entry_sha"],
    "total_entries": len(final_lines),
    "entries_added_seq": [58, 59, 60, 61, 62, 63, 64],
    "dead_ends_added": ["DEAD-34", "DEAD-35", "DEAD-36", "DEAD-37"],
    "verify_output": verify_out,
}
rec_path = os.path.join(RES, "ddra_frontiers_writeback_receipt.json")
with open(rec_path, "w", encoding="utf-8") as f:
    json.dump(receipt, f, indent=2)
print(f"\nSAVED CRYPTOGRAPHIC RECEIPT -> {rec_path}")
print(f"NEW LEDGER HEAD: seq={receipt['new_ledger_seq']}, sha={receipt['new_ledger_head']}")
