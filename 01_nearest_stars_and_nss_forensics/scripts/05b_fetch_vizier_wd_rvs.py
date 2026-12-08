import requests, re

dirs = [
    "https://cdsarc.cds.unistra.fr/ftp/J/ApJ/712/585/",
    "https://cdsarc.cds.unistra.fr/ftp/J/A+A/638/A131/",
    "https://cdsarc.cds.unistra.fr/ftp/J/A+A/447/173/",
    "https://cdsarc.cds.unistra.fr/ftp/J/ApJ/596/477/",
    "https://cdsarc.cds.unistra.fr/ftp/J/MNRAS/469/2102/",
    "https://cdsarc.cds.unistra.fr/ftp/J/ApJ/898/84/",
    "https://cdsarc.cds.unistra.fr/ftp/J/MNRAS/482/4570/",
]
for d in dirs:
    try:
        r = requests.get(d, timeout=10)
        files = re.findall(r'href="([^"]+\.(?:dat|txt|gz|fits|csv))"', r.text)
        print(f"{d[34:]:25s}: HTTP {r.status_code} | files={files[:8]}")
    except Exception as e:
        print(f"{d[34:]:25s}: ERR {e}")
