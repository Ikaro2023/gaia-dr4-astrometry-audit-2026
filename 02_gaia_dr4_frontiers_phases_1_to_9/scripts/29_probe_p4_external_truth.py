"""Fast 5-second probe of external non-Gaia bright-star parallax truth catalogs on Harvard VizieR & Golden Sample known orbits."""
import os, sys, requests
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

print("=== 1. EXTERNAL BRIGHT-STAR PARALLAX TRUTH CATALOGS ON HARVARD VIZIER ===", flush=True)
cats = [
    ("Graczyk19_DEB", "J/ApJ/872/85"),
    ("Graczyk21_DEB", "J/A+A/649/A109"),
    ("Stassun18_EB", "J/ApJ/862/61"),
    ("Zinn19_APOKASC", "J/ApJ/878/136"),
    ("Xu19_VLBI", "J/ApJ/875/114"),
    ("Petrov19_VLBI", "J/MNRAS/485/88"),
    ("Lindegren20_VLBI", "J/A+A/633/A1"),
    ("Milliquas_Q", "VII/290/catalog"),
]
for nm, cat in cats:
    try:
        df = dl.vizier_tsv_df({"-source": cat, "-out.max": "3"}, timeout=15)
        print(f"  {nm:18s} ({cat:16s}): rows={len(df)}, cols={list(df.columns)[:10]}", flush=True)
    except Exception as e:
        print(f"  {nm:18s} ({cat:16s}): ERR {str(e)[:80]}", flush=True)

print("\n=== 2. KNOWN NSS ORBITS IN ARI_TAP FOR GATE P2-D REAL-STAR POSITIVE VALIDATION ===", flush=True)
try:
    df_o = dl.tap_df("SELECT TOP 5 source_id, solution_type, period, significance, parallax FROM gaiadr4.nss_two_body_orbit WHERE solution_type='AstroSpectroSB1' AND period BETWEEN 20 AND 300 AND significance > 25", endpoint=dl.ARI_TAP, timeout=15)
    print(f"  ARI_TAP AstroSpectroSB1 sample: {len(df_o)} rows -> {df_o.head(3).to_dict('records')}", flush=True)
except Exception as e:
    print(f"  ARI_TAP NSS probe err: {str(e)[:100]}", flush=True)
