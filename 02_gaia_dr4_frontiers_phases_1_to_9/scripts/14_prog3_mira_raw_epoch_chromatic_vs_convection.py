"""
PROGRAM 3 (Track 6C — Turbo 64KB-Footer-Pruned Raw-Epoch Per-Transit Chromaticity vs. 180-deg Scan-Flip Convection!):
  Analyzes FOUR clean samples directly on raw Gaia DR4 transit observations (ZERO catalog AEN masking, include_aen=False!):
    - Group A: Nearby Miras (amp > 1.0, theta_R_2MASS ~ 1.5-15 mas) from EpochAstrometryGoldenSample + EpochPhotometry
    - Group B: Large-Radius SRVs (0 < amp <= 1.0, theta_R_2MASS > 2.0 mas) from EpochAstrometryGoldenSample + EpochPhotometry
    - Group C: Bright Single Cepheids (p2p_G > 0.65 mag, theta_R << 0.05 mas) from EpochAstrometryGoldenSample + EpochPhotometry
    - Group D: Local bright_source_epoch_all.parquet (49 brightest stars: Betelgeuse, Antares, Mira, Aldebaran, Sirius, Vega, etc.)
  Runs THREE model-independent raw-epoch tests on every star:
    - Test 3A: Instantaneous chromaticity ((BP-RP)(t)*colour_factor_al + (BP-RP)(t)) & brightness/gate (g(t) + g(t)^2) variance removal (R^2_inst)
    - Test 3B: THE 180-DEGREE SCAN-FLIP GEOMETRIC KILLER TEST on short-lag (<75 d) achromatic residual pairs:
               r_i * r_j = C_AL (spacecraft-AL-fixed instrumental!) + C_sky * cos(psi_i - psi_j) (sky-fixed astrophysical convection!)
    - Test 3C: Exact 2D projection scaling sigma_2D_achrom = sqrt(2)*sigma_AL_achrom & sigma_2D_sky = sqrt(2*max(0, C_sky))
               vs independent 2MASS K_s angular radius theta_R_K (and Chiavassa+2018 5-11% prediction)!
"""
import os, sys, json, time, warnings, requests
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy import stats

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

OUT = {"meta": {"run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}}

print("=" * 95, flush=True)
print("PROGRAM 3 (TRACK 6C): RAW-EPOCH PER-TRANSIT CHROMATICITY vs 180-DEG SCAN-FLIP CONVECTION TEST", flush=True)
print("=" * 95, flush=True)

def fast_targeted_cdn_fetch(table_path, target_sids, cols, label=""):
    """Ultra-fast 3-stage CDN fetch: (1) 64KB footer min/max scan (24w); (2) source_id-only presence check (16w);
       (3) read requested cols ONLY from confirmed (file, rg) pairs (12w)!"""
    t0 = time.time()
    sids_set = set(int(s) for s in target_sids)
    fmap = dl.find_shards_for_ids(table_path, list(sids_set))
    _, all_f = dl.get_table_index(table_path)
    sz_map = {rel: sz for _, rel, sz in all_f}
    base = dl.CDN + table_path.strip("/") + "/"

    # Stage 1: 64KB footer min/max scan
    def scan_footer(item):
        rel, sids = item
        try:
            raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=15, tail_prefetch=65536)
            pf = pq.ParquetFile(raw)
            ci = list(pf.schema_arrow.names).index("source_id")
            out = []
            for rg_i in range(pf.num_row_groups):
                st = pf.metadata.row_group(rg_i).column(ci).statistics
                if st and st.has_min_max:
                    sub = [s for s in sids if st.min <= s <= st.max]
                    if sub:
                        out.append((rel, rg_i, sub))
            return out
        except Exception:
            return []

    cand_rgs = []
    with ThreadPoolExecutor(max_workers=24) as ex:
        for h in ex.map(scan_footer, fmap.items()):
            cand_rgs.extend(h)
    print(f"  [{label}] Stage 1 (64KB footers): {len(fmap)} files -> {len(cand_rgs)} candidate RGs ({time.time()-t0:.1f}s)", flush=True)

    # Stage 2 & 3 combined: check source_id first (tiny ~0.5MB!), read full cols ONLY if target star is actually present!
    def read_if_present(item):
        rel, rg_i, sub_sids = item
        try:
            raw = dl.CachedHTTPRangeFile(base + rel, length=sz_map[rel], session=requests.Session(), timeout=45, tail_prefetch=65536)
            pf = pq.ParquetFile(raw)
            avail = set(pf.schema_arrow.names)
            ids_arr = pf.read_row_group(rg_i, columns=["source_id"], use_threads=False).column(0).to_numpy()
            if not np.isin(ids_arr, sub_sids).any():
                return None
            use_cols = [c for c in cols if c in avail]
            df = pf.read_row_group(rg_i, columns=use_cols, use_threads=False).to_pandas()
            return df[df["source_id"].isin(sub_sids)]
        except Exception:
            return None

    dfs = []
    done_c = 0
    with ThreadPoolExecutor(max_workers=12) as ex:
        for d in ex.map(read_if_present, cand_rgs):
            done_c += 1
            if d is not None and len(d) > 0:
                dfs.append(d)
            if done_c % 5 == 0 or done_c == len(cand_rgs):
                print(f"    [{label}] progress: {done_c}/{len(cand_rgs)} RGs ({len(dfs)} hits, {time.time()-t0:.1f}s)", flush=True)
    out_df = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
    print(f"  [{label}] Stage 2+3 done: {len(out_df)} rows across {out_df['source_id'].nunique() if len(out_df) else 0} confirmed stars ({time.time()-t0:.1f}s total)!", flush=True)
    return out_df

m6c = pd.read_parquet(os.path.join(dl.DATA_DIR, "step6c_untruncated_2mass_remediated_v2.parquet"))
comp = pd.read_parquet(os.path.join(dl.DATA_DIR, "step9c_compact_variable_controls.parquet"))

# Select top 18 Miras (full dynamic range of theta_R_2MASS), 12 largest SRVs, and 12 brightest high-amplitude Cepheids!
mira_df = m6c[(m6c["model_g_amplitude"].notna()) & (m6c["model_g_amplitude"] > 1.0) & (m6c["theta_R_2mass"] > 0.5)].sort_values("theta_R_2mass", ascending=False).head(18).copy()
srv_df  = m6c[(m6c["model_g_amplitude"].notna()) & (m6c["model_g_amplitude"] <= 1.0) & (m6c["theta_R_2mass"] > 2.0)].sort_values("theta_R_2mass", ascending=False).head(12).copy()
ceph_df = comp[(comp["var_class"] == "CEPHEID") & (comp["peak_to_peak_g"] > 0.65)].sort_values("phot_g_mean_mag").head(12).copy()

all_sids = sorted(set(mira_df["source_id"].astype(int)).union(set(srv_df["source_id"].astype(int))).union(set(ceph_df["source_id"].astype(int))))

ast_cache = os.path.join(dl.DATA_DIR, "prog3_ep_ast_raw.parquet")
pho_cache = os.path.join(dl.DATA_DIR, "prog3_ep_pho_raw.parquet")

if os.path.exists(ast_cache):
    ep_ast = pd.read_parquet(ast_cache)
    print(f"  Loaded cached EpochAstrometry: {len(ep_ast)} rows, {ep_ast['source_id'].nunique()} stars", flush=True)
else:
    ep_ast = fast_targeted_cdn_fetch(
        "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample", all_sids,
        ["source_id", "transit_id", "obs_time_tcb", "scan_pos_angle", "parallax_factor_al",
         "centroid_pos_al", "centroid_pos_error_al", "used_by_agis_al", "g_mag", "colour_factor_al"],
        label="EpochAstroGolden"
    )
    if len(ep_ast) > 0:
        ep_ast.to_parquet(ast_cache, index=False)

found_sids = sorted(ep_ast["source_id"].dropna().astype(int).unique().tolist()) if len(ep_ast) > 0 else []
# Fetch EpochPhotometry for confirmed Miras + Cepheids (exact BP-RP(t) per transit!)
mira_ceph_found = sorted(set(found_sids) & (set(mira_df["source_id"].astype(int)).union(set(ceph_df["source_id"].astype(int)))))
if os.path.exists(pho_cache):
    ep_pho = pd.read_parquet(pho_cache)
    print(f"  Loaded cached EpochPhotometry: {len(ep_pho)} rows", flush=True)
elif mira_ceph_found:
    ep_pho = fast_targeted_cdn_fetch(
        "Gaia/gdr4/Photometry/EpochPhotometry", mira_ceph_found,
        ["source_id", "transit_id", "g_mag", "bp_mag", "rp_mag"],
        label="EpochPhotometry"
    )
    if len(ep_pho) > 0:
        ep_pho.to_parquet(pho_cache, index=False)
else:
    ep_pho = pd.DataFrame()

# Metadata lookup
meta_map = {}
for _, r in mira_df.iterrows():
    meta_map[int(r["source_id"])] = ("MIRA", str(r.get("main_id", "")), float(r["phot_g_mean_mag"]), float(r["bp_rp"]), float(r["theta_R_2mass"]), float(r["aen_5p"]), float(r["model_g_amplitude"]))
for _, r in srv_df.iterrows():
    meta_map[int(r["source_id"])] = ("BIG_SRV", str(r.get("main_id", "")), float(r["phot_g_mean_mag"]), float(r["bp_rp"]), float(r["theta_R_2mass"]), float(r["aen_5p"]), float(r["model_g_amplitude"]))
for _, r in ceph_df.iterrows():
    meta_map[int(r["source_id"])] = ("CEPHEID", f"CEPH_{int(r['source_id'])%100000}", float(r["phot_g_mean_mag"]), float(r["bp_rp"]), 0.03, float(r["aen_5p"]), float(r["peak_to_peak_g"]))

# Per-transit BP-RP map from EpochPhotometry
pho_by_sid = {}
if len(ep_pho) > 0:
    for sid, grp in ep_pho.groupby("source_id"):
        sid = int(sid)
        t_ids, bprp_v, g_v = [], [], []
        for _, r in grp.iterrows():
            tid = np.atleast_1d(r["transit_id"])
            n = len(tid)
            def get_a(col):
                if col not in r or r[col] is None: return np.full(n, np.nan)
                a = np.atleast_1d(r[col]).astype(float)
                return a if len(a) == n else np.full(n, a[0] if len(a) else np.nan)
            bp, rp, gm = get_a("bp_mag"), get_a("rp_mag"), get_a("g_mag")
            t_ids.extend(tid.tolist()); bprp_v.extend((bp - rp).tolist()); g_v.extend(gm.tolist())
        dfp = pd.DataFrame({"transit_id": t_ids, "bprp_tr": bprp_v, "g_phot_tr": g_v}).dropna(subset=["transit_id"]).groupby("transit_id", as_index=False).median()
        pho_by_sid[sid] = dfp

def analyze_star_transits(sid, grp, cls, name, g_cat, bprp_cat, th_k, aen_cat, amp_cat):
    d = dl.collapse_to_transits(grp, only_agis=("used_by_agis_al" in grp.columns), include_aen=False)
    if len(d) < 20: return None
    if sid in pho_by_sid:
        d = d.merge(pho_by_sid[sid], on="transit_id", how="left")
    else:
        d["bprp_tr"] = np.nan; d["g_phot_tr"] = np.nan

    # CRITICAL: ep_ast.g_mag is the CONSTANT catalog G_mean; ep_pho.g_phot_tr is TRUE instantaneous per-transit G(t)!
    g_tr = d["g_phot_tr"].fillna(d["g_mag"]).fillna(g_cat).to_numpy(float)
    bprp_tr = d["bprp_tr"].to_numpy(float)
    has_col = np.isfinite(bprp_tr)
    has_gph = d["g_phot_tr"].notna().to_numpy()
    col_span = float(np.nanpercentile(bprp_tr, 95) - np.nanpercentile(bprp_tr, 5)) if has_col.sum() >= 10 else np.nan
    g_span   = float(np.nanpercentile(g_tr, 95) - np.nanpercentile(g_tr, 5))

    # M0: Exact 5p achromatic fit!
    f5 = dl.fit_transit_wls(d, order=1, t_col="t_yr_2017_5")
    r0 = f5["res"]; sig = d["sig"].to_numpy(float); n = len(d)
    var_r0 = float(np.sum(r0**2) / max(n - 5, 1))
    var_sig = float(np.mean(sig**2))
    sig_al_raw = float(np.sqrt(max(0.0, var_r0 - var_sig)))

    # M1: 5p + Instantaneous Chromaticity (dCol * colour_factor_al, dCol) + Brightness (dG, dG^2) + Gaia Gate-Step Indicators!
    dg = g_tr - np.nanmedian(g_tr)
    cf = d["colour_factor_al"].fillna(0.0).to_numpy(float) if "colour_factor_al" in d.columns else np.zeros(n)
    cols_m1 = [f5["X"]]
    if has_gph.sum() >= 15 and np.nanstd(dg) > 0.05:
        cols_m1 += [dg, dg**2]
        # Add gate-transition step indicators for any Gaia gate boundary (7.5, 8.8, 10.0, 11.0, 12.0) crossed by >=5 transits on both sides!
        for g_thr in [7.5, 8.8, 10.0, 11.0, 12.0]:
            ind = (g_tr < g_thr).astype(float)
            if 5 <= ind.sum() <= n - 5:
                cols_m1.append(ind)
    if has_col.sum() >= 15 and np.nanstd(bprp_tr[has_col]) > 0.05:
        dcol = np.where(has_col, bprp_tr - np.nanmedian(bprp_tr), 0.0)
        cols_m1 += [dcol * cf, dcol]
    X1 = np.column_stack(cols_m1); p1 = X1.shape[1]
    w = 1.0 / (sig**2)
    try:
        A1 = (X1.T * w) @ X1 + 1e-10 * np.eye(p1)
        b1 = np.linalg.solve(A1, (X1.T * w) @ d["y"].to_numpy(float))
        r1 = d["y"].to_numpy(float) - X1 @ b1
    except Exception:
        r1 = r0.copy(); p1 = 5
    var_r1 = float(np.sum(r1**2) / max(n - p1, 1))
    sig_al_achrom = float(np.sqrt(max(0.0, var_r1 - var_sig)))
    r2_inst = float(max(0.0, 1.0 - (sig_al_achrom**2) / max(sig_al_raw**2, 1e-9))) if sig_al_raw > 0.02 else 0.0

    # TEST 3B: MULTI-LAG 180-DEGREE SCAN-FLIP GEOMETRIC TEST!
    t_d = d["t_days_2010"].to_numpy(float)
    psi = d["psi_rad"].to_numpy(float)
    lag_bins = [(1.0, 40.0, "lag_1_40d"), (40.0, 100.0, "lag_40_100d"), (100.0, 220.0, "lag_100_220d"), (220.0, 500.0, "lag_220_500d"), (500.0, 1800.0, "lag_gt500d")]
    rr_ach_75, cos_75 = [], []
    lag_csky = {}
    for llo, lhi, llbl in lag_bins:
        rr_l, cd_l = [], []
        for i in range(n):
            for j in range(i + 1, n):
                dt = abs(t_d[j] - t_d[i])
                if llo < dt < lhi:
                    rr_l.append(r1[i] * r1[j])
                    cd_l.append(np.cos(psi[i] - psi[j]))
        if len(rr_l) >= 10:
            Xsf = np.column_stack([np.ones(len(cd_l)), np.array(cd_l)])
            bsf, *_ = np.linalg.lstsq(Xsf, np.array(rr_l), rcond=None)
            lag_csky[llbl] = (float(bsf[0]), float(bsf[1]))
        else:
            lag_csky[llbl] = (np.nan, np.nan)
    for i in range(n):
        for j in range(i + 1, n):
            dt = abs(t_d[j] - t_d[i])
            if 1.0 < dt < 75.0:
                rr_ach_75.append(r1[i] * r1[j]); cos_75.append(np.cos(psi[i] - psi[j]))
    n_pairs = len(rr_ach_75)
    c_al, c_sky, rr_aligned, rr_flipped = np.nan, np.nan, np.nan, np.nan
    if n_pairs >= 12:
        rr = np.array(rr_ach_75); cd = np.array(cos_75)
        Xsf = np.column_stack([np.ones_like(cd), cd])
        bsf, *_ = np.linalg.lstsq(Xsf, rr, rcond=None)
        c_al, c_sky = float(bsf[0]), float(bsf[1])
        m_al = cd > 0.5; m_fl = cd < -0.5
        if m_al.sum() >= 3: rr_aligned = float(np.mean(rr[m_al]))
        if m_fl.sum() >= 3: rr_flipped = float(np.mean(rr[m_fl]))

    sig_2d_achrom = float(np.sqrt(2.0) * sig_al_achrom)
    sig_2d_sky = float(np.sqrt(2.0 * max(0.0, c_sky))) if np.isfinite(c_sky) else np.nan
    out_d = {
        "source_id": sid, "group": cls, "name": name, "n_tr": n, "n_col_tr": int(has_col.sum()), "p_m1": p1,
        "g_cat": g_cat, "bprp_cat": bprp_cat, "theta_R_2mass": th_k, "aen_cat": aen_cat, "amp_cat": amp_cat,
        "g_span_95_5": g_span, "col_span_95_5": col_span,
        "sig_tr_med": float(np.median(sig)), "sig_al_raw": sig_al_raw, "sig_al_achrom": sig_al_achrom,
        "r2_inst_explained": r2_inst, "n_short_pairs": n_pairs,
        "C_AL_spacecraft": c_al, "C_sky_astrophys": c_sky,
        "rr_aligned_pos": rr_aligned, "rr_flipped_180": rr_flipped,
        "sig_2d_achrom": sig_2d_achrom, "sig_2d_sky": sig_2d_sky,
        "ratio_2d_achrom_pct": 100.0 * sig_2d_achrom / th_k if th_k > 0.1 else np.nan,
        "ratio_2d_sky_pct": 100.0 * sig_2d_sky / th_k if (th_k > 0.1 and np.isfinite(sig_2d_sky)) else np.nan,
    }
    for llbl, (v_al, v_sky) in lag_csky.items():
        out_d[f"C_sky_{llbl}"] = v_sky
        out_d[f"C_AL_{llbl}"] = v_al
    return out_d

rows = []
if len(ep_ast) > 0:
    for sid, grp in ep_ast.groupby("source_id"):
        sid = int(sid)
        if sid not in meta_map: continue
        res = analyze_star_transits(sid, grp, *meta_map[sid])
        if res is not None: rows.append(res)

# ALSO analyze ALL 49 brightest stars in local bright_source_epoch_all.parquet (including Betelgeuse, Antares, Aldebaran, Mira, Arcturus!)
bse = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "bright_source_epoch_all.parquet"))
bsa = pd.read_parquet(os.path.join(dl.OLD_DATA_DIR, "bright_source_astrometry.parquet")).set_index("source_id")
for sid, grp in bse.groupby("source_id"):
    sid = int(sid)
    bm = bsa.loc[sid] if sid in bsa.index else {}
    g_b = float(bm.get("phot_g_mean_mag", 2.0)) if hasattr(bm, "get") else 2.0
    res = analyze_star_transits(sid, grp, "BRIGHT49", f"BR_{sid%100000}", g_b, np.nan, np.nan, np.nan, np.nan)
    if res is not None: rows.append(res)

df_r = pd.DataFrame(rows)
df_r.to_parquet(os.path.join(dl.DATA_DIR, "prog3_mira_raw_epoch_chromatic_vs_convection.parquet"), index=False)

print(f"\n  >>> ANALYZED {len(df_r)} STARS DIRECTLY ON RAW GAIA DR4 TRANSITS (ZERO AEN MASKING!):", flush=True)
summary = {}
for grp in ["MIRA", "BIG_SRV", "CEPHEID", "BRIGHT49"]:
    sub = df_r[df_r["group"] == grp]
    if len(sub) == 0: continue
    c_sky_v = sub["C_sky_astrophys"].dropna().to_numpy()
    c_al_v  = sub["C_AL_spacecraft"].dropna().to_numpy()
    p_sky_pos = float(stats.wilcoxon(c_sky_v, alternative="greater").pvalue) if len(c_sky_v) >= 6 else np.nan
    p_al_pos  = float(stats.wilcoxon(c_al_v, alternative="greater").pvalue) if len(c_al_v) >= 6 else np.nan
    p_sky_gt_al = float(stats.wilcoxon(c_sky_v - c_al_v, alternative="greater").pvalue) if len(c_sky_v) >= 6 else np.nan
    st = {
        "N": int(len(sub)), "med_n_tr": float(sub["n_tr"].median()),
        "med_g_span": float(sub["g_span_95_5"].median()),
        "med_col_span": float(sub["col_span_95_5"].median()) if sub["col_span_95_5"].notna().any() else None,
        "med_sig_al_raw_mas": float(sub["sig_al_raw"].median()),
        "med_sig_al_achrom_mas": float(sub["sig_al_achrom"].median()),
        "med_r2_inst_pct": float(100.0 * sub["r2_inst_explained"].median()),
        "med_C_sky_mas2": float(np.median(c_sky_v)) if len(c_sky_v) else None,
        "med_C_AL_mas2": float(np.median(c_al_v)) if len(c_al_v) else None,
        "frac_C_sky_gt_0": float(np.mean(c_sky_v > 0)) if len(c_sky_v) else None,
        "frac_C_sky_gt_C_AL": float(np.mean(c_sky_v > c_al_v)) if len(c_sky_v) else None,
        "p_wilcoxon_C_sky_gt_0": p_sky_pos, "p_wilcoxon_C_AL_gt_0": p_al_pos, "p_wilcoxon_C_sky_gt_C_AL": p_sky_gt_al,
        "med_rr_aligned": float(sub["rr_aligned_pos"].median()) if sub["rr_aligned_pos"].notna().any() else None,
        "med_rr_flipped180": float(sub["rr_flipped_180"].median()) if sub["rr_flipped_180"].notna().any() else None,
        "med_sig_2d_achrom_mas": float(sub["sig_2d_achrom"].median()),
        "med_sig_2d_sky_mas": float(sub["sig_2d_sky"].median()) if sub["sig_2d_sky"].notna().any() else None,
        "med_ratio_2d_achrom_pct": float(sub["ratio_2d_achrom_pct"].median()) if sub["ratio_2d_achrom_pct"].notna().any() else None,
        "iqr_ratio_2d_achrom_pct": [float(sub["ratio_2d_achrom_pct"].quantile(0.25)), float(sub["ratio_2d_achrom_pct"].quantile(0.75))] if sub["ratio_2d_achrom_pct"].notna().any() else None,
        "med_ratio_2d_sky_pct": float(sub["ratio_2d_sky_pct"].median()) if sub["ratio_2d_sky_pct"].notna().any() else None,
    }
    summary[grp] = st
    print(f"\n  [{grp:8s}] N={st['N']:2d} (med N_tr={st['med_n_tr']:.0f}, dG={st['med_g_span']:.2f}, dCol={st['med_col_span']})", flush=True)
    print(f"    Raw 1D-AL RMS: {st['med_sig_al_raw_mas']:.3f} mas -> After Chrom+Gate Fit: {st['med_sig_al_achrom_mas']:.3f} mas (R^2_inst = {st['med_r2_inst_pct']:.1f}%)", flush=True)
    if len(c_sky_v):
        print(f"    180-deg Scan-Flip (<75d): C_sky (ASTROPHYS) = {st['med_C_sky_mas2']:+.4f} mas^2 (p>0={p_sky_pos:.3e}, {100*st['frac_C_sky_gt_0']:.0f}%>0) | C_AL (INSTRUMENT) = {st['med_C_AL_mas2']:+.4f} mas^2 (p>0={p_al_pos:.3e}) | p(C_sky>C_AL)={p_sky_gt_al:.3e}", flush=True)
        ra_s = f"{st['med_rr_aligned']:+.4f}" if st["med_rr_aligned"] is not None else "n/a"
        rf_s = f"{st['med_rr_flipped180']:+.4f}" if st["med_rr_flipped180"] is not None else "n/a"
        print(f"    Aligned (<75d, cos>0.5) E[r_i r_j]={ra_s} vs 180-deg Flipped (cos<-0.5) E[r_i r_j]={rf_s} mas^2!", flush=True)
        acf_s = {lb: float(sub[f"C_sky_{lb}"].median()) for lb in ["lag_1_40d", "lag_40_100d", "lag_100_220d", "lag_220_500d", "lag_gt500d"] if sub[f"C_sky_{lb}"].notna().any()}
        st["multi_lag_C_sky"] = acf_s
        print(f"    Multi-Lag Sky-Fixed ACF C_sky(dt) [mas^2]: { {k: round(v, 4) for k, v in acf_s.items()} }", flush=True)
    if st["med_ratio_2d_achrom_pct"] is not None:
        print(f"    EXACT 2D Scaling vs 2MASS K_s theta_R_K: sigma_2D_achrom/theta_R = {st['med_ratio_2d_achrom_pct']:.2f}% (IQR {st['iqr_ratio_2d_achrom_pct'][0]:.1f}-{st['iqr_ratio_2d_achrom_pct'][1]:.1f}%) | sigma_2D_sky/theta_R = {st['med_ratio_2d_sky_pct']:.2f}%!", flush=True)

m_sub = df_r[df_r["group"] == "MIRA"]; c_sub = df_r[df_r["group"] == "CEPHEID"]
if len(m_sub) >= 5 and len(c_sub) >= 5:
    p_ach = float(stats.mannwhitneyu(m_sub["sig_al_achrom"], c_sub["sig_al_achrom"]).pvalue)
    p_sky_mc = float(stats.mannwhitneyu(m_sub["C_sky_astrophys"].dropna(), c_sub["C_sky_astrophys"].dropna()).pvalue)
    gi = df_r[df_r["group"].isin(["MIRA", "BIG_SRV"])]
    r_2d_th, p_2d_th = stats.spearmanr(gi["theta_R_2mass"], gi["sig_2d_achrom"])
    r_m_th, p_m_th = stats.spearmanr(m_sub["theta_R_2mass"], m_sub["sig_2d_achrom"])
    print(f"\n  >>> DECISIVE MIRA vs CEPHEID RAW-EPOCH COMPARISON:", flush=True)
    print(f"      Achromatic 1D-AL RMS: Miras {m_sub['sig_al_achrom'].median():.3f} mas vs Cepheids {c_sub['sig_al_achrom'].median():.3f} mas (MW p = {p_ach:.3e})", flush=True)
    print(f"      Sky-Fixed C_sky:      Miras {m_sub['C_sky_astrophys'].median():+.4f} vs Cepheids {c_sub['C_sky_astrophys'].median():+.4f} mas^2 (MW p = {p_sky_mc:.3e})", flush=True)
    print(f"      Spearman(theta_R_2MASS, sig_2D_achrom): All Giants N={len(gi)} rho={r_2d_th:+.3f} (p={p_2d_th:.3e}) | Miras ONLY N={len(m_sub)} rho={r_m_th:+.3f} (p={p_m_th:.3e})!", flush=True)
    OUT["mira_vs_cepheid_raw_epoch"] = {
        "mw_p_sig_al_achrom": p_ach, "mw_p_C_sky": p_sky_mc,
        "spearman_giants_theta_sig2d": [float(r_2d_th), float(p_2d_th)],
        "spearman_miras_only_theta_sig2d": [float(r_m_th), float(p_m_th)],
    }

OUT["groups"] = summary
out_p = os.path.join(dl.RES_DIR, "prog3_mira_raw_epoch_chromatic_vs_convection.json")
with open(out_p, "w") as f:
    json.dump(OUT, f, indent=2)
print(f"\nDONE PROGRAM 3! Saved -> {out_p}", flush=True)
