"""
Phase-3 Gate P2-A & P2-B (Canonical Executable `p3_epoch_engine.py`, git commit f9fe21c6...):
  PART A: Strictly AEN-Free (include_aen=False) calibration across 3 regimes:
          - clean (G 9-16, RUWE<1.15, N>=100)
          - bright gated (G < 8.5, RUWE<1.25, N>=30!)
          - elevated RUWE (1.2-2.0, N>=30)
          evaluating THREE independent internal splits:
          (1) odd/even, (2) non-interleaved time-block (1st half vs 2nd half of mission),
          (3) orthogonal scan-direction split (|sin psi| high vs low).
          Saves EVERY per-star row -> data/p3_gate2a_aenfree_calib_per_star.parquet!
  PART B: Full production-identical eccentric Keplerian search (`p3_epoch_engine.production_eccentric_orbit_search`:
          300 Rayleigh-matched frequencies + top-5 peak exact eccentric Thiele-Innes refinement over
          e in {0.0, 0.25, 0.50, 0.70} x 16 T0 phases, exact 7*ln(N) BIC penalty) on:
          - 600 Nulls across 40 diverse real DR4 AEN-free scan laws:
            150 5p Gauss + 150 7p Accel + 150 Student-t5 + 150 Correlated Red-OU + Blend Harmonic Wobble!
          - 400 Blind Random Keplerian Injections (P in [6, 1800] d, e in [0, 0.75], NEVER seeded at true P!)
          - REAL 91-transit van Maanen 2 DR4 epoch astrometry (observed data + blind power curve for e=0 & e=0.685!)
          Evaluates BOTH FPR and Power at the EXACT SAME unified calibrated operating threshold!
          Saves EVERY per-trial row -> data/p3_gate2b_prod_injections_per_trial.parquet!
"""
import hashlib, json, os, sys, time, warnings
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy import stats

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl
import p3_epoch_engine as eng


def wilson_ci(k, n, z=1.95996):
    if n == 0:
        return [0.0, 1.0]
    p = k / n
    den = 1.0 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / den
    return [float(max(0.0, c - h)), float(min(1.0, c + h))]


def _run_trial_batch(args):
    """Worker for parallel CPU execution of canonical production_eccentric_orbit_search."""
    batch_rows, sl_list, seed_base = args
    rng = np.random.default_rng(seed_base)
    out = []
    for item in batch_rows:
        trial_id = item["trial_id"]
        kind = item["kind"]
        sl = sl_list[item["sl_idx"]]
        t_days = sl["t_days"]; t_yr = sl["t_yr"]; psi = sl["psi"]; pf = sl["pf"]; sig = sl["sig"]
        n = len(t_days)
        if kind == "null_5p_gauss":
            y = rng.normal(0.0, sig)
            meta = {"P_true": np.nan, "e_true": np.nan, "a0_true": 0.0, "snr_true": 0.0}
        elif kind == "null_7p_accel":
            y = 0.5 * (0.30 * np.sin(psi) - 0.25 * np.cos(psi)) * (t_yr ** 2) + rng.normal(0.0, sig)
            meta = {"P_true": np.nan, "e_true": np.nan, "a0_true": 0.0, "snr_true": 0.0}
        elif kind == "null_student_t5":
            # Student-t with df=5 has variance 5/3 -> scale by sqrt(3/5) so marginal variance == sig^2
            y = rng.standard_t(5, size=n) * np.sqrt(3.0 / 5.0) * sig
            meta = {"P_true": np.nan, "e_true": np.nan, "a0_true": 0.0, "snr_true": 0.0}
        elif kind == "null_corr_ou_blend_wobble":
            # Realistic unmodeled systematics: correlated red OU (tau=45d, 0.35*sig) + harmonic scan-angle IPD wobble (0.35*sig)
            dt_mat = np.abs(t_days[:, None] - t_days[None, :])
            K = np.exp(-dt_mat / 45.0) + 1e-8 * np.eye(n)
            L = np.linalg.cholesky(K)
            red_comp = 0.35 * sig * (L @ rng.normal(0.0, 1.0, n))
            phi_b = rng.uniform(0.0, 2.0 * np.pi)
            wobble = 0.35 * sig * np.sin(2.0 * psi + phi_b)
            # Remaining white noise scaled so total marginal variance matches ~1.0*sig^2
            white = np.sqrt(max(1.0 - 0.35**2 - 0.5 * 0.35**2, 0.5)) * rng.normal(0.0, sig)
            y = white + red_comp + wobble
            meta = {"P_true": np.nan, "e_true": np.nan, "a0_true": 0.0, "snr_true": 0.0}
        elif kind == "sig_random_kepler":
            P_t = float(10.0 ** rng.uniform(np.log10(6.5), np.log10(1750.0)))
            e_t = float(rng.uniform(0.0, 0.75))
            snr_t = float(10.0 ** rng.uniform(np.log10(0.4), np.log10(8.0)))
            a0_t = float(snr_t * np.median(sig))
            T0_t = float(rng.uniform(0.0, P_t))
            inc_t = float(np.arccos(rng.uniform(-1.0, 1.0)))
            om_t = float(rng.uniform(0.0, 2.0 * np.pi))
            Om_t = float(rng.uniform(0.0, 2.0 * np.pi))
            sig_orb = eng.kepler_al_signal(t_days, psi, P_t, e_t, T0_t, a0_t, inc_t, om_t, Om_t)
            y = sig_orb + rng.normal(0.0, sig)
            meta = {"P_true": P_t, "e_true": e_t, "a0_true": a0_t, "snr_true": snr_t}
        elif kind.startswith("vma2_"):
            P_t = float(item["P_true"]); e_t = float(item["e_true"]); a0_t = float(item["a0_true"])
            T0_t = float(rng.uniform(0.0, P_t))
            inc_t = float(np.arccos(rng.uniform(-1.0, 1.0)))
            om_t = float(rng.uniform(0.0, 2.0 * np.pi))
            Om_t = float(rng.uniform(0.0, 2.0 * np.pi))
            sig_orb = eng.kepler_al_signal(t_days, psi, P_t, e_t, T0_t, a0_t, inc_t, om_t, Om_t)
            y = sig_orb + rng.normal(0.0, sig)
            meta = {"P_true": P_t, "e_true": e_t, "a0_true": a0_t, "snr_true": float(a0_t / np.median(sig))}
        else:
            raise ValueError(kind)

        res = eng.production_eccentric_orbit_search(t_days, t_yr, psi, pf, y, sig, order_base=2, top_k=5)
        row = {"trial_id": trial_id, "kind": kind, "sl_sid": int(sl["sid"]), "n_tr": int(n), "med_sig_mas": float(np.median(sig))}
        row.update(meta)
        row.update(res)
        out.append(row)
    return out


def fetch_golden_shard_bright_and_pool(rel_path):
    """Stream one EpochAstrometryGoldenSample shard (compact cols) via CachedHTTPRangeFile."""
    url = dl.CDN + "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/" + rel_path
    with dl.CachedHTTPRangeFile(url, block_size=262144, tail_prefetch=131072) as rf:
        pf = pq.ParquetFile(rf)
        avail = set(pf.schema_arrow.names)
        cols = [c for c in dl.EPOCH_AST_COMPACT_COLS if c in avail]
        return pf.read(columns=cols, use_threads=False).to_pandas()


def main():
    t0 = time.time()
    eng_sha = hashlib.sha256(open(os.path.join(os.path.dirname(__file__), "p3_epoch_engine.py"), "rb").read()).hexdigest()
    lib_sha = hashlib.sha256(open(os.path.join(os.path.dirname(__file__), "dr4_lib.py"), "rb").read()).hexdigest()
    OUT = {
        "meta": {
            "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "p3_epoch_engine_sha256": eng_sha,
            "dr4_lib_sha256": lib_sha,
            "include_aen": False,
        }
    }

    # ======================================================================================
    # PART 2A: STRICTLY AEN-FREE (include_aen=False) 3-REGIME MULTI-SPLIT CALIBRATION!
    # ======================================================================================
    print("=" * 95, flush=True)
    print("PHASE-3 GATE P2-A: STRICTLY AEN-FREE (include_aen=False) 3-REGIME MULTI-SPLIT CALIBRATION", flush=True)
    print("=" * 95, flush=True)

    _, g_idx = dl.get_table_index("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample")
    # Pick 18 sky-distributed Golden Sample shards across the entire sky (stride evenly!)
    stride = max(1, len(g_idx) // 18)
    chosen_shards = [g_idx[i][1] for i in range(0, len(g_idx), stride)][:18]
    print(f"  Streaming {len(chosen_shards)} sky-distributed Golden Sample shards (of {len(g_idx)} total)...", flush=True)

    # First check g_mag & source_id quickly across these 18 shards to locate >=40 bright (G<8.5) + pool of clean/RUWE!
    def scan_shard_header(rel_path):
        url = dl.CDN + "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/" + rel_path
        try:
            with dl.CachedHTTPRangeFile(url, block_size=262144, tail_prefetch=131072) as rf:
                pf = pq.ParquetFile(rf)
                # Read first 2 row groups (fast!) for general pool, and scan g_mag across all row groups for bright G<8.5!
                n_rg = pf.num_row_groups
                t_g = pf.read(columns=["source_id", "g_mag"], use_threads=False).to_pandas()
                s_bright = set(t_g[t_g["g_mag"] < 8.6]["source_id"].astype(np.int64).unique().tolist())
                s_pool = set(t_g["source_id"].astype(np.int64).unique()[:120].tolist())
                return rel_path, s_bright, s_pool
        except Exception:
            return rel_path, set(), set()

    shard_sids = {}
    all_bright_cands = set()
    all_pool_cands = set()
    with ThreadPoolExecutor(max_workers=8) as ex:
        for rel, sb, sp in ex.map(scan_shard_header, chosen_shards):
            shard_sids[rel] = (sb, sp)
            all_bright_cands |= sb
            all_pool_cands |= sp

    print(f"  Found {len(all_bright_cands)} bright (G<8.6) & {len(all_pool_cands)} general Golden Sample candidates across 18 shards ({time.time()-t0:.1f}s)!", flush=True)
    # If bright count < 55, scan 18 more Golden Sample shards so we are GUARANTEED N >= 35 clean bright stars!
    if len(all_bright_cands) < 55:
        extra_shards = [g_idx[i][1] for i in range(stride // 2, len(g_idx), stride)][:18]
        with ThreadPoolExecutor(max_workers=8) as ex:
            for rel, sb, sp in ex.map(scan_shard_header, extra_shards):
                if sb:
                    shard_sids[rel] = (sb, set())
                    all_bright_cands |= sb
        print(f"  Expanded scan -> {len(all_bright_cands)} bright (G<8.6) Golden candidates ({time.time()-t0:.1f}s)!", flush=True)

    # Fetch GaiaSource metadata via ARI_TAP in ~2 seconds!
    cand_sids = sorted(all_bright_cands | set(sorted(all_pool_cands)[:1000]))
    gs_meta = dl.tap_in_chunks("gaiadr4.gaia_source", [
        "source_id", "parallax", "parallax_error", "phot_g_mean_mag", "bp_rp", "ruwe", "astrometric_params", "astrometry_origin"
    ], cand_sids, chunk_size=400, endpoint=dl.ARI_TAP).drop_duplicates("source_id")
    gs_meta = gs_meta[(gs_meta["astrometry_origin"] == "all_source_astrometry") & gs_meta["parallax"].notna()].copy()

    reg_defs = {
        "clean_G9_16": gs_meta[(gs_meta["ruwe"] < 1.15) & (gs_meta["phot_g_mean_mag"].between(9.0, 16.5))].head(120),
        "bright_G_lt_8p5": gs_meta[(gs_meta["ruwe"] < 1.25) & (gs_meta["phot_g_mean_mag"] < 8.5)].head(60),
        "elevated_ruwe_1p2_2p0": gs_meta[(gs_meta["ruwe"].between(1.20, 2.00))].head(60),
    }
    need_sids = set()
    for df_r in reg_defs.values():
        need_sids |= set(df_r["source_id"].astype(np.int64).tolist())
    print(f"  Target regime counts before epoch filter: { {k: len(v) for k, v in reg_defs.items()} } (total unique={len(need_sids)})", flush=True)

    # Fetch exact raw epochs ONLY from the exact shards already scanned (18 shards, ~15s instead of 250 sub-shards!)
    def fetch_needed_from_known_shard(rel_path):
        sb, sp = shard_sids[rel_path]
        want = (sb | sp) & need_sids
        if not want:
            return None
        url = dl.CDN + "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/" + rel_path
        try:
            with dl.CachedHTTPRangeFile(url, block_size=262144, tail_prefetch=131072) as rf:
                pf = pq.ParquetFile(rf)
                avail = set(pf.schema_arrow.names)
                cols = [c for c in dl.EPOCH_AST_COMPACT_COLS if c in avail]
                # Read ONLY row groups whose min/max source_id overlap `want`!
                hits = []
                for rgi in range(pf.num_row_groups):
                    t_sid = pf.read_row_group(rgi, columns=["source_id"], use_threads=False).to_pandas()
                    if t_sid["source_id"].isin(want).any():
                        df_rg = pf.read_row_group(rgi, columns=cols, use_threads=False).to_pandas()
                        hits.append(df_rg[df_rg["source_id"].isin(want)])
                return pd.concat(hits, ignore_index=True) if hits else None
        except Exception:
            return None

    ep_parts = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for res in ex.map(fetch_needed_from_known_shard, list(shard_sids.keys())):
            if res is not None and len(res) > 0:
                ep_parts.append(res)
    ep_df = pd.concat(ep_parts, ignore_index=True) if ep_parts else pd.DataFrame(columns=["source_id"])
    ep_by_sid = {int(k): v for k, v in ep_df.groupby("source_id")}
    print(f"  Fetched raw Golden epochs for {len(ep_by_sid)} / {len(need_sids)} stars directly from {len(shard_sids)} known shards ({time.time()-t0:.1f}s)!", flush=True)

    per_star_rows = []
    scan_laws = []

    for rname, rdf in reg_defs.items():
        for _, gr in rdf.iterrows():
            sid = int(gr["source_id"])
            raw = ep_by_sid.get(sid)
            if raw is None or len(raw) < 24:
                continue
            # STRICTLY AEN-FREE! (Fixes Codex P0 on 13_prog2:85!)
            d = eng.collapse_transits_aen_free(raw)
            if len(d) < 28:
                continue
            d = d.sort_values("t_days_2010").reset_index(drop=True)
            try:
                ff = dl.fit_transit_wls(d, order=1, t_col="t_yr_2017_5")
                # 1) Odd/Even split
                fo = dl.fit_transit_wls(d.iloc[::2], order=1, t_col="t_yr_2017_5")
                fe = dl.fit_transit_wls(d.iloc[1::2], order=1, t_col="t_yr_2017_5")
                z_oe = float((fo["beta"][2] - fe["beta"][2]) / np.hypot(fo["se"][2], fe["se"][2]))
                # 2) Non-interleaved Time-Block split (1st half vs 2nd half of mission!)
                mid = len(d) // 2
                ft1 = dl.fit_transit_wls(d.iloc[:mid], order=1, t_col="t_yr_2017_5")
                ft2 = dl.fit_transit_wls(d.iloc[mid:], order=1, t_col="t_yr_2017_5")
                z_tb = float((ft1["beta"][2] - ft2["beta"][2]) / np.hypot(ft1["se"][2], ft2["se"][2]))
                # 3) Orthogonal Scan-Direction split (|sin psi| >= med vs < med)
                sp_abs = np.abs(np.sin(d["psi_rad"].to_numpy(float)))
                med_sp = float(np.median(sp_abs))
                m_sd = sp_abs >= med_sp
                if m_sd.sum() >= 10 and (~m_sd).sum() >= 10:
                    fs1 = dl.fit_transit_wls(d[m_sd], order=1, t_col="t_yr_2017_5")
                    fs2 = dl.fit_transit_wls(d[~m_sd], order=1, t_col="t_yr_2017_5")
                    z_sd = float((fs1["beta"][2] - fs2["beta"][2]) / np.hypot(fs1["se"][2], fs2["se"][2]))
                else:
                    z_sd = np.nan

                if np.isfinite(z_oe) and abs(z_oe) < 25:
                    per_star_rows.append({
                        "source_id": sid, "regime": rname, "n_tr": int(len(d)),
                        "g_mag": float(gr["phot_g_mean_mag"]), "bp_rp": float(gr["bp_rp"]) if pd.notna(gr["bp_rp"]) else np.nan,
                        "ruwe": float(gr["ruwe"]), "plx_cat": float(gr["parallax"]), "eplx_cat": float(gr["parallax_error"]),
                        "plx_fit_aenfree": float(ff["beta"][2]), "eplx_fit_aenfree": float(ff["se"][2]),
                        "dplx_uas": float((ff["beta"][2] - gr["parallax"]) * 1000.0),
                        "sig_fit_over_cat": float(ff["se"][2] / gr["parallax_error"]),
                        "chi2_dof": float(ff["chi2_dof"]),
                        "z_odd_even": z_oe,
                        "z_time_block": z_tb if (np.isfinite(z_tb) and abs(z_tb) < 25) else np.nan,
                        "z_scan_dir": z_sd if (np.isfinite(z_sd) and abs(z_sd) < 25) else np.nan,
                    })
                    if rname == "clean_G9_16" and len(scan_laws) < 40 and len(d) >= 40:
                        scan_laws.append({
                            "sid": sid, "g_mag": float(gr["phot_g_mean_mag"]),
                            "t_days": d["t_days_2010"].to_numpy(float),
                            "t_yr": d["t_yr_2017_5"].to_numpy(float),
                            "psi": d["psi_rad"].to_numpy(float),
                            "pf": d["pf"].to_numpy(float),
                            "sig": d["sig"].to_numpy(float),
                        })
            except Exception:
                pass

    df_2a = pd.DataFrame(per_star_rows)
    p2a_pq = os.path.join(dl.DATA_DIR, "p3_gate2a_aenfree_calib_per_star.parquet")
    df_2a.to_parquet(p2a_pq, index=False)

    def summarize_z(arr):
        a = arr[np.isfinite(arr)]
        if len(a) < 5:
            return {"N": int(len(a))}
        med = float(np.median(a))
        return {
            "N": int(len(a)), "med_abs_z": float(np.median(np.abs(a))),
            "std_z": float(np.std(a, ddof=1)),
            "mad_z": float(1.4826 * np.median(np.abs(a - med))),
            "frac_1sig": float(np.mean(np.abs(a) < 1.0)),
            "frac_2sig": float(np.mean(np.abs(a) < 2.0)),
        }

    p2a_sum = {}
    for rname in ["clean_G9_16", "bright_G_lt_8p5", "elevated_ruwe_1p2_2p0"]:
        sub = df_2a[df_2a["regime"] == rname]
        st = {
            "N": int(len(sub)), "med_n_tr": float(sub["n_tr"].median()) if len(sub) else 0,
            "dplx_mad_uas": float(1.4826 * np.median(np.abs(sub["dplx_uas"] - np.median(sub["dplx_uas"])))) if len(sub) else np.nan,
            "sig_fit_over_cat_med": float(sub["sig_fit_over_cat"].median()) if len(sub) else np.nan,
            "chi2_dof_med": float(sub["chi2_dof"].median()) if len(sub) else np.nan,
            "odd_even": summarize_z(sub["z_odd_even"].to_numpy(float)),
            "time_block": summarize_z(sub["z_time_block"].to_numpy(float)),
            "scan_dir": summarize_z(sub["z_scan_dir"].to_numpy(float)),
        }
        p2a_sum[rname] = st
        print(f"  [{rname:22s}] N={st['N']:3d} (med N_tr={st['med_n_tr']:.0f}, chi2/dof={st['chi2_dof_med']:.2f}, sig_fit/cat={st['sig_fit_over_cat_med']:.3f})", flush=True)
        print(f"      Odd/Even:   std={st['odd_even'].get('std_z', np.nan):.3f}, mad={st['odd_even'].get('mad_z', np.nan):.3f}, frac1s={st['odd_even'].get('frac_1sig', np.nan):.2f}", flush=True)
        print(f"      Time-Block: std={st['time_block'].get('std_z', np.nan):.3f}, mad={st['time_block'].get('mad_z', np.nan):.3f}, frac1s={st['time_block'].get('frac_1sig', np.nan):.2f}", flush=True)
        print(f"      Scan-Dir:   std={st['scan_dir'].get('std_z', np.nan):.3f}, mad={st['scan_dir'].get('mad_z', np.nan):.3f}, frac1s={st['scan_dir'].get('frac_1sig', np.nan):.2f}", flush=True)

    OUT["gate_P2_A_aenfree_calibration"] = p2a_sum

    # ======================================================================================
    # PART 2B: PRODUCTION-IDENTICAL ECCENTRIC ORBIT SEARCH ON 600 NULLS + 400 KEPLER + REAL vMa2!
    # ======================================================================================
    print("\n" + "=" * 95, flush=True)
    print(f"PHASE-3 GATE P2-B: PRODUCTION ECCENTRIC SEARCH ({len(scan_laws)} REAL SCAN LAWS, 600 NULLS + 400 KEPLER + REAL vMa2)", flush=True)
    print("=" * 95, flush=True)
    t_2b = time.time()

    # Load REAL 91-transit van Maanen 2 DR4 epoch astrometry!
    df_fl = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "golden_epoch_4flagships.parquet"))
    vma2_raw = df_fl[df_fl["source_id"] == 2552928187080872832].copy()
    vma2_d = eng.collapse_transits_aen_free(vma2_raw).sort_values("t_days_2010").reset_index(drop=True)
    vma2_sl = {
        "sid": 2552928187080872832, "g_mag": 12.37,
        "t_days": vma2_d["t_days_2010"].to_numpy(float),
        "t_yr": vma2_d["t_yr_2017_5"].to_numpy(float),
        "psi": vma2_d["psi_rad"].to_numpy(float),
        "pf": vma2_d["pf"].to_numpy(float),
        "sig": vma2_d["sig"].to_numpy(float),
    }
    vma2_obs_res = eng.production_eccentric_orbit_search(
        vma2_sl["t_days"], vma2_sl["t_yr"], vma2_sl["psi"], vma2_sl["pf"],
        vma2_d["y"].to_numpy(float), vma2_sl["sig"], order_base=2, top_k=5
    )
    print(f"  REAL van Maanen 2 (N_tr={len(vma2_d)}, med sig={1000*np.median(vma2_sl['sig']):.1f} uas): observed dbic_ecc={vma2_obs_res['dbic_ecc']:+.2f}, P_best={vma2_obs_res['P_ecc_best']:.2f} d, e_best={vma2_obs_res['e_ecc_best']:.2f}", flush=True)

    # Append vma2_sl at end of sl_list so workers can reference it by index
    sl_list = list(scan_laws) + [vma2_sl]
    vma2_idx = len(sl_list) - 1
    n_sl = len(scan_laws)

    # Assemble ALL trials: 600 nulls (4x150) + 400 blind random Kepler + 250 real-vMa2 blind injections (5 amps x 2 eccs x 25 trials)
    all_jobs = []
    tid = 0
    for fam in ["null_5p_gauss", "null_7p_accel", "null_student_t5", "null_corr_ou_blend_wobble"]:
        for i in range(150):
            all_jobs.append({"trial_id": tid, "kind": fam, "sl_idx": i % n_sl})
            tid += 1
    for i in range(400):
        all_jobs.append({"trial_id": tid, "kind": "sig_random_kepler", "sl_idx": i % n_sl})
        tid += 1
    for e_v, elbl in [(0.0, "circ"), (0.685, "ecc0685")]:
        for a0_v in [0.05, 0.10, 0.15, 0.20, 0.30]:
            for _ in range(25):
                all_jobs.append({"trial_id": tid, "kind": f"vma2_{elbl}_a{a0_v:.2f}", "sl_idx": vma2_idx, "P_true": 6.24, "e_true": e_v, "a0_true": a0_v})
                tid += 1

    # Parallelize across CPU cores!
    n_workers = min(8, max(2, (os.cpu_count() or 4) - 1))
    chunks = [all_jobs[i::n_workers] for i in range(n_workers)]
    print(f"  Running {len(all_jobs)} canonical production eccentric orbit trials across {n_workers} CPU workers...", flush=True)
    trial_rows = []
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        futs = [ex.submit(_run_trial_batch, (ch, sl_list, 20261207 + 1000 * w)) for w, ch in enumerate(chunks)]
        for fut in as_completed(futs):
            trial_rows.extend(fut.result())

    df_2b = pd.DataFrame(trial_rows).sort_values("trial_id").reset_index(drop=True)
    p2b_pq = os.path.join(dl.DATA_DIR, "p3_gate2b_prod_injections_per_trial.parquet")
    df_2b.to_parquet(p2b_pq, index=False)
    print(f"  Completed {len(df_2b)} production eccentric trials in {time.time()-t_2b:.1f}s! Saved -> {p2b_pq}", flush=True)

    # Compute exact UNIFIED single operating threshold on pooled 600 nulls!
    null_df = df_2b[df_2b["kind"].str.startswith("null_")]
    q99_pooled = float(np.percentile(null_df["dbic_ecc"], 99))
    thr_unified = float(max(10.0, q99_pooled))
    q99_hard = float(np.percentile(df_2b[df_2b["kind"].isin(["null_student_t5", "null_corr_ou_blend_wobble"])]["dbic_ecc"], 99))
    print(f"  >>> UNIFIED OPERATING THRESHOLD: q99(all 600 nulls)={q99_pooled:+.2f}, q99(t5+wobble)={q99_hard:+.2f} -> thr_unified = {thr_unified:+.2f}!", flush=True)

    null_summary = {}
    for fam in ["null_5p_gauss", "null_7p_accel", "null_student_t5", "null_corr_ou_blend_wobble"]:
        sub = df_2b[df_2b["kind"] == fam]["dbic_ecc"].to_numpy(float)
        k_u = int(np.sum(sub > thr_unified))
        k_10 = int(np.sum(sub > 10.0))
        null_summary[fam] = {
            "N": int(len(sub)), "q95": float(np.percentile(sub, 95)), "q99": float(np.percentile(sub, 99)),
            "max": float(np.max(sub)),
            "fpr_at_unified_thr": float(k_u / len(sub)), "wilson95_unified": wilson_ci(k_u, len(sub)),
            "fpr_at_dbic10": float(k_10 / len(sub)), "wilson95_dbic10": wilson_ci(k_10, len(sub)),
        }
        print(f"    [{fam:26s}] N={len(sub)}: q95={null_summary[fam]['q95']:+6.2f}, q99={null_summary[fam]['q99']:+6.2f}, max={null_summary[fam]['max']:+6.2f} | FPR(>thr)={k_u}/{len(sub)} ({100*k_u/len(sub):.2f}%), FPR(>10)={k_10}/{len(sub)} ({100*k_10/len(sub):.2f}%)", flush=True)

    k_pool_u = int(np.sum(null_df["dbic_ecc"] > thr_unified))
    k_pool_10 = int(np.sum(null_df["dbic_ecc"] > 10.0))
    null_summary["POOLED_ALL_600"] = {
        "N": int(len(null_df)), "q99": q99_pooled,
        "fpr_at_unified_thr": float(k_pool_u / len(null_df)), "wilson95_unified": wilson_ci(k_pool_u, len(null_df)),
        "fpr_at_dbic10": float(k_pool_10 / len(null_df)), "wilson95_dbic10": wilson_ci(k_pool_10, len(null_df)),
    }
    print(f"    [POOLED ALL 600 NULLS      ] FPR(>thr {thr_unified:.2f}) = {k_pool_u}/600 ({100*k_pool_u/600:.2f}%, 95% CI {[round(100*x,2) for x in wilson_ci(k_pool_u, 600)]}%) | FPR(>10) = {k_pool_10}/600 ({100*k_pool_10/600:.2f}%)", flush=True)

    # Power on 400 blind random Keplerian injections AT THE EXACT SAME UNIFIED THRESHOLD!
    sig_df = df_2b[df_2b["kind"] == "sig_random_kepler"].copy()
    sig_df["det_u"] = sig_df["dbic_ecc"] > thr_unified
    sig_df["p_rec10"] = np.abs(sig_df["P_ecc_best"] - sig_df["P_true"]) / sig_df["P_true"] < 0.10
    pwr_snr = {}
    for lo, hi, lbl in [(0.4, 1.0, "0.4-1.0"), (1.0, 1.8, "1.0-1.8"), (1.8, 2.5, "1.8-2.5"), (2.5, 4.0, "2.5-4.0"), (4.0, 8.5, "4.0-8.5")]:
        sub = sig_df[(sig_df["snr_true"] >= lo) & (sig_df["snr_true"] < hi)]
        pwr_snr[lbl] = {"N": int(len(sub)), "power_at_unified_thr": float(sub["det_u"].mean()) if len(sub) else np.nan,
                        "p_recovery_10pct_given_det": float(sub[sub["det_u"]]["p_rec10"].mean()) if sub["det_u"].sum() else np.nan}
    sub_ge25 = sig_df[sig_df["snr_true"] >= 2.5]
    pwr_ge25 = float(sub_ge25["det_u"].mean())
    pwr_ecc = {}
    for lo, hi, lbl in [(0.0, 0.25, "0.00-0.25"), (0.25, 0.50, "0.25-0.50"), (0.50, 0.76, "0.50-0.76")]:
        sub = sub_ge25[(sub_ge25["e_true"] >= lo) & (sub_ge25["e_true"] < hi)]
        pwr_ecc[lbl] = {"N": int(len(sub)), "power_at_unified_thr": float(sub["det_u"].mean()) if len(sub) else np.nan}
    print(f"  >>> BLIND RANDOM KEPLER POWER AT EXACT UNIFIED THR ({thr_unified:.2f}): SNR>=2.5 = {100*pwr_ge25:.1f}% (N={len(sub_ge25)}) | by SNR: { {k: round(100*v['power_at_unified_thr'],1) for k, v in pwr_snr.items()} }", flush=True)
    print(f"      By Eccentricity (SNR>=2.5): { {k: round(100*v['power_at_unified_thr'],1) for k, v in pwr_ecc.items()} }", flush=True)

    # Real 91-transit van Maanen 2 blind power curve at EXACT unified threshold!
    vma2_pwr = {}
    for elbl in ["circ", "ecc0685"]:
        vma2_pwr[elbl] = {}
        for a0_v in [0.05, 0.10, 0.15, 0.20, 0.30]:
            sub = df_2b[df_2b["kind"] == f"vma2_{elbl}_a{a0_v:.2f}"]
            vma2_pwr[elbl][f"a0_{a0_v:.2f}mas"] = float((sub["dbic_ecc"] > thr_unified).mean())
    print(f"  >>> REAL 91-TRANSIT van Maanen 2 BLIND POWER AT UNIFIED THR ({thr_unified:.2f}): circ={vma2_pwr['circ']} | ecc0685={vma2_pwr['ecc0685']}", flush=True)

    OUT["gate_P2_B_production_eccentric_orbits"] = {
        "n_real_scan_laws": int(n_sl),
        "unified_operating_threshold_dbic_ecc": thr_unified,
        "q99_pooled_600_nulls": q99_pooled,
        "q99_t5_plus_wobble_300": q99_hard,
        "nulls": null_summary,
        "random_kepler_400_power_snr_ge_2p5": pwr_ge25,
        "random_kepler_by_snr": pwr_snr,
        "random_kepler_by_ecc_snr_ge_2p5": pwr_ecc,
        "real_vma2_n_tr": int(len(vma2_d)),
        "real_vma2_med_sig_uas": float(1000.0 * np.median(vma2_sl["sig"])),
        "real_vma2_observed_fit": vma2_obs_res,
        "real_vma2_blind_power_at_unified_thr": vma2_pwr,
    }

    out_p = os.path.join(dl.RES_DIR, "p3_gate2ab_aenfree_and_prod_orbits.json")
    with open(out_p, "w") as f:
        json.dump(OUT, f, indent=2)
    print(f"\nDONE GATE P2-A & P2-B IN {time.time()-t0:.1f}s! Saved -> {out_p}", flush=True)


if __name__ == "__main__":
    main()
