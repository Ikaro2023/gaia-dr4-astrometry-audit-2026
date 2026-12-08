"""
Step 28: Build Immutable Phase-3 Dual-Auditor & Remediation Bundle
(`council/PHASE3_DUAL_AUDIT_BUNDLE_20261207.md`), execute strictly governed DDRA writeback
following EVERY unanimous decision of Claude Opus + OpenAI Codex (ZERO unilateral promotions;
standalone epoch engine registered strictly PROVISIONAL; both combined methods remain PROVISIONAL;
unanimously warranted narrowed DEAD-45 & DEAD-46 allocated at next free global IDs after DEAD-44),
verify the full SHA-256 chain via `python -B -m ddra feedback verify`, and save
`results/ddra_phase3_writeback_receipt.json`.
"""
import hashlib, json, os, subprocess, sys, time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
RES = os.path.join(BASE, "results")
PRE = os.path.join(BASE, "pre_registration")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

dossier_txt = open(os.path.join(COUNCIL, "PHASE3_AUDIT_DOSSIER_20261207.md"), "r", encoding="utf-8").read()
claude_txt = open(os.path.join(COUNCIL, "audit_phase3_claude_opus.md"), "r", encoding="utf-8").read()
codex_txt = open(os.path.join(COUNCIL, "audit_phase3_codex_gpt61.md"), "r", encoding="utf-8").read()
manifest_txt = open(os.path.join(PRE, "MANIFEST_P3.sha256"), "r", encoding="utf-8").read()
rem3 = json.load(open(os.path.join(RES, "p3_final_audit_remediations.json"), "r", encoding="utf-8"))

bundle_path = os.path.join(COUNCIL, "PHASE3_DUAL_AUDIT_BUNDLE_20261207.md")
bundle_text = f"""# Gaia DR4 Frontiers Phase-3 (Git-Locked Qualification Battery) — Immutable Dual-Auditor & Remediation Bundle

- **Date (UTC):** {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
- **Workspace:** `{BASE}`
- **Git Pre-Registration Lock Commit:** `f9fe21c69004b932cdf8c2d37a72d6b4e0441dc3`
- **Git Execution Commit:** `66b17f30df3583a0e666be156f4260661c0e0a02`
- **Blind Independent Auditors (Run in Parallel via `scripts/26_run_phase3_blind_council.py`):**
  1. **Claude Opus** (`--model opus --effort high --tools ""`, 18,202 bytes, 308.6 s)
  2. **OpenAI Codex** (`gpt-6.1-sol`, `model_reasoning_effort=high`, 18,006 bytes, 391.5 s, full repo/git/parquet/ledger inspection)
- **Strict Unanimous Governance Decisions Applied (ZERO Unilateral Overrides):**
  - `gaia_dr4_kepler_closure_and_epoch_veto_v1`: **REMAINS `PROVISIONAL`** (Gate P2-C failed; distant `s>100 AU` observation logged strictly as exploratory hypothesis `H-P3-S100`, NOT a qualified scope).
  - `gaia_dr4_aenfree_eccentric_epoch_search_v1`: **NEW STANDALONE METHOD REGISTERED STRICTLY AS `PROVISIONAL`** (simulation-validated detection utility; requires pre-registered Gate `P2-D` — disjoint real-star empirical FPR `N>=200`, bright-regime injections, `1.33x` systematics-matched nulls, and P-recovery — before `QUALIFIED`).
  - `gaia_dr4_parallax_bias_and_alias_veto_v1`: **REMAINS `PROVISIONAL`** (requires external Milliquas/SDSS QSO ID, matched bridge endpoints, bright external parallax truth; general bulk alias enrichment failed).
  - **`DEAD-45` & `DEAD-46`** (next free global IDs after `DEAD-44`, per Codex live-ledger check): **RECORDED WITH NARROWED AUDITOR-MANDATED SCOPES.**

---

## PART A — FINAL PHASE-3 REMEDIATION LOG (`scripts/27_p3_final_remediation_and_manifest.py`)

1. **R1-Z1..Z4 (Explicit ZP Sign Proof + Magnitude-Matched Anchor + Full Transfer Budget):**
   - Exact sign algebra (confirmed consistent by Codex): defining residual bias $z = \\varpi_{{\\rm corr}} - \\varpi_{{\\rm true}}$ with $\\varpi_{{\\rm corr}} = \\varpi_{{\\rm DR4}} - \\texttt{{tentative\\_parallax\\_bias}}$ and $\\Delta\\varpi = \\varpi_{{\\rm corr}}(\\text{{bright}}) - \\varpi_{{\\rm corr}}(\\text{{faint}})$, telescoping gives $z_{{\\rm bright}} = z_{{\\rm QSO}} + \\Delta\\varpi_{{\\rm bridge}} + \\Delta\\varpi_{{\\rm WB}} = +4.33 - 0.68 - 2.15 = +1.50\\,\\mu\\mathrm{{as}}$, so additive Cepheid correction is $\\texttt{{zp\\_off}} = -z_{{\\rm bright}} = -1.50\\,\\mu\\mathrm{{as}}$.
   - Adding intrinsic 10-pixel spatial floor `5.85 uas` + `5.0 uas` colour-transfer systematic (`+-8.38 uas` total):
     - **Pooled-QSO realistic budget:** `zp_off = -1.50 +- 8.38 uas` -> `H0_MW = 73.76 +- 1.31` (full ladder `+-1.59`).
     - **Magnitude-matched bright-QSO anchor (`G 15-18.8: -0.32+-3.47` + `G2[17.5,18.8) +0.34+-2.50`, `+-8.86 uas` total):** `zp_off = +2.13 +- 8.86 uas` -> `H0_MW = 74.30 +- 1.41` (full ladder `+-1.67`).
2. **R2-B4 (Exact Period-Recovery Breakdown across `156` High-SNR Detections):**
   - Overall `<10%` of `P_true`: `84.0%` (`<5%` or `2x/0.5x` alias: `76.3%`).
   - Short/intermediate periods `P < 400 d` (`N = 104`): **`94.2%`** within `10%`!
   - Long baseline-approaching periods `P >= 400 d` (`N = 52`): `63.5%` (`33/52`, degraded by 7p quadratic-baseline absorption).
3. **R4-W1/W2 (Symmetric All-`1,553` FREE-`m_s` Forward-Modeled Mocks — Eliminating Wide-Only Asymmetric Cleaning & Fixed-Prior Sensitivity):**
   - Observed symmetric `N = 1,553` free-`m_s`: `dlnL = +2.43` (`Newton ms = 0.881`, `QUMOND ms = 0.877`).
   - `150 + 150` free-`m_s` forward mocks (`86.0%` power at `alpha=0.05`): `Newton+PhysTrip med = -4.56 [-10.91, +2.76]` (`P >= obs = 0.0397`); `QUMOND+EFE med = +4.87 [-3.09, +13.70]` (`P <= obs = 0.2252`).
   - Honest final framing: **inconclusive, with a mild prior-sensitive preference for QUMOND (`+2.43, p=0.040` free `m_s` vs `+0.39, p=0.060` under `N(1,0.05)`), while BOTH models show a `-12%` mass-scale tension (`m_s ~ 0.88`).**
4. **G-2 (Cryptographic Manifest `pre_registration/MANIFEST_P3.sha256`, 26 Files):**

```text
{manifest_txt.strip()}
```

---

## PART B — FULL PHASE-3 AUDIT DOSSIER SUBMITTED BLINDLY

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
print(f"Wrote immutable Phase-3 dual-audit bundle: {bundle_path} ({len(bundle_text)} bytes)")
print(f"Bundle SHA-256: {bundle_sha}")

with open(LEDGER, "r", encoding="utf-8") as f:
    prev_lines = [json.loads(l) for l in f if l.strip()]
prev_seq = prev_lines[-1]["seq"]
head_sha = prev_lines[-1]["entry_sha"]
print(f"Live DDRA ledger head before Phase-3 writeback: seq={prev_seq}, sha={head_sha}")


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


# 1. Register standalone `gaia_dr4_aenfree_eccentric_epoch_search_v1` STRICTLY AS PROVISIONAL!
run_ddra([
    "feedback", "register-method",
    "--method-id", "gaia_dr4_aenfree_eccentric_epoch_search_v1",
    "--title", "Gaia DR4 AEN-Free Rayleigh-Matched Eccentric Keplerian Epoch Search Engine",
    "--category", "C02_DATA_HYGIENE_DIAGNOSTICS",
    "--domain", "astro_cosmology",
    "--mechanism", (
        "Standalone epoch-astrometry orbital search split from parent gaia_dr4_kepler_closure_and_epoch_veto_v1 "
        "(git lock f9fe21c6, p3_epoch_engine.py SHA256 42F12AF7): collapses AGIS along-scan transits strictly "
        "without agis_source_excess_noise (include_aen=False), orthogonalizes against 7p baseline via QR, scans "
        "300 Rayleigh-matched linear frequencies (P in [6, 1800] d), and refines top-5 peaks over exact eccentric "
        "Thiele-Innes basis (e in {0, 0.25, 0.50, 0.70} x 16 T0 phases) with 7*ln(N) BIC penalty at threshold 10.0."
    ),
    "--novelty", (
        "Provides a reproducible, git-locked, AEN-free eccentric epoch-astrometry search utility validated across "
        "1,250 synthetic trials (40 real DR4 scan laws, 4 null families incl. Student-t5 & correlated OU+wobble) "
        "plus multi-split calibration (odd/even, time-block, scan-direction) on N=239 Golden Sample stars."
    ),
    "--claim-boundary", (
        "PROVISIONAL simulation-validated detection utility only (NOT qualified for real-star operational vetting). "
        "Excluded for RUWE > 1.2 (where AEN-free std(z) ~ 3.1x). Promotion requires Gate P2-D: multi-pixel + bright "
        "real-star empirical FPR (N>=200 disjoint stars), 1.33x systematics-matched nulls, and >=90% P-recovery."
    ),
    "--callable-ref", "gaia_dr4_frontiers_20261207/scripts/p3_epoch_engine.py",
    "--author", "Gemini",
])
head_sha = refresh_head()

# 2. Record PROVISIONAL dev feedback on `gaia_dr4_aenfree_eccentric_epoch_search_v1`
m_ep = {
    "git_lock_commit": "f9fe21c69004b932cdf8c2d37a72d6b4e0441dc3",
    "git_exec_commit": "66b17f30df3583a0e666be156f4260661c0e0a02",
    "p3_epoch_engine_sha256": "42f12af788ed56a78df231500619519f8f5d0369846c2fbff5b80d7429b7e7e2",
    "parent_method_id": "gaia_dr4_kepler_closure_and_epoch_veto_v1",
    "calib_clean_n": 120, "calib_clean_oe_stdz": 1.052, "calib_clean_tb_stdz": 1.238, "calib_clean_sd_stdz": 1.329,
    "calib_bright_n": 59, "calib_bright_oe_stdz": 1.195, "calib_bright_tb_stdz": 1.088, "calib_bright_sd_stdz": 1.293,
    "calib_ruwe_n": 60, "calib_ruwe_oe_stdz": 3.179, "calib_ruwe_chi2_dof": 7.22,
    "unified_thr_dbic_ecc": 10.0,
    "null_pooled_fpr_600": 2.0 / 600.0, "null_wobble_fpr_150": 2.0 / 150.0, "null_t5_fpr_150": 0.0,
    "blind_power_snr_ge2p5": 156.0 / 157.0,
    "period_rec_10pct_all": 0.840, "period_rec_10pct_P_lt400d": 0.942, "period_rec_10pct_P_ge400d": 0.635,
    "real_vma2_obs_dbic_ecc": 1.256, "real_vma2_0p10mas_ecc0685_power": 0.92,
    "auditors_verdict": "PROVISIONAL_SIMULATION_UTILITY_ONLY",
}
fm_ep = (
    "Registered strictly PROVISIONAL per unanimous Claude Opus + Codex audit. Numerical Gate P2-A/B criteria "
    "passed (clean OE std(z)=1.052, bright N=59, pooled FPR 2/600=0.33% at dBIC_ecc>10, SNR>=2.5 power 99.4%, "
    "P<400d 10%-recovery 94.2%). Missing Gate P2-D before QUALIFIED: all 40 scan laws came from base pixel 0 "
    "(G=10-16, no bright injections), time/scan splits show 1.24-1.33x inflation above synthetic wobble nulls, "
    "and empirical real-star FPR on N>=200 fresh clean/bright stars has not yet been measured."
)
assert len(fm_ep) < 590
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_aenfree_eccentric_epoch_search_v1",
    "--experiment-id", "gaia_dr4_frontiers_p3_20261207_gate2ab_dev",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.78",
    "--metrics-json", json.dumps(m_ep), "--beats-baseline",
    "--author", "Gemini", "--auditor", "Claude_Opus_high+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", bundle_sha, "--audit-artifact-ref", bundle_path,
    "--failure-mechanism", fm_ep,
    "--lesson", (
        "Strictly AEN-free multi-split calibration exposes ~1.24-1.33x time/scan inflation in clean/bright stars "
        "and 3.1x unmodeled scatter in RUWE 1.2-2.0; qualifying real-star orbital vetting requires matching this "
        "inflation in nulls and testing real-star empirical FPR across multiple sky pixels and bright gated regimes."
    ),
    "--ledger-chain-head", head_sha,
])
head_sha = refresh_head()

# 3. Record PROVISIONAL dev feedback on `gaia_dr4_kepler_closure_and_epoch_veto_v1` (Gate P2-C FAILED!)
m_p2c = {
    "unseen_pairm1_n": 710, "fresh_vs_p2_n": 413, "reused_p2_n": 297, "dev_overlap": 0, "base_pixels": 12,
    "lit_triples_msc_sb9_n": 40, "lit_recall_dyn_or": 4.0 / 40.0, "lit_fresh_only_recall": 3.0 / 18.0,
    "lit_or_vs_14_quiet_rv": 0.41, "lit_or_vs_670_nonlit": 0.54, "lit_auroc_gamma_k": 0.463,
    "quiet_rv_fpr": 3.0 / 14.0, "rvs_blended_rate": 378.0 / 710.0,
    "exploratory_H_P3_S100_med_sep_au_true": 300.76, "exploratory_H_P3_S100_med_sep_au_false": 17.49,
    "auditors_verdict": "REMAIN_PROVISIONAL_GATE_P2C_FAILED",
}
fm_p2c = (
    "Remains PROVISIONAL per unanimous audit: pre-registered external-truth Gate P2-C FAILED on 710 unseen "
    "PAIR_M1 pairs (413 fresh + 297 reused from Phase-2, zero dev overlap): Tokovinin MSC+SB9 recall is only "
    "4/40=10.0% (3/18 fresh-only, OR=0.41 vs 14 quiet-RV / 0.54 vs 670 non-lit, AUROC=0.463), and quiet-RV "
    "FPR is 3/14=21.4% (upper CI 48%). RVS flags are slit-blended on 53% of tight pairs. Exploratory s>100 AU "
    "inconsistency observation logged strictly as hypothesis H-P3-S100 (NOT a qualified scope); triple-classifier use retired as DEAD-45."
)
assert len(fm_p2c) < 590
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_kepler_closure_and_epoch_veto_v1",
    "--experiment-id", "gaia_dr4_frontiers_p3_20261207_gate2c_fail_dev",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.30",
    "--metrics-json", json.dumps(m_p2c),
    "--author", "Gemini", "--auditor", "Claude_Opus_high+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", bundle_sha, "--audit-artifact-ref", bundle_path,
    "--failure-mechanism", fm_p2c,
    "--lesson", (
        "Endogenous m2 separation in PAIR_M1 does NOT transfer to general external hierarchical-triple detection "
        "(10% recall on MSC+SB9); keep PAIR_M1 Dyn_OR strictly as an unvalidated conditional 2-body-consistency "
        "warning (H-P3-S100) and never use tight-pair Gaia RVS flags as unblended spectroscopic truth."
    ),
    "--ledger-chain-head", head_sha,
])
head_sha = refresh_head()

# 4. Record PROVISIONAL dev feedback on `gaia_dr4_parallax_bias_and_alias_veto_v1` (Gate P1-A + P1-B)
m_p1 = {
    "qso_zero_pm3_n": 10418, "qso_base_pixels": 10, "qso_corr_wmean_uas": 4.33, "qso_corr_se_uas": 2.11,
    "qso_bright_G15_18p8_uas": -0.32, "qso_sky_scatter_uas": 8.87, "qso_intrinsic_spatial_uas": 5.85,
    "faint_bridge_n": 1928, "faint_bridge_uas": -0.68, "faint_bridge_se_uas": 2.35,
    "faint_bridge_col_split_uas": [-9.86, 3.25],
    "red_wb_G6_11p3_n": 943, "red_wb_max_bprp": 3.895, "red_wb_ceph_wt_uas": -2.15, "red_wb_ceph_wt_se_uas": 0.97,
    "zp_off_pooled_qso_uas": -1.50, "zp_off_pooled_full_se_uas": 8.38, "h0_mw_pooled_full_budget": 73.76, "h0_mw_pooled_full_ladder_se": 1.59,
    "zp_off_magmatched_uas": 2.13, "zp_off_magmatched_full_se_uas": 8.86, "h0_mw_magmatched": 74.30,
    "alias_holdout_n": 10968, "alias_sb1_eb_rate": 0.2044, "alias_low_snr_orb_rate": 0.1838, "alias_low_snr_or": 0.876,
    "alias_alt_orb_rate": 0.2098, "alias_alt_or": 1.033,
    "auditors_verdict": "REMAIN_PROVISIONAL_BULK_ALIAS_FAILED",
}
fm_p1 = (
    "Remains PROVISIONAL per unanimous audit. Gate P1-A measured 10,418 zero-PM QSOs (+4.33+/-2.11), 1,928 "
    "faint-bridge WBs (-0.68+/-2.35), and 943 red bright WBs up to BP-RP=3.90 (-2.15+/-0.97), giving zp_off="
    "-1.50+/-8.38 uas (H0_MW=73.76+/-1.31; mag-matched +2.13+/-8.86 -> 74.30), but skipped external Milliquas "
    "cross-match, has mismatched intermediate node G/colour medians, and lacks external bright parallax truth. "
    "Gate P1-B FAILED general bulk alias enrichment (18.4-21.0% vs 20.44% SB1/EB -> DEAD-46)."
)
assert len(fm_p1) < 590
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_parallax_bias_and_alias_veto_v1",
    "--experiment-id", "gaia_dr4_frontiers_p3_20261207_gate1_dev",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.55",
    "--metrics-json", json.dumps(m_p1),
    "--author", "Gemini", "--auditor", "Claude_Opus_high+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", bundle_sha, "--audit-artifact-ref", bundle_path,
    "--failure-mechanism", fm_p1,
    "--lesson", (
        "Expanding QSOs to 10 pixels with PM purity + 654 K-giant WBs reversed Phase-2's small-N fluctuations "
        "(DR4 tentative_parallax_bias is accurate to ~few uas modulo 8-9 uas transport/spatial budget); general "
        "DR4 Orbital solutions show no bulk scan-law alias spike over the 20.4% SB1/EB baseline."
    ),
    "--ledger-chain-head", head_sha,
])

# 5. Record unanimously warranted, narrowed DEAD-45 & DEAD-46 (next free global IDs after DEAD-44)!
de45_mech = (
    "Frozen PAIR_M1 Dyn_OR (Kepler_2x_MC 100k-draw p<0.00135 OR Geom_Angle) failed pre-registered general "
    "hierarchical-triple classification on 710 unseen Gaia DR4 PAIR_M1 pairs across 12/12 base pixels (413 "
    "fresh + 297 reused from Phase-2, zero dev overlap): recall on externally associated Tokovinin MSC (Nc>=3) "
    "+ SB9 literature triples is only 4/40=10.0% (95% CI [4.0, 23.1]%; 3/18 fresh-only), AUROC(Gamma_K)=0.463, "
    "OR=0.41 vs 14 quiet-RV controls (3/14=21.4% FPR) and OR=0.54 [0.19, 1.55] vs 670 non-literature pairs. "
    "RVS-flag adjudication is non-informative due to slit blending on tight pairs."
)
assert len(de45_mech) < 590, f"de45 len={len(de45_mech)}"
run_ddra([
    "feedback", "record-dead-end",
    "--dead-end-id", "DEAD-45",
    "--title", "Frozen PAIR_M1 Dyn_OR as a General Hierarchical-Triple Classifier on Gaia DR4 Resolved Pairs",
    "--domain", "astro_cosmology",
    "--failure-mechanism", de45_mech,
    "--evidence", (
        "gaia_dr4_frontiers_20261207/scripts/22 + 22b (p3_gate2c_external_truth_pairm1_holdout.parquet, N=710 "
        "unseen pairs, 40 MSC+SB9 positives, git lock f9fe21c6); unanimously warranted & scoped by Claude Opus + Codex."
    ),
    "--firewall", (
        "Do NOT deploy PAIR_M1 Kepler_2x_MC or Geom_Angle as a general hierarchical-triple classifier or claim "
        "high triple recall from endogenous PAIR_M1 m2 splits; do not use tight-pair Gaia RVS flags as unblended truth."
    ),
    "--related-method", "gaia_dr4_kepler_closure_and_epoch_veto_v1",
])

de46_mech = (
    "Frozen 4-harmonic scan-law period-window filter ([63.0, 91.3, 126.0, 182.6 d] +/- 5%) failed to achieve "
    "registered contamination enrichment on bulk Gaia DR4 NssTwoBodyOrbit solutions inside P in [35, 250] d "
    "across 48 sky shards (10 base pixels, N=10,968 unseen orbits, zero dev overlap): Low-SNR Orbital (sig<10) "
    "triggered 696/3787=18.38% (OR=0.876, 95% CI [0.765, 1.004]) and OrbitalAlternative triggered 64/305=20.98% "
    "(OR=1.033, CI [0.769, 1.389]) vs true spectroscopic/eclipsing SB1+SB2+EB baseline 415/2030=20.44%, both "
    "excluding OR>=1.5 while discarding ~20% of true orbits. Dark-tail enrichment is dev-only (holdout N=3)."
)
assert len(de46_mech) < 590, f"de46 len={len(de46_mech)}"
run_ddra([
    "feedback", "record-dead-end",
    "--dead-end-id", "DEAD-46",
    "--title", "Frozen 4-Harmonic Scan-Law Period-Window Filter as a Bulk Gaia DR4 NssTwoBodyOrbit Veto",
    "--domain", "astro_cosmology",
    "--failure-mechanism", de46_mech,
    "--evidence", (
        "gaia_dr4_frontiers_20261207/scripts/23 (p3_gate1b_alias_holdout_orbits.parquet, N=10,968 orbits in "
        "P=[35, 250] d, git lock f9fe21c6); unanimously warranted & scoped by Claude Opus + Codex."
    ),
    "--firewall", (
        "Do NOT apply the 4-harmonic +/-5% period-window veto as a bulk contamination filter on general Gaia DR4 "
        "Orbital or OrbitalAlternative catalogs (it rejects ~20% of genuine orbits with no bulk enrichment)."
    ),
    "--related-method", "gaia_dr4_parallax_bias_and_alias_veto_v1",
])

# 6. Verify entire SHA-256 hash chain!
verify_out = run_ddra(["feedback", "verify"])

with open(LEDGER, "r", encoding="utf-8") as f:
    final_lines = [json.loads(l) for l in f if l.strip()]

receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "git_lock_commit": "f9fe21c69004b932cdf8c2d37a72d6b4e0441dc3",
    "git_exec_commit": "66b17f30df3583a0e666be156f4260661c0e0a02",
    "manifest_path": os.path.join(PRE, "MANIFEST_P3.sha256"),
    "audit_bundle_path": bundle_path,
    "audit_bundle_sha256": bundle_sha,
    "prev_ledger_seq": prev_seq,
    "prev_ledger_head": prev_lines[-1]["entry_sha"],
    "new_ledger_seq": final_lines[-1]["seq"],
    "new_ledger_head": final_lines[-1]["entry_sha"],
    "total_entries": len(final_lines),
    "entries_added_seq": [e["seq"] for e in final_lines if e["seq"] > prev_seq],
    "methods_registered_provisional": ["gaia_dr4_aenfree_eccentric_epoch_search_v1"],
    "dead_ends_added": ["DEAD-45", "DEAD-46"],
    "verify_output": verify_out,
}
rec_path = os.path.join(RES, "ddra_phase3_writeback_receipt.json")
with open(rec_path, "w", encoding="utf-8") as f:
    json.dump(receipt, f, indent=2)

print(f"\nSAVED PHASE-3 CRYPTOGRAPHIC RECEIPT -> {rec_path}")
print(f"NEW LEDGER HEAD: seq={receipt['new_ledger_seq']}, sha={receipt['new_ledger_head']}")
