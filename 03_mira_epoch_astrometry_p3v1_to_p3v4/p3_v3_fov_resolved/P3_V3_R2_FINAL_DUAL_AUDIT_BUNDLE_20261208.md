# IMMUTABLE DUAL AUDIT BUNDLE: Gaia DR4 Study P3-v3 — Bivariate FOV-Resolved 2D Sky-Frame Astrometric Excess in O-Rich Miras (2026-12-08)

- **UTC:** 2026-12-08T16:36:27Z
- **Strictly Classical:** Yes (`quantum_claims = 0`; inherited parent archive folder name carries zero scientific meaning).
- **Pre-Unblinding Lock SHA-256:** `61a1816293d3e495ae4c325aed76e74966712191fd9f0bf73c1a541f35e7711c`
- **Frozen Engine SHA-256 (`p3v3_engine.py`):** `dc28df8f0d536844e95a54861614d0f7f947428f2e4e324231193a267e0c3e3d`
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
61a1816293d3e495ae4c325aed76e74966712191fd9f0bf73c1a541f35e7711c  P3_V3_FOV_RESOLVED_PREREG_LOCK.json
dc28df8f0d536844e95a54861614d0f7f947428f2e4e324231193a267e0c3e3d  p3v3_engine.py
1923f0f6b2b7721b9e3c6c444bc6e6478531970776a13ebb4d38bf287681d727  02b_p3v3_blind_metadata_with_indep_ir.parquet
2ee4c72786feb7ff58a67b7846486698eee6822c2ff8ad26b5f747f8cff8c08d  04_p3v3_merged_transits.parquet
326889f27883c1d2946f01e31093bd09f33525b636fd233f16f841d21f610cd9  05_run_locked_p3v3_analysis.py
4a08f94416a69062c1476b96af3a91ebbf7d9a2a5e30c5e16a61784835b3c171  05_per_star_p3v3.parquet
99f870fff2045cb020679dc333f7c01dd3310f473fc0d2bdd2e4b45c29a1fc58  05_profiles_62pt.npz
6d00d9a358c23bd5b5c205614ed556e871b27faf7bacba11be813fd55847d7f9  05_boot_lrts_200x100.npz
8eaf8d7ab6dd25a216ec6017acdd3d077edc77e40738b939b55f8799615270ab  05_locked_p3v3_results.json
31ba318a19e828f8308f8daf787f1a309aeabe51608da5e4ef0b2b04f39bf0a3  07b_post_audit_verification.json
0696f753dc456f3525087c5e69d3a0ce1bdfc7038953f4ceaaa2fad8a6083e54  r1_prereg_claude_opus.md
7668fb4dbbd7346251e4207851cda4d9e158b9becc1c2ffd71bac1bfcbccf60b  r1_prereg_chatgpt_gpt61.md
35e96f4b8eee76b32c4422dba843e6f367d2b6fbd724e4ea7af51a92077065b6  r2_audit_claude_opus.md
c4c80b1b25cf15dcce38857c5634355c6c199c87be2586d2e042d7632a94c27f  r2_audit_chatgpt_gpt61.md
badc24c1d05ba28c3155683060cbc84764d57853ad408317877f47521e11a992  fig_p3v3_fov_resolved_audit.png
```

## PART B — POST-AUDIT VERIFICATION OF ALL 6 REFEREE CHECKS (`07b_post_audit_verification.json`)
```json
{
  "check1_g2_3_g_overlap": {
    "prereg_lock_medG_ge_8p8": {
      "N_large": 10,
      "N_med": 14,
      "med_sig2d_large": 0.7542,
      "med_sig2d_med": 0.1692,
      "mw_U": 108.0,
      "mw_p_one_sided": 0.013883444792611563,
      "pass_lt_0p05": true,
      "large_gate4_frac": 0.8,
      "med_gate4_frac": 0.357,
      "large_med_G": 9.169,
      "med_med_G": 9.269,
      "large_med_bprp": 6.102,
      "med_med_bprp": 5.386,
      "large_p05_frac": "7/10",
      "med_p05_frac": "3/14"
    },
    "common_observed_G_support_post_audit": {
      "G_interval": [
        7.3405,
        9.8692
      ],
      "N_large": 53,
      "N_med": 29,
      "med_sig2d_large": 0.512,
      "med_sig2d_med": 0.1458,
      "mw_U": 1258.5,
      "mw_p_one_sided": 1.0080965619620042e-06,
      "pass_lt_0p05": true,
      "large_gate4_frac": 0.962,
      "med_gate4_frac": 0.724,
      "large_med_G": 8.431,
      "med_med_G": 8.652,
      "large_med_bprp": 5.91,
      "med_med_bprp": 5.098
    },
    "matched_G_8p0_to_9p5_post_audit": {
      "N_large": 36,
      "N_med": 22,
      "med_sig2d_large": 0.5546,
      "med_sig2d_med": 0.1389,
      "mw_p_one_sided": 2.0161363864775425e-06
    },
    "empirical_hw_gate_vs_g_ep_all_transits": {
      "0": {
        "count": 57,
        "min": 9.705,
        "median": 11.458,
        "max": 12.542
      },
      "4": {
        "count": 5243,
        "min": 3.394,
        "median": 7.865,
        "max": 9.795
      },
      "7": {
        "count": 2949,
        "min": 6.915,
        "median": 8.979,
        "max": 10.171
      },
      "8": {
        "count": 4381,
        "min": 7.487,
        "median": 9.55,
        "max": 10.908
      },
      "9": {
        "count": 1829,
        "min": 6.155,
        "median": 9.96,
        "max": 11.265
      },
      "10": {
        "count": 1126,
        "min": 8.688,
        "median": 10.622,
        "max": 11.667
      },
      "11": {
        "count": 155,
        "min": 8.462,
        "median": 11.128,
        "max": 11.987
      },
      "12": {
        "count": 93,
        "min": 8.883,
        "median": 11.245,
        "max": 12.112
      }
    },
    "empirical_hw_gate_vs_g_ep_large_ge_8p8": {
      "0": {
        "count": 6,
        "min": 11.389,
        "median": 11.502,
        "max": 11.574
      },
      "4": {
        "count": 262,
        "min": 6.709,
        "median": 8.266,
        "max": 9.655
      },
      "7": {
        "count": 177,
        "min": 8.079,
        "median": 9.005,
        "max": 9.806
      },
      "8": {
        "count": 183,
        "min": 8.639,
        "median": 9.62,
        "max": 10.605
      },
      "9": {
        "count": 82,
        "min": 9.299,
        "median": 10.2,
        "max": 11.05
      },
      "10": {
        "count": 74,
        "min": 9.799,
        "median": 10.799,
        "max": 11.537
      },
      "11": {
        "count": 21,
        "min": 10.907,
        "median": 11.314,
        "max": 11.595
      },
      "12": {
        "count": 10,
        "min": 10.795,
        "median": 11.349,
        "max": 11.549
      }
    }
  },
  "check2_rank_and_svd_component_specificity": {
    "frac_hw_gated_lt_1_count": 19,
    "frac_hw_gated_value_counts": {
      "1.0": 121,
      "0.95652": 2,
      "0.93103": 1,
      "0.8835": 1,
      "0.98667": 1,
      "0.98969": 1,
      "0.95283": 1,
      "0.99167": 1,
      "0.96667": 1,
      "0.9845": 1,
      "0.95833": 1,
      "0.94186": 1,
      "0.99248": 1,
      "0.97414": 1,
      "0.98851": 1,
      "0.975": 1,
      "0.98058": 1,
      "0.98958": 1,
      "0.98824": 1
    },
    "svd_6ctrl_locked": {
      "jit_sum": {
        "obs_rank": 7,
        "full_cols": 7,
        "obs_singular_values": [
          2092.1949,
          585.0806,
          502.6237,
          437.8962,
          271.3357,
          220.4932,
          2.0604
        ],
        "boot_rank_loss_count": 0,
        "boot_rank_loss_frac": 0.0,
        "rho_sig2d": 0.4733,
        "rho_comp": 0.2082,
        "delta_rho": 0.2651,
        "ci95_delta_rho": [
          0.0327,
          0.4995
        ],
        "ci95_lo_gt_0": true
      },
      "sfov_sum": {
        "obs_rank": 7,
        "full_cols": 7,
        "obs_singular_values": [
          2092.1949,
          585.0806,
          502.6237,
          437.8962,
          271.3357,
          220.4932,
          2.0604
        ],
        "boot_rank_loss_count": 0,
        "boot_rank_loss_frac": 0.0,
        "rho_sig2d": 0.4733,
        "rho_comp": -0.1312,
        "delta_rho": 0.6045,
        "ci95_delta_rho": [
          0.337,
          0.8491
        ],
        "ci95_lo_gt_0": true
      },
      "A1_al": {
        "obs_rank": 7,
        "full_cols": 7,
        "obs_singular_values": [
          2092.1949,
          585.0806,
          502.6237,
          437.8962,
          271.3357,
          220.4932,
          2.0604
        ],
        "boot_rank_loss_count": 0,
        "boot_rank_loss_frac": 0.0,
        "rho_sig2d": 0.4733,
        "rho_comp": 0.0303,
        "delta_rho": 0.443,
        "ci95_delta_rho": [
          0.1822,
          0.7003
        ],
        "ci95_lo_gt_0": true
      },
      "svcom_sum": {
        "obs_rank": 7,
        "full_cols": 7,
        "obs_singular_values": [
          2092.1949,
          585.0806,
          502.6237,
          437.8962,
          271.3357,
          220.4932,
          2.0604
        ],
        "boot_rank_loss_count": 0,
        "boot_rank_loss_frac": 0.0,
        "rho_sig2d": 0.4733,
        "rho_comp": -0.0036,
        "delta_rho": 0.4769,
        "ci95_delta_rho": [
          0.2248,
          0.6975
        ],
        "ci95_lo_gt_0": true
      }
    },
    "svd_5ctrl_excl_frac_hw_gated": {
      "jit_sum": {
        "obs_rank": 6,
        "full_cols": 6,
        "obs_singular_values": [
          1924.8341,
          577.4614,
          500.2153,
          411.61,
          226.4186,
          2.4553
        ],
        "boot_rank_loss_count": 0,
        "boot_rank_loss_frac": 0.0,
        "rho_sig2d": 0.4636,
        "rho_comp": 0.1864,
        "delta_rho": 0.2772,
        "ci95_delta_rho": [
          0.0405,
          0.5041
        ],
        "ci95_lo_gt_0": true
      },
      "sfov_sum": {
        "obs_rank": 6,
        "full_cols": 6,
        "obs_singular_values": [
          1924.8341,
          577.4614,
          500.2153,
          411.61,
          226.4186,
          2.4553
        ],
        "boot_rank_loss_count": 0,
        "boot_rank_loss_frac": 0.0,
        "rho_sig2d": 0.4636,
        "rho_comp": -0.1114,
        "delta_rho": 0.575,
        "ci95_delta_rho": [
          0.2984,
          0.8237
        ],
        "ci95_lo_gt_0": true
      },
      "A1_al": {
        "obs_rank": 6,
        "full_cols": 6,
        "obs_singular_values": [
          1924.8341,
          577.4614,
          500.2153,
          411.61,
          226.4186,
          2.4553
        ],
        "boot_rank_loss_count": 0,
        "boot_rank_loss_frac": 0.0,
        "rho_sig2d": 0.4636,
        "rho_comp": 0.0036,
        "delta_rho": 0.4601,
        "ci95_delta_rho": [
          0.1986,
          0.7059
        ],
        "ci95_lo_gt_0": true
      },
      "svcom_sum": {
        "obs_rank": 6,
        "full_cols": 6,
        "obs_singular_values": [
          1924.8341,
          577.4614,
          500.2153,
          411.61,
          226.4186,
          2.4553
        ],
        "boot_rank_loss_count": 0,
        "boot_rank_loss_frac": 0.0,
        "rho_sig2d": 0.4636,
        "rho_comp": 0.0113,
        "delta_rho": 0.4523,
        "ci95_delta_rho": [
          0.2066,
          0.6781
        ],
        "ci95_lo_gt_0": true
      }
    }
  },
  "check3_g3_stress_test": {
    "cached_prof_exceeds_ll_sum_gt_1e_6_count": 2,
    "max_prof_minus_ll_sum": 0.110806,
    "midIR_stress": [
      {
        "zero_floor": -3.6,
        "n_grid": 100,
        "tau_floor": 0.05,
        "tau_dex": 0.0616,
        "tau_hit_floor": false,
        "gamma": 1.5399,
        "ci95": [
          1.0998,
          2.1082
        ],
        "bracketed": true,
        "lrt": 48.402,
        "p": 3.4722441805954044e-12,
        "opt_success": true
      },
      {
        "zero_floor": -3.6,
        "n_grid": 300,
        "tau_floor": 0.005,
        "tau_dex": 0.055,
        "tau_hit_floor": false,
        "gamma": 1.5412,
        "ci95": [
          1.1106,
          2.0856
        ],
        "bracketed": true,
        "lrt": 48.686,
        "p": 3.0040879778832124e-12,
        "opt_success": true
      },
      {
        "zero_floor": -4.2,
        "n_grid": 300,
        "tau_floor": 0.005,
        "tau_dex": 0.0553,
        "tau_hit_floor": false,
        "gamma": 1.5419,
        "ci95": [
          1.1106,
          2.0856
        ],
        "bracketed": true,
        "lrt": 48.686,
        "p": 3.003368953467274e-12,
        "opt_success": true
      },
      {
        "zero_floor": -3.0,
        "n_grid": 300,
        "tau_floor": 0.005,
        "tau_dex": 0.0551,
        "tau_hit_floor": false,
        "gamma": 1.5422,
        "ci95": [
          1.1105,
          2.0856
        ],
        "bracketed": true,
        "lrt": 48.686,
        "p": 3.004088290555856e-12,
        "opt_success": true
      },
      {
        "zero_floor": -3.6,
        "n_grid": 300,
        "tau_floor": 0.005,
        "tau_dex": 0.0593,
        "tau_hit_floor": false,
        "gamma": 1.5435,
        "ci95": [
          1.1009,
          2.1029
        ],
        "bracketed": true,
        "lrt": 49.304,
        "p": 2.1925081762409956e-12,
        "opt_success": true
      }
    ],
    "twomass_stress": [
      {
        "zero_floor": -3.6,
        "n_grid": 100,
        "tau_floor": 0.05,
        "tau_dex": 0.1613,
        "tau_hit_floor": false,
        "gamma": 0.958,
        "ci95": [
          0.4849,
          1.4998
        ],
        "bracketed": true,
        "lrt": 15.841,
        "p": 6.891001478145765e-05,
        "opt_success": true
      },
      {
        "zero_floor": -3.6,
        "n_grid": 300,
        "tau_floor": 0.005,
        "tau_dex": 0.1609,
        "tau_hit_floor": false,
        "gamma": 0.9533,
        "ci95": [
          0.4853,
          1.5006
        ],
        "bracketed": true,
        "lrt": 15.842,
        "p": 6.886402507045721e-05,
        "opt_success": true
      },
      {
        "zero_floor": -4.2,
        "n_grid": 300,
        "tau_floor": 0.005,
        "tau_dex": 0.1609,
        "tau_hit_floor": false,
        "gamma": 0.955,
        "ci95": [
          0.4865,
          1.5126
        ],
        "bracketed": true,
        "lrt": 15.842,
        "p": 6.886025944753323e-05,
        "opt_success": true
      },
      {
        "zero_floor": -3.0,
        "n_grid": 300,
        "tau_floor": 0.005,
        "tau_dex": 0.1608,
        "tau_hit_floor": false,
        "gamma": 0.9527,
        "ci95": [
          0.4857,
          1.5138
        ],
        "bracketed": true,
        "lrt": 15.842,
        "p": 6.885620923265832e-05,
        "opt_success": true
      }
    ]
  },
  "check4_ell2_and_strict_accel": {
    "n_ge_570d": 14,
    "n_ge_570d_sig": 10,
    "total_cv_sum_all65": 383.992,
    "cv_sum_ge_570d": 86.954,
    "frac_total_cv_from_ge_570d": 0.2264,
    "excl_ell2_ge_570d": {
      "N": 51,
      "emp_Z": 10.3005,
      "emp_p_z": 4.999750012499375e-05,
      "cv_hl": 3.1376,
      "cv_ci95": [
        0.4274,
        8.4549
      ],
      "med_sig2d": 0.4221,
      "med_sig2d_over_thir": 0.1757
    },
    "excl_accel_lt_0p05": {
      "N": 49,
      "emp_Z": 11.5434,
      "emp_p_z": 4.999750012499375e-05,
      "cv_hl": 3.8251,
      "cv_ci95": [
        1.5543,
        8.295
      ],
      "med_sig2d": 0.5546,
      "med_sig2d_over_thir": 0.1917
    }
  },
  "check5_confounder_adj_partial_spearman": {
    "within_gate4_miras_N89": {
      "N": 89,
      "rank": 5,
      "rho": 0.5528,
      "p": 4.124007963726541e-08,
      "ci95": [
        0.3303,
        0.7189
      ]
    },
    "within_large_mira_N65": {
      "N": 65,
      "rank": 5,
      "rho": 0.5884,
      "p": 6.135423894270405e-07,
      "ci95": [
        0.3358,
        0.7637
      ]
    },
    "all_140_miras": {
      "N": 140,
      "rank": 5,
      "rho": 0.3733,
      "p": 7.622316526718381e-06,
      "ci95": [
        0.1774,
        0.5377
      ]
    }
  },
  "check6_visit_partitions_and_pure_single_gate": {
    "large_mira_visit_partition_changes_1d_vs_2d": "1/65",
    "large_mira_visit_partition_changes_4d_vs_2d": "10/65",
    "pure_single_hw_gate_zero_proxies": {
      "N_elig": 57,
      "B_boot": 50,
      "emp_Z": 6.6482,
      "emp_p_stouffer_z": 4.999750012499375e-05,
      "med_sig2d": 0.3227
    }
  }
}
```

## PART C — VERBATIM R1 PRE-UNBLINDING REVIEW (CLAUDE OPUS)
# P3-v3 R1 pre-unblinding review

**Verdict: major revision. Don't freeze the SHA-256 yet.** The nesting and bootstrap machinery are mostly sound. But I found one structural flaw in the `K_vfov` kernel, several cliff-edge thresholds, and a brightness/colour confound that none of the current G2 sub-gates can rule out. All of them can be fixed before unblinding.

I used 2 of the 3 allowed inspections: `00_dev_calibrate_kvfov_model.py` and `03_p3v3_pre_unblinding_balance_power.json`. I didn't look at the production fresh-cohort script, so anything below about B=100 or the 62-point profile is about the spec text, not code.

---

## 1. Model and code audit

**1a. `build_kvfov_matrix` means different things in different visits (most important code flaw).** Line 65 sets `K[vi,vi] = outer(u,u)`.
- In a visit with both FOVs, it models an equal-size, opposite-sign effect: correlation −1 between PFOV and FFOV.
- In a visit with only one FOV, `u` is all +1 or all −1, so `outer(u,u)` is all ones. That makes it a same-sign shared visit offset.

So `sfov` fits two different physical effects, and the mix depends on how each star happens to be scanned. It also forces the PFOV/FFOV correlation to exactly −1, while your own diagnostic measured −0.487. The leftover shared visit component has nowhere to go except jitter, A1, or A2.

**Fix:** model each visit as a bivariate random effect (b_P, b_F) with its own σ_P, σ_F and ρ ∈ [−1, 1]. This is still PSD and nests the current kernel at ρ = −1, σ_P = σ_F. A cheaper version is to add a separate `σ_vc² · K_visit_common` term, with a 1 in every same-visit block. Either way, check it on the dev set before locking.

**1b. The FOV decode accepts values it shouldn't** (lines 318 and 333). `1 - 2*(field==1)` turns field values 2 and 3 into +1 without any warning. Add `assert set(field) <= {0,1}` and log any failures per star.

**1c. `cf_c` can make the fixed-effect design rank-deficient** (line 77). At BP−RP ≈ 5.8, Gaia's colour calibration is probably clamped at its limit. If `colour_factor_al` comes out constant or nearly constant, `cf_c` is close to a zero column. Then `XtSiX` only factors after the 1e-12 jitter is added. That cancels in the LRT, but it makes `logdet_X` and the CV predictive variance unstable. The nuisance columns get an `sd > 1e-8` check; `X_fix` does not. Add the same rule to `X_fix`, drop the column when it fails, and log it per star.

**The clamping is also a physics confound.** If the chromatic correction stops at a fixed colour, chromatic error left in the residuals grows with redness. FRESH_LARGE_MIRA is the reddest group (5.77, vs 4.73 for SMALL_MIRA and 1.93 for the Cepheids).

**1d. CV folds split visits** (line 216). Folds are contiguous blocks of the time-sorted transit index, so a boundary visit can end up with its PFOV transit in training and its FFOV transit in test. Assign folds by visit instead.

**1e. Visit-gap sensitivity: yes, pre-register it.** The chaining at line 57 is anchored on the first transit of each visit. Lock 2.0 d as the primary, plus a sensitivity run at {1.0, 4.0} d. Pre-register that G1 must keep its direction and `emp_p_z < 0.01` at both.

**1f. The gate prior is probably too tight.** Gate indicators get the 0.5 mas Gaussian prior on a standardised column. For bright-star window classes, real offsets can be bigger than that, and whatever the prior can't absorb goes into the GP terms. Pre-register gate and window-class offsets as flat fixed effects in `X_fix`, or give them a prior σ of 2 mas. Also lock the rule that decides which hardware-gate columns are "active" now (for example, at least 5 transits in each class), so the design can't be chosen after unblinding.

**1g. The profile CI sits on a boundary.** A2 = 0 is on the edge of the parameter space, so the likelihood-ratio statistic follows a chi-bar-square distribution (a 50:50 mix of χ²₀ and χ²₁). The 95% one-sided threshold is 2.71, not 3.84. State this in the lock. The same applies to how "UNBRACKETED" is defined.

**The nesting itself is correct.** `fit_sum_fov` starts at `best_ll = ll_1d` with A2 = 0.0 exactly, the `if a2 > 0` branch skips that term, and the line-209 assertion checks consistency. That guarantees LRT ≥ 0.

**1h. `p_8p_accel` is not outcome-independent.** A Matérn GP with ℓ up to 600 d over the DR4 baseline puts a lot of power at low frequencies, and that looks like acceleration. If `p_accel` is computed against formal errors, real convective noise makes it significant. The "outcome-independent" exclusion would then remove exactly the stars carrying the signal.

**Fix:** compute `p_accel` under the M3_1D_FOV covariance (the null model), or flag binaries with external information.

**1i. Period aliasing.** Miras with P ≈ 1 yr can alias photocentre variability into parallax. Pre-register a sensitivity run excluding |P − 365 d| < 40 d.

---

## 2. Confounding and balance (critical)

The balance JSON shows that the "matched" arms aren't matched:

| Covariate | Arm A SMD | Arm B SMD |
|---|---|---|
| `med_G_ep` | −2.41 | −1.57 |
| `min_G_ep` | −2.57 | −3.75 |
| `frac_g_lt_8p8` | +2.56 | +1.70 |
| `med_bprp_ep` | +2.06 | +3.82 |
| `n_gate_crossings` | — | +2.49 |

A star with G ≈ 8 and BP−RP ≈ 5.8 is almost always a nearby, large-angular-size AGB star. That means a compact control matched on both brightness and colour basically doesn't exist. Between-group contrasts can't separate θ_R from brightness, gate class and colour. In particular, the G2 Mann-Whitney test of LARGE vs the Cepheids is expected to pass under both the physical and the instrumental hypothesis, so it tells you nothing.

Ways to get real leverage:

1. **Within-star gate stratification (strongest).** Miras swing 2–2.5 mag in G, so most LARGE stars have transits on both sides of 8.8 and across hardware gate classes. Pre-register a refit using only the transits in each star's dominant hardware gate class, or only those with G ≥ 8.8. Add `gate × sin ψ` and `gate × cos ψ` nuisances so any gate-dependent 2D offset is absorbed. G1 must keep its direction there (for example `emp_p_z < 0.01` and CV Hodges-Lehmann estimate > 0).
2. **Use FRESH_MED_MIRA as the brightness-near comparator.** Its median G is 8.70, compared with 8.21 for LARGE and 9.95 for SMALL. Add a dose-response sub-gate: at fixed G, σ_2D for LARGE > MED > SMALL, tested with Jonckheere-Terpstra or ordinal regression, controlling for `med_G_ep` and `frac_hw_gated`. Instrumental effects should follow G; θ_R scaling should split LARGE from MED even where their G ranges overlap.
3. **Count the restricted-brightness subset now.** You already have the photometry, so compute how many LARGE stars have `med_G_ep ≥ 8.8` and the synthetic power for that subset before locking. If N is around 15–20, the sub-gate will fail from low power, and the result gets labelled "confounded" when it's really "underpowered". Pre-register what happens if that subset has power below 0.8.
4. **Colour.** Add a colour-restricted sensitivity run: LARGE vs SMALL/MED over the overlapping BP−RP range (about 4.8–5.5). Also add an indicator for "cf_al clamped" to the G3 covariates.
5. **2MASS saturation.** 58 of the 65 LARGE stars have K_s quality flag D or E. Add that flag as a G3 covariate, pre-register an errors-in-variables (SIMEX) estimate of γ, and keep van Belle as the second θ_R proxy. Both must agree in sign with p < 0.01.
6. **Collinearity in G3.** Across the 140 Miras, θ_R sits in three gapped clusters (≤0.65, 0.85–1.45, ≥2.0) that line up with G and colour. Pre-register a check: if the VIF of log θ_R is above 5, γ is declared not identifiable, which leads to INCONCLUSIVE rather than PASS.
7. **H2 is weak as designed.** If R_PL comes from P alone, b_R is just the log P effect. plx_PL comes from saturated K. And b_d > 0 doesn't separate physics from instrumentals, because closer stars are also brighter. A sharper test uses angular scaling: σ_2D ∝ θ means slope ≈ 1 in log–log, and b_R ≈ b_d. Make H2 secondary. For CONFIRMED, require b_d > 0 (p < 0.05) and b_R's 95% CI to include b_d. Report b_R's significance, but only gate on it if its synthetic power is ≥ 0.8.
8. **Golden-Sample selection.** Check DR4 documentation for whether `EpochAstrometryGoldenSample` membership depends on astrometric quality. If it does, "0 astrometry cols in selection" isn't strictly true. Document it either way.

---

## 3. Thresholds and power

- **G1.1 is redundant and fragile.** The Stouffer z_mid, the sum of LRTs and the binomial count are highly correlated. Of the three, only the Stouffer is bounded per star: with B = 100, z_mid ≤ about 2.58. `emp_p_sum_lrt` is the statistic a single outlier star can drive, which is what happened with RED_CEPHEID (p_z = 0.857 but p_lrt = 0.0002). Make the Stouffer z_mid the only primary statistic. Make sum-LRT secondary, and add a leave-one-star-out rule: the gate must hold with any single star removed.
- **The `p_boot < 0.01` cliff (G2).** With B = 100, the smallest possible value is 1/101 = 0.0099, so the gate only passes with zero exceedances, and with B = 99 it could never pass. Define it explicitly as `n_exceed + n_ties == 0`, or switch to p_boot ≤ 0.05 with the exact discrete null rate as the binomial reference.
- **CV thresholds are poorly calibrated.** Under the synthetic null, median CV = −0.67 (p = 4.9e-5). So "median CV ≤ 0" in G2 passes too easily: a contaminated control at −0.2 would still pass. And "median CV > 0" in G1 has the same cliff as P3-v2's −0.0001. Replace both with null-calibrated rules: compare the Hodges-Lehmann shift to the simulated null CV distribution for the same stars. Require HL CI lower bound > 0 for G1. For G2 require HL ≤ the null 90th percentile.
- **The G1.3 window [0.03, 0.25] can't discriminate.** The known instrumental effect (0.15–0.30 mas) at θ = 2.47 mas works out to 6–12%, inside the window. The dev "signal" (15.3%) is also inside. Reaching 0.25 is defensible, since G-band Mira diameters exceed K-band diameters through TiO opacity. But first define θ_R explicitly as radius or diameter, because that's a factor of 2. Then make the window a plausibility check that leads to INCONCLUSIVE if violated, not something that supports CONFIRMED.
- **G3.2 compares point estimates.** "ρ(σ_2D) strictly exceeds ρ(jit), ρ(sfov), ρ(A1)" is a cliff. Use a star-level bootstrap of each Δρ and require the 95% lower bound > 0.
- **Power hasn't been tested under realistic misspecification.** The synthetics use a correctly specified model with perfect −1 FOV anticorrelation, no gate offsets, no chromatic residuals and no outliers. Size under those conditions hasn't been measured.

---

## 4. Amendments to fold into `P3_V3_FOV_RESOLVED_PREREG_LOCK.json` before freezing

1. **Kernel and code fixes.**
   - Replace `K_vfov` with the bivariate per-visit (σ_P, σ_F, ρ) effect, or add a `K_visit_common` term.
   - Assert the FOV field is in {0,1}; check the rank of `cf_c` in `X_fix`; assign CV folds by visit.
   - Lock the 1/2/4-day visit-gap sensitivity.
   - Lock the hardware-gate column rule, with gate offsets as flat fixed effects or a 2 mas prior.
   - Re-run dev calibration on the 381 dev stars and confirm null calibration still holds.
2. **End-to-end adversarial synthetics before the lock.** Simulate all 200 stars through the full G1/G2/G3 decision table under:
   - (a) a pure null;
   - (b) an instrumental-only null: ρ_FOV = −0.5 plus a shared visit term, G-dependent gate offsets with ψ interactions, a nonlinear chromatic 2D shift scaling with BP−RP, and 1–2 heavy-tail outlier stars;
   - (c) a Chiavassa signal at c = 0.10.

   Lock the estimated P(CONFIRMED | b) (target ≤ 0.01) and P(CONFIRMED | c) in the JSON.
3. **Primary statistic and robustness.** Use the Stouffer z_mid as the sole primary G1 statistic, with the leave-one-star-out rule and a pre-registered outlier rule (for example, transits with |M2 residual| > 5σ flagged blind to A2). Make sum-LRT and the binomial count secondary. Replace every CV and `p_boot` cliff with the null-calibrated or explicit-count definitions above.
4. **Within-star brightness/gate sub-gate (required for CONFIRMED).** Refit on dominant-hardware-gate-class or G ≥ 8.8 transits with gate × ψ nuisances, plus the LARGE > MED > SMALL dose-response at matched G. Put the subset sizes and their pre-computed power in the lock, and pre-specify that power < 0.8 leads to INCONCLUSIVE_UNDERPOWERED rather than CONFOUNDED.
5. **Rewrite G3 and H2.**
   - Add the K_s quality flag, cf_al-clamp flag and log P (with the P ≈ 1 yr sensitivity run) as covariates.
   - Use a SIMEX γ estimate.
   - Require γ's 95% CI to exclude 0 and to be consistent with slope 1 (angular scaling).
   - VIF > 5 leads to INCONCLUSIVE.
   - Use the Δρ bootstrap for component specificity.
   - H2 as in item 7 of section 2: b_d > 0 plus b_R consistent with b_d. b_R's significance only gates if its pre-computed power is ≥ 0.8.
   - Compute `p_8p_accel` under the M3_1D_FOV covariance.
6. **Close the decision table.**
   - Define θ_R as radius or diameter.
   - Turn the G1.3 window into an INCONCLUSIVE trigger.
   - Pre-specify the agreement criterion for the visit-averaged W-projection cross-check (same sign, ratio in [0.5, 2]); disagreement leads to INCONCLUSIVE.
   - Add explicit outcomes for G1-fail/G3-pass and G1-pass/G3-fail.
   - Record the production B, seeds and code hashes (`00_…` uses B = 30; the spec says B = 100) inside the SHA-locked file.

Item 2 is the most important amendment. The draft only reports power under a correctly specified model, and P3-v1 and P3-v2 failed on instrumentals, not on power.


## PART D — VERBATIM R1 PRE-UNBLINDING REVIEW (CHATGPT `gpt-6.1-sol`)
**R1 verdict: MAJOR REVISION — do not freeze the current lock.** The exact `A2=0` nesting is a real improvement, but the present design still permits a hardware/photometry confound to satisfy the proposed confirmation rules. Several implementation claims also exceed what the inspected code establishes.

I made exactly three workspace inspections: one targeted code search, one code excerpt, and one JSON read. I did not execute the analysis or fetch or inspect any fresh-star astrometry. The hierarchical profile implementation was not available in these inspections; my comments on it concern the specification.

**1. Model and code findings**

- **`K_visit_FOV` is PSD, but “exact” describes its algebra, not the physical visit assignment.** Its blocks are correctly constructed as \(uu^\top\). However, lines 56–60 group observations by elapsed time from the **first observation of the current block**, not by successive gaps. Those are different definitions. Input sorting is assumed without assertion; empty input fails; invalid FOV values are not checked here. Lock chronological sorting, duplicate handling, valid FOV decoding, time units, and the precise visit algorithm. Require prespecified 1-day and 2-day sensitivity results.

- **The bare `cf_al` centering changes the fixed-effect model.** Line 76 subtracts its mean, but `X_fix` has no constant column. Generally,
  \[
  \operatorname{span}(X,c)\ne\operatorname{span}(X,c-\bar c\,\mathbf1).
  \]
  Therefore this is not merely numerical conditioning. Use the documented physical design column unchanged, or demonstrate an explicitly equivalent transformation preserving the complete fixed-effect column space. This matters before describing the model as an “exact 8p” model.

- **Hardware gates are not implemented in the inspected design.** Lines 91–94 add photometric threshold indicators. There are no hardware gate inputs. Moreover, gate indicators model offsets; they do not automatically account for gate-dependent residual variances, FOV interactions, or visit effects. The fixed 0.5-mas prior can also shrink an instrumental correction enough to leave residual structure for `A2`.

- **The nuisance prior depends on encoding.** Standardizing each column and assigning independent equal priors makes duplicate or highly correlated columns consequential: adding another representation changes \(XX^\top\). Hardware class encoding, reference category, rare-class rules, scaling, and interactions must be frozen. Arbitrarily adding all dummy columns is not innocuous under this prior.

- **Exact null inclusion is verified; global optimization is not.** Lines 186–210 retain the null solution and recompute its likelihood correctly. That prevents the previous fallback inconsistency. It does not establish that the alternative maximum was found. There are three local optimization starts, no convergence-status requirement, and no separate optimized `A1=0, A2>0` face. The interior lower bound on `A1` is \(10^{-4}\), whereas the specification permits zero. Define and evaluate relevant boundary faces and record convergence failures and upper-bound hits.

- **The REML rank fallback is unsafe.** Lines 120–128 add a ridge to \(X^\top S^{-1}X\) if Cholesky fails, while retaining the original parameter count and interpreting the result as flat-prior REML. This is not a valid general repair for a rank-deficient fixed design. Use rank-revealing factorization with a locked policy; unidentified mandatory columns should produce a declared failure, not a silently regularized likelihood.

- **CV is blocked by row count, not by visit, and is not visibly nested.** Line 216 can split a visit across train and test. The Gaussian predictive equations correctly include covariance across the split and uncertainty in fitted fixed effects; training-only nuisance scaling is also appropriate. But the resulting estimand can include prediction using another observation from the same instrumental visit. For the proposed robustness claim, hold out whole visits. No inner model-selection loop appears here: call this five-fold blocked CV unless an actual inner procedure is specified. Also replace silent skipped folds and `-1e6` sentinels with explicit invalid-result handling.

- **The inspected bootstrap uses `B=30`, not 100.** Lines 277–286 give a minimum reported `p_boot` of \(1/31=0.03226\). Thus **`p_boot < 0.01` is impossible in this implementation**. With the proposed `B=100`, it becomes possible only when no bootstrap replicate reaches the observed statistic. Production code may differ, but that remains unverified. Observed and bootstrap fits do use the same fitting functions here.

Source: [inspected model code](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/00_dev_calibrate_kvfov_model.py:50).

**2. Confounding is presently a confirmation blocker**

The JSON shows substantial imbalance **after pairing**:

| Covariate | Arm A SMD | Arm B SMD |
|---|---:|---:|
| Median G | −2.406 | −1.573 |
| Median BP−RP | +2.062 | +3.822 |
| Fraction G<8.8 | +2.563 | +1.695 |
| Gate crossings | Not reported | +2.492 |

These are not credible balanced comparisons. Pair counts of 42 and 54 do not repair lack of common support. A regression coefficient controlling for brightness can still depend almost entirely on extrapolation.

Source: [balance and synthetic results](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/03_p3v3_pre_unblinding_balance_power.json).

**Yes: require a mandatory hardware/common-support sub-gate.** Put it in G2 and reference it from the final confirmation rule. Do not retain “restricted brightness **or** hardware controlled”: that creates an analyst-selectable escape route.

Median `G>=8.8` alone is insufficient. A variable star can satisfy it while repeatedly entering brighter gate regimes. Match or restrict on the actual distribution of gate classes, gate transitions, brightness range, colour, and observing geometry. `frac_hw_gated` and `n_hw_gate_classes` discard which classes occur and with what frequency.

Freeze the matching algorithm before access. If hardware metadata are needed to instantiate matches, use a separate metadata-only stage with outcomes inaccessible. Insufficient overlap must return `INCONCLUSIVE_OR_CONFOUNDED`, not permission to substitute a more favourable regression.

**The radius problem is separate and equally serious.** First, `Qflg D/E` should not itself be called a saturation flag. The 2MASS documentation distinguishes photometric quality from read mode and saturation handling; E includes poor fits, failed fits, and inadequate frame detections. Check the **Ks-specific** quality and read flags rather than treating a whole JHK quality string as Ks evidence. [2MASS catalogue documentation](https://www.ipac.caltech.edu/2mass/releases/allsky/doc/ancillary/pscformat.html).

If 58/65 large stars have unreliable Ks-derived radii, merely deleting them leaves seven stars. The remedy is an independently defensible radius source with uncertainties, or a narrower claim. A van Belle proxy sharing the same compromised photometry is not independent validation.

Radius errors affect cohort membership, the amplitude ratio, and the G3 predictor simultaneously. They require a frozen measurement-error and selection-sensitivity analysis. **Widening the physical window to accommodate unknown radius bias does not solve this.**

**3. Thresholds, hierarchy, and interpretation**

- **The synthetic results do not establish whole-protocol power.** They establish performance for selected summaries under a favourable simulator. There is no demonstrated probability of passing G1∧G2∧G3, especially the restricted hardware comparison, radius validation, binary exclusion, and H2. One null realization with 65 stars cannot establish “exact null calibration.”

- **`LRT>2.71` is not a universal 5% threshold here.** Under `A2=0`, `ell2` is unidentified. The usual simple boundary-mixture justification cannot simply be assumed. Calibrate the implemented search empirically.

- **The conjunction is not intrinsically a multiplicity loophole.** Requiring correlated tests all to pass is conservative relative to allowing any one to pass. Nevertheless, Stouffer, summed LRT, and exceedance counts are largely repeated summaries of the same evidence, not three independent confirmations.

- **Summed LRT needs an influence condition.** Your archived outlier example is precisely the warning. Prespecify leave-one-star-out analysis, recalibrated identically under the null. Do not remove whichever star looks inconvenient after inspection.

- **Independent per-star bootstraps do not reproduce shared Gaia systematics.** Cohort calibration must address cross-star dependence through an explicit shared-systematics simulation or defensible grouping model. Calling Cholesky draws “exact” establishes sampling from the fitted covariance, not exact composite-null p-values.

- **10,000 combined draws have limited tail precision.** At \(p=0.001\), approximately ten exceedances are expected, giving roughly 32% relative Monte Carlo standard error. Use plus-one probabilities and a prespecified Monte Carlo uncertainty rule; a zero exceedance count must never become `p=0`.

- **CV zero is an arbitrary practical boundary.** A positive median and two-sided Wilcoxon significance do not directly establish a positive population median without distributional assumptions. Freeze the unit of analysis, tie handling, direction, and a scientifically useful predictive margin. Calibrate that margin before fresh outcomes are accessible.

- **`log10(sigma_2D)` is undefined at the exact null.** Exact zero estimates are expected and scientifically meaningful. Use a prespecified statistic defined at zero; an opportunistic pseudocount would reintroduce discretion.

- **The `[0.03,0.25]` window is not strong mechanistic evidence.** It may be a broad plausibility screen, but `0.25` cannot be justified as compensation for unknown Ks bias. Confirm whether the cited theoretical percentage refers to per-axis RMS, radial RMS, radius, or diameter: the code reports `sqrt(2)*A2`.

- **Nonsignificant controls do not establish specificity.** `emp_p_z>=0.01` and median CV≤0 do not bound an undetected control effect. Pooling 45 Cepheids with 15 SRVs can hide failure specifically in the red controls. Prespecify a meaningful upper bound on control amplitude or predictive gain, report both classes separately, and state when the SRV sample cannot support equivalence.

- **The acceleration filter is outcome-derived.** It avoids directly selecting on `sigma_2D/theta_R`, but its p-value comes from the same astrometry and can respond to the putative signal. Describe it as a prespecified astrometry-derived sensitivity, not statistically independent binary ascertainment. Recompute the entire filter in relevant simulations.

For G3, a 62-point curve is **not itself an exact hierarchical likelihood**. Profiling each star over nuisance parameters and then combining profiles generally differs from integrating the star-level likelihood under a population model. Freeze the actual population likelihood, intrinsic scatter, treatment of zero amplitudes, radius uncertainty, and inference calibration.

The grid ending at 3 mas also does not cover the individual fit bound of 5 mas. Use adaptive refinement and endpoint extension under a fixed rule. `UNBRACKETED` must prevent a claimed finite bound or confirmatory interval.

Finally, **H2 cannot contain a post-result “underpowered” exception**. Since angular radius combines physical radius and inverse distance, `b_R` and `b_d` need their covariance, predictor construction, and shared input errors assessed together. My recommendation is to make H2 secondary and restrict the main claim to a radius-associated 2D excess. If physical-radius mechanism confirmation is essential, both coefficients must remain mandatory, with failed identification or insufficient precision returning inconclusive.

**4. Six amendments required before SHA-256 lock**

1. **Freeze executable model semantics.** Correct the `cf_al` column-space issue; implement documented hardware inputs and encoding; define visit construction and 1-/2-day sensitivity; handle fixed-design rank explicitly; optimize boundary faces; lock failure rules. Verify these with synthetic inputs before freezing code hashes.

2. **Replace current G2 matching with a mandatory common-support rule.** Freeze matching variables, calipers, class-specific contrasts, maximum imbalance, minimum retained information, and positive-direction criteria. A candidate balance ceiling is absolute SMD≤0.10 on prespecified confounders, assessed alongside distributional overlap. Require the hardware-restricted contrast; no fallback “OR” analysis. Failure of support means inconclusive.

3. **Resolve radius validity before making radius-dependent confirmation possible.** Freeze a provenance-ranked radius source, band-specific photometric quality rules, uncertainty propagation, and cohort-misclassification sensitivity. Require independent validated-radius support for G3. Shared-input proxies are sensitivity analyses only.

4. **Calibrate the complete inferential procedure.** Freeze bootstrap counts, ties, probability transforms, seeds, combined-statistic construction, cross-star dependence treatment, and Monte Carlo uncertainty. Choose per-star replication sufficient for the actual thresholds. Simulate the full decision table under nulls and alternatives, including gate-dependent variance, chromatic structure, outliers, radius errors, and acceleration filtering.

5. **Replace ambiguous predictive and population tests.** Use whole-visit CV with explicit invalid-fold handling; define a positive predictive margin; use zero-safe amplitude contrasts; specify the hierarchical likelihood and adaptive profile rules. Test differences between dependent partial correlations with uncertainty, rather than accepting a bare ordering of point estimates.

6. **Freeze a complete decision table and claim ceiling.** Require every mandatory gate to be evaluable and pass for confirmation; require prespecified influence robustness. Make H2 either always mandatory or always secondary. Rename the negative category to `NO_DETECTED_2D_EXCESS` unless a valid upper bound excludes a prespecified scientifically relevant signal. Missing telemetry, poor overlap, unreliable radii, unbracketed inference, and computational failures must map to inconclusive.

**The decisive issue is identification:** the current fresh cohort may detect a 2D covariance component, but it has not yet demonstrated that the design can distinguish radius dependence from brightness, colour, hardware regime, and radius-proxy error. That distinction must be secured before unblinding.

No files were modified. The required project diary could not be written because this session has read-only filesystem access.

## PART E — VERBATIM R2 POST-EXPERIMENT AUDIT (CLAUDE OPUS)
# R2 Post-Unblinding Referee Audit: Study P3-v3 (FOV-resolved, strictly classical)

I used all 4 allowed inspections: the full lock JSON, a targeted grep plus lines 78–497 of `p3v3_engine.py`, and a decision-logic grep of `05_run_locked_p3v3_analysis.py`. I did not open `05_locked_p3v3_results.json`. I took your quoted numbers as given and did not recompute anything.

---

## 1. Protocol and code compliance

**Matches the lock**
- **Nesting.** `fit_sum_bv` starts from `A2 = 0.0`, optimises the separate `A1 = 0, A2 > 0` face and the interior face, and asserts `|ll_chk − best_ll| < 1e-6` (`p3v3_engine.py:253-298`). The LRT is non-negative by construction.
- **Colour factor.** The raw uncentred `cf_al` goes through a QR orthogonal check with a clean 7p fallback and no ridge (`:90-103`).
- **CV is leakage-free.** Folds are assigned per visit (`:346-347`). Nuisance standardisation, the gate reference class and all hyperparameters are refit on the training mask in each fold (`:384-392`). The predictive density is the joint `V_s`, including fixed-effect uncertainty (`:366-367`). Failed folds return NaN, with no `-1e6` sentinel.
- **Empirical combination.** Observed p-values use `(B+1)`. The leave-one-out null uses `B` with `B−1` comparators, so the two are consistent (`:467, :478`). The MC uses a plus-one p and fixed seed `20261208`.
- **Decision table.** The code applies `CONFIRMED` only if all of `g1, g2, g3, plaus, sens_agree` pass (`05_run…:503`). G1 implements `p < 0.001`, LOSO `< 0.005` and CV lower bound `> 0` (`:468-470`). `sens_agree` uses `p < 0.01` on each sensitivity, which is stricter than the lock's "agree in sign".

**Protocol deviation that affects the verdict**
- **D1. G2(3) is not implemented as locked.** The lock requires "LARGE > MED Mann-Whitney p < 0.05 **in overlapping G regime**". The code runs Mann-Whitney on the full subpools (`05_run…:428`). The only overlap subset it computes is a BP-RP overlap, which is a different control. The lock itself pre-registers the overlapping-G subset as `medG_ge_8p8`: LARGE 10, MED 14. I did not inspect the line defining `g2_dose_ok`, but the reported `p = 6.21e-7` is the full-pool test. The G2(3) criterion as locked has therefore not been evaluated. If it fails, the lock's own table gives `INCONCLUSIVE_OR_CONFOUNDED`. This is the main reason the verdict below is conditional.

**Minor implementation issues (none of these change the verdict)**
- **CV folds are contiguous time blocks** (`floor(arange·5/n_vis)`, `:346`). Each test fold is about 1.1 yr of data that the model must extrapolate or bridge. This systematically rewards long-coherence structure (ell of 400 d or more) over stochastic structure on the scale of `P_puls`. A CV-HL of +3.13 should therefore be read partly as evidence of predictable long-timescale sky-plane wander, not specifically of convection. In the synthetic suite, the Chiavassa-level injection (`c = 0.10`) gave CV-HL < 0 and failed G1. The real signal behaves differently from the injected model.
- **Silent jitter on `S`.** `reml_details` silently adds `1e-10` or `1e-8·I` to `S` if Cholesky fails (`:163-168`). This is a covariance jitter, not a fixed-effect ridge, and is numerically negligible. Still, "zero silent regularisation" is not literally true.
- **The condition guard is mis-scaled.** It uses the ratio of the Cholesky diagonal (`:180`), which is about √cond, applied to unscaled columns (`ty²`, `pf`). It did not fire (0 `cf_dropped`, 200/200 with 5/5 folds), so this is latent only.
- **The profile is single-chain** with `maxiter = 60` (`:322`). It can under-maximise the profile at large `A2`. If anything that biases G3 slightly conservative.
- **The lower bound of `A1` in the profile is `1e-4`**, not exactly 0. This is negligible.

**Blindness.** Hashes are verified twice and there is zero overlap with the 463 prior stars. The Golden-Sample caveat is correctly disclosed. Membership may encode astrometric quality, which more likely biases against large-excess stars than towards them.

---

## 2. Adversarial critique of confounders and failure modes

**A. Gate 4 × extreme redness (the main unresolved confounder).**
- Pre-registered balance was already poor. `frac_g_lt_8p8` has SMD +2.56 (arm A) and +1.70 (arm B), and `med_bprp` has SMD +2.06 and +3.82.
- No compact control exists in the Gate-4 × `BP-RP ≳ 5.5` cell. The 6 Gate-4 Cepheids are blue. The 5 Gate-4 SMALL Miras have `BP-RP ≈ 4.1`. SRV has 0 Gate-4 stars.
- The single-hardware-gate refit removes gate transitions. It cannot remove a residual that is constant within Gate 4 and depends on colour or time, such as LSF/PSF chromaticity extrapolated beyond the calibrated colour range and modulated by the strong colour cycle of Miras. The smooth `dC·sin/cos` nuisance terms (prior sd 0.5 mas) absorb only the linear part.
- **Mitigating evidence:**
  - Within Gate-4 Miras, Spearman is +0.725.
  - Within the single-gate subset there is no brightness trend: 0.376 for `G ≥ 8.5` vs 0.350 for `G < 8.5`.
  - In the collinear G3 sensitivity, at fixed θ, redder stars give *smaller* excess (`bprp −0.21`). This is the opposite sign to a naive redness systematic, though VIF > 5 limits how much weight it can bear.
- **Weak counter-evidence:** the "non-Gate-4 LARGE = 0.924" figure rests on N = 2. The non-Gate-4 trend (ρ = +0.384) is carried by MED (N ≈ 9) against SMALL (N ≈ 40).
- **Inconsistency to reconcile.** 63/65 LARGE stars are Gate-4, which you describe as `G < 8.8`. Yet the lock counts 10 LARGE stars with median epoch `G ≥ 8.8`. That implies the onboard gating magnitude differs from epoch G for extreme-red sources. If so, "Gate 4" is partly a redness class, which reinforces confounder A.

**B. `frac_hw_gated` does not vary.** Its median is 1.00 in every subpool, so the G3 "hardware control" is nominal. G3 controls for nothing hardware-related. The hardware defence rests entirely on G2(2).

**C. γ_midIR = 1.54 against γ_2MASS = 0.96.**
- The AKARI 9 µm and IRAS 12 µm bands sit on the **10 µm silicate dust feature** of O-rich Miras. θ_midIR therefore carries a dust-emission and mass-loss component, so it is not a purely photospheric radius.
- A slope above 1 against a dust-inflated proxy points to the excess tracking circumstellar dust or mass-loss, or a correlate such as pulsation amplitude, more strongly than photospheric size.
- 2MASS is saturated for 65/65 LARGE stars, and single-epoch K for a Mira varies by about 1 mag. Errors-in-variables therefore attenuate γ_2MASS towards 0, so its agreement with 1.0 is partly fortuitous.
- The two radius proxies do not jointly pin down geometric (γ = 1) scaling.

**D. `col_span_95_5` is positive in the mid-IR model, and H2 gives `b_R = +3.46 [2.21, 4.87]`.**
- Excess grows with the colour-cycle amplitude.
- σ/R would scale roughly as R^2.5 at fixed distance. Because R_PL is a deterministic function of log P, this is really a steep **period** dependence. Simple photospheric convection with a constant fractional displacement does not predict that. Pulsation amplitude, mass-loss, dust asymmetry, or a colour-cycle-driven chromatic residual all would.
- `b_d = +0.74` is consistent with *any* phenomenon whose angular size scales as 1/d. That includes binary wobble and dust asymmetry, not only convection.
- **Key logical point:** angular radius scales as 1/d, so dose-response in θ cannot discriminate convection from any other angular-scale phenomenon.

**E. `log_sig_al_pred` = −1.28.** At fixed θ, the excess is larger where formal precision is better. This is either residual detection or estimation selection, or a bright-regime instrumental association. It does not support a purely astrophysical reading and should be reported.

**F. ell₂ hitting the 600 d bound (about 25% of the 34 significant stars).**
- These components have coherence comparable to a large fraction of the baseline. They are degenerate with jerk and orbital curvature that the quadratic 7p/8p motion model does not absorb, which is exactly what unresolved long-period companions produce.
- Combined with the contiguous-block CV, this subset probably contributes disproportionately to CV-HL.
- Median ell₂/P = 0.71 for the remaining stars is compatible with stellar-surface timescales. The bound-hitting subset is not.

**G. Cepheid `emp_p_sum_lrt = 1e-4` and the leaky acceleration filter.**
- The primary statistic (Stouffer) passes, and the sum-LRT is outlier-dominated, so the gate stands.
- However, this shows two things:
  1. The 2D-excess estimator responds to binarity.
  2. The `p_accel ≥ 0.01` filter **retained** a probable orbital binary, `5884729035255064064` (`p_accel = 0.0102`).
- The acceleration-filtered G1 result (N = 60) is therefore not a binary-free result. A binary rate of about 5–10% cannot produce 34/65 significant stars, but binaries can inflate both the amplitude and the CV gain.

**H. Amplitude.**
- The median σ_2D/θ_R of 0.187 sits inside the very wide locked window [0.03, 0.25]. It is about 1.7–3.7× the 5–11% Chiavassa+2018 convention that the lock itself cites, and the synthetic `c = 0.10` recovered 0.092.
- The observed excess is too large to be "Chiavassa-level convection" without an extra contribution, whether astrophysical or instrumental.

**I. Gaussian-null calibration.** The empirical p-values are parametric bootstraps from the fitted M3_1D_BV Gaussian null, and they are exact only under that model. Heavy-tailed epoch errors at very bright magnitudes would inflate significance. The LARGE median `min_G_ep` is 6.88, so some epochs approach the regime where gating is insufficient. The compact controls cannot test this, because they never reach that brightness.

---

## 3. Final verdict and DDRA disposition

**ACCEPT CONFIRMED_2D_SKY_EXCESS (with mandatory caveats), on condition that Check 1 passes.** If Check 1 fails, the lock's own table forces **DOWNGRADE TO INCONCLUSIVE_OR_CONFOUNDED**, and that must be applied without discretion.

The statistical detection holds up. It is significant at the MC floor, survives leave-one-star-out, has positive whole-visit CV, is robust to visit gaps, period aliasing, the W operator and the single-gate refit, and both separate controls are null. I found no leakage, no moved goal-posts in the code I inspected, and no numerical defect that would manufacture the signal. What the evidence does not support is any mechanistic reading.

**DDRA ledger classification:**
`CONFIRMED_2D_SKY_EXCESS — PHENOMENOLOGICAL; MECHANISM_UNRESOLVED; GATE4×EXTREME-RED INSTRUMENTAL RESIDUAL NOT EXCLUDED BY MATCHED CONTROL; CONDITIONAL ON G2(3) LOCK-LITERAL CHECK`

**What can be claimed:**
- A pre-registered, blind, confirmatory detection in Gaia DR4 epoch astrometry of a time-correlated, scan-angle-coherent (sky-plane) astrometric excess in large-angular-radius O-rich Miras.
- Median σ_2D ≈ 0.5 mas, about 0.19 θ_R(mid-IR proxy).
- The excess is monotonic in angular-radius proxies across 140 Miras.
- It is absent in bluer and fainter compact controls.
- It survives a within-star single-hardware-gate refit.

**What cannot be claimed:**
- Detection of convective or granulation photocentre motion.
- Agreement with Chiavassa+2018 amplitudes.
- Geometric γ ≈ 1 scaling.
- Exclusion of instrumental effects in the Gate-4 × BP-RP > 5.5 regime.
- Exclusion of unresolved companions or asymmetric dust scattering.
- Per-star mechanism attributions.
- Any non-classical interpretation.

---

## 4. Post-audit checks on cached data (3; none of them alter the locked pipeline)

1. **Lock-literal G2(3) (decisive).** Run one-sided Mann-Whitney(LARGE > MED) on `sigma_2d_sky`, restricted to the pre-registered overlapping-G subset `medG_ep ≥ 8.8` (LARGE N = 10, MED N = 14). Pass requires `p < 0.05`. Report it alongside the full-pool `6.21e-7`, and apply the lock table mechanically. Also reconcile why 10 LARGE stars with median `G ≥ 8.8` are classed as `dom_hw_gate == 4`.
2. **Long-coherence and binary subset.** On LARGE, recompute `emp_Z`/`emp_p`, CV-HL with 95% CI, and median σ_2D/θ_IR after excluding stars with `ell2_sky_d ≥ 570 d`. Separately, exclude stars with `p_8p_accel < 0.05`, a stricter threshold than 0.01. Report what fraction of the total CV gain comes from the `ell2 ≥ 570` subset.
3. **Confounder-adjusted dose-response inside Gate 4 and inside LARGE.** Among `dom_hw_gate == 4` Miras (N = 89), compute partial Spearman(log θ_IR, σ_2D | med_bprp_ep, col_span_95_5, med_G_ep, logP) with a 5,000-resample star-level bootstrap CI. Repeat within LARGE alone (N = 65). If the partial correlation within Gate 4 collapses to zero, the angular-scale interpretation cannot be separated from a Gate-4 × colour residual. That should be recorded as a caveat upgrade, not a verdict change.

---

## 5. Mandatory caveats (to be printed verbatim)

- "The detected quantity is a phenomenological sky-plane astrometric excess; this study does not establish its physical mechanism, and convective photocentre motion, unresolved companions, asymmetric circumstellar dust scattering, and Gate-4 × extreme-colour PSF/LSF residuals remain viable contributors."
- "63/65 FRESH_LARGE_MIRA stars are dominated by hardware Gate 4, and no compact control exists in the Gate-4 × BP-RP > 5.5 regime; the within-star single-gate refit excludes gate-transition artefacts but not a gate-constant, colour-dependent calibration residual."
- "The median excess (σ_2D/θ_R ≈ 0.19 using a mid-IR radius proxy that includes 10 µm silicate dust emission) exceeds the 5–11% amplitude of 3D convection models by ~1.7–3.7×; the steep scaling (γ_midIR = 1.54, b_R = 3.46) and positive colour-span dependence are not predicted by photospheric convection alone."
- "Angular-radius dose-response cannot discriminate convection from any phenomenon whose angular amplitude scales as 1/distance; about 25% of significant stars have GP coherence times at the 600 d prior bound, compatible with unmodelled orbital curvature, and the p_accel ≥ 0.01 filter demonstrably retained a probable binary Cepheid."
- "Empirical significances are parametric-bootstrap calibrations under a Gaussian null model; the G2(3) dose-response criterion was evaluated on full subpools rather than the pre-registered overlapping-G subset, and the verdict is contingent on the lock-literal re-evaluation [result: ____]."

---

## 6. Quantum labelling check

- The lock declares `"strictly_classical": true`.
- No quantum framing appears in the model specification, the gates, the decision table, or the engine and runner code I inspected.
- **Archival hazard:** the parent directory is named `gaia_dr4_quantum_pilot_20261208`. Make sure that path string does not end up in the report title, the DDRA ledger entry, or figure captions, where it could be read as framing.

**Confirmed: 0 quantum claims.**

## PART F — VERBATIM R2 POST-EXPERIMENT AUDIT (CHATGPT `gpt-6.1-sol`)
**Verdict: `DOWNGRADE TO INCONCLUSIVE_OR_CONFOUNDED`.**

The evidence supports a substantial, predictive excess **under the fitted sky-projected covariance model** in the large-Mira cohort. It does **not** presently support an independently audited confirmation: the runner omits a required G2 restriction, G3 component-specificity bootstrapping has a conditional rank defect, and the hierarchical calculation is less exact than advertised. These are concrete implementation concerns, beyond the unresolved astronomical confounders.

I restricted inspection to the four named study files, with continuations where tool output was truncated. I did not inspect cached observations, fetch logs, selection code, or previous studies, and did not rerun the analysis. No files or ledger entries were changed. The required project diary could not be written because access is read-only; this conversation records the audit.

## 1. Protocol and code compliance

### What is verified

The current lock and engine SHA-256 hashes **exactly match** the supplied values. The runner explicitly checks both before analysis.

Code inspection supports:

- Strict two-bit FOV decoding and chronological successive-gap visit assignment.
- Raw, uncentered `colour_factor_al` in the fixed-effect design.
- Exact primary `A2=0` nesting and an explicit pure-2D boundary face.
- Whole-visit, chronologically blocked CV, with nuisance transformations and gate activation determined from training observations.
- Predictive covariance including fixed-effect estimation uncertainty.
- Lower-triangular Cholesky simulation and matching primary observed/bootstrap fitting routines.
- Correct propagation of covariance through the visit-averaging operator, including projected jitter.

The results JSON records 200 analyzed stars, no drops, 200 valid five-fold CV results, no primary colour-factor drops, and the stated determinism results. These are **recorded outcomes**, not independently reproduced outcomes.

**I cannot certify pre-unblinding chronology or zero post-unblinding changes from matching present-day hashes.** The runner itself is not among the lock’s hashed code entries. It also checks the lock and engine hashes, but does not itself verify the frozen metadata and photometry hashes before reading inputs. The supplied overlap and selection-integrity statements remain outside this inspection’s independently verified scope.

### Material finding A: the G2 comparison does not implement its lock

The lock requires:

> “LARGE > MED Mann-Whitney p < 0.05 in overlapping G regime!”

[Runner lines 427–429](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/05_run_locked_p3v3_analysis.py:427) instead compare **all 65 large Miras with all 30 medium Miras**. The resulting unrestricted p-value feeds `g2_dose_ok`.

The BP–RP overlap calculation is a separate correlation and does not satisfy the G-overlap requirement.

**Consequence:** `G2=True` is not fully supported by the specified implementation. The lock also leaves “overlapping G regime” insufficiently operationalized; an interval chosen now must be disclosed as a post-audit interpretation, not represented as a previously fixed rule.

### Material finding B: component-specificity bootstrap can residualize against the wrong space

The point estimate uses least squares, which accommodates rank deficiency. The bootstrap instead uses unpivoted reduced QR and projects against **every returned Q column**, without determining numerical rank: [runner lines 83–94](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/05_run_locked_p3v3_analysis.py:83).

If `frac_hw_gated` is constant, its ranked column duplicates the intercept. QR can then introduce an arbitrary orthogonal completion, and projecting against it removes variation outside the actual control-column space. Even a variable supported by very few exceptional stars can become constant in bootstrap samples.

This is a **conditional implementation defect**; its realized impact requires checking cached covariate ranks. The narrowest gating margin is versus jitter, with a lower confidence bound of only `+0.0327`.

A necessary correction to the prompt: **median 1.00 in each subpool does not establish exact invariance.** The JSON’s nonzero likelihood ratios for this coefficient are also inconsistent with an exactly constant centered column under perfectly solved optimization. Sparse variation, numerical failure, or both must be distinguished.

### Material finding C: G3 is not an exact hierarchical REML calculation

[Engine lines 498–526](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/p3v3_engine.py:498) integrate interpolated **per-star profile likelihoods** against a Gaussian distribution of log amplitude.

That is a working hierarchical profile-likelihood construction. It does not integrate the per-star covariance nuisance parameters, and no population-regression REML correction is implemented.

Additional concerns:

- Exact zero amplitude is mapped to finite `log10(sigma)=-3.6`; subsequent interpolation and integration do **not** preserve an exact probability atom at zero.
- The latent distribution is integrated only over a finite amplitude interval.
- `tau >= 0.05 dex` is imposed. The primary estimate, `0.0549`, is close to this floor; several sensitivities hit it.
- Positive-amplitude profiles use one warm-start path, a 60-iteration budget, and no explicit pure-2D face at every grid point.
- Optimizer success and gradient convergence are not required before retaining likelihoods.
- Bracketed endpoints establish numerical crossings of the implemented objective. They do **not** establish frequentist coverage.

These issues do not prove that the positive radius association disappears. They prevent treating its reported precision and p-values as independently validated “exact” hierarchical inference.

### Other limitations

- The visit covariance allows any correlation **with equal marginal variances in the two FOVs**:
  \[
  \operatorname{Var}_{+}=\operatorname{Var}_{-}=s_{\rm fov}^{2}+s_{\rm vcom}^{2}.
  \]
  It is not a fully general bivariate covariance.
- The W transformation is implemented correctly, but its optimizer lacks the primary fit’s explicit zero-`A1` boundary search. “Exact operator” does not mean exact optimization.
- The Cholesky-diagonal ratio guard is not a true condition-number calculation.
- The single-hardware-gate refit passes `hw_gates=None`, activating the engine’s **photometric-threshold fallback**. Its data still have one hardware gate, but the refit is not free of gate-proxy nuisance columns.
- Primary bootstrap size is 100; single-gate and gap sensitivities use 50 and 40, respectively. Their calibration precision should be reported separately.
- I found no direct held-out-astrometry leakage in the CV routine. Upstream photometry matching, transit independence, and archive error construction were not inspected.

## 2. Adversarial confounder critique

| Issue | What survives the attack | What remains unresolved |
|---|---|---|
| **Gate 4 × extreme redness** | Within-Gate-4 gradients and single-gate persistence weaken a simple gate-transition explanation. | Constant-gate, time-dependent chromatic PSF errors remain possible. There is no adequate compact, equally red Gate-4 control population. |
| **Nearly invariant `frac_hw_gated`** | It records whether observations are gated. | It cannot meaningfully distinguish Gate 4 from Gates 7/8, or characterize gate-specific chromatic response. “Adjusted for hardware gating” overstates this covariate. |
| **Radius dose-response** | The monotonic amplitude pattern is substantial. | Brightness, colour, pulsation, dust, precision and detection thresholds also change across tiers. Rank tests on fitted amplitudes do not propagate their heterogeneous uncertainty or boundary masses. |
| **Component specificity** | The fitted 2D component carries more radius association than the listed nuisance components. | Those components share one decomposition. Unmodelled scan-dependent errors can preferentially enter the component whose kernel resembles them. This is not external physical identification. |
| **Visit-gap and W agreement** | These weaken explanations based only on short-visit antisymmetric offsets. | Gap tests may barely change the partition; that must be counted. W uses the same data and modelling assumptions, and its median LRT is only 1.214. |
| **Cross-star dependence** | LOSO shows the result is not attributable to one star. | Independent star-level bootstrap combinations do not represent shared spatial, temporal or calibration errors. LOSO does not test a systematic shared by many stars. |

### Radius proxies and the slope discrepancy

`gamma_midIR=1.542` has a reported interval excluding one. **Within this working model, it does not support a universal constant fractional displacement.** The 2MASS interval includes one, but overlapping intervals do not establish that the two slopes differ significantly; their estimates are strongly dependent.

Independent instruments provide an independent measurement channel, **not an independent physical nuisance budget**. Unsaturated mid-IR flux is still a flux-derived radius proxy, potentially influenced by circumstellar emission, molecular opacity, temperature, pulsation phase and catalogue cross-calibration. A correlation of `+0.940` with 2MASS cannot establish that either proxy measures unbiased photospheric radius.

All large Miras carrying the cited K-band saturation flag further limits interpreting 2MASS agreement as clean validation. Bright-AGB 2MASS reliability problems are documented in observational work, although that does not quantify the bias in this particular sample. [Magnus et al., 2024](https://www.aanda.org/articles/aa/pdf/2024/11/aa50677-24.pdf)

The significant `col_span_95_5` term and negative `log_sig_al_pred` coefficient admit several explanations: residual chromaticity, imperfect proxy calibration, genuine pulsation-related structure, covariate suppression, and selection/detectability effects. **Their signs do not uniquely identify any one explanation.** Their instability between radius proxies is a warning against a precise physical scaling law.

The secondary PL-derived radius/parallax regression is not independent mechanistic confirmation: both predictors inherit period–luminosity assumptions, and it was correctly designated non-gating.

### Timescales, binaries and dust

An `ell2/P≈0.705` ratio is compatible with several processes tied to pulsation or the observing window. A Matérn correlation length is **not** a measured convection turnover time or orbital period.

Approximately one-quarter of significant stars reaching 600 days means those timescales are censored by the search boundary. Amplitude, correlation length and fitted acceleration can trade off there.

Acceleration filtering does not exclude binaries: orbital orientation, phase, period and covariance absorption affect its power. Likewise, zero multipeak/blending flags do not exclude unresolved companions or asymmetric circumstellar emission.

The two Cepheid outliers are **binary candidates**, not established orbital binaries from these statistics alone. Their summed-LRT anomaly must remain visible. The preregistered Stouffer control gate passes, but the broader statement “the controls show no excess” is false.

Convection can generate photocentre variability; simulation-based predictions establish plausibility, not identification of this study’s signal. [Chiavassa et al., 2022](https://www.aanda.org/articles/aa/pdf/2022/05/aa43568-22.pdf) Dust scattering could also produce real sky motion while invalidating a specifically photospheric-convection interpretation.

### Significance ceiling

`emp_Z=12.38` is a standardized distance from the simulated null mean. **It is not a demonstrated 12.38-sigma Gaussian tail significance.**

The reported probability is the plus-one floor after zero exceedances in 20,000 combinations. Conditional on the empirical null table, zero exceedances give an approximate one-sided 95% upper bound of `1.5×10⁻⁴` on its exceedance probability. Neither calculation includes uncertainty from the small per-star bootstrap tables, fitted-null misspecification, or shared calibration errors.

## 3. Audited verdict and DDRA disposition

**`DOWNGRADE TO INCONCLUSIVE_OR_CONFOUNDED`.**

This is not rejection of the observed excess. Positive blocked CV, distributed cohort evidence and single-gate persistence make the phenomenon worth retaining. The downgrade follows from an unimplemented mandatory G2 restriction, unresolved G3 implementation/calibration concerns, and incomplete instrumental discrimination.

Recommended ledger fields:

| Field | Exact recommended value |
|---|---|
| `study_id` | `P3-v3` |
| `locked_reported_verdict` | `CONFIRMED_2D_SKY_EXCESS` |
| `r2_audited_classification` | `INCONCLUSIVE_OR_CONFOUNDED` |
| `evidence_status` | `POSITIVE_MODEL_CONDITIONAL_EXCESS_WITH_IMPLEMENTATION_FINDINGS` |
| `mechanism_status` | `UNIDENTIFIED` |
| `quantum_claims` | `0` |

These are recommended labels, not a claim about an inspected DDRA schema.

**Allowed claim:** In the selected fresh Golden-Sample cohort, the implemented analysis reports improved prediction from a sky-projected correlated component in large Miras and a positive association with angular-radius proxies.

**Disallowed claims:** fully verified preregistration compliance; instrument-independent confirmation of physical 2D motion; a validated universal radius law; proof of convection; exclusion of binaries or dust; 12.38-sigma discovery; or prevalence estimates for the general Mira population.

Preserve the original locked output unchanged and append the R2 disposition. Do not silently replace the historical verdict.

## 4. Three targeted checks before archiving

These are diagnostic supplements, not permission to change the locked output.

1. **Recover the missing G-overlap comparison.** On cached per-star results, report the common observed `med_G_ep` support of LARGE and MED, retained counts, median amplitudes and one-sided Mann–Whitney result. Report Gate-4 occupancy and colour balance within it. Document any original interval definition; otherwise explicitly label the interval interpretation post-audit.

2. **Audit control ranks and recompute component specificity.** Report `frac_hw_gated` unique values and counts, control-matrix singular values, and rank loss across bootstrap resamples. Repeat the 5,000 paired star bootstraps using rank-aware SVD/least-squares residualization consistently for point estimates and resamples. Report all three gating intervals, especially versus jitter.

3. **Stress-test G3 using cached profiles.** Refit with finer integration grids, alternative zero-coordinate floors and a lower `tau` floor, recording slope/CI changes and boundary hits. Also flag cached profile likelihoods exceeding the reported unrestricted optimum beyond numerical tolerance. This tests numerical dependence; it does not by itself validate hierarchical coverage.

## 5. Mandatory verbatim caveats

- “The locked software reported CONFIRMED_2D_SKY_EXCESS, but independent R2 review classifies the evidence as INCONCLUSIVE_OR_CONFOUNDED because protocol and inference implementation issues remain unresolved.”
- “The excess is conditional on the adopted covariance model; residual Gate-4–colour systematics and shared calibration errors have not been excluded.”
- “The angular-radius predictors are photometric proxies, and their calibration, saturation, pulsation and circumstellar-emission uncertainties are not fully propagated.”
- “Neither the fitted sky-projected component nor its timescale establishes convective photocentric motion; unresolved binaries and asymmetric circumstellar emission remain viable alternatives.”
- “emp_Z is not a Gaussian discovery significance, and the reported Monte Carlo probability is limited by finite bootstrap calibration and simulation resolution.”

## 6. Quantum labeling

**Strictly classical: confirmed within the inspected scientific specification and implementation. Zero quantum claims.** The inherited directory name is not scientific evidence or a quantum interpretation.
