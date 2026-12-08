import requests, time
mirrors = [
    ("ESA", "https://gea.esac.esa.int/tap-server/tap/sync", "SELECT TOP 2 source_id FROM gaiadr4.gaia_source"),
    ("ARI", "https://gaia.ari.uni-heidelberg.de/tap/sync", "SELECT TOP 2 source_id FROM gaiadr4.gaia_source"),
    ("AIP", "https://gaia.aip.de/tap/sync", "SELECT TOP 2 source_id FROM gaiadr4.gaia_source"),
    ("SIMBAD", "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "SELECT TOP 2 main_id FROM basic"),
    ("VIZIER_H", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJ/908/L6&-out.max=2", None),
    ("CDN", "https://cdn.gea.esac.esa.int/Gaia/gdr4/Non-single_stars/NssMasses/", None),
]
for name, url, q in mirrors:
    t0 = time.time()
    try:
        if q:
            r = requests.post(url, data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q}, timeout=12)
        else:
            r = requests.get(url, timeout=12)
        first = r.text.strip().splitlines()[0][:90] if r.text.strip() else ""
        print(f"{name:9s} HTTP {r.status_code} ({time.time()-t0:.2f}s): {first}")
    except Exception as e:
        print(f"{name:9s} ERR ({time.time()-t0:.2f}s): {str(e)[:90]}")
