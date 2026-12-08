"""4-second schema-only probe before writing & git-locking scripts 30, 31, 32."""
import os, sys, requests
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

for nm, cat in [("Graczyk19", "J/ApJ/872/85"), ("Graczyk21", "J/A+A/649/A109"), ("Stassun21_EB", "J/ApJ/907/L33"), ("Zinn19", "J/ApJ/878/136"), ("Xu19", "J/ApJ/875/114")]:
    r = requests.get(f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source={cat}&-out.max=2", timeout=15)
    tlines = [l for l in r.text.splitlines() if l.startswith("#Name:") or l.startswith("#Table")]
    df = dl.vizier_tsv_df({"-source": cat, "-out.max": "500"}, timeout=20)
    print(f"{nm:14s} ({cat:16s}): N={len(df):4d} | tables={tlines[:3]} | cols={list(df.columns)[:14]}", flush=True)
    if len(df) > 0:
        print("   sample:", df.head(2).to_dict("records"), flush=True)
