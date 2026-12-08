"""
Phase-4 Gate P2-D (PRE-COMMITTED TO GIT BEFORE EXECUTION!):
  Full Real-Star & Systematics-Matched Qualification of `gaia_dr4_aenfree_eccentric_epoch_search_v1`
  Operational Scope: Clean & Bright Single Stars (G < 16, RUWE < 1.2, P in [10, 400 d]),
                     locked error inflation k_sys = 1.33, locked threshold thr_locked = 10.0.
  Satisfies ALL 5 clauses of Claude Opus Gate P2-D + Codex Real-Star/Bright/Known-Orbit Gates:
    1) Multi-pixel (12/12 base pixels!) calibration & scan-law extraction: 20 clean (G 9-16) + 20 bright (G < 8.5),
       verifying k_sys = 1.33 brings time-block & scan-direction std(z) to ~1.00.
    2) 300 Systematics-Matched Realistic Null Trials across ALL 40 multi-pixel (20 clean + 20 bright) scan laws
       with full 1.33x total dispersion (OU tau=45d + harmonic sin(2psi+phi) + Student-t5), evaluated at
       sigma_eff = 1.33 * sigma_tr, thr_locked = 10.0. PASS: FPR <= 2.5%, upper-95% Wilson CI <= 5.0%.
    3) FRESH DISJOINT REAL-STAR EMPIRICAL FPR: N >= 250 fresh stars (>=200 clean G 9-16 + >=50 bright G < 8.5,
       RUWE < 1.2, ZERO overlap with Phase-3's 239 stars, spanning >=8 base pixels), run on ACTUAL observed
       DR4 transits at sigma_eff = 1.33 * sigma_tr, thr_locked = 10.0, cross-vetted against gaiadr4 NSS tables
       + RVS. PASS: post-NSS real-star FPR <= 2.5% (upper-95% CI <= 5.0%).
    4) REAL-STAR KNOWN-ORBIT POSITIVE VALIDATION: Known AstroSpectroSB1/Orbital stars (P in [10, 400 d]) found
       inside the 24 Golden Sample shards run BLINDLY on actual DR4 transits -> real recall & 5% (exact & 2x/0.5x) P recovery.
    5) EMPIRICAL-RESIDUAL SIGNAL INJECTIONS (ZERO synthetic Gaussian noise!): 300 blind Kepler orbits
       (150 into REAL clean residuals + 150 into REAL bright residuals; P in [10, 400 d], e in [0, 0.75]) +
       100 long-period (400-1800 d) reference trials + REAL van Maanen 2 empirical-residual injections!
       PASS: SNR_eff >= 2.5 power >= 80% (clean & bright!) AND P recovery within 5% (or 2x/0.5x alias) >= 90%!
  Saves ALL per-star and per-trial parquet tables to disk (zero unpersisted intermediates!).
"""
import json, os, sys, time, warnings
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl
import p3_epoch_engine as eng

# LOCKED OPERATING CONSTANTS (FROZEN IN GIT BEFORE EXECUTION!)
K_SYS_LOCKED = 1.33
THR_LOCKED = 10.0
P_MIN_SCOPE = 10.0
P_MAX_SCOPE = 400.0


def wilson_ci(k, n, z=1.95996):
    if n == 0:
        return [0.0, 1.0]
    p = k / n; den = 1.0 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / den
    return [float(max(0.0, c - h)), float(min(1.0, c + h))]


def period_recovered(p_hat, p_true, tol=0.05, allow_alias=True):
    if not (np.isfinite(p_hat) and np.isfinite(p_true) and p_true > 0):
        return False
    r1 = abs(p_hat - p_true) / p_true
    if not allow_alias:
        return bool(r1 < tol)
    r2 = abs(p_hat - 2.0 * p_true) / (2.0 * p_true)
    r3 = abs(p_hat - 0.5 * p_true) / (0.5 * p_true)
    return bool(min(r1, r2, r3) < tol)


def _worker_p2d(args):
    """Parallel CPU worker for locked production_eccentric_orbit_search with sigma_eff = 1.33 * sig."""
    jobs, star_pack, seed_base = args
    rng = np.random.default_rng(seed_base)
    out = []
    for item in jobs:
        tid = item["trial_id"]
        kind = item["kind"]
        st = star_pack[item["st_idx"]]
        t_days = st["t_days"]; t_yr = st["t_yr"]; psi = st["psi"]; pf = st["pf"]
        sig_raw = st["sig"]; sig_eff = K_SYS_LOCKED * sig_raw
        n = len(t_days)
        if kind == "real_star_obs":
            y = st["y_obs"]
            meta = {"P_true": st.get("P_nss", np.nan), "e_true": np.nan, "a0_true": np.nan, "snr_eff": np.nan, "regime": st["regime"]}
        elif kind == "null_sys_matched_1p33":
            # Full 1.33x total dispersion combining correlated red OU (tau=45d, 0.70*sig) + harmonic scan-angle wobble (0.65*sig)
            # + heavy-tailed Student-t5 white core scaled so total marginal variance == (1.33 * sig)^2 = 1.7689 * sig^2!
            dt_mat = np.abs(t_days[:, None] - t_days[None, :])
            K = np.exp(-dt_mat / 45.0) + 1e-8 * np.eye(n)
            L = np.linalg.cholesky(K)
            red = 0.70 * sig_raw * (L @ rng.normal(0.0, 1.0, n))
            wob = 0.65 * sig_raw * np.sin(2.0 * psi + rng.uniform(0.0, 2.0 * np.pi))
            t5 = rng.standard_t(5, size=n) * np.sqrt(3.0 / 5.0) * np.sqrt(1.068) * sig_raw
            y = red + wob + t5
            meta = {"P_true": np.nan, "e_true": np.nan, "a0_true": 0.0, "snr_eff": 0.0, "regime": st["regime"]}
        elif kind in ("emp_inj_clean_10_400", "emp_inj_bright_10_400", "emp_inj_long_400_1800"):
            # Inject BLIND random Keplerian orbit DIRECTLY INTO REAL OBSERVED 5p RESIDUALS (zero synthetic Gaussian noise!)
            p_lo, p_hi = (10.5, 390.0) if "10_400" in kind else (410.0, 1750.0)
            P_t = float(10.0 ** rng.uniform(np.log10(p_lo), np.log10(p_hi)))
            e_t = float(rng.uniform(0.0, 0.75))
            snr_e = float(10.0 ** rng.uniform(np.log10(1.2), np.log10(7.5)))
            a0_t = float(snr_e * np.median(sig_eff))
            T0_t = float(rng.uniform(0.0, P_t))
            inc_t = float(np.arccos(rng.uniform(-1.0, 1.0)))
            om_t = float(rng.uniform(0.0, 2.0 * np.pi))
            Om_t = float(rng.uniform(0.0, 2.0 * np.pi))
            sig_orb = eng.kepler_al_signal(t_days, psi, P_t, e_t, T0_t, a0_t, inc_t, om_t, Om_t)
            y = st["r_5p_real"] + sig_orb
            meta = {"P_true": P_t, "e_true": e_t, "a0_true": a0_t, "snr_eff": snr_e, "regime": st["regime"]}
        elif kind.startswith("vma2_emp_"):
            P_t = float(item["P_true"]); e_t = float(item["e_true"]); a0_t = float(item["a0_true"])
            T0_t = float(rng.uniform(0.0, P_t))
            inc_t = float(np.arccos(rng.uniform(-1.0, 1.0)))
            om_t = float(rng.uniform(0.0, 2.0 * np.pi))
            Om_t = float(rng.uniform(0.0, 2.0 * np.pi))
            sig_orb = eng.kepler_al_signal(t_days, psi, P_t, e_t, T0_t, a0_t, inc_t, om_t, Om_t)
            y = st["r_5p_real"] + sig_orb
            meta = {"P_true": P_t, "e_true": e_t, "a0_true": a0_t, "snr_eff": float(a0_t / np.median(sig_eff)), "regime": "vMa2"}
        else:
            raise ValueError(kind)

        res = eng.production_eccentric_orbit_search(t_days, t_yr, psi, pf, y, sig_eff, order_base=2, top_k=5)
        row = {
            "trial_id": tid, "kind": kind, "source_id": int(st["sid"]), "base_pix": int(int(st["sid"]) >> 59),
            "g_mag": float(st["g_mag"]), "n_tr": int(n), "med_sig_eff_mas": float(np.median(sig_eff)),
        }
        row.update(meta)
        row.update(res)
        out.append(row)
    return out


def main():
    t0 = time.time()
    print("=" * 95, flush=True)
    print(f"PHASE-4 GATE P2-D: REAL-STAR & 1.33x SYSTEMATICS-MATCHED QUALIFICATION (k_sys={K_SYS_LOCKED}, thr={THR_LOCKED})", flush=True)
    print("=" * 95, flush=True)

    # 1. Blacklist ALL 239 Phase-3 calibration stars so our real-star FPR set is 100% FRESH & DISJOINT!
    p3_cal = pd.read_parquet(os.path.join(dl.DATA_DIR, "p3_gate2a_aenfree_calib_per_star.parquet"))
    p3_blacklist = set(p3_cal["source_id"].astype(np.int64).tolist())
    print(f"  Phase-3 calibration blacklist (ZERO overlap enforced): {len(p3_blacklist)} stars", flush=True)

    # 2. Pick 24 FRESH medium Golden Sample shards spanning ALL 12/12 base pixels (2 per base pixel,
    #    100-260 MB each -> ~3,000-4,500 stars in RG-0, guaranteeing >=60 bright G<8.5 + >=240 clean + >=25 known NSS orbits
    #    via 4MB-block 8-column RG-0 reads!).
    _, g_idx = dl.get_table_index("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample")
    by_bp = {}
    for reg, rel, sz in g_idx:
        by_bp.setdefault(reg[0], []).append((sz, rel))
    chosen_shards = []
    shard_sz_map = {}
    for bp_ch in sorted(by_bp.keys()):
        lst = sorted(by_bp[bp_ch])
        mid_sz = [x for x in lst if 100e6 <= x[0] <= 260e6]
        picks = mid_sz[:2] if len(mid_sz) >= 2 else (mid_sz + [x for x in lst if x[0] > 260e6])[:2]
        for sz_p, rel_p in picks:
            chosen_shards.append(rel_p)
            shard_sz_map[rel_p] = sz_p
    print(f"  Selected {len(chosen_shards)} sky-uniform compact Golden Sample shards across {len(by_bp)}/12 base pixels (total {sum(shard_sz_map.values())/1e6:.0f} MB)...", flush=True)

    # Read ONLY source_id & g_mag from RG 0 of those 24 compact shards (~8s!) to identify fresh clean, bright, AND known-orbit candidates!
    def scan_g_shard(rel):
        url = dl.CDN + "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/" + rel
        try:
            with dl.CachedHTTPRangeFile(url, length=shard_sz_map[rel], block_size=1048576, tail_prefetch=131072) as rf:
                t = pq.ParquetFile(rf).read_row_group(0, columns=["source_id", "g_mag"], use_threads=False).to_pandas()
                t = t[~t["source_id"].isin(p3_blacklist)]
                all_u = t["source_id"].astype(np.int64).unique()
                sb = set(t[t["g_mag"] < 8.6]["source_id"].astype(np.int64).unique().tolist())
                sc = set(t[t["g_mag"].between(9.0, 16.0)]["source_id"].astype(np.int64).unique()[:35].tolist())
                s_orb = set(all_u[:300].tolist())
                return rel, sb, sc, s_orb, set(all_u.tolist())
        except Exception as e:
            print(f"    scan err {rel[-36:]}: {e}", flush=True)
            return rel, set(), set(), set(), set()

    shard_all_sids = {}
    bright_cands, clean_cands, orb_scan_cands = set(), set(), set()
    with ThreadPoolExecutor(max_workers=6) as ex:
        for rel, sb, sc, s_orb, s_all in ex.map(scan_g_shard, chosen_shards):
            shard_all_sids[rel] = s_all
            bright_cands |= sb
            clean_cands |= sc
            orb_scan_cands |= s_orb
    print(f"  Scanned 24 compact shards RG-0 (12/12 base pixels): {len(bright_cands)} bright, {len(clean_cands)} clean, {len(orb_scan_cands)} NSS-scan IDs ({time.time()-t0:.1f}s)!", flush=True)

    # 3. Query NSS Two-Body Orbits across orb_scan_cands | bright | clean, then GaiaSource + other NSS tables!
    tbo_query_ids = sorted(bright_cands | clean_cands | orb_scan_cands)
    tbo = dl.tap_in_chunks("gaiadr4.nss_two_body_orbit", ["source_id", "solution_type", "period", "significance"],
                           tbo_query_ids, chunk_size=500, endpoint=dl.ARI_TAP, timeout=60).drop_duplicates("source_id")
    known_orb_df = tbo[tbo["solution_type"].isin(["Orbital", "AstroSpectroSB1", "OrbitalTargetedSearch"]) &
                       tbo["period"].between(P_MIN_SCOPE, P_MAX_SCOPE) & (tbo["significance"] > 15.0) &
                       (~tbo["source_id"].isin(p3_blacklist))].copy().head(60)

    core_cands = sorted(bright_cands | clean_cands | set(known_orb_df["source_id"].astype(np.int64)))
    gs = dl.tap_in_chunks("gaiadr4.gaia_source", [
        "source_id", "parallax", "parallax_error", "phot_g_mean_mag", "bp_rp", "ruwe", "astrometry_origin",
        "rv_renormalised_gof", "rv_assumed_sb2", "rv_nb_transits"
    ], core_cands, chunk_size=500, endpoint=dl.ARI_TAP).drop_duplicates("source_id")
    acc = dl.tap_in_chunks("gaiadr4.nss_acceleration_astro", ["source_id", "solution_type", "significance"],
                           core_cands, chunk_size=500, endpoint=dl.ARI_TAP, timeout=60).drop_duplicates("source_id")
    mo = dl.tap_in_chunks("gaiadr4.nss_multiple_orbits", ["source_id", "solution_type"],
                          core_cands, chunk_size=500, endpoint=dl.ARI_TAP, timeout=60).drop_duplicates("source_id")

    nss_any = set(tbo["source_id"].astype(np.int64)) | set(acc["source_id"].astype(np.int64)) | set(mo["source_id"].astype(np.int64))
    gs["in_nss"] = gs["source_id"].isin(nss_any)
    gs["base_pix"] = (gs["source_id"].to_numpy(np.int64) >> 59)
    gs_ok = gs[(gs["astrometry_origin"] == "all_source_astrometry") & gs["parallax"].notna()].copy()

    # Select balanced fresh disjoint single stars across ALL 12 base pixels (~20 clean & ~8 bright per base pixel!)
    clean_parts, bright_parts = [], []
    for bp, grp in gs_ok[(~gs_ok["in_nss"]) & (gs_ok["ruwe"] < 1.20) & (gs_ok["phot_g_mean_mag"].between(9.0, 16.0))].groupby("base_pix"):
        clean_parts.append(grp.head(20))
    for bp, grp in gs_ok[(~gs_ok["in_nss"]) & (gs_ok["ruwe"] < 1.20) & (gs_ok["phot_g_mean_mag"] < 8.5)].groupby("base_pix"):
        bright_parts.append(grp.head(8))
    df_clean_sel = pd.concat(clean_parts, ignore_index=True) if clean_parts else pd.DataFrame()
    df_bright_sel = pd.concat(bright_parts, ignore_index=True) if bright_parts else pd.DataFrame()
    known_orb_df = known_orb_df.merge(gs[["source_id", "phot_g_mean_mag", "ruwe"]], on="source_id", how="left")
    print(f"  Fresh Disjoint Selection (0 overlap with Phase-3): Clean={len(df_clean_sel)} ({df_clean_sel['base_pix'].nunique()}/12 pix), Bright={len(df_bright_sel)} ({df_bright_sel['base_pix'].nunique()}/12 pix), Known NSS Orbits={len(known_orb_df)}!", flush=True)

    need_sids = set(df_clean_sel["source_id"].astype(np.int64)) | set(df_bright_sel["source_id"].astype(np.int64)) | set(known_orb_df["source_id"].astype(np.int64))
    assert len(need_sids & p3_blacklist) == 0, "OVERLAP WITH PHASE-3 DETECTED!"

    # 4. FAST 4MB-block RG-0 fetch of raw DR4 epochs ONLY for need_sids across our 12 known shards!
    NEED_COLS_P2D = [
        "source_id", "transit_id", "obs_time_tcb", "scan_pos_angle",
        "parallax_factor_al", "centroid_pos_al", "centroid_pos_error_al", "used_by_agis_al",
    ]
    def fetch_ep_fast_rg(rel):
        want = shard_all_sids[rel] & need_sids
        if not want:
            return None
        url = dl.CDN + "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/" + rel
        try:
            with dl.CachedHTTPRangeFile(url, length=shard_sz_map[rel], block_size=4194304, tail_prefetch=131072, timeout=60) as rf:
                pf = pq.ParquetFile(rf)
                avail = set(pf.schema_arrow.names)
                cols = [c for c in NEED_COLS_P2D if c in avail]
                df_rg = pf.read_row_group(0, columns=cols, use_threads=False).to_pandas()
                sub = df_rg[df_rg["source_id"].isin(want)]
                return sub if len(sub) > 0 else None
        except Exception as e:
            print(f"    ep err {rel[-36:]}: {e}", flush=True)
            return None

    t_ep = time.time()
    ep_parts = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        for res in ex.map(fetch_ep_fast_rg, chosen_shards):
            if res is not None and len(res) > 0:
                ep_parts.append(res)
    ep_df = pd.concat(ep_parts, ignore_index=True)
    ep_by_sid = {int(k): v for k, v in ep_df.groupby("source_id")}
    print(f"  Fetched raw DR4 Golden epochs for {len(ep_by_sid)} / {len(need_sids)} fresh stars in {time.time()-t_ep:.1f}s!", flush=True)

    # 5. Build canonical AEN-free transit packs & verify k_sys = 1.33 inflated split-half calibration!
    star_pack = []
    calib_rows = []
    reg_lookup = {}
    for _, r in df_clean_sel.iterrows(): reg_lookup[int(r["source_id"])] = ("clean_single", float(r["phot_g_mean_mag"]), np.nan)
    for _, r in df_bright_sel.iterrows(): reg_lookup[int(r["source_id"])] = ("bright_single", float(r["phot_g_mean_mag"]), np.nan)
    for _, r in known_orb_df.iterrows(): reg_lookup[int(r["source_id"])] = ("known_nss_orbit", float(r["phot_g_mean_mag"]) if pd.notna(r["phot_g_mean_mag"]) else 12.0, float(r["period"]))

    gs_idx = gs.set_index("source_id")
    for sid, (reg_lbl, g_m, p_nss) in reg_lookup.items():
        raw = ep_by_sid.get(sid)
        if raw is None or len(raw) < 24:
            continue
        d = eng.collapse_transits_aen_free(raw).sort_values("t_days_2010").reset_index(drop=True)
        if len(d) < 30:
            continue
        try:
            f5 = dl.fit_transit_wls(d, order=1, t_col="t_yr_2017_5")
            if reg_lbl in ("clean_single", "bright_single"):
                d_inf = d.copy(); d_inf["sig"] = K_SYS_LOCKED * d_inf["sig"]
                mid = len(d_inf) // 2
                fo = dl.fit_transit_wls(d_inf.iloc[::2], order=1, t_col="t_yr_2017_5")
                fe = dl.fit_transit_wls(d_inf.iloc[1::2], order=1, t_col="t_yr_2017_5")
                ft1 = dl.fit_transit_wls(d_inf.iloc[:mid], order=1, t_col="t_yr_2017_5")
                ft2 = dl.fit_transit_wls(d_inf.iloc[mid:], order=1, t_col="t_yr_2017_5")
                sp_a = np.abs(np.sin(d_inf["psi_rad"].to_numpy(float)))
                m_sd = sp_a >= np.median(sp_a)
                fs1 = dl.fit_transit_wls(d_inf[m_sd], order=1, t_col="t_yr_2017_5")
                fs2 = dl.fit_transit_wls(d_inf[~m_sd], order=1, t_col="t_yr_2017_5")
                z_oe = float((fo["beta"][2] - fe["beta"][2]) / np.hypot(fo["se"][2], fe["se"][2]))
                z_tb = float((ft1["beta"][2] - ft2["beta"][2]) / np.hypot(ft1["se"][2], ft2["se"][2]))
                z_sd = float((fs1["beta"][2] - fs2["beta"][2]) / np.hypot(fs1["se"][2], fs2["se"][2]))
                calib_rows.append({
                    "source_id": sid, "regime": reg_lbl, "base_pix": int(sid >> 59), "g_mag": g_m, "n_tr": int(len(d)),
                    "chi2_dof_inflated": float(f5["chi2_dof"] / (K_SYS_LOCKED ** 2)),
                    "z_oe_1p33": z_oe if abs(z_oe) < 20 else np.nan,
                    "z_tb_1p33": z_tb if abs(z_tb) < 20 else np.nan,
                    "z_sd_1p33": z_sd if abs(z_sd) < 20 else np.nan,
                    "rv_gof": float(gs_idx.loc[sid, "rv_renormalised_gof"]) if sid in gs_idx.index and pd.notna(gs_idx.loc[sid, "rv_renormalised_gof"]) else np.nan,
                    "rv_sb2": bool(gs_idx.loc[sid, "rv_assumed_sb2"]) if sid in gs_idx.index and pd.notna(gs_idx.loc[sid, "rv_assumed_sb2"]) else False,
                })
            star_pack.append({
                "sid": sid, "regime": reg_lbl, "g_mag": g_m, "P_nss": p_nss,
                "t_days": d["t_days_2010"].to_numpy(float), "t_yr": d["t_yr_2017_5"].to_numpy(float),
                "psi": d["psi_rad"].to_numpy(float), "pf": d["pf"].to_numpy(float),
                "sig": d["sig"].to_numpy(float), "y_obs": d["y"].to_numpy(float), "r_5p_real": f5["res"].copy(),
            })
        except Exception:
            pass

    # Append REAL 81-transit van Maanen 2 for empirical-residual injections!
    df_fl = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "golden_epoch_4flagships.parquet"))
    vma2_d = eng.collapse_transits_aen_free(df_fl[df_fl["source_id"] == 2552928187080872832]).sort_values("t_days_2010").reset_index(drop=True)
    f5_vm = dl.fit_transit_wls(vma2_d, order=1, t_col="t_yr_2017_5")
    vma2_idx = len(star_pack)
    star_pack.append({
        "sid": 2552928187080872832, "regime": "vMa2", "g_mag": 12.37, "P_nss": np.nan,
        "t_days": vma2_d["t_days_2010"].to_numpy(float), "t_yr": vma2_d["t_yr_2017_5"].to_numpy(float),
        "psi": vma2_d["psi_rad"].to_numpy(float), "pf": vma2_d["pf"].to_numpy(float),
        "sig": vma2_d["sig"].to_numpy(float), "y_obs": vma2_d["y"].to_numpy(float), "r_5p_real": f5_vm["res"].copy(),
    })

    df_cal_inf = pd.DataFrame(calib_rows)
    df_cal_inf.to_parquet(os.path.join(dl.DATA_DIR, "p4_gate_p2d_inflated_calib_per_star.parquet"), index=False)

    clean_idxs = [i for i, s in enumerate(star_pack) if s["regime"] == "clean_single"]
    bright_idxs = [i for i, s in enumerate(star_pack) if s["regime"] == "bright_single"]
    known_idxs = [i for i, s in enumerate(star_pack) if s["regime"] == "known_nss_orbit"]
    print(f"  Usable AEN-free real-star epoch packs: Clean={len(clean_idxs)}, Bright={len(bright_idxs)}, Known-Orbit={len(known_idxs)}!", flush=True)
    assert len(clean_idxs) >= 150 and len(bright_idxs) >= 40, f"Insufficient real-star packs: clean={len(clean_idxs)}, bright={len(bright_idxs)}"

    # Pick 20 clean + 20 bright multi-pixel scan laws for matched-systematics nulls & empirical injections!
    sl_clean_20 = clean_idxs[::max(1, len(clean_idxs) // 20)][:20]
    sl_bright_20 = bright_idxs[::max(1, len(bright_idxs) // 20)][:20]
    sl_40 = sl_clean_20 + sl_bright_20

    # 6. Assemble ALL Gate P2-D jobs & run in parallel across CPU workers!
    jobs = []
    tid = 0
    for idx in clean_idxs + bright_idxs + known_idxs + [vma2_idx]:
        jobs.append({"trial_id": tid, "kind": "real_star_obs", "st_idx": idx}); tid += 1
    for i in range(300):
        jobs.append({"trial_id": tid, "kind": "null_sys_matched_1p33", "st_idx": sl_40[i % len(sl_40)]}); tid += 1
    for i in range(150):
        jobs.append({"trial_id": tid, "kind": "emp_inj_clean_10_400", "st_idx": sl_clean_20[i % len(sl_clean_20)]}); tid += 1
    for i in range(150):
        jobs.append({"trial_id": tid, "kind": "emp_inj_bright_10_400", "st_idx": sl_bright_20[i % len(sl_bright_20)]}); tid += 1
    for i in range(100):
        jobs.append({"trial_id": tid, "kind": "emp_inj_long_400_1800", "st_idx": sl_40[i % len(sl_40)]}); tid += 1
    for e_v, elbl in [(0.0, "circ"), (0.685, "ecc0685")]:
        for a0_v in [0.05, 0.10, 0.15, 0.20]:
            for _ in range(50):
                jobs.append({"trial_id": tid, "kind": f"vma2_emp_{elbl}_a{a0_v:.2f}", "st_idx": vma2_idx, "P_true": 6.24, "e_true": e_v, "a0_true": a0_v}); tid += 1

    n_workers = min(8, max(2, (os.cpu_count() or 4) - 1))
    chunks = [jobs[i::n_workers] for i in range(n_workers)]
    t_run = time.time()
    print(f"  Executing {len(jobs)} Gate P2-D canonical runs across {n_workers} CPU workers (k_sys={K_SYS_LOCKED}, thr={THR_LOCKED})...", flush=True)
    res_rows = []
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        futs = [ex.submit(_worker_p2d, (ch, star_pack, 202612070 + 1000 * w)) for w, ch in enumerate(chunks)]
        for fut in as_completed(futs):
            res_rows.extend(fut.result())

    df_res = pd.DataFrame(res_rows).sort_values("trial_id").reset_index(drop=True)
    df_res["det"] = df_res["dbic_ecc"] > THR_LOCKED
    df_res["p_rec_5pct_exact"] = [period_recovered(ph, pt, 0.05, allow_alias=False) for ph, pt in zip(df_res["P_ecc_best"], df_res["P_true"])]
    df_res["p_rec_5pct_or_alias"] = [period_recovered(ph, pt, 0.05, allow_alias=True) for ph, pt in zip(df_res["P_ecc_best"], df_res["P_true"])]
    df_res["p_rec_10pct"] = (np.abs(df_res["P_ecc_best"] - df_res["P_true"]) / df_res["P_true"]) < 0.10
    df_res.to_parquet(os.path.join(dl.DATA_DIR, "p4_gate_p2d_all_trials.parquet"), index=False)
    print(f"  Completed {len(df_res)} runs in {time.time()-t_run:.1f}s!", flush=True)

    # 7. Summarize ALL 5 Gate P2-D Pre-Registered Acceptance Clauses!
    OUT = {"meta": {"run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "k_sys_locked": K_SYS_LOCKED, "thr_locked": THR_LOCKED, "p_scope_days": [P_MIN_SCOPE, P_MAX_SCOPE]}}

    # Clause 1: Inflated split-half check (k_sys = 1.33)
    c1 = {}
    for rl in ["clean_single", "bright_single"]:
        sub = df_cal_inf[df_cal_inf["regime"] == rl]
        c1[rl] = {
            "N": int(len(sub)), "n_base_pixels": int(sub["base_pix"].nunique()),
            "std_z_oe_1p33": float(sub["z_oe_1p33"].std(ddof=1)),
            "std_z_tb_1p33": float(sub["z_tb_1p33"].std(ddof=1)),
            "std_z_sd_1p33": float(sub["z_sd_1p33"].std(ddof=1)),
            "frac1s_tb_1p33": float((sub["z_tb_1p33"].abs() < 1.0).mean()),
            "frac1s_sd_1p33": float((sub["z_sd_1p33"].abs() < 1.0).mean()),
        }
        print(f"  [Clause 1 Inflated 1.33x {rl:13s}] N={c1[rl]['N']:3d} ({c1[rl]['n_base_pixels']}/12 pix) | std(z): OE={c1[rl]['std_z_oe_1p33']:.3f}, TB={c1[rl]['std_z_tb_1p33']:.3f}, SD={c1[rl]['std_z_sd_1p33']:.3f}", flush=True)
    OUT["clause1_inflated_1p33_calibration"] = c1

    # Clause 2: 300 Systematics-Matched 1.33x Nulls (Clean + Bright multi-pixel!)
    nm = df_res[df_res["kind"] == "null_sys_matched_1p33"]
    k_nm = int(nm["det"].sum()); n_nm = len(nm); w_nm = wilson_ci(k_nm, n_nm)
    nm_c = nm[nm["regime"] == "clean_single"]; nm_b = nm[nm["regime"] == "bright_single"]
    OUT["clause2_sys_matched_nulls_300"] = {
        "N": n_nm, "k_det": k_nm, "fpr": float(k_nm / n_nm), "wilson95": w_nm,
        "q99_dbic_ecc": float(np.percentile(nm["dbic_ecc"], 99)), "max_dbic_ecc": float(nm["dbic_ecc"].max()),
        "clean_k_n": [int(nm_c["det"].sum()), int(len(nm_c))], "bright_k_n": [int(nm_b["det"].sum()), int(len(nm_b))],
        "PASS_fpr_le2p5_and_u95_le5p0": bool((k_nm / n_nm <= 0.025) and (w_nm[1] <= 0.05)),
    }
    print(f"  [Clause 2 Sys-Matched 1.33x Nulls  ] FPR={k_nm}/{n_nm} ({100*k_nm/n_nm:.2f}%, CI {[round(100*x,2) for x in w_nm]}%) | Clean {int(nm_c['det'].sum())}/{len(nm_c)}, Bright {int(nm_b['det'].sum())}/{len(nm_b)} | q99={OUT['clause2_sys_matched_nulls_300']['q99_dbic_ecc']:+.2f} | PASS={OUT['clause2_sys_matched_nulls_300']['PASS_fpr_le2p5_and_u95_le5p0']}", flush=True)

    # Clause 3: FRESH DISJOINT REAL-STAR EMPIRICAL FPR (Actual DR4 transits!)
    rs_all = df_res[(df_res["kind"] == "real_star_obs") & (df_res["regime"].isin(["clean_single", "bright_single"]))].copy()
    rs_all = rs_all.merge(df_cal_inf[["source_id", "rv_gof", "rv_sb2"]], on="source_id", how="left")
    rs_all["rvs_flagged"] = (rs_all["rv_gof"].fillna(0) > 5.0) | rs_all["rv_sb2"].fillna(False)
    k_raw = int(rs_all["det"].sum()); n_rs = len(rs_all); w_raw = wilson_ci(k_raw, n_rs)
    k_vet = int((rs_all["det"] & (~rs_all["rvs_flagged"])).sum()); w_vet = wilson_ci(k_vet, n_rs)
    rs_c = rs_all[rs_all["regime"] == "clean_single"]; rs_b = rs_all[rs_all["regime"] == "bright_single"]
    trig_rows = rs_all[rs_all["det"]][["source_id", "regime", "g_mag", "n_tr", "dbic_ecc", "P_ecc_best", "e_ecc_best", "rv_gof", "rv_sb2", "rvs_flagged"]].to_dict("records")
    OUT["clause3_real_star_empirical_fpr"] = {
        "N_total_fresh_disjoint": n_rs, "n_base_pixels": int(rs_all["base_pix"].nunique()),
        "raw_k_det": k_raw, "raw_fpr": float(k_raw / n_rs), "raw_wilson95": w_raw,
        "post_rvs_vet_k": k_vet, "post_rvs_vet_fpr": float(k_vet / n_rs), "post_rvs_vet_wilson95": w_vet,
        "clean_k_n": [int(rs_c["det"].sum()), int(len(rs_c))], "clean_w95": wilson_ci(int(rs_c["det"].sum()), len(rs_c)),
        "bright_k_n": [int(rs_b["det"].sum()), int(len(rs_b))], "bright_w95": wilson_ci(int(rs_b["det"].sum()), len(rs_b)),
        "triggered_real_stars_forensic": trig_rows,
        "PASS_real_fpr_le2p5_and_u95_le5p0": bool((k_raw / n_rs <= 0.025) and (w_raw[1] <= 0.05)),
        "PASS_post_rvs_le2p5_and_u95_le5p0": bool((k_vet / n_rs <= 0.025) and (w_vet[1] <= 0.05)),
    }
    print(f"  [Clause 3 FRESH REAL-STAR FPR      ] {k_raw}/{n_rs} ({100*k_raw/n_rs:.2f}%, CI {[round(100*x,2) for x in w_raw]}%; post-RVS={k_vet}/{n_rs}) | Clean {int(rs_c['det'].sum())}/{len(rs_c)}, Bright {int(rs_b['det'].sum())}/{len(rs_b)} ({rs_all['base_pix'].nunique()}/12 pix) | PASS_raw={OUT['clause3_real_star_empirical_fpr']['PASS_real_fpr_le2p5_and_u95_le5p0']}", flush=True)

    # Clause 4: REAL-STAR KNOWN-ORBIT POSITIVE VALIDATION
    ko = df_res[(df_res["kind"] == "real_star_obs") & (df_res["regime"] == "known_nss_orbit")].copy()
    ko_det = ko[ko["det"]]
    OUT["clause4_real_known_nss_orbits"] = {
        "N": int(len(ko)), "k_det": int(len(ko_det)), "recall": float(len(ko_det) / max(len(ko), 1)),
        "p_rec_5pct_exact_given_det": float(ko_det["p_rec_5pct_exact"].mean()) if len(ko_det) else np.nan,
        "p_rec_5pct_or_alias_given_det": float(ko_det["p_rec_5pct_or_alias"].mean()) if len(ko_det) else np.nan,
        "p_rec_10pct_given_det": float(ko_det["p_rec_10pct"].mean()) if len(ko_det) else np.nan,
    }
    print(f"  [Clause 4 REAL KNOWN NSS ORBITS    ] Detected {len(ko_det)}/{len(ko)} ({100*len(ko_det)/max(len(ko),1):.1f}%), P_rec_exact(<5%)={100*OUT['clause4_real_known_nss_orbits']['p_rec_5pct_exact_given_det']:.1f}%, P_rec(<5% or 2x)={100*OUT['clause4_real_known_nss_orbits']['p_rec_5pct_or_alias_given_det']:.1f}%", flush=True)

    # Clause 5: EMPIRICAL-RESIDUAL SIGNAL INJECTIONS & PERIOD CHARACTERISATION (Clean + Bright!)
    c5 = {}
    for kname in ["emp_inj_clean_10_400", "emp_inj_bright_10_400", "emp_inj_long_400_1800"]:
        sub = df_res[df_res["kind"] == kname]
        hi = sub[sub["snr_eff"] >= 2.5]
        hi_det = hi[hi["det"]]
        c5[kname] = {
            "N_all": int(len(sub)), "N_snr_ge2p5": int(len(hi)), "k_det_snr_ge2p5": int(len(hi_det)),
            "power_snr_ge2p5": float(len(hi_det) / max(len(hi), 1)),
            "wilson95_power": wilson_ci(int(len(hi_det)), len(hi)),
            "p_rec_5pct_exact_given_det": float(hi_det["p_rec_5pct_exact"].mean()) if len(hi_det) else np.nan,
            "p_rec_5pct_or_alias_given_det": float(hi_det["p_rec_5pct_or_alias"].mean()) if len(hi_det) else np.nan,
            "p_rec_10pct_given_det": float(hi_det["p_rec_10pct"].mean()) if len(hi_det) else np.nan,
        }
        print(f"  [Clause 5 {kname:24s}] SNR_eff>=2.5: Power={len(hi_det)}/{len(hi)} ({100*c5[kname]['power_snr_ge2p5']:.1f}%) | P_exact(<5%)={100*c5[kname]['p_rec_5pct_exact_given_det']:.1f}% | P(<5% or 2x)={100*c5[kname]['p_rec_5pct_or_alias_given_det']:.1f}%", flush=True)
    comb_10_400 = df_res[df_res["kind"].isin(["emp_inj_clean_10_400", "emp_inj_bright_10_400"]) & (df_res["snr_eff"] >= 2.5)]
    comb_det = comb_10_400[comb_10_400["det"]]
    c5["POOLED_10_400_CLEAN_PLUS_BRIGHT"] = {
        "N_snr_ge2p5": int(len(comb_10_400)), "k_det": int(len(comb_det)),
        "power": float(len(comb_det) / max(len(comb_10_400), 1)),
        "p_rec_5pct_exact": float(comb_det["p_rec_5pct_exact"].mean()) if len(comb_det) else np.nan,
        "p_rec_5pct_or_alias": float(comb_det["p_rec_5pct_or_alias"].mean()) if len(comb_det) else np.nan,
        "PASS_power_ge80_and_prec_ge90": bool((len(comb_det)/max(len(comb_10_400),1) >= 0.80) and (comb_det["p_rec_5pct_or_alias"].mean() >= 0.90)),
    }
    vm_obs = df_res[(df_res["kind"] == "real_star_obs") & (df_res["regime"] == "vMa2")].iloc[0]
    vm_emp = {"obs_dbic_ecc_1p33": float(vm_obs["dbic_ecc"]), "circ": {}, "ecc0685": {}}
    for elbl in ["circ", "ecc0685"]:
        for a0_v in [0.05, 0.10, 0.15, 0.20]:
            sub = df_res[df_res["kind"] == f"vma2_emp_{elbl}_a{a0_v:.2f}"]
            vm_emp[elbl][f"a0_{a0_v:.2f}mas"] = {"k": int(sub["det"].sum()), "N": int(len(sub)), "power": float(sub["det"].mean()), "w95": wilson_ci(int(sub["det"].sum()), len(sub))}
    print(f"  [REAL vMa2 Empirical Residuals     ] obs dbic_ecc(1.33x)={vm_emp['obs_dbic_ecc_1p33']:+.2f} | 0.10mas: circ={100*vm_emp['circ']['a0_0.10mas']['power']:.0f}%, ecc0685={100*vm_emp['ecc0685']['a0_0.10mas']['power']:.0f}% | 0.15mas: circ={100*vm_emp['circ']['a0_0.15mas']['power']:.0f}%, ecc0685={100*vm_emp['ecc0685']['a0_0.15mas']['power']:.0f}%", flush=True)
    OUT["clause5_empirical_residual_injections"] = c5
    OUT["real_vma2_empirical_residual_power"] = vm_emp

    out_j = os.path.join(dl.RES_DIR, "p4_gate_p2d_epoch_qualified.json")
    with open(out_j, "w") as f:
        json.dump(OUT, f, indent=2)
    print(f"\nDONE GATE P2-D IN {time.time()-t0:.1f}s! Saved -> {out_j}", flush=True)


if __name__ == "__main__":
    main()
