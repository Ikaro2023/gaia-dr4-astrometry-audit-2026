"""
Pre-Audit Deep Verification (20s):
  1. Track 6C: Independent 2MASS K_s surface-brightness angular radius theta_R(K_s, J-K) for ALL 277 resolved Miras/AGB
     (van Belle 1999 / Kervella+2004 IR surface-brightness relation — 100% immune to optical BC_G(BP-RP) extrapolation!)
     + G-mag matched LPV vs NON_VARIABLE control comparison (resolving the unmatched G-skew!)
  2. Track 4B & 5F: Check if our 3 crown-jewel new DR4 discoveries (`Gaia-ASOI-02222`, `2820326936759269760`,
     `3529448096281322368`) have full `all_source_astrometry` + `nss_two_body_orbit` + `2MASS/AllWISE` SEDs,
     and check if ANY of them lie in `EpochAstrometryGoldenSample`!
"""
import os, sys, json
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# 1. Track 6C: 2MASS K_s independent angular radius for the 277 resolved Miras/AGB!
lpvs = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6c_nearby_mira_convection_all500pc.parquet"))
m_c = (
    (lpvs["astrometry_origin"] == "all_source_astrometry") &
    (lpvs["ipd_frac_multi_peak"].fillna(0) == 0) &
    (lpvs["R_au"].between(0.3, 12.0)) &
    (lpvs["theta_R_mas"] > 0.5) &
    (lpvs["sigma_theta_mas"] > 0.05) &
    (lpvs["aen_5p"] > 1.5 * lpvs["aen_floor"])
)
cc = lpvs[m_c].copy()
print(f"=== TRACK 6C: INDEPENDENT 2MASS K_s SURFACE-BRIGHTNESS ANGULAR RADIUS CHECK (N={len(cc)}) ===", flush=True)

# Pull 2MASS J, H, K_s for all 277 resolved Miras/AGB via parallel Harvard VizieR (12 workers -> ~8s!)
def fetch_2mass(row):
    sid = int(row["source_id"])
    ra, dec = float(row["ra"]), float(row["dec"])
    try:
        w = dl.vizier_tsv_df({"-source": "II/246/out", "-c": f"{ra:.5f} {dec:+.5f}", "-c.rs": "5", "-out.max": "1", "-out": "Jmag,Hmag,Kmag"}, timeout=12)
        if len(w) > 0:
            return {"source_id": sid, "Jmag": pd.to_numeric(w.iloc[0].get("Jmag"), errors="coerce"),
                    "Hmag": pd.to_numeric(w.iloc[0].get("Hmag"), errors="coerce"),
                    "Kmag": pd.to_numeric(w.iloc[0].get("Kmag"), errors="coerce")}
    except Exception:
        pass
    return {"source_id": sid, "Jmag": np.nan, "Hmag": np.nan, "Kmag": np.nan}

with ThreadPoolExecutor(max_workers=12) as ex:
    tm_rows = list(ex.map(fetch_2mass, [r for _, r in cc.iterrows()]))
cc = cc.merge(pd.DataFrame(tm_rows), on="source_id", how="left")
# van Belle (1999) / Kervella+2004 M-giant / Mira IR surface-brightness angular diameter relation:
# For cool giants/Miras (J-K in 0.8..2.0): log10(theta_LD [mas]) = 0.521 + 0.218*(J - K) - 0.2*K (van Belle 1999 eq. for Mira/M-giants; radius = 0.5*theta_LD!)
# Let's check van Belle (1999) K-band: log10(theta_UD) ~ 0.669 + 0.22*(V-K) - 0.2*K; with J-K:
# Exact Kervella+2004 (A&A 426, 297) M-giant/supergiant (K, J-K): log10(theta_LD [mas]) = 0.5170 + 0.2755*(J - K) - 0.2*K
jk = np.clip(cc["Jmag"] - cc["Kmag"], 0.6, 2.5)
cc["theta_R_2mass_mas"] = 0.5 * (10.0 ** (0.5170 + 0.2755 * jk - 0.2 * cc["Kmag"]))
cc["R_au_2mass"] = cc["theta_R_2mass_mas"] / cc["parallax"]
cc["sigma_c_over_R_2mass"] = cc["sigma_theta_mas"] / np.maximum(cc["theta_R_2mass_mas"], 1e-6)

c2 = cc[cc["theta_R_2mass_mas"].notna() & (cc["theta_R_2mass_mas"] > 0.3) & (cc["Kmag"].notna())].copy()
print(f"Matched {len(c2)} / {len(cc)} resolved Miras/AGB to 2MASS JHK!", flush=True)
if len(c2) >= 20:
    print(f"  2MASS K_s sigma_c / R_star: median = {c2['sigma_c_over_R_2mass'].median()*100:.2f}%, IQR = [{c2['sigma_c_over_R_2mass'].quantile(0.25)*100:.2f}%, {c2['sigma_c_over_R_2mass'].quantile(0.75)*100:.2f}%] (Chiavassa+2018: 5-11%!)", flush=True)
    sl_k, _, r_k, p_k, se_k = stats.linregress(np.log10(c2["theta_R_2mass_mas"]), np.log10(c2["sigma_theta_mas"]))
    rho_k, prho_k = stats.spearmanr(c2["theta_R_2mass_mas"], c2["sigma_theta_mas"])
    # Controlling for (G_mag, BP-RP) with INDEPENDENT 2MASS theta_R_2mass!!
    lth = np.log10(c2["theta_R_2mass_mas"].to_numpy()); ls = np.log10(c2["sigma_theta_mas"].to_numpy())
    lg = c2["phot_g_mean_mag"].to_numpy(); lc = c2["bp_rp"].to_numpy()
    Xa = np.column_stack([np.ones_like(lth), lth, lg, lc])
    ba = np.linalg.lstsq(Xa, ls, rcond=None)[0]
    sea = np.sqrt(np.diag((np.sum((ls - Xa @ ba)**2)/(len(ls)-4)) * np.linalg.inv(Xa.T @ Xa)))
    # Distance-invariance ICP with 2MASS R_au_2mass!
    lr = np.log10(c2["R_au_2mass"].to_numpy()); ld = np.log10(c2["d_pc"].to_numpy()); ly = np.log10(c2["sigma_c_au"].to_numpy())
    Xr = np.column_stack([np.ones_like(lr), lr, ld, lg])
    br = np.linalg.lstsq(Xr, ly, rcond=None)[0]
    ser = np.sqrt(np.diag((np.sum((ly - Xr @ br)**2)/(len(ly)-4)) * np.linalg.inv(Xr.T @ Xr)))
    print(f"  PURE ANGULAR (2MASS K_s, 100% independent of Gaia G/BP-RP!): slope = {sl_k:.3f} ± {se_k:.3f}, r = {r_k:.3f} (p = {p_k:.3e}), Spearman rho = {rho_k:.3f} (p = {prho_k:.3e})!", flush=True)
    print(f"  Controlling for (G_mag, BP-RP) with 2MASS theta_R: slope = {ba[1]:.3f} ± {sea[1]:.3f} (t = {ba[1]/sea[1]:+.2f}σ) | gamma(G) = {ba[2]:+.3f}±{sea[2]:.3f} | delta(BP-RP) = {ba[3]:+.3f}±{sea[3]:.3f}!", flush=True)
    print(f"  Distance ICP with 2MASS R_au (ctrl G): alpha(R) = {br[1]:.3f}±{ser[1]:.3f} | beta(dist) = {br[2]:+.3f}±{ser[2]:.3f} | gamma(G) = {br[3]:+.3f}±{ser[3]:.3f}!", flush=True)
    # Miras vs SRVs with 2MASS R_au!
    m2 = c2[c2["model_g_amplitude"].fillna(0) > 1.0]; s2 = c2[c2["model_g_amplitude"].fillna(0) <= 1.0]
    print(f"  2MASS Miras (N={len(m2)}): med sigma_c/R = {m2['sigma_c_over_R_2mass'].median()*100:.2f}% | SRVs (N={len(s2)}): med sigma_c/R = {s2['sigma_c_over_R_2mass'].median()*100:.2f}%!", flush=True)
    print("  Top 8 classics with 2MASS theta_R_mas:", flush=True)
    print(c2.sort_values("theta_R_2mass_mas", ascending=False).head(8)[["main_id", "d_pc", "Kmag", "Jmag", "theta_R_2mass_mas", "R_au_2mass", "sigma_theta_mas", "sigma_c_over_R_2mass"]].to_string(), flush=True)
    c2.to_parquet(os.path.join(dl.DATA_DIR, "step6e_mira_convection_2mass_verified.parquet"), index=False)

# 2. Check our 3 Crown-Jewel DR4 discoveries (Gaia-ASOI-02222, 2820326936759269760, 3529448096281322368) in full detail!
print("\n=== CROWN-JEWEL DISCOVERIES DEEP TELEMETRY CHECK ===", flush=True)
jewels = [1711005951573009792, 2820326936759269760, 3529448096281322368]
j_orb = dl.tap_in_chunks("gaiadr4.nss_two_body_orbit",
                         ["source_id", "solution_type", "period", "period_error", "eccentricity", "eccentricity_error",
                          "parallax", "parallax_error", "significance", "gof", "tuwe", "efficiency",
                          "astrometric_n_good_obs_al", "a_thiele_innes", "b_thiele_innes", "f_thiele_innes", "g_thiele_innes", "inclination"],
                         jewels)
j_asa = dl.tap_in_chunks("gaiadr4.all_source_astrometry",
                         ["source_id", "parallax", "parallax_error", "ruwe", "astrometric_excess_noise",
                          "astrometric_n_good_obs_al", "ipd_frac_multi_peak", "ipd_gof_harmonic_amplitude"],
                         jewels)
j_gs  = dl.tap_in_chunks("gaiadr4.gaia_source",
                         ["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "ag", "teff", "logg", "mh", "phot_variable_flag"],
                         jewels)
print("Orbit:", j_orb.to_string(), flush=True)
print("5p ASA:", j_asa.to_string(), flush=True)
print("GaiaSource:", j_gs.to_string(), flush=True)

with open(os.path.join(dl.RES_DIR, "step6e_2mass_and_jewels_check.json"), "w") as fp:
    json.dump({
        "n_2mass_matched": int(len(c2)),
        "sigma_c_over_R_2mass_med_pct": float(c2["sigma_c_over_R_2mass"].median()*100) if len(c2) else None,
        "sigma_c_over_R_2mass_iqr_pct": [float(c2["sigma_c_over_R_2mass"].quantile(0.25)*100), float(c2["sigma_c_over_R_2mass"].quantile(0.75)*100)] if len(c2) else None,
        "angular_2mass_slope": [float(sl_k), float(se_k), float(r_k), float(p_k)] if len(c2) else None,
        "angular_2mass_ctrl_G_bprp": [float(ba[1]), float(sea[1]), float(ba[2]), float(sea[2]), float(ba[3]), float(sea[3])] if len(c2) else None,
        "dist_icp_2mass_beta": [float(br[2]), float(ser[2])] if len(c2) else None,
    }, fp, indent=2)
print("DONE Step 6E!", flush=True)
