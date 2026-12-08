"""
Step 8: Archive Immutable Dual-Audit & Remediation Bundle and Atomically Commit
All 5 Audited Entries (2 Strictly Classical Provisional Methods + 3 Falsified/Unproven
Quantum Dead-Ends) to the Cryptographic DDRA Feedback Ledger.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

BASE = Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_radical_methods_20261208")
COUNCIL = BASE / "council"
RES = BASE / "results"
DDRA_ROOT = Path(r"D:\BlobMath\BlobMath_20261201")
LEDGER = DDRA_ROOT / "ledgers" / "ddra_method_feedback.jsonl"

# Load verbatim R2 dossier + blind audits + remediations
r2_dossier = (COUNCIL / "R2_RADICAL_AUDIT_DOSSIER.md").read_text(encoding="utf-8")
r2_claude = (COUNCIL / "r2_audit_claude_opus.md").read_text(encoding="utf-8")
r2_codex = (COUNCIL / "r2_audit_chatgpt_gpt61.md").read_text(encoding="utf-8")
lean_log = (RES / "05c_lean4_axiom_audit.txt").read_text(encoding="utf-8")
m1_rem = json.loads((RES / "03c_method1_remediation.json").read_text(encoding="utf-8"))
m2_rem = json.loads((RES / "05c_method2_remediation.json").read_text(encoding="utf-8"))
m3_rem = json.loads((RES / "04b_method3_remediation.json").read_text(encoding="utf-8"))

bundle_text = f"""# IMMUTABLE DUAL BLIND AUDIT & REMEDIATION BUNDLE (GAIA DR4 RADICAL METHODS, 2026-12-08)

- **UTC:** {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
- **Workspace:** `{BASE}`
- **Auditors (Strictly Blind Read-Only Round 1 & Round 2):**
  - Claude Opus (`--model opus --effort high`, read-only `Read,Glob,Grep`)
  - OpenAI Codex / ChatGPT (`gpt-6.1-sol`, `model_reasoning_effort=medium`, read-only sandbox)
- **R2 Initial Verdict:** `HOLD_PENDING_FIXES` (zero P0 blockers from Claude; 2 P0 statistical issues on Method #3 QSO jackknife & Z2 propagation from ChatGPT + 5 P1 precision/scope items).
- **100% P0/P1 Remediation Applied & Verified Before DDRA Commit:**
  1. **P0-1 / P1-1 (Proper 12-HEALPix Delete-Region QSO Jackknife, `04b_remediate_method3_p0_p1.py`):**
     Recomputed over the 12 exact disjoint `base_pix` tiles (`N=58,371` clean QSOs), deleting ALL QSOs in tile k, dropping ALL pairs touching tile k at either endpoint, and re-estimating the leave-one-tile-out global IVW mean:
     - Pooled `<0.5 deg`: `V = -134.84 +/- 187.33 uas^2` (proper 12-pix JK SE vs naive `se_indep=79.02 uas^2`); 95% 1-sided JK UL `= 173.30 uas^2` (`sqrt=13.16 uas`), **does NOT exclude** an EDR3-scale `100 uas^2` small-angle floor!
     - Pooled `<1.0 deg`: `V = -73.51 +/- 61.59 uas^2` (proper 12-pix JK SE); 95% 1-sided JK UL `= 27.80 uas^2` (`sqrt=5.27 uas`, excludes `100 uas^2` at 1-deg scale).
  2. **P0-2 / P1-2 (Z2 Covariance Propagation):**
     Relabeled strictly as an **illustrative equal-weight uncancelled-floor sensitivity matrix** across common-mode cancellation `rho in {{1.0, 0.9, 0.5, 0.0}}` (at `rho=1.0` a spatially constant floor cancels completely and `Z2 = -2.66s`; at `rho=0.9` under the `<0.5 deg` 95% UL `Z2 = -1.90s`).
  3. **P1-3 & P2-4 (Matched Single-Edge G3.3 + Stronger Iterative Sequential-Deletion L2 Baseline on G3.5):**
     - Matched `N=900` paired trials on `K_{{3,3}}`: standardized L2 beats L1 by `+2.22 to +3.11 pp` (`95% CI` strictly `>0` across `b=4..10 uas`).
     - `N=1,000` paired trials on `K_6` (`lambda=5`, adjacent same-sign `12 uas`): One-pass L2 = `54.9%`, **Iterative Sequential-Deletion L2 = `96.4%`**, **One-shot L1 LAD = `98.2%`** (`+43.3 pp` CI `[40.2, 46.4]` vs 1-pass L2; **`+1.8 pp` CI `[0.5, 3.1]`** vs sequential-deletion L2).
     - Renamed classical Method #3 entry neutrally to `gaia_dr4_hodge_l1_calibration_graph_audit` (removing QEC branding).
  4. **P1-4 (Lean 4 Honest Scope Descriptions):**
     Updated `lean/RadicalMethodsTheorems.lean` docstring to state exact integer/finite-instance/abstract-order-lemma scope and fixed declaration name `k4_unique_single_edge_identifiable`. Recompiled cleanly (`EXIT 0`, zero `sorry`, zero `Classical.choice`, zero custom axioms).
  5. **P1-5 (Method #1 NUFFT Prior Art, Unregularized Per-Freq Accuracy, 10-Repeat Timings, Self-Consistent M*):**
     - Explicit prior art cited: Press & Rybicki (1989), Leroy (2012), Garrison et al. (2024 `nifty-ls`/FINUFFT).
     - Unregularized (`reg=0`) per-frequency median relative errors on `BD-13 103` (`M=2048`): `v = 3.74e-13`, `G = 3.59e-13`, `dchi2 = 5.42e-13` (well-conditioned `99.95%`; near-singular `kappa=1.2e5` at lowest frequency `f_1` disclosed).
     - Warmed-up 10-repeat CPU medians: `M=2048` speedup `3.88x` (`3.87 ms` vs `15.01 ms`), `M=16,384` `404,487 freqs/s`, `M=262,144` `307,591 freqs/s` (IQR `22.38 ms`).
     - Self-consistent conditional crossover with `q(M)=ceil(log2(M))` and log-M CPU scaling: `M* ~ 5.22e14` (`q=49` bits); unmeasured GPU `10^20` claim removed.
  6. **P1-6 (Method #2 Physics & Baseline Precision):**
     - Exact Brent-resolved singlet-triplet crossing: `B_c = 683.926 MG` (vs coarse linear `692.8 MG`).
     - Exact total spin certified across `0..1000 MG`: `<S^2>(Sz=0) = 0.000000` (true S=0 singlet), `<S^2>(Sz=-1) = 2.000000` (true S=1 triplet).
     - Exact pre-symmetrization Hermiticity residual `<= 5.83e-14 Ha` (`< 1e-13 Ha`); baseline accurately named Deterministic Epstein-Nesbet Selected-CI (`CIPSI`-style dense-H heuristic); `E_corr` labeled `E_min_diag_1bMO - E_FCI`; seed counts (`20/5/3`) and FCI-informed recovery explicitly disclosed.

---

## PART A — LEAN 4.16.0 VERIFICATION & AXIOM AUDIT (`results/05c_lean4_axiom_audit.txt`)

```text
{lean_log.strip()}
```

---

## PART B — ROUND-2 AUDIT DOSSIER (`council/R2_RADICAL_AUDIT_DOSSIER.md`)

{r2_dossier}

---

## PART C — VERBATIM STRICTLY BLIND R2 AUDIT: CLAUDE OPUS

{r2_claude}

---

## PART D — VERBATIM STRICTLY BLIND R2 AUDIT: OPENAI CODEX (`gpt-6.1-sol`)

{r2_codex}
"""

bundle_path = COUNCIL / "RADICAL_METHODS_DUAL_AUDIT_AND_REMEDIATION_BUNDLE_20261208.md"
bundle_path.write_text(bundle_text, encoding="utf-8", newline="\n")
b_sha = hashlib.sha256(bundle_path.read_bytes()).hexdigest()
print(f"Wrote immutable R2 audit+remediation bundle -> {bundle_path}\n  SHA-256 = {b_sha}")


def run_ddra(args: list[str]) -> str:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(DDRA_ROOT)
    cmd = [sys.executable, "-B", "-m", "ddra"] + args
    print(f"\n>>> DDRA: {' '.join(args[:4])} ...", flush=True)
    r = subprocess.run(cmd, cwd=str(DDRA_ROOT), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.stdout.strip():
        print(r.stdout.strip())
    if r.stderr.strip():
        print("STDERR:", r.stderr.strip())
    if r.returncode != 0:
        raise RuntimeError(f"DDRA command failed rc={r.returncode}: {args[:4]}")
    return r.stdout.strip()


def ledger_head() -> tuple[int, str]:
    lines = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    return int(lines[-1]["seq"]), str(lines[-1]["entry_sha"])


prev_seq, head_sha = ledger_head()
print(f"DDRA ledger head BEFORE commit: seq={prev_seq}, sha={head_sha}")

# ==============================================================================
# 1. REGISTER & RECORD FEEDBACK: CLASSICAL EXACT-G SCHUR-NUFFT (PROVISIONAL)
# ==============================================================================
run_ddra([
    "feedback", "register-method",
    "--method-id", "gaia_dr4_exact_schur_nufft_1d_astrometric_periodogram",
    "--title", "Exact-G(omega) Schur-Complement Type-1 NUFFT 1D Astrometric Periodogram (Classical, PROVISIONAL)",
    "--category", "C05_FEATURES_TRANSFORMATIONS",
    "--domain", "astro_cosmology",
    "--mechanism", (
        "Strictly classical O((n+M)log M) Type-1 Gaussian NUFFT (batched rfft over 19 real harmonic channels, "
        "sig_u=1.65, M_sp=12) evaluating the exact 4x4 Gram matrix G(omega)=G_0(2*omega)-C(omega)^T C(omega) "
        "and RHS v(omega) of Gaia DR4 1D along-scan astrometric periodograms via exact Schur complement against the 7p base design."
    ),
    "--novelty", (
        "Extends prior NUFFT fast-chi2 periodograms (Press & Rybicki 1989; Leroy 2012; Garrison et al. 2024 nifty-ls/FINUFFT) "
        "to the exact coupled 4-column Schur-complement along-scan Gaia design. On real BD-13 103 (M=2048, reg=0), "
        "median per-freq rel err is 3.74e-13 (v), 3.59e-13 (G), 5.42e-13 (dchi2); 10-repeat warmed-up CPU medians reach "
        "3.88x speedup at M=2048, 404.5k freqs/s at M=16,384, and 307.6k freqs/s (IQR 22.4 ms) at M=262,144."
    ),
    "--claim-boundary", (
        "STRICTLY CLASSICAL (zero quantum speedup). Approximate Gaussian gridding on uniform frequency grids; "
        "validated on 1 real DR4 star (BD-13 103, M=2048) with 99.95% well-conditioned (kappa<1e4) and near-singular "
        "kappa=1.2e5 at lowest frequency f_1 requiring tiny regularization (1e-10). PROVISIONAL pending multi-star holdout."
    ),
    "--callable-ref", "gaia_dr4_radical_methods_20261208/scripts/03c_remediate_method1_p1.py",
    "--author", "Gemini",
])
_, head_sha = ledger_head()

m1_metrics = {
    "validation_star": "BD-13_103_DR4",
    "validation_M": 2048,
    "median_per_freq_rel_err_v": m1_rem["unregularized_vs_regularized_M2048"]["median_per_freq_rel_err_v"],
    "median_per_freq_rel_err_G": m1_rem["unregularized_vs_regularized_M2048"]["median_per_freq_rel_err_G"],
    "median_per_freq_rel_err_dchi2_unreg": m1_rem["unregularized_vs_regularized_M2048"]["median_per_freq_rel_err_dchi2_unreg"],
    "speedup_M2048_10repeat_median": m1_rem["speedup_M2048_median"],
    "cpu_M16384_median_freqs_s": m1_rem["warmed_up_10repeat_cpu_timings"]["16384"]["median_freqs_per_s"],
    "cpu_M262144_median_freqs_s": m1_rem["warmed_up_10repeat_cpu_timings"]["262144"]["median_freqs_per_s"],
    "cpu_M262144_iqr_ms": m1_rem["warmed_up_10repeat_cpu_timings"]["262144"]["iqr_ms"],
}
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_exact_schur_nufft_1d_astrometric_periodogram",
    "--experiment-id", "gaia_dr4_radical_m1_20261208_schur_nufft_dev",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.86",
    "--metrics-json", json.dumps(m1_metrics), "--beats-baseline",
    "--author", "Gemini", "--auditor", "Claude_Opus_high+Codex_gpt61_sol_medium",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", str(bundle_path),
    "--lesson", (
        "Exact Schur-complement harmonic factorization turns 1D Gaia astrometric periodograms into 19-channel "
        "classical Type-1 NUFFTs (3.88x faster at M=2048, ~308k-404k freqs/s on CPU, ~4e-13 median rel error), "
        "raising the conditional crossover against quantum LCU/QSP to M* ~ 5.2e14."
    ),
    "--ledger-chain-head", head_sha,
])
_, head_sha = ledger_head()

# ==============================================================================
# 2. REGISTER & RECORD FEEDBACK: CLASSICAL HODGE+L1 CALIBRATION GRAPH AUDIT (PROVISIONAL)
# ==============================================================================
run_ddra([
    "feedback", "register-method",
    "--method-id", "gaia_dr4_hodge_l1_calibration_graph_audit",
    "--title", "Classical HodgeRank + L1 LAD Calibration Graph Bottleneck Audit & DR4 QSO V(theta) Diagnostic (PROVISIONAL)",
    "--category", "C02_DATA_HYGIENE_DIAGNOSTICS",
    "--domain", "astro_cosmology",
    "--mechanism", (
        "Strictly classical discrete HodgeRank (Jiang et al. 2011) + weighted L1 LAD convex LP audit of parallax "
        "zero-point calibration graphs (edge connectivity lambda(G), leverage h_e, standardized L2 vs sequential-deletion L2 "
        "vs one-shot L1 LAD), paired with proper 12-HEALPix delete-region jackknife QSO angular covariance V(theta)."
    ),
    "--novelty", (
        "Applied to real Gaia DR4 ZP-v5 (|V|=4, |E|=7): proves ||Hodge-GLS||=8.9e-16, exposes lambda(G)=2 with extreme "
        "single-point bottlenecks on e0_QSO (h=0.997) and e5_BrightWB (h=0.988), and flags e2_LMC_New_MS (3.03s). "
        "On real 58,371 DR4 QSOs, proper 12-tile delete-region JK gives V(<0.5 deg)=-134.8+-187.3 uas^2 (95% 1-sided UL "
        "173.3 uas^2, NOT excluding EDR3 100 uas^2) and V(<1.0 deg)=-73.5+-61.6 uas^2 (95% UL 27.8 uas^2). On K6 (lam=5, "
        "N=1000 paired), one-shot L1 (98.2%) beats 1-pass L2 (54.9%, +43.3 pp) and seq-deletion L2 (96.4%, +1.8 pp CI [0.5,3.1])."
    ),
    "--claim-boundary", (
        "STRICTLY CLASSICAL (zero QPU/QEC speedup; neutral naming). Z2 floor recalculation is an illustrative equal-weight "
        "sensitivity matrix over within-field cancellation rho (rho=1.0 cancels completely -> Z2=-2.66s; rho=0.9 -> -1.90s), "
        "NOT empirical proof of relaxation. For single corrupted edges (N=900 paired on K3,3), standardized L2 beats L1 by "
        "+2.2..3.1 pp. Lean 4 proofs cover finite integer matrices and K4/C4 certificates only (general 2k<lambda not formalized)."
    ),
    "--callable-ref", "gaia_dr4_radical_methods_20261208/scripts/04b_remediate_method3_p0_p1.py",
    "--author", "Gemini",
])
_, head_sha = ledger_head()

p05 = m3_rem["P0_1_P0_2_proper_delete_region_qso_vtheta"]["pooled_lt_0p5deg_proper_jk"]
p10 = m3_rem["P0_1_P0_2_proper_delete_region_qso_vtheta"]["pooled_lt_1p0deg_proper_jk"]
k6_adj = m3_rem["P1_3_G35_1000_trials_with_seq_deletion_L2"]["K6_lam5__Adj_SameSign_12uas"]
m3_metrics = {
    "real_zpv5_lambda_G": 2,
    "real_zpv5_bottleneck_leverages": {"e0_QSO": 0.9966, "e5_BrightWB": 0.9883},
    "real_zpv5_hodge_gls_diff": 8.88e-16,
    "dr4_qso_n_clean": 58371,
    "dr4_qso_V_lt0p5deg_proper12pix_jk_uas2": [p05["V_uas2"], p05["se_proper_delete_region_jk_uas2"]],
    "dr4_qso_V_lt0p5deg_95_1sided_UL_uas2": p05["V_95_one_sided_UL_jk_uas2"],
    "dr4_qso_V_lt1p0deg_proper12pix_jk_uas2": [p10["V_uas2"], p10["se_proper_delete_region_jk_uas2"]],
    "k6_lam5_2edge_adj_L2_1pass_pct": k6_adj["L2_onepass_pct"],
    "k6_lam5_2edge_adj_L2_seqdel_pct": k6_adj["L2_seq_deletion_pct"],
    "k6_lam5_2edge_adj_L1_pct": k6_adj["L1_LAD_pct"],
    "k6_lam5_L1_minus_seqdel_pp_ci95": [k6_adj["L1_minus_L2_seqdel_pp"], k6_adj["L1_minus_L2_seqdel_ci95_pp"]],
}
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_hodge_l1_calibration_graph_audit",
    "--experiment-id", "gaia_dr4_radical_m3_20261208_hodge_l1_qso_audit",
    "--domain", "astro_cosmology", "--split", "dev", "--disposition", "DEVELOPMENT_REVIEW", "--reward", "0.85",
    "--metrics-json", json.dumps(m3_metrics), "--beats-baseline",
    "--author", "Gemini", "--auditor", "Claude_Opus_high+Codex_gpt61_sol_medium",
    "--audit-artifact-sha256", b_sha, "--audit-artifact-ref", str(bundle_path),
    "--lesson", (
        "Proper 12-tile delete-region jackknife (SE=187.3 uas^2 vs naive indep SE=79.0 uas^2) reveals sparse 12-pix DR4 QSOs "
        "cannot exclude an EDR3-scale 100 uas^2 floor on <0.5 deg (UL=173.3 uas^2) while tightly bounding <1.0 deg (UL=27.8 uas^2). "
        "On lambda>=5 graphs, one-shot L1 LAD avoids 1-pass L2 masking (+43.3 pp) and edges sequential-deletion L2 (+1.8 pp)."
    ),
    "--ledger-chain-head", head_sha,
])
_, head_sha = ledger_head()

# ==============================================================================
# 3. RECORD DEAD-END #1: QUANTUM PHASE-COMPILED LCU/QSP ASTROMETRY
# ==============================================================================
run_ddra([
    "feedback", "record-dead-end",
    "--dead-end-id", "gaia_dr4_quantum_phase_compiled_lcu_qsp_astrometry",
    "--title", "Quantum Phase-Compiled LCU/QSP Astrometric Periodogram Speedup on Gaia DR4 (Architecture-Specific Dead-End)",
    "--domain", "quantum_astro",
    "--failure-mechanism", (
        "Three independent failures killed the proposed multiplier-free bit-compiled LCU/QSP design under the stated "
        "Ross-Selinger/Grover resource model: (1) Kapteyn truncation H=8 fails for e>=0.50 (e=0.80 needs H=64, e=0.95 needs H=256); "
        "(2) 4x4 Gram matrix G(omega) has kappa_max=99-801 on 3 real DR4 stars, causing 12.7-26.1% median error if factorized as |F|^2; "
        "(3) restoring exact profiled chi2 costs ~1.05e8 T-gates/mark at q=20, yielding a self-consistent conditional crossover "
        "M* ~ 5.2e14 (q=49 bits) vs classical Exact-G Schur-NUFFT (~308k-404k freqs/s on CPU)."
    ),
    "--evidence", (
        f"Verified in 03_method1_lcu_qsp_and_nufft.json, 03b_method1_signed_lcu_aer.json (10q ideal statevector unit test err=1.50e-14, "
        f"alpha=5.14), and 03c_method1_remediation.json (M* ~ 5.22e14 conditional projection; bundle SHA {b_sha[:16]})."
    ),
    "--firewall", (
        "Do NOT propose LCU/QSP phase-compiled oracles as a practical speedup for archived Gaia 1D astrometric periodograms; "
        "use classical Exact-G Schur-NUFFT instead. Scope: rejects this proposed architecture under stated resource model, "
        "not a universal complexity lower bound against all future quantum spectral algorithms."
    ),
    "--related-method", "gaia_dr4_exact_schur_nufft_1d_astrometric_periodogram",
])

# ==============================================================================
# 4. RECORD DEAD-END #2: ASTROMETRICALLY-CONSTRAINED SQD (AC-SQD) ADVANTAGE
# ==============================================================================
run_ddra([
    "feedback", "record-dead-end",
    "--dead-end-id", "gaia_dr4_ac_sqd_magnetic_wd_advantage",
    "--title", "Astrometrically-Constrained SQD (AC-SQD) Advantage for Magnetic White Dwarfs (Tested Proposal Dead-End)",
    "--domain", "quantum_astro",
    "--failure-mechanism", (
        "Two independent failures: (1) Physical category error in 'AC' coupling — stellar mass M and log g do NOT enter the "
        "electronic Hamiltonian H(B), and 0/19 real DR4 <10 pc WDs beat standard 0.05 dex log g via perspective-acceleration "
        "v_gr under Nauenberg EOS (van Maanen 2: 0.086 dex; magnetic LAWD 96: 0.313 dex; microlensed LAWD 37: 0.136 dex); "
        "(2) Although complex-Hermitian London-GIAO physics passes cleanly (|dE_GIAO|=1.78e-14 Ha, Brent-resolved singlet-triplet "
        "crossing B_c=683.93 MG with certified <S^2>=0.000 & 2.000, pre-sym Hermiticity<=5.83e-14 Ha), Qiskit Aer SQD handed exact "
        "FCI state amplitudes + FCI-informed recovery still loses to deterministic Epstein-Nesbet Selected-CI (CIPSI-style) at "
        "10% subspace on 16q D=784 (1.72x noiseless, 2.3x at p=1e-3 [5 seeds], 3.9x at p=1e-2 [5 seeds])."
    ),
    "--evidence", (
        f"Verified in 05a_method2_wd_ac_bounds.json, 05_method2_ac_sqd_vs_hci.json (12q D=225/120 & 16q D=784), "
        f"and 05c_method2_remediation.json (B_c=683.926 MG, exact <S^2>; bundle SHA {b_sha[:16]})."
    ),
    "--firewall", (
        "Never claim Gaia astrometric mass enters electronic H(B) or that NISQ/Aer complex-SQD outperforms classical Selected-CI "
        "on small magnetic active spaces (D<=784). Scope: empirical non-advantage on tested 2D D<=784 benchmarks, not an impossibility proof "
        "for larger strongly correlated molecules beyond classical CI reach."
    ),
])

# ==============================================================================
# 5. RECORD DEAD-END #3: 110D AP_XP QTDA SPEEDUP (LITERATURE-BASED)
# ==============================================================================
run_ddra([
    "feedback", "record-dead-end",
    "--dead-end-id", "gaia_dr4_apxp_110d_qtda_speedup",
    "--title", "110D Gaia BP/RP (ap_xp) Quantum Topological Data Analysis (QTDA) Speedup (Literature-Based Dead-End)",
    "--domain", "quantum_astro",
    "--failure-mechanism", (
        "Literature-based workload dead-end (quantum advantage not demonstrated; no empirical QPU run performed): "
        "QTDA estimates normalized Betti numbers beta_k/|S_k| to additive error and faces O(N^2) pairwise-distance / boundary-oracle "
        "loading overhead for archived tabular point clouds without exponentially large sparse clique structure "
        "(Berry et al., PRX Quantum 5, 010319, 2024; unanimous blind R1/R2 council assessment)."
    ),
    "--evidence", (
        f"Literature-based assessment documented in R1/R2 dual audits (Claude Opus + ChatGPT gpt-6.1-sol) and "
        f"04_method3_astroqec_and_qso_vtheta.json (bundle SHA {b_sha[:16]})."
    ),
    "--firewall", (
        "Do NOT propose QTDA as a practical speedup for archived Gaia DR4 110D BP/RP spectra without an explicit "
        "end-to-end oracle-loading and Betti-density resource analysis proving advantage over classical Ripser/Gudhi."
    ),
    "--related-method", "gaia_dr4_hodge_l1_calibration_graph_audit",
])

# Verify cryptographic hash chain integrity!
verify_out = run_ddra(["feedback", "verify"])
verify_json = json.loads(verify_out)
assert verify_json.get("passed") is True and verify_json.get("issues") == [], f"DDRA VERIFY FAILED: {verify_out}"

new_seq, new_head = ledger_head()
lines = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
added_seqs = [int(e["seq"]) for e in lines if int(e["seq"]) > prev_seq]

receipt = {
    "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "bundle_path": str(bundle_path),
    "bundle_sha256": b_sha,
    "prev_ledger_seq": prev_seq,
    "new_ledger_seq": new_seq,
    "new_ledger_head": new_head,
    "entries_added_seq": added_seqs,
    "entries_committed": [
        "gaia_dr4_exact_schur_nufft_1d_astrometric_periodogram (PROVISIONAL classical)",
        "gaia_dr4_hodge_l1_calibration_graph_audit (PROVISIONAL classical diagnostic)",
        "gaia_dr4_quantum_phase_compiled_lcu_qsp_astrometry (DEAD-END)",
        "gaia_dr4_ac_sqd_magnetic_wd_advantage (DEAD-END)",
        "gaia_dr4_apxp_110d_qtda_speedup (DEAD-END literature-based)",
    ],
    "verify": verify_json,
}
rec_path = RES / "08_ddra_radical_methods_receipt.json"
rec_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8", newline="\n")
print(f"\n=== DDRA COMMIT VERIFIED ===\n  prev_seq={prev_seq} -> new_seq={new_seq} (added {added_seqs})\n  passed={verify_json['passed']}, issues={verify_json['issues']}\n  SAVED {rec_path}")
