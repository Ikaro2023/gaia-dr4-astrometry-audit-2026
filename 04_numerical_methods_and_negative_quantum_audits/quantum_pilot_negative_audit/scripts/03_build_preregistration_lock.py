"""
03_build_preregistration_lock.py
Resolves all Gaia DR4 cohort source_ids, verifies 0 overlap between dev and held-out cohorts,
hashes every input parquet file, and freezes pre_registration/PILOT_PREREGISTRATION_LOCK.json
BEFORE executing any pilot script.
"""
import hashlib, json, pathlib, datetime
import pandas as pd

G = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data")
ROOT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208")
LOCK_PATH = ROOT / "pre_registration" / "PILOT_PREREGISTRATION_LOCK.json"

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()

input_files = [
    "p5_v3_consumed_transits.parquet",
    "p5_v3rep_consumed_transits.parquet",
    "p6_v3_7th_consumed_transits.parquet",
    "p7_v4_8th_consumed_transits.parquet",
    "p6_v3_7th_star_catalog.parquet",
    "p7_v4_8th_star_catalog.parquet",
    "p6_v3_all_triggers_external_vetting.parquet",
    "prog3_ep_ast_raw.parquet",
    "prog3_ep_pho_raw.parquet",
    "prog3_mira_raw_epoch_chromatic_vs_convection.parquet",
]
file_hashes = {fn: sha256(G / fn) for fn in input_files}

# Verify zero overlap between P5/P6 dev shards and P7 held-out confirmatory shard
dev_sids = set()
for fn in ["p5_v3_consumed_transits.parquet", "p5_v3rep_consumed_transits.parquet", "p6_v3_7th_consumed_transits.parquet"]:
    dev_sids |= set(pd.read_parquet(G / fn, columns=["source_id"])["source_id"].unique().tolist())

p7_cat = pd.read_parquet(G / "p7_v4_8th_star_catalog.parquet")
p7_sids = set(p7_cat["source_id"].unique().tolist())
overlap = dev_sids & p7_sids
assert len(overlap) == 0, f"Unexpected overlap: {len(overlap)}"

# Select deterministic 8 real star instances for Hardware QROM+Comparator Amplification Benchmark (G5)
p6_cat = pd.read_parquet(G / "p6_v3_7th_star_catalog.parquet")
p6_nss_sid = int(p6_cat[p6_cat["stratum"] == "known_nss_orbit"].sort_values("source_id").iloc[0]["source_id"])
p7_nss_sids = [int(x) for x in p7_cat[p7_cat["stratum"] == "known_nss_orbit"].sort_values("source_id").head(2)["source_id"].tolist()]
p7_clean_sids = [int(x) for x in p7_cat[(p7_cat["stratum"] == "clean_11_16") & (p7_cat["non_lpv"] == True)].sort_values("source_id").head(2)["source_id"].tolist()]

hw_instances = [
    {"id": "I1_BD13_103_SB", "source_id": 2375361182363766912, "file": "p6_v3_7th_consumed_transits.parquet", "role": "blind_SB_discovery"},
    {"id": "I2_TYC2694_Alias", "source_id": 1864437232967357824, "file": "p6_v3_7th_consumed_transits.parquet", "role": "scan_law_alias_180d"},
    {"id": "I3_DL_Del_Mira", "source_id": 1812616008691319680, "file": "p5_v3rep_consumed_transits.parquet", "role": "mira_convection_trigger"},
    {"id": "I4_P6_NSS_0", "source_id": p6_nss_sid, "file": "p6_v3_7th_consumed_transits.parquet", "role": "known_nss_orbit_dev"},
    {"id": "I5_P7_NSS_0", "source_id": p7_nss_sids[0], "file": "p7_v4_8th_consumed_transits.parquet", "role": "known_nss_orbit_holdout"},
    {"id": "I6_P7_NSS_1", "source_id": p7_nss_sids[1], "file": "p7_v4_8th_consumed_transits.parquet", "role": "known_nss_orbit_holdout"},
    {"id": "I7_P7_Null_0", "source_id": p7_clean_sids[0], "file": "p7_v4_8th_consumed_transits.parquet", "role": "clean_blind_null_holdout"},
    {"id": "I8_P7_Null_1", "source_id": p7_clean_sids[1], "file": "p7_v4_8th_consumed_transits.parquet", "role": "clean_blind_null_holdout"},
]

lock = {
    "schema": "gaia_dr4_quantum_pilot_prereg_lock.v1",
    "locked_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "council_basis": [
        "council/r1_consult_claude_opus.md",
        "council/r1_consult_chatgpt_gpt61.md",
    ],
    "epistemic_rules": {
        "zero_hype_policy": "NEVER label classical methods (SDP-DRO, GP/SHO, AMS, oversampling) as quantum-enhanced or quantum-inspired.",
        "anti_lookup_oracle_rule_G2": "Prepaid-QROM + in-circuit threshold-comparator hardware runs MUST explicitly disclose classical precomputation of scores and are BARRED from claiming end-to-end Gaia speedup.",
        "extreme_tail_ceiling": "No empirical real-Gaia p_FAP <= 1e-7 claim from simulator tails; simulator AMS timing is strictly separated from empirical noise-model validity.",
        "azure_ehqc_cap": 40.0,
        "cost_cap_usd": 0.0,
    },
    "cohorts": {
        "dev_shards": ["p5_v3_consumed_transits.parquet", "p5_v3rep_consumed_transits.parquet", "p6_v3_7th_consumed_transits.parquet"],
        "dev_unique_stars": len(dev_sids),
        "heldout_confirmatory_shard": "p7_v4_8th_consumed_transits.parquet",
        "heldout_unique_stars": len(p7_sids),
        "dev_vs_heldout_overlap": len(overlap),
        "p3_epoch_photometry_stars": int(pd.read_parquet(G / "prog3_ep_pho_raw.parquet")["source_id"].nunique()),
        "hardware_8_instances": hw_instances,
        "quantization_audit_4_stars": [hw_instances[0], hw_instances[1], hw_instances[2], hw_instances[6]],
    },
    "input_sha256": file_hashes,
    "preregistered_gates": {
        "G1_oracle_quantization_and_correctness": {
            "kepler_ref_residual_max_rad": 1e-12,
            "score_quantization_tol_dchi2": 0.01,
            "threshold_disagreements_outside_tol": 0,
            "bit_widths_swept": [8, 12, 16, 20, 24, 28, 32],
        },
        "G2_anti_lookup_oracle_disclosure": {
            "required": True,
            "rule": "Explicitly separate prepaid-QROM circuit cost from full reversible Kepler+WLS arithmetic oracle cost.",
        },
        "G3_p2_grover_ftqc_crossover": {
            "required_speedup_for_advantage": 10.0,
            "adverse_perturbation_factor": 10.0,
            "ftqc_toffoli_rates_hz": [1e4, 1e6, 1e8],
            "physical_M_ceiling": 1e12,
            "dead_end_condition": "If robust 10x speedup fails for all M <= 1e12 at 1e6 Toffoli/s, record DEAD-END (Grover/Durr-Hoyer Gaia DR4 Orbit Search).",
        },
        "G4_p2_qae_vs_ams_crossover": {
            "target_tail_probs": [1e-7, 1e-9],
            "target_rel_error": 0.2,
            "classical_competitor": "Measured Adaptive Multilevel Splitting (AMS) on real Gaia DR4 scan schedules down to p=1e-7.",
            "dead_end_condition": "If QAE FTQC wall-clock exceeds measured classical AMS by > 10^3x, record DEAD-END (QAE Extreme-Tail FAP).",
        },
        "G5_hardware_qrom_comparator_amplification": {
            "n_instances": 8,
            "n_templates_per_instance": 16,
            "ideal_vs_exact_tol": 1e-8,
            "min_positive_gain_instances": 6,
            "require_aggregate_95ci_gt_0": True,
            "platforms": [
                "quantinuum.sim.h2-1e (Azure Quantum noisy hardware emulator, cap <= 40 eHQCs)",
                "QuTech Delft Tuna-9 (REAL 9Q superconducting QPU, minimal-CZ/RCCX diagnostic)",
            ],
        },
        "G6_classical_gaia_dr4_upgrades": {
            "p2_midpoint_injections_n": 1000,
            "p2_high_e_injections_n": 1000,
            "p2_high_e_range": [0.70, 0.95],
            "p2_min_recall_gain_pp": 5.0,
            "p2_require_paired_95ci_gt_0": True,
            "p3_chromatic_gp_dlpd_threshold": 5.0,
            "p3_min_mira_fraction_beating_kepler": 0.50,
            "p3_max_compact_control_fp_rate": 0.10,
            "p1_sdp_dro_classical_only": True,
        },
    },
}

LOCK_PATH.write_text(json.dumps(lock, indent=2), encoding="utf-8")
lock_sha = sha256(LOCK_PATH)
print(f"FROZEN PRE-REGISTRATION LOCK WRITTEN: {LOCK_PATH}")
print(f"LOCK SHA-256: {lock_sha}")
print(f"Dev unique stars={len(dev_sids)}, Held-out P7 stars={len(p7_sids)}, Overlap={len(overlap)}")
for inst in hw_instances:
    print(f"  HW inst: {inst['id']:20s} sid={inst['source_id']} ({inst['role']})")
