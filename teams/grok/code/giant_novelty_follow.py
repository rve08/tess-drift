"""Follow-up lookups for 38-grok-giant. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "giant_novelty"
UA = {"User-Agent": "tess-drift-grok/1.0"}
HOST = "vizier.cfa.harvard.edu"
RA = "117.0976427"
DEC = "-34.3848383"


def fetch(url: str, dest: Path, timeout: int = 70) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def ads(q: str, name: str, rows: int = 15) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    dest = CACHE / "ads" / f"{name}.json"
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
    dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def vizier(source: str, extra: str, name: str) -> None:
    url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=40)
    time.sleep(0.2)


def extract(pdf: Path, txt: Path) -> None:
    from pypdf import PdfReader

    try:
        reader = PdfReader(str(pdf))
        text = "\n".join((p.extract_text() or "") for p in reader.pages)
        txt.write_text(text, encoding="utf-8")
        print("PDF", pdf.name, "pages", len(reader.pages), "chars", len(text), flush=True)
    except Exception as exc:  # noqa: BLE001
        txt.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("PDF", pdf.name, "FAIL", type(exc).__name__, flush=True)


def main() -> None:
    print("start giant_follow", flush=True)
    cone = f"-c={RA}%20{DEC}&-c.rs=30"
    vizier("III/233", cone, "torun_iii233")
    vizier("J/A+A/469/799", cone, "szczerba2007")
    vizier("B/pastel/pastel", cone, "pastel")
    vizier("III/135A", cone, "hd_parent")
    vizier("I/239/hip_main", cone, "hip_retry")
    vizier("V/50/catalog", cone, "ppm_retry")
    vizier("J/MNRAS/427/343/table1", cone, "soybean_t1")
    ads('full:"TYC 279-024162-1" OR full:"TYC 279-2416-2" OR full:"UCAC4 279-024162"', "tyc")
    ads('full:"ATLAS LPV" AND full:"074823"', "atlas_name")
    ads('abs:"EE Cep" OR abs:"EE Cephei"', "eecep", rows=10)
    ads(
        '(abs:"epsilon Aurigae" OR abs:"eps Aur") AND (abs:analogue OR abs:analog OR abs:cousin OR abs:"similar to")',
        "epsaur_analog",
        rows=15,
    )
    ads(
        '(abs:"dark disc" OR abs:"dark disk" OR abs:"dusty disc" OR abs:"dusty disk") AND (abs:eclipse OR abs:eclipsing) AND (abs:giant OR abs:supergiant)',
        "darkdisc_eclipse",
        rows=15,
    )
    ads('abs:"Gaia DR4" AND abs:"Dormant black holes discovered in binaries"', "gaia_bh_dr4", rows=5)
    for arxid, name in (
        ("2612.04279", "gaia_bh"),
        ("2612.29369", "plausible_bh"),
        ("2612.06390", "bh14"),
        ("2612.33435", "gaia_eleven"),
        ("2612.23196", "massgap"),
    ):
        fetch(f"https://arxiv.org/pdf/{arxid}", CACHE / "pages" / f"{name}.pdf", timeout=80)
        time.sleep(1)
        fetch(f"https://arxiv.org/html/{arxid}", CACHE / "pages" / f"{name}.html", timeout=60)
        time.sleep(1)
        pdf = CACHE / "pages" / f"{name}.pdf"
        if pdf.exists() and pdf.stat().st_size > 1000 and not pdf.read_bytes()[:8].startswith(b"HTTP"):
            extract(pdf, CACHE / "pages" / f"{name}.txt")
    ids = ["5593826360487373696", "150085705", "07482343-3423053", "TYC 279-024162"]
    for path in sorted((CACHE / "pages").glob("*.txt")) + sorted((CACHE / "pages").glob("*.html")):
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = [i for i in ids if i in text]
        if hits:
            print("HIT", path.name, hits, flush=True)
    print("done giant_follow", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
