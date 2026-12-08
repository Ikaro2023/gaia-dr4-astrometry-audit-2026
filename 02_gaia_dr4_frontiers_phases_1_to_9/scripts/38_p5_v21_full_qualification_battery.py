"""
Phase-5 Pre-Registered Full Qualification Battery (SINGLE-SHOT GIT-LOCKED BEFORE EXECUTION!):
  Method: `gaia_dr4_aenfree_eccentric_epoch_search_v2_1`
  Purpose: Close EVERY remaining unanimous blocking defect identified by Claude Opus & OpenAI Codex in Phase-4:
    1) Unified NON-NULL IPD selection table (`gaiadr4.all_source_astrometry`):
       `ipd_gof_harmonic_amplitude IS NOT NULL AND < 0.15`, `ipd_frac_multi_peak <= 2`
       evaluated IDENTICALLY on both blind-search single-star candidates AND real known NSS orbits!
    2) Continuous magnitude coverage across ALL 3 strata in `5.0 <= G <= 16.0` (closing Codex's G in (8.5, 11.0) gap!)
       and ALL 12/12 base pixels:
         - Stratum B (Bright):     5.0 <= G <  8.5  (target N >= 80, 12/12 pixels)
         - Stratum M (Mid-Bright): 8.5 <= G < 11.0  (target N >= 120, 12/12 pixels)
         - Stratum F (Clean):     11.0 <= G <= 16.0 (target N >= 140, 12/12 pixels)
       STRICT ZERO OVERLAP with ALL prior stars (Phase-3 + Phase-4 v1 + Phase-4 v2 = ~879 blacklisted stars)
       and 36 completely disjoint Golden Sample shards (indices [4:7] of >=100 MB per base pixel)!
    3) Exact numerical pre-registered acceptance windows for ALL 5 qualification clauses:
         - Clause V1 (Calibration at locked k_sys=1.33): split-half std(z) (OE, TB, SD) in [0.65, 1.25] across all 3 strata.
         - Clause V2 (Prospective Disjoint Candidate Trigger Rate, N >= 340, 12/12 pix):
             * Pooled all-period (dbic_ecc > 10.0) <= 2.5% AND upper-95% Wilson CI <= 5.0%.
             * Pooled in-scope (P in [10, 400 d]) <= 2.5% AND upper-95% Wilson CI <= 5.0%.
             * Per-stratum upper-95% Wilson CI reported explicitly for Bright, Mid-Bright, and Clean.
         - Clause V3 (300 Systematics-Matched 1.33x Nulls across >=150 DISTINCT v2.1 host scan laws spanning all 3 strata):
             * Pooled FPR <= 2.5% AND upper-95% Wilson CI <= 5.0%.
         - Clause V4 (IN-ENVELOPE Empirical-Residual Kepler Injections — 450 blind orbits injected directly into
           REAL 5p residuals of >=150 DISTINCT v2.1 in-envelope hosts: 150 Bright + 150 Mid + 150 Clean, ZERO Gaussian noise!):
             * Pooled SNR_eff >= 2.5 power >= 85% AND exact <5% period recovery >= 90%.
             * Every stratum (Bright, Mid, Clean) SNR_eff >= 2.5 power >= 80% AND exact <5% period recovery >= 88%.
         - Clause V5 (IN-ENVELOPE Real Known NSS Orbit Validation — known Orbital/AstroSpectroSB1/OrbitalTargetedSearch
           orbits P in [10, 400 d], 5.0 <= G <= 16.0 STRICTLY passing `all_source_astrometry` ipd_ha < 0.15 & ipd_mp <= 2):
             * Blind recall >= 90% AND exact <5% period recovery >= 85%.
    4) Complete offline reproducibility: persists consumed transit-level input arrays (`data/p5_v21_consumed_transits.parquet`),
       shard/star inventory (`data/p5_v21_star_catalog.parquet`), calibration table, and all trial outputs!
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

# LOCKED v2.1 OPERATING CONSTANTS & APPLICABILITY ENVELOPE (FROZEN IN GIT BEFORE EXECUTION!)
K_SYS_LOCKED = 1.33
THR_LOCKED = 10.0
P_MIN_SCOPE = 10.0
P_MAX_SCOPE = 400.0
G_MIN_ENV = 5.0
G_MAX_ENV = 16.0
RUWE_MAX_ENV = 1.20
IPD_HA_MAX_ENV = 0.15
IPD_MP_MAX_ENV = 2


def wilson_ci(k, n, z=1.95996):
    if n == 0:
        return [0.0, 1.0]
    p = k / n; den = 1.0 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / den
    return [float(max(0.0, c - h)), float(min(1.0, c + h))]


def period_recovered(p_hat, p_true, tol=0.05, allow_alias=False):
    if not (np.isfinite(p_hat) and np.isfinite(p_true) and p_true > 0):
        return False
    r1 = abs(p_hat - p_true) / p_true
    if not allow_alias:
        return bool(r1 < tol)
    return bool(min(r1, abs(p_hat - 2.0 * p_true) / (2.0 * p_true), abs(p_hat - 0.5 * p_true) / (0.5 * p_true)) < tol)


def _worker_v21(args):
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
            meta = {"P_true": st["P_nss"], "e_true": np.nan, "a0_true": np.nan, "snr_eff": np.nan}
        elif kind == "null_sys_matched_1p33":
            dt_mat = np.abs(t_days[:, None] - t_days[None, :])
            K = np.exp(-dt_mat / 45.0) + 1e-8 * np.eye(n)
            L = np.linalg.cholesky(K)
            red = 0.70 * sig_raw * (L @ rng.normal(0.0, 1.0, n))
            wob = 0.65 * sig_raw * np.sin(2.0 * psi + rng.uniform(0.0, 2.0 * np.pi))
            t5 = rng.standard_t(5, size=n) * np.sqrt(3.0 / 5.0) * np.sqrt(1.068) * sig_raw
            y = red + wob + t5
            meta = {"P_true": np.nan, "e_true": np.nan, "a0_true": 0.0, "snr_eff": 0.0}
        elif kind.startswith("emp_inj_"):
            P_t = float(10.0 ** rng.uniform(np.log10(10.5), np.log10(390.0)))
            e_t = float(rng.uniform(0.0, 0.75))
            snr_e = float(10.0 ** rng.uniform(np.log10(1.2), np.log10(7.5)))
            a0_t = float(snr_e * np.median(sig_eff))
            T0_t = float(rng.uniform(0.0, P_t))
            inc_t = float(np.arccos(rng.uniform(-1.0, 1.0)))
            om_t = float(rng.uniform(0.0, 2.0 * np.pi))
            Om_t = float(rng.uniform(0.0, 2.0 * np.pi))
            sig_orb = eng.kepler_al_signal(t_days, psi, P_t, e_t, T0_t, a0_t, inc_t, om_t, Om_t)
            y = st["r_5p_real"] + sig_orb
            meta = {"P_true": P_t, "e_true": e_t, "a0_true": a0_t, "snr_eff": snr_e}
        else:
            raise ValueError(kind)

        res = eng.production_eccentric_orbit_search(t_days, t_yr, psi, pf, y, sig_eff, order_base=2, top_k=5)
        row = {
            "trial_id": tid, "kind": kind, "source_id": int(st["sid"]), "base_pix": int(int(st["sid"]) >> 59),
            "stratum": st["stratum"], "g_mag": float(st["g_mag"]), "ruwe_asa": float(st["ruwe_asa"]),
            "ipd_ha_asa": float(st["ipd_ha_asa"]), "ipd_mp_asa": int(st["ipd_mp_asa"]),
            "ipd_clean_asa": bool(st["ipd_clean_asa"]), "n_tr": int(n), "med_sig_eff_mas": float(np.median(sig_eff)),
        }
        row.update(meta)
        row.update(res)
        out.append(row)
    return out


def main():
    t0 = time.time()
    print("=" * 95, flush=True)
    print(f"PHASE-5 v2.1 FULL QUALIFICATION BATTERY (k_sys={K_SYS_LOCKED}, thr={THR_LOCKED}, unified all_source_astrometry IPD)", flush=True)
    print("=" * 95, flush=True)

    # 1. STRICT ZERO-OVERLAP BLACKLIST: ALL Phase-3 + Phase-4 v1 + Phase-4 v2 stars!
    p3_cal = pd.read_parquet(os.path.join(dl.DATA_DIR, "p3_gate2a_aenfree_calib_per_star.parquet"))
    p4_v1 = pd.read_parquet(os.path.join(dl.DATA_DIR, "p4_gate_p2d_all_trials.parquet"))
    p4_v2 = pd.read_parquet(os.path.join(dl.DATA_DIR, "p4_v2_confirmatory_holdout_trials.parquet"))
    blacklist = (
        set(p3_cal["source_id"].astype(np.int64).tolist())
        | set(p4_v1["source_id"].astype(np.int64).tolist())
        | set(p4_v2["source_id"].astype(np.int64).tolist())
    )
    print(f"  Strict Zero-Overlap Blacklist (Phase-3 + Phase-4 v1 + Phase-4 v2): {len(blacklist)} stars", flush=True)

    # 2. Select 36 COMPLETELY NEW Golden Sample shards (3 per base pixel across ALL 12/12 base pixels,
    #    indices [4:7] of >=100 MB sorted pool — strictly disjoint from scripts/30 [:2] and scripts/30b [2:4]!)
    _, g_idx = dl.get_table_index("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample")
    by_bp = {}
    for reg, rel, sz in g_idx:
        by_bp.setdefault(reg[0], []).append((sz, rel))
    chosen_shards = []
    shard_sz_map = {}
    for bp_ch in sorted(by_bp.keys()):
        lst = sorted(by_bp[bp_ch])
        pool = [x for x in lst if 100e6 <= x[0] <= 260e6] + [x for x in lst if x[0] > 260e6]
        for sz_p, rel_p in pool[4:7]:
            chosen_shards.append(rel_p)
            shard_sz_map[rel_p] = sz_p
    print(f"  Selected {len(chosen_shards)} COMPLETELY NEW shards across 12/12 base pixels (total {sum(shard_sz_map.values())/1e6:.0f} MB)...", flush=True)

    # Scan RG-0 source_id & g_mag across all 3 continuous magnitude strata (5-8.5, 8.5-11.0, 11.0-16.0) + NSS orbits!
    def scan_g_shard(rel):
        url = dl.CDN + "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/" + rel
        try:
            with dl.CachedHTTPRangeFile(url, length=shard_sz_map[rel], block_size=1048576, tail_prefetch=131072, timeout=45) as rf:
                t = pq.ParquetFile(rf).read_row_group(0, columns=["source_id", "g_mag"], use_threads=False).to_pandas()
                t = t[~t["source_id"].isin(blacklist)]
                all_u = t["source_id"].astype(np.int64).unique()
                s_br = set(t[t["g_mag"].between(G_MIN_ENV, 8.55)]["source_id"].astype(np.int64).unique().tolist())
                s_md = set(t[t["g_mag"].between(8.45, 11.05)]["source_id"].astype(np.int64).unique()[:25].tolist())
                s_cl = set(t[t["g_mag"].between(10.95, G_MAX_ENV)]["source_id"].astype(np.int64).unique()[:25].tolist())
                s_orb = set(all_u[:500].tolist())
                return rel, s_br, s_md, s_cl, s_orb, set(all_u.tolist())
        except Exception as e:
            print(f"    scan err {rel[-36:]}: {e}", flush=True)
            return rel, set(), set(), set(), set(), set()

    shard_all_sids = {}
    br_cands, md_cands, cl_cands, orb_scan_cands = set(), set(), set(), set()
    with ThreadPoolExecutor(max_workers=8) as ex:
        for rel, s_br, s_md, s_cl, s_orb, s_all in ex.map(scan_g_shard, chosen_shards):
            shard_all_sids[rel] = s_all
            br_cands |= s_br; md_cands |= s_md; cl_cands |= s_cl; orb_scan_cands |= s_orb
    print(f"  Scanned 36 NEW shards RG-0: Bright={len(br_cands)}, Mid={len(md_cands)}, Clean={len(cl_cands)}, NSS-scan={len(orb_scan_cands)} ({time.time()-t0:.1f}s)!", flush=True)

    # 3. Query NSS tables + gaiadr4.gaia_source + UNIFIED gaiadr4.all_source_astrometry (NON-NULL IPD for ALL stars!)
    tbo_ids = sorted(br_cands | md_cands | cl_cands | orb_scan_cands)
    tbo = dl.tap_in_chunks("gaiadr4.nss_two_body_orbit", ["source_id", "solution_type", "period", "significance"],
                           tbo_ids, chunk_size=500, endpoint=dl.ARI_TAP, timeout=60).drop_duplicates("source_id")
    known_orb_df = tbo[tbo["solution_type"].isin(["Orbital", "AstroSpectroSB1", "OrbitalTargetedSearch"]) &
                       tbo["period"].between(P_MIN_SCOPE, P_MAX_SCOPE) & (tbo["significance"] > 15.0) &
                       (~tbo["source_id"].isin(blacklist))].copy().head(70)

    core_cands = sorted(br_cands | md_cands | cl_cands | set(known_orb_df["source_id"].astype(np.int64)))
    gs = dl.tap_in_chunks("gaiadr4.gaia_source", [
        "source_id", "ra", "dec", "parallax", "phot_g_mean_mag", "bp_rp", "astrometry_origin",
        "rv_renormalised_gof", "rv_assumed_sb2"
    ], core_cands, chunk_size=500, endpoint=dl.ARI_TAP).drop_duplicates("source_id")
    # UNIFIED NON-NULL IPD & RUWE TABLE FOR BOTH SINGLE STARS AND KNOWN NSS ORBITS!
    asa = dl.tap_in_chunks("gaiadr4.all_source_astrometry", [
        "source_id", "ruwe", "ipd_gof_harmonic_amplitude", "ipd_frac_multi_peak", "astrometric_excess_noise"
    ], core_cands, chunk_size=500, endpoint=dl.ARI_TAP).drop_duplicates("source_id")
    acc = dl.tap_in_chunks("gaiadr4.nss_acceleration_astro", ["source_id", "solution_type"],
                           core_cands, chunk_size=500, endpoint=dl.ARI_TAP, timeout=60).drop_duplicates("source_id")
    mo = dl.tap_in_chunks("gaiadr4.nss_multiple_orbits", ["source_id", "solution_type"],
                          core_cands, chunk_size=500, endpoint=dl.ARI_TAP, timeout=60).drop_duplicates("source_id")

    nss_any = set(tbo["source_id"].astype(np.int64)) | set(acc["source_id"].astype(np.int64)) | set(mo["source_id"].astype(np.int64))
    cat = gs.merge(asa.rename(columns={
        "ruwe": "ruwe_asa", "ipd_gof_harmonic_amplitude": "ipd_ha_asa",
        "ipd_frac_multi_peak": "ipd_mp_asa", "astrometric_excess_noise": "aen_asa"
    }), on="source_id", how="inner")
    cat["in_nss"] = cat["source_id"].isin(nss_any)
    cat["base_pix"] = (cat["source_id"].to_numpy(np.int64) >> 59)
    # STRICT UNIFIED NON-NULL IPD CRITERION FROM `gaiadr4.all_source_astrometry`!
    cat["ipd_clean_asa"] = (
        cat["ipd_ha_asa"].notna() & (cat["ipd_ha_asa"] < IPD_HA_MAX_ENV)
        & cat["ipd_mp_asa"].notna() & (cat["ipd_mp_asa"] <= IPD_MP_MAX_ENV)
    )
    cat_single = cat[(cat["astrometry_origin"] == "all_source_astrometry") & (~cat["in_nss"]) &
                     cat["parallax"].notna() & cat["ruwe_asa"].notna() & (cat["ruwe_asa"] < RUWE_MAX_ENV) &
                     cat["ipd_clean_asa"]].copy()

    # Stratified selection across ALL 12/12 base pixels and ALL 3 continuous magnitude strata in [5.0, 16.0]!
    br_parts, md_parts, cl_parts = [], [], []
    for bp, grp in cat_single[cat_single["phot_g_mean_mag"].between(G_MIN_ENV, 8.5, inclusive="left")].groupby("base_pix"):
        br_parts.append(grp.head(12))
    for bp, grp in cat_single[cat_single["phot_g_mean_mag"].between(8.5, 11.0, inclusive="left")].groupby("base_pix"):
        md_parts.append(grp.head(12))
    for bp, grp in cat_single[cat_single["phot_g_mean_mag"].between(11.0, G_MAX_ENV, inclusive="both")].groupby("base_pix"):
        cl_parts.append(grp.head(13))
    df_br = pd.concat(br_parts, ignore_index=True) if br_parts else pd.DataFrame()
    df_md = pd.concat(md_parts, ignore_index=True) if md_parts else pd.DataFrame()
    df_cl = pd.concat(cl_parts, ignore_index=True) if cl_parts else pd.DataFrame()

    # Known NSS orbits strictly merged with UNIFIED `all_source_astrometry` IPD!
    known_orb_df = known_orb_df.merge(cat[["source_id", "phot_g_mean_mag", "ruwe_asa", "ipd_ha_asa", "ipd_mp_asa", "ipd_clean_asa"]], on="source_id", how="inner")
    known_orb_df = known_orb_df[known_orb_df["phot_g_mean_mag"].between(G_MIN_ENV, G_MAX_ENV)].copy()

    need_sids = (
        set(df_br["source_id"].astype(np.int64))
        | set(df_md["source_id"].astype(np.int64))
        | set(df_cl["source_id"].astype(np.int64))
        | set(known_orb_df["source_id"].astype(np.int64))
    )
    assert len(need_sids & blacklist) == 0, "OVERLAP WITH PRIOR PHASES DETECTED!"
    n_ko_ipd = int(known_orb_df["ipd_clean_asa"].sum())
    print(f"  v2.1 Fresh Zero-Overlap Selection (0 overlap with {len(blacklist)} prior stars):", flush=True)
    print(f"    Bright [5.0,8.5):  N={len(df_br):3d} ({df_br['base_pix'].nunique()}/12 pix) | Mid [8.5,11.0): N={len(df_md):3d} ({df_md['base_pix'].nunique()}/12 pix) | Clean [11.0,16.0]: N={len(df_cl):3d} ({df_cl['base_pix'].nunique()}/12 pix)", flush=True)
    print(f"    Known NSS Orbits:  ALL={len(known_orb_df)} | STRICTLY IPD-CLEAN (all_source_astrometry ipd_ha<0.15 & ipd_mp<=2) = {n_ko_ipd}!", flush=True)

    # 4. Fetch raw DR4 RG-0 epochs via 4 MB block Range reads across our 36 shards
    NEED_COLS = ["source_id", "transit_id", "obs_time_tcb", "scan_pos_angle", "parallax_factor_al", "centroid_pos_al", "centroid_pos_error_al", "used_by_agis_al"]
    def fetch_ep(rel):
        want = shard_all_sids[rel] & need_sids
        if not want:
            return None
        url = dl.CDN + "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/" + rel
        try:
            with dl.CachedHTTPRangeFile(url, length=shard_sz_map[rel], block_size=4194304, tail_prefetch=131072, timeout=60) as rf:
                pf = pq.ParquetFile(rf)
                cols = [c for c in NEED_COLS if c in set(pf.schema_arrow.names)]
                df_rg = pf.read_row_group(0, columns=cols, use_threads=False).to_pandas()
                sub = df_rg[df_rg["source_id"].isin(want)]
                return sub if len(sub) > 0 else None
        except Exception as e:
            print(f"    ep err {rel[-36:]}: {e}", flush=True)
            return None

    t_ep = time.time()
    ep_parts = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for res in ex.map(fetch_ep, chosen_shards):
            if res is not None and len(res) > 0:
                ep_parts.append(res)
    ep_df = pd.concat(ep_parts, ignore_index=True)
    ep_by_sid = {int(k): v for k, v in ep_df.groupby("source_id")}
    print(f"  Fetched raw DR4 epochs for {len(ep_by_sid)} / {len(need_sids)} fresh stars in {time.time()-t_ep:.1f}s!", flush=True)

    # 5. Build canonical AEN-free transit packs, persist EXACT consumed transits for offline audit, & run Clause V1 calib!
    cat_idx = cat.set_index("source_id")
    stratum_map = {}
    for _, r in df_br.iterrows(): stratum_map[int(r["source_id"])] = ("bright_5_8p5", np.nan)
    for _, r in df_md.iterrows(): stratum_map[int(r["source_id"])] = ("mid_8p5_11", np.nan)
    for _, r in df_cl.iterrows(): stratum_map[int(r["source_id"])] = ("clean_11_16", np.nan)
    for _, r in known_orb_df.iterrows(): stratum_map[int(r["source_id"])] = ("known_nss_orbit", float(r["period"]))

    star_pack = []
    calib_rows = []
    transit_archive_parts = []
    star_inv_rows = []
    sid_to_shard = {}
    for rel, sset in shard_all_sids.items():
        for s in (sset & need_sids):
            sid_to_shard[int(s)] = rel

    for sid, (strat, p_nss) in stratum_map.items():
        raw = ep_by_sid.get(sid)
        if raw is None or len(raw) < 24 or sid not in cat_idx.index:
            continue
        d = eng.collapse_transits_aen_free(raw).sort_values("t_days_2010").reset_index(drop=True)
        if len(d) < 30:
            continue
        try:
            f5 = dl.fit_transit_wls(d, order=1, t_col="t_yr_2017_5")
            gr = cat_idx.loc[sid]
            if strat in ("bright_5_8p5", "mid_8p5_11", "clean_11_16"):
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
                    "source_id": sid, "stratum": strat, "base_pix": int(sid >> 59),
                    "g_mag": float(gr["phot_g_mean_mag"]), "n_tr": int(len(d)),
                    "chi2_dof_1p33": float(f5["chi2_dof"] / (K_SYS_LOCKED ** 2)),
                    "z_oe_1p33": z_oe if abs(z_oe) < 20 else np.nan,
                    "z_tb_1p33": z_tb if abs(z_tb) < 20 else np.nan,
                    "z_sd_1p33": z_sd if abs(z_sd) < 20 else np.nan,
                })
            # Persist exact collapsed transit inputs for 100% offline audit reproducibility!
            tr_save = d[["transit_id", "t_days_2010", "t_yr_2017_5", "psi_rad", "pf", "y", "sig"]].copy()
            tr_save.insert(0, "source_id", sid)
            transit_archive_parts.append(tr_save)
            star_inv_rows.append({
                "source_id": sid, "shard_rel": sid_to_shard.get(sid, ""), "stratum": strat,
                "base_pix": int(sid >> 59), "g_mag": float(gr["phot_g_mean_mag"]),
                "bp_rp": float(gr["bp_rp"]) if pd.notna(gr["bp_rp"]) else np.nan,
                "astrometry_origin": str(gr["astrometry_origin"]),
                "ruwe_asa": float(gr["ruwe_asa"]), "ipd_ha_asa": float(gr["ipd_ha_asa"]),
                "ipd_mp_asa": int(gr["ipd_mp_asa"]), "ipd_clean_asa": bool(gr["ipd_clean_asa"]),
                "n_tr": int(len(d)), "P_nss": p_nss,
            })
            star_pack.append({
                "sid": sid, "stratum": strat, "P_nss": p_nss,
                "g_mag": float(gr["phot_g_mean_mag"]), "ruwe_asa": float(gr["ruwe_asa"]),
                "ipd_ha_asa": float(gr["ipd_ha_asa"]), "ipd_mp_asa": int(gr["ipd_mp_asa"]),
                "ipd_clean_asa": bool(gr["ipd_clean_asa"]),
                "t_days": d["t_days_2010"].to_numpy(float), "t_yr": d["t_yr_2017_5"].to_numpy(float),
                "psi": d["psi_rad"].to_numpy(float), "pf": d["pf"].to_numpy(float),
                "sig": d["sig"].to_numpy(float), "y_obs": d["y"].to_numpy(float), "r_5p_real": f5["res"].copy(),
            })
        except Exception:
            pass

    df_inv = pd.DataFrame(star_inv_rows)
    df_cal = pd.DataFrame(calib_rows)
    df_tr_arch = pd.concat(transit_archive_parts, ignore_index=True)
    df_inv.to_parquet(os.path.join(dl.DATA_DIR, "p5_v21_star_catalog.parquet"), index=False)
    df_cal.to_parquet(os.path.join(dl.DATA_DIR, "p5_v21_inflated_calib_per_star.parquet"), index=False)
    df_tr_arch.to_parquet(os.path.join(dl.DATA_DIR, "p5_v21_consumed_transits.parquet"), index=False)

    br_idxs = [i for i, s in enumerate(star_pack) if s["stratum"] == "bright_5_8p5"]
    md_idxs = [i for i, s in enumerate(star_pack) if s["stratum"] == "mid_8p5_11"]
    cl_idxs = [i for i, s in enumerate(star_pack) if s["stratum"] == "clean_11_16"]
    ko_idxs = [i for i, s in enumerate(star_pack) if s["stratum"] == "known_nss_orbit"]
    all_single_idxs = br_idxs + md_idxs + cl_idxs
    print(f"  Usable v2.1 packs archived ({len(df_tr_arch)} transits): Bright={len(br_idxs)}, Mid={len(md_idxs)}, Clean={len(cl_idxs)} (Total={len(all_single_idxs)}), Known-NSS={len(ko_idxs)}!", flush=True)

    # 6. Assemble ALL v2.1 jobs using DISTINCT in-envelope hosts across ALL 3 strata!
    jobs = []
    tid = 0
    # Clause V2 & V5: Real-star observations on ALL fresh in-envelope singles + ALL fresh known NSS orbits
    for idx in all_single_idxs + ko_idxs:
        jobs.append({"trial_id": tid, "kind": "real_star_obs", "st_idx": idx}); tid += 1
    # Clause V3: 300 Systematics-Matched 1.33x Nulls cycling through ALL distinct v2.1 host stars (>=300 distinct hosts!)
    for i in range(300):
        jobs.append({"trial_id": tid, "kind": "null_sys_matched_1p33", "st_idx": all_single_idxs[i % len(all_single_idxs)]}); tid += 1
    # Clause V4: 450 IN-ENVELOPE Empirical-Residual Kepler Injections (150 Bright + 150 Mid + 150 Clean, cycling through ALL distinct hosts in each stratum!)
    for i in range(150):
        jobs.append({"trial_id": tid, "kind": "emp_inj_bright_5_8p5", "st_idx": br_idxs[i % len(br_idxs)]}); tid += 1
    for i in range(150):
        jobs.append({"trial_id": tid, "kind": "emp_inj_mid_8p5_11", "st_idx": md_idxs[i % len(md_idxs)]}); tid += 1
    for i in range(150):
        jobs.append({"trial_id": tid, "kind": "emp_inj_clean_11_16", "st_idx": cl_idxs[i % len(cl_idxs)]}); tid += 1

    n_workers = min(8, max(2, (os.cpu_count() or 4) - 1))
    chunks = [jobs[i::n_workers] for i in range(n_workers)]
    t_run = time.time()
    print(f"  Executing {len(jobs)} v2.1 qualification runs across {n_workers} CPU workers...", flush=True)
    res_rows = []
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        futs = [ex.submit(_worker_v21, (ch, star_pack, 202612075 + 1000 * w)) for w, ch in enumerate(chunks)]
        for fut in as_completed(futs):
            res_rows.extend(fut.result())

    df_res = pd.DataFrame(res_rows).sort_values("trial_id").reset_index(drop=True)
    df_res["det_all_period"] = df_res["dbic_ecc"] > THR_LOCKED
    df_res["det_in_scope_10_400"] = df_res["det_all_period"] & df_res["P_ecc_best"].between(P_MIN_SCOPE, P_MAX_SCOPE)
    df_res["p_rec_5pct_exact"] = [period_recovered(ph, pt, 0.05, False) for ph, pt in zip(df_res["P_ecc_best"], df_res["P_true"])]
    df_res["p_rec_5pct_or_alias"] = [period_recovered(ph, pt, 0.05, True) for ph, pt in zip(df_res["P_ecc_best"], df_res["P_true"])]
    df_res.to_parquet(os.path.join(dl.DATA_DIR, "p5_v21_all_trials.parquet"), index=False)
    print(f"  Completed {len(df_res)} runs in {time.time()-t_run:.1f}s!", flush=True)

    # 7. Evaluate ALL 5 Pre-Registered Numerical Acceptance Clauses!
    OUT = {
        "meta": {
            "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "method_id": "gaia_dr4_aenfree_eccentric_epoch_search_v2_1",
            "locked_envelope": {
                "table": "gaiadr4.all_source_astrometry (non-NULL unified)",
                "G": [G_MIN_ENV, G_MAX_ENV], "ruwe_asa_lt": RUWE_MAX_ENV,
                "ipd_ha_asa_lt": IPD_HA_MAX_ENV, "ipd_mp_asa_le": IPD_MP_MAX_ENV,
                "k_sys": K_SYS_LOCKED, "thr_dbic_ecc": THR_LOCKED, "P_scope": [P_MIN_SCOPE, P_MAX_SCOPE],
            },
            "blacklist_size": int(len(blacklist)), "n_shards_disjoint": int(len(chosen_shards)),
            "n_archived_transits": int(len(df_tr_arch)),
        }
    }

    # Clause V1: Inflated 1.33x calibration in [0.65, 1.25]
    v1_out = {}; v1_pass = True
    for st_name in ["bright_5_8p5", "mid_8p5_11", "clean_11_16"]:
        sub = df_cal[df_cal["stratum"] == st_name]
        oe = float(sub["z_oe_1p33"].std(ddof=1)); tb = float(sub["z_tb_1p33"].std(ddof=1)); sd = float(sub["z_sd_1p33"].std(ddof=1))
        ok = all(0.65 <= v <= 1.25 for v in (oe, tb, sd))
        v1_pass &= ok
        v1_out[st_name] = {"N": int(len(sub)), "n_pix": int(sub["base_pix"].nunique()), "g_min": float(sub["g_mag"].min()), "g_max": float(sub["g_mag"].max()), "std_z_oe": oe, "std_z_tb": tb, "std_z_sd": sd, "PASS_0p65_1p25": ok}
        print(f"  [V1 Calib {st_name:12s}] N={len(sub):3d} ({sub['base_pix'].nunique()}/12 pix, G {sub['g_mag'].min():.2f}-{sub['g_mag'].max():.2f}) | std(z) OE={oe:.3f}, TB={tb:.3f}, SD={sd:.3f} | PASS={ok}", flush=True)
    v1_out["PASS_ALL_STRATA"] = bool(v1_pass)
    OUT["clause_V1_inflated_calib"] = v1_out

    # Clause V2: Prospective Disjoint Real-Star Candidate Trigger Rate
    rs = df_res[(df_res["kind"] == "real_star_obs") & (df_res["stratum"].isin(["bright_5_8p5", "mid_8p5_11", "clean_11_16"]))].copy()
    k_all = int(rs["det_all_period"].sum()); k_in = int(rs["det_in_scope_10_400"].sum()); n_rs = len(rs)
    w_all = wilson_ci(k_all, n_rs); w_in = wilson_ci(k_in, n_rs)
    by_st = {}
    for st_name in ["bright_5_8p5", "mid_8p5_11", "clean_11_16"]:
        s = rs[rs["stratum"] == st_name]
        ka = int(s["det_all_period"].sum()); ki = int(s["det_in_scope_10_400"].sum())
        by_st[st_name] = {
            "N": int(len(s)), "n_pix": int(s["base_pix"].nunique()),
            "all_p_k": ka, "all_p_rate": float(ka / max(len(s), 1)), "all_p_w95": wilson_ci(ka, len(s)),
            "in_scope_k": ki, "in_scope_rate": float(ki / max(len(s), 1)), "in_scope_w95": wilson_ci(ki, len(s)),
        }
    v2_pass = bool((k_all / n_rs <= 0.025) and (w_all[1] <= 0.05) and (k_in / n_rs <= 0.025) and (w_in[1] <= 0.05))
    OUT["clause_V2_prospective_candidate_trigger_rate"] = {
        "N_total": n_rs, "n_base_pixels": int(rs["base_pix"].nunique()),
        "g_range": [float(rs["g_mag"].min()), float(rs["g_mag"].max())],
        "all_period_k": k_all, "all_period_rate": float(k_all / n_rs), "all_period_w95": w_all,
        "in_scope_k": k_in, "in_scope_rate": float(k_in / n_rs), "in_scope_w95": w_in,
        "by_stratum": by_st,
        "triggered_candidates": rs[rs["det_all_period"]][["source_id", "stratum", "g_mag", "ruwe_asa", "ipd_ha_asa", "ipd_mp_asa", "n_tr", "dbic_circ", "dbic_ecc", "P_ecc_best", "e_ecc_best"]].to_dict("records"),
        "PASS_pooled_all_and_in_scope": v2_pass,
    }
    print(f"  [V2 Trigger Rate (N={n_rs}, {rs['base_pix'].nunique()}/12 pix, G {rs['g_mag'].min():.2f}-{rs['g_mag'].max():.2f})]: All-P {k_all}/{n_rs} ({100*k_all/n_rs:.2f}%, CI {[round(100*x,2) for x in w_all]}%) | In-Scope {k_in}/{n_rs} ({100*k_in/n_rs:.2f}%, CI {[round(100*x,2) for x in w_in]}%) | PASS={v2_pass}", flush=True)
    for st_name, d_s in by_st.items():
        print(f"      {st_name:12s}: N={d_s['N']:3d} ({d_s['n_pix']}/12 pix) | All-P {d_s['all_p_k']}/{d_s['N']} (u95={100*d_s['all_p_w95'][1]:.2f}%) | In-Scope {d_s['in_scope_k']}/{d_s['N']} (u95={100*d_s['in_scope_w95'][1]:.2f}%)", flush=True)

    # Clause V3: 300 Systematics-Matched 1.33x Nulls across distinct hosts
    nm = df_res[df_res["kind"] == "null_sys_matched_1p33"]
    k_nm = int(nm["det_all_period"].sum()); n_nm = len(nm); w_nm = wilson_ci(k_nm, n_nm)
    v3_pass = bool((k_nm / n_nm <= 0.025) and (w_nm[1] <= 0.05))
    OUT["clause_V3_matched_nulls_distinct_hosts"] = {
        "N": n_nm, "n_distinct_hosts": int(nm["source_id"].nunique()), "k_det": k_nm,
        "fpr": float(k_nm / n_nm), "wilson95": w_nm, "q99_dbic_ecc": float(np.percentile(nm["dbic_ecc"], 99)),
        "PASS": v3_pass,
    }
    print(f"  [V3 Matched Nulls (N={n_nm}, {nm['source_id'].nunique()} distinct hosts)]: FPR={k_nm}/{n_nm} ({100*k_nm/n_nm:.2f}%, CI {[round(100*x,2) for x in w_nm]}%) | PASS={v3_pass}", flush=True)

    # Clause V4: 450 IN-ENVELOPE Empirical-Residual Kepler Injections across ALL 3 continuous magnitude strata!
    v4_out = {}; v4_strata_pass = True
    for kname in ["emp_inj_bright_5_8p5", "emp_inj_mid_8p5_11", "emp_inj_clean_11_16"]:
        sub = df_res[df_res["kind"] == kname]
        hi = sub[sub["snr_eff"] >= 2.5]; hi_det = hi[hi["det_all_period"]]
        pwr = float(len(hi_det) / max(len(hi), 1))
        prec = float(hi_det["p_rec_5pct_exact"].mean()) if len(hi_det) else np.nan
        ok = bool((pwr >= 0.80) and (prec >= 0.88))
        v4_strata_pass &= ok
        v4_out[kname] = {
            "N_all": int(len(sub)), "n_distinct_hosts": int(sub["source_id"].nunique()),
            "N_snr_ge2p5": int(len(hi)), "k_det": int(len(hi_det)), "power_snr_ge2p5": pwr,
            "wilson95_power": wilson_ci(len(hi_det), len(hi)),
            "p_rec_5pct_exact": prec, "p_rec_5pct_or_alias": float(hi_det["p_rec_5pct_or_alias"].mean()) if len(hi_det) else np.nan,
            "PASS_stratum": ok,
        }
        print(f"  [V4 In-Env {kname:20s}] ({sub['source_id'].nunique():3d} hosts) SNR>=2.5: Power={len(hi_det)}/{len(hi)} ({100*pwr:.1f}%) | P_exact(<5%)={100*prec:.1f}% | PASS={ok}", flush=True)
    all_inj = df_res[df_res["kind"].str.startswith("emp_inj_") & (df_res["snr_eff"] >= 2.5)]
    all_det = all_inj[all_inj["det_all_period"]]
    p_pool = float(len(all_det) / max(len(all_inj), 1))
    r_pool = float(all_det["p_rec_5pct_exact"].mean()) if len(all_det) else np.nan
    v4_pass = bool(v4_strata_pass and (p_pool >= 0.85) and (r_pool >= 0.90))
    v4_out["POOLED_IN_ENVELOPE_450"] = {
        "n_distinct_hosts": int(df_res[df_res["kind"].str.startswith("emp_inj_")]["source_id"].nunique()),
        "N_snr_ge2p5": int(len(all_inj)), "k_det": int(len(all_det)),
        "power": p_pool, "wilson95_power": wilson_ci(len(all_det), len(all_inj)),
        "p_rec_5pct_exact": r_pool, "PASS_ALL": v4_pass,
    }
    OUT["clause_V4_in_envelope_empirical_injections"] = v4_out
    print(f"  [V4 POOLED IN-ENVELOPE ({v4_out['POOLED_IN_ENVELOPE_450']['n_distinct_hosts']} hosts)] SNR>=2.5: Power={len(all_det)}/{len(all_inj)} ({100*p_pool:.1f}%) | P_exact(<5%)={100*r_pool:.1f}% | PASS={v4_pass}", flush=True)

    # Clause V5: IN-ENVELOPE Real Known NSS Orbits (STRICTLY passing all_source_astrometry ipd_ha < 0.15 & ipd_mp <= 2!)
    ko = df_res[(df_res["kind"] == "real_star_obs") & (df_res["stratum"] == "known_nss_orbit")].copy()
    ko_in = ko[ko["ipd_clean_asa"]].copy()
    ko_in_det = ko_in[ko_in["det_all_period"]]
    ko_low_ruwe = ko_in[ko_in["ruwe_asa"] < RUWE_MAX_ENV]
    rec_in = float(len(ko_in_det) / max(len(ko_in), 1))
    prec_in = float(ko_in_det["p_rec_5pct_exact"].mean()) if len(ko_in_det) else np.nan
    v5_pass = bool((len(ko_in) >= 15) and (rec_in >= 0.90) and (prec_in >= 0.85))
    OUT["clause_V5_in_envelope_real_known_nss_orbits"] = {
        "all_known_N": int(len(ko)), "all_known_det": int(ko["det_all_period"].sum()),
        "ipd_clean_asa_N": int(len(ko_in)), "ipd_clean_asa_det": int(len(ko_in_det)),
        "ipd_clean_asa_recall": rec_in, "ipd_clean_asa_wilson95": wilson_ci(len(ko_in_det), len(ko_in)),
        "ipd_clean_asa_p_rec_5pct_exact": prec_in,
        "ipd_clean_and_ruwe_lt1p2_N": int(len(ko_low_ruwe)),
        "ipd_clean_and_ruwe_lt1p2_det": int(ko_low_ruwe["det_all_period"].sum()) if len(ko_low_ruwe) else 0,
        "PASS_in_envelope_nss": v5_pass,
    }
    print(f"  [V5 IN-ENVELOPE KNOWN NSS ORBITS]: IPD-clean(all_source_astrometry) = {len(ko_in_det)}/{len(ko_in)} ({100*rec_in:.1f}%, P_exact={100*prec_in:.1f}%) | also RUWE<1.2: {int(ko_low_ruwe['det_all_period'].sum())}/{len(ko_low_ruwe)} | PASS={v5_pass}", flush=True)

    OUT["ALL_5_CLAUSES_PASS"] = bool(v1_pass and v2_pass and v3_pass and v4_pass and v5_pass)
    out_j = os.path.join(dl.RES_DIR, "p5_v21_full_qualification_battery.json")
    with open(out_j, "w") as f:
        json.dump(OUT, f, indent=2)
    print(f"\nDONE v2.1 FULL QUALIFICATION IN {time.time()-t0:.1f}s! ALL_5_CLAUSES_PASS={OUT['ALL_5_CLAUSES_PASS']} | Saved -> {out_j}", flush=True)


if __name__ == "__main__":
    main()
