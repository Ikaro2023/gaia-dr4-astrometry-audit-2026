import os, re, io, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
import pandas as pd
import pyarrow.parquet as pq

CDN = "https://cdn.gea.esac.esa.int/"
CACHE_DIR = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data\cdn_cache"
os.makedirs(CACHE_DIR, exist_ok=True)

_INDEX_CACHE = {}

def source_id_to_hpx_key(sid: int) -> str:
    h12 = int(sid) >> 35
    bp, rem = divmod(h12, 4**12)
    digits = []
    for _ in range(12):
        digits.append(str(rem & 3))
        rem >>= 2
    return "0123456789AB"[bp] + "".join(reversed(digits))

def get_table_index(table_path: str):
    """Returns dict mapping region_prefix -> list of (rel_path, size_bytes)."""
    if table_path in _INDEX_CACHE:
        return _INDEX_CACHE[table_path]
    safe = table_path.strip("/").replace("/", "_")
    idx_file = os.path.join(CACHE_DIR, f"idx_{safe}.txt")
    if os.path.exists(idx_file):
        text = open(idx_file, "r", encoding="utf-8").read()
    else:
        url = CDN + table_path.strip("/") + "/_data_file_sizes.txt"
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        text = r.text
        open(idx_file, "w", encoding="utf-8").write(text)
    reg_map = {}
    all_files = []
    for line in text.strip().splitlines():
        parts = line.split("\t")
        rel = parts[0].lstrip("./")
        sz = int(parts[1]) if len(parts) > 1 else 0
        m = re.search(r"region=([^/]+)", rel)
        if m:
            reg = m.group(1)
            reg_map.setdefault(reg, []).append((rel, sz))
            all_files.append((reg, rel, sz))
    _INDEX_CACHE[table_path] = (reg_map, all_files)
    return reg_map, all_files

def find_shards_for_ids(table_path: str, source_ids):
    """Map each source_id to its exact CDN parquet file(s) using longest prefix match."""
    reg_map, _ = get_table_index(table_path)
    file_to_ids = {}
    for sid in source_ids:
        key = source_id_to_hpx_key(int(sid))
        matched = None
        # Regions have length 2 to 8
        for L in range(min(len(key), 10), 0, -1):
            pref = key[:L]
            if pref in reg_map:
                matched = reg_map[pref]
                break
        if matched:
            for rel, sz in matched:
                file_to_ids.setdefault(rel, set()).add(int(sid))
    return file_to_ids

def _fetch_one_parquet(url, columns=None, filter_ids=None, id_col="source_id", max_bytes=None):
    for att in range(3):
        try:
            r = requests.get(url, timeout=60)
            if r.status_code == 200:
                buf = io.BytesIO(r.content)
                pf = pq.ParquetFile(buf)
                avail = set(pf.schema_arrow.names)
                use_cols = [c for c in columns if c in avail] if columns else None
                tbl = pf.read(columns=use_cols)
                df = tbl.to_pandas()
                if filter_ids is not None and id_col in df.columns:
                    df = df[df[id_col].isin(filter_ids)]
                return df
        except Exception as e:
            if att == 2:
                print(f"  CDN fetch err {url[-45:]}: {e}")
        time.sleep(1.5 * (att + 1))
    return pd.DataFrame()

def fetch_ids_from_cdn(table_path: str, source_ids, columns=None, id_col="source_id", max_workers=12):
    """Fetch exact rows for source_ids from ESA Gaia DR4 Parquet CDN."""
    file_to_ids = find_shards_for_ids(table_path, source_ids)
    if not file_to_ids:
        return pd.DataFrame()
    base = CDN + table_path.strip("/") + "/"
    dfs = []
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = {
            ex.submit(_fetch_one_parquet, base + rel, columns, sids, id_col): rel
            for rel, sids in file_to_ids.items()
        }
        for f in as_completed(futs):
            d = f.result()
            if d is not None and len(d) > 0:
                dfs.append(d)
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()

def fetch_shards_sample(table_path: str, regions, columns=None, max_workers=12):
    """Fetch full shards for a list of region prefixes."""
    reg_map, _ = get_table_index(table_path)
    base = CDN + table_path.strip("/") + "/"
    urls = []
    for reg in regions:
        for rel, sz in reg_map.get(reg, []):
            urls.append(base + rel)
    dfs = []
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = [ex.submit(_fetch_one_parquet, u, columns, None) for u in urls]
        for f in as_completed(futs):
            d = f.result()
            if d is not None and len(d) > 0:
                dfs.append(d)
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
