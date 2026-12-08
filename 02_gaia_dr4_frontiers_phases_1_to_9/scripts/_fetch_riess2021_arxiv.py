import requests, tarfile, io, re, os
url = "https://arxiv.org/e-print/2012.08534"
r = requests.get(url, timeout=30, headers={"User-Agent": "GaiaDR4-Research/1.0"})
print("arXiv HTTP", r.status_code, "bytes:", len(r.content))
out_dir = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\data\riess2021_src"
os.makedirs(out_dir, exist_ok=True)
try:
    with tarfile.open(fileobj=io.BytesIO(r.content), mode="r:*") as tf:
        names = tf.getnames()
        print("Tar members:", names)
        for m in tf.getmembers():
            if m.isfile() and (m.name.endswith(".tex") or m.name.endswith(".txt") or m.name.endswith(".dat") or m.name.endswith(".csv")):
                data = tf.extractfile(m).read()
                p = os.path.join(out_dir, os.path.basename(m.name))
                with open(p, "wb") as fp:
                    fp.write(data)
                print("  Extracted:", p, len(data))
except Exception as e:
    print("Not tar:", e)
    p = os.path.join(out_dir, "2012.08534.tex")
    import gzip
    try:
        data = gzip.decompress(r.content)
    except Exception:
        data = r.content
    with open(p, "wb") as fp:
        fp.write(data)
    print("  Saved raw:", p, len(data))
