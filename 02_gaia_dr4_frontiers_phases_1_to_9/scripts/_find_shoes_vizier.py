import requests, re
# Search Harvard VizieR catalogs by author Riess + Cepheids!
r = requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-words": "Riess Cepheids Milky Way", "-meta": "", "-out.max": "20"}, timeout=20)
for ln in r.text.splitlines():
    if ln.startswith("#Name:") or ln.startswith("#Title:") or "Riess" in ln:
        print(ln[:140])
print("--- Also check J/A+A/638/A131/tableb1 ---")
r2 = requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-source": "J/A+A/638/A131/tableb1", "-out.max": "3"}, timeout=20)
for ln in r2.text.splitlines():
    if not ln.startswith("#") and ln.strip():
        print(" ", ln[:140])
