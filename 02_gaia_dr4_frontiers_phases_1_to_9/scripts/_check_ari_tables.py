import requests, io, pandas as pd
r = requests.post("https://gaia.ari.uni-heidelberg.de/tap/sync",
                  data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":"SELECT table_name FROM TAP_SCHEMA.tables WHERE schema_name='gaiadr4' ORDER BY table_name"},
                  timeout=20)
print("HTTP", r.status_code)
df = pd.read_csv(io.StringIO(r.text))
print(f"Total ARI gaiadr4 tables: {len(df)}")
for t in df["table_name"].tolist():
    if any(k in t for k in ["gaia_source", "all_source", "nss_", "vari_", "bh_", "exo"]):
        print(" ", t)
