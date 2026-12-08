import requests, re

CDN = "https://cdn.gea.esac.esa.int/"
for path in ["Gaia/gdr4/", "Gaia/gdr4/Golden_sample/", "Gaia/gdr4/Non-single_stars/", "Gaia/gdr4/Variability/", "Gaia/gdr4/All-source/", "Gaia/gdr4/Epoch_photometry/", "Gaia/gdr4/Photometry/", "Gaia/gdr4/Astrophysical_parameters/", "Gaia/gdr4/Performance_verification/"]:
    try:
        r = requests.get(CDN + path, timeout=10)
        links = re.findall(r'href=["\']([^"\']+)["\']', r.text)
        links = [x for x in links if not x.startswith("?") and not x.startswith("/") and x not in ("../", "./")]
        print(f"{path}: HTTP {r.status_code} ({len(links)} items) -> {links[:20]}")
    except Exception as e:
        print(f"{path}: ERR {e}")

print("\n=== TAP CHECKS ===")
taps = [
    ("ESA TAP", "https://gea.esac.esa.int/tap-server/tap/sync", "SELECT TOP 5 table_name FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.%'"),
    ("ARI TAP", "https://gaia.ari.uni-heidelberg.de/tap/sync", "SELECT TOP 5 table_name FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.%'"),
    ("VizieR TAP", "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync", "SELECT TOP 5 table_name FROM tap_schema.tables WHERE table_name LIKE '%J/A+A/638/A131%'"),
    ("SIMBAD TAP", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync", "SELECT TOP 2 main_id, rvz_radvel FROM basic WHERE main_id = 'Wolf 489'"),
]
for name, url, q in taps:
    try:
        r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": q}, timeout=12)
        print(f"{name}: HTTP {r.status_code} -> {r.text[:250].replace(chr(10),' ')}")
    except Exception as e:
        print(f"{name}: ERR {e}")
