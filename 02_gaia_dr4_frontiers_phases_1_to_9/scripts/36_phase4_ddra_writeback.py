"""
Step 36: Execute strictly governed Phase-4 DDRA ledger writeback following 100% of unanimous
Claude Opus + OpenAI Codex Phase-4 rulings (ZERO unilateral promotions to QUALIFIED!):
  1) Register `gaia_dr4_aenfree_eccentric_epoch_search_v2` strictly PROVISIONAL + record prospective
     holdout feedback (prospective trigger-rate gate PASSED 2/302=0.66% / 1/302=0.33% in-scope;
     kept PROVISIONAL pending in-envelope positive sensitivity & G in (8.5, 11.0) coverage).
  2) Record Phase-4 Gate P2-D Clause-3 FAIL (9/295 = 3.05%) on `gaia_dr4_aenfree_eccentric_epoch_search_v1`.
  3) Register `gaia_dr4_bright_red_zp_chain_v1` strictly PROVISIONAL + record Gate P1-C feedback
     (Milliquas anchor -6.38+/-3.38 uas, chi2/dof=0.97; model-dependent candidate faint-bridge colour
     association +16.61+/-5.16 / +13.93+/-5.79 uas/mag; VLBI +/-51 uas uninformative).
  4) Verify entire SHA-256 chain (`python -B -m ddra feedback verify`) & save cryptographic receipt.
"""
import hashlib, json, os, subprocess, sys, time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
RES = os.path.join(BASE, "results")
PRE = os.path.join(BASE, "pre_registration")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

bundle_path = os.path.join(COUNCIL, "PHASE4_DUAL_AUDIT_BUNDLE_20261207.md")
bundle_sha = hashlib.sha256(open(bundle_path, "rb").read()).hexdigest()

with open(LEDGER, "r", encoding="utf-8") as f:
    prev_lines = [json.loads(l) for l in f if l.strip()]
prev_seq = prev_lines[-1]["seq"]
head_sha = prev_lines[-1]["entry_sha"]
print(f"Live DDRA head before Phase-4 writeback: seq={prev_seq}, sha={head_sha}")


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


# 1. Record honest Phase-4 Gate P2-D Clause-3 FAIL on v1 (keeping v1 PROVISIONAL / superseded)
m_v1 = {
    "git_lock_commit": "8a0d1aa05c8107086835a2f8a74d182b2b149a6e",
    "k_sys_locked": 1.33, "thr_dbic_ecc": 10.0,
    "calib_clean_n": 240, "calib_clean_stdz_oe_tb_sd": [0.808, 0.926, 0.787],
    "calib_bright_n": 55, "calib_bright_stdz_oe_tb_sd": [0.929, 1.076, 1.020],
    "sys_matched_nulls_fpr": 5.0 / 300.0, "sys_matched_nulls_w95": [0.0071, 0.0384],
    "real_star_fpr_no_ipd": 9.0 / 295.0, "real_star_w95": [0.0161, 0.0570],
    "known_nss_orbits_recall": 21.0 / 21.0, "known_nss_p_exact_5pct": 21.0 / 21.0,
    "emp_res_inj_power_snr2p5": 159.0 / 160.0, "emp_res_inj_p_exact_5pct": 0.9434,
    "vma2_emp_res_0p10mas_power_circ_ecc": [0.96, 0.90],
    "auditors_verdict": "PROVISIONAL_CLAUSE3_FAILED_SUPERSEDED_BY_V2",
}
fm_v1 = (
    "Remains PROVISIONAL (Clause 3 FAILED). Passed 4/5 Gate P2-D clauses at k_sys=1.33, thr=10.0: "
    "12-pixel calib, 5/300=1.67% matched nulls (CI [0.71,3.84]%), 21/21=100% blind NSS orbits (100% <5% P), "
    "and 99.4% empirical-residual power (94.3% <5% P). Failed Clause 3 fresh real-star trigger rate without IPD "
    "cut: 9/295=3.05% (CI [1.61,5.70]% > 2.5%/5.0%). Forensics showed 9/9 triggers had ipd_gof_harmonic_amplitude>=0.175 "
    "(blends, G=3.39 giant kap Ser, BP-RP=7.18 LPV); superseded by IPD-gated v2."
)
assert len(fm_v1) < 580
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_aenfree_eccentric_epoch_search_v1",
    "--experiment-id", "gaia_dr4_frontiers_p4_20261207_gate_p2d_v1",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.62",
    "--metrics-json", json.dumps(m_v1),
    "--author", "Gemini", "--auditor", "Claude_Opus_med+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", bundle_sha, "--audit-artifact-ref", bundle_path,
    "--failure-mechanism", fm_v1,
    "--lesson", (
        "In Gaia DR4, RUWE < 1.2 alone admits unresolved IPD harmonic blends (ipd_gof_harmonic_amplitude >= 0.175) "
        "and G < 4 convective giants that produce coherent AEN-free epoch triggers; explicit IPD gating is mandatory."
    ),
    "--ledger-chain-head", head_sha,
])
head_sha = refresh_head()

# 2. Register `gaia_dr4_aenfree_eccentric_epoch_search_v2` STRICTLY AS PROVISIONAL (unanimous ruling!)
run_ddra([
    "feedback", "register-method",
    "--method-id", "gaia_dr4_aenfree_eccentric_epoch_search_v2",
    "--title", "Gaia DR4 IPD-Clean AEN-Free Eccentric Keplerian Epoch Search Engine (v2)",
    "--category", "C02_DATA_HYGIENE_DIAGNOSTICS",
    "--domain", "astro_cosmology",
    "--mechanism", (
        "Refines v1 (p3_epoch_engine.py SHA256 42F12AF7, k_sys=1.33, thr_dbic_ecc=10.0, 300 Rayleigh freqs + "
        "top-5 exact Thiele-Innes eccentric refinement) with an explicit pre-registered IPD-clean applicability "
        "envelope on gaiadr4.gaia_source all_source_astrometry stars: 5.0 <= G <= 16.0, RUWE < 1.20, "
        "ipd_gof_harmonic_amplitude < 0.15, ipd_frac_multi_peak <= 2, operational period scope P in [10, 400] d."
    ),
    "--novelty", (
        "Prospective pre-registered confirmatory holdout (git lock 3fbdf2e, 0-byte post-lock diff, zero overlap "
        "with 555 prior Phase-3/v1 stars across 12/12 pixels) passed the pooled candidate trigger-rate gate: "
        "2/302=0.66% all-period (95% CI [0.18,2.38]%), 1/302=0.33% in-scope [10,400]d (CI [0.06,1.85]%), 0/65 bright."
    ),
    "--claim-boundary", (
        "PROVISIONAL ONLY per unanimous Claude Opus + Codex audit (pooled prospective trigger-rate gate PASSED; "
        "full QUALIFIED blocked until in-envelope positive sensitivity is demonstrated via empirical-residual "
        "injections on the 302 v2 hosts / non-NULL all_source_astrometry IPD lookup and G in (8.5,11.0) coverage)."
    ),
    "--callable-ref", "gaia_dr4_frontiers_20261207/scripts/30b_p4_v2_ipd_clean_confirmatory_holdout.py",
    "--author", "Gemini",
])
head_sha = refresh_head()

m_v2 = {
    "git_lock_commit": "3fbdf2e00533ac7bffec561ff20633927209512b",
    "post_lock_diff_bytes": 0,
    "zero_overlap_blacklist_n": 555,
    "prospective_n_total": 302, "prospective_base_pixels": 12,
    "prospective_clean_n": 237, "prospective_bright_n": 65,
    "all_period_trigger_rate": 2.0 / 302.0, "all_period_w95": [0.0018, 0.0238],
    "in_scope_10_400_trigger_rate": 1.0 / 302.0, "in_scope_10_400_w95": [0.0006, 0.0185],
    "bright_trigger_rate": 0.0, "bright_w95": [0.0, 0.0558],
    "out_of_envelope_nss_orbits_det": 22.0 / 22.0, "out_of_envelope_nss_p_exact_5pct": 21.0 / 22.0,
    "in_envelope_nss_orbits_n": 0,
    "clean_sample_g_min": 10.998,
    "auditors_verdict": "PROVISIONAL_PROSPECTIVE_FPR_PASSED_IN_ENVELOPE_SENSITIVITY_PENDING",
}
fm_v2 = (
    "Kept PROVISIONAL per unanimous Claude Opus + Codex ruling. Prospective pooled trigger-rate gate PASSED on "
    "302 fresh zero-overlap stars (2/302=0.66% all-P, CI [0.18,2.38]%; 1/302=0.33% in [10,400]d, CI [0.06,1.85]%; "
    "0/65 bright). Single blocking defect: 0/22 known NSS orbits passed ipd_ha<0.15 because ipd_gof_harmonic_amplitude "
    "is NULL in gaia_source for non-all_source_astrometry rows, leaving in-envelope positive sensitivity unmeasured "
    "(plus G in (8.5,11.0) gap and 0/65 bright upper-CI 5.58%)."
)
assert len(fm_v2) < 580
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_aenfree_eccentric_epoch_search_v2",
    "--experiment-id", "gaia_dr4_frontiers_p4_20261207_v2_prospective_holdout",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.84",
    "--metrics-json", json.dumps(m_v2), "--beats-baseline",
    "--author", "Gemini", "--auditor", "Claude_Opus_med+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", bundle_sha, "--audit-artifact-ref", bundle_path,
    "--failure-mechanism", fm_v2,
    "--lesson", (
        "Pre-registering IPD gating on a disjoint confirmatory holdout cut real-star trigger rate from 3.05% to "
        "0.66% (0.33% in-scope), but qualification requires measuring positive sensitivity strictly inside the exact "
        "same selection envelope (including explicit NULL-IPD handling for non-all_source_astrometry rows)."
    ),
    "--ledger-chain-head", head_sha,
])
head_sha = refresh_head()

# 3. Register `gaia_dr4_bright_red_zp_chain_v1` STRICTLY AS PROVISIONAL (unanimous ruling!)
run_ddra([
    "feedback", "register-method",
    "--method-id", "gaia_dr4_bright_red_zp_chain_v1",
    "--title", "Gaia DR4 Milliquas-Anchored Wide-Binary Bright-Red Parallax Zero-Point Chain",
    "--category", "C02_DATA_HYGIENE_DIAGNOSTICS",
    "--domain", "astro_cosmology",
    "--mechanism", (
        "Three-step external parallax zero-point transport for Gaia DR4 bright stars: (1) Milliquas VII/290 "
        "Type=='Q*' (z>0.05, |pm|/sig<3, RUWE<1.25) QSO anchor z_QSO(G); (2) wide-binary faint bridge linking "
        "G~18.4 to G~13.5 with explicit WLS colour/magnitude sensitivity modeling; (3) Cepheid-matched bright "
        "wide-binary step (G 6-11.3, 1D-G & 2D-(G,BP-RP), Galactic-plane |b|<20 vs >=20 stability)."
    ),
    "--novelty", (
        "Anchors DR4 faint parallax ZP to 1,396 Milliquas type-Q QSOs (z(18.43)=-6.38+/-3.38 uas, chi2/dof=0.97) "
        "and exposes a reproducible, model-dependent colour association in the faint wide-binary bridge (+16.61+/-5.16 "
        "uas/mag, 3.22sig 2-reg WLS; +13.93+/-5.79, 2.40sig with primary terms; +17.48+/-5.01, 3.49sig Huber)."
    ),
    "--claim-boundary", (
        "PROVISIONAL ONLY per unanimous Claude Opus + Codex audit. Do NOT claim external H0 qualification: faint-bridge "
        "colour extrapolation causes a ~31 uas chain ambiguity (+41.1+/-12.1 vs +10.4+/-8.8 uas) unresolved by "
        "Groenewegen VLBI/HST (chi2/dof=15.2, +/-51 uas uninformative); colour slope is an unreplicated candidate anomaly."
    ),
    "--callable-ref", "gaia_dr4_frontiers_20261207/scripts/31_p4_gate_p1c_bright_zp_qualified.py",
    "--author", "Gemini",
])
head_sha = refresh_head()

m_zp = {
    "git_lock_commit": "0c7d56ba9ddbab5e863a575996d56db4c145feb9",
    "milliquas_n": 1396, "milliquas_pixels": 11, "milliquas_chi2_dof": 0.966,
    "z_qso_at_18p43_uas": [-6.38, 3.38],
    "bridge_n_fitted": 1926,
    "bridge_col_slope_2reg_wls": [16.61, 5.16, 3.22],
    "bridge_col_slope_with_primaries": [13.93, 5.79, 2.40],
    "bridge_col_slope_core_1p5_3p2": [24.58, 7.75, 3.17],
    "bridge_col_slope_huber": [17.48, 5.01, 3.49],
    "bright_wb_1d_G_uas": [-3.48, 1.17], "bright_wb_2d_G_col_uas": [-2.83, 1.05],
    "plane_diff_lowb_minus_hib_uas": [-2.07, 1.43],
    "zp_off_chain_A_extrap_uas": [41.12, 12.14], "zp_off_chain_B_direct_uas": [10.44, 8.80],
    "vlbi_bright_n": 46, "vlbi_corr_minus_vlbi_uas": [-15.16, 51.03], "vlbi_chi2_dof": 15.17,
    "auditors_verdict": "PROVISIONAL_CHROMATIC_BRIDGE_AMBIGUITY_VLBI_UNINFORMATIVE",
}
fm_zp = (
    "Registered strictly PROVISIONAL per unanimous Claude Opus + Codex audit. Milliquas type-Q QSO anchor "
    "(N=1,396, z(18.43)=-6.38+/-3.38 uas, chi2/dof=0.97) and bright-WB Galactic-plane stability (-2.07+/-1.43 uas) "
    "are clean, but a model-dependent faint-bridge colour association (+16.61+/-5.16 uas/mag 2-reg; +13.93+/-5.79 "
    "with primaries; +17.48+/-5.01 Huber) creates a 30.7 uas chain ambiguity (+41.1 vs +10.4 uas) that "
    "underpowered Groenewegen VLBI/HST (+/-51 uas, chi2/dof=15.2) cannot resolve."
)
assert len(fm_zp) < 580
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_bright_red_zp_chain_v1",
    "--experiment-id", "gaia_dr4_frontiers_p4_20261207_gate_p1c",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.60",
    "--metrics-json", json.dumps(m_zp),
    "--author", "Gemini", "--auditor", "Claude_Opus_med+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", bundle_sha, "--audit-artifact-ref", bundle_path,
    "--failure-mechanism", fm_zp,
    "--lesson", (
        "Bridging blue faint QSOs (BP-RP~0.65) to intermediate stars via red M-dwarf wide-binary secondaries "
        "(BP-RP~2.5) is vulnerable to a ~14-17 uas/mag colour-dependent parallax-difference slope; external "
        "bright-star qualification requires a blue-star faint bridge or <10 uas independent bright parallaxes."
    ),
    "--ledger-chain-head", head_sha,
])

# 4. Verify entire DDRA SHA-256 chain!
verify_out = run_ddra(["feedback", "verify"])

with open(LEDGER, "r", encoding="utf-8") as f:
    final_lines = [json.loads(l) for l in f if l.strip()]

receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "git_lock_commits": {
        "p4_initial": "139cd55a9d39908dc0128910bc1192e3c3ee7eb8",
        "p4_io_sampling_amendment": "0c7d56ba9ddbab5e863a575996d56db4c145feb9",
        "p4_script30_shard_amendment": "8a0d1aa05c8107086835a2f8a74d182b2b149a6e",
        "p4_v2_prospective_lock": "3fbdf2e00533ac7bffec561ff20633927209512b",
    },
    "manifest_path": os.path.join(PRE, "MANIFEST_P4.sha256"),
    "audit_bundle_path": bundle_path,
    "audit_bundle_sha256": bundle_sha,
    "prev_ledger_seq": prev_seq,
    "prev_ledger_head": prev_lines[-1]["entry_sha"],
    "new_ledger_seq": final_lines[-1]["seq"],
    "new_ledger_head": final_lines[-1]["entry_sha"],
    "total_entries": len(final_lines),
    "entries_added_seq": [e["seq"] for e in final_lines if e["seq"] > prev_seq],
    "methods_registered_provisional": [
        "gaia_dr4_aenfree_eccentric_epoch_search_v2",
        "gaia_dr4_bright_red_zp_chain_v1",
    ],
    "methods_promoted_qualified": [],
    "verify_output": verify_out,
}
rec_path = os.path.join(RES, "ddra_phase4_writeback_receipt.json")
with open(rec_path, "w", encoding="utf-8") as f:
    json.dump(receipt, f, indent=2)
print(f"\nSAVED PHASE-4 CRYPTOGRAPHIC RECEIPT -> {rec_path}")
print(f"NEW LEDGER HEAD: seq={receipt['new_ledger_seq']}, sha={receipt['new_ledger_head']}")
