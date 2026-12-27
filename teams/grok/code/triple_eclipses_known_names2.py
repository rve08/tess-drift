"""GCVS, Sesame, ADS identifier searches for remaining names."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "triple_eclipses_known"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TOKEN = os.environ.get("ADS_TOKEN", "").strip()

GCVS = [
    "DM Sge",
    "HD 230988",
    "TIC 421256472",
    "TIC 270848701",
    "TIC 322159738",
    "KIC 5039441",
    "NSVS 8133638",
    "ASAS J112807-3454.8",
    "NSVS 2729390",
    "TIC 320829443",
    "TIC 57403673",
    "TIC 141875983",
]
SESAME = [
    "DM Sge",
    "HD 230988",
    "BD+18 4005",
    "TIC 421256472",
    "TIC 270848701",
    "TIC 353151196",
    "TIC 322159738",
    "TIC 170740143",
    "KIC 5039441",
    "KOI-6125",
    "TIC 320829443",
    "NSVS 8133638",
    "TIC 57403673",
    "ASAS J112807-3454.8",
    "TIC 141875983",
    "NSVS 2729390",
]
ADS = [
    ("id_dm_sge", 'identifier:"DM Sge" OR title:"DM Sge" OR abs:"DM Sge"'),
    ("id_hd230988", 'full:"HD 230988" OR identifier:"HD 230988"'),
    ("id_bd184005", 'full:"BD+18 4005" OR full:"BD +18 4005"'),
    ("obj_dm_sge2", 'object:"DM Sge"'),
    ("obj_kic5039441b", 'object:"KIC 5039441"'),
]


def fetch(url: str, dest: Path, timeout: int = 30) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def ads(q: str, name: str) -> None:
    dest = CACHE / "ads" / f"{name}.json"
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": 12}
    )
    req = urllib.request.Request(
        "https://api.adsabs.harvard.edu/v1/search/query?" + params,
        headers={"Authorization": "Bearer " + TOKEN},
    )
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            payload = json.loads(resp.read().decode())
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
    for doc in rec.get("docs") or []:
        print(" ", doc.get("year"), doc.get("bibcode"), doc.get("title"), flush=True)


def main() -> None:
    for name in GCVS:
        slug = name.replace(" ", "_").replace("+", "p")
        fetch(
            "http://www.sai.msu.su/gcvs/cgi-bin/search.cgi?search=" + urllib.parse.quote(name),
            CACHE / "pages" / f"gcvs_{slug}.html",
        )
    for name in SESAME:
        slug = name.replace(" ", "_").replace("+", "p")
        fetch(
            "https://cds.unistra.fr/cgi-bin/nph-sesame/-oxp/SNV?" + urllib.parse.quote(name),
            CACHE / "simbad" / f"sesame_{slug}.xml",
        )
    fetch(
        "https://simbad.cds.unistra.fr/simbad/sim-tap/sync?"
        + urllib.parse.urlencode(
            {
                "request": "doQuery",
                "lang": "adql",
                "format": "json",
                "query": "SELECT TOP 5 main_id, otype FROM ident JOIN basic ON ident.oidref = oid WHERE id = 'DM Sge'",
            }
        ),
        CACHE / "simbad" / "tap_dm_sge.json",
    )
    fetch(
        "https://www.aavso.org/vsx/index.php?view=search.top&search=HD+230988",
        CACHE / "vsx" / "html_hd230988.html",
    )
    for name, q in ADS:
        ads(q, name)
    print("done names2", flush=True)


if __name__ == "__main__":
    main()
