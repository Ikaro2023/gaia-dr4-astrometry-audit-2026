import os, requests
import numpy as np
import pandas as pd

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
rp = pd.read_parquet(os.path.join(DATA, "pair_m1_all68_vs_60ctrl_geom.parquet"))
h = rp[rp["is_heavy"] == 1].copy()
c = rp[rp["is_heavy"] == 0].copy()

print("=== FULL KEPLER CLOSURE (Gamma_K <= 1.0) AUDIT ACROSS ALL 68 HEAVY PAIR_M1 (m2 > 3 M_sun) vs 60 CONTROL ===")
print(f"Control (m2 < 1.5, N={len(c)}): Gamma_K <= 1.0: {(c['Gamma_K']<=1.0).sum()} ({100*(c['Gamma_K']<=1.0).mean():.1f}%), <= 1.5: {(c['Gamma_K']<=1.5).sum()} ({100*(c['Gamma_K']<=1.5).mean():.1f}%), > 5.0: {(c['Gamma_K']>5.0).sum()} ({100*(c['Gamma_K']>5.0).mean():.1f}%)")
print(f"Heavy   (m2 > 3.0, N={len(h)}): Gamma_K <= 1.0: {(h['Gamma_K']<=1.0).sum()} ({100*(h['Gamma_K']<=1.0).mean():.1f}%), <= 1.5: {(h['Gamma_K']<=1.5).sum()} ({100*(h['Gamma_K']<=1.5).mean():.1f}%), > 5.0: {(h['Gamma_K']>5.0).sum()} ({100*(h['Gamma_K']>5.0).mean():.1f}%)")
print(f"Heavy   Gamma_K quantiles: {np.round(np.quantile(h['Gamma_K'].dropna(), [0.05, 0.1, 0.25, 0.5, 0.75, 0.9]), 2)}")
print(f"Control Gamma_K quantiles: {np.round(np.quantile(c['Gamma_K'].dropna(), [0.05, 0.1, 0.25, 0.5, 0.75, 0.9]), 2)}")

# Compute exact Gamma_K lower bound (accounting for acceleration error!)
ad_err = np.hypot(h["acceleration_ra_diff_error"], h["acceleration_dec_diff_error"])
h["Gamma_K_err"] = h["Gamma_K"] * (ad_err / h["ad_mas"])
h["Gamma_K_3sig_lo"] = (h["Gamma_K"] - 3.0 * h["Gamma_K_err"])
print(f"Heavy systems VIOLATING Newton's Law at >3 sigma (Gamma_K - 3*err > 1.0): {(h['Gamma_K_3sig_lo'] > 1.0).sum()} / {len(h)} ({100*(h['Gamma_K_3sig_lo']>1.0).mean():.1f}%)!")

surv = h[h["Gamma_K_3sig_lo"] <= 1.5].sort_values("Gamma_K")
print(f"\nALL Heavy PAIR_M1 systems NOT violating Newton's Law at 3 sigma (Gamma_K_3sig_lo <= 1.5): N={len(surv)} / {len(h)}:")
print(surv[["source_id", "source_id_secondary", "ra_primary", "dec_primary", "dist_pc", "sep_arcsec", "separation_au", "m1", "m2", "M2_min_a1", "Gamma_K", "Gamma_K_err", "max_tuwe", "flag_mass"]].to_string(index=False))

# Check Tokovinin MSC & WDS on Harvard VizieR for ALL surviving Gamma_K_3sig_lo <= 1.5 candidates!
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
print("\n=== CHECKING TOKOVININ MSC + WDS + HIP FOR ALL KEPLER-CONSISTENT SURVIVORS ===")
for _, r in surv.iterrows():
    coord = f"{r['ra_primary']:.5f} {r['dec_primary']:+.5f}"
    hits = []
    for lbl, cat in [("MSC", "J/ApJS/235/6"), ("WDS", "B/wds/wds"), ("HIP", "I/239/hip_main")]:
        try:
            resp = requests.get(VIZ, params={"-source": cat, "-c": coord, "-c.rs": 25, "-out.max": 3}, timeout=8)
            ls = [l for l in resp.text.splitlines() if l.strip() and not l.startswith("#") and not set(l.replace("\t","").strip()) <= {"-"}]
            if len(ls) >= 3:
                hdr = [x.strip() for x in ls[0].split("\t")]
                d = {k: v for k, v in zip(hdr, [x.strip() for x in ls[2].split("\t")]) if v}
                hits.append(f"{lbl}:{str(d)[:160]}")
        except Exception:
            pass
    print(f"  {int(r['source_id'])} (d={r['dist_pc']:.1f}pc, m2={r['m2']:.2f}, GK={r['Gamma_K']:.2f}): {'; '.join(hits) if hits else 'NO MSC/WDS/HIP match'}")
