"""Inspect fetch4 results, extract Canli PDFs, search names."""
from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

from pypdf import PdfReader

CACHE = Path(r".\teams\grok\cache\two_lookups")
OUT = CACHE / "inspect4.txt"

NAMES = [
    "396654438",
    "5786621090154074240",
    "170185718",
    "1472024",
    "441738417",
    "387107961",
    "176615103",
    "187261476",
    "430002604",
    "431878376",
    "170740143",
    "5039441",
    "322159738",
    "270848701",
    "353151196",
    "DM Sge",
    "DMSge",
    "TTS-0074",
    "TTS 0074",
    "353265013",
    "190498704",
    "45813458",
    "32304746",
    "144637761",
    "122501841",
    "390299306",
    "50492743",
    "278520683",
    "127011022",
    "187663930",
    "202664216",
    "272082148",
    "63219967",
    "383190695",
    "419472072",
    "24077360",
    "288549085",
    "263306118",
    "243569925",
    "450338244",
    "26271720",
    "51172131",
    "77259751",
    "192818571",
    "429045307",
    "422252417",
    "20573436",
    "245131999",
    "210037094",
    "150085705",
    "5593826360487373696",
    "450662599",
    "453535118",
    "349202681",
    "311730600",
    "115396972",
    "343482122",
    "386212252",
    "313490382",
    "136272989",
    "182835633",
    "155891372",
    "276984693",
    "108039145",
    "BX CrB",
    "AU Pup",
    "GT Lup",
    "V402 Cen",
    "V0402 Cen",
    "HD 118992",
    "HD 143660",
]


def pdf_text(path: Path) -> str:
    try:
        reader = PdfReader(str(path))
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    except Exception as exc:
        return f"[PDF extract failed: {exc}]"


def search_text(label: str, text: str, lines: list[str]) -> None:
    hits = []
    for name in NAMES:
        if name.lower() in text.lower() or name in text:
            hits.append(name)
    if hits:
        lines.append(f"HIT {label}: {', '.join(hits)}")
        for name in hits:
            idx = text.lower().find(name.lower())
            if idx < 0:
                idx = text.find(name)
            snippet = re.sub(r"\s+", " ", text[max(0, idx - 80) : idx + 120])
            lines.append(f"  {name}: {snippet}")


def main() -> None:
    lines: list[str] = []
    log = json.loads((CACHE / "fetch4_log.json").read_text(encoding="utf-8"))
    fails = [row for row in log if not row.get("ok")]
    lines.append(f"fetch4 fails {len(fails)}/{len(log)}")
    for row in fails:
        lines.append(f"  FAIL {row.get('error')} | {row.get('url')}")

    # Gaia
    for path in sorted((CACHE / "gaia").glob("dr3_nss_*.json")) + [
        CACHE / "gaia" / "dr4_source_retry_1b.json"
    ]:
        lines.append(f"GAIA {path.name}: {path.read_text(encoding='utf-8')[:400]}")

    # Zenodo author search
    for name in [
        "zenodo_author_canli.json",
        "zenodo_quantavane.json",
        "zenodo_transit_trials.json",
        "zenodo_tts0074.json",
    ]:
        path = CACHE / "zenodo" / name
        text = path.read_text(encoding="utf-8", errors="replace")
        lines.append(f"ZSEARCH {name} bytes={path.stat().st_size} head={text[:180]!r}")
        try:
            data = json.loads(text)
            hits = data.get("hits", {}).get("hits", [])
            lines.append(f"  n={len(hits)} total={data.get('hits', {}).get('total')}")
            for hit in hits:
                rec = hit.get("metadata") or hit
                lines.append(f"  recid={hit.get('id') or hit.get('recid')} title={rec.get('title')}")
        except Exception as exc:
            lines.append(f"  parse fail {exc}")

    # Extract Zenodo PDFs and search files
    text_dir = CACHE / "zenodo" / "text"
    text_dir.mkdir(parents=True, exist_ok=True)
    file_dir = CACHE / "zenodo" / "files"
    lines.append(f"zenodo files {len(list(file_dir.glob('*')))}")
    for path in sorted(file_dir.glob("*")):
        if path.suffix.lower() == ".pdf" or path.name.lower().endswith(".pdf"):
            text = pdf_text(path)
            (text_dir / (path.name + ".txt")).write_text(text, encoding="utf-8")
            lines.append(f"PDF {path.name} chars={len(text)}")
            search_text(f"zenodo:{path.name}", text, lines)
        elif path.suffix.lower() in {".csv", ".txt", ".json", ".md", ".tex"}:
            text = path.read_text(encoding="utf-8", errors="replace")
            search_text(f"zenodo:{path.name}", text, lines)
        else:
            # try as text
            raw = path.read_bytes()[:20]
            if raw.startswith(b"%PDF"):
                text = pdf_text(path)
                (text_dir / (path.name + ".txt")).write_text(text, encoding="utf-8")
                lines.append(f"PDF {path.name} chars={len(text)}")
                search_text(f"zenodo:{path.name}", text, lines)
            else:
                lines.append(f"SKIP {path.name} bytes={path.stat().st_size} head={raw!r}")

    # GitHub PDFs
    repo = CACHE / "github" / "repo" / "quantavane-astronomy-records-main"
    gh_text = CACHE / "github" / "pdf_text"
    gh_text.mkdir(parents=True, exist_ok=True)
    pdfs = list(repo.rglob("*.pdf"))
    lines.append(f"github pdfs {len(pdfs)}")
    for path in pdfs:
        rel = path.relative_to(repo).as_posix()
        # skip figure-only pdfs by name when possible, but still extract paper/note
        text = pdf_text(path)
        safe = rel.replace("/", "__")
        (gh_text / (safe + ".txt")).write_text(text, encoding="utf-8")
        if any(k in path.name.lower() for k in ("paper", "note")) or path.parent.name in {"paper", "note"}:
            lines.append(f"GH PDF {rel} chars={len(text)}")
        search_text(f"github:{rel}", text, lines)

    # GitHub text files again, including py
    for path in repo.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in {".py", ".md", ".tex", ".csv", ".json", ".txt", ".cff"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        search_text(f"github:{path.relative_to(repo).as_posix()}", text, lines)

    # Transit Trials zip
    zpath = CACHE / "github" / "transit-trials-main.zip"
    tdir = CACHE / "github" / "transit-trials"
    if zpath.exists() and zpath.stat().st_size > 100 and zipfile.is_zipfile(zpath):
        tdir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zpath) as zf:
            zf.extractall(tdir)
            lines.append(f"transit zip items {len(zf.namelist())}")
        for path in tdir.rglob("*"):
            if path.is_file() and path.suffix.lower() in {".md", ".txt", ".csv", ".json", ".py", ".html"}:
                text = path.read_text(encoding="utf-8", errors="replace")
                search_text(f"transit:{path.relative_to(tdir).as_posix()}", text, lines)
    else:
        lines.append(f"transit zip missing or bad size={zpath.stat().st_size if zpath.exists() else 'none'}")

    api = CACHE / "pages" / "github_derek_transit_trials_api.json"
    if api.exists():
        lines.append(f"transit api {api.read_text(encoding='utf-8', errors='replace')[:400]}")

    # ADS
    for path in sorted((CACHE / "ads").glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if "response" in data:
            n = data["response"].get("numFound")
            titles = [d.get("title", [""])[0][:80] for d in data["response"].get("docs", [])[:5]]
            lines.append(f"ADS {path.name} n={n} {titles}")
        elif "error" in data:
            lines.append(f"ADS {path.name} error {data.get('error')}")

    # ASAS-SN csv
    for path in sorted((CACHE / "asassn").glob("*.csv")):
        text = path.read_text(encoding="utf-8", errors="replace")
        lines.append(f"ASASSN {path.name} bytes={path.stat().st_size}")
        lines.append(text[:500].replace("\n", " | "))

    # VizieR hits: files with a data row after header
    for path in sorted((CACHE / "vizier").glob("*.tsv")):
        text = path.read_text(encoding="utf-8", errors="replace")
        data_rows = [
            ln
            for ln in text.splitlines()
            if ln.strip() and not ln.startswith("#") and not ln.startswith("OID") and not ln.startswith("---") and "\t" in ln
        ]
        # skip column-name rows
        data_rows = [ln for ln in data_rows if not ln.startswith("TIC\t") and "deg" not in ln[:20]]
        if data_rows:
            lines.append(f"VIZ {path.name} rows={len(data_rows)} first={data_rows[0][:180]}")

    # Remaining arxiv papers
    ids = [
        "396654438",
        "170185718",
        "441738417",
        "387107961",
        "176615103",
        "187261476",
        "430002604",
        "431878376",
        "1472024",
        "5039441",
        "5786621090154074240",
    ]
    for path in sorted((CACHE / "arxiv").glob("*.html")):
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = [i for i in ids if i in text]
        if hits:
            lines.append(f"ARXIV {path.name} hits {hits}")

    # SIMBAD
    for path in sorted((CACHE / "pages").glob("simbad_*.html")):
        text = path.read_text(encoding="utf-8", errors="replace")
        lines.append(f"SIMBAD {path.name} bytes={path.stat().st_size} head={text[:120]!r}")

    # Borkovits PDF
    pdf = CACHE / "arxiv" / "2502.09480.pdf"
    if pdf.exists():
        text = pdf_text(pdf)
        (CACHE / "arxiv" / "2502.09480.txt").write_text(text, encoding="utf-8")
        lines.append(f"Borkovits PDF chars={len(text)}")
        for key in ["5039441", "next", "2027", "prediction", "third-body eclipse"]:
            if key.lower() in text.lower():
                idx = text.lower().find(key.lower())
                lines.append(f"  {key}: {re.sub(r'\\s+', ' ', text[max(0, idx-60):idx+140])}")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT} lines={len(lines)}")


if __name__ == "__main__":
    main()
