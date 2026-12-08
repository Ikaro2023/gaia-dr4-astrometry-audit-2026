import requests
for cat in ["J/A+A/638/A131", "J/ApJ/908/L6", "J/ApJ/934/L7", "J/ApJ/596/477", "J/ApJ/899/146"]:
    r = requests.get("https://vizier.cfa.harvard.edu/viz-bin/votable", params={"-source": cat, "-meta": ""}, timeout=20)
    import re
    tables = re.findall(r'<TABLE[^>]+name="([^"]+)"', r.text)
    print(f"{cat:18s} -> tables: {tables}")
