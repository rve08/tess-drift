"""Fast raw-byte grep of citing arXiv papers for TIC 32000625 names.
Does not use ADS_TOKEN.
"""
from __future__ import annotations

import gzip
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "round6"
ADS = CACHE / "ads"
ARXIV = CACHE / "arxiv"
GREP = CACHE / "grep"
ARXIV.mkdir(parents=True, exist_ok=True)
GREP.mkdir(parents=True, exist_ok=True)

NEEDLES = [
    b"32000625",
    b"TYC 9155-22-1",
    b"TYC 9155-00022-1",
    b"9155-00022-1",
    b"9155-22-1",
    b"03435710-7128445",
    b"J03435710-7128445",
    b"4642053155197039104",
    b"J034357.1-712845",
    b"J034357.10-712844",
    b"J034357.14-712844",
    b"WISE J034357",
    b"ASASSN-V J034357",
]

TESS_EB_REFS = {
    "2021ApJ...912..123J",
    "2022ApJS..258...16P",
    "2022ApJS..259...50S",
}

TITLE_TERMS = (
    "tess",
    "eclips",
    "timing",
    "triple",
    "third body",
    "third star",
    "o-c",
    "ltte",
    "hierarchical",
)


def arxiv_id_from_doc(doc: dict) -> str | None:
    for ident in doc.get("identifier") or []:
        text = str(ident)
        if text.lower().startswith("arxiv:"):
            return text.split(":", 1)[1]
    return None


def keep(doc: dict) -> bool:
    cited = set(doc.get("cited_refs") or [])
    if cited & TESS_EB_REFS:
        return True
    title = (doc.get("title") or "").lower()
    return any(term in title for term in TITLE_TERMS)


def payload(blob: bytes) -> bytes:
    if blob[:2] == b"\x1f\x8b":
        try:
            return gzip.decompress(blob)
        except OSError:
            return blob
    return blob


def find_hits(blob: bytes) -> list[str]:
    data = payload(blob)
    hits = []
    for needle in NEEDLES:
        if needle in blob or needle in data:
            hits.append(needle.decode())
        elif needle.lower() in blob.lower() or needle.lower() in data.lower():
            hits.append(needle.decode())
    return hits


def download(arxiv_id: str) -> tuple[Path | None, str | None]:
    safe = arxiv_id.replace("/", "_")
    dest = ARXIV / f"{safe}.src"
    if dest.exists() and dest.stat().st_size > 0:
        return dest, None
    url = f"https://export.arxiv.org/e-print/{arxiv_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "tess-drift-grok-round6/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            dest.write_bytes(resp.read())
        time.sleep(0.35)
        return dest, None
    except Exception as exc:  # noqa: BLE001
        time.sleep(0.35)
        return None, type(exc).__name__ + ": " + str(exc)


def main() -> None:
    data = json.loads((ADS / "32000625_citing_unique.json").read_text(encoding="utf-8"))
    results = []
    no_arxiv = []
    skipped = 0
    for doc in data.get("docs") or []:
        if not keep(doc):
            skipped += 1
            continue
        arxiv = arxiv_id_from_doc(doc)
        row = {
            "bibcode": doc.get("bibcode"),
            "title": doc.get("title"),
            "year": doc.get("year"),
            "cited_refs": doc.get("cited_refs"),
            "arxiv_id": arxiv,
        }
        if not arxiv:
            no_arxiv.append(row)
            continue
        path, err = download(arxiv)
        row["download_error"] = err
        if path is None:
            row["hits"] = []
        else:
            row["hits"] = find_hits(path.read_bytes())
            row["bytes"] = path.stat().st_size
        results.append(row)
        if row.get("hits"):
            print(f"HIT {row['bibcode']} {arxiv} {row['hits']}", flush=True)
        elif len(results) % 25 == 0:
            print(f"checked {len(results)} arXiv citing papers", flush=True)
    hits = [r for r in results if r.get("hits")]
    failed = [r for r in results if r.get("download_error")]
    out = {
        "n_checked": len(results),
        "n_hits": len(hits),
        "n_failed": len(failed),
        "n_no_arxiv": len(no_arxiv),
        "n_skipped": skipped,
        "hits": hits,
        "failed": failed,
        "no_arxiv": no_arxiv,
        "results": results,
    }
    (GREP / "32000625_citing_fast.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(
        f"done checked={len(results)} hits={len(hits)} failed={len(failed)} "
        f"no_arxiv={len(no_arxiv)} skipped={skipped}",
        flush=True,
    )


if __name__ == "__main__":
    main()
