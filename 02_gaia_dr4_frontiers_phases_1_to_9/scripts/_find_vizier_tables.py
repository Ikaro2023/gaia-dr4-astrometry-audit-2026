import requests, io, pandas as pd
url = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
q = """SELECT table_name, description FROM TAP_SCHEMA.tables
WHERE table_name LIKE 'J/ApJ/908/L6%' OR table_name LIKE 'J/ApJ/934/L7%'
   OR table_name LIKE 'J/A+A/638/A131%' OR table_name LIKE 'J/ApJ/596/477%'
   OR table_name LIKE 'J/ApJ/899/146%' OR table_name LIKE 'J/ApJ/913/38%'
ORDER BY table_name"""
r = requests.post(url, data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q}, timeout=25)
print("HTTP", r.status_code)
print(r.text[:3000])
