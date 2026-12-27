"""Remaining ADS/Gaia/VSX/QLP lookups for 13-novelty-new-claims. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "new_claims"
for sub in ("ads", "gaia", "pages", "vizier", "mast", "vsx"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def ads(q: str, name: str) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier", "rows": 15, "start": 0}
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
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"))
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 60) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def tap(sql: str, name: str) -> None:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / "gaia" / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, "ok", len(body))
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__)
            time.sleep(2 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(
        type(last).__name__ + ": " + str(last), encoding="utf-8"
    )
    print("TAP", name, "FAIL", type(last).__name__)


def main() -> None:
    ads('abs:238878215 OR abs:"238878215"', "abs_238")
    ads('abs:125787704', "abs_125")
    ads('abs:412074304', "abs_412")
    ads('abs:59453672', "abs_594")
    ads('abs:370440624', "abs_370")
    ads('abs:414026507', "abs_414")
    ads('abs:470026602', "abs_470")
    ads('abs:306768262', "abs_306")
    ads('abs:11479549', "abs_114")
    ads('abs:195335089', "abs_195")
    ads('full:"ASASSN-V J201545.10+373555.2" OR full:"ASASSN-V J201545.09+373554.9"', "name_114")
    ads('full:"ASASSN-V J071131.63-153341.3" OR full:"ASASSN-V J071131.62-153341.5"', "name_306")
    ads('full:"ZTF J220417.14+552607.2"', "name_470")
    ads('full:"ZTF J205454.48+395055.3"', "name_195")
    ads('full:"ASAS J024051-7326.2" OR full:"ASASSN-V J024051.14-732613.6"', "name_238")
    ads('full:"ASASSN-V J222721.05+564425.3"', "name_414")
    ads("bibcode:2025ApJS..279...50K", "kostov2025_bib")
    ads('author:"Kostov" AND abs:"TIC 238878215"', "kostov_238")
    ads('abs:"QLP" AND abs:"timestamp error"', "qlp_ts_err")
    ads('full:"QLP" AND full:"Sector 14" AND full:"BJD"', "qlp_s14_bjd")
    ads('full:"MIT Quick-Look Pipeline" AND full:"timestamp"', "qlp_mit_ts")
    ads("bibcode:2021RNAAS...5..250K", "drn001_bib")
    ads("bibcode:2020RNAAS...4..204H", "huang2020_bib")

    ids_a = "4643798187526053632,5612234697703939200,6060833930032002176"
    ids_b = "3363552132614602880,5243829651635260544,2007566227834657280"
    ids_c = "2197919453268607744,2935991578576614912,2060834645625452288"
    ids_d = "1872913471188045184"
    for tag, chunk in (("a", ids_a), ("b", ids_b), ("c", ids_c), ("d", ids_d)):
        tap(
            "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit "
            f"WHERE source_id IN ({chunk})",
            f"dr4_nss_final_{tag}",
        )
        tap(
            "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
            f"WHERE source_id IN ({chunk})",
            f"dr3_eb_{tag}",
        )

    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-txt?-source=B/vsx/vsx&Name=ASAS%20J024051-7326.2",
        CACHE / "vsx" / "vizier_asas_j024051.txt",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/VizieR-4?-source=B/vsx/vsx&-c=040.2147-73.4369&-c.rs=0.2",
        CACHE / "vsx" / "vizier_cone_238.html",
    )
    fetch("https://arxiv.org/pdf/2603.22236", CACHE / "mast" / "qlp_drn004b.pdf")
    fetch(
        "https://iopscience.iop.org/article/10.3847/2515-5172/ac2ef0/pdf",
        CACHE / "mast" / "qlp_drn001.pdf",
    )
    fetch(
        "https://iopscience.iop.org/article/10.3847/2515-5172/ac9cd5/pdf",
        CACHE / "mast" / "qlp_drn002.pdf",
    )
    fetch(
        "https://iopscience.iop.org/article/10.3847/2515-5172/acb0c3/pdf",
        CACHE / "mast" / "qlp_drn003.pdf",
    )
    fetch("https://arxiv.org/abs/2309.14200", CACHE / "pages" / "kostov2024_abs2.html")
    fetch("https://arxiv.org/html/2510.27470v1", CACHE / "pages" / "kostov2026v1.html")
    fetch(
        "https://archive.stsci.edu/contents/newsletters.html",
        CACHE / "mast" / "mast_newsletters.html",
    )
    fetch(
        "https://archive.stsci.edu/hlsp/qlp",
        CACHE / "mast" / "qlp_hlsp3.html",
    )
    fetch(
        "https://tasoc.dk/",
        CACHE / "pages" / "tasoc.html",
        timeout=30,
    )

    # SIMBAD HTML
    for tic, gaia in (
        ("238878215", "4643798187526053632"),
        ("470026602", "2197919453268607744"),
        ("306768262", "2935991578576614912"),
        ("11479549", "2060834645625452288"),
        ("195335089", "1872913471188045184"),
        ("125787704", "5612234697703939200"),
    ):
        fetch(
            "https://simbad.cds.unistra.fr/simbad/sim-id?Ident="
            + urllib.parse.quote(f"Gaia DR3 {gaia}")
            + "&submit=submit+id",
            CACHE / "pages" / f"simbad_{tic}.html",
            timeout=40,
        )
        time.sleep(0.3)


if __name__ == "__main__":
    main()
