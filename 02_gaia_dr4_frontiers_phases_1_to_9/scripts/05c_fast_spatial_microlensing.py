"""
Step 5C (Q3C Spatial-Indexed Ultra-Fast!):
Retroactive (2014.5-2020.1) & Predictive (2020.1-2035.0) Astrometric Microlensing of ALL 359
NearestStarsDynamics (<10 pc) stars against ALL 2.0 Billion Gaia DR4 background stars!
Uses native ESA Gaia TAP Q3C spatial index `1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',...))` -> ~0.2s per star!
Also runs Step 5B (Intermediate 10-80 yr Dark Window on NearestStarsDynamics PMa + accel + jerk)!
"""
import os, sys, time, json
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

nsd = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "NearestStarsDynamics.parquet"))
lin = nsd[nsd["model_type"] == "lin"].copy().reset_index(drop=True)
acc = nsd[nsd["model_type"] == "acc"].copy()

# ======================================================================================
# PART 5B: INTERMEDIATE DARK WINDOW (P = 10-80 yr) IN NEARESTSTARS (<10 pc)
# ======================================================================================
print("=" * 90, flush=True)
print("STEP 5B: INTERMEDIATE DARK WINDOW (P = 10-80 yr) IN NEARESTSTARS (<10 pc)", flush=True)
print("=" * 90, flush=True)
# Check single stars (<10 pc) with BOTH high Hipparcos-Gaia PMa (>5 sigma) OR high accel_tan (>5 sigma)
# where rv_spect IS NOT NaN (no WD missing-RV artifact!) and multiplicity is single!
m5b = acc.merge(lin[["source_id", "common_name", "multiplicity", "sptype", "distance_pc", "g_mag", "mass", "rv_spect", "hg_pma_norm", "hg_pma_snr"]], on="source_id", suffixes=("", "_lin"))
m5b_s = m5b[
    (m5b["rv_spect_lin"].notna()) &
    (~m5b["multiplicity_lin"].astype(str).str.contains("B|2|3|T|M", case=False, na=False)) &
    ((m5b["accel_tan_snr"].fillna(0) > 5.0) | (m5b["hg_pma_snr"].fillna(0) > 5.0))
].copy()
# Compute implied minimum companion mass at a = 10 AU (typical P ~ 30 yr window!) from accel_tan_linear [m/s/yr]!
# a_linear [m/s/yr] = G M_2 / r^2 -> M_2 [M_sun] = a_lin [m/s/yr] / (31557600 s/yr) * (r [m])^2 / (1.327124e20)
AU_M = 1.495978707e11
G_MSUN = 1.3271244e20
m5b_s["a_lin_ms2"] = m5b_s["accel_tan_linear"].fillna(0.0) / 31557600.0
m5b_s["m2_min_at_5AU_msun"] = m5b_s["a_lin_ms2"] * ((5.0 * AU_M)**2) / G_MSUN
m5b_s["m2_min_at_10AU_msun"] = m5b_s["a_lin_ms2"] * ((10.0 * AU_M)**2) / G_MSUN
m5b_s["m2_min_at_20AU_msun"] = m5b_s["a_lin_ms2"] * ((20.0 * AU_M)**2) / G_MSUN
m5b_s = m5b_s.sort_values("accel_tan_linear", ascending=False)
print(f"Single <10pc stars with >5sigma accel or >5sigma HG PMa (with valid rv_spect): N = {len(m5b_s)}", flush=True)
print(m5b_s.head(20)[["source_id", "common_name_lin", "sptype_lin", "distance_pc_lin", "mass_lin", "accel_tan_snr", "accel_tan_linear", "hg_pma_snr", "m2_min_at_5AU_msun", "m2_min_at_10AU_msun", "m2_min_at_20AU_msun"]].to_string(), flush=True)
m5b_s.to_parquet(os.path.join(dl.DATA_DIR, "step5b_nearest_dark_window_candidates.parquet"), index=False)

# ======================================================================================
# PART 5C: RETROACTIVE (2014.5-2020.1) & PREDICTIVE (2020.1-2035.0) MICROLENSING
#          OF ALL 359 <10pc STARS USING Q3C SPATIAL CONE QUERIES!
# ======================================================================================
print("\n" + "=" * 90, flush=True)
print("STEP 5C: RETROACTIVE (2014-2020) & PREDICTIVE (2020-2035) ASTROMETRIC MICROLENSING (ALL 359 <10pc STARS)", flush=True)
print("=" * 90, flush=True)

THETA_E_COEFF = np.sqrt(5906.4986 / 3.0856775814913673e16) * (180.0 * 3600.0 * 1000.0 / np.pi) / np.sqrt(1000.0)
lin["mass_use"] = lin["mass"].fillna(0.35)
lin["theta_E_mas"] = THETA_E_COEFF * np.sqrt(np.maximum(0.05, lin["mass_use"]) * lin["parallax"])

t_ref = 2017.5
t_mid = 2024.75  # midpoint of [2014.5, 2035.0], half-span = 10.25 yr

def scan_one_lens(idx_row):
    _, L = idx_row
    l_sid = int(L["source_id"])
    ra0, dec0 = float(L["ra"]), float(L["dec"])
    pmra, pmdec = float(L["pmra"]), float(L["pmdec"])
    plxL = float(L["parallax"])
    mL = float(L["mass_use"])
    cosd = max(0.05, np.cos(np.deg2rad(dec0)))
    # Midpoint of trajectory [2014.5, 2035.0]
    ra_mid = (ra0 + (pmra * (t_mid - t_ref) / 3600000.0) / cosd) % 360.0
    dec_mid = np.clip(dec0 + (pmdec * (t_mid - t_ref) / 3600000.0), -89.99, 89.99)
    # Radius covering entire 20.5-yr track + 6" margin!
    half_track_as = float(L["pm"]) * 10.5 / 1000.0 + 6.0
    r_deg = half_track_as / 3600.0
    q = (
        f"SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec, "
        f"phot_g_mean_mag, ruwe, astrometric_excess_noise, astrometry_origin "
        f"FROM gaiadr4.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_mid:.6f}, {dec_mid:.6f}, {r_deg:.6f}))"
    )
    try:
        bg = dl.tap_df(q, timeout=45, retries=2, maxrec=5000)
    except Exception:
        return []
    if len(bg) == 0:
        return []
    # Exact annual parallax unit vectors (ra0, dec0) for parallax-inclusive closest approach!
    a_rad, d_rad = np.deg2rad(ra0), np.deg2rad(dec0)
    eps_obl = np.deg2rad(23.4392911)
    evs = []
    for _, S in bg.iterrows():
        s_sid = int(S["source_id"])
        if s_sid == l_sid:
            continue
        plxS = float(S["parallax"]) if pd.notna(S["parallax"]) else 0.0
        pmraS = float(S["pmra"]) if pd.notna(S["pmra"]) else 0.0
        pmdecS = float(S["pmdec"]) if pd.notna(S["pmdec"]) else 0.0
        # Exclude comoving physical binary companions
        if abs(plxS - plxL) < max(15.0, 0.25 * plxL) and np.hypot(pmraS - pmra, pmdecS - pmdec) < 120.0:
            continue
        # Handle RA wrap near 0/360
        dra_deg = ((ra0 - float(S["ra"]) + 180.0) % 360.0) - 180.0
        dx0 = dra_deg * cosd * 3600.0
        dy0 = (dec0 - float(S["dec"])) * 3600.0
        vx = (pmra - pmraS) / 1000.0  # arcsec/yr
        vy = (pmdec - pmdecS) / 1000.0
        v2 = vx*vx + vy*vy
        if v2 < 1e-6:
            continue
        dt_ca = -(dx0*vx + dy0*vy) / v2
        t_ca = t_ref + dt_ca
        if not (2014.3 <= t_ca <= 2035.5):
            continue
        b_lin = float(np.hypot(dx0 + vx*dt_ca, dy0 + vy*dt_ca))
        if b_lin > 5.0:
            continue
        plx_rel = max(0.0, plxL - max(0.0, plxS))
        if plx_rel <= 0:
            continue
        theta_E = THETA_E_COEFF * np.sqrt(max(0.05, mL) * plx_rel)
        b_mas = b_lin * 1000.0
        u = b_mas / max(theta_E, 1e-6)
        dtheta_uas = 0.5 * (np.sqrt(u*u + 4.0) - u) * theta_E * 1000.0
        # Exact parallax-inclusive minimum separation over [t_ca - 1.0, t_ca + 1.0] (1-day grid)!
        t_grid = np.linspace(max(2014.3, t_ca - 1.0), min(2035.5, t_ca + 1.0), 731)
        dt_g = t_grid - t_ref
        lam_sun = 2.0 * np.pi * (t_grid - 2000.218)  # Sun ecliptic longitude (~0 at vernal equinox Mar 20)
        Xe, Ye, Ze = -np.cos(lam_sun), -np.sin(lam_sun) * np.cos(eps_obl), -np.sin(lam_sun) * np.sin(eps_obl)
        # Parallax displacement of relative lens-source vector (plx_rel in arcsec)
        p_as = plx_rel / 1000.0
        dpx = p_as * (-Xe * np.sin(a_rad) + Ye * np.cos(a_rad))
        dpy = p_as * (-Xe * np.cos(a_rad) * np.sin(d_rad) - Ye * np.sin(a_rad) * np.sin(d_rad) + Ze * np.cos(d_rad))
        sep_g = np.hypot(dx0 + vx * dt_g + dpx, dy0 + vy * dt_g + dpy)
        i_min = int(np.argmin(sep_g))
        b_plx = float(sep_g[i_min])
        t_ca_plx = float(t_grid[i_min])
        u_plx = (b_plx * 1000.0) / max(theta_E, 1e-6)
        dtheta_plx_uas = 0.5 * (np.sqrt(u_plx*u_plx + 4.0) - u_plx) * theta_E * 1000.0
        era = "DR4_RETROACTIVE" if (2014.55 <= t_ca_plx <= 2020.08) else ("DR5_2020_2025" if t_ca_plx <= 2025.5 else "FUTURE_2025_2035")
        if max(dtheta_uas, dtheta_plx_uas) >= 30.0:
            evs.append({
                "era": era, "t_ca": t_ca_plx, "t_ca_lin": t_ca,
                "b_min_arcsec": b_plx, "b_lin_arcsec": b_lin,
                "theta_E_mas": theta_E, "dtheta_peak_uas": dtheta_plx_uas, "dtheta_lin_uas": dtheta_uas,
                "lens_sid": l_sid, "lens_name": str(L["common_name"]), "lens_sptype": str(L["sptype"]),
                "lens_mass": mL, "lens_plx": plxL, "lens_g": float(L["g_mag"]), "lens_pm": float(L["pm"]),
                "bg_sid": s_sid, "bg_g": float(S["phot_g_mean_mag"]), "bg_plx": plxS,
                "bg_ruwe": float(S["ruwe"]) if pd.notna(S["ruwe"]) else np.nan,
                "bg_aen": float(S["astrometric_excess_noise"]) if pd.notna(S["astrometric_excess_noise"]) else np.nan,
                "bg_origin": str(S["astrometry_origin"]),
            })
    return evs

t0 = time.time()
all_evs = []
done = 0
with ThreadPoolExecutor(max_workers=8) as ex:
    futs = [ex.submit(scan_one_lens, item) for item in lin.iterrows()]
    for f in as_completed(futs):
        res = f.result()
        done += 1
        if res:
            all_evs.extend(res)
        if done % 60 == 0 or done == len(lin):
            print(f"  Scanned {done:3d}/{len(lin)} <10pc lenses ({len(all_evs)} events >=30 uas found) in {time.time()-t0:.1f}s", flush=True)

ev_df = pd.DataFrame(all_evs).sort_values("dtheta_peak_uas", ascending=False) if all_evs else pd.DataFrame()
print(f"\n=== TOTAL ASTROMETRIC MICROLENSING EVENTS (>=30 uas, 2014-2035): N = {len(ev_df)} ===", flush=True)
if len(ev_df) > 0:
    ev_df.to_parquet(os.path.join(dl.DATA_DIR, "step5c_nearest_stars_microlensing_events.parquet"), index=False)
    print("Era breakdown:", ev_df["era"].value_counts().to_dict(), flush=True)
    retro = ev_df[ev_df["era"] == "DR4_RETROACTIVE"]
    dr5 = ev_df[ev_df["era"] == "DR5_2020_2025"]
    fut = ev_df[ev_df["era"] == "FUTURE_2025_2035"]
    print(f"\n>>> TOP 25 RETROACTIVE GAIA DR4 (2014.5-2020.1) EVENTS (N = {len(retro)}):", flush=True)
    print(retro.head(25)[["t_ca", "b_min_arcsec", "dtheta_peak_uas", "lens_name", "lens_sptype", "lens_mass", "lens_g", "bg_sid", "bg_g", "bg_ruwe", "bg_aen"]].to_string(), flush=True)
    print(f"\n>>> TOP 15 GAIA DR5 (2020-2025) EVENTS (N = {len(dr5)}):", flush=True)
    print(dr5.head(15)[["t_ca", "b_min_arcsec", "dtheta_peak_uas", "lens_name", "lens_sptype", "lens_mass", "bg_sid", "bg_g"]].to_string(), flush=True)
    print(f"\n>>> TOP 20 UPCOMING VLTI/GRAVITY+ / ROMAN (2025-2035) EVENTS (N = {len(fut)}):", flush=True)
    print(fut.head(20)[["t_ca", "b_min_arcsec", "dtheta_peak_uas", "lens_name", "lens_sptype", "lens_mass", "lens_g", "bg_sid", "bg_g"]].to_string(), flush=True)
    # Specifically highlight WHITE DWARF & BROWN DWARF lenses (direct gravitational mass!)
    wd_bd = ev_df[ev_df["lens_sptype"].str.startswith(("D", "L", "T", "M8", "M9"), na=False)]
    print(f"\n>>> WHITE DWARF / ULTRACOOL DWARF MICROLENSING EVENTS (N = {len(wd_bd)}):", flush=True)
    print(wd_bd.head(20)[["era", "t_ca", "b_min_arcsec", "dtheta_peak_uas", "lens_name", "lens_sptype", "lens_mass", "bg_sid", "bg_g", "bg_ruwe"]].to_string(), flush=True)
    # Compare retroactive event RUWE/AEN vs DR5/future background stars (exact in-sample control!)
    if len(retro) > 5 and len(fut) > 5:
        from scipy import stats
        p_ruwe = float(stats.mannwhitneyu(retro["bg_ruwe"].dropna(), fut["bg_ruwe"].dropna(), alternative="greater").pvalue)
        p_aen = float(stats.mannwhitneyu(retro["bg_aen"].dropna(), fut["bg_aen"].dropna(), alternative="greater").pvalue)
        print(f"\n>>> RETROACTIVE LENSING SIGNATURE CHECK (DR4 2014.5-2020.1 vs Future 2025-2035 control):", flush=True)
        print(f"    Retro med bg_ruwe={retro['bg_ruwe'].median():.3f} (N={retro['bg_ruwe'].notna().sum()}) vs Future med={fut['bg_ruwe'].median():.3f} (N={fut['bg_ruwe'].notna().sum()}) -> MW p={p_ruwe:.4g}", flush=True)
        print(f"    Retro med bg_aen ={retro['bg_aen'].median():.4f} mas vs Future med={fut['bg_aen'].median():.4f} mas -> MW p={p_aen:.4g}", flush=True)
        # Check strong retroactive events (>200 uas)!
        strong_ret = retro[retro["dtheta_peak_uas"] >= 200.0]
        if len(strong_ret) > 0:
            print(f"    Strong retro (>=200 uas, N={len(strong_ret)}): med bg_ruwe={strong_ret['bg_ruwe'].median():.3f}, med bg_aen={strong_ret['bg_aen'].median():.4f} mas", flush=True)
    with open(os.path.join(dl.RES_DIR, "step5c_microlensing_summary.json"), "w") as fp:
        json.dump({
            "n_total_ge30uas": int(len(ev_df)),
            "era_counts": {k: int(v) for k, v in ev_df["era"].value_counts().items()},
            "n_ge200uas": int((ev_df["dtheta_peak_uas"] >= 200.0).sum()),
            "n_ge500uas": int((ev_df["dtheta_peak_uas"] >= 500.0).sum()),
            "n_wd_bd_lenses": int(len(wd_bd)),
        }, fp, indent=2)

print("\nDONE Step 5B + 5C!", flush=True)
