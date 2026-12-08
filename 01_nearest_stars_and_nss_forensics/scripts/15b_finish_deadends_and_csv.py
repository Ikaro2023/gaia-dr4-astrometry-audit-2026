"""
Complete remaining DDRA Dead-End write-backs (DEAD-23, DEAD-24, DEAD-25, <=550 chars each),
verify full SHA-256 hash chain (`ddra feedback verify`), save receipt, and generate
clean CSV `results/kervella_nsd_corrigendum_items.csv` for Prof. Pierre Kervella.
"""
import json, os, subprocess, sys
import numpy as np
import pandas as pd

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206"
COUNCIL = os.path.join(BASE, "council")
DATA = os.path.join(BASE, "data")
RES = os.path.join(BASE, "results")
DDRA_ROOT = r"D:\BlobMath\BlobMath_20261201"
LEDGER = os.path.join(DDRA_ROOT, "ledgers", "ddra_method_feedback.jsonl")
BUNDLE_PATH = os.path.join(COUNCIL, "R2_INDEPENDENT_AUDIT_BUNDLE_20261206.md")
BUNDLE_SHA = "399b154ef6215eacf3cef1d4c4ac377dabbf378d3e61f1deb3824d6844d79210"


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
        "DEAD-23",
        "Heavy (m2 > 3 M_sun) Gaia DR4 NssMasses PAIR_M1 Dark Black-Hole Population",
        (
            "Heavy PAIR_M1 masses (N=68) cannot substantiate a clean BH population: 59/68 (58/68 even "
            "under 2x error inflation in cubic-parallax MC) fail Newtonian Gamma_K<=1 at 3 sigma (vs "
            "3/60=5% Control); model-free median radius_vector_acceleration_angle is 51.7 deg vs 2.8 deg "
            "Control (p=8.71e-15); all 10 non-strict-violated rows are MSC/WDS triples (BD+67 381 "
            "dPA=-50.2+/-7.7 deg) or <0.30 arcsec blends (26-60% IPD). Does not rule out compact objects in triples."
        ),
        "data/pair_m1_all68_vs_60ctrl_geom.parquet + scripts/14d/14e (non-circular central-force angle p=8.71e-15, 2x-inflated MC 58/68, 10/10 survivor check); circular m2 stats removed per R2 audit.",
        "Never trust NssMasses PAIR_M1 m2=m1|a1|/|a2| without checking Gamma_K<=1, radius_vector_acceleration_angle, accelerations_angle, and <0.35 arcsec IPD blending.",
    ),
    (
        "DEAD-24",
        "Physical Photocentre Convection Scaling from Raw Gaia DR4 AEN on Distant High-Latitude LPVs",
        (
            "Converting raw astrometric_excess_noise to physical length (l_ph=AEN*d) on distant "
            "high-latitude LPVs (N=64 matched) is floor-dominated (Spearman(l_ph, dist_kpc)=+0.649, "
            "p=4.44e-5; Spearman(l_ph, log_R)=+0.040, p=0.825) and unsuitable for convection-cell scaling. "
            "Removed misused ICP causal-parent attribution (l_ph depends deterministically on d); does not "
            "refute convection astrometry in nearby Miras."
        ),
        "data/agb_lpv_convection_matched.parquet + scripts/10c; R2 Claude P1-24 + Codex AGB1 narrowed wording applied.",
        "Never convert floor-limited angular AEN to physical AU length across wide distance ranges, and never run ICP when Y is a deterministic function of the environment variable.",
    ),
    (
        "DEAD-25",
        "Unvetoed/RVS-Uncleaned Gaia DR4 Wide-Binary +27% MOND Boost as Modified-Gravity Evidence",
        (
            "The raw +27.1% (p=4.0e-13) wide-binary v_tilde boost at 5-20 kAU (N=3,279, 36 DR4 regions) "
            "collapses under DR4 astrometric/CMD/RVS-precision cuts: drv_err<1.5 alone gives 0.988+/-0.135 "
            "(CI [0.75,1.31]), sep-dep |dRV|<3*sqrt(err^2+vc^2) gives 0.973+/-0.130, and |dRV|<2 gives "
            "0.999+/-0.099 (p=0.88). Removed '40% SB1 smoking gun' (37.1% is pure RVS noise, med err=2.3 km/s). "
            "Newton/MOND discrimination stays inconclusive at N=24-42 pending all-sky scaling."
        ),
        "data/wide_binaries_dr4_36reg_exact3d.parquet (7.01M stars, 36 regions) + scripts/11b/14a/14d/14e (100k Newton sim -0.54% bias, 37.1% noise check, cluster bootstrap); R2 audit applied.",
        "Always compute expected pure-RVS-noise fraction before claiming SB1 contamination, forward-model RV cuts, and use sky-region cluster bootstrap CIs.",
    ),
]

for de_id, title, mech, ev, fw in dead_ends:
    assert len(mech) <= 590, f"{de_id} too long: {len(mech)}"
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

verify_out = run_ddra(["feedback", "verify"])
status_out = run_ddra(["feedback", "status"])

with open(LEDGER, "r", encoding="utf-8") as f:
    final_lines = [json.loads(l) for l in f if l.strip()]

receipt = {
    "audit_bundle_path": BUNDLE_PATH,
    "audit_bundle_sha256": BUNDLE_SHA,
    "prev_ledger_head": "94c9eb049a8730a2ce596fe0661d60e26df58cb3d7bc07a016577afbc6d01c28",
    "new_ledger_head": final_lines[-1]["entry_sha"],
    "new_ledger_seq": final_lines[-1]["seq"],
    "total_entries": len(final_lines),
    "entries_added": [
        {"seq": e["seq"], "kind": e["kind"], "id": e["payload"].get("method_id") or e["payload"].get("dead_end_id"), "entry_sha": e["entry_sha"]}
        for e in final_lines[36:]
    ],
    "verify_output": verify_out,
}
with open(os.path.join(RES, "ddra_writeback_receipt.json"), "w", encoding="utf-8") as f:
    json.dump(receipt, f, indent=2)
print("\nSAVED CRYPTOGRAPHIC RECEIPT -> results/ddra_writeback_receipt.json")

# Generate crisp, reproducible CSV for Prof. Pierre Kervella (strictly within NSD scope + van Maanen external note!)
nsd = pd.read_parquet(os.path.join(DATA, "NearestStarsDynamics.parquet"))
lin = nsd[nsd["model_type"] == "lin"].copy()
rows = []

# 1. EV Lac negative error sentinel
ev = lin[lin["common_name"].fillna("").str.contains("EV Lac", case=False)]
for _, r in ev.iterrows():
    rows.append({
        "category": "NSD_negative_error_sentinel",
        "common_name": r["common_name"],
        "source_id": int(r["source_id"]),
        "model_type": r["model_type"],
        "column_flagged": "rv_astrom_error",
        "catalog_value": f"{r['rv_astrom_error']:.4f} km/s (rv_astrom={r['rv_astrom']:.3f})",
        "diagnostic_note": "Negative uncertainty sentinel (-0.001 km/s) in model_type='lin' row",
    })

# 2. Isolated rv_spect=NaN white dwarfs with accel_tan_snr > 2 & PM-collinear accel_tan
wds = lin[(lin["rv_spect"].isna()) & (lin["accel_tan_snr"] > 2.0)].copy()
mu = np.hypot(wds["pmra"], wds["pmdec"])
at = np.hypot(wds["accel_ra"], wds["accel_dec"])
wds["cos_pm_at"] = (wds["pmra"]*wds["accel_ra"] + wds["pmdec"]*wds["accel_dec"]) / np.maximum(mu * at, 1e-12)
p_at = np.hypot(wds["persp_accel_ra"], wds["persp_accel_dec"])
wds["cos_pm_persp"] = (wds["pmra"]*wds["persp_accel_ra"] + wds["pmdec"]*wds["persp_accel_dec"]) / np.maximum(mu * p_at, 1e-12)
for _, r in wds.sort_values("accel_tan_snr", ascending=False).iterrows():
    if "WD" in str(r.get("sptype", "")) or "D" in str(r.get("sptype", ""))[:1] or abs(r["cos_pm_at"]) > 0.8:
        rows.append({
            "category": "NSD_missing_rv_persp_convention",
            "common_name": r["common_name"],
            "source_id": int(r["source_id"]),
            "model_type": r["model_type"],
            "column_flagged": "rv_spect / persp_accel / accel_tan",
            "catalog_value": f"accel_tan={r['accel_tan']:.4f} mas/yr2 (SNR={r['accel_tan_snr']:.1f}), rv_astrom={r['rv_astrom']:.2f}+/-{r['rv_astrom_error']:.2f}",
            "diagnostic_note": f"rv_spect=NaN; cos(persp_accel,pm)={r['cos_pm_persp']:.5f}, |cos(accel_tan,pm)|={abs(r['cos_pm_at']):.4f} (likely unsubtracted radial perspective term)",
        })

# 3. Tabit extreme DACE accel_spect
tab = lin[lin["common_name"].fillna("").str.contains("Tabit", case=False)]
for _, r in tab.iterrows():
    rows.append({
        "category": "NSD_DACE_extreme_slope",
        "common_name": r["common_name"],
        "source_id": int(r["source_id"]),
        "model_type": r["model_type"],
        "column_flagged": "accel_spect",
        "catalog_value": f"accel_spect={r['accel_spect']:+.2f}+/-{r['accel_spect_error']:.2f} m/s/yr (accel_tan={r['accel_tan']:.4f} mas/yr2)",
        "diagnostic_note": "Implies ~21.6 mas/yr2 tangential accel for non-LOS orientation (isotropic P<3e-8) vs 0.005 observed; check DACE instrument offsets/aliasing",
    })

# 4. 3 Northern M dwarfs with strong Gaia DR4 RVS tension (after exact D/sqrt(12) + empirical MC check)
rvs = pd.read_parquet(os.path.join(DATA, "dace_extreme_dr4_rvs.parquet"))
for nm in ["GJ 1151", "G 144-25", "G 111-47"]:
    sub = rvs[rvs["common_name"] == nm]
    if len(sub):
        r = sub.iloc[0]
        dur = float(r["rv_time_duration"]) / 365.25
        D = float(r["accel_spect"]) * dur / 1000.0
        rows.append({
            "category": "NSD_DACE_high_slope_vs_DR4_RVS",
            "common_name": nm,
            "source_id": int(r["source_id"]),
            "model_type": "lin",
            "column_flagged": "accel_spect",
            "catalog_value": f"accel_spect={r['accel_spect']:+.1f}+/-{r['accel_spect_error']:.1f} m/s/yr",
            "diagnostic_note": f"Over DR4 RVS span {dur:.2f} yr (N={int(r['rv_nb_transits'])}), D={D:.2f} km/s (D/sqrt12={D/np.sqrt(12):.3f}) vs DR4 std_rob={r['rv_std_dev_robust']:.3f} km/s, p={r['rv_chisq_pvalue']:.5f}, Abbe={r['rv_abbe_value']:.3f}",
        })

# 5. van Maanen's Star (flagged explicitly as external DR4 NSS discrepancy vs NSD!)
vm = lin[lin["source_id"] == 2552928187080872832]
if len(vm):
    r = vm.iloc[0]
    rows.append({
        "category": "External_DR4_NSS_vs_NSD_discrepancy",
        "common_name": r["common_name"],
        "source_id": int(r["source_id"]),
        "model_type": "lin (vs NssMultipleOrbits)",
        "column_flagged": "NssMultipleOrbits.acceleration_ra/dec",
        "catalog_value": f"NSD rv_astrom={r['rv_astrom']:.2f}+/-{r['rv_astrom_error']:.2f} km/s vs NSS |a|=1.331 mas/yr2 (implies v_r~-940 km/s!)",
        "diagnostic_note": "Outside NSD (DR4 NSS team): 81-transit WLS on AGIS-used EpochAstrometryGoldenSample favors 6p perspective (rv_astrom=-15.2+/-3.7 km/s, BIC=134.2) vs NSS accel chi2=63,998 (chi2/dof=842)",
    })

csv_path = os.path.join(RES, "kervella_nsd_corrigendum_items.csv")
pd.DataFrame(rows).to_csv(csv_path, index=False)
print(f"\nSaved crisp Kervella corrigendum CSV ({len(rows)} rows) -> {csv_path}")
