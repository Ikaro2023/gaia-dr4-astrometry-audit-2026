import os, requests
import pandas as pd

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"

def fetch_viz(cat, out_max=2000):
    r = requests.get(VIZ, params={"-source": cat, "-out.max": out_max}, timeout=30)
    lines = [l for l in r.text.splitlines() if l.strip() and not l.startswith("#")]
    # Find header + units + dashes
    if len(lines) < 4:
        return pd.DataFrame()
    hdr = [c.strip() for c in lines[0].split("\t")]
    # skip units (line 1) and dashes (line 2)
    rows = []
    for l in lines[3:]:
        if set(l.replace("\t", "").strip()) <= {"-"}: continue
        parts = l.split("\t")
        if len(parts) == len(hdr):
            rows.append([p.strip() for p in parts])
    df = pd.DataFrame(rows, columns=hdr)
    for c in df.columns:
        try: df[c] = pd.to_numeric(df[c])
        except Exception: pass
    return df

# 1. Falcon+2010 (J/ApJ/712/585/table1) - 449 DA WDs with exact apparent velocities Adp-V!
f10 = fetch_viz("J/ApJ/712/585/table1", out_max=2000)
print(f"Falcon+2010 (J/ApJ/712/585/table1): shape={f10.shape}, cols={list(f10.columns)}")
if len(f10) > 0:
    f10.to_parquet(os.path.join(DATA, "vizier_falcon2010_wd_rv.parquet"))
    print(f10.head(3).to_string(index=False))

# 2. Pauli+2006 (J/A+A/447/173) - 398 WDs with RV!
p06 = fetch_viz("J/A+A/447/173/table1", out_max=2000)
print(f"Pauli+2006 (J/A+A/447/173/table1): shape={p06.shape}, cols={list(p06.columns)}")
if len(p06) > 0:
    p06.to_parquet(os.path.join(DATA, "vizier_pauli2006_wd_rv.parquet"))

# 3. Napiwotzki+2020 SPY RV catalog (J/A+A/638/A131/tablea1 or list all tables in J/A+A/638/A131!)
for t in ["J/A+A/638/A131/table2", "J/A+A/638/A131/table3", "J/A+A/638/A131/tablea1", "J/A+A/638/A131/tablea2", "J/A+A/638/A131/catalog", "J/A+A/638/A131/rvs"]:
    d = fetch_viz(t, out_max=10)
    if len(d) > 0:
        print(f"  FOUND {t}: shape={d.shape}, cols={list(d.columns)}")

# 4. Also check Falcon+2012 (DB white dwarfs: J/ApJ/757/116) and Chandra+2020 (J/ApJ/899/146) and Zuckerman+2003/2013
for t in ["J/ApJ/757/116", "J/ApJ/899/146", "J/MNRAS/497/130", "J/ApJ/856/L10", "J/A+A/583/A86"]:
    d = fetch_viz(t, out_max=5)
    if len(d) > 0:
        print(f"  FOUND {t}: shape={d.shape}, cols={list(d.columns)[:12]}")
