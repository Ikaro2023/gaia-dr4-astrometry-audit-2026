"""
Build immutable Round-2 Independent Audit Bundle (verbatim Claude Opus + Codex gpt-6.1-sol
+ Post-Audit P0/P1 Remediation Verification), compute SHA-256, execute DDRA closed-loop
write-back (1 PROVISIONAL method + 1 dev feedback + 4 REVISED dead-ends DEAD-22..DEAD-25),
and verify the SHA-256 hash chain via `python -B -m ddra feedback verify`.
"""
import hashlib
import json
import os
import subprocess
import sys

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206"
COUNCIL = os.path.join(BASE, "council")
RES = os.path.join(BASE, "results")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")

with open(os.path.join(COUNCIL, "r2_claude_opus.md"), "r", encoding="utf-8") as f:
    claude_r2 = f.read()
with open(os.path.join(COUNCIL, "r2_chatgpt_gpt61.md"), "r", encoding="utf-8") as f:
    codex_r2 = f.read()
with open(os.path.join(RES, "remediation_claude_codex_part2.json"), "r", encoding="utf-8") as f:
    rem2 = json.load(f)

# 1. Write immutable Audit Bundle
bundle_path = os.path.join(COUNCIL, "R2_INDEPENDENT_AUDIT_BUNDLE_20261206.md")
bundle_text = f"""# Round-2 Independent Adversarial Audit & Remediation Bundle (`kervella_gaia_dr4_r1_20261206`)

- **Date (UTC):** 2026-12-06
- **Independent Auditors:** Claude Opus (`--model opus --effort high`, 22,162 bytes, blind via stdin) and OpenAI Codex (`gpt-6.1-sol`, `model_reasoning_effort=high`, 36,146 bytes, blind via stdin).
- **Unanimous Method Verdict:** `PROVISIONAL` (`DEVELOPMENT_REVIEW` on `dev` split — NOT promoted to `QUALIFIED` / `V4_INDEPENDENT_REPLICATED` until 50-control epoch validation, injection-recovery false-positive calibration, and locked holdout).
- **Unanimous Dead-End Verdicts:** `REVISE` on `DEAD-22`, `DEAD-23`, `DEAD-24`, `DEAD-25` — all four revised verbatim to the narrowed empirical scope mandated by both auditors.

---

## PART A — POST-AUDIT P0/P1 REMEDIATION & RETRACTIONS EXECUTED

1. **Firewall (`Claude P0-1`, `Codex G7/G8/G9`):** Dropped `E4_Microlens_PiE_Underflow` (deterministic catalog defect, no stochastic null) and deleted the `POPPER` product `2.17e267` completely (overlapping DACE tests + circular `E1` + invalid `E4`). Firewall outputs are kept strictly per-claim and exploratory (not confirmatory pre-registered FWER).
2. **Track 1A — DACE & `NearestStarsDynamics` (`Claude P0-5/P0-7`, `Codex A4/A5/A6/A7`):**
   - Retracted HARPS-2015 attribution (`Theil-Sen` without Barnard's Star and with no y-cut gives `slope = -0.011 [-0.326, +0.283]`, `intercept = +0.186 m/s/yr`, ruling out both HARPS-only and uniform uncorrected secular acceleration; mechanism deferred to epoch-level DACE refit).
   - Retracted "6/6 northern M dwarfs completely flat" after exact `D/sqrt(12)` + empirical noise Monte Carlo check: only 3/6 (`GJ 1151`, `G 144-25`, `G 111-47`) show strong Gaia RVS tension (`GJ 1151` `D=2.50 km/s`, `Abbe=1.245`, `P<2e-4`), while `G 203-42`, `Ross 64`, and `Ross 1015` lie within Gaia per-transit scatter.
   - Replaced "4,300x geometric impossibility" on Tabit with exact isotropic LOS fine-tuning probability `P(|sin psi| < 2.3e-4) ~ 2.7e-8` (plus short-period aliasing caveat).
3. **Track 1B — `van Maanen's Star` & `DEAD-22` (`Claude P1-4/P1-5/P1-8/P2-1/P2-2`, `Codex B4/B6/B7/B10`):**
   - Collapsed 711 CCDs into **81 independent transit-averaged points** (`max(e_formal, e_empirical)`): `6p` (1D PM-parallel perspective) wins `BIC = 134.17` (`rv_astrom = -15.17 +/- 3.71 km/s`) vs `5p` (`146.46`), `7p` (`134.85`), `9p` (`143.51`), `7p+Kep(P=6.238d, e=0.685, k=11/12)` (`144.09/148.49`), and official NSS accel `(+0.615, -1.180)` yields `chi2 = 63,998 (chi2/dof = 842.1)`!
   - Interleaved 5-fold transit CV still favors `7p` (`1.439`) over `5p` (`1.749`) and `9p` (`1.520`).
   - Free-period circular scan (`2–1000 d`, 2,000 trials) peaks at `P = 10.39 d` (marginal after look-elsewhere, distinct from `6.238 d`).
   - Verified raw-epoch 5p reproduces `AW Per` (`0.9247 +/- 0.0127` vs official `0.9269 +/- 0.0154 mas`, `2.2 uas`!).
   - Stratified `OrbitalAlternativeJerk` (`N=4,534` across 400 shards) into Top-50 `mu*plx` (`0.5616 +/- 0.0505`) and Top-50 `mu^2*plx` (`0.6001 +/- 0.0497`) vs isotropic `0.6366` — zero excess even in the extreme high-PM tail.
4. **Track 1E — WD Gravitational Redshift (`Claude P0-6`, `Codex E2/E3`):** Downgraded strictly to an open future spectroscopy collaboration idea; explicitly acknowledge `beta = 1.372 +/- 0.129` is in `2.9 sigma` tension with GR (`chi2 = 12.4`, 2 dof).
5. **Track 2 — `PAIR_M1` & `vari_microlensing` (`Claude P0-2/P1-10/P1-13/P1-14/P1-17`, `Codex M1/M3/M7/M9/L1`):**
   - Verified `total_mass_from_separation_au / our M_tot_min == 1.000000` (IQR `[1.000000, 1.000000]`), proving exact `acceleration_diff` vector identity.
   - **Added model-free, non-circular central-force alignment test (`Claude P1-13`):** Heavy `med radius_vector_acceleration_angle = 51.71 deg` (`69.1% > 30 deg`) vs Control `2.81 deg` (`5.0% > 30 deg`, **`MW p = 8.71e-15`**), and `accelerations_angle = 154.9 deg` vs `174.8 deg` (`MW p = 2.05e-12`).
   - Joint 5,000-draw MC with exact cubic `1/plx^3` coupling + 2x error inflation (`Claude P1-14`): **`58/68 (85.3%)`** Heavy still violate `Gamma_K <= 1` at one-sided 3-sigma (vs `3/60 = 5.0%` Control). Reconciled all 10 non-strict-violated rows (`1550495567656818560` is `0.269"`, `ipd_mp = 57%`, `blend = 26%`).
   - `BD+67 381` transit-level split-half PA rotation with `sqrt(chi2/dof)` covariance scaling: **`-50.2 +/- 7.7 deg (6.5 sigma)`**.
   - `vari_microlensing`: verified `600` rows have **nonzero** `paczynski2_parallax_east != 0` with literal `error == 0.0`, plus `320` rows with `0 < err_tot < 1e-4` down to `2.17e-19` (`1.74e-18` 5th pct) — singular-covariance / boundary-clamping error collapse (not unfitted `pi_e == 0`). Downgraded the 7 filtered rows to "clean candidates pending lens-luminosity bounds" and dropped the `1e242` e-value.
6. **Track 3 — VIM Cepheids & DCEP Population (`Claude P0-3/P1-19/P1-20`, `Codex C1/C4/C6/C7`):**
   - **Withdrew VIM flux-dilution causal claim:** `Spearman(peak_to_peak_g, sigma_D) = -0.691 (p = 1.18e-5)` and `SNR |D|/sigma_D` shows NO correlation (`rho = -0.223, p = 0.220`), confirming Claude `P0-3` / Codex `C1`!
   - Resolved `AW Per` 5p raw-epoch offset (`0.9247 +/- 0.0127` vs `0.9269 +/- 0.0154 mas`), computed exact combined sigma vs `1.092 +/- 0.029 mas` (`comb_err = 0.0465, +0.26s`, noting `1.092 mas` provenance must be authenticated directly in Evans/Gallenne/Kervella before citing to Kervella).
   - Withdrew broad Galactic `H0 > 1%` exclusion and degenerate bootstrap CI; report strictly as `2/59 (3.4%)` NSS/VIM-replaced in a 75-shard non-calibrator DCEP sample.
7. **Track 4 — Wide Binaries (`Claude P0-4/P1-21/P1-22`, `Codex W1/W2/W6/W8`):**
   - **Retracted "40% hidden SB1 smoking gun":** Observed `|dRV| >= 2 km/s` is `27/69 (39.1%)` vs **pure Gaia RVS noise expectation `25.6/69 (37.1%)`** (`med drv_err = 2.30 km/s`; `0/69` exceed `3 sigma` above noise+orbital velocity!).
   - Verified forward Newtonian MC simulation (`N=100,000`) shows `|dRV|<2 km/s` differential bias between `5–20 kAU` and `0.2–1 kAU` is only `-0.54%`.
   - Verified scale-invariant & quality-only cuts with sky-region cluster bootstrap: `drv_err < 1.5` alone (`0.988 +/- 0.135`, CI `[0.75, 1.31]`), separation-dependent `|dRV|<3*sqrt(err^2+vc^2)` (`0.973 +/- 0.130`, CI `[0.74, 1.28]`), Gold (`0.999 +/- 0.099`, CI `[0.87, 1.27]`) — all null, Newton/MOND inconclusive in 36 regions.
8. **Track 5 — AGB/Mira (`Claude P1-24`, `Codex AGB1`):** Removed misused ICP causal-parent interpretation (`l_ph = AEN*d` depends deterministically on environment `d`); narrowed `DEAD-24` strictly to raw AEN floor dominance on distant high-latitude LPVs.

---

## PART B — VERBATIM ROUND-2 AUDIT #1: CLAUDE OPUS (`--model opus --effort high`)

{claude_r2}

---

## PART C — VERBATIM ROUND-2 AUDIT #2: OPENAI CODEX (`gpt-6.1-sol`, `high`)

{codex_r2}
"""
with open(bundle_path, "w", encoding="utf-8") as f:
    f.write(bundle_text)
bundle_sha = hashlib.sha256(bundle_text.encode("utf-8")).hexdigest()
print(f"Wrote immutable audit bundle: {bundle_path}")
print(f"Bundle size: {len(bundle_text)} bytes | SHA-256: {bundle_sha}")

# 2. Read current ledger head SHA
with open(LEDGER, "r", encoding="utf-8") as f:
    lines = [json.loads(l) for l in f if l.strip()]
head_sha = lines[-1]["entry_sha"]
print(f"Current DDRA ledger entries: {len(lines)} | chain head: {head_sha}")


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


# 3. Register method (C02_DATA_HYGIENE_DIAGNOSTICS per Claude P2-11)
run_ddra([
    "feedback", "register-method",
    "--method-id", "gaia_dr4_kepler_closure_and_epoch_veto_v1",
    "--title", "Gaia DR4 Kepler-Closure, Central-Force Alignment, and Transit-Level Raw-Epoch Diagnostic Veto",
    "--category", "C02_DATA_HYGIENE_DIAGNOSTICS",
    "--domain", "astro_cosmology",
    "--mechanism", (
        "Three-layer astrometric consistency veto: (1) dimensionless Newtonian Kepler-closure ratio "
        "Gamma_K = (|a_diff|/plx)*s_AU^2 / (G*(m1+m2)) <= 1 (numerically identical to NssResolvedPair "
        "total_mass_from_separation_au/(m1+m2) to 1e-6) with joint cubic-parallax Monte Carlo error "
        "propagation; (2) model-free central-force & antiparallelism geometry test "
        "(radius_vector_acceleration_angle, accelerations_angle) independent of mass and parallax; "
        "(3) transit-averaged WLS 5p/6p/7p/9p/Keplerian refit with interleaved 5-fold CV and "
        "split-half acceleration PA rotation on EpochAstrometryGoldenSample."
    ),
    "--novelty", (
        "Combines model-free central-force vector alignment (51.7 deg vs 2.8 deg, p=8.71e-15), "
        "cubic-parallax Monte Carlo Kepler closure, and transit-averaged raw-epoch refitting to flag "
        "two-body mass-ratio inconsistencies in Gaia DR4 NssMasses/NssMultipleOrbits."
    ),
    "--claim-boundary", (
        "PROVISIONAL (dev-stage). Gamma_K <= 1 and central-force alignment are necessary (not sufficient) "
        "Newtonian two-body consistency checks; violations flag two-body inconsistency without uniquely "
        "identifying the physical cause without follow-up. Control sample shows 3/60 (5%) 3-sigma violations. "
        "Requires 50-control epoch benchmark, injection-recovery false-positive calibration, full acceleration "
        "covariance, datamodel flag verification, and locked-holdout evaluation before QUALIFIED promotion."
    ),
    "--callable-ref", "kervella_gaia_dr4_ddra_20261206/scripts/gaia_dr4_forensic_methods.py",
    "--author", "Gemini",
])

# 4. Record empirical feedback (HONEST PROVISIONAL: split=dev, disposition=DEVELOPMENT_REVIEW!)
metrics = {
    "pair_m1_heavy_N": 68,
    "pair_m1_ctrl_N": 60,
    "pair_m1_mc3s_x1_heavy": 59,
    "pair_m1_mc3s_x2_heavy": 58,
    "pair_m1_mc3s_x2_ctrl": 3,
    "pair_m1_med_rad_vec_angle_heavy_deg": 51.71,
    "pair_m1_med_rad_vec_angle_ctrl_deg": 2.81,
    "pair_m1_rad_vec_mw_p": 8.71e-15,
    "pair_m1_accel_angle_mw_p": 2.05e-12,
    "bd67_381_transit_pa_rot_deg": -50.2,
    "bd67_381_transit_pa_rot_err_deg": 7.7,
    "van_maanen_81tr_6p_bic": 134.17,
    "van_maanen_81tr_5p_bic": 146.46,
    "van_maanen_81tr_nss_accel_chi2": 63998.44,
    "aw_per_69tr_5p_plx_mas": 0.9247,
    "aw_per_official_5p_plx_mas": 0.9269,
    "r2_claude_verdict": "PROVISIONAL",
    "r2_codex_verdict": "PROVISIONAL",
}
run_ddra([
    "feedback", "record-feedback",
    "--method-id", "gaia_dr4_kepler_closure_and_epoch_veto_v1",
    "--experiment-id", "kervella_gaia_dr4_r1_20261206_dev_provisional",
    "--domain", "astro_cosmology",
    "--split", "dev",
    "--disposition", "DEVELOPMENT_REVIEW",
    "--reward", "0.55",
    "--metrics-json", json.dumps(metrics),
    "--beats-baseline",
    "--author", "Gemini",
    "--auditor", "Claude_Opus_high+Codex_gpt61_sol_high",
    "--audit-artifact-sha256", bundle_sha,
    "--audit-artifact-ref", bundle_path,
    "--failure-mechanism", (
        "Both blind Round-2 auditors unanimously voted PROVISIONAL (not QUALIFIED): requires "
        "50-control raw-epoch validation, injection-recovery calibration explaining 5% control rate, "
        "full Gaia DR4 correlation-matrix propagation, datamodel verification of NssMasses.flag and "
        "physical_flags, and fresh locked-holdout evaluation."
    ),
    "--lesson", (
        "Blind multi-model auditing caught circular m2-selection stats (replaced by mass-free 51.7 vs 2.8 deg "
        "central-force test, p=8.71e-15), intra-transit CCD correlation (fixed via 81-transit WLS), "
        "VIM Rice/sigma_D bias (rho=-0.691), RVS noise behind wide-binary |dRV|>=2 (37.1% noise), "
        "and invalid E4/POPPER e-value multiplication."
    ),
    "--ledger-chain-head", head_sha,
])

# 5. Record ALL FOUR REVISED Dead-Ends (DEAD-22..DEAD-25) strictly honoring BOTH auditors!
dead_ends = [
    (
        "DEAD-22",
        "Aggregate PM-Collinearity Search in Gaia DR4 NssAccelerationAstro and OrbitalAlternativeJerk",
        (
            "Aggregate PM-collinearity tests across NssAccelerationAstro (N=32,498, Z=-0.21 sigma) and "
            "OrbitalAlternativeJerk (N=4,534 across 400 shards, ~27% of DR4; mean|cos|=0.6323+/-0.0046, "
            "Top-50 mu*plx=0.5616+/-0.0505, Top-50 mu^2*plx=0.6001+/-0.0497 vs isotropic 0.6366) detect "
            "no population-level excess at the stated power. Rare individual high-PM failures (e.g. van "
            "Maanen's Star, where NSS accel implies ~940 km/s perspective motion) remain unresolved."
        ),
        "scripts/05c_orbital_jerk_bug_deepdive.py + scripts/14e_finish_p0_remediation.py (400 shards, stratified Top-50 mu*plx and mu^2*plx tails); R2 Claude Opus + Codex REVISE applied.",
        "Always stratify perspective-acceleration diagnostics on high mu*plx and mu^2*plx tails with explicit effect-size CIs; never extrapolate single high-PM outliers to global catalog bugs.",
    ),
    (
        "DEAD-23",
        "Heavy (m2 > 3 M_sun) Gaia DR4 NssMasses PAIR_M1 Dark Black-Hole Population",
        (
            "Reported heavy PAIR_M1 masses (N=68) exhibit severe two-body inconsistency and multiplicity "
            "contamination and cannot substantiate a clean dark-BH population: 59/68 (58/68 even under 2x "
            "uncertainty inflation in cubic-parallax MC) exceed Newtonian Gamma_K <= 1 at one-sided 3 sigma "
            "(vs 3/60 = 5% Control), model-free median radius_vector_acceleration_angle is 51.71 deg vs "
            "2.81 deg Control (MW p=8.71e-15), and all 10 non-strict-violated rows are MSC/WDS triples "
            "(BD+67 381 showing -50.2+/-7.7 deg transit-level PA rotation) or <0.30 arcsec blends (26-60% IPD). "
            "Does not astrophysically prove 0/68 systems hide a compact object inside a triple."
        ),
        "data/pair_m1_all68_vs_60ctrl_geom.parquet + scripts/14d/14e (non-circular central-force angle p=8.71e-15, 2x-inflated joint MC 58/68, 10/10 survivor audit); circular m2-selection stats removed per R2 Claude P0-2 + Codex M4.",
        "Never use NssMasses PAIR_M1 m2 = m1|a1|/|a2| without checking Gamma_K = total_mass_from_separation_au/(m1+m2) <= 1, radius_vector_acceleration_angle, accelerations_angle, and <0.35 arcsec IPD blending.",
    ),
    (
        "DEAD-24",
        "Physical Photocentre Convection Scaling from Raw Gaia DR4 AEN on Distant High-Latitude LPVs",
        (
            "Converting raw astrometric_excess_noise to physical length (l_ph = AEN * d) on distant "
            "high-latitude LPVs (N=64 caliper-matched) is measurement-floor dominated (Spearman(l_ph, dist_kpc) "
            "= +0.649, p=4.44e-5; Spearman(l_ph, log_R) = +0.040, p=0.825) and unsuitable for inferring "
            "convection-cell radius scaling. Removed misused ICP causal-parent attribution (l_ph depends "
            "deterministically on environment d); does not refute convection astrometry in nearby Miras."
        ),
        "data/agb_lpv_convection_matched.parquet + scripts/10c; R2 Claude P1-24 + Codex AGB1 narrowed wording applied.",
        "Never convert floor-limited angular AEN to physical AU length across wide distance ranges, and never run ICP when Y is a deterministic function of the environment variable.",
    ),
    (
        "DEAD-25",
        "Unvetoed/RVS-Uncleaned Gaia DR4 Wide-Binary +27% MOND Boost as Modified-Gravity Evidence",
        (
            "The raw +27.1% (p=4.01e-13) wide-binary v_tilde boost at 5-20 kAU across 36 DR4 regions "
            "(N=3,279) is not robust to DR4 astrometric, CMD, and RVS-precision selection: requiring "
            "drv_err < 1.5 km/s alone yields 0.988+/-0.135 (cluster CI [0.75, 1.31]), separation-dependent "
            "|dRV|<3*sqrt(err^2+vc^2) yields 0.973+/-0.130 (CI [0.74, 1.28]), and |dRV|<2 km/s yields "
            "0.999+/-0.099 (CI [0.87, 1.27], MW p=0.88). Removed '40% hidden SB1 smoking gun' (37.1% of "
            "|dRV|>=2 is pure Gaia RVS noise, med drv_err=2.30 km/s) and 'complete decomposition'; "
            "selection-corrected Newton/MOND discrimination remains inconclusive at N=24-42 pending all-sky scaling."
        ),
        "data/wide_binaries_dr4_36reg_exact3d.parquet (7.01M DR4 stars, 36 regions) + scripts/11b/14a/14d/14e (100k Newton forward sim -0.54% bias, RVS noise check 37.1%, region cluster bootstrap); R2 Claude P0-4/P1-21 + Codex W1-W8 applied.",
        "Always check expected pure-RVS-noise fraction before interpreting |dRV|>=2 km/s as SB1 contamination, forward-model velocity cuts, and use sky-region cluster bootstrap CIs.",
    ),
]

for de_id, title, mech, ev, fw in dead_ends:
    run_ddra([
        "feedback", "record-dead-end",
        "--dead-end-id", de_id,
        "--title", title,
        "--domain", "astro_cosmology",
        "--failure-mechanism", mech,
        "--evidence", ev,
        "--firewall", fw,
        "--related-method", "gaia_dr4_kepler_closure_and_epoch_veto_v1",
    ])

# 6. Verify entire SHA-256 hash chain + print status!
verify_out = run_ddra(["feedback", "verify"])
status_out = run_ddra(["feedback", "status"])

# Save cryptographic receipt
with open(LEDGER, "r", encoding="utf-8") as f:
    final_lines = [json.loads(l) for l in f if l.strip()]
receipt = {
    "audit_bundle_path": bundle_path,
    "audit_bundle_sha256": bundle_sha,
    "prev_ledger_head": head_sha,
    "new_ledger_head": final_lines[-1]["entry_sha"],
    "new_ledger_seq": final_lines[-1]["seq"],
    "total_entries": len(final_lines),
    "verify_output": verify_out,
}
with open(os.path.join(RES, "ddra_writeback_receipt.json"), "w", encoding="utf-8") as f:
    json.dump(receipt, f, indent=2)
print("\nSAVED CRYPTOGRAPHIC RECEIPT -> results/ddra_writeback_receipt.json")
print("NEW LEDGER HEAD:", receipt["new_ledger_head"], "SEQ:", receipt["new_ledger_seq"])
