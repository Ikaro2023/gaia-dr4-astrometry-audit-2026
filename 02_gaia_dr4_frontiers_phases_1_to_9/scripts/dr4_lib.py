"""
Unified Gaia DR4 Frontier Research Library (TAP + CDN Range Parquet + VizieR + Transit Epoch Engine)
"""
from __future__ import annotations
import os, re, io, time, json, hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

BASE_DIR = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
DATA_DIR = os.path.join(BASE_DIR, "data")
RES_DIR = os.path.join(BASE_DIR, "results")
FIG_DIR = os.path.join(BASE_DIR, "figures")
CACHE_DIR = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data\cdn_cache"
OLD_DATA_DIR = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206\data"
for d in (DATA_DIR, RES_DIR, FIG_DIR, CACHE_DIR):
    os.makedirs(d, exist_ok=True)

CDN = "https://cdn.gea.esac.esa.int/"
ESA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
ARI_TAP = "https://gaia.ari.uni-heidelberg.de/tap/sync"
SIMBAD_TAP = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
VIZIER_HARVARD = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"

# Physical constants (exact IAU / SI)
G_AU_YR2 = 39.47841760435743  # (2*pi)^2 AU^3 / (M_sun yr^2)
AU_KM = 149597870.7
PC_KM = 3.0856775814913673e13
YR_S = 31557600.0
K_KM_S = 4.740470463533349  # AU/yr -> km/s
# Perspective acceleration factor: a_persp [mas/yr^2] = -PERSP_FACTOR * mu [mas/yr] * plx [mas] * v_r [km/s]
PERSP_FACTOR = 2.0 * (YR_S / PC_KM) / 1000.0  # 2.0454243301074154e-9

_INDEX_CACHE = {}

def tap_df(query: str, endpoint: str = ARI_TAP, timeout: int = 120, retries: int = 3, maxrec: int = 200000) -> pd.DataFrame:
    """Execute synchronous ADQL query against ARI Heidelberg (primary) or ESA Gaia DR4 TAP with explicit MAXREC."""
    for att in range(retries):
        try:
            r = requests.post(
                endpoint,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "MAXREC": str(maxrec), "QUERY": query},
                timeout=timeout,
            )
            if r.status_code == 200:
                if not r.text.strip():
                    return pd.DataFrame()
                df = pd.read_csv(io.StringIO(r.text), low_memory=False)
                if len(df) >= maxrec:
                    print(f"WARNING: tap_df hit maxrec={maxrec}!", flush=True)
                return df
            elif r.status_code == 400:
                # Bad ADQL / missing table on this mirror: try alternate mirror once if ARI->ESA, else fail fast!
                if endpoint == ARI_TAP:
                    return tap_df(query, endpoint=ESA_TAP, timeout=timeout, retries=1, maxrec=maxrec)
                raise RuntimeError(f"TAP HTTP 400: {r.text[:400]}")
            elif att == retries - 1:
                raise RuntimeError(f"TAP HTTP {r.status_code}: {r.text[:400]}")
        except Exception as e:
            if "HTTP 400" in str(e):
                raise
            if att == retries - 1:
                alt = ESA_TAP if endpoint == ARI_TAP else ARI_TAP
                if endpoint == ARI_TAP:
                    return tap_df(query, endpoint=alt, timeout=timeout, retries=1, maxrec=maxrec)
                raise
        time.sleep(1.5 * (att + 1))
    return pd.DataFrame()

def tap_in_chunks(table: str, cols: list[str], source_ids: list[int], chunk_size: int = 400,
                  endpoint: str = ARI_TAP, timeout: int = 90) -> pd.DataFrame:
    """Fast chunked SELECT ... WHERE source_id IN (...) via TAP (seconds instead of CDN minutes!)."""
    sids = sorted(set(int(s) for s in source_ids if pd.notna(s)))
    if not sids:
        return pd.DataFrame(columns=cols)
    col_str = ", ".join(cols)
    parts = []
    for i in range(0, len(sids), chunk_size):
        ch = sids[i:i + chunk_size]
        in_str = ",".join(str(x) for x in ch)
        q = f"SELECT {col_str} FROM {table} WHERE source_id IN ({in_str})"
        df_c = tap_df(q, endpoint=endpoint, timeout=timeout, maxrec=max(50000, len(ch) * 5))
        if len(df_c) > 0:
            parts.append(df_c)
    if not parts:
        return pd.DataFrame(columns=cols)
    return pd.concat(parts, ignore_index=True)

def tap_async_df(query: str, base_url: str = "https://gea.esac.esa.int/tap-server/tap/async",
                 timeout: int = 300, maxrec: int | None = None) -> pd.DataFrame:
    """Execute IVOA Async TAP query (50k default anonymous ESA limit; warn if hit) and return DataFrame."""
    sess = requests.Session()
    payload = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "PHASE": "RUN", "QUERY": query}
    if maxrec is not None:
        payload["MAXREC"] = str(maxrec)
    r = sess.post(base_url, data=payload, allow_redirects=False, timeout=60)
    if r.status_code in (302, 303) and "Location" in r.headers:
        job_url = r.headers["Location"]
    elif r.status_code == 200 and "<uws:jobId>" in r.text:
        m = re.search(r"<uws:jobId>([^<]+)</uws:jobId>", r.text)
        job_url = base_url.rstrip("/") + "/" + m.group(1)
    else:
        raise RuntimeError(f"Async TAP submit failed HTTP {r.status_code}: {r.text[:400]}")
    t0 = time.time()
    while time.time() - t0 < timeout:
        ph = sess.get(job_url + "/phase", timeout=30).text.strip().upper()
        if "COMPLETED" in ph:
            res = sess.get(job_url + "/results/result", timeout=300)
            res.raise_for_status()
            if not res.text.strip():
                return pd.DataFrame()
            df = pd.read_csv(io.StringIO(res.text), low_memory=False)
            if len(df) >= 50000:
                print(f"WARNING: ESA async hit 50,000 anonymous cap!", flush=True)
            return df
        if "ERROR" in ph or "ABORTED" in ph:
            err = sess.get(job_url + "/error", timeout=30).text
            raise RuntimeError(f"Async TAP job {ph}: {err[:500]}")
        time.sleep(2.0)
    raise TimeoutError(f"Async TAP timed out after {timeout}s at {job_url}")

def simbad_tap_df(query: str, timeout: int = 60) -> pd.DataFrame:
    r = requests.post(
        SIMBAD_TAP,
        data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query},
        timeout=timeout,
    )
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))

def vizier_tsv_df(params: dict, timeout: int = 60) -> pd.DataFrame:
    r = requests.get(VIZIER_HARVARD, params=params, timeout=timeout)
    r.raise_for_status()
    # Parse ONLY the first non-empty TSV table block (handles multi-table VizieR responses cleanly!)
    blocks = []
    cur = []
    for ln in r.text.splitlines():
        if not ln.strip():
            if cur:
                blocks.append(cur)
                cur = []
            continue
        if ln.startswith("#"):
            if cur:
                blocks.append(cur)
                cur = []
            continue
        cur.append(ln)
    if cur:
        blocks.append(cur)
    # Pick the largest valid data block (header, units, dashes, >=1 data row)
    best_df = pd.DataFrame()
    for blk in blocks:
        if len(blk) < 4:
            continue
        if not set(blk[2].replace("\t", "").strip()).issubset({"-", " "}):
            continue
        header = [h.strip() for h in blk[0].split("\t")]
        ncols = len(header)
        rows = []
        for ln in blk[3:]:
            parts = ln.split("\t")
            if len(parts) < ncols:
                parts += [""] * (ncols - len(parts))
            rows.append(parts[:ncols])
        df = pd.DataFrame(rows, columns=header)
        if len(df) > len(best_df):
            best_df = df
    return best_df

# ---- Fast ESA CDN Parquet Range Reader (4 MB Read-Ahead Block Cache!) ----
class CachedHTTPRangeFile(io.RawIOBase):
    def __init__(self, url, length=None, session=None, timeout=30, tail_prefetch=1048576, block_size=262144):
        self.url = url
        self.session = session or requests.Session()
        self.timeout = timeout
        self.block_size = block_size
        if length is None or length <= 0:
            r = self.session.head(url, timeout=timeout)
            r.raise_for_status()
            length = int(r.headers["Content-Length"])
        self.length = length
        self.pos = 0
        self._buf_start = -1
        self._buf = b""
        self._tail_start = max(0, self.length - tail_prefetch)
        r = self.session.get(url, headers={"Range": f"bytes={self._tail_start}-{self.length-1}"}, timeout=timeout)
        r.raise_for_status()
        self._tail_buf = r.content

    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self, offset, whence=io.SEEK_SET):
        if whence == io.SEEK_SET: self.pos = offset
        elif whence == io.SEEK_CUR: self.pos += offset
        elif whence == io.SEEK_END: self.pos = self.length + offset
        return self.pos
    def _fetch_range(self, start, end):
        for att in range(3):
            try:
                r = self.session.get(self.url, headers={"Range": f"bytes={start}-{end}"}, timeout=self.timeout)
                if r.status_code in (200, 206):
                    return r.content
            except Exception:
                if att == 2: raise
                time.sleep(0.8)
        raise IOError(f"Range read failed for {self.url}")
    def read(self, size=-1):
        if self.pos >= self.length: return b""
        end = self.length - 1 if size == -1 else min(self.pos + size - 1, self.length - 1)
        if self.pos > end: return b""
        # 1) Serve from tail footer cache
        if self.pos >= self._tail_start:
            off = self.pos - self._tail_start
            n = end - self.pos + 1
            data = self._tail_buf[off:off+n]
            self.pos += len(data)
            return data
        # 2) Serve from 4 MB read-ahead block cache!
        if self._buf_start >= 0 and self.pos >= self._buf_start and end < self._buf_start + len(self._buf):
            off = self.pos - self._buf_start
            n = end - self.pos + 1
            data = self._buf[off:off+n]
            self.pos += len(data)
            return data
        # 3) Cache miss: fetch max(requested_size, block_size) in ONE HTTP Range request!
        req_len = end - self.pos + 1
        fetch_end = min(self.length - 1, self.pos + max(req_len, self.block_size) - 1)
        chunk = self._fetch_range(self.pos, fetch_end)
        self._buf_start = self.pos
        self._buf = chunk
        data = chunk[:req_len]
        self.pos += len(data)
        return data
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
    reg_map, all_files = {}, []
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

EPOCH_AST_COMPACT_COLS = [
    "source_id", "transit_id", "obs_time_tcb", "scan_pos_angle", "parallax_factor_al",
    "centroid_pos_al", "centroid_pos_error_al", "used_by_agis_al", "g_mag",
    "colour_factor_al", "agis_source_excess_noise", "blended", "multipeak",
]
EPOCH_PHOT_COMPACT_COLS = ["source_id", "transit_id", "g_mag", "bp_mag", "rp_mag"]

def _fetch_one_range(url, sz, columns=None, filter_ids=None, id_col="source_id"):
    for att in range(3):
        try:
            use_full = (sz > 0 and sz <= 1_500_000) or (columns is None and filter_ids is None)
            if use_full:
                r = requests.get(url, timeout=90)
                if r.status_code != 200: continue
                pf = pq.ParquetFile(io.BytesIO(r.content))
            else:
                sess = requests.Session()
                tp = 131_072
                raw = CachedHTTPRangeFile(url, length=sz if sz > 0 else None, session=sess, timeout=60, tail_prefetch=tp)
                pf = pq.ParquetFile(raw)
            avail = list(pf.schema_arrow.names)
            avail_set = set(avail)
            if columns is None:
                if "EpochAstrometryGoldenSample" in url:
                    columns = EPOCH_AST_COMPACT_COLS
                elif "EpochPhotometry" in url:
                    columns = EPOCH_PHOT_COMPACT_COLS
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
                # TWO-STAGE PRUNING for large shards (>10 MB) when querying a small ID list (<50 IDs):
                if sz > 10_000_000 and not use_full and len(filter_ids) < 50:
                    confirmed_rgs = []
                    for rg_i in keep_rgs:
                        id_arr = pf.read_row_group(rg_i, columns=[id_col], use_threads=False).column(0).to_numpy()
                        if np.isin(id_arr, list(filter_ids)).any():
                            confirmed_rgs.append(rg_i)
                    if not confirmed_rgs:
                        return pd.DataFrame()
                    keep_rgs = confirmed_rgs
                tbl = pf.read_row_groups(keep_rgs, columns=use_cols, use_threads=False)
            else:
                tbl = pf.read(columns=use_cols, use_threads=False)
            df = tbl.to_pandas()
            if filter_ids is not None and id_col in df.columns:
                df = df[df[id_col].isin(filter_ids)]
            return df
        except Exception as e:
            if att == 2:
                print(f"  CDN err {url[-42:]}: {e}", flush=True)
        time.sleep(1.0 * (att + 1))
    return pd.DataFrame()

def fetch_ids_fast(table_path: str, source_ids, columns=None, id_col="source_id", max_workers=12) -> pd.DataFrame:
    reg_map, all_files = get_table_index(table_path)
    sz_map = {rel: sz for _, rel, sz in all_files}
    file_to_ids = find_shards_for_ids(table_path, source_ids)
    if not file_to_ids:
        return pd.DataFrame()
    base = CDN + table_path.strip("/") + "/"
    dfs = []
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = {ex.submit(_fetch_one_range, base + rel, sz_map.get(rel, 0), columns, sids, id_col): rel
                for rel, sids in file_to_ids.items()}
        for f in as_completed(futs):
            d = f.result()
            if d is not None and len(d) > 0:
                dfs.append(d)
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()

# ---- Calibrated Transit-Level Epoch Astrometry Engine ----
# Gaia DR4 reference epoch J2017.5 in TCB days since J2010.0 (2010-01-01T00:00:00 TCB) = 7.5 * 365.25 = 2739.375 days
# Let's verify exact obs_time_tcb epoch zero-point in calibration script!
GAIA_DR4_REF_DAYS_FROM_2010 = 7.5 * 365.25  # 2739.375 days (J2017.5)

def collapse_to_transits(df_src: pd.DataFrame, only_agis: bool = True, include_aen: bool = True) -> pd.DataFrame:
    """
    Collapse Gaia DR4 EpochAstrometryGoldenSample CCD-level observations to independent transit-level
    measurements, preserving scan angle, parallax factor, exact DR4 reference epoch (J2017.5),
    and conservative transit-level error max(formal_SE, empirical_SEM) + agis_source_excess_noise.
    """
    rows = []
    for _, r in df_src.iterrows():
        pos = np.atleast_1d(r["centroid_pos_al"]).astype(float)
        n = len(pos)
        def bcast(col, default=np.nan):
            if col not in r or r[col] is None:
                return np.full(n, default)
            a = np.atleast_1d(r[col])
            return a if len(a) == n else np.full(n, a[0])
        t_arr = bcast("obs_time_tcb").astype(float)
        psi_arr = bcast("scan_pos_angle").astype(float)
        pf_arr = bcast("parallax_factor_al").astype(float)
        err_arr = bcast("centroid_pos_error_al").astype(float)
        used_arr = bcast("used_by_agis_al", True).astype(bool)
        g_arr = bcast("g_mag", np.nan).astype(float)
        cf_arr = bcast("colour_factor_al", np.nan).astype(float)
        aen = float(r["agis_source_excess_noise"]) if ("agis_source_excess_noise" in r and pd.notna(r["agis_source_excess_noise"])) else 0.0
        bl_arr = bcast("blended", False)
        mp_arr = bcast("multipeak", 0.0)

        m = np.isfinite(pos) & np.isfinite(err_arr) & (err_arr > 0) & np.isfinite(t_arr) & np.isfinite(psi_arr) & np.isfinite(pf_arr)
        if only_agis:
            m &= used_arr
        if m.sum() == 0:
            continue
        w = 1.0 / (err_arr[m] ** 2)
        wsum = float(np.sum(w))
        y_bar = float(np.sum(w * pos[m]) / wsum)
        sig_formal = float(np.sqrt(1.0 / wsum))
        if m.sum() >= 2:
            # Weighted empirical SEM across CCDs in this transit
            var_emp = float(np.sum(w * (pos[m] - y_bar) ** 2) / (wsum * (m.sum() - 1)))
            sig_emp = float(np.sqrt(max(0.0, var_emp)))
            sig_tr = max(sig_formal, sig_emp)
        else:
            sig_tr = sig_formal
        if include_aen and np.isfinite(aen) and aen > 0:
            sig_tr = float(np.hypot(sig_tr, aen))

        t_bar = float(np.sum(w * t_arr[m]) / wsum)
        # Gaia DR4 EpochAstrometryGoldenSample scan_pos_angle is ALWAYS in degrees [-180, +180]!
        psi_rad = np.deg2rad(psi_arr[m])
        psi_bar = float(np.arctan2(np.sum(w * np.sin(psi_rad)), np.sum(w * np.cos(psi_rad))))
        pf_bar = float(np.sum(w * pf_arr[m]) / wsum)
        g_bar = float(np.nanmedian(g_arr[m])) if np.any(np.isfinite(g_arr[m])) else np.nan
        cf_bar = float(np.nanmean(cf_arr[m])) if np.any(np.isfinite(cf_arr[m])) else np.nan
        bl_frac = float(np.mean([bool(x) for x in bl_arr[m]]))
        mp_frac = float(np.mean([(float(x) > 0) if pd.notna(x) else False for x in mp_arr[m]]))

        rows.append({
            "transit_id": r["transit_id"],
            "n_ccd": int(m.sum()),
            "t_raw": t_bar,
            "psi_rad": psi_bar,
            "pf": pf_bar,
            "y": y_bar,
            "sig_formal": sig_formal,
            "sig": sig_tr,
            "aen": aen,
            "g_mag": g_bar,
            "colour_factor_al": cf_bar,
            "blended_frac": bl_frac,
            "multipeak_frac": mp_frac,
        })
    if not rows:
        return pd.DataFrame()
    d = pd.DataFrame(rows).sort_values("t_raw").reset_index(drop=True)
    # Detect time units: Gaia DR4 obs_time_tcb is in days since J2010.0 (~1660 to ~3670) or ns (~1.7e17)
    med_t = float(np.median(d["t_raw"]))
    if med_t > 1e12:
        # nanoseconds since J2010.0 TCB -> days
        t_days = d["t_raw"].to_numpy() / (86400.0 * 1e9)
    elif med_t > 2400000:
        # JD -> days since J2010.0 (JD 2455197.5)
        t_days = d["t_raw"].to_numpy() - 2455197.5
    else:
        t_days = d["t_raw"].to_numpy()
    d["t_days_2010"] = t_days
    d["t_yr_2017_5"] = (t_days - GAIA_DR4_REF_DAYS_FROM_2010) / 365.25
    d["t_yr_med"] = (t_days - np.median(t_days)) / 365.25
    return d

def fit_transit_wls(d: pd.DataFrame, order: int = 1, t_col: str = "t_yr_2017_5", use_formal: bool = False):
    """
    Fit 5p (order=1), 7p (order=2), or 9p (order=3) WLS model to transit-collapsed observations.
    Design matrix columns: [dRA*, dDec, plx, pmra, pmdec, (acc_ra, acc_dec), (jrk_ra, jrk_dec)].
    """
    s = np.sin(d["psi_rad"].to_numpy())
    c = np.cos(d["psi_rad"].to_numpy())
    pf = d["pf"].to_numpy()
    t = d[t_col].to_numpy()
    cols = [s, c, pf, s * t, c * t]
    if order >= 2:
        cols += [0.5 * s * t**2, 0.5 * c * t**2]
    if order >= 3:
        cols += [(1.0 / 6.0) * s * t**3, (1.0 / 6.0) * c * t**3]
    X = np.column_stack(cols)
    y = d["y"].to_numpy()
    sig = d["sig_formal"].to_numpy() if use_formal else d["sig"].to_numpy()
    w = 1.0 / (sig ** 2)
    A = (X.T * w) @ X
    cov = np.linalg.inv(A)
    beta = cov @ ((X.T * w) @ y)
    res = y - X @ beta
    chi2 = float(np.sum(w * res**2))
    dof = int(len(y) - X.shape[1])
    bic = chi2 + X.shape[1] * float(np.log(len(y)))
    return {
        "beta": beta,
        "se": np.sqrt(np.diag(cov)),
        "cov": cov,
        "chi2": chi2,
        "dof": dof,
        "chi2_dof": chi2 / max(dof, 1),
        "bic": bic,
        "res": res,
        "X": X,
        "sig": sig,
    }
