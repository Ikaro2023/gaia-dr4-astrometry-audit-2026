"""
Step 6B + 6C (Fast Zero-Bottleneck Definitive Edition — ~30s!):
  6B: Exact SH0ES 75 Milky Way Cepheids (official Riess+2021 ApJL 908 L6 `bigtable_redux3.tex`!)
      - Resolves all 75 Cepheid names via SIMBAD TAP -> matches directly to Gaia DR4 (`gaia_source`,
        `all_source_astrometry`, `nss_vim_fl`, `nss_two_body_orbit`, `nss_multiple_orbits`)
      - Reproduces exact Riess+2021 EDR3 benchmark FIRST (calibration check!)
      - Computes exact ABL M_W0 & ΔH0/H0 for:
          (1) Gaia EDR3 (Riess+2021 benchmark)
          (2) Gaia DR4 5p (`all_source_astrometry`)
          (3) Gaia DR4 Final (`gaia_source`, incl. VIM/NSS replacements)
          (4) Gaia DR4 Final + `tentative_parallax_bias` zero-point correction!
          (5) Clean single SH0ES vs Binary/NSS/RUWE>1.25-flagged SH0ES (ICP bias test!)
          (6) Also checks the 2 VIM Cepheids in DR4 with nonzero VIM time-derivative (`derivative_vim_d_ra/dec`)!
  6C: Nearby (<500 pc) Mira & Red Supergiant Giant Convection-Cell Scaling Law (Chiavassa+2018)
      - Fast 2-step ARI query (NO slow full-sky join!)
      - Exact matched non-variable (G, BP-RP) instrumental AEN floor subtraction
      - Pure angular scaling log(sigma_theta) vs log(theta_R) (100% immune to d-tautology!)
      - Joint Distance-Invariance ICP (beta_dist ~ 0!) & Pressure Scale Height H_p scaling
      - Also resolves SIMBAD identities of the top 14 brightest stars in `step6a_bright49_2d_anisotropy.parquet`!
"""
import os, sys, re, json
import numpy as np
import pandas as pd
from scipy import stats, optimize
from scipy.interpolate import interp1d

sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# ======================================================================================
# PART 6B: OFFICIAL SH0ES 75 MILKY WAY CEPHEIDS (Riess+2021 bigtable_redux3.tex) -> GAIA DR4!
# ======================================================================================
print("=" * 95, flush=True)
print("PART 6B: OFFICIAL SH0ES 75 MILKY WAY CEPHEID H0 ANCHOR IN GAIA DR4 (Riess+2021 Table 1)", flush=True)
print("=" * 95, flush=True)

tex_path = os.path.join(dl.DATA_DIR, "riess2021_src", "bigtable_redux3.tex")
rows_r21 = []
with open(tex_path, "r", encoding="utf-8") as fp:
    for ln in fp:
        if "&" not in ln or ln.strip().startswith(("\\", "%")):
            continue
        parts = [p.strip() for p in ln.split("\\\\")[0].split("&")]
        if len(parts) < 15:
            continue
        raw_name = parts[0]
        unreliable_edr3 = "*" in raw_name and "**" not in raw_name
        outlier_r21 = "**" in raw_name
        clean_name = re.sub(r"\$[^$]*\$", "", raw_name).strip()
        # Convert SH0ES format like "AA-GEM" -> "AA Gem", "V-339-CEN" -> "V339 Cen", "V0386-CYG" -> "V386 Cyg"
        toks = clean_name.split("-")
        if len(toks) == 3 and toks[0] == "V":
            sim_q = f"V{int(toks[1])} {toks[2].title()}"
        elif len(toks) == 2 and toks[0].startswith("V") and toks[0][1:].isdigit():
            sim_q = f"V{int(toks[0][1:])} {toks[1].title()}"
        else:
            sim_q = f"{toks[0]} {toks[-1].title()}"
        def pf(s):
            s = s.strip()
            if s in ("\\nd", "", "---"): return np.nan
            return float(s)
        rows_r21.append({
            "shoes_name": clean_name, "sim_name": sim_q,
            "flag_unrel_edr3": unreliable_edr3, "flag_outlier_r21": outlier_r21,
            "logP": pf(parts[1]), "F555W": pf(parts[2]), "F814W": pf(parts[4]), "F160W": pf(parts[6]),
            "mW_H": pf(parts[8]), "e_mW_H": pf(parts[9]), "FeH": pf(parts[10]),
            "plx_R16": pf(parts[11]), "e_plx_R16": pf(parts[12]),
            "plx_EDR3": pf(parts[13]), "e_plx_EDR3": pf(parts[14]),
        })

sh = pd.DataFrame(rows_r21)
print(f"Parsed {len(sh)} SH0ES Milky Way Cepheids from official Riess+2021 bigtable_redux3.tex!", flush=True)

# Resolve all 75 Cepheid names to ICRS (ra, dec) via SIMBAD TAP (single batched query via ident table!)
name_list = ",".join(f"'{n}'" for n in sh["sim_name"].tolist())
# Also include "V* <name>" variants
name_list_v = ",".join(f"'V* {n}'" for n in sh["sim_name"].tolist())
q_sim = f"""
SELECT i.id AS qid, b.main_id, b.ra, b.dec
FROM ident AS i JOIN basic AS b ON i.oidref = b.oid
WHERE i.id IN ({name_list}, {name_list_v})
"""
sim_res = dl.simbad_tap_df(q_sim, timeout=45)
sim_res["key"] = sim_res["qid"].str.replace("V* ", "", regex=False).str.strip().str.upper()
sim_map = sim_res.drop_duplicates("key").set_index("key")[["main_id", "ra", "dec"]].to_dict(orient="index")

# Match every SH0ES Cepheid against our already-fetched `step6b_dr4_bright_cepheids.parquet` AND fallback ARI cone!
dr4_c = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6b_dr4_bright_cepheids.parquet"))
c_ra, c_dec = dr4_c["ra"].to_numpy(), dr4_c["dec"].to_numpy()
matched_rows = []
missed = []
for _, r in sh.iterrows():
    sm = sim_map.get(r["sim_name"].upper())
    if sm is None:
        # Try single SIMBAD lookup
        try:
            s1 = dl.simbad_tap_df(f"SELECT TOP 1 b.main_id, b.ra, b.dec FROM ident AS i JOIN basic AS b ON i.oidref=b.oid WHERE i.id='V* {r['sim_name']}' OR i.id='{r['sim_name']}'", timeout=15)
            if len(s1) > 0:
                sm = s1.iloc[0].to_dict()
        except Exception:
            pass
    if sm is None or not (pd.notna(sm.get("ra")) and pd.notna(sm.get("dec"))):
        missed.append(r["sim_name"])
        continue
    ra0, dec0 = float(sm["ra"]), float(sm["dec"])
    sep = np.hypot((c_ra - ra0)*np.cos(np.deg2rad(dec0)), c_dec - dec0) * 3600.0
    i0 = int(np.argmin(sep))
    if sep[i0] < 15.0:
        cr = dr4_c.iloc[i0]
        row = dict(r)
        row["simbad_id"] = sm["main_id"]; row["ra"] = ra0; row["dec"] = dec0
        for k in ["source_id", "plx_dr4", "plx_dr4_e", "plx_5p", "plx_5p_e", "plx_vim", "plx_vim_e",
                  "ruwe", "ruwe_5p", "astrometry_origin", "orb_period", "orb_sig", "acc_sig",
                  "phot_g_mean_mag", "bp_rp", "tentative_parallax_bias"]:
            row[k] = cr[k]
        matched_rows.append(row)
    else:
        # Fallback direct cone on ARI gaiadr4.gaia_source (catches bright Cepheids omitted from vari_cepheid!)
        try:
            fb = dl.tap_df(
                f"SELECT TOP 3 g.source_id, g.ra, g.dec, g.parallax AS plx_dr4, g.parallax_error AS plx_dr4_e, "
                f"g.phot_g_mean_mag, g.bp_rp, g.ruwe, g.astrometry_origin, g.tentative_parallax_bias, "
                f"a.parallax AS plx_5p, a.parallax_error AS plx_5p_e, a.ruwe AS ruwe_5p "
                f"FROM gaiadr4.gaia_source AS g JOIN gaiadr4.all_source_astrometry AS a ON g.source_id=a.source_id "
                f"WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec), CIRCLE('ICRS',{ra0:.6f},{dec0:.6f},0.005)) ORDER BY g.phot_g_mean_mag ASC",
                timeout=25
            )
            if len(fb) > 0:
                cr = fb.iloc[0]
                row = dict(r)
                row["simbad_id"] = sm["main_id"]; row["ra"] = ra0; row["dec"] = dec0
                for k in ["source_id", "plx_dr4", "plx_dr4_e", "plx_5p", "plx_5p_e", "ruwe", "ruwe_5p",
                          "astrometry_origin", "phot_g_mean_mag", "bp_rp", "tentative_parallax_bias"]:
                    row[k] = cr[k]
                row["plx_vim"] = np.nan; row["orb_period"] = np.nan; row["orb_sig"] = np.nan
                row["acc_sig"] = 1.0 if cr["astrometry_origin"] == "nss_acceleration_astro" else np.nan
                matched_rows.append(row)
            else:
                missed.append(r["sim_name"])
        except Exception:
            missed.append(r["sim_name"])

df_sh = pd.DataFrame(matched_rows).drop_duplicates("source_id")
# Check nss_two_body_orbit, nss_multiple_orbits, nss_vim_fl directly for ALL matched SH0ES source_ids!
sh_sids = df_sh["source_id"].astype(int).tolist()
sh_orb = dl.tap_in_chunks("gaiadr4.nss_two_body_orbit", ["source_id", "solution_type", "period", "significance"], sh_sids)
sh_mo  = dl.tap_in_chunks("gaiadr4.nss_multiple_orbits", ["source_id", "solution_type", "period", "significance"], sh_sids)
sh_vim = dl.tap_in_chunks("gaiadr4.nss_vim_fl", ["source_id", "parallax", "parallax_error", "vim_d_ra", "vim_d_dec", "derivative_vim_d_ra", "derivative_vim_d_dec"], sh_sids)
df_sh["has_nss_orb"] = df_sh["source_id"].isin(set(sh_orb["source_id"]).union(set(sh_mo["source_id"])))
df_sh["has_nss_vim"] = df_sh["source_id"].isin(set(sh_vim["source_id"]))
print(f"Matched {len(df_sh)} / {len(sh)} SH0ES MW Cepheids directly to Gaia DR4! (Missed: {missed})", flush=True)
print("  SH0ES astrometry_origin:", df_sh["astrometry_origin"].value_counts(dropna=False).to_dict(), flush=True)
print(f"  SH0ES DR4 multiplicity: NSS_Orbit={df_sh['has_nss_orb'].sum()}, NSS_VIM={df_sh['has_nss_vim'].sum()}, AccOrigin={(df_sh['astrometry_origin']=='nss_acceleration_astro').sum()}, RUWE_5p>1.25={(df_sh['ruwe_5p']>1.25).sum()}", flush=True)
df_sh.to_parquet(os.path.join(dl.DATA_DIR, "step6b_shoes75_matched_dr4.parquet"), index=False)

# Exact Riess+2021 ABL fit: b_W = -3.26, Z_W = -0.17 (R16/R21 Table 1 footnote c) AND -0.217 (R22)!
# Compare:
#   1) Benchmark: Riess+2021 EDR3 (`plx_EDR3`, `e_plx_EDR3`, N=66 non-flagged) -> should reproduce M_W0 ~ -5.903 (or -5.930 with -14 uas ZP)!
#   2) Gaia DR4 5p (`plx_5p`, `plx_5p_e`) on SAME 66 & on ALL 75!
#   3) Gaia DR4 Final (`plx_dr4`, `plx_dr4_e`) — RAW vs ZP-CORRECTED (`plx_dr4 - tentative_parallax_bias`)!
#   4) Clean single SH0ES vs Binary/NSS/RUWE>1.25-flagged SH0ES (ICP bias test!)
b_W, Z_W = -3.26, -0.17
def fit_abl(sub_df, pc, pec, zp_col=None, extra_zp_mas=0.0):
    s = sub_df[sub_df[pc].notna() & sub_df[pec].notna() & (sub_df[pc] > 0.05)].copy()
    plx = s[pc].to_numpy(float) + extra_zp_mas
    if zp_col is not None:
        plx = plx - s[zp_col].fillna(0.0).to_numpy(float)
    plxe = s[pec].to_numpy(float)
    lp = s["logP"].to_numpy(float); mw = s["mW_H"].to_numpy(float)
    emw = s["e_mW_H"].to_numpy(float); feh = s["FeH"].fillna(0.0).to_numpy(float)
    def c2(M0):
        mu_m = mw - (M0 + b_W*(lp - 1.0) + Z_W*feh)
        pm = 10.0 ** (0.2 * (10.0 - mu_m))
        # Riess+2021 intrinsic PL dispersion = 0.07 mag!
        sig = np.hypot(plxe, 0.460517 * pm * np.hypot(emw, 0.07))
        return float(np.sum(((plx - pm) / sig)**2))
    res = optimize.minimize_scalar(c2, bounds=(-6.3, -5.5), method="bounded")
    m0 = float(res.x)
    d2 = (c2(m0+1e-4) - 2*c2(m0) + c2(m0-1e-4)) / 1e-8
    se = float(np.sqrt(2.0 / max(d2, 1e-12)))
    # Also compute implied H0 relative to R16 benchmark (M_W0 = -5.930 -> H0 = 73.24 km/s/Mpc):
    # Brighter (more negative) M_W0 -> larger distance -> LOWER H0: H0 = 73.24 * 10^(0.2*(M0 - (-5.930)))
    h0 = 73.24 * (10.0 ** (0.2 * (m0 - (-5.930))))
    h0_e = h0 * (np.log(10.0) / 5.0) * se
    return {"N": len(s), "M_W0": m0, "M_W0_e": se, "chi2": float(res.fun), "chi2_dof": float(res.fun / max(1, len(s)-1)), "H0_implied": float(h0), "H0_e": float(h0_e)}

r21_core = df_sh[(~df_sh["flag_unrel_edr3"]) & (~df_sh["flag_outlier_r21"])].copy()
is_bin_sh = (df_sh["astrometry_origin"] != "all_source_astrometry") | df_sh["has_nss_orb"] | df_sh["has_nss_vim"] | (df_sh["ruwe_5p"].fillna(1.0) > 1.25)

res_edr3_raw = fit_abl(r21_core, "plx_EDR3", "e_plx_EDR3")
res_edr3_zp  = fit_abl(r21_core, "plx_EDR3", "e_plx_EDR3", extra_zp_mas=+0.014)  # Riess+2021 -14 uas offset (subtract -0.014 = +0.014)
res_dr4_5p_c = fit_abl(r21_core, "plx_5p", "plx_5p_e")
res_dr4_fn_c = fit_abl(r21_core, "plx_dr4", "plx_dr4_e")
res_dr4_zp_c = fit_abl(r21_core, "plx_dr4", "plx_dr4_e", zp_col="tentative_parallax_bias")
res_dr4_all  = fit_abl(df_sh[~df_sh["flag_outlier_r21"]], "plx_dr4", "plx_dr4_e")
res_dr4_all_zp = fit_abl(df_sh[~df_sh["flag_outlier_r21"]], "plx_dr4", "plx_dr4_e", zp_col="tentative_parallax_bias")
res_clean    = fit_abl(df_sh[(~is_bin_sh) & (~df_sh["flag_outlier_r21"])], "plx_dr4", "plx_dr4_e", zp_col="tentative_parallax_bias")
res_binary   = fit_abl(df_sh[(is_bin_sh) & (~df_sh["flag_outlier_r21"])], "plx_dr4", "plx_dr4_e", zp_col="tentative_parallax_bias")
res_clean_raw  = fit_abl(df_sh[(~is_bin_sh) & (~df_sh["flag_outlier_r21"])], "plx_dr4", "plx_dr4_e")
res_binary_raw = fit_abl(df_sh[(is_bin_sh) & (~df_sh["flag_outlier_r21"])], "plx_dr4", "plx_dr4_e")

print("\n>>> EXACT SH0ES MILKY WAY CEPHEID ABL DISTANCE-LADDER CALIBRATION (GAIA EDR3 vs GAIA DR4):", flush=True)
for tag, r in [
    ("EDR3 raw (R21 core, L20b ZP only)", res_edr3_raw),
    ("EDR3 +14 uas (R21 published anchor)", res_edr3_zp),
    ("DR4 5p (all_source_astrometry, core)", res_dr4_5p_c),
    ("DR4 Final raw (incl VIM/NSS, core)", res_dr4_fn_c),
    ("DR4 Final - tent_bias ZP (core)", res_dr4_zp_c),
    ("DR4 Final raw (ALL non-outlier)", res_dr4_all),
    ("DR4 Final - tent_bias ZP (ALL)", res_dr4_all_zp),
    ("DR4 Clean Single (ZP-corr, ICP)", res_clean),
    ("DR4 Binary/NSS/RUWE>1.25 (ZP-corr)", res_binary),
]:
    print(f"  {tag:38s}: N={r['N']:2d} | M_W0 = {r['M_W0']:.4f} ± {r['M_W0_e']:.4f} | chi2/dof = {r['chi2_dof']:.2f} | H0 = {r['H0_implied']:.2f} ± {r['H0_e']:.2f}", flush=True)

dM_repl = res_dr4_fn_c["M_W0"] - res_dr4_5p_c["M_W0"]
dH0_repl_pct = (np.log(10.0)/5.0) * dM_repl * 100.0
dM_icp = res_binary["M_W0"] - res_clean["M_W0"]
e_icp = np.hypot(res_binary["M_W0_e"], res_clean["M_W0_e"])
dH0_icp_pct = (np.log(10.0)/5.0) * dM_icp * 100.0
print(f"\n  >>> DR4 VIM/NSS Replacement Shift (Final - 5p, core): ΔM_W = {dM_repl:+.4f} mag => ΔH0/H0 = {dH0_repl_pct:+.2f}%", flush=True)
print(f"  >>> DR4 Binary vs Clean ICP Shift (ZP-corr):          ΔM_W = {dM_icp:+.4f} ± {e_icp:.4f} mag ({dM_icp/e_icp:+.2f}σ) => ΔH0/H0 = {dH0_icp_pct:+.2f}%", flush=True)
# Check median parallax difference DR4 - EDR3 on the 66 core SH0ES Cepheids!
dplx_dr4_edr3 = (r21_core["plx_dr4"] - r21_core["plx_EDR3"]) * 1000.0
dplx_zp_edr3  = ((r21_core["plx_dr4"] - r21_core["tentative_parallax_bias"].fillna(0.0)) - (r21_core["plx_EDR3"] + 0.014)) * 1000.0
print(f"  >>> Direct Parallax Shift (DR4 raw - EDR3_L20b):      median = {dplx_dr4_edr3.median():+.1f} uas (mean = {dplx_dr4_edr3.mean():+.1f} uas)", flush=True)
print(f"  >>> Direct Parallax Shift (DR4_ZP  - EDR3_R21+14):    median = {dplx_zp_edr3.median():+.1f} uas (mean = {dplx_zp_edr3.mean():+.1f} uas)", flush=True)
print(f"  >>> Median DR4 `tentative_parallax_bias` on SH0ES:    {r21_core['tentative_parallax_bias'].median()*1000.0:+.1f} uas", flush=True)
# Print the specific SH0ES Cepheids that got NSS/VIM replaced in DR4!
sh_nss = df_sh[is_bin_sh][["shoes_name", "source_id", "astrometry_origin", "plx_EDR3", "plx_5p", "plx_dr4", "plx_dr4_e", "ruwe_5p", "has_nss_orb", "has_nss_vim"]]
print(f"\n  SH0ES Cepheids flagged as NSS/VIM/RUWE>1.25 in Gaia DR4 (N={len(sh_nss)}):", flush=True)
print(sh_nss.to_string(), flush=True)

# Inspect the 2 bright VIM Cepheids with nonzero derivative_vim_d_ra/dec!
v_ce = dr4_c[dr4_c["plx_vim"].notna()].copy()
v_der = v_ce[v_ce["derivative_vim_d_ra"].notna()]
if len(v_der) > 0:
    print(f"\n  Bright VIM Cepheids with detected VIM vector time-derivative (orbital motion of unresolved companion!, N={len(v_der)}):", flush=True)
    print(v_der[["source_id", "pf", "phot_g_mean_mag", "plx_5p", "plx_vim", "vim_d_ra", "vim_d_dec", "derivative_vim_d_ra", "derivative_vim_d_dec"]].to_string(), flush=True)

# ======================================================================================
# PART 6A-ADDON: IDENTIFY THE TOP 14 BRIGHTEST STARS WITH SIMBAD NAMES!
# ======================================================================================
br_path = os.path.join(dl.DATA_DIR, "step6a_bright49_2d_anisotropy.parquet")
if os.path.exists(br_path):
    df_br = pd.read_parquet(br_path)
    bsa = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "bright_source_astrometry.parquet")).set_index("source_id").to_dict(orient="index")
    bnames = []
    for sid in df_br["source_id"].astype(int):
        bm = bsa.get(sid, {})
        ra, dec = bm.get("ra", np.nan), bm.get("dec", np.nan)
        nm, sp = "?", "?"
        if pd.notna(ra) and pd.notna(dec):
            try:
                sd = dl.simbad_tap_df(f"SELECT TOP 1 main_id, sp_type FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{float(ra):.5f},{float(dec):.5f},0.02))=1 ORDER BY flux_v ASC", timeout=15)
                if len(sd) > 0: nm, sp = str(sd.iloc[0]["main_id"]), str(sd.iloc[0]["sp_type"])
            except Exception:
                try:
                    sd = dl.simbad_tap_df(f"SELECT TOP 1 main_id, sp_type FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{float(ra):.5f},{float(dec):.5f},0.02))=1", timeout=15)
                    if len(sd) > 0: nm, sp = str(sd.iloc[0]["main_id"]), str(sd.iloc[0]["sp_type"])
                except Exception:
                    pass
        bnames.append({"source_id": sid, "simbad_id": nm, "sp_type": sp})
    df_br = df_br.merge(pd.DataFrame(bnames), on="source_id", how="left")
    df_br.to_parquet(br_path, index=False)
    print("\n=== TOP 14 BRIGHTEST STARS (2D ANISOTROPY & PHOTOCENTRE RMS WITH SIMBAD IDENTITIES) ===", flush=True)
    print(df_br[["source_id", "simbad_id", "sp_type", "n_tr", "d_pc", "excess_rms_mas", "sigma_c_au", "aniso_pa_deg", "p_aniso"]].to_string(), flush=True)

# ======================================================================================
# PART 6C: NEARBY (<500 pc) MIRA & RSG GIANT CONVECTION-CELL SCALING LAW (FAST 2-STEP ARI!)
# ======================================================================================
print("\n" + "=" * 95, flush=True)
print("PART 6C: NEARBY (<500 pc) MIRA & RSG GIANT CONVECTION-CELL SCALING LAW (CHIAVASSA+2018)", flush=True)
print("=" * 95, flush=True)

q_lpv = """
SELECT v.source_id, v.model_g_amplitude, v.model_phot_frequency, v.score_lpv, v.chemical_type,
       g.ra, g.dec, g.parallax, g.parallax_error, g.phot_g_mean_mag, g.bp_rp, g.ag, g.ebpminrp,
       g.teff, g.logg, g.ruwe, g.astrometric_excess_noise, g.astrometry_origin
FROM gaiadr4.vari_long_period_variable AS v
JOIN gaiadr4.gaia_source AS g ON v.source_id = g.source_id
WHERE g.parallax > 2.0 AND g.parallax_over_error > 8 AND g.phot_g_mean_mag < 11.5 AND g.bp_rp > 2.0
"""
lpvs = dl.tap_df(q_lpv, timeout=90, maxrec=50000).drop_duplicates("source_id")
print(f"Fetched {len(lpvs)} nearby (<500 pc) bright Miras/AGB/RSGs from ARI TAP!", flush=True)
# Fetch all_source_astrometry in chunks for just these LPVs (2s!)
lpv_asa = dl.tap_in_chunks("gaiadr4.all_source_astrometry", ["source_id", "astrometric_excess_noise", "ruwe", "ipd_frac_multi_peak"], lpvs["source_id"].astype(int).tolist())
lpvs = lpvs.merge(lpv_asa.rename(columns={"astrometric_excess_noise": "aen_5p", "ruwe": "ruwe_5p"}).drop_duplicates("source_id"), on="source_id", how="left")

# Fast matched non-variable red control stars: query TOP 1500 directly on gaia_source (NO JOIN!), then chunk-fetch all_source_astrometry!
q_ctrl = """
SELECT TOP 1500 source_id, parallax, phot_g_mean_mag, bp_rp, teff, logg, astrometric_excess_noise AS aen_gs, ruwe AS ruwe_gs
FROM gaiadr4.gaia_source
WHERE parallax BETWEEN 2.0 AND 20.0
  AND parallax_over_error > 15
  AND phot_g_mean_mag BETWEEN 4.5 AND 11.5
  AND bp_rp BETWEEN 2.0 AND 4.5
  AND phot_variable_flag = 'NOT_AVAILABLE'
  AND astrometry_origin = 'all_source_astrometry'
"""
ctrls = dl.tap_df(q_ctrl, timeout=90, maxrec=5000).drop_duplicates("source_id")
ctrl_asa = dl.tap_in_chunks("gaiadr4.all_source_astrometry", ["source_id", "astrometric_excess_noise", "ruwe", "ipd_frac_multi_peak"], ctrls["source_id"].astype(int).tolist())
ctrls = ctrls.merge(ctrl_asa.rename(columns={"astrometric_excess_noise": "aen_5p", "ruwe": "ruwe_5p"}).drop_duplicates("source_id"), on="source_id", how="left")
ctrls = ctrls[ctrls["ipd_frac_multi_peak"].fillna(0) == 0].copy()
print(f"Fetched {len(ctrls)} unblended matched non-variable red control stars (<500 pc, G=4.5..11.5, BP-RP=2..4.5)!", flush=True)

conv_summary = {}
if len(lpvs) > 20 and len(ctrls) > 20:
    g_bins = np.linspace(4.5, 11.5, 15)
    ctrl_floor_g, ctrl_floor_aen = [], []
    for i in range(len(g_bins)-1):
        sub_c = ctrls[ctrls["phot_g_mean_mag"].between(g_bins[i], g_bins[i+1])]
        if len(sub_c) >= 5:
            ctrl_floor_g.append(0.5*(g_bins[i]+g_bins[i+1]))
            ctrl_floor_aen.append(float(sub_c["aen_5p"].median()))
    floor_fn = interp1d(ctrl_floor_g, ctrl_floor_aen, bounds_error=False, fill_value=(ctrl_floor_aen[0], ctrl_floor_aen[-1]))
    print(f"  Non-variable control AEN floor (G=5..11): min={min(ctrl_floor_aen):.4f}, med={np.median(ctrl_floor_aen):.4f}, max={max(ctrl_floor_aen):.4f} mas", flush=True)

    lpvs["d_pc"] = 1000.0 / lpvs["parallax"]
    lpvs["aen_floor"] = floor_fn(lpvs["phot_g_mean_mag"].to_numpy())
    lpvs["sigma_theta_mas"] = np.sqrt(np.maximum(0.0, lpvs["aen_5p"]**2 - lpvs["aen_floor"]**2))
    lpvs["sigma_c_au"] = lpvs["sigma_theta_mas"] / lpvs["parallax"]

    bprp = lpvs["bp_rp"].to_numpy()
    teff_est = np.where(lpvs["teff"].notna() & (lpvs["teff"] > 2200) & (lpvs["teff"] < 5000),
                        lpvs["teff"].fillna(3200.0), np.clip(4400.0 - 380.0*(bprp - 1.5), 2400.0, 4200.0))
    lpvs["teff_use"] = teff_est
    ag_u = lpvs["ag"].fillna(0.0).clip(0.0, 2.5)
    mg0 = lpvs["phot_g_mean_mag"] - ag_u + 5.0 * np.log10(lpvs["parallax"] / 100.0)
    bc_g = -0.20 - 0.65 * np.maximum(0.0, bprp - 1.5) - 0.14 * np.maximum(0.0, bprp - 2.5)**2
    L_lsun = 10.0 ** (-0.4 * (mg0 + bc_g - 4.74))
    R_rsun = np.sqrt(L_lsun) * ((5772.0 / teff_est) ** 2)
    lpvs["R_au"] = R_rsun * 0.00465047
    lpvs["theta_R_mas"] = lpvs["R_au"] * lpvs["parallax"]
    lpvs["sigma_c_over_R"] = lpvs["sigma_c_au"] / np.maximum(lpvs["R_au"], 1e-6)
    lpvs["Hp_proxy"] = (teff_est / 3200.0) * (lpvs["R_au"] ** 2)
    lpvs["period_d"] = np.where(lpvs["model_phot_frequency"] > 0, 1.0 / lpvs["model_phot_frequency"], np.nan)

    # Also test matched G & BP-RP control comparison!
    p_vs_ctrl = float(stats.mannwhitneyu(lpvs["aen_5p"].dropna(), ctrls["aen_5p"].dropna(), alternative="greater").pvalue)
    m_c = (
        (lpvs["astrometry_origin"] == "all_source_astrometry") &
        (lpvs["ipd_frac_multi_peak"].fillna(0) == 0) &
        (lpvs["R_au"].between(0.3, 12.0)) &
        (lpvs["theta_R_mas"] > 0.5) &
        (lpvs["sigma_theta_mas"] > 0.05) &
        (lpvs["aen_5p"] > 1.5 * lpvs["aen_floor"])
    )
    cc = lpvs[m_c].copy()
    lpvs.to_parquet(os.path.join(dl.DATA_DIR, "step6c_nearby_mira_convection_all500pc.parquet"), index=False)

    print(f"\n>>> NEARBY (<500 pc) LPV/MIRA vs MATCHED NON-VARIABLE RED CONTROLS:", flush=True)
    print(f"    LPV median AEN = {lpvs['aen_5p'].median():.4f} mas (N={len(lpvs)}) vs Non-Var Control median AEN = {ctrls['aen_5p'].median():.4f} mas (N={len(ctrls)}) -> MW p = {p_vs_ctrl:.3e}!", flush=True)
    print(f"    Resolved above-floor nearby Miras/AGB (theta_R > 0.5 mas, AEN > 1.5*floor, ipd=0): N = {len(cc)}", flush=True)
    if len(cc) >= 15:
        print(f"    >>> Chiavassa+2018 Photocentre Ratio sigma_c / R_star: median = {cc['sigma_c_over_R'].median()*100:.2f}%, IQR = [{cc['sigma_c_over_R'].quantile(0.25)*100:.2f}%, {cc['sigma_c_over_R'].quantile(0.75)*100:.2f}%] (3D RHD prediction: 5-11%!)", flush=True)
        # 1) PURE ANGULAR TEST (100% IMMUNE TO d-TAUTOLOGY!)
        sl_ang, _, r_ang, p_ang, se_ang = stats.linregress(np.log10(cc["theta_R_mas"]), np.log10(cc["sigma_theta_mas"]))
        rho_ang, prho_ang = stats.spearmanr(cc["theta_R_mas"], cc["sigma_theta_mas"])
        # Pure angular controlling for G_mag & BP-RP!
        lth = np.log10(cc["theta_R_mas"].to_numpy()); ls = np.log10(cc["sigma_theta_mas"].to_numpy())
        lg = cc["phot_g_mean_mag"].to_numpy(); lc = cc["bp_rp"].to_numpy()
        Xa = np.column_stack([np.ones_like(lth), lth, lg, lc])
        ba = np.linalg.lstsq(Xa, ls, rcond=None)[0]
        s2a = np.sum((ls - Xa @ ba)**2) / (len(ls) - 4)
        sea = np.sqrt(np.diag(s2a * np.linalg.inv(Xa.T @ Xa)))
        print(f"    >>> PURE ANGULAR TEST (zero d-tautology!): log(sigma_theta) vs log(theta_R): slope = {sl_ang:.3f} ± {se_ang:.3f}, r = {r_ang:.3f} (p = {p_ang:.3e}), Spearman rho = {rho_ang:.3f} (p = {prho_ang:.3e})!", flush=True)
        print(f"        Pure angular controlling for (G_mag, BP-RP): slope(theta_R) = {ba[1]:.3f} ± {sea[1]:.3f} (t = {ba[1]/sea[1]:+.2f}σ) | gamma(G) = {ba[2]:+.3f}±{sea[2]:.3f} | delta(BP-RP) = {ba[3]:+.3f}±{sea[3]:.3f}!", flush=True)
        # 2) JOINT DISTANCE-INVARIANCE ICP + PRESSURE SCALE HEIGHT TEST!
        lx = np.log10(cc["Hp_proxy"].to_numpy()); ld = np.log10(cc["d_pc"].to_numpy()); ly = np.log10(cc["sigma_c_au"].to_numpy())
        lr = np.log10(cc["R_au"].to_numpy())
        Xd = np.column_stack([np.ones_like(lx), lx, ld])
        bd = np.linalg.lstsq(Xd, ly, rcond=None)[0]
        s2 = np.sum((ly - Xd @ bd)**2) / (len(ly) - 3)
        sed = np.sqrt(np.diag(s2 * np.linalg.inv(Xd.T @ Xd)))
        Xr = np.column_stack([np.ones_like(lr), lr, ld, lg])
        br = np.linalg.lstsq(Xr, ly, rcond=None)[0]
        s2r = np.sum((ly - Xr @ br)**2) / (len(ly) - 4)
        ser = np.sqrt(np.diag(s2r * np.linalg.inv(Xr.T @ Xr)))
        print(f"    >>> CHIAVASSA+18 SCALING + DISTANCE ICP (log sigma_c vs log H_p + log d):", flush=True)
        print(f"        alpha(H_p) = {bd[1]:.3f} ± {sed[1]:.3f} | beta(dist) = {bd[2]:+.3f} ± {sed[2]:.3f} (ideal ICP: beta_dist = 0!)", flush=True)
        print(f"        Controlling for G_mag too: alpha(R) = {br[1]:.3f} ± {ser[1]:.3f} | beta(dist) = {br[2]:+.3f} ± {ser[2]:.3f} | gamma(G) = {br[3]:+.3f} ± {ser[3]:.3f}", flush=True)
        # Stratify by Mira amplitude & period!
        miras = cc[cc["model_g_amplitude"].fillna(0) > 1.0]
        srvs = cc[cc["model_g_amplitude"].fillna(0) <= 1.0]
        if len(miras) >= 10 and len(srvs) >= 10:
            p_ms = float(stats.mannwhitneyu(miras["sigma_c_over_R"], srvs["sigma_c_over_R"]).pvalue)
            print(f"    >>> Miras (amp_G > 1.0, N={len(miras)}): med sigma_c/R = {miras['sigma_c_over_R'].median()*100:.2f}%, med sigma_c = {miras['sigma_c_au'].median():.3f} AU", flush=True)
            print(f"    >>> SRVs  (amp_G <= 1.0, N={len(srvs)}): med sigma_c/R = {srvs['sigma_c_over_R'].median()*100:.2f}%, med sigma_c = {srvs['sigma_c_au'].median():.3f} AU (MW p = {p_ms:.3g})", flush=True)
        conv_summary = {
            "N_all_lpv": int(len(lpvs)), "N_ctrl": int(len(ctrls)), "N_resolved_clean": int(len(cc)),
            "lpv_med_aen_mas": float(lpvs["aen_5p"].median()), "ctrl_med_aen_mas": float(ctrls["aen_5p"].median()),
            "p_lpv_vs_ctrl": p_vs_ctrl,
            "sigma_c_over_R_med_pct": float(cc["sigma_c_over_R"].median() * 100.0),
            "sigma_c_over_R_iqr_pct": [float(cc["sigma_c_over_R"].quantile(0.25)*100), float(cc["sigma_c_over_R"].quantile(0.75)*100)],
            "pure_angular_slope": [float(sl_ang), float(se_ang), float(r_ang), float(p_ang)],
            "pure_angular_spearman": [float(rho_ang), float(prho_ang)],
            "pure_angular_ctrl_G_color": [float(ba[1]), float(sea[1]), float(ba[2]), float(sea[2]), float(ba[3]), float(sea[3])],
            "hp_scaling_alpha": [float(bd[1]), float(sed[1])],
            "dist_icp_beta": [float(bd[2]), float(sed[2])],
            "r_scaling_ctrl_G": [float(br[1]), float(ser[1]), float(br[2]), float(ser[2]), float(br[3]), float(ser[3])],
        }

with open(os.path.join(dl.RES_DIR, "step6_definitive_summary.json"), "w") as fp:
    json.dump({
        "shoes_h0": {
            "N_matched": int(len(df_sh)),
            "edr3_raw": res_edr3_raw, "edr3_r21_zp14": res_edr3_zp,
            "dr4_5p_core": res_dr4_5p_c, "dr4_final_core": res_dr4_fn_c, "dr4_zp_core": res_dr4_zp_c,
            "dr4_all_raw": res_dr4_all, "dr4_all_zp": res_dr4_all_zp,
            "dr4_clean_zp": res_clean, "dr4_binary_zp": res_binary,
            "dr4_clean_raw": res_clean_raw, "dr4_binary_raw": res_binary_raw,
            "dM_repl": dM_repl, "dH0_repl_pct": dH0_repl_pct,
            "dM_icp": dM_icp, "e_icp": e_icp, "dH0_icp_pct": dH0_icp_pct,
            "med_dplx_dr4_minus_edr3_uas": float(dplx_dr4_edr3.median()),
            "med_tentative_bias_uas": float(r21_core["tentative_parallax_bias"].median()*1000.0),
        },
        "mira_convection": conv_summary,
    }, fp, indent=2)
print("\nDONE Step 6B + 6C Definitive!", flush=True)
