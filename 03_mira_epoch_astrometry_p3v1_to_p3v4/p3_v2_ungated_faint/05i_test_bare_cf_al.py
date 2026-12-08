import os, sys, math
import numpy as np, pandas as pd
from scipy import stats
from scipy.linalg import cho_solve

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
sys.path.insert(0, OUT)
import importlib.util
spec = importlib.util.spec_from_file_location("p3v2", os.path.join(OUT, "05_run_locked_p3v2_ungated_analysis.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

df = pd.read_parquet(os.path.join(OUT, "05_per_star_ungated.parquet"))
trans = pd.read_parquet(os.path.join(OUT, "04_ungated_merged_transits.parquet"))

# Test 3 fixed-effect models on ALL 155 ungated Miras:
#   (A) Locked 7p (5p + 2p accel, NO bare cf_al)
#   (B) Exact Gaia 8p (5p + 2p accel + bare cf_al [6th param pseudocolour!])
#   (C) Exact Gaia 9p (5p + 2p accel + bare cf_al + fov_sign!)
for mname, add_cf, add_fov in [("A_Locked_7p_NO_cf_al", False, False), ("B_Gaia_8p_PLUS_cf_al", True, False), ("C_Gaia_9p_cf_al_PLUS_fov", True, True)]:
    rms_l, rms_s, corr_pf_ff = [], [], []
    for sid, grp in trans.groupby("source_id"):
        grp = grp.sort_values("t_days_2010").reset_index(drop=True)
        td = grp["t_days_2010"].to_numpy(float); ty = grp["t_yr_2017_5"].to_numpy(float); psi = grp["psi_rad"].to_numpy(float)
        pf = grp["pf"].to_numpy(float); y = grp["y"].to_numpy(float); sig = grp["sig"].to_numpy(float)
        g_ep = grp["g_ep"].to_numpy(float); bprp_ep = grp["bprp_ep"].to_numpy(float); cf_al = grp["colour_factor_al"].to_numpy(float)
        fov = ((grp["transit_id"].to_numpy(np.int64) >> 15) & 1)
        fov_s = 1.0 - 2.0 * fov.astype(float)
        X_f, X_n, _ = m.build_design_matrices(td, ty, psi, pf, g_ep, bprp_ep, cf_al)
        if add_cf: X_f = np.column_stack([X_f, cf_al])
        if add_fov: X_f = np.column_stack([X_f, fov_s])
        bS = np.diag(sig**2) + (m.NUIS_PRIOR_VAR * (X_n @ X_n.T) if X_n.shape[1] > 0 else 0.0)
        _, jm2 = m.fit_m2_white(y, X_f, bS)
        d0 = m.reml_details(y, X_f, bS + jm2**2 * np.eye(len(y)))
        r = y - X_f @ d0[1]
        if X_n.shape[1] > 0: r = r - X_n @ (m.NUIS_PRIOR_VAR * (X_n.T @ cho_solve(d0[2], r, check_finite=False)))
        sp = str(df.loc[df["source_id"] == sid, "subpool"].iloc[0])
        if sp == "UNGATED_LARGE_A": rms_l.append(jm2)
        elif sp == "UNGATED_SMALL_A": rms_s.append(jm2)
        rv = float(np.var(r))
        for i in range(len(td) - 1):
            if 0.05 <= td[i+1] - td[i] <= 0.10 and fov[i] != fov[i+1] and rv > 1e-8:
                corr_pf_ff.append(r[i] * r[i+1] / rv)
    print(f"  [{mname:25s}] med jit_m2: LARGE_A={np.median(rms_l):.4f} | SMALL_A={np.median(rms_s):.4f} | PFOV->FFOV autocorr={np.mean(corr_pf_ff):+.4f} (N={len(corr_pf_ff)})", flush=True)