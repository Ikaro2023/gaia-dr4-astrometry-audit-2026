import os
import numpy as np
import pandas as pd
from scipy import stats
import sys
sys.path.insert(0, r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\scripts")
from gaia_cdn_fast import fetch_ids_fast, get_table_index, fetch_regions_fast

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"

print("="*85)
print("DEEP DIVE: GAIA DR4 NssMultipleOrbits OrbitalAlternativeJerk PM-COLLINEARITY BUG (400 SHARDS)")
print("="*85)
_, all_mo = get_table_index("Gaia/gdr4/Non-single_stars/NssMultipleOrbits")
uniq_r = sorted(set(x[0] for x in all_mo))
regs = uniq_r[::max(1, len(uniq_r)//400)][:400]
cols_mo = [
    "source_id", "solution_type", "parallax", "parallax_error", "pmra", "pmdec",
    "period", "eccentricity", "semi_major_axis", "significance", "bic", "flags", "rv_used",
    "acceleration_ra", "acceleration_ra_error", "acceleration_dec", "acceleration_dec_error",
    "derivative_acceleration_ra", "derivative_acceleration_dec", "astrometric_jitter"
]
mo = fetch_regions_fast("Gaia/gdr4/Non-single_stars/NssMultipleOrbits", regs, columns=cols_mo, max_workers=12)
print(f"Fetched {len(mo)} NssMultipleOrbits rows across 400 sky regions (~27% of all DR4)!")
mo.to_parquet(os.path.join(DATA, "nss_multiple_orbits_400shards.parquet"))

# Cross-match with GaiaExoplanetCandidates!
exo = pd.read_parquet(os.path.join(DATA, "GaiaExoplanetCandidates.parquet"))
exo_ids = set(exo["source_id"].astype(int))
mo["in_exo"] = mo["source_id"].astype(int).isin(exo_ids)

m = mo["acceleration_ra"].notna() & mo["acceleration_dec"].notna() & (mo["parallax"] > 0)
pop = mo[m].copy()
pop["pm"] = np.hypot(pop["pmra"], pop["pmdec"])
pop["a_norm"] = np.hypot(pop["acceleration_ra"], pop["acceleration_dec"])
pop["a_err"] = np.hypot(pop["acceleration_ra_error"], pop["acceleration_dec_error"])
pop["a_snr"] = pop["a_norm"] / pop["a_err"]
pop["cos_signed"] = (pop["acceleration_ra"]*pop["pmra"] + pop["acceleration_dec"]*pop["pmdec"]) / (pop["a_norm"] * pop["pm"])
pop["abs_cos"] = pop["cos_signed"].abs()
pop["persp_scale"] = pop["pm"] * pop["parallax"]
# Implied v_r if acceleration were perspective acceleration: a_persp = -2.05543e-9 * plx * pm * v_r
pop["vr_implied_kms"] = -(pop["acceleration_ra"]*pop["pmra"] + pop["acceleration_dec"]*pop["pmdec"]) / (2.05543e-9 * pop["parallax"] * pop["pm"]**2)

for st in ["OrbitalAlternativeAcceleration", "OrbitalAlternativeJerk"]:
    g = pop[pop["solution_type"] == st]
    if len(g) < 20: continue
    rho, p = stats.spearmanr(g["persp_scale"], g["abs_cos"])
    rho_pm, p_pm = stats.spearmanr(g["pm"], g["abs_cos"])
    pos_cos = (g["cos_signed"] > 0).mean()
    print(f"\n--- {st} (N={len(g)}, in_exo={g['in_exo'].sum()}) ---")
    print(f"  Overall: mean|cos|={g['abs_cos'].mean():.4f} (iso=0.6366), frac(cos>0)={pos_cos:.3f}")
    print(f"  Spearman(|cos|, mu*plx)={rho:+.4f} (p={p:.3e}) | Spearman(|cos|, pm)={rho_pm:+.4f} (p={p_pm:.3e})")
    # Bin by persp_scale (mu*plx) AND by rv_used!
    print("  By persp_scale (mu*plx [mas^2/yr]):")
    for lo, hi in [(0, 200), (200, 1000), (1000, 5000), (5000, 20000), (20000, 1e9)]:
        b = g[(g["persp_scale"] >= lo) & (g["persp_scale"] < hi)]
        if len(b) >= 5:
            f90 = (b["abs_cos"] > 0.9).mean()
            f95 = (b["abs_cos"] > 0.95).mean()
            fpos = (b["cos_signed"] > 0.9).sum()
            fneg = (b["cos_signed"] < -0.9).sum()
            pb = stats.binomtest(int((b["abs_cos"] > 0.9).sum()), len(b), 0.28708, alternative="greater").pvalue
            print(f"    [{lo:6.0f}, {hi:9.0f}): N={len(b):4d} | mean|cos|={b['abs_cos'].mean():.4f} | f(|cos|>0.9)={f90:.3f} (p={pb:.2e}) | +0.9:{fpos:3d} vs -0.9:{fneg:3d} | med |vr_imp|={b['vr_implied_kms'].abs().median():.0f} km/s")
    print("  By rv_used:")
    for rv_val, rg in g.groupby("rv_used", dropna=False):
        if len(rg) >= 5:
            print(f"    rv_used={str(rv_val):6s}: N={len(rg):4d} | mean|cos|={rg['abs_cos'].mean():.4f} | f(|cos|>0.9)={(rg['abs_cos']>0.9).mean():.3f} | +0.9:{(rg['cos_signed']>0.9).sum():3d} vs -0.9:{(rg['cos_signed']<-0.9).sum():3d} | med pm={rg['pm'].median():.1f}")
    # Check extreme |cos| > 0.98 cases!
    ext = g[(g["abs_cos"] > 0.98) & (g["a_snr"] > 20) & (g["persp_scale"] > 2000)].sort_values("persp_scale", ascending=False)
    print(f"  Extreme PM-locked cases (|cos|>0.98, a_snr>20, mu*plx>2000): N={len(ext)} (in_exo={ext['in_exo'].sum()})")
    if len(ext) > 0:
        print(ext[["source_id", "in_exo", "rv_used", "parallax", "pm", "period", "a_norm", "a_snr", "cos_signed", "vr_implied_kms"]].head(15).to_string(index=False))

# Also check whether van Maanen's Star or our top PAIR_M1 / Cepheids are in EpochAstrometryGoldenSample!
print("\n=== CHECKING EpochAstrometryGoldenSample FOR VAN MAANEN, AW PER, & PAIR_M1 FLAGSHIP ===")
check_ids = [2552928187080872832, 174489098011145216, 484349582303865088, 484349376140894592, 6025146733201615616, 782266484092919808]
ep_chk = fetch_ids_fast("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample", check_ids, columns=["source_id", "transit_id", "obs_time_tcb"], max_workers=6)
print(f"EpochAstrometryGoldenSample matches: {len(ep_chk)} rows, source_ids={ep_chk['source_id'].unique().tolist() if len(ep_chk)>0 else []}")
