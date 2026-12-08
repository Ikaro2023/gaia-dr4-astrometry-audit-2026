import requests, json

def tap_query(url, q, timeout=30):
    r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": q}, timeout=timeout)
    r.raise_for_status()
    return r.json()

print("=== ESA GAIA DR4 TABLES ===")
esa = tap_query("https://gea.esac.esa.int/tap-server/tap/sync",
                "SELECT table_name, size FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.%' ORDER BY table_name")
tables = [(row[0], row[1]) for row in esa["data"]]
print(f"Total gaiadr4 tables on ESA TAP: {len(tables)}")
for t, sz in tables:
    print(f"  {t:55s} rows={sz}")

print("\n=== EXTERNAL MIRROR CHECKS ===")
tests = [
    ("Harvard VizieR SPY J/A+A/638/A131", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A+A/638/A131&-out.max=5"),
    ("Harvard VizieR GF21 J/MNRAS/508/3877", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/MNRAS/508/3877&-out.max=5"),
    ("Harvard VizieR SH0ES Riess22 J/ApJ/934/L7", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJ/934/L7&-out.max=5"),
    ("Harvard VizieR Riess21 MW Cepheids J/ApJ/908/L6", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJ/908/L6&-out.max=5"),
    ("Harvard SIMBAD TAP", "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+2+main_id,rvz_radvel+FROM+basic+WHERE+main_id='Wolf+489'"),
]
for name, url in tests:
    try:
        r = requests.get(url, timeout=15)
        snippet = r.text[:220].replace("\n", " | ")
        print(f"  {name}: HTTP {r.status_code} -> {snippet}")
    except Exception as e:
        print(f"  {name}: ERR {e}")

# Also check if gaiadr4 has datalink or epoch_photometry/epoch_astrometry CDN indices
print("\n=== CDN EXTRA TABLE INDEX PROBE ===")
cdn_candidates = [
    "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample",
    "Gaia/gdr4/Golden_sample/EpochPhotometryGoldenSample",
    "Gaia/gdr4/Golden_sample/XpEpochSpectrumGoldenSample",
    "Gaia/gdr4/Golden_sample/RvsEpochSpectrumGoldenSample",
    "Gaia/gdr4/Epoch_photometry",
    "Gaia/gdr4/Photometry/EpochPhotometry",
    "Gaia/gdr4/Variability/EpochPhotometry",
    "Gaia/gdr4/All-source/EpochPhotometry",
    "Gaia/gdr4/All-source/EpochAstrometry",
    "Gaia/gdr4/Astrophysical_parameters/AstrophysicalParameters",
    "Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit",
]
for p in cdn_candidates:
    try:
        r = requests.head(f"https://cdn.gea.esac.esa.int/{p}/_data_file_sizes.txt", timeout=8)
        print(f"  CDN {p:60s}: HTTP {r.status_code}")
    except Exception as e:
        print(f"  CDN {p:60s}: ERR {e}")
