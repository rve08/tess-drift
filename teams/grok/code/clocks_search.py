"""ADS identifier, arXiv, Gaia, MAST TIC, VSX cone, GitHub and Zenodo for 5-clocks-novelty."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "clocks"
for sub in ("ads2", "arxiv", "gaia", "mast", "vsx2", "github", "zenodo", "simbad2"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

UA = {"User-Agent": "tess-drift-grok"}
ADS_API = "https://api.adsabs.harvard.edu/v1/search/query"
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
ARXIV = "http://export.arxiv.org/api/query"
NS = {"a": "http://www.w3.org/2005/Atom"}


def token() -> str:
    value = os.environ.get("ADS_TOKEN", "").strip()
    if not value:
        raise SystemExit("ADS_TOKEN is missing")
    return value


def get(url: str, headers: dict | None = None, timeout: int = 45) -> tuple[int | None, bytes]:
    last = b""
    hdrs = dict(UA)
    if headers:
        hdrs.update(headers)
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers=hdrs)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            last = f"HTTP {exc.code}".encode()
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(2 + attempt * 2)
                continue
            body = exc.read()
            return exc.code, body
        except Exception as exc:  # noqa: BLE001
            last = (type(exc).__name__ + ": " + str(exc)).encode()
            time.sleep(1 + attempt)
    return None, last


def post_form(url: str, data: dict, timeout: int = 60) -> tuple[int | None, bytes]:
    encoded = urllib.parse.urlencode(data).encode()
    last = b""
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, data=encoded, headers={**UA, "Content-Type": "application/x-www-form-urlencoded"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, resp.read()
        except Exception as exc:  # noqa: BLE001
            last = (type(exc).__name__ + ": " + str(exc)).encode()
            time.sleep(2 + attempt * 2)
    return None, last


def ads(q: str, rows: int = 40) -> dict:
    params = urllib.parse.urlencode(
        {
            "q": q,
            "fl": "bibcode,title,author,year,abstract,citation_count,identifier,doi,pub",
            "rows": rows,
            "start": 0,
            "sort": "date desc",
        }
    )
    code, body = get(f"{ADS_API}?{params}", headers={"Authorization": f"Bearer {token()}"})
    time.sleep(0.25)
    if code != 200:
        return {"error": f"HTTP {code}", "q": q, "body": body.decode("utf-8", errors="replace")[:300]}
    payload = json.loads(body.decode("utf-8"))
    docs = []
    for doc in payload.get("response", {}).get("docs", []):
        docs.append(
            {
                "bibcode": doc.get("bibcode"),
                "title": (doc.get("title") or [None])[0],
                "year": doc.get("year"),
                "author": (doc.get("author") or [])[:8],
                "citation_count": doc.get("citation_count"),
                "doi": (doc.get("doi") or [None])[0],
                "identifier": doc.get("identifier") or [],
            }
        )
    return {"q": q, "numFound": payload.get("response", {}).get("numFound"), "docs": docs}


def arxiv(q: str) -> dict:
    params = urllib.parse.urlencode({"search_query": q, "start": 0, "max_results": 15})
    code, body = get(f"{ARXIV}?{params}", timeout=40)
    time.sleep(3.0)
    if code != 200:
        return {"q": q, "error": f"HTTP {code}", "titles": [], "ids": []}
    root = ET.fromstring(body)
    total = root.findtext("{http://a9.com/-/spec/opensearch/1.1/}totalResults")
    titles, ids = [], []
    for entry in root.findall("a:entry", NS):
        titles.append((entry.findtext("a:title", default="") or "").strip().replace("\n", " "))
        ids.append((entry.findtext("a:id", default="") or "").strip())
    return {"q": q, "total": total, "titles": titles, "ids": ids}


def gaia(query: str, name: str) -> None:
    code, body = post_form(
        GAIA,
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query},
        timeout=90,
    )
    path = CACHE / "gaia" / f"{name}.json"
    path.write_bytes(body)
    print("gaia", name, code, len(body))


def main() -> None:
    ads_queries = [
        'identifier:"TIC 255921197"',
        "255921197",
        '"BD+70 1123"',
        '"BD+70°1123"',
        "object:\"BD+70 1123\"",
        'identifier:"TIC 202490797"',
        "202490797",
        '"HD 136709"',
        "object:\"HD 136709\"",
        '"HIP 74943"',
        'identifier:"TIC 377278259"',
        "377278259",
        'identifier:"TIC 55746262"',
        "55746262",
        "4761540214820969216",
        '"TYC 4455-1250-1"',
        '"TYC 4184-1124-1"',
        "bibcode:2022ApJS..263...34C",
        "bibcode:2022ApJS..259...50S",
    ]
    ads_summary = []
    for q in ads_queries:
        result = ads(q)
        safe = "".join(ch if ch.isalnum() else "_" for ch in q)[:80]
        (CACHE / "ads2" / f"{safe}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        ads_summary.append({"q": q, "numFound": result.get("numFound"), "error": result.get("error"), "titles": [d.get("title") for d in result.get("docs", [])][:10]})
        print("ads", result.get("numFound"), q)
    (CACHE / "ads2" / "summary.json").write_text(json.dumps(ads_summary, indent=2), encoding="utf-8")

    arxiv_queries = [
        'all:"BD+70 1123"',
        "all:255921197",
        'all:"HD 136709"',
        "all:202490797",
        "all:377278259",
        "all:55746262",
        "all:4761540214820969216",
        'all:"HIP 74943"',
        'all:"TYC 4455-1250-1"',
    ]
    arxiv_summary = []
    for q in arxiv_queries:
        result = arxiv(q)
        safe = "".join(ch if ch.isalnum() else "_" for ch in q)[:80]
        (CACHE / "arxiv" / f"{safe}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        arxiv_summary.append(result)
        print("arxiv", result.get("total"), q)
    (CACHE / "arxiv" / "summary.json").write_text(json.dumps(arxiv_summary, indent=2), encoding="utf-8")

    ids = "2274766275128228352,1616781928241415936,2213047255786256000"
    gaia(
        "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star, astrometric_excess_noise "
        f"FROM gaiadr3.gaia_source WHERE source_id IN ({ids})",
        "dr3_source",
    )
    gaia(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({ids})",
        "dr3_nss",
    )
    gaia(
        "SELECT source_id, frequency, derived_primary_ecl_depth, derived_secondary_ecl_depth "
        f"FROM gaiadr3.vari_eclipsing_binary WHERE source_id IN ({ids},4761540210523636608)",
        "dr3_eb",
    )
    gaia(
        "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe "
        "FROM gaiadr4.gaia_source WHERE source_id IN (4761540214820969216,4761540210523636608,2274766275128228352,1616781928241415936,2213047255786256000)",
        "dr4_source",
    )
    gaia(
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity "
        "FROM gaiadr4.nss_two_body_orbit WHERE source_id IN (2274766275128228352,1616781928241415936,2213047255786256000,4761540214820969216)",
        "dr4_nss",
    )
    gaia(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        "WHERE source_id IN (4761540214820969216,4761540210523636608,2213047255786256000,2274766275128228352,1616781928241415936)",
        "dr4_eb",
    )

    for tic in ("255921197", "202490797", "377278259", "55746262"):
        url = f"https://tess.mit.edu/cgi-bin/mast/tessmast.py?&ti={tic}"
        code, body = get(url, timeout=40)
        (CACHE / "mast" / f"tic_{tic}.html").write_bytes(body)
        print("mast-html", tic, code, len(body))
        url2 = (
            "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.json?"
            + urllib.parse.urlencode({"pagesize": 1})
        )
        # TIC via ExoFOP already cached; try MAST TIC TAP-like download
        tic_url = f"https://mast.stsci.edu/api/v0/invoke"
        print("skip mast invoke", tic_url)

    vsx_cones = {
        "bd70": (307.44212, 71.41872),
        "hd": (229.71375, 63.15453),
        "tic377": (343.16314, 67.17838),
        "tic557": (74.90442, -60.95409),
        "gaia476": (74.904101, -60.955220),
    }
    for name, (ra, dec) in vsx_cones.items():
        url = (
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx"
            f"&-c={ra}%20{dec}&-c.rs=60&-out.max=20"
        )
        code, body = get(url, timeout=40)
        (CACHE / "vsx2" / f"cone60_{name}.tsv").write_bytes(body)
        print("vsxcone", name, code, len(body))
        time.sleep(1.0)

    for ident in (
        "BD+70 1123",
        "HD 136709",
        "TIC 255921197",
        "TIC 202490797",
        "HIP 74943",
        "TYC 4455-1250-1",
        "TIC 377278259",
        "TIC 55746262",
        "Gaia DR3 4761540214820969216",
    ):
        url = "https://simbad.u-strasbg.fr/simbad/sim-id?Ident=" + urllib.parse.quote(ident) + "&output.format=ASCII"
        code, body = get(url, timeout=25)
        safe = "".join(ch if ch.isalnum() else "_" for ch in ident)
        (CACHE / "simbad2" / f"{safe}.txt").write_bytes(body)
        print("simbad2", ident, code, len(body))

    for q in ("255921197", "202490797", "377278259", "55746262", "BD+70 1123", "HD 136709"):
        url = "https://api.github.com/search/repositories?q=" + urllib.parse.quote(q)
        code, body = get(url, timeout=30)
        safe = "".join(ch if ch.isalnum() else "_" for ch in q)
        (CACHE / "github" / f"repo_{safe}.json").write_bytes(body)
        print("github-repo", q, code, len(body))
        url2 = "https://api.github.com/search/code?q=" + urllib.parse.quote(q)
        code2, body2 = get(url2, timeout=30)
        (CACHE / "github" / f"code_{safe}.json").write_bytes(body2)
        print("github-code", q, code2, len(body2))
        time.sleep(1.0)

    for q in ("255921197", "202490797", "377278259", "55746262", "BD+70 1123", "HD 136709"):
        url = "https://zenodo.org/api/records?q=" + urllib.parse.quote(q) + "&size=10"
        code, body = get(url, timeout=30)
        safe = "".join(ch if ch.isalnum() else "_" for ch in q)
        (CACHE / "zenodo" / f"{safe}.json").write_bytes(body)
        print("zenodo", q, code, len(body))


if __name__ == "__main__":
    main()
