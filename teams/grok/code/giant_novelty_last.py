"""Last lookups for 38-grok-giant. ADS_TOKEN never printed."""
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
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
GIANT = "5593826360487373696"
TIC = "150085705"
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


def tap(sql: str, name: str) -> None:
    dest = CACHE / "gaia" / f"{name}.json"
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=80) as resp:
                dest.write_bytes(resp.read())
            print("TAP", name, "ok", dest.stat().st_size, flush=True)
            time.sleep(0.7)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", flush=True)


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
    print("start giant_last", flush=True)
    cone = f"-c={RA}%20{DEC}&-c.rs=30"
    cone60 = f"-c={RA}%20{DEC}&-c.rs=60"
    vizier("I/193/ppmxl", cone, "ppmxl")
    vizier("I/146/ppm", cone, "ppm_i146")
    vizier("II/341/vphasp", cone, "vphas")
    vizier("VI/114/shs", cone, "shs")
    vizier("J/A+A/393/887", cone, "be_kohoutek")
    vizier("V/114", cone, "be_jaschek")
    vizier("J/ApJS/161/118", cone, "be_mcswain")
    vizier("J/A+A/546/A16", cone, "rvtau_gielen")
    vizier("B/ocl/clusters", cone60, "dias_clusters")
    vizier("J/A+A/640/A1/nodup", cone, "cg_members")
    vizier("I/305/out", cone, "gsc23")
    vizier("III/272", f"Source={GIANT}", "rave4")
    vizier("B/pastel/pastel", f"ID=Gaia*{GIANT}*", "pastel_id")

    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax FROM gaiadr4.gaia_source "
        f"WHERE source_id = {GIANT}",
        "dr4_src_retry",
    )
    tap(
        "SELECT source_id, best_class_name FROM gaiadr4.vari_classifier_result "
        f"WHERE source_id = {GIANT}",
        "dr4_class_retry",
    )
    tap(
        "SELECT table_name FROM tap_schema.tables WHERE "
        "table_name LIKE '%bh%' OR table_name LIKE '%dark%' OR table_name LIKE '%compact%'",
        "dr4_bh_tables",
    )

    fetch(
        f"https://exofop.ipac.caltech.edu/tess/target.php?id={TIC}&json",
        CACHE / "pages" / "exofop.json",
        timeout=40,
    )
    fetch(
        "https://simbad.cds.unistra.fr/simbad/sim-tap/sync?"
        + urllib.parse.urlencode(
            {
                "request": "doQuery",
                "lang": "ADQL",
                "format": "json",
                "query": (
                    "SELECT main_id, otype, sp_type FROM basic JOIN ident ON oid=ident.oidref "
                    f"WHERE ident.id = 'Gaia DR3 {GIANT}'"
                ),
            }
        ),
        CACHE / "simbad" / "cds_tap.json",
        timeout=40,
    )

    ads('abs:"ELHC 10" OR object:"ELHC 10"', "elhc10")
    ads('abs:"OGLE-LMC-ECL-11893" OR object:"OGLE-LMC-ECL-11893"', "ogle11893")
    ads(
        '(abs:"dark disc" OR abs:"dark disk" OR abs:"dusty disc" OR abs:"dusty disk") AND (abs:eclipse OR abs:eclipsing) AND (abs:period OR abs:days)',
        "disc_eclipse_period",
        rows=20,
    )
    ads('abs:"Gaia DR4" AND abs:"long eclipse"', "dr4_long_eclipse")
    ads('full:"S62E001098" OR full:"GSC 2.3 S62E001098"', "gsc")

    for arxid, name in (
        ("2612.22381", "p2612_22381"),
        ("2612.06217", "p2612_06217"),
        ("2612.19351", "p2612_19351"),
        ("2612.04329", "p2612_04329"),
        ("2612.02630", "p2612_02630"),
        ("2612.15148", "p2612_15148"),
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
    print("done giant_last", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
