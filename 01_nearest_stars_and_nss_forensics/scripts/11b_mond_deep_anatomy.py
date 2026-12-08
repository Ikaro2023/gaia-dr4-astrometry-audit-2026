import os
import numpy as np
import pandas as pd
from scipy import stats

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
df = pd.read_parquet(os.path.join(DATA, "wide_binaries_dr4_36reg_exact3d.parquet"))

sc = df[df["astrom_clean"] & df["both_cmd_single"] & (df["v_tilde"] < 3.0) & (df["v_err_frac"] < 0.20)].copy()

print("="*85)
print("ANATOMY OF THE WIDE-BINARY MOND SIGNAL IN GAIA DR4 (36 REGIONS, 7.01M STARS)")
print("="*85)

# 1. Check WHY med(v_tilde) in Newton ctrl (200-1500 AU) varied with m_tot!
nw = sc[(sc["sep_au"] >= 200) & (sc["sep_au"] < 1500)]
rho_m, p_m = stats.spearmanr(nw["m_tot"], nw["v_tilde"])
print(f"1. MASS-CALIBRATION CHECK in Newton ctrl (200-1500 AU, N={len(nw)}):")
print(f"   Spearman(m_tot, v_tilde) = {rho_m:+.4f} (p={p_m:.2e})")
for m0, m1 in [(0.2, 0.8), (0.8, 1.1), (1.1, 1.5), (1.5, 3.0)]:
    b = nw[(nw["m_tot"] >= m0) & (nw["m_tot"] < m1)]
    if len(b) >= 10:
        print(f"   m_tot [{m0:.1f},{m1:.1f}) Msun: N={len(b):3d}, med(v_tilde)={b['v_tilde'].median():.4f}")

# 2. Check Malmquist mass-separation correlation in sc!
rho_sm, p_sm = stats.spearmanr(sc["sep_au"], sc["m_tot"])
print(f"\n2. MASS-SEPARATION SELECTION BIAS in single-CMD pairs (N={len(sc)}):")
print(f"   Spearman(sep_au, m_tot) = {rho_sm:+.4f} (p={p_sm:.2e})")
for s0, s1 in [(200, 1000), (1000, 2500), (2500, 5000), (5000, 20000)]:
    b = sc[(sc["sep_au"] >= s0) & (sc["sep_au"] < s1)]
    print(f"   [{s0:5d},{s1:5d}) AU: N={len(b):3d} | med m_tot={b['m_tot'].median():.3f} | has_both_rv={b['has_both_rv'].mean():.3f} | med dist={b['dist_pc'].median():.1f} pc")

# 3. EMPIRICALLY RE-NORMALIZE v_tilde BY MASS-MATCHED NEWTONIAN CONTROL (eliminating ANY M_G-mass systematic!)
# Fit linear trend of log(v_tilde) vs log(m_tot) strictly inside Newtonian control [200, 1500) AU!
sl = stats.linregress(np.log10(nw["m_tot"]), np.log10(np.maximum(nw["v_tilde"], 1e-3)))
sc["v_tilde_mcorr"] = sc["v_tilde"] * (sc["m_tot"] / nw["m_tot"].median())**(-sl.slope)
print(f"\n3. MASS-DETRENDED (empirically calibrated on 200-1500 AU Newton ctrl, slope={sl.slope:+.3f}):")
ctrl_mc = sc[(sc["sep_au"] >= 200) & (sc["sep_au"] < 1000)]["v_tilde_mcorr"].values
for s0, s1 in [(200, 1000), (1000, 2500), (2500, 5000), (5000, 20000)]:
    b = sc[(sc["sep_au"] >= s0) & (sc["sep_au"] < s1)]["v_tilde_mcorr"].values
    p = stats.mannwhitneyu(b, ctrl_mc).pvalue if s0 > 200 else np.nan
    print(f"   [{s0:5d},{s1:5d}) AU: N={len(b):3d} | med={np.median(b):.4f} | boost={np.median(b)/np.median(ctrl_mc):.3f} (MW p={p:.2e})")

# 4. CHECK THE HIDDEN-SPECTROSCOPIC-BINARY / UNBOUND |dRV| >= 2.0 km/s CONTAMINANTS!
both_rv = sc[sc["has_both_rv"]].copy()
print(f"\n4. DIRECT DR4 |Delta RV| VETO ANATOMY (pairs where BOTH stars have DR4 RV, N={len(both_rv)}):")
for s0, s1 in [(200, 1000), (1000, 2500), (2500, 5000), (5000, 20000)]:
    b = both_rv[(both_rv["sep_au"] >= s0) & (both_rv["sep_au"] < s1)]
    bad = b[b["drv"] >= 2.0]
    ok = b[b["drv"] < 2.0]
    print(f"   [{s0:5d},{s1:5d}) AU: N={len(b):3d} | |dRV|>=2 km/s: {len(bad):2d} ({100*len(bad)/max(len(b),1):4.1f}%, med v_tilde={bad['v_tilde'].median() if len(bad)>0 else np.nan:.3f}) | |dRV|<2 km/s: {len(ok):3d} (med v_tilde={ok['v_tilde'].median() if len(ok)>0 else np.nan:.3f}, med sph0={ok['v_tilde_sph0'].median() if len(ok)>0 else np.nan:.3f})")

# 5. CHECK EFFECT OF EXACT PERSPECTIVE RV SUBTRACTION (v_tilde_sph0 vs v_tilde) ON GOLD |dRV|<2.0 PAIRS!
gold = both_rv[both_rv["drv"] < 2.0].copy()
print(f"\n5. PERSPECTIVE RV EFFECT ON GOLD |dRV|<2.0 km/s PAIRS (N={len(gold)}):")
for s0, s1 in [(200, 1000), (5000, 20000)]:
    b = gold[(gold["sep_au"] >= s0) & (gold["sep_au"] < s1)]
    diff_v = (b["v_tilde_sph0"] - b["v_tilde"]).abs()
    print(f"   [{s0:5d},{s1:5d}) AU (N={len(b):3d}): med v_naive={b['v_tilde_naive'].median():.4f} | med v_sph0={b['v_tilde_sph0'].median():.4f} | med v_exact={b['v_tilde'].median():.4f} | max |persp shift|={diff_v.max():.3f}")

# 6. INSPECT THE 6 ULTRA-PURE GOLD PAIRS AT [5000, 20000) AU WITH v_tilde > sqrt(2)!
hi_gold = gold[(gold["sep_au"] >= 5000) & (gold["sep_au"] < 20000) & (gold["v_tilde"] > np.sqrt(2))]
print(f"\n6. INSPECTING ALL {len(hi_gold)} GOLD (|dRV|<2 km/s, single-CMD, astrom-clean) PAIRS WITH v_tilde > sqrt(2) AT 5000-20000 AU:")
print(hi_gold[["sid1", "sid2", "dist_pc", "sep_au", "m_tot", "v_exact", "v_err", "v_tilde", "v_tilde_sph0", "drv", "drv_err", "min_dMG", "max_ruwe"]].to_string(index=False))

# 7. CHECK STRICTly NO-RV PAIRS vs HAS-RV PAIRS IN HIGH-MASS vs LOW-MASS AT 5000-20000 AU!
print("\n7. SPLITTING STRICT SINGLE-CMD [5000,20000) AU BY RV PRESENCE (FIXED MASS >= 1.1 M_sun!):")
hm = sc[sc["m_tot"] >= 1.1]
for lbl, msk in [
    ("High-mass ALL (N)", np.ones(len(hm), dtype=bool)),
    ("High-mass BOTH RV & |dRV|<2.0", hm["has_both_rv"] & (hm["drv"] < 2.0)),
    ("High-mass BOTH RV & |dRV|>=2.0 (hidden SB1/unbound!)", hm["has_both_rv"] & (hm["drv"] >= 2.0)),
    ("High-mass NO/ONE RV", ~hm["has_both_rv"]),
]:
    sub = hm[msk]
    nb = sub[(sub["sep_au"]>=200)&(sub["sep_au"]<1500)]
    mb = sub[(sub["sep_au"]>=5000)&(sub["sep_au"]<20000)]
    if len(nb) >= 5 and len(mb) >= 5:
        p = stats.mannwhitneyu(mb["v_tilde"], nb["v_tilde"]).pvalue
        print(f"   {lbl:52s}: Newt(N={len(nb):3d})={nb['v_tilde'].median():.4f} | Low-g(N={len(mb):3d})={mb['v_tilde'].median():.4f} | boost={mb['v_tilde'].median()/nb['v_tilde'].median():.3f} (p={p:.2e})")
