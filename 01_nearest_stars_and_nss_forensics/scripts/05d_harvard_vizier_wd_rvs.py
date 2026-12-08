import requests
import pandas as pd
import numpy as np

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
nsd = pd.read_parquet(f"{DATA}\\NearestStarsDynamics.parquet")
wds = nsd[(nsd["model_type"] == "lin") & (nsd["objtype"] == "WD")].sort_values("rv_astrom_error")

# Test Harvard CfA VizieR mirror & Strasbourg TAP for Falcon+2010 (J/ApJ/712/585), Napiwotzki+2020 (J/A+A/638/A131), Zuckerman+2003 (J/ApJ/596/477), Pauli+2006 (J/A+A/447/173), Chandra+2020, Anguiano+2017 (J/MNRAS/469/2102)
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
cats = [
    ("Falcon2010", "J/ApJ/712/585"),
    ("Napiwotzki2020", "J/A+A/638/A131"),
    ("Pauli2006", "J/A+A/447/173"),
    ("Zuckerman2003", "J/ApJ/596/477"),
    ("Anguiano2017", "J/MNRAS/469/2102"),
    ("Giammichele2012", "J/ApJS/199/29"),
    ("Holberg2016", "J/MNRAS/462/2295"),
]
for lbl, cat in cats:
    try:
        r = requests.get(VIZ, params={"-source": cat, "-out.max": 3}, timeout=12)
        lines = [l for l in r.text.splitlines() if l and not l.startswith("#")]
        print(f"{lbl:16s} ({cat:16s}): HTTP {r.status_code}, lines={len(lines)} | hdr={lines[0][:90] if lines else 'NONE'}")
    except Exception as e:
        print(f"{lbl:16s}: ERR {e}")

# Query Harvard VizieR by coordinates (120 arcsec box -> accounts for 20-yr high PM!) across ALL WD RV catalogs for each of our 19 NSD WDs!
print("\n=== COORDINATE CONE SEARCH (180 arcsec) IN HARVARD VIZIER FOR ALL 19 NSD WDs ===")
for _, w in wds.head(15).iterrows():
    coord = f"{w['ra']:.5f} {w['dec']:+.5f}"
    hits = []
    for lbl, cat in [("Falcon10", "J/ApJ/712/585"), ("Napiw20", "J/A+A/638/A131"), ("Pauli06", "J/A+A/447/173"), ("Zuck03", "J/ApJ/596/477")]:
        try:
            r = requests.get(VIZ, params={"-source": cat, "-c": coord, "-c.rs": 180, "-out.max": 3}, timeout=10)
            lines = [l for l in r.text.splitlines() if l.strip() and not l.startswith("#") and not l.startswith("-")]
            if len(lines) >= 3:
                hdr = lines[0].split("\t")
                row = lines[2].split("\t")
                d = dict(zip(hdr, row))
                hits.append(f"{lbl}:{d}")
        except Exception:
            pass
    print(f"{w['common_name']:18s} (rv_astrom={w['rv_astrom']:+7.2f}±{w['rv_astrom_error']:5.2f}, grav={w['grav_shift']:5.2f}): {len(hits)} hits")
    for h in hits:
        print(f"    {h[:220]}")
