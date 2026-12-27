"""Fetch remaining papers/PDFs and extract text for 13-novelty-new-claims."""
from __future__ import annotations

import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "new_claims"
for sub in ("pages", "mast", "vizier"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "tess-drift-grok/1.0"}


def fetch(url: str, dest: Path, timeout: int = 90) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def pdf_text(src: Path, dest: Path) -> None:
    try:
        from pypdf import PdfReader
    except Exception:
        try:
            from PyPDF2 import PdfReader
        except Exception as exc:  # noqa: BLE001
            dest.write_text("no pdf library: " + str(exc), encoding="utf-8")
            print("PDF", src.name, "no library")
            return
    try:
        reader = PdfReader(str(src))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        dest.write_text(text, encoding="utf-8")
        print("PDF", src.name, "pages", len(reader.pages), "chars", len(text))
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("PDF", src.name, "FAIL", type(exc).__name__)


def main() -> None:
    fetch("https://arxiv.org/pdf/2309.14200", CACHE / "pages" / "kostov2024.pdf")
    fetch("https://arxiv.org/pdf/2510.27470", CACHE / "pages" / "kostov2026.pdf")
    fetch("https://arxiv.org/pdf/2202.05790", CACHE / "pages" / "kostov2022.pdf")
    fetch("https://arxiv.org/pdf/2511.07554", CACHE / "pages" / "majewski2025.pdf")
    fetch("https://arxiv.org/pdf/2603.22236", CACHE / "mast" / "qlp_drn004.pdf")
    fetch("https://arxiv.org/html/2603.22236", CACHE / "mast" / "qlp_drn004.html")
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_14_drn19_v02.pdf",
        CACHE / "mast" / "drn_s14.pdf",
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_15_drn21_v02.pdf",
        CACHE / "mast" / "drn_s15.pdf",
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_80_drn112_v02.pdf",
        CACHE / "mast" / "drn_s80.pdf",
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_85_drn118_v02.pdf",
        CACHE / "mast" / "drn_s85.pdf",
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_100_drn137_v01.pdf",
        CACHE / "mast" / "drn_s100.pdf",
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_101_drn138_v01.pdf",
        CACHE / "mast" / "drn_s101.pdf",
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_102_drn140_v01.pdf",
        CACHE / "mast" / "drn_s102.pdf",
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_103_drn141_v01.pdf",
        CACHE / "mast" / "drn_s103.pdf",
    )
    fetch(
        "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_104_drn142_v01.pdf",
        CACHE / "mast" / "drn_s104.pdf",
    )
    fetch(
        "https://vizier.cds.unistra.fr/viz-bin/VizieR-3?-source=J/MNRAS/527/3995",
        CACHE / "vizier" / "cds_kostov2024.html",
    )
    fetch(
        "https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=Kostov%202024%20quadruple",
        CACHE / "vizier" / "cds_kostov2024_search.html",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/VizieR-3?-source=J/MNRAS/527/3995/table1",
        CACHE / "vizier" / "idia_kostov2024_t1.html",
    )

    for src_name, dest_name, folder in (
        ("kostov2024.pdf", "kostov2024.pdf.txt", "pages"),
        ("kostov2026.pdf", "kostov2026.pdf.txt", "pages"),
        ("kostov2022.pdf", "kostov2022.pdf.txt", "pages"),
        ("majewski2025.pdf", "majewski2025.pdf.txt", "pages"),
        ("qlp_datadesc.pdf", "qlp_datadesc.pdf.txt", "mast"),
        ("qlp_drn004.pdf", "qlp_drn004.pdf.txt", "mast"),
        ("drn_s14.pdf", "drn_s14.pdf.txt", "mast"),
        ("drn_s15.pdf", "drn_s15.pdf.txt", "mast"),
        ("drn_s80.pdf", "drn_s80.pdf.txt", "mast"),
        ("drn_s85.pdf", "drn_s85.pdf.txt", "mast"),
        ("drn_s100.pdf", "drn_s100.pdf.txt", "mast"),
        ("drn_s101.pdf", "drn_s101.pdf.txt", "mast"),
        ("drn_s102.pdf", "drn_s102.pdf.txt", "mast"),
        ("drn_s103.pdf", "drn_s103.pdf.txt", "mast"),
        ("drn_s104.pdf", "drn_s104.pdf.txt", "mast"),
    ):
        src = CACHE / folder / src_name
        if src.exists() and src.stat().st_size > 1000:
            pdf_text(src, CACHE / folder / dest_name)
        else:
            print("SKIP", src_name, src.stat().st_size if src.exists() else "missing")
        time.sleep(0.05)


if __name__ == "__main__":
    main()
