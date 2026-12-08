import os, re, io, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
import pandas as pd
import pyarrow.parquet as pq

CDN = "https://cdn.gea.esac.esa.int/"
CACHE_DIR = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data\cdn_cache"
os.makedirs(CACHE_DIR, exist_ok=True)
_INDEX_CACHE = {}

class CachedHTTPRangeFile(io.RawIOBase):
    """Fast HTTP Range reader with tail-footer prefetch + large chunk read-ahead."""
    def __init__(self, url, length=None, session=None, timeout=30, tail_prefetch=262144):
        self.url = url
        self.session = session or requests.Session()
        self.timeout = timeout
        if length is None or length <= 0:
            r = self.session.head(url, timeout=timeout)
            r.raise_for_status()
            length = int(r.headers["Content-Length"])
        self.length = length
        self.pos = 0
        self.bytes_read = 0
        # Prefetch tail (Parquet footer!) in 1 request so PyArrow footer parsing takes 0 extra round-trips!
        self._tail_start = max(0, self.length - tail_prefetch)
        r = self.session.get(url, headers={"Range": f"bytes={self._tail_start}-{self.length-1}"}, timeout=timeout)
        r.raise_for_status()
        self._tail_buf = r.content
        self.bytes_read += len(self._tail_buf)

    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos

    def seek(self, offset, whence=io.SEEK_SET):
        if whence == io.SEEK_SET: self.pos = offset
        elif whence == io.SEEK_CUR: self.pos += offset
        elif whence == io.SEEK_END: self.pos = self.length + offset
        return self.pos

    def read(self, size=-1):
        if self.pos >= self.length:
            return b""
        end = self.length - 1 if size == -1 else min(self.pos + size - 1, self.length - 1)
        if self.pos > end:
            return b""
        # Serve from tail buffer if inside tail!
        if self.pos >= self._tail_start:
            off = self.pos - self._tail_start
            n = end - self.pos + 1
            data = self._tail_buf[off:off + n]
            self.pos += len(data)
            return data
        for att in range(3):
            try:
                r = self.session.get(self.url, headers={"Range": f"bytes={self.pos}-{end}"}, timeout=self.timeout)
                if r.status_code in (200, 206):
                    data = r.content
                    self.pos += len(data)
                    self.bytes_read += len(data)
                    return data
            except Exception:
                if att == 2: raise
                time.sleep(1.0)
        raise IOError(f"Range read failed for {self.url}")

    def readinto(self, b):
        data = self.read(len(b))
        n = len(data)
        b[:n] = data
        return n

def source_id_to_hpx_key(sid: int) -> str:
    h12 = int(sid) >> 35
    bp, rem = divmod(h12, 4**12)
    digits = []
    for _ in range(12):
        digits.append(str(rem & 3))
        rem >>= 2
    return "0123456789AB"[bp] + "".join(reversed(digits))

def get_table_index(table_path: str):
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
    reg_map, _ = get_table_index(table_path)
    file_to_ids = {}
    for sid in source_ids:
        key = source_id_to_hpx_key(int(sid))
        matched = None
        for L in range(min(len(key), 10), 0, -1):
            pref = key[:L]
            if pref in reg_map:
                matched = reg_map[pref]
                break
        if matched:
            for rel, sz in matched:
                file_to_ids.setdefault(rel, set()).add(int(sid))
    return file_to_ids

def _fetch_one_range(url, sz, columns=None, filter_ids=None, id_col="source_id"):
    """Direct GET for <=1.5 MB shards; exact zero-waste HTTP Range + row-group pruning for >1.5 MB!"""
    for att in range(3):
        try:
            use_full = (sz > 0 and sz <= 1_500_000) or (columns is None and filter_ids is None)
            if use_full:
                r = requests.get(url, timeout=90)
                if r.status_code != 200: continue
                pf = pq.ParquetFile(io.BytesIO(r.content))
            else:
                sess = requests.Session()
                raw = CachedHTTPRangeFile(url, length=sz if sz > 0 else None, session=sess, timeout=60)
                pf = pq.ParquetFile(raw)
            avail = list(pf.schema_arrow.names)
            avail_set = set(avail)
            use_cols = [c for c in columns if c in avail_set] if columns else None
            if filter_ids is not None and id_col in avail_set:
                col_idx = avail.index(id_col)
                keep_rgs = []
                for rg_i in range(pf.num_row_groups):
                    st = pf.metadata.row_group(rg_i).column(col_idx).statistics
                    if st is None or not st.has_min_max:
                        keep_rgs.append(rg_i)
                    else:
                        mn, mx = st.min, st.max
                        if any(mn <= sid <= mx for sid in filter_ids):
                            keep_rgs.append(rg_i)
                if not keep_rgs:
                    return pd.DataFrame()
                tbl = pf.read_row_groups(keep_rgs, columns=use_cols)
            else:
                tbl = pf.read(columns=use_cols)
            df = tbl.to_pandas()
            if filter_ids is not None and id_col in df.columns:
                df = df[df[id_col].isin(filter_ids)]
            return df
        except Exception as e:
            if att == 2:
                print(f"  CDN err {url[-42:]}: {e}")
        time.sleep(1.0 * (att + 1))
    return pd.DataFrame()

def fetch_ids_fast(table_path: str, source_ids, columns=None, id_col="source_id", max_workers=12):
    reg_map, all_files = get_table_index(table_path)
    sz_map = {rel: sz for _, rel, sz in all_files}
    file_to_ids = find_shards_for_ids(table_path, source_ids)
    if not file_to_ids:
        return pd.DataFrame()
    base = CDN + table_path.strip("/") + "/"
    dfs = []
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = {
            ex.submit(_fetch_one_range, base + rel, sz_map.get(rel, 0), columns, sids, id_col): rel
            for rel, sids in file_to_ids.items()
        }
        for f in as_completed(futs):
            d = f.result()
            if d is not None and len(d) > 0:
                dfs.append(d)
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()

def fetch_regions_fast(table_path: str, regions, columns=None, max_workers=10):
    reg_map, _ = get_table_index(table_path)
    base = CDN + table_path.strip("/") + "/"
    jobs = []
    for reg in regions:
        for rel, sz in reg_map.get(reg, []):
            jobs.append((base + rel, sz))
    dfs = []
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = [ex.submit(_fetch_one_range, u, sz, columns, None) for u, sz in jobs]
        for f in as_completed(futs):
            d = f.result()
            if d is not None and len(d) > 0:
                dfs.append(d)
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
