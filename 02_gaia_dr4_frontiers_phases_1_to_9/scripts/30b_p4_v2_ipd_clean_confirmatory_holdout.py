"""
Phase-4 Prospective Confirmatory Holdout (PRE-COMMITTED TO GIT BEFORE EXECUTION!):
  Confirmatory Validation of `gaia_dr4_aenfree_eccentric_epoch_search_v2`
  Motivation: Phase-4 v1 (`scripts/30`, untouched!) passed 4/5 Gate P2-D clauses (1.33x calibration,
    5/300=1.67% matched nulls, 21/21=100% blind known-NSS orbits, 99.4% empirical-residual power &
    94.3% exact <5% P recovery), while Clause 3 real-star FPR on RUWE<1.2 stars without IPD filtering
    was 9/295 (3.05%, FAIL). Forensic inspection revealed 9/9 triggered stars had ipd_gof_harmonic_amplitude >= 0.175
    (unresolved blends, G=3.39 convective giant kap Ser, BP-RP=7.18 LPV).
  To avoid ANY post-hoc circularity, this script tests the refined v2 applicability envelope:
    - 5.0 <= G <= 16.0, RUWE < 1.20, ipd_gof_harmonic_amplitude < 0.15, ipd_frac_multi_peak <= 2
    - Locked parameters: k_sys = 1.33, thr_dbic_ecc = 10.0, operational period scope P in [10, 400 d]
  on a 100% BRAND-NEW, ZERO-OVERLAP 3rd DISJOINT REAL-STAR HOLDOUT:
    - Explicitly blacklists ALL 238 Phase-3 stars AND ALL 316 Phase-4 v1 stars (554 blacklisted stars!)
    - Selects 24 COMPLETELY NEW Golden Sample shards across ALL 12/12 base pixels (disjoint from scripts/30!)
    - Evaluates:
      (A) Fresh confirmatory real-star empirical FPR (N >= 250: >=200 clean G 9-16 + >=50 bright 5 <= G < 8.5, 12/12 pix)
          PRE-REGISTERED PASS: all-period raw FPR <= 2.5% AND upper-95% Wilson CI <= 5.0% (also reports in-scope [10,400d]!)
      (B) Fresh confirmatory blind known-NSS orbit recall (reporting BOTH ALL known orbits AND IPD-clean subset,
          verifying that the IPD-clean envelope preserves real astrometric orbit recall!)
  Persists ALL per-star trials to `data/p4_v2_confirmatory_holdout_trials.parquet`!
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

# LOCKED v2 OPERATING CONSTANTS & APPLICABILITY ENVELOPE (FROZEN IN GIT BEFORE EXECUTION!)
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


def _worker_v2(args):
    jobs, star_pack = args
    out = []
    for item in jobs:
        st = star_pack[item["st_idx"]]
        sig_eff = K_SYS_LOCKED * st["sig"]
        res = eng.production_eccentric_orbit_search(
            st["t_days"], st["t_yr"], st["psi"], st["pf"], st["y_obs"], sig_eff, order_base=2, top_k=5
        )
        row = {
            "trial_id": item["trial_id"], "source_id": int(st["sid"]), "base_pix": int(int(st["sid"]) >> 59),
            "regime": st["regime"], "g_mag": float(st["g_mag"]), "ruwe": float(st["ruwe"]),
            "ipd_ha": float(st["ipd_ha"]), "ipd_mp": int(st["ipd_mp"]), "ipd_clean": bool(st["ipd_clean"]),
            "n_tr": int(len(st["t_days"])), "P_true": float(st["P_nss"]),
        }
        row.update(res)
        out.append(row)
    return out


def main():
    t0 = time.time()
    print("=" * 95, flush=True)
    print(f"PHASE-4 PROSPECTIVE CONFIRMATORY HOLDOUT: v2 IPD-CLEAN ENVELOPE (k_sys={K_SYS_LOCKED}, thr={THR_LOCKED}, ipd_ha<{IPD_HA_MAX_ENV}, ipd_mp<={IPD_MP_MAX_ENV})", flush=True)
    print("=" * 95, flush=True)

    # 1. STRICT ZERO-OVERLAP BLACKLIST: ALL Phase-3 stars + ALL Phase-4 v1 stars!
    p3_cal = pd.read_parquet(os.path.join(dl.DATA_DIR, "p3_gate2a_aenfree_calib_per_star.parquet"))
    p4_v1 = pd.read_parquet(os.path.join(dl.DATA_DIR, "p4_gate_p2d_all_trials.parquet"))
    blacklist = set(p3_cal["source_id"].astype(np.int64).tolist()) | set(p4_v1["source_id"].astype(np.int64).tolist())
    print(f"  Strict Zero-Overlap Blacklist (Phase-3 + Phase-4 v1): {len(blacklist)} stars", flush=True)

    # 2. Pick 24 COMPLETELY NEW Golden Sample shards (indices [2:4] of 100-260 MB per base pixel, strictly disjoint from scripts/30's [:2]!)
    _, g_idx = dl.get_table_index("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample")
    by_bp = {}
    for reg, rel, sz in g_idx:
        by_bp.setdefault(reg[0], []).append((sz, rel))
    chosen_shards = []
    shard_sz_map = {}
    for bp_ch in sorted(by_bp.keys()):
        lst = sorted(by_bp[bp_ch])
        mid_sz = [x for x in lst if 100e6 <= x[0] <= 260e6]
        # scripts/30 took mid_sz[:2]; we take mid_sz[2:4] (or fallback indices [2:4] of >=100MB)!
        pool = mid_sz + [x for x in lst if x[0] > 260e6]
        picks = pool[2:4]
        for sz_p, rel_p in picks:
            chosen_shards.append(rel_p)
            shard_sz_map[rel_p] = sz_p
    print(f"  Selected {len(chosen_shards)} COMPLETELY NEW sky-uniform shards across 12/12 base pixels (total {sum(shard_sz_map.values())/1e6:.0f} MB)...", flush=True)

    # Scan RG-0 source_id & g_mag (~10s!)
    def scan_g_shard(rel):
        url = dl.CDN + "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/" + rel
        try:
            with dl.CachedHTTPRangeFile(url, length=shard_sz_map[rel], block_size=1048576, tail_prefetch=131072) as rf:
                t = pq.ParquetFile(rf).read_row_group(0, columns=["source_id", "g_mag"], use_threads=False).to_pandas()
                t = t[~t["source_id"].isin(blacklist)]
                all_u = t["source_id"].astype(np.int64).unique()
                sb = set(t[t["g_mag"].between(G_MIN_ENV, 8.6)]["source_id"].astype(np.int64).unique().tolist())
                sc = set(t[t["g_mag"].between(9.0, G_MAX_ENV)]["source_id"].astype(np.int64).unique()[:50].tolist())
                s_orb = set(all_u[:350].tolist())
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
    print(f"  Scanned 24 NEW shards RG-0: {len(bright_cands)} bright (5-8.6), {len(clean_cands)} clean (9-16), {len(orb_scan_cands)} NSS-scan IDs ({time.time()-t0:.1f}s)!", flush=True)

    # 3. Query NSS + GaiaSource WITH pre-registered IPD envelope columns!
    tbo_ids = sorted(bright_cands | clean_cands | orb_scan_cands)
    tbo = dl.tap_in_chunks("gaiadr4.nss_two_body_orbit", ["source_id", "solution_type", "period", "significance"],
                           tbo_ids, chunk_size=500, endpoint=dl.ARI_TAP, timeout=60).drop_duplicates("source_id")
    known_orb_df = tbo[tbo["solution_type"].isin(["Orbital", "AstroSpectroSB1", "OrbitalTargetedSearch"]) &
                       tbo["period"].between(P_MIN_SCOPE, P_MAX_SCOPE) & (tbo["significance"] > 15.0) &
                       (~tbo["source_id"].isin(blacklist))].copy().head(50)

    core_cands = sorted(bright_cands | clean_cands | set(known_orb_df["source_id"].astype(np.int64)))
    gs = dl.tap_in_chunks("gaiadr4.gaia_source", [
        "source_id", "parallax", "phot_g_mean_mag", "bp_rp", "ruwe", "astrometry_origin",
        "ipd_gof_harmonic_amplitude", "ipd_frac_multi_peak", "rv_renormalised_gof", "rv_assumed_sb2"
    ], core_cands, chunk_size=500, endpoint=dl.ARI_TAP).drop_duplicates("source_id")
    acc = dl.tap_in_chunks("gaiadr4.nss_acceleration_astro", ["source_id", "solution_type"],
                           core_cands, chunk_size=500, endpoint=dl.ARI_TAP, timeout=60).drop_duplicates("source_id")
    mo = dl.tap_in_chunks("gaiadr4.nss_multiple_orbits", ["source_id", "solution_type"],
                          core_cands, chunk_size=500, endpoint=dl.ARI_TAP, timeout=60).drop_duplicates("source_id")

    nss_any = set(tbo["source_id"].astype(np.int64)) | set(acc["source_id"].astype(np.int64)) | set(mo["source_id"].astype(np.int64))
    gs["in_nss"] = gs["source_id"].isin(nss_any)
    gs["base_pix"] = (gs["source_id"].to_numpy(np.int64) >> 59)
    gs["ipd_clean"] = (gs["ipd_gof_harmonic_amplitude"].fillna(99.0) < IPD_HA_MAX_ENV) & (gs["ipd_frac_multi_peak"].fillna(99) <= IPD_MP_MAX_ENV)
    gs_ok = gs[(gs["astrometry_origin"] == "all_source_astrometry") & gs["parallax"].notna()].copy()

    # Apply PRE-REGISTERED v2 IPD-clean envelope to fresh disjoint singles!
    clean_parts, bright_parts = [], []
    for bp, grp in gs_ok[(~gs_ok["in_nss"]) & (gs_ok["ruwe"] < RUWE_MAX_ENV) & gs_ok["ipd_clean"] & (gs_ok["phot_g_mean_mag"].between(9.0, G_MAX_ENV))].groupby("base_pix"):
        clean_parts.append(grp.head(20))
    for bp, grp in gs_ok[(~gs_ok["in_nss"]) & (gs_ok["ruwe"] < RUWE_MAX_ENV) & gs_ok["ipd_clean"] & (gs_ok["phot_g_mean_mag"].between(G_MIN_ENV, 8.5))].groupby("base_pix"):
        bright_parts.append(grp.head(8))
    df_clean_sel = pd.concat(clean_parts, ignore_index=True) if clean_parts else pd.DataFrame()
    df_bright_sel = pd.concat(bright_parts, ignore_index=True) if bright_parts else pd.DataFrame()
    known_orb_df = known_orb_df.merge(gs[["source_id", "phot_g_mean_mag", "ruwe", "ipd_gof_harmonic_amplitude", "ipd_frac_multi_peak", "ipd_clean"]], on="source_id", how="left")

    need_sids = set(df_clean_sel["source_id"].astype(np.int64)) | set(df_bright_sel["source_id"].astype(np.int64)) | set(known_orb_df["source_id"].astype(np.int64))
    assert len(need_sids & blacklist) == 0, "OVERLAP WITH PHASE-3 OR PHASE-4 v1 DETECTED!"
    print(f"  BRAND-NEW v2 Confirmatory Holdout (0 overlap with 554 prior stars): Clean={len(df_clean_sel)} ({df_clean_sel['base_pix'].nunique()}/12 pix), Bright={len(df_bright_sel)} ({df_bright_sel['base_pix'].nunique()}/12 pix), Known NSS Orbits={len(known_orb_df)} ({int(known_orb_df['ipd_clean'].fillna(False).sum())} IPD-clean)!", flush=True)

    # 4. Fast 4MB-block 8-col RG-0 epoch fetch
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
    with ThreadPoolExecutor(max_workers=6) as ex:
        for res in ex.map(fetch_ep, chosen_shards):
            if res is not None and len(res) > 0:
                ep_parts.append(res)
    ep_df = pd.concat(ep_parts, ignore_index=True)
    ep_by_sid = {int(k): v for k, v in ep_df.groupby("source_id")}
    print(f"  Fetched raw DR4 epochs for {len(ep_by_sid)} / {len(need_sids)} confirmatory stars in {time.time()-t_ep:.1f}s!", flush=True)

    # 5. Build transit packs & execute canonical v2 search!
    gs_idx = gs.set_index("source_id")
    reg_lookup = {}
    for _, r in df_clean_sel.iterrows(): reg_lookup[int(r["source_id"])] = ("clean_single_ipd", np.nan)
    for _, r in df_bright_sel.iterrows(): reg_lookup[int(r["source_id"])] = ("bright_single_ipd", np.nan)
    for _, r in known_orb_df.iterrows(): reg_lookup[int(r["source_id"])] = ("known_nss_orbit", float(r["period"]))

    star_pack = []
    for sid, (rlbl, pnss) in reg_lookup.items():
        raw = ep_by_sid.get(sid)
        if raw is None or len(raw) < 24 or sid not in gs_idx.index:
            continue
        d = eng.collapse_transits_aen_free(raw).sort_values("t_days_2010").reset_index(drop=True)
        if len(d) < 30:
            continue
        gr = gs_idx.loc[sid]
        star_pack.append({
            "sid": sid, "regime": rlbl, "P_nss": pnss,
            "g_mag": float(gr["phot_g_mean_mag"]), "ruwe": float(gr["ruwe"]) if pd.notna(gr["ruwe"]) else np.nan,
            "ipd_ha": float(gr["ipd_gof_harmonic_amplitude"]) if pd.notna(gr["ipd_gof_harmonic_amplitude"]) else np.nan,
            "ipd_mp": int(gr["ipd_frac_multi_peak"]) if pd.notna(gr["ipd_frac_multi_peak"]) else -1,
            "ipd_clean": bool(gr["ipd_clean"]),
            "t_days": d["t_days_2010"].to_numpy(float), "t_yr": d["t_yr_2017_5"].to_numpy(float),
            "psi": d["psi_rad"].to_numpy(float), "pf": d["pf"].to_numpy(float),
            "sig": d["sig"].to_numpy(float), "y_obs": d["y"].to_numpy(float),
        })

    jobs = [{"trial_id": i, "st_idx": i} for i in range(len(star_pack))]
    n_workers = min(8, max(2, (os.cpu_count() or 4) - 1))
    chunks = [jobs[i::n_workers] for i in range(n_workers)]
    rows = []
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for fut in as_completed([ex.submit(_worker_v2, (ch, star_pack)) for ch in chunks]):
            rows.extend(fut.result())

    df_v2 = pd.DataFrame(rows).sort_values("trial_id").reset_index(drop=True)
    df_v2["det_all_period"] = df_v2["dbic_ecc"] > THR_LOCKED
    df_v2["det_in_scope_10_400"] = df_v2["det_all_period"] & df_v2["P_ecc_best"].between(P_MIN_SCOPE, P_MAX_SCOPE)
    df_v2["p_rec_5pct_exact"] = [period_recovered(ph, pt, 0.05, False) for ph, pt in zip(df_v2["P_ecc_best"], df_v2["P_true"])]
    df_v2.to_parquet(os.path.join(dl.DATA_DIR, "p4_v2_confirmatory_holdout_trials.parquet"), index=False)

    # 6. Evaluate PRE-REGISTERED v2 Confirmatory Pass Criteria!
    sing = df_v2[df_v2["regime"].isin(["clean_single_ipd", "bright_single_ipd"])]
    sc_s = sing[sing["regime"] == "clean_single_ipd"]; sb_s = sing[sing["regime"] == "bright_single_ipd"]
    n_s = len(sing); k_all = int(sing["det_all_period"].sum()); k_in = int(sing["det_in_scope_10_400"].sum())
    w_all = wilson_ci(k_all, n_s); w_in = wilson_ci(k_in, n_s)

    ko = df_v2[df_v2["regime"] == "known_nss_orbit"]
    ko_ipd = ko[ko["ipd_clean"]]

    OUT = {
        "meta": {
            "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "method_id": "gaia_dr4_aenfree_eccentric_epoch_search_v2",
            "locked_envelope": {"G": [G_MIN_ENV, G_MAX_ENV], "ruwe_lt": RUWE_MAX_ENV, "ipd_ha_lt": IPD_HA_MAX_ENV, "ipd_mp_le": IPD_MP_MAX_ENV, "k_sys": K_SYS_LOCKED, "thr": THR_LOCKED, "P_scope": [P_MIN_SCOPE, P_MAX_SCOPE]},
            "blacklist_size": int(len(blacklist)), "zero_overlap_verified": True,
        },
        "confirmatory_real_star_fpr": {
            "N_total": n_s, "n_base_pixels": int(sing["base_pix"].nunique()),
            "clean_k_n": [int(sc_s["det_all_period"].sum()), int(len(sc_s))], "clean_in_scope_k": int(sc_s["det_in_scope_10_400"].sum()),
            "bright_k_n": [int(sb_s["det_all_period"].sum()), int(len(sb_s))], "bright_in_scope_k": int(sb_s["det_in_scope_10_400"].sum()),
            "all_period_k": k_all, "all_period_fpr": float(k_all / max(n_s, 1)), "all_period_wilson95": w_all,
            "in_scope_10_400_k": k_in, "in_scope_10_400_fpr": float(k_in / max(n_s, 1)), "in_scope_10_400_wilson95": w_in,
            "PASS_all_period_fpr_le2p5_and_u95_le5p0": bool((k_all / max(n_s, 1) <= 0.025) and (w_all[1] <= 0.05)),
            "PASS_in_scope_fpr_le2p5_and_u95_le5p0": bool((k_in / max(n_s, 1) <= 0.025) and (w_in[1] <= 0.05)),
            "triggered_stars": sing[sing["det_all_period"]][["source_id", "regime", "g_mag", "ruwe", "ipd_ha", "ipd_mp", "n_tr", "dbic_circ", "dbic_ecc", "P_ecc_best", "e_ecc_best"]].to_dict("records"),
        },
        "confirmatory_known_nss_orbits": {
            "all_N": int(len(ko)), "all_det": int(ko["det_all_period"].sum()), "all_recall": float(ko["det_all_period"].mean()) if len(ko) else np.nan,
            "all_p_rec_5pct_exact": float(ko[ko["det_all_period"]]["p_rec_5pct_exact"].mean()) if ko["det_all_period"].any() else np.nan,
            "ipd_clean_N": int(len(ko_ipd)), "ipd_clean_det": int(ko_ipd["det_all_period"].sum()),
            "ipd_clean_recall": float(ko_ipd["det_all_period"].mean()) if len(ko_ipd) else np.nan,
            "ipd_clean_p_rec_5pct_exact": float(ko_ipd[ko_ipd["det_all_period"]]["p_rec_5pct_exact"].mean()) if ko_ipd["det_all_period"].any() else np.nan,
        },
    }
    print(f"  >>> PROSPECTIVE v2 CONFIRMATORY REAL-STAR FPR (N={n_s}, {sing['base_pix'].nunique()}/12 pix, 0 overlap with 554 prior stars):", flush=True)
    print(f"      ALL-PERIOD:        {k_all}/{n_s} ({100*k_all/max(n_s,1):.2f}%, 95% CI {[round(100*x,2) for x in w_all]}%) | Clean {int(sc_s['det_all_period'].sum())}/{len(sc_s)}, Bright {int(sb_s['det_all_period'].sum())}/{len(sb_s)} -> PASS={OUT['confirmatory_real_star_fpr']['PASS_all_period_fpr_le2p5_and_u95_le5p0']}!", flush=True)
    print(f"      IN-SCOPE [10-400]: {k_in}/{n_s} ({100*k_in/max(n_s,1):.2f}%, 95% CI {[round(100*x,2) for x in w_in]}%) -> PASS={OUT['confirmatory_real_star_fpr']['PASS_in_scope_fpr_le2p5_and_u95_le5p0']}!", flush=True)
    print(f"      KNOWN NSS ORBITS:  ALL {int(ko['det_all_period'].sum())}/{len(ko)} ({100*OUT['confirmatory_known_nss_orbits']['all_recall']:.1f}%, P_exact={100*OUT['confirmatory_known_nss_orbits']['all_p_rec_5pct_exact']:.1f}%) | IPD-clean {int(ko_ipd['det_all_period'].sum())}/{len(ko_ipd)} ({100*OUT['confirmatory_known_nss_orbits']['ipd_clean_recall']:.1f}%)!", flush=True)

    out_j = os.path.join(dl.RES_DIR, "p4_v2_ipd_clean_confirmatory_holdout.json")
    with open(out_j, "w") as f:
        json.dump(OUT, f, indent=2)
    print(f"\nDONE PROSPECTIVE v2 CONFIRMATORY HOLDOUT IN {time.time()-t0:.1f}s! Saved -> {out_j}", flush=True)


if __name__ == "__main__":
    main()
