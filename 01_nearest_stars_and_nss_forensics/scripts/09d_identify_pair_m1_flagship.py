import requests
import pandas as pd
import numpy as np

VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
coord = "81.221977 +67.661018" # 484349582303865088 (PAIR_M1 Flagship, 70.5 pc, m2=7.16 M_sun!)

print("=== IDENTIFYING PAIR_M1 FLAGSHIP 484349582303865088 (81.22198 +67.66102) IN HARVARD VIZIER ===")
for lbl, cat in [
    ("HIP", "I/239/hip_main"),
    ("TYC2", "I/259/tyc2"),
    ("WDS", "B/wds/wds"),
    ("ORB6", "J/AJ/122/3472"),
    ("SB9", "B/sb9/main"),
    ("MSC_Tokovinin", "J/ApJS/235/6"),
    ("2MASS", "II/246/out"),
    ("WISE", "II/328/allwise"),
    ("ROSAT", "IX/10A/1rxs"),
    ("GALEX", "II/335/galex_ais"),
]:
    try:
        r = requests.get(VIZ, params={"-source": cat, "-c": coord, "-c.rs": 30, "-out.max": 5}, timeout=12)
        lines = [l for l in r.text.splitlines() if l.strip() and not l.startswith("#") and not set(l.replace("\t","").strip()) <= {"-"}]
        if len(lines) >= 3:
            hdr = [c.strip() for c in lines[0].split("\t")]
            print(f"\n[{lbl} ({cat})]: {len(lines)-2} hit(s)")
            for row_l in lines[2:]:
                d = dict(zip(hdr, [x.strip() for x in row_l.split("\t")]))
                # compact print non-empty
                non_e = {k: v for k, v in d.items() if v}
                print("  ", str(non_e)[:320])
        else:
            print(f"[{lbl:14s}]: 0 hits")
    except Exception as e:
        print(f"[{lbl:14s}]: ERR {e}")

# Also query SIMBAD via Strasbourg ASCII for exact name at coordinates!
try:
    r = requests.get("https://simbad.cds.unistra.fr/simbad/sim-coo", params={"Coord": "05 24 53.27 +67 39 39.7", "Radius": "30", "Radius.unit": "arcsec", "output.format": "ASCII"}, timeout=10)
    print("\n=== SIMBAD CONE SEARCH ===")
    for l in r.text.splitlines()[:25]:
        print(" ", l)
except Exception as e:
    print("SIMBAD err:", e)
