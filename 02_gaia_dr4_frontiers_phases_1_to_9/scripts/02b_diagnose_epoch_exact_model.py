"""
Diagnose exact Gaia DR4 EpochAstrometryGoldenSample observation model vs official AGIS catalog!
Why did collapse_to_transits give chi2/dof = 50 on 5p stars and 84 on AW Per HALF-1 vs 1.00 on HALF-2?!
"""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

aw_ep = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "golden_epoch_4flagships.parquet"))
aw_ep = aw_ep[aw_ep["source_id"] == 174489098011145216].copy()
print("=== AW PER RAW EPOCH TABLE INSPECTION ===")
print("Rows (transits):", len(aw_ep))
for i in range(5):
    r = aw_ep.iloc[i]
    print(f"Row {i}: transit_id={r['transit_id']}, len(pos)={len(r['centroid_pos_al'])}, "
          f"t_range=[{min(r['obs_time_tcb'])}, {max(r['obs_time_tcb'])}], "
          f"psi={r['scan_pos_angle']}, pf={r['parallax_factor_al']}, "
          f"pos[:3]={np.round(r['centroid_pos_al'][:3], 3)}, err[:3]={np.round(r['centroid_pos_error_al'][:3], 4)}, "
          f"used={r['used_by_agis_al']}, cf={r['colour_factor_al']}, aen={r['agis_source_excess_noise']}")

# Check scan_pos_angle distribution across ALL 69 transits of AW Per!
psis = [float(np.atleast_1d(x)[0]) for x in aw_ep["scan_pos_angle"]]
print(f"\nAW Per scan_pos_angle min={min(psis):.3f}, max={max(psis):.3f}")
# Check obs_time_tcb range across all transits!
ts = [float(np.atleast_1d(x)[0]) for x in aw_ep["obs_time_tcb"]]
print(f"AW Per obs_time_tcb (days) min={min(ts)/86400e9:.2f}, max={max(ts)/86400e9:.2f}, span={(max(ts)-min(ts))/(365.25*86400e9):.3f} yr")

# Check per-transit residual against official 5p (plx=0.926907, pmra=0.475619, pmdec=-1.337763)!!
# Wait: compare collapse_to_transits vs flattened CCD fit!
d_tr = dl.collapse_to_transits(aw_ep, only_agis=True, include_aen=False)
# Check if any transit has huge y or huge scatter!
print("\nAW Per transits with |y| > 10 mas or sig > 1 mas:")
print(d_tr[(d_tr["y"].abs() > 10) | (d_tr["sig"] > 1)][["transit_id", "n_ccd", "t_yr_2017_5", "psi_rad", "pf", "y", "sig_formal", "sig", "blended_frac"]].to_string())

# Compare 5p fit on: (1) CCD-level, (2) Transit-level unweighted/formal, (3) Transit-level Huber/sigma-clipped, (4) with colour_factor_al!
# First inspect residuals of transit-level 5p fit on AW Per!
f_tr = dl.fit_transit_wls(d_tr, order=1, t_col="t_yr_2017_5")
d_tr["res_5p"] = f_tr["res"]
d_tr["z_res"] = d_tr["res_5p"] / d_tr["sig"]
print("\nTop 10 largest |z_res| transits on AW Per:")
print(d_tr.reindex(d_tr["z_res"].abs().sort_values(ascending=False).index).head(10)[
    ["transit_id", "n_ccd", "t_yr_2017_5", "psi_rad", "pf", "y", "sig_formal", "sig", "res_5p", "z_res", "g_mag", "colour_factor_al"]
].to_string())

# Check what happens with EXACT CCD-level model on AW Per:
# Wait: why did 09b_local_epoch_analysis.py give plx=0.9478? Let's check psi_rad!!
print("\nWAIT A SECOND! Check scan_pos_angle units per transit in collapse_to_transits!")
bad_psi = 0
for _, r in aw_ep.iterrows():
    pa = np.atleast_1d(r["scan_pos_angle"]).astype(float)
    if np.nanmax(np.abs(pa)) <= 7.0:
        bad_psi += 1
print(f"Transits in AW Per where |scan_pos_angle| <= 7.0 (TREATED AS RADIANS INSTEAD OF DEGREES!!): {bad_psi} / {len(aw_ep)}")
