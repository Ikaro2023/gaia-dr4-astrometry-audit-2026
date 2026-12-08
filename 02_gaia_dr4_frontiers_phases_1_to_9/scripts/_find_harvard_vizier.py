import requests, re
for cat in ["J/ApJ/908/L6", "J/ApJ/934/L7", "J/A+A/638/A131", "J/ApJ/596/477", "J/ApJ/899/146", "J/ApJ/926/165"]:
    r = requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-source": cat, "-out.max": "3"}, timeout=20)
    hdrs = [ln for ln in r.text.splitlines() if ln.startswith("#Table") or ln.startswith("#Name:") or (not ln.startswith("#") and "\t" in ln)]
    print(f"=== {cat} (len={len(r.text)}) ===")
    for h in hdrs[:10]:
        print(" ", h[:140])
