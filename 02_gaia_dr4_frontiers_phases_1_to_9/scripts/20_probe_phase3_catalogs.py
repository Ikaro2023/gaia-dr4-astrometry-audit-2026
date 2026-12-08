import os, sys, re, requests
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

print("=== 1. ESA CDN GAIA DR4 DIRECTORIES ===", flush=True)
for sub in ["Gaia/gdr4/", "Gaia/gdr4/Epoch_astrometry/", "Gaia/gdr4/Non-single_stars/", "Gaia/gdr4/Extragalactic/", "Gaia/gdr4/Variability/"]:
    try:
        r = requests.get(dl.CDN + sub, timeout=15)
        links = [m for m in re.findall(r'href="([^"]+/)"', r.text) if not m.startswith("..")]
        print(f"  {sub:36s} -> {links}", flush=True)
    except Exception as e:
        print(f"  {sub:36s} -> ERR {e}", flush=True)

print("\n=== 2. VAN MAANEN 2 IN FULL EPOCH ASTROMETRY? ===", flush=True)
vma2 = 2552928187080872832
for pref in ["Gaia/gdr4/Epoch_astrometry/EpochAstrometry", "Gaia/gdr4/Epoch_astrometry/EpochAstrometryGoldenSample"]:
    try:
        fm = dl.find_shards_for_ids(pref, [vma2])
        print(f"  {pref}: {fm}", flush=True)
    except Exception as e:
        print(f"  {pref}: ERR {e}", flush=True)

print("\n=== 3. HARVARD VIZIER EXTERNAL TRUTH TABLES ===", flush=True)
for cat in ["J/ApJS/235/6", "J/ApJS/254/42", "J/A+A/667/A148", "B/sb9", "B/wds", "VII/290", "VII/289", "J/AJ/163/178", "J/ApJS/269/9"]:
    try:
        r = requests.get(f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source={cat}&-out.max=1", timeout=20)
        tables = [l for l in r.text.splitlines() if l.startswith("#Table") or l.startswith("#RESOURCE") or l.startswith("#Name:")]
        print(f"  {cat:16s} -> {tables[:5]}", flush=True)
    except Exception as e:
        print(f"  {cat:16s} -> ERR {e}", flush=True)
