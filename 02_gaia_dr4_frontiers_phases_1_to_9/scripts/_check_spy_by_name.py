import requests
for nm in ["WD1334+039", "WD0839-327", "WD0752-676", "WD2359-434", "WD0046+051", "WD0738-172"]:
    r = requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
                     params={"-source": "J/A+A/638/A131/tableb1", "Name": nm, "-out.max": "20"}, timeout=20)
    lines = [ln for ln in r.text.splitlines() if not ln.startswith("#") and ln.strip()]
    if len(lines) > 3:
        print(f"=== {nm} ===")
        for ln in lines[:10]:
            print(" ", ln[:150])
