"""Open remaining NSS rows, ETV cones, and V1175 Her papers."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "seven_hidden"
UA = {"User-Agent": "tess-drift-grok/1.0"}
HOST = "vizier.cfa.harvard.edu"
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))
NEEDLES = [s["tic"] for s in STARS] + [s["gaia_dr4"] for s in STARS] + [
    "V1175 Her",
    "V1069 Per",
    "NN Lyn",
]


def ads(q: str, name: str, rows: int = 15) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": rows, "start": 0}
    )
    req = urllib.request.Request(
        "https://api.adsabs.harvard.edu/v1/search/query?" + params,
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        rec = {
            "q": q,
            "numFound": payload.get("response", {}).get("numFound"),
            "docs": [
                {
                    "bibcode": d.get("bibcode"),
                    "title": (d.get("title") or [None])[0],
                    "year": d.get("year"),
                    "author": (d.get("author") or [None])[0],
                    "identifier": d.get("identifier"),
                    "abstract": d.get("abstract"),
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 40) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140], flush=True)


def vizier(source: str, extra: str, name: str) -> None:
    url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=35)
    time.sleep(0.15)


def grep_file(path: Path) -> None:
    if not path.exists():
        print("GREP", path.name, "missing", flush=True)
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = [n for n in NEEDLES if n in text]
    print("GREP", path.name, "hits", ",".join(hits) if hits else "none", "bytes", path.stat().st_size, flush=True)


def pdf_grep(path: Path) -> None:
    from pypdf import PdfReader

    try:
        reader = PdfReader(str(path))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        path.with_suffix(".txt").write_text(text, encoding="utf-8")
        hits = [n for n in NEEDLES if n in text]
        print("PDF", path.name, "pages", len(reader.pages), "hits", ",".join(hits) if hits else "none", flush=True)
    except Exception as exc:  # noqa: BLE001
        print("PDF", path.name, "FAIL", type(exc).__name__, flush=True)


def main() -> None:
    print("start finish", flush=True)
    vizier("I/357", "Source=379790149667277824", "i357_194")
    vizier("I/357", "Source=1894125215132974080", "i357_280")
    vizier("I/357", "Source=360074463074725120", "i357_241")
    vizier("I/357", "Source=1298281378502055296", "i357_258")
    vizier("I/357", "Source=1011157007967734272", "i357_397")

    for s in STARS:
        tic = s["tic"]
        ra = s["ra"]
        dec = s["dec"]
        cone = f"-c={ra}%20{dec}&-c.rs=20"
        vizier("J/MNRAS/455/4136/table2", cone, f"bork2_{tic}")
        vizier("J/MNRAS/455/4136/table3", cone, f"bork3_{tic}")
        vizier("J/MNRAS/520/2386", cone, f"rowan_{tic}")
        vizier("J/MNRAS/527/3995", cone, f"k2024_{tic}")
        vizier("J/ApJS/254/10", cone, f"wuma_{tic}")
        vizier("J/ApJS/249/31", cone, f"lamost_{tic}")
        vizier("J/AJ/171/29/table2", f"TIC={tic}", f"k2026tic_{tic}")
        vizier("J/ApJS/259/66/table1", f"TIC={tic}", f"k2022tic_{tic}")
        vizier("J/A+A/670/A75/table1", f"GaiaDR3={s['gaia_dr4']}", f"czavtic_{tic}")

    ads('full:"V 1175 Her" OR abs:"V 1175 Her" OR title:"V1175 Her"', "name_v1175b")
    ads('full:"NN Lyn" OR abs:"NN Lyn" OR title:"NN Lyn" OR full:"NNLyn"', "name_nnlyn2")
    ads('full:"V 1069 Per" OR abs:"V 1069 Per" OR title:"V1069 Per"', "name_v1069b")
    ads('full:"HH UMa and V1175 Her"', "chang2023")
    ads("bibcode:2023RAA....23d5017C", "chang_bib")
    ads("bibcode:2018AJ....156...88L", "lu_bib")
    ads("bibcode:2023arXiv230811345J", "joshi_bib")

    pages = [
        ("https://arxiv.org/html/2308.11345", "joshi_2308.11345.html"),
        ("https://arxiv.org/pdf/2308.11345", "joshi_2308.11345.pdf"),
        ("https://iopscience.iop.org/article/10.1088/1674-4527/acc2a0", "chang_iop.html"),
        ("https://arxiv.org/abs/2308.11345", "joshi_abs.html"),
        ("https://ui.adsabs.harvard.edu/abs/2023RAA....23d5017C/abstract", "chang_ads.html"),
        ("https://ui.adsabs.harvard.edu/abs/2018AJ....156...88L/abstract", "lu_ads.html"),
    ]
    for url, name in pages:
        fetch(url, CACHE / "pages" / name, timeout=50)
        if name.endswith(".html"):
            grep_file(CACHE / "pages" / name)
    pdf_grep(CACHE / "pages" / "joshi_2308.11345.pdf")

    fetch(
        "https://simbad.harvard.edu/simbad/sim-id?Ident=V1175+Her&submit=submit+id",
        CACHE / "simbad" / "harvard_V1175_Her2.html",
        timeout=35,
    )
    fetch(
        "https://simbad.cds.unistra.fr/simbad/sim-id?Ident=V1175+Her",
        CACHE / "simbad" / "cds_V1175_Her.html",
        timeout=35,
    )
    print("done finish", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
