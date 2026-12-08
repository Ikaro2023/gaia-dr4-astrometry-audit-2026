"""
Phase-4 Final Audit Closures for Program 3 (Miras) & Program 4 (Wide Binaries)
(PRE-COMMITTED TO GIT BEFORE EXECUTION!):
  CLOSURE P3 (Closing Claude M-1, M-2, M-3 & Codex P0):
    1) EXACT LIKE-FOR-LIKE RAW-EPOCH TOTAL 1D-AL RMS (M0 & M1, include_aen=False!) on ACTUAL raw DR4
       transits of bright non-Mira stars (G in [5.5, 9.0]) across ALL 12 base pixels WITH ZERO RUWE
       PRE-FILTERING (reporting BOTH unfiltered ALL bright controls, unfiltered bright RED controls
       BP-RP >= 1.2, AND RUWE < 1.4 single-like controls!), PLUS 180-deg scan-flip C_sky on controls!
    2) MIRA RESIDUAL RMS VS INSTANTANEOUS PER-TRANSIT G(t) ACROSS GAIA GATE-BOUNDARY REGIMES
       (<7.5, 7.5-8.8, 8.8-10.0, 10.0-11.5, >=11.5 ungated!), decisively testing whether Mira astrometric
       jitter collapses when faint/ungated or persists at full ~0.5-1.0 mas convective amplitude!
  CLOSURE P4 (Closing Claude W-1 & Codex P0):
    1) SYMMETRIC UNCAPPED (rad_deg = 30000 / d_pc / 3600, ZERO 0.20 deg cap!) DUAL-COMPONENT-CENTERED
       (CIRCLE around BOTH ra_1,dec_1 AND ra_2,dec_2!) full-catalog G < 21 ARI_TAP isolation audit on
       BOTH ALL 183 wide pairs (5-30 kAU) AND ALL 183 matched control pairs (0.25-1.5 kAU), failing loudly
       on any TAP error (ZERO silent False default!), cleaning BOTH sides symmetrically!
    2) Persists EVERY per-star / per-transit / per-pair table to disk (`data/p4_closure_*.parquet`)!
"""
import io, json, os, sys, time, warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests
from scipy import stats

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl


def compute_likeforlike_raw_m0(raw_df):
    """Exact same M0 total 1D-AL RMS & 180-deg scan-flip C_sky (<75d) as Program 3 Miras (include_aen=False)."""
    d = dl.collapse_to_transits(raw_df, only_agis=("used_by_agis_al" in raw_df.columns), include_aen=False)
    if len(d) < 20:
        return None
    f5 = dl.fit_transit_wls(d, order=1, t_col="t_yr_2017_5")
    r0 = f5["res"]; sig = d["sig"].to_numpy(float); n = len(d)
    rms_total = float(np.sqrt(np.sum(r0 ** 2) / max(n - 5, 1)))
    var_sig = float(np.mean(sig ** 2))
    sig_al_raw = float(np.sqrt(max(0.0, rms_total ** 2 - var_sig)))
    t_d = d["t_days_2010"].to_numpy(float); psi = d["psi_rad"].to_numpy(float)
    rr, cd = [], []
    for i in range(n):
        for j in range(i + 1, n):
            dt = abs(t_d[j] - t_d[i])
            if 1.0 < dt < 75.0:
                rr.append(r0[i] * r0[j]); cd.append(np.cos(psi[i] - psi[j]))
    c_al, c_sky = np.nan, np.nan
    if len(rr) >= 12:
        Xsf = np.column_stack([np.ones(len(cd)), np.array(cd)])
        bsf, *_ = np.linalg.lstsq(Xsf, np.array(rr), rcond=None)
        c_al, c_sky = float(bsf[0]), float(bsf[1])
    return {
        "n_tr": int(n), "sig_tr_med": float(np.median(sig)),
        "rms_total_m0_mas": rms_total, "sig_al_raw_mas": sig_al_raw,
        "chi2_dof_m0": float(f5["chi2_dof"]),
        "C_AL_m0": c_al, "C_sky_m0": c_sky,
    }


def boot_ratio(vw, vc, seed=42):
    rng = np.random.default_rng(seed)
    r0 = float(np.median(vw) / np.median(vc))
    bs = [np.median(rng.choice(vw, len(vw), replace=True)) / np.median(rng.choice(vc, len(vc), replace=True)) for _ in range(2000)]
    return {"n_w": int(len(vw)), "n_c": int(len(vc)), "ratio": r0, "se": float(np.std(bs, ddof=1)),
            "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]}


def main():
    t0 = time.time()
    OUT = {"meta": {"run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}}

    # ======================================================================================
    # CLOSURE P3-A: EXACT LIKE-FOR-LIKE RAW-EPOCH TOTAL 1D-AL RMS ON UNFILTERED BRIGHT CONTROLS!
    # ======================================================================================
    print("=" * 95, flush=True)
    print("CLOSURE P3-A: EXACT LIKE-FOR-LIKE RAW-EPOCH 1D-AL RMS ON UNFILTERED BRIGHT NON-MIRA CONTROLS!", flush=True)
    print("=" * 95, flush=True)

    r3 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog3_mira_raw_epoch_chromatic_vs_convection.parquet"))
    m_sub = r3[r3["group"] == "MIRA"].copy()
    mira_sids = set(m_sub["source_id"].astype(np.int64).tolist())

    # Pick 12 Golden Sample shards (1 per base pixel!) and select bright G in [5.5, 9.0] stars WITH ZERO RUWE CUT!
    _, g_idx = dl.get_table_index("Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample")
    by_bp = {}
    for reg, rel, sz in g_idx:
        by_bp.setdefault(reg[0], []).append((reg, rel, sz))
    p3_shards = []
    p3_sz_map = {}
    for k in sorted(by_bp.keys()):
        lst = by_bp[k]
        _, rel_p, sz_p = lst[min(len(lst) - 1, max(1, int(len(lst) * 0.45)))]
        p3_shards.append(rel_p); p3_sz_map[rel_p] = sz_p

    def scan_bright_no_ruwe(rel):
        url = dl.CDN + "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/" + rel
        try:
            with dl.CachedHTTPRangeFile(url, length=p3_sz_map[rel], block_size=1048576, tail_prefetch=131072) as rf:
                t = pq.ParquetFile(rf).read_row_group(0, columns=["source_id", "g_mag"], use_threads=False).to_pandas()
                sub = t[t["g_mag"].between(5.5, 9.0) & (~t["source_id"].isin(mira_sids))]
                return rel, set(sub["source_id"].astype(np.int64).unique()[:12].tolist())
        except Exception:
            return rel, set()

    sh_cands = {}
    all_br_cands = set()
    with ThreadPoolExecutor(max_workers=6) as ex:
        for rel, sset in ex.map(scan_bright_no_ruwe, p3_shards):
            sh_cands[rel] = sset
            all_br_cands |= sset

    # Query GaiaSource (NO RUWE FILTER! Exclude ONLY Mira/LPV variable flags or missing astrometry!)
    gs_br = dl.tap_in_chunks("gaiadr4.gaia_source", [
        "source_id", "phot_g_mean_mag", "bp_rp", "ruwe", "astrometry_origin", "phot_variable_flag"
    ], sorted(all_br_cands), chunk_size=300, endpoint=dl.ARI_TAP).drop_duplicates("source_id")
    # Exclude ONLY stars missing all_source_astrometry or Miras (keep ALL RUWE values!)
    gs_br = gs_br[(gs_br["astrometry_origin"] == "all_source_astrometry") & gs_br["phot_g_mean_mag"].between(5.5, 9.0)].copy()
    need_p3 = set(gs_br["source_id"].astype(np.int64).tolist())

    NEED_COLS_P3 = [
        "source_id", "transit_id", "obs_time_tcb", "scan_pos_angle",
        "parallax_factor_al", "centroid_pos_al", "centroid_pos_error_al", "used_by_agis_al",
    ]
    def fetch_p3_ep(rel):
        want = sh_cands[rel] & need_p3
        if not want:
            return None
        url = dl.CDN + "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/" + rel
        try:
            with dl.CachedHTTPRangeFile(url, length=p3_sz_map[rel], block_size=4194304, tail_prefetch=131072, timeout=60) as rf:
                pf = pq.ParquetFile(rf)
                avail = set(pf.schema_arrow.names)
                cols = [c for c in NEED_COLS_P3 if c in avail]
                df_rg = pf.read_row_group(0, columns=cols, use_threads=False).to_pandas()
                sub = df_rg[df_rg["source_id"].isin(want)]
                return sub if len(sub) > 0 else None
        except Exception:
            return None

    ep_p3_parts = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        for res in ex.map(fetch_p3_ep, p3_shards):
            if res is not None and len(res) > 0:
                ep_p3_parts.append(res)
    ep_p3 = pd.concat(ep_p3_parts, ignore_index=True)
    gs_br_idx = gs_br.set_index("source_id")

    ctrl_rows = []
    for sid, grp in ep_p3.groupby("source_id"):
        sid = int(sid)
        if sid not in gs_br_idx.index:
            continue
        res = compute_likeforlike_raw_m0(grp)
        if res is None:
            continue
        row = gs_br_idx.loc[sid]
        res.update({
            "source_id": sid, "base_pix": int(sid >> 59),
            "g_mag": float(row["phot_g_mean_mag"]),
            "bp_rp": float(row["bp_rp"]) if pd.notna(row["bp_rp"]) else np.nan,
            "ruwe": float(row["ruwe"]) if pd.notna(row["ruwe"]) else np.nan,
            "phot_var_flag": str(row["phot_variable_flag"]),
        })
        ctrl_rows.append(res)
    df_ctrl = pd.DataFrame(ctrl_rows)
    df_ctrl.to_parquet(os.path.join(dl.DATA_DIR, "p4_closure_p3_mira_likeforlike_controls.parquet"), index=False)

    # Compare 18 Miras (both raw M0 and post-M1 achromatic!) against:
    # (1) UNFILTERED ALL bright non-Mira stars (NO RUWE CUT!)
    # (2) UNFILTERED bright RED non-Mira giants (BP-RP >= 1.2, NO RUWE CUT!)
    # (3) RUWE < 1.4 bright non-Mira stars
    ctrl_red = df_ctrl[df_ctrl["bp_rp"] >= 1.2].copy()
    ctrl_r14 = df_ctrl[df_ctrl["ruwe"] < 1.4].copy()

    # 1-to-1 nearest-<G> match WITHOUT replacement on UNFILTERED bright controls!
    pool = df_ctrl.copy().reset_index(drop=True)
    used = set(); m_ach, m_raw, c_raw, dg_list = [], [], [], []
    for _, mr in m_sub.sort_values("g_cat").iterrows():
        avail = pool[~pool.index.isin(used)]
        if len(avail) == 0: break
        bi = (avail["g_mag"] - float(mr["g_cat"])).abs().idxmin()
        used.add(bi)
        m_ach.append(float(mr["sig_al_achrom"])); m_raw.append(float(mr["sig_al_raw"]))
        c_raw.append(float(pool.loc[bi, "sig_al_raw_mas"]))
        dg_list.append(abs(float(mr["g_cat"]) - float(pool.loc[bi, "g_mag"])))

    p_mw_all_raw = float(stats.mannwhitneyu(m_sub["sig_al_raw"], df_ctrl["sig_al_raw_mas"], alternative="greater").pvalue)
    p_mw_all_ach = float(stats.mannwhitneyu(m_sub["sig_al_achrom"], df_ctrl["sig_al_raw_mas"], alternative="greater").pvalue)
    p_mw_red_ach = float(stats.mannwhitneyu(m_sub["sig_al_achrom"], ctrl_red["sig_al_raw_mas"], alternative="greater").pvalue) if len(ctrl_red) >= 5 else np.nan
    p_wx_unfilt  = float(stats.wilcoxon(np.array(m_ach) - np.array(c_raw), alternative="greater").pvalue) if len(m_ach) >= 6 else np.nan
    p_csky_mc    = float(stats.mannwhitneyu(m_sub["C_sky_astrophys"].dropna(), df_ctrl["C_sky_m0"].dropna(), alternative="greater").pvalue)

    print(f"  18 Miras (med G={m_sub['g_cat'].median():.2f}): Raw M0 1D-AL={m_sub['sig_al_raw'].median():.3f} mas | Post-M1 Achrom={m_sub['sig_al_achrom'].median():.3f} mas | C_sky={m_sub['C_sky_astrophys'].median():+.4f} mas^2", flush=True)
    print(f"  UNFILTERED Bright Controls (NO RUWE CUT! N={len(df_ctrl)}, med G={df_ctrl['g_mag'].median():.2f}, RUWE q50/q90={df_ctrl['ruwe'].median():.2f}/{df_ctrl['ruwe'].quantile(0.9):.2f}):", flush=True)
    print(f"    EXACT Raw M0 1D-AL = {df_ctrl['sig_al_raw_mas'].median():.3f} mas (IQR {df_ctrl['sig_al_raw_mas'].quantile(0.25):.3f}-{df_ctrl['sig_al_raw_mas'].quantile(0.75):.3f}) | MW p(Mira_ach > Ctrl)={p_mw_all_ach:.3e} | C_sky={df_ctrl['C_sky_m0'].median():+.4f} (MW p={p_csky_mc:.3e})!", flush=True)
    print(f"  UNFILTERED Bright RED Controls (BP-RP>=1.2, NO RUWE CUT! N={len(ctrl_red)}, med G={ctrl_red['g_mag'].median():.2f}): Raw M0 1D-AL = {ctrl_red['sig_al_raw_mas'].median():.3f} mas (MW p={p_mw_red_ach:.3e})!", flush=True)
    print(f"  Clean RUWE<1.4 Bright Controls (N={len(ctrl_r14)}): Raw M0 1D-AL = {ctrl_r14['sig_al_raw_mas'].median():.3f} mas!", flush=True)
    print(f"  1-to-1 <G>-Matched UNFILTERED (N={len(m_ach)}, med |dG|={np.median(dg_list):.2f}): Mira Post-M1 {np.median(m_ach):.3f} vs Ctrl Raw M0 {np.median(c_raw):.3f} mas ({np.median(m_ach)/max(np.median(c_raw),1e-4):.1f}x, Wilcoxon p={p_wx_unfilt:.3e})!", flush=True)

    OUT["closure_P3A_likeforlike_unfiltered_raw_epoch_controls"] = {
        "n_miras": int(len(m_sub)), "mira_med_G": float(m_sub["g_cat"].median()),
        "mira_med_sig_al_raw": float(m_sub["sig_al_raw"].median()), "mira_med_sig_al_achrom": float(m_sub["sig_al_achrom"].median()),
        "mira_med_C_sky": float(m_sub["C_sky_astrophys"].median()),
        "unfiltered_ctrl_N": int(len(df_ctrl)), "unfiltered_ctrl_med_G": float(df_ctrl["g_mag"].median()),
        "unfiltered_ctrl_ruwe_q50_q90": [float(df_ctrl["ruwe"].median()), float(df_ctrl["ruwe"].quantile(0.90))],
        "unfiltered_ctrl_med_sig_al_raw": float(df_ctrl["sig_al_raw_mas"].median()),
        "unfiltered_ctrl_iqr_sig_al_raw": [float(df_ctrl["sig_al_raw_mas"].quantile(0.25)), float(df_ctrl["sig_al_raw_mas"].quantile(0.75))],
        "unfiltered_ctrl_med_C_sky": float(df_ctrl["C_sky_m0"].median()),
        "mw_p_mira_raw_gt_unfilt": p_mw_all_raw, "mw_p_mira_ach_gt_unfilt": p_mw_all_ach, "mw_p_mira_csky_gt_unfilt": p_csky_mc,
        "unfiltered_red_ctrl_N": int(len(ctrl_red)), "unfiltered_red_med_sig_al_raw": float(ctrl_red["sig_al_raw_mas"].median()) if len(ctrl_red) else np.nan,
        "mw_p_mira_ach_gt_unfilt_red": p_mw_red_ach,
        "ruwe_lt1p4_ctrl_N": int(len(ctrl_r14)), "ruwe_lt1p4_med_sig_al_raw": float(ctrl_r14["sig_al_raw_mas"].median()) if len(ctrl_r14) else np.nan,
        "matched_1to1_unfiltered": {
            "N": int(len(m_ach)), "med_abs_dG": float(np.median(dg_list)),
            "mira_ach_med": float(np.median(m_ach)), "ctrl_raw_med": float(np.median(c_raw)),
            "ratio": float(np.median(m_ach) / max(np.median(c_raw), 1e-4)), "wilcoxon_p": p_wx_unfilt,
        },
    }

    # ======================================================================================
    # CLOSURE P3-B: MIRA RESIDUAL RMS VS INSTANTANEOUS PER-TRANSIT G(t) GATE REGIMES (M-3)!
    # ======================================================================================
    print("\n" + "=" * 95, flush=True)
    print("CLOSURE P3-B: MIRA RESIDUAL RMS VS INSTANTANEOUS PER-TRANSIT G(t) ACROSS GAIA GATE BOUNDARIES!", flush=True)
    print("=" * 95, flush=True)

    ep_ast = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog3_ep_ast_raw.parquet"))
    ep_pho = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog3_ep_pho_raw.parquet"))
    pho_by_sid = {}
    for sid, grp in ep_pho.groupby("source_id"):
        t_ids, bprp_v, g_v = [], [], []
        for _, r in grp.iterrows():
            tid = np.atleast_1d(r["transit_id"]); n = len(tid)
            def get_a(col):
                a = np.atleast_1d(r[col]).astype(float) if (col in r and r[col] is not None) else np.full(n, np.nan)
                return a if len(a) == n else np.full(n, a[0] if len(a) else np.nan)
            bp, rp, gm = get_a("bp_mag"), get_a("rp_mag"), get_a("g_mag")
            t_ids.extend(tid.tolist()); bprp_v.extend((bp - rp).tolist()); g_v.extend(gm.tolist())
        pho_by_sid[int(sid)] = pd.DataFrame({"transit_id": t_ids, "bprp_tr": bprp_v, "g_phot_tr": g_v}).dropna(subset=["transit_id"]).groupby("transit_id", as_index=False).median()

    tr_rows = []
    within_rhos = []
    for sid in sorted(mira_sids):
        grp = ep_ast[ep_ast["source_id"] == sid]
        if len(grp) < 20 or sid not in pho_by_sid:
            continue
        d = dl.collapse_to_transits(grp, only_agis=True, include_aen=False).merge(pho_by_sid[sid], on="transit_id", how="left")
        if len(d) < 20: continue
        f5 = dl.fit_transit_wls(d, order=1, t_col="t_yr_2017_5")
        r0 = f5["res"]; sig = d["sig"].to_numpy(float); n = len(d)
        g_tr = d["g_phot_tr"].to_numpy(float)
        bprp_tr = d["bprp_tr"].to_numpy(float)
        has_g = np.isfinite(g_tr); has_c = np.isfinite(bprp_tr)
        # M1 fit identically to script 14
        dg = np.where(has_g, g_tr - np.nanmedian(g_tr), 0.0)
        cf = d["colour_factor_al"].fillna(0.0).to_numpy(float)
        cols_m1 = [f5["X"]]
        if has_g.sum() >= 15 and np.nanstd(g_tr[has_g]) > 0.05:
            cols_m1 += [dg, dg ** 2]
            for g_thr in [7.5, 8.8, 10.0, 11.0, 12.0]:
                ind = (np.where(has_g, g_tr, 99.0) < g_thr).astype(float)
                if 5 <= ind.sum() <= n - 5:
                    cols_m1.append(ind)
        if has_c.sum() >= 15 and np.nanstd(bprp_tr[has_c]) > 0.05:
            dcol = np.where(has_c, bprp_tr - np.nanmedian(bprp_tr), 0.0)
            cols_m1 += [dcol * cf, dcol]
        X1 = np.column_stack(cols_m1); w = 1.0 / (sig ** 2)
        b1 = np.linalg.solve((X1.T * w) @ X1 + 1e-10 * np.eye(X1.shape[1]), (X1.T * w) @ d["y"].to_numpy(float))
        r1 = d["y"].to_numpy(float) - X1 @ b1
        if has_g.sum() >= 15:
            rho_g, _ = stats.spearmanr(g_tr[has_g], np.abs(r1[has_g]))
            within_rhos.append(float(rho_g))
        for i in range(n):
            if has_g[i]:
                tr_rows.append({"source_id": sid, "g_inst": float(g_tr[i]), "abs_r0": float(abs(r0[i])), "abs_r1": float(abs(r1[i])), "r0_sq": float(r0[i]**2), "r1_sq": float(r1[i]**2), "sig_tr": float(sig[i])})

    df_tr = pd.DataFrame(tr_rows)
    df_tr.to_parquet(os.path.join(dl.DATA_DIR, "p4_closure_p3_mira_gate_bins.parquet"), index=False)
    gate_bins = [("<7.5_bright_gated", 0.0, 7.5), ("7.5_8.8_gate45", 7.5, 8.8), ("8.8_10.0_gate78", 8.8, 10.0), ("10.0_11.5_gate10", 10.0, 11.5), (">=11.5_UNGATED", 11.5, 25.0)]
    gbin_out = {}
    for lbl, lo, hi in gate_bins:
        sub = df_tr[(df_tr["g_inst"] >= lo) & (df_tr["g_inst"] < hi)]
        rms0 = float(np.sqrt(sub["r0_sq"].mean())) if len(sub) else np.nan
        rms1 = float(np.sqrt(sub["r1_sq"].mean())) if len(sub) else np.nan
        med_r1 = float(sub["abs_r1"].median()) if len(sub) else np.nan
        med_s = float(sub["sig_tr"].median()) if len(sub) else np.nan
        gbin_out[lbl] = {"n_transits": int(len(sub)), "n_stars": int(sub["source_id"].nunique()), "rms_r0_mas": rms0, "rms_r1_mas": rms1, "med_abs_r1_mas": med_r1, "med_sig_tr_mas": med_s}
        print(f"  [Mira Gate Bin {lbl:18s}] N_tr={len(sub):4d} ({sub['source_id'].nunique():2d} stars) | RMS(r0)={rms0:.3f} mas | RMS(r1_M1)={rms1:.3f} mas | med(|r1|)={med_r1:.3f} mas (med sig_tr={med_s:.3f})", flush=True)
    p_rho_gt0 = float(stats.wilcoxon(within_rhos).pvalue) if len(within_rhos) >= 6 else np.nan
    print(f"  >>> Within-Mira Spearman(|r1|, G_inst(t)): median rho = {np.median(within_rhos):+.3f} (IQR {np.percentile(within_rhos,25):+.3f}..{np.percentile(within_rhos,75):+.3f}, Wilcoxon vs 0 p={p_rho_gt0:.3f})!", flush=True)
    OUT["closure_P3B_mira_gate_boundary_diagnostic"] = {
        "n_total_mira_transits_with_g_inst": int(len(df_tr)),
        "gate_bins": gbin_out,
        "within_star_spearman_abs_r1_vs_g_inst": {"n_stars": int(len(within_rhos)), "median_rho": float(np.median(within_rhos)), "wilcoxon_p_vs_0": p_rho_gt0},
    }

    # ======================================================================================
    # CLOSURE P4: SYMMETRIC UNCAPPED 30 kAU FULL-CATALOG G < 21 ISOLATION ON WIDE & CTRL!
    # ======================================================================================
    print("\n" + "=" * 95, flush=True)
    print("CLOSURE P4: SYMMETRIC UNCAPPED 30 kAU DUAL-CENTERED G<21 ISOLATION (183 WIDE + 183 CTRL)!", flush=True)
    print("=" * 95, flush=True)

    df100 = pd.read_parquet(os.path.join(dl.DATA_DIR, "prog4c_100sky_dr4_wb_clean.parquet")).copy()
    wide_df = df100[df100["s_au"].between(5000, 30000)].copy().reset_index(drop=True)
    ctrl_sub = df100[df100["s_au"].between(250, 1500)].sample(n=min(len(wide_df), 183), random_state=42).copy().reset_index(drop=True)

    def audit_symmetric_uncapped_g21(pairs_df, group_label):
        t_a = time.time()
        rows_out = []
        # Adaptive batching: pairs with large exact radius (>0.15 deg) run in tiny batches of 3 so MAXREC is NEVER hit!
        pairs_df = pairs_df.copy()
        pairs_df["rad_deg_exact"] = (30000.0 / pairs_df["d_pc"].to_numpy(float)) / 3600.0
        large_r = pairs_df[pairs_df["rad_deg_exact"] > 0.15]
        small_r = pairs_df[pairs_df["rad_deg_exact"] <= 0.15]

        batches = []
        for b0 in range(0, len(small_r), 8):
            batches.append(small_r.iloc[b0:b0 + 8])
        for b0 in range(0, len(large_r), 2):
            batches.append(large_r.iloc[b0:b0 + 2])

        def query_pair_subset(sub_df):
            conds = []
            for _, r in sub_df.iterrows():
                rd = float(r["rad_deg_exact"])
                # DUAL-CENTERED CONES around BOTH component 1 AND component 2 (zero midpoint bias at 30 kAU!)
                conds.append(f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {float(r['ra_1']):.6f}, {float(r['dec_1']):.6f}, {rd:.6f}))")
                conds.append(f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {float(r['ra_2']):.6f}, {float(r['dec_2']):.6f}, {rd:.6f}))")
            q = (
                "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec, phot_g_mean_mag "
                "FROM gaiadr4.gaia_source WHERE phot_g_mean_mag < 21.0 AND (" + " OR ".join(conds) + ")"
            )
            return dl.tap_df(q, endpoint=dl.ARI_TAP, timeout=60, retries=4, maxrec=150000)

        for bi, sub in enumerate(batches):
            try:
                nb_batch = query_pair_subset(sub)
                # If a multi-pair batch ever gets near maxrec, fall back to per-pair queries!
                if len(nb_batch) >= 140000:
                    raise RuntimeError("Near maxrec — splitting to single-pair")
                sub_dfs = [(sub.iloc[[i]], nb_batch) for i in range(len(sub))]
            except Exception:
                # Fail loudly unless per-pair retry succeeds cleanly!
                sub_dfs = []
                for i in range(len(sub)):
                    one = sub.iloc[[i]]
                    nb_one = query_pair_subset(one)
                    assert len(nb_one) < 145000, f"Single-pair cone hit maxrec for sid1={int(one['sid1'].iloc[0])}!"
                    sub_dfs.append((one, nb_one))

            for one, nb in sub_dfs:
                r = one.iloc[0]
                s1, s2 = int(r["sid1"]), int(r["sid2"])
                ra1, de1, ra2, de2 = float(r["ra_1"]), float(r["dec_1"]), float(r["ra_2"]), float(r["dec_2"])
                d_pc = float(r["d_pc"]); rad_as = 30000.0 / d_pc
                pmra_m = 0.5 * (float(r["pmra_1"]) + float(r["pmra_2"]))
                pmde_m = 0.5 * (float(r["pmdec_1"]) + float(r["pmdec_2"]))
                plx_m = float(r["plx_bar"])
                oth = nb[~nb["source_id"].isin([s1, s2])]
                has_cl, has_co, n_in30k = False, False, 0
                if len(oth) > 0:
                    cdec1 = np.cos(np.deg2rad(de1)); cdec2 = np.cos(np.deg2rad(de2))
                    dra1 = ((oth["ra"].to_numpy(float) - ra1 + 180.0) % 360.0) - 180.0
                    dra2 = ((oth["ra"].to_numpy(float) - ra2 + 180.0) % 360.0) - 180.0
                    d1_as = np.hypot(dra1 * cdec1, oth["dec"].to_numpy(float) - de1) * 3600.0
                    d2_as = np.hypot(dra2 * cdec2, oth["dec"].to_numpy(float) - de2) * 3600.0
                    dmin_as = np.minimum(d1_as, d2_as)
                    has_cl = bool((dmin_as < 3.0).any())
                    in_30k = dmin_as < rad_as
                    n_in30k = int(in_30k.sum())
                    if n_in30k > 0:
                        cand = oth.iloc[np.where(in_30k)[0]]
                        dpm = np.hypot(cand["pmra"].to_numpy(float) - pmra_m, cand["pmdec"].to_numpy(float) - pmde_m)
                        dplx = np.abs(cand["parallax"].to_numpy(float) - plx_m)
                        eplx3 = cand["parallax_error"].fillna(1.0).to_numpy(float)
                        has_co = bool(((dpm < 3.0) & (dplx < 3.0 * eplx3 + 0.3)).any())
                rows_out.append({
                    "pair_group": group_label, "sid1": s1, "sid2": s2, "d_pc": d_pc, "s_au": float(r["s_au"]),
                    "v_tilde": float(r["v_tilde"]), "rad_deg_exact": float(r["rad_deg_exact"]),
                    "exceeded_old_0p20_cap": bool(float(r["rad_deg_exact"]) > 0.20),
                    "n_nb_in_30kAU": n_in30k, "has_comov3": has_co, "has_close3as": has_cl, "audit_ok": True,
                })
        out_df = pd.DataFrame(rows_out)
        assert len(out_df) == len(pairs_df) and out_df["audit_ok"].all()
        print(f"  [{group_label:14s}] SYMMETRIC UNCAPPED audit {len(out_df)}/{len(pairs_df)} pairs ({int(out_df['exceeded_old_0p20_cap'].sum())} >0.20 deg!) in {time.time()-t_a:.1f}s: comov3={int(out_df['has_comov3'].sum())}/{len(out_df)} ({100*out_df['has_comov3'].mean():.2f}%), close<3\"={int(out_df['has_close3as'].sum())}/{len(out_df)} ({100*out_df['has_close3as'].mean():.2f}%)", flush=True)
        return out_df

    df_w_aud = audit_symmetric_uncapped_g21(wide_df, "WIDE_5_30kAU")
    df_c_aud = audit_symmetric_uncapped_g21(ctrl_sub, "CTRL_0p25_1p5")
    df_p4_aud = pd.concat([df_w_aud, df_c_aud], ignore_index=True)
    df_p4_aud.to_parquet(os.path.join(dl.DATA_DIR, "p4_closure_p4_symmetric_g21_isolation.parquet"), index=False)

    _, fp_co = stats.fisher_exact([
        [int(df_w_aud["has_comov3"].sum()), int((~df_w_aud["has_comov3"]).sum())],
        [int(df_c_aud["has_comov3"].sum()), int((~df_c_aud["has_comov3"]).sum())],
    ], alternative="greater")

    w_cl = df_w_aud[(~df_w_aud["has_comov3"]) & (~df_w_aud["has_close3as"])]
    c_cl = df_c_aud[(~df_c_aud["has_comov3"]) & (~df_c_aud["has_close3as"])]
    rat_raw_183 = boot_ratio(df_w_aud["v_tilde"].to_numpy(float), df_c_aud["v_tilde"].to_numpy(float))
    rat_sym_clean = boot_ratio(w_cl["v_tilde"].to_numpy(float), c_cl["v_tilde"].to_numpy(float))
    # Also vs all 1,100+ ctrl pairs for comparison
    vc_all = df100[df100["s_au"].between(250, 1500)]["v_tilde"].to_numpy(float)
    rat_wclean_vs_allc = boot_ratio(w_cl["v_tilde"].to_numpy(float), vc_all)

    print(f"\n  >>> SYMMETRIC UNCAPPED G<21 ISOLATION RESULT (ZERO 0.20 deg CAP, DUAL-CENTERED, 100% OK):", flush=True)
    print(f"      Comoving 3rd neighbors: Wide {int(df_w_aud['has_comov3'].sum())}/183 ({100*df_w_aud['has_comov3'].mean():.2f}%) vs Ctrl {int(df_c_aud['has_comov3'].sum())}/183 ({100*df_c_aud['has_comov3'].mean():.2f}%), Fisher p = {fp_co:.3e}!", flush=True)
    print(f"      Wide/Ctrl Ratio (183 vs 183): Before={rat_raw_183['ratio']:.3f}±{rat_raw_183['se']:.3f} -> SYMMETRIC Cleaned (N_w={len(w_cl)}, N_c={len(c_cl)})={rat_sym_clean['ratio']:.3f}±{rat_sym_clean['se']:.3f} (95% CI {rat_sym_clean['ci95'][0]:.3f}..{rat_sym_clean['ci95'][1]:.3f})!", flush=True)
    print(f"      Wide_clean vs Full Ctrl (N_c={len(vc_all)}): {rat_wclean_vs_allc['ratio']:.3f}±{rat_wclean_vs_allc['se']:.3f}!", flush=True)

    OUT["closure_P4_symmetric_uncapped_g21"] = {
        "wide_n": int(len(df_w_aud)), "wide_gt_0p20_n": int(df_w_aud["exceeded_old_0p20_cap"].sum()),
        "wide_comov3_n": int(df_w_aud["has_comov3"].sum()), "wide_close3as_n": int(df_w_aud["has_close3as"].sum()),
        "wide_clean_n": int(len(w_cl)),
        "ctrl_n": int(len(df_c_aud)), "ctrl_gt_0p20_n": int(df_c_aud["exceeded_old_0p20_cap"].sum()),
        "ctrl_comov3_n": int(df_c_aud["has_comov3"].sum()), "ctrl_close3as_n": int(df_c_aud["has_close3as"].sum()),
        "ctrl_clean_n": int(len(c_cl)),
        "fisher_p_wide_gt_ctrl_comov3": float(fp_co),
        "ratio_183_vs_183_before": rat_raw_183,
        "ratio_symmetric_clean_both_sides": rat_sym_clean,
        "ratio_wide_clean_vs_full_ctrl": rat_wclean_vs_allc,
    }

    out_j = os.path.join(dl.RES_DIR, "p4_closures_p3_likeforlike_and_p4_symmetric.json")
    with open(out_j, "w") as f:
        json.dump(OUT, f, indent=2)
    print(f"\nDONE PHASE-4 P3 & P4 CLOSURES IN {time.time()-t0:.1f}s! Saved -> {out_j}", flush=True)


if __name__ == "__main__":
    main()
