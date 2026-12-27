"""Round 6 follow-up: citing papers, arXiv greps, remaining ADS queries.

Reads ADS_TOKEN from the environment. Never prints, logs, or writes the token.
"""
from __future__ import annotations

import gzip
import io
import json
import os
import re
import sys
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "round6"
ADS = CACHE / "ads"
ARXIV = CACHE / "arxiv"
GREP = CACHE / "grep"
for folder in (ADS, ARXIV, GREP):
    folder.mkdir(parents=True, exist_ok=True)

API = "https://api.adsabs.harvard.edu/v1/search/query"
FL = "bibcode,title,author,year,abstract,citation_count,identifier,doi,pub,keyword,esources,property"
ROWS = 200

REFS_32000625 = [
    "2013AJ....146..134K",
    "2017AJ....153...75K",
    "2020AJ....160...83S",
    "2021ApJ...912..123J",
    "2022ApJS..258...16P",
    "2022AJ....163..152S",
    "2022ApJS..259...35A",
    "2022ApJS..259...50S",
]

NEEDLES_32000625 = [
    "32000625",
    "TYC 9155-22-1",
    "TYC 9155-00022-1",
    "TYC 9155-22",
    "9155-00022-1",
    "9155-22-1",
    "2MASS J03435710-7128445",
    "03435710-7128445",
    "J03435710-7128445",
    "4642053155197039104",
    "RAVE J034357.1-712845",
    "J034357.1-712845",
    "WISE J034357.1-712844",
    "WISE J034357.10-712844.3",
    "WISEA J034357.10-712844.3",
    "J034357.10-712844.3",
    "ASASSN-V J034357.14-712844.4",
    "J034357.14-712844.4",
    "UCAC4 093-004348",
    "APASS 33553165",
    "034357.1-712845",
    "034357.10-712844",
]


def token() -> str:
    value = os.environ.get("ADS_TOKEN", "").strip()
    if not value:
        raise SystemExit("ADS_TOKEN is missing")
    return value


def ads_query(q: str, rows: int = ROWS, start: int = 0, fl: str = FL) -> dict:
    params = urllib.parse.urlencode(
        {"q": q, "fl": fl, "rows": rows, "start": start, "sort": "date desc"}
    )
    req = urllib.request.Request(
        f"{API}?{params}",
        headers={"Authorization": f"Bearer {token()}"},
    )
    last_err = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            time.sleep(0.2)
            return payload
        except urllib.error.HTTPError as exc:
            last_err = f"HTTP {exc.code}"
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(2 + attempt * 2)
                continue
            body = exc.read().decode("utf-8", errors="replace")[:400]
            return {"error": last_err, "body": body, "q": q}
        except Exception as exc:  # noqa: BLE001
            last_err = type(exc).__name__ + ": " + str(exc)
            time.sleep(1 + attempt)
    return {"error": last_err, "q": q}


def slim_doc(doc: dict) -> dict:
    return {
        "bibcode": doc.get("bibcode"),
        "title": (doc.get("title") or [None])[0],
        "year": doc.get("year"),
        "author": (doc.get("author") or [])[:8],
        "citation_count": doc.get("citation_count"),
        "doi": (doc.get("doi") or [None])[0],
        "pub": doc.get("pub"),
        "identifier": doc.get("identifier") or [],
        "abstract": doc.get("abstract"),
        "keyword": doc.get("keyword") or [],
        "esources": doc.get("esources") or [],
        "property": doc.get("property") or [],
    }


def save(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def search_and_save(name: str, q: str, rows: int = 50) -> dict:
    payload = ads_query(q, rows=rows)
    if "error" in payload:
        slim = payload
    else:
        slim = {
            "q": q,
            "numFound": payload.get("response", {}).get("numFound"),
            "docs": [slim_doc(d) for d in payload.get("response", {}).get("docs", [])],
        }
    save(ADS / name, slim)
    print(f"{name}: numFound={slim.get('numFound')} error={slim.get('error')}", flush=True)
    return slim


def fetch_all(q: str) -> dict:
    docs = []
    start = 0
    num_found = None
    error = None
    while True:
        payload = ads_query(q, rows=ROWS, start=start)
        if "error" in payload:
            error = payload
            break
        resp = payload.get("response", {})
        num_found = resp.get("numFound")
        batch = resp.get("docs", [])
        docs.extend(slim_doc(d) for d in batch)
        start += len(batch)
        print(f"  fetched {start}/{num_found} for {q[:80]}", flush=True)
        if not batch or start >= (num_found or 0):
            break
    return {"q": q, "numFound": num_found, "n_docs": len(docs), "docs": docs, "error": error}


def arxiv_id_from_doc(doc: dict) -> str | None:
    for ident in doc.get("identifier") or []:
        text = str(ident)
        if text.lower().startswith("arxiv:"):
            return text.split(":", 1)[1]
        if re.fullmatch(r"\d{4}\.\d{4,5}(v\d+)?", text):
            return text
        if re.fullmatch(r"[a-z\-]+/\d{7}(v\d+)?", text, flags=re.I):
            return text
    bib = doc.get("bibcode") or ""
    m = re.search(r"arXiv(\d{2})(\d{2})(\d{5})", bib)
    if m:
        return None
    return None


def extra_32000625_queries() -> None:
    queries = [
        ("ucac4", 'full:"UCAC4 093-004348"'),
        ("apass", 'full:"APASS 33553165"'),
        ("tyc_plain", 'full:"TYC 9155"'),
        ("wise_coord", 'full:"J034357.10-712844.3"'),
        ("rave_coord", 'full:"034357.1-712845"'),
        ("all_tic", 'all:"TIC 32000625"'),
        ("all_bare", 'all:"32000625"'),
        ("body_tic", 'body:"TIC 32000625"'),
        ("body_bare", 'body:"32000625"'),
        ("abs_tyc", 'abs:"TYC 9155-22-1"'),
        ("abs_gaia", 'abs:"4642053155197039104"'),
        ("abs_2mass", 'abs:"2MASS J03435710-7128445"'),
        ("prsa_full_tic", 'bibcode:2022ApJS..258...16P AND full:"32000625"'),
        ("kostov_full_tic", 'bibcode:2025ApJS..279...50K AND full:"32000625"'),
        ("marcadon_full_tic", 'bibcode:2024ApJ...976..242M AND full:"32000625"'),
        ("gaiaeb_full_id", 'bibcode:2023A&A...674A..16M AND full:"4642053155197039104"'),
        ("jps_cites_L", "citations(bibcode:2023JPhSt..2739982L)"),
        ("jps_cites_D", "citations(bibcode:2023JPhSt..2739982D)"),
        ("control_cite_v548", 'citations(bibcode:2016AJ....151..107Z) AND full:"V548 Cyg"'),
        ("control_full_167692429", 'full:"TIC 167692429"'),
    ]
    out = {}
    for key, q in queries:
        out[key] = search_and_save(f"32000625_extra_{key}.json", q, rows=25)
    save(ADS / "32000625_extra_summary.json", out)


def collect_citations() -> None:
    unique = {}
    per_ref = {}
    for bib in REFS_32000625:
        print(f"collecting citations of {bib}", flush=True)
        data = fetch_all(f"citations(bibcode:{bib})")
        save(ADS / f"32000625_cites_all_{bib}.json", data)
        per_ref[bib] = {
            "numFound": data.get("numFound"),
            "n_docs": data.get("n_docs"),
            "error": data.get("error"),
        }
        for doc in data.get("docs") or []:
            key = doc.get("bibcode")
            if not key:
                continue
            if key not in unique:
                unique[key] = doc
                unique[key]["cited_refs"] = [bib]
            else:
                unique[key]["cited_refs"].append(bib)
    summary = {
        "per_ref": per_ref,
        "n_unique": len(unique),
        "n_with_arxiv": sum(1 for d in unique.values() if arxiv_id_from_doc(d)),
        "docs": list(unique.values()),
    }
    save(ADS / "32000625_citing_unique.json", summary)
    print(
        f"unique citing papers: {summary['n_unique']}; with arXiv: {summary['n_with_arxiv']}",
        flush=True,
    )


def download_url(url: str, dest: Path, timeout: int = 90) -> tuple[bool, str]:
    if dest.exists() and dest.stat().st_size > 0:
        return True, "cached"
    req = urllib.request.Request(url, headers={"User-Agent": "tess-drift-grok-round6/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
            ctype = resp.headers.get("Content-Type", "")
        dest.write_bytes(data)
        return True, ctype
    except Exception as exc:  # noqa: BLE001
        return False, type(exc).__name__ + ": " + str(exc)


def extract_text_from_bytes(blob: bytes, name: str) -> str:
    lower = name.lower()
    if lower.endswith(".pdf") or blob[:4] == b"%PDF":
        return extract_pdf_text(blob)
    if blob[:2] == b"\x1f\x8b" or lower.endswith(".gz"):
        try:
            inner = gzip.decompress(blob)
        except OSError:
            inner = blob
        return extract_text_from_bytes(inner, name[:-3] if lower.endswith(".gz") else name + ".bin")
    if tarfile.is_tarfile(io.BytesIO(blob)):
        texts = []
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r:*") as tar:
            for member in tar.getmembers():
                if not member.isfile():
                    continue
                extracted = tar.extractfile(member)
                if extracted is None:
                    continue
                payload = extracted.read()
                texts.append(extract_text_from_bytes(payload, member.name))
        return "\n".join(texts)
    if zipfile.is_zipfile(io.BytesIO(blob)):
        texts = []
        with zipfile.ZipFile(io.BytesIO(blob)) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                texts.append(extract_text_from_bytes(zf.read(info), info.filename))
        return "\n".join(texts)
    for encoding in ("utf-8", "latin-1"):
        try:
            return blob.decode(encoding)
        except UnicodeDecodeError:
            continue
    return blob.decode("utf-8", errors="replace")


def extract_pdf_text(blob: bytes) -> str:
    try:
        from pypdf import PdfReader
    except ImportError:
        return ""
    try:
        reader = PdfReader(io.BytesIO(blob))
        parts = []
        for page in reader.pages:
            parts.append(page.extract_text() or "")
        return "\n".join(parts)
    except Exception:  # noqa: BLE001
        return ""


def grep_text(text: str, needles: list[str]) -> list[str]:
    hits = []
    low = text.lower()
    for needle in needles:
        if needle.lower() in low:
            hits.append(needle)
    return hits


def download_and_grep_arxiv(arxiv_id: str, needles: list[str], label: str) -> dict:
    safe = arxiv_id.replace("/", "_")
    src_path = ARXIV / f"{safe}.src"
    pdf_path = ARXIV / f"{safe}.pdf"
    result = {
        "arxiv_id": arxiv_id,
        "label": label,
        "source_ok": False,
        "pdf_ok": False,
        "source_hits": [],
        "pdf_hits": [],
        "source_error": None,
        "pdf_error": None,
        "source_chars": 0,
        "pdf_chars": 0,
    }
    ok, info = download_url(f"https://export.arxiv.org/e-print/{arxiv_id}", src_path)
    time.sleep(0.4)
    if ok:
        blob = src_path.read_bytes()
        # arXiv returns PDF when no source exists
        text = extract_text_from_bytes(blob, src_path.name)
        result["source_ok"] = True
        result["source_chars"] = len(text)
        result["source_hits"] = grep_text(text, needles)
        raw_hits = []
        low = blob.lower()
        # also search decompressed payload
        payload = blob
        if blob[:2] == b"\x1f\x8b":
            try:
                payload = gzip.decompress(blob)
            except OSError:
                payload = blob
        for needle in needles:
            nb = needle.encode("utf-8", errors="ignore")
            if nb and nb.lower() in payload.lower():
                raw_hits.append(needle)
        result["source_raw_hits"] = raw_hits
        if raw_hits and not result["source_hits"]:
            result["source_hits"] = raw_hits
        result["source_info"] = info
    else:
        result["source_error"] = info
    if not result["source_hits"]:
        ok, info = download_url(f"https://export.arxiv.org/pdf/{arxiv_id}.pdf", pdf_path)
        time.sleep(0.4)
        if ok:
            text = extract_pdf_text(pdf_path.read_bytes())
            result["pdf_ok"] = True
            result["pdf_chars"] = len(text)
            result["pdf_hits"] = grep_text(text, needles)
            result["pdf_info"] = info
        else:
            result["pdf_error"] = info
    return result


def grep_source_papers() -> None:
    refs = json.loads((ADS / "32000625_citing_unique.json").read_text(encoding="utf-8"))
    # source papers themselves
    sources = []
    for bib in REFS_32000625:
        meta = json.loads((ADS / f"32000625_ref_{bib}.json").read_text(encoding="utf-8"))
        doc = (meta.get("docs") or [{}])[0]
        arxiv = arxiv_id_from_doc(doc)
        entry = {"bibcode": bib, "arxiv_id": arxiv, "title": doc.get("title")}
        if arxiv:
            entry["grep"] = download_and_grep_arxiv(arxiv, NEEDLES_32000625, bib)
        else:
            entry["grep"] = {"error": "no arXiv id"}
        sources.append(entry)
        hits = (entry.get("grep") or {}).get("source_hits") or (entry.get("grep") or {}).get("pdf_hits")
        print(f"source {bib} arxiv={arxiv} hits={hits}", flush=True)
    save(GREP / "32000625_source_papers.json", sources)


TESS_EB_REFS = {
    "2021ApJ...912..123J",
    "2022ApJS..258...16P",
    "2022ApJS..259...50S",
}

CITE_KEEP_TERMS = (
    "tess",
    "eclips",
    "timing",
    "triple",
    "third body",
    "third star",
    "o-c",
    "o−c",
    "ltte",
    "light-travel",
    "light travel",
    "tic ",
    "hierarchical",
    "multiple system",
)


def keep_citing_paper(doc: dict) -> bool:
    cited = set(doc.get("cited_refs") or [])
    if cited & TESS_EB_REFS:
        return True
    text = (
        (doc.get("title") or "")
        + " "
        + (doc.get("abstract") or "")
        + " "
        + " ".join(doc.get("keyword") or [])
    ).lower()
    return any(term in text for term in CITE_KEEP_TERMS)


def grep_citing_arxiv() -> None:
    data = json.loads((ADS / "32000625_citing_unique.json").read_text(encoding="utf-8"))
    results = []
    skipped_no_arxiv = []
    skipped_filter = 0
    n = 0
    for doc in data.get("docs") or []:
        if not keep_citing_paper(doc):
            skipped_filter += 1
            continue
        arxiv = arxiv_id_from_doc(doc)
        if not arxiv:
            skipped_no_arxiv.append(
                {
                    "bibcode": doc.get("bibcode"),
                    "title": doc.get("title"),
                    "year": doc.get("year"),
                    "cited_refs": doc.get("cited_refs"),
                    "doi": doc.get("doi"),
                    "esources": doc.get("esources"),
                }
            )
            continue
        n += 1
        grep = download_and_grep_arxiv(arxiv, NEEDLES_32000625, doc.get("bibcode"))
        row = {
            "bibcode": doc.get("bibcode"),
            "title": doc.get("title"),
            "year": doc.get("year"),
            "cited_refs": doc.get("cited_refs"),
            "arxiv_id": arxiv,
            "grep": grep,
        }
        results.append(row)
        hits = grep.get("source_hits") or grep.get("pdf_hits")
        if hits:
            print(f"HIT {doc.get('bibcode')} {arxiv} {hits}", flush=True)
        elif n % 20 == 0:
            print(f"grepped {n} filtered arXiv citing papers", flush=True)
    hits = [
        r
        for r in results
        if (r["grep"].get("source_hits") or r["grep"].get("pdf_hits"))
    ]
    save(
        GREP / "32000625_citing_arxiv.json",
        {
            "n_arxiv_grepped": len(results),
            "n_hits": len(hits),
            "n_skipped_filter": skipped_filter,
            "n_kept_no_arxiv": len(skipped_no_arxiv),
            "kept_no_arxiv": skipped_no_arxiv,
            "hits": hits,
            "results": results,
        },
    )
    print(
        f"citing arXiv grepped={len(results)} hits={len(hits)} "
        f"no_arxiv={len(skipped_no_arxiv)} filtered_out={skipped_filter}",
        flush=True,
    )


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("all", "extra"):
        extra_32000625_queries()
    if mode in ("all", "cites"):
        collect_citations()
    if mode in ("all", "sources"):
        grep_source_papers()
    if mode in ("all", "citing_grep"):
        grep_citing_arxiv()


if __name__ == "__main__":
    main()
