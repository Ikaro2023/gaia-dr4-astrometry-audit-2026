"""
03e_freeze_p3v3_prereg_lock.py
FREEZES THE IMMUTABLE SHA-256 PRE-REGISTRATION LOCK FOR STUDY P3-v3 STRICTLY BEFORE
FETCHING ANY GAIA DR4 PARALLAX, RUWE, OR EPOCH ASTROMETRY!
Incorporates ALL R1 pre-unblinding amendments from BOTH Claude Opus and ChatGPT gpt-6.1-sol.
"""
import hashlib, json, os, time
import pandas as pd

P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
OLD1 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\prog3_ep_ast_raw.parquet"
OLD2 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched\02b_blind_enriched_metadata.parquet"
OLD3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint\02_ungated_blind_metadata.parquet"

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""): h.update(ch)
    return h.hexdigest()

excl = sorted(set(pd.read_parquet(OLD1)["source_id"].astype(int)) | set(pd.read_parquet(OLD2)["source_id"].astype(int)) | set(pd.read_parquet(OLD3)["source_id"].astype(int)))
meta = pd.read_parquet(os.path.join(P3V3, "02b_p3v3_blind_metadata_with_indep_ir.parquet")).copy()
meta["source_id"] = meta["source_id"].astype(int)
assert len(set(meta["source_id"]) & set(excl)) == 0, "OVERLAP WITH PRIOR 463 STARS!"

pre_bal = json.loads(open(os.path.join(P3V3, "03_p3v3_pre_unblinding_balance_power.json"), "r", encoding="utf-8").read())
pre_adv = json.loads(open(os.path.join(P3V3, "03d_prelock_bivariate_and_adversarial_check.json"), "r", encoding="utf-8").read())

subpools = {sp: sorted(sub["source_id"].tolist()) for sp, sub in meta.groupby("subpool")}
all_miras = sorted(meta[meta["subpool"].str.contains("MIRA")]["source_id"].tolist())

lock = {
    "protocol_id": "P3_V3_FOV_RESOLVED_BIVARIATE_MIRA_LOCK",
    "locked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "strictly_classical": True,
    "zero_astrometry_columns_in_selection": True,
    "golden_sample_caveat": "Membership in Gaia DR4 EpochAstrometryGoldenSample is an archive selection criterion defined by ESA DPAC (may incorporate astrometric solution completeness/quality); no Gaia parallax, RUWE, AEN, or epoch astrometry values were inspected prior to this lock.",
    "blind_status": "LOCKED & SHA-256 HASHED STRICTLY BEFORE FETCHING ANY GAIA DR4 EPOCH ASTROMETRY, PARALLAX, OR RUWE!",
    "r1_blind_reviews_incorporated": ["r1_prereg_claude_opus.md", "r1_prereg_chatgpt_gpt61.md"],
    "excluded_prior_stars_count": len(excl),
    "excluded_prior_stars_sha256": hashlib.sha256(json.dumps(excl).encode()).hexdigest(),
    "frozen_input_and_code_sha256": {
        "p3v3_engine_py": sha256_file(os.path.join(P3V3, "p3v3_engine.py")),
        "blind_metadata_with_indep_ir": sha256_file(os.path.join(P3V3, "02b_p3v3_blind_metadata_with_indep_ir.parquet")),
        "blind_epoch_photometry": sha256_file(os.path.join(P3V3, "02_p3v3_blind_epoch_photometry_raw.parquet")),
    },
    "physical_definitions": {
        "theta_R_definition": "Stellar angular RADIUS (0.5 * limb-darkened angular diameter) in mas. Primary radius predictors: (1) theta_R_midir_indep (100% unsaturated space-based AKARI 9um / IRAS 12um flux proxy, coverage 140/140 Miras, Spearman=+0.940 with 2MASS) and (2) theta_R_2mass (Kervella+2004 / J-K surface brightness).",
        "sigma_2D_sky_definition": "Total 2D sky-plane vector photocenter RMS = sqrt(sigma_alpha^2 + sigma_delta^2) = sqrt(2) * A2 [mas], matching Chiavassa+2018 5-11% R_* convention.",
    },
    "cohorts": {
        "all_200_target_sids": sorted(meta["source_id"].tolist()),
        "all_140_fresh_orich_miras_sids": all_miras,
        "subpools": subpools,
        "matched_arm_A_mira_pairs": pre_bal["pairs_A_mira"],
        "matched_arm_B_bright_ctrl_pairs": pre_bal["pairs_B_bright_ctrl"],
        "balance_arm_A_pre_unblinding": pre_bal["balance_A_mira"],
        "balance_arm_B_pre_unblinding": pre_bal["balance_B_bright_ctrl"],
        "overlap_subset_counts_pre_unblinding": {
            "bprp_overlap_4p5_5p8": {"LARGE": 33, "MED": 23, "SMALL": 29, "BRIGHT_SRV": 15},
            "non_1yr_aliased_abs_P_minus_365_ge_40": {"LARGE": 41, "MED": 18, "SMALL": 40},
            "medG_ge_8p8": {"LARGE": 10, "MED": 14, "SMALL": 43, "BRIGHT_CEPH": 37, "BRIGHT_SRV": 15},
        },
    },
    "frozen_model_specification": {
        "fixed_effects_8p": "5p astrometry + 2p acceleration + RAW UNCENTERED physical colour_factor_al (exact span preserved; rank-revealing orthogonal check rel_orth > 1e-4, drops cf_al cleanly to 7p if clamped; ZERO silent ridge fallback in REML!).",
        "nuisance_smooth": "Standardized (dC*cf_al, dC, dC^2*cf_al, dG, dG^2, dG*sin/cos, dC*sin/cos, fov_sign, fov_sign*dC, fov_sign*dG), prior sd = 0.5 mas.",
        "nuisance_hardware_gates": "Physical Gaia DR4 hardware `gates` class indicators + gate*sin(psi) + gate*cos(psi) (reference = dominant gate on train mask; active iff >= 5 transits in class), unstandardized binary prior sd = 2.0 mas.",
        "visit_bivariate_covariance": "sfov^2 * K_vfov + svcom^2 * K_vcom (free rho_FOV in [-1, +1]!), successive-gap visit assignment (dt <= 2.0 d primary; sensitivity {1.0, 4.0} d), strict ESA 2-bit FOV assert (transit_id >> 15) & 0x03 in {0, 1}.",
        "nested_models_exact_faces": "M2_BV (A1=A2=0) < M3_1D_BV (A2==0.0 literally) < M3_SUM_BV optimizing exact null A2==0.0, explicit pure-2D boundary face A1==0.0 A2>0, and interior A1>0 A2>0, ell in [20, 600] d, A in [0, 5.0] mas; asserts |reml_ll(best_p) - best_ll| < 1e-6.",
        "bootstrap_and_mc": "B = 100 exact lower-triangular np.linalg.cholesky(S_1d + 1e-10 I) replicates per star for ALL 200 stars using MATCHED optimizer budget as observed fit; cohort empirical combination uses EXACT n_mc = 20,000 MC draws (plus-one probabilities; seed = 20261208).",
        "cv_score": "Whole-visit 5-fold blocked CV (folds assigned strictly by visit ID, NEVER splitting a visit; exact V_* with flat-prior fixed-effect uncertainty; explicit valid_folds count, zero -1e6 sentinels).",
        "hierarchical_profile_62pt": "Exact 62-pt profile curve starting at A2 == 0.0 + 61 log-spaced points in [0.001, 5.0] mas; multi-start analytic-gradient hierarchical profile-REML strictly asserting ll_full >= ll_null - 1e-6 and explicitly certifying 95% CI bracketing in [-8, +8] (returns UNBRACKETED if flat!).",
        "secondary_robustness_checks": [
            "Within-star dominant-hardware-gate refit (ZERO gate transitions inside each star, min >= 25 transits in dominant gate class) on FRESH_LARGE_MIRA.",
            "Visit-gap sensitivity {1.0 d, 4.0 d} on FRESH_LARGE_MIRA.",
            "Period-aliasing exclusion |P - 365 d| >= 40 d on FRESH_LARGE_MIRA.",
            "Exact linear-operator W-projected visit-averaged cross-check (y'=Wy, X'=WX, S'=WSW^T) on FRESH_LARGE_MIRA (agreement: same sign & median amplitude ratio in [0.5, 2.0]).",
            "Astrometry-derived acceleration sensitivity p_8p_accel >= 0.01 computed strictly under null M3_1D_BV covariance.",
            "Secondary mechanistic H2 (log10 R_PL vs log10 plx_PL) reported transparently (non-gating per unanimous R1 advice).",
        ],
    },
    "pre_unblinding_calibration_and_adversarial_verification": pre_adv,
    "locked_confirmatory_gates_and_decision_table": {
        "G1_HIGH_SNR_2D_GEOM": (
            "On FRESH_LARGE_MIRA (N=65, theta_R >= 2.0 mas): "
            "(1) Sole primary cohort statistic empirically calibrated Stouffer emp_p_stouffer_z < 0.001 (20k MC draws), "
            "(2) Leave-one-star-out (LOSO) robustness: max_i emp_p_stouffer_z(-i) < 0.005, "
            "(3) Whole-visit 5-fold blocked CV Hodges-Lehmann 95% bootstrap CI lower bound > 0.0, "
            "(4) Persists under astrometry-derived acceleration filter (p_8p_accel >= 0.01 under M3_1D_BV): emp_p_stouffer_z < 0.005 AND CV HL > 0.0. "
            "[Plausibility check: median sigma_2D_sky / theta_R_midir outside [0.03, 0.25] triggers INCONCLUSIVE rather than CONFIRMED.]"
        ),
        "G2_HARDWARE_GATE_AND_CONTROL_SPECIFICITY": (
            "(1) Separate compact control specificity (NOT pooled!): BOTH FRESH_BRIGHT_CEPH (N=45) AND FRESH_BRIGHT_SRV (N=15) satisfy emp_p_stouffer_z >= 0.01 AND whole-visit CV HL <= 0.0 (and CEPHEID p_boot <= 0.05 fraction <= 0.15), "
            "(2) Mandatory within-star single-hardware-gate refit on FRESH_LARGE_MIRA stars with >= 25 transits in their dominant physical hardware gate class (ZERO gate transitions inside star!): emp_p_stouffer_z < 0.01 AND median sigma_2D > 0.10 mas (if eligible N < 20 -> INCONCLUSIVE_UNDERPOWERED), "
            "(3) Dose-response across fresh O-rich Miras: FRESH_LARGE_MIRA > FRESH_MED_MIRA > FRESH_SMALL_MIRA in sigma_2D_sky (Jonckheere-Terpstra / Spearman trend p < 0.001, AND LARGE > MED Mann-Whitney p < 0.05 in overlapping G regime!)."
        ),
        "G3_INDEPENDENT_RADIUS_SCALING_AND_SPECIFICITY": (
            "Across ALL fresh O-rich Miras (N=140, valid 62-pt profiles): "
            "(1) Co-primary non-collinear hierarchical profile-REML gamma > 0 (p < 0.001, 95% CI bracketed and strictly > 0) controlling for (log_sig_al_pred, frac_hw_gated, col_span_95_5, G_span_95_5, logP, log10_ntr) on BOTH independent unsaturated theta_R_midir_indep (AKARI/IRAS) AND theta_R_2mass, remaining positive (p < 0.01) under p_8p_accel >= 0.01, "
            "(2) Component specificity via 5,000 star-level bootstrap resamples of delta_rho = partial_rho(sigma_2D_sky, log10 theta_R_midir) - partial_rho(comp, log10 theta_R_midir): 95% CI lower bound > 0 against ALL THREE of jit_sum, sfov_sum, and A1_al!"
        ),
        "CONFIRMED_2D_SKY_EXCESS": "G1 AND G2 AND G3 all pass AND plausibility check [0.03, 0.25] holds AND W-operator + visit-gap {1, 4} d + |P-365|>=40 d sensitivities agree in sign (W ratio in [0.5, 2.0]).",
        "NO_DETECTED_2D_EXCESS": "G1 primary Stouffer fails (emp_p_stouffer_z >= 0.05 OR CV HL <= 0) AND G3 mid-IR gamma fails (p >= 0.05 or unbracketed).",
        "INCONCLUSIVE_OR_CONFOUNDED": "All intermediate cases (e.g., G1 passes but within-star single-gate refit or bright controls fail, or G3 component specificity / collinearity / W-operator cross-check / plausibility fails).",
    },
}

lp = os.path.join(P3V3, "P3_V3_FOV_RESOLVED_PREREG_LOCK.json")
lb = json.dumps(lock, indent=2).encode("utf-8")
open(lp, "wb").write(lb)
lsha = hashlib.sha256(lb).hexdigest()
open(os.path.join(P3V3, "P3_V3_FOV_RESOLVED_PREREG_LOCK.sha256"), "w").write(f"{lsha}  P3_V3_FOV_RESOLVED_PREREG_LOCK.json\n")
print(f"FROZEN P3-V3 PRE-REGISTRATION LOCK: {lp}", flush=True)
print(f"P3-V3 LOCK SHA-256 = {lsha}", flush=True)
print(f"p3v3_engine.py SHA-256 = {lock['frozen_input_and_code_sha256']['p3v3_engine_py']}", flush=True)
