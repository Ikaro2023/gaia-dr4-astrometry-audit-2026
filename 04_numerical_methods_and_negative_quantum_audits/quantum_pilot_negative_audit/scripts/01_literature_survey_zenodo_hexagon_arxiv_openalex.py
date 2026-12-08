"""
01_literature_survey_zenodo_hexagon_arxiv_openalex.py
Comprehensive 2024-2026 literature survey across:
  1) HexagonMath (hexagonmath.org)
  2) Zenodo REST API (zenodo.org/api/records)
  3) arXiv via official literature_search_arxiv skill script (rate-limited)
  4) OpenAlex via official literature_search_openalex skill script
Saved to results/01_literature_survey_all_sources.json
"""
import json, pathlib, re, subprocess, time, urllib.parse, urllib.request

ROOT = pathlib.Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208")
OUT = ROOT / "results" / "01_literature_survey_all_sources.json"

ARXIV_SCRIPT = r"C:\Users\OFFICE3\.gemini\config\plugins\scientific-literature\skills\literature_search_arxiv\scripts\search_arxiv.py"
OPENALEX_SCRIPT = r"C:\Users\OFFICE3\.gemini\config\plugins\chemistry\skills\literature_search_openalex\scripts\openalex_cli.py"

results = {
    "timestamp": "2026-12-08",
    "hexagonmath": [],
    "zenodo": [],
    "arxiv": [],
    "openalex": [],
}

# 1. HexagonMath direct search across quantum + astrophysics / signal / search / inference keywords
hm_seen = set()
hm_queries = [
    "astrophysics", "astronomy", "Gaia", "exoplanet", "periodogram",
    "Grover", "amplitude+estimation", "QROM", "matched+filter",
    "Bayesian", "MCMC", "quantum+memory", "time+series", "minimum+finding",
    "interferometry", "gravitational+wave", "Kepler",
]
print("=== 1. Querying HexagonMath ===", flush=True)
for kw in hm_queries:
    url = f"https://hexagonmath.org/search?q={kw}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            html = r.read().decode("utf-8", errors="replace")
        ids = list(dict.fromkeys(re.findall(r'href="/(\d{4}\.\d+v\d+)"', html)))
        added = 0
        for pid in ids[:8]:
            if pid in hm_seen:
                continue
            hm_seen.add(pid)
            idx = html.find(f'href="/{pid}"')
            chunk = html[max(0, idx - 80):min(len(html), idx + 1200)]
            txt = re.sub(r"<[^>]+>", " ", chunk)
            txt = re.sub(r"\s+", " ", txt).strip()
            results["hexagonmath"].append({
                "id": pid,
                "kw": kw,
                "url": f"https://hexagonmath.org/{pid}",
                "snippet": txt[:450],
            })
            added += 1
        print(f"  HM q={kw:22s}: total_ids={len(ids):2d}, new={added}", flush=True)
    except Exception as e:
        print(f"  HM q={kw:22s}: ERR {e}", flush=True)

# 2. Zenodo API search
zen_seen = set()
zen_queries = [
    '"quantum" AND ("astrophysics" OR "astronomy" OR "astrometry" OR "Gaia")',
    '"quantum" AND ("exoplanet" OR "gravitational wave" OR "matched filtering" OR "periodogram")',
    '"quantum amplitude estimation" AND ("Bayesian" OR "Monte Carlo" OR "tail" OR "inference")',
    '"Grover" AND ("matched filtering" OR "signal" OR "search" OR "QROM") AND (2025 OR 2026)',
    '"quantum" AND ("time series" OR "Markov" OR "reservoir") AND (2025 OR 2026)',
    '"quantum" AND ("interferometry" OR "astrometry" OR "telescope") AND (2024 OR 2025 OR 2026)',
]
print("\n=== 2. Querying Zenodo API ===", flush=True)
for q in zen_queries:
    try:
        u = "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": q, "sort": "bestmatch", "size": 10})
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.loads(r.read().decode("utf-8", errors="replace"))
        hits = d.get("hits", {}).get("hits", [])
        added = 0
        for hit in hits:
            rid = hit.get("id")
            if rid in zen_seen:
                continue
            zen_seen.add(rid)
            meta = hit.get("metadata", {})
            pub = meta.get("publication_date", "")
            desc = re.sub(r"<[^>]+>", " ", meta.get("description", ""))
            desc = re.sub(r"\s+", " ", desc).strip()
            results["zenodo"].append({
                "id": rid,
                "query": q,
                "doi": meta.get("doi"),
                "url": hit.get("links", {}).get("self_html") or f"https://zenodo.org/records/{rid}",
                "date": pub,
                "title": meta.get("title"),
                "creators": [c.get("name") for c in meta.get("creators", [])[:4]],
                "desc": desc[:320],
            })
            added += 1
        print(f"  Zenodo q={q[:50]:50s}: hits={len(hits):2d}, new={added}", flush=True)
    except Exception as e:
        print(f"  Zenodo ERR: {e}", flush=True)
    time.sleep(0.5)

# 3. arXiv via official skill script (respecting >=3s rate limit)
arxiv_queries = [
    '("quantum algorithm" OR "quantum computing" OR "Grover") AND ("matched filtering" OR "periodogram" OR "astrometry" OR "exoplanet" OR "gravitational wave")',
    '("quantum amplitude estimation" OR "quantum Monte Carlo") AND ("Bayesian" OR "MCMC" OR "rare event" OR "astrophysics")',
    '("quantum" AND ("Gaia" OR "Lomb-Scargle" OR "Keplerian" OR "wide binary" OR "microlensing"))',
    '("quantum" AND ("optical interferometry" OR "astrometry" OR "imaging")) AND (ti:quantum OR abs:exoplanet)',
    '("quantum reservoir" OR "quantum hidden Markov" OR "process tensor") AND ("time series" OR "period" OR "stochastic")',
]
arxiv_seen = set()
print("\n=== 3. Querying arXiv via skill script ===", flush=True)
for idx, q in enumerate(arxiv_queries):
    if idx > 0:
        time.sleep(3.5)
    try:
        proc = subprocess.run(
            ["uv", "run", ARXIV_SCRIPT, "--query", q, "--max_results", "8", "--sort_by", "submittedDate", "--sort_order", "descending"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=45
        )
        if proc.returncode == 0 and proc.stdout.strip():
            items = json.loads(proc.stdout)
            added = 0
            for it in items:
                aid = it.get("id")
                if aid in arxiv_seen:
                    continue
                arxiv_seen.add(aid)
                results["arxiv"].append({
                    "id": aid,
                    "query": q,
                    "title": it.get("title"),
                    "published": it.get("published"),
                    "authors": it.get("authors", [])[:4],
                    "primary_category": it.get("primary_category"),
                    "url": it.get("pdf_url") or aid,
                    "summary": (it.get("summary") or "").replace("\n", " ")[:400],
                })
                added += 1
            print(f"  arXiv[{idx}]: got={len(items)}, new={added}", flush=True)
        else:
            print(f"  arXiv[{idx}] rc={proc.returncode} err={proc.stderr[:180]}", flush=True)
    except Exception as e:
        print(f"  arXiv[{idx}] EXC: {e}", flush=True)

# 4. OpenAlex via official skill CLI (select slim fields, per-page 8)
oa_queries = [
    "quantum computing astrophysics astronomy",
    "quantum matched filtering gravitational wave Grover",
    "quantum amplitude estimation Bayesian inference MCMC",
    "quantum optical interferometry astrometry exoplanet",
]
oa_seen = set()
print("\n=== 4. Querying OpenAlex via skill CLI ===", flush=True)
for idx, q in enumerate(oa_queries):
    try:
        proc = subprocess.run(
            [
                "uv", "run", OPENALEX_SCRIPT, "filter", "works",
                "--search", q,
                "--filter", "publication_year:2024-2026",
                "--sort", "cited_by_count:desc",
                "--select", "id,doi,title,publication_year,cited_by_count,primary_location",
                "--per-page", "8",
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=45
        )
        if proc.returncode == 0 and proc.stdout.strip():
            data = json.loads(proc.stdout)
            works = data.get("results", data) if isinstance(data, dict) else data
            added = 0
            for w in works:
                wid = w.get("id")
                if wid in oa_seen:
                    continue
                oa_seen.add(wid)
                loc = (w.get("primary_location") or {})
                landing = loc.get("landing_page_url") or w.get("doi") or wid
                results["openalex"].append({
                    "id": wid,
                    "query": q,
                    "title": w.get("title"),
                    "year": w.get("publication_year"),
                    "cited_by": w.get("cited_by_count"),
                    "doi": w.get("doi"),
                    "url": landing,
                })
                added += 1
            print(f"  OpenAlex[{idx}] '{q[:40]}': got={len(works)}, new={added}", flush=True)
        else:
            print(f"  OpenAlex[{idx}] rc={proc.returncode} err={proc.stderr[:200]}", flush=True)
    except Exception as e:
        print(f"  OpenAlex[{idx}] EXC: {e}", flush=True)

OUT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\nSAVED {OUT}")
print(f"Totals: HexagonMath={len(results['hexagonmath'])}, Zenodo={len(results['zenodo'])}, arXiv={len(results['arxiv'])}, OpenAlex={len(results['openalex'])}")
