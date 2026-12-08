import os, requests
import pandas as pd
import xml.etree.ElementTree as ET

DATA = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
CDN = "https://cdn.gea.esac.esa.int/"
NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}

# Download ALL VariCepheid parquet files from ESA CDN (19,339 Cepheids!)
r = requests.get("https://gaia-dr4.eu-1.cdn77-storage.com/?prefix=Gaia/gdr4/Variability/VariCepheid/data/", timeout=20)
root = ET.fromstring(r.text)
files = [(ct.find("s3:Key", NS).text, int(ct.find("s3:Size", NS).text)) for ct in root.findall(".//s3:Contents", NS) if ct.find("s3:Key", NS).text.endswith(".parquet")]
print(f"VariCepheid CDN: {len(files)} files, total MB={sum(x[1] for x in files)/1e6:.2f}")
if len(files) > 0 and sum(x[1] for x in files) < 50_000_000:
    dfs = []
    for k, sz in files:
        rr = requests.get(CDN + k, timeout=60)
        rr.raise_for_status()
        tmp = os.path.join(DATA, f"vc_{os.path.basename(k)}")
        with open(tmp, "wb") as f:
            f.write(rr.content)
        dfs.append(pd.read_parquet(tmp))
    vc = pd.concat(dfs, ignore_index=True)
    vc.to_parquet(os.path.join(DATA, "vari_cepheid_all.parquet"))
    print(f"Saved vari_cepheid_all.parquet: shape={vc.shape}")
    print("  types:", vc["type_best_classification"].value_counts(dropna=False).to_dict())

# Also download NssOrbitalAlternativeValidationCriteriaK2A0 (2-planet candidates!)
r2 = requests.get("https://gaia-dr4.eu-1.cdn77-storage.com/?prefix=Gaia/gdr4/Performance_verification/NssOrbitalAlternativeValidationCriteriaK2A0/data/", timeout=20)
root2 = ET.fromstring(r2.text)
f2 = [(ct.find("s3:Key", NS).text, int(ct.find("s3:Size", NS).text)) for ct in root2.findall(".//s3:Contents", NS) if ct.find("s3:Key", NS).text.endswith(".parquet")]
print(f"K2A0 CDN: {len(f2)} files, total KB={sum(x[1] for x in f2)/1024:.1f}")
if len(f2) > 0:
    rr = requests.get(CDN + f2[0][0], timeout=60)
    rr.raise_for_status()
    p2 = os.path.join(DATA, "NssOrbitalAlternativeValidationCriteriaK2A0.parquet")
    with open(p2, "wb") as f:
        f.write(rr.content)
    k2 = pd.read_parquet(p2)
    print(f"Saved K2A0: shape={k2.shape}, cols={list(k2.columns)[:15]}")

# Also check GbmsMultiples (bright/golden binary multiples!) & AstrometricSatelliteDetections
for pv in ["GbmsMultiples", "AstrometricSatelliteDetections"]:
    rx = requests.get(f"https://gaia-dr4.eu-1.cdn77-storage.com/?prefix=Gaia/gdr4/Performance_verification/{pv}/data/", timeout=20)
    rootx = ET.fromstring(rx.text)
    fx = [(ct.find("s3:Key", NS).text, int(ct.find("s3:Size", NS).text)) for ct in rootx.findall(".//s3:Contents", NS) if ct.find("s3:Key", NS).text.endswith(".parquet")]
    print(f"{pv} CDN: {len(fx)} files, total KB={sum(x[1] for x in fx)/1024:.1f}")
    if len(fx) > 0 and sum(x[1] for x in fx) < 15_000_000:
        rr = requests.get(CDN + fx[0][0], timeout=60)
        rr.raise_for_status()
        px = os.path.join(DATA, f"{pv}.parquet")
        with open(px, "wb") as f:
            f.write(rr.content)
        dx = pd.read_parquet(px)
        print(f"  Saved {pv}: shape={dx.shape}, cols={list(dx.columns)[:15]}")
