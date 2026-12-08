"""
03_freeze_p3v4_prereg_lock.py
Compiles & validates engine, fetcher, and runner, asserts 0/663 prior overlap,
writes immutable P3_V4_PREREG_LOCK.json (freezing ALL 5 SHA-256 hashes + exact thresholds
read by 05_run_locked_p3v4_analysis.py + exact 180 target source_ids), and publishes
independent lock digest in P3_V4_LOCK_SHA256.txt strictly BEFORE unblinding!
"""
import hashlib, json, os, py_compile, time
import pandas as pd

P3V4 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_mira_p3v4_20261208"


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


# 1. Compile-check all frozen code before hashing!
for fn in ["p3v4_engine.py", "04_fetch_p3v4_epoch_astrometry.py", "05_run_locked_p3v4_analysis.py"]:
    py_compile.compile(os.path.join(P3V4, fn), doraise=True)

# 2. Verify 0/663 prior overlap and exact 180 blind metadata stars!
old1 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\prog3_ep_ast_raw.parquet")["source_id"].astype(int))
old2 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_color_matched\02b_blind_enriched_metadata.parquet")["source_id"].astype(int))
old3 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint\02_ungated_blind_metadata.parquet")["source_id"].astype(int))
old4 = set(pd.read_parquet(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved\02b_p3v3_blind_metadata_with_indep_ir.parquet")["source_id"].astype(int))
EXCL = old1 | old2 | old3 | old4

meta = pd.read_parquet(os.path.join(P3V4, "01_p3v4_blind_metadata.parquet"))
meta["source_id"] = meta["source_id"].astype(int)
sids = sorted(meta["source_id"].tolist())
assert len(sids) == 180 and len(set(sids)) == 180
assert len(set(sids) & EXCL) == 0, "OVERLAP DETECTED!"
assert not os.path.exists(os.path.join(P3V4, "04_p3v4_epoch_astrometry_raw.parquet")), "Astrometry must NOT exist before locking!"

frozen_sha = {
    "engine": sha256_file(os.path.join(P3V4, "p3v4_engine.py")),
    "fetcher": sha256_file(os.path.join(P3V4, "04_fetch_p3v4_epoch_astrometry.py")),
    "runner": sha256_file(os.path.join(P3V4, "05_run_locked_p3v4_analysis.py")),
    "blind_metadata": sha256_file(os.path.join(P3V4, "01_p3v4_blind_metadata.parquet")),
    "blind_photometry": sha256_file(os.path.join(P3V4, "01_p3v4_blind_epoch_photometry_raw.parquet")),
}

arms_dict = {arm: sorted(sub["source_id"].astype(int).tolist()) for arm, sub in meta.groupby("arm")}
lock = {
    "protocol_id": "P3_V4_GATE4_ULTRARED_CONTROL_AND_MECHANISM_LOCK",
    "locked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "strictly_classical": True,
    "quantum_claims": 0,
    "r1_pre_unblinding_referees": ["Claude_Opus", "ChatGPT_gpt_6_1_sol"],
    "r1_amendments_folded_in": [
        "All 5 code & blind data files hashed inside lock + independent P3_V4_LOCK_SHA256.txt + post-unblinding manifest asserted by runner",
        "Mandatory complete 4-table Gaia DR4 NSS/VIM/Resolved-Pair coverage (asserted non-empty & verified)",
        "All decision thresholds read directly from lock['thresholds'] (1-to-1 lock/code parity; fail closed on any underpowered arm/cell/slice or non-converged fit)",
        "Centered adaptive quadrature (201-pt, 0.05*tau spacing + quad_diff_vs_401 check), profile-sum reconciliation, W-operator A1=0 null face optimization & identical-star W ratio",
        "min_G_ep >= 6.0 added inside T1; constant log_sig_al_pred removed; non-degenerate covariates & design_rank/design_cond logged in T5; Large-Mira-only T5 fit added",
        "T4b requires med_G_ep in [6.0, 8.7] + common dust r25_12 overlap [0.405, 0.592] + AKARI-only sensitivity + continuous SVD-adjusted common-support Gate-4 test",
        "Within-Large-Mira SVD partial rho(sig2D, col_span | thIR, G, n_tr) amplitude-confound check appends _AMPLITUDE_CONFOUNDED if rho > 0 & p < 0.05",
        "Honest non-causal observational outcome labels (no absence-of-evidence specificity or PSF proof overclaims); mid-IR predictor labeled flux-derived radius proxy",
    ],
    "frozen_sha256": frozen_sha,
    "cohorts": {
        "n_total": 180,
        "prior_excluded_count": len(EXCL),
        "overlap_with_prior_663": 0,
        "arms": arms_dict,
        "all_180_target_sids": sids,
    },
    "thresholds": {
        "min_arm_N": 40,
        "min_small_mira_N": 25,
        "min_cell_N": 8,
        "min_cv_valid_frac": 0.90,
        "min_w_valid_frac": 0.80,
        "dust_r25_12_overlap": [0.405, 0.592],
        "t1_emp_p": 0.001,
        "t1_loso_p": 0.005,
        "t1_slice_p": 0.005,
        "t1_non1yr_p": 0.01,
        "t1_sg_min_N": 20,
        "t1_sg_p": 0.01,
        "t1_sg_min_sig": 0.10,
        "t1_w_ratio_lo": 0.50,
        "t1_w_ratio_hi": 2.00,
        "t2_null_p": 0.01,
        "t2_max_p05_frac": 0.15,
        "t3_psf_p": 0.01,
        "t3_psf_min_sig": 0.25,
        "t3_psf_nodiff_p": 0.05,
        "t3_ok_max_sig": 0.20,
        "t3_ok_null_p": 0.01,
        "t4a_emp_p": 0.005,
        "t4a_min_sig": 0.15,
        "t4a_ov_mw_p": 0.05,
        "t4a_part_p": 0.005,
        "t4b_mw_p": 0.01,
        "t4b_dust_p": 0.05,
        "t4b_vs_qs_p": 0.005,
        "t4b_cs_p": 0.01,
        "amp_confound_p": 0.05,
        "t5_mira80_p": 0.001,
        "t5_lg50_p": 0.01,
        "t5_quiet_p": 0.005,
    },
    "t5_component_sets_verbatim": {
        "mira_80_requires_ci_gt_0_against": ["jit_sum", "sfov_sum", "A1_al", "svcom_sum"],
        "quiet_100_requires_ci_gt_0_against": ["sfov_sum", "A1_al", "svcom_sum"],
    },
    "decision_outcomes_verbatim": [
        "OBS_UNIFORM_GATE4_RED_EXCESS_CONSISTENT_WITH_PSF",
        "OBS_TWO_COMPONENT_RADIUS_AND_MIRA_EXCESS[_AMPLITUDE_CONFOUNDED]",
        "OBS_MIRA_ELEVATED_OVER_QUIET_GATE4[_AMPLITUDE_CONFOUNDED]",
        "OBS_RADIUS_SCALED_ACROSS_QUIET_AND_MIRA",
        "INCONCLUSIVE_OR_CONFOUNDED",
    ],
}

lock_p = os.path.join(P3V4, "P3_V4_PREREG_LOCK.json")
open(lock_p, "w", encoding="utf-8").write(json.dumps(lock, indent=2))
lsha = sha256_file(lock_p)
sha_txt = os.path.join(P3V4, "P3_V4_LOCK_SHA256.txt")
open(sha_txt, "w", encoding="utf-8").write(f"{lsha}  P3_V4_PREREG_LOCK.json\n")
print(f"FROZEN P3-V4 LOCK -> {lock_p}", flush=True)
print(f"INDEPENDENT LOCK SHA-256 ({sha_txt}): {lsha}", flush=True)
for k, v in frozen_sha.items():
    print(f"  frozen_sha256[{k:16s}] = {v}", flush=True)
