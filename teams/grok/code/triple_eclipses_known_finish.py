"""Retry failed name catalogues and remaining name searches for 59-grok-a."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "triple_eclipses_known"
UA = {"User-Agent": "tess-drift-grok/1.0 (novelty lookup)"}
TOKEN = os.environ.get("ADS_TOKEN", "").strip()

STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))

EXTRA_NAMES = {
    "421256472": ["TIC 421256472", "Gaia DR3 5772491919057111424", "2MASS J14272201-8229553"],
    "270848701": [
        "TIC 270848701",
        "Gaia DR3 5329503318496519680",
        "2MASS J08482429-4723083",
        "ASASSN-V J084824.33-472309.0",
        "GDS_J0848242-472308",
    ],
    "353151196": [
        "TIC 353151196",
        "Gaia DR3 4515264384911734016",
        "2MASS J19150589+1825521",
        "DM Sge",
        "HD 230988",
        "BD+18 4005",
        "TYC 1603-00363-1",
        "ASASSN-V J191505.91+182550.0",
    ],
    "322159738": ["TIC 322159738", "Gaia DR3 270031882460719360", "2MASS J05453137+5859219"],
    "170740143": [
        "TIC 170740143",
        "Gaia DR3 2073575717651114752",
        "2MASS J19533836+4009244",
        "KIC 5039441",
        "KOI-6125",
        "KID05039441",
        "ASASSN-V J195338.36+400924.3",
    ],
    "320829443": [
        "TIC 320829443",
        "Gaia DR3 4583434208889857152",
        "2MASS J18065754+2741277",
        "NSVS 8133638",
        "ASASSN-V J180657.68+274127.4",
    ],
    "57403673": [
        "TIC 57403673",
        "Gaia DR3 5399303172779467776",
        "2MASS J11280679-3454488",
        "ASAS J112807-3454.8",
        "ASASSN-V J112806.68-345448.7",
    ],
    "141875983": [
        "TIC 141875983",
        "Gaia DR3 1561491847871239680",
        "2MASS J13530699+5436299",
        "NSVS 2729390",
        "TYC 3851-00946-1",
        "ASASSN-V J135307.04+543630.0",
    ],
}


def slug(text: str) -> str:
    return (
        text.replace(" ", "_")
        .replace("+", "p")
        .replace("/", "_")
        .replace(":", "")
        .replace("*", "")
    )


def fetch(url: str, dest: Path, timeout: int = 35, headers: dict | None = None) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=headers or UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("OK", dest.name, dest.stat().st_size, flush=True)
        return True
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("FAIL", dest.name, type(exc).__name__, flush=True)
        return False


def ads(q: str, name: str) -> None:
    dest = CACHE / "ads" / f"finish_{name}.json"
    if not TOKEN:
        dest.write_text(json.dumps({"q": q, "error": "ADS_TOKEN missing"}), encoding="utf-8")
        print("ADS", name, "NO TOKEN", flush=True)
        return
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": 15}
    )
    req = urllib.request.Request(
        "https://api.adsabs.harvard.edu/v1/search/query?" + params,
        headers={"Authorization": "Bearer " + TOKEN, **UA},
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
    time.sleep(0.3)


def main() -> None:
    # SIMBAD retries
    for star in STARS:
        tic = star["tic"]
        ident = f"TIC {tic}"
        q = urllib.parse.quote(ident)
        fetch(
            f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident={q}&output.format=ASCII",
            CACHE / "simbad" / f"finish_cds_{tic}.txt",
        )
        fetch(
            f"https://simbad.u-strasbg.fr/simbad/sim-id?Ident={q}&output.format=ASCII",
            CACHE / "simbad" / f"finish_ustrasbg_{tic}.txt",
        )
        sql = (
            "SELECT main_id, ra, dec FROM basic JOIN ident ON oidref = oid "
            f"WHERE id = '{ident}'"
        )
        fetch(
            "https://simbad.cds.unistra.fr/simbad/sim-tap/sync?"
            + urllib.parse.urlencode(
                {"request": "doQuery", "lang": "adql", "format": "json", "query": sql}
            ),
            CACHE / "simbad" / f"finish_tap_{tic}.json",
        )
        time.sleep(0.2)

    # VSX retries
    for star in STARS:
        tic = star["tic"]
        fetch(
            "https://www.aavso.org/vsx/index.php?"
            + urllib.parse.urlencode({"view": "api.object", "ident": f"TIC {tic}", "format": "json"}),
            CACHE / "vsx" / f"finish_api_{tic}.json",
        )
        fetch(
            "https://www.aavso.org/vsx/index.php?"
            + urllib.parse.urlencode(
                {
                    "view": "results.get",
                    "coords": f"{star['ra']} {star['dec']}",
                    "format": "d",
                    "geom": "r",
                    "size": "30",
                    "unit": "3",
                }
            ),
            CACHE / "vsx" / f"finish_cone_{tic}.html",
        )
        time.sleep(0.3)

    # VizieR retries: CDS then CFA
    catalogues = [
        ("B/vsx/vsx", "vsx"),
        ("II/366/cat", "ztfdr8"),
        ("J/ApJS/249/18/table2", "ztfvar"),
        ("B/wds/wds", "wds"),
        ("B/sb9/main", "sb9"),
        ("B/gcvs/gcvs_cat", "gcvs"),
        ("I/358/varisum", "asas3"),
        ("II/366/summary", "ztfsum"),
    ]
    for host, tag in (("vizier.cds.unistra.fr", "cds3"), ("vizier.cfa.harvard.edu", "cfa3")):
        for star in STARS:
            tic = star["tic"]
            extra = f"-c={star['ra']}+{star['dec']}&-c.rs=20"
            for source, short in catalogues:
                url = f"https://{host}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
                fetch(url, CACHE / "vizier" / f"{tag}_{short}_{tic}.tsv", timeout=30)
                time.sleep(0.15)

    # GCVS retries
    for name in [
        "DM Sge",
        "HD 230988",
        "BD +18 4005",
        "TIC 421256472",
        "TIC 270848701",
        "TIC 322159738",
        "KIC 5039441",
        "NSVS 8133638",
        "ASAS J112807-3454.8",
        "NSVS 2729390",
    ]:
        fetch(
            "http://www.sai.msu.su/gcvs/cgi-bin/search.cgi?"
            + urllib.parse.urlencode({"cat": "GCVS", "star": name}),
            CACHE / "pages" / f"gcvs_finish_{slug(name)}.html",
            timeout=25,
        )
        time.sleep(0.3)

    # Remaining name searches
    for tic, names in EXTRA_NAMES.items():
        for name in names:
            ads(f'collection:astronomy AND full:"{name}"', f"{tic}_{slug(name)}")
            fetch(
                "https://export.arxiv.org/api/query?"
                + urllib.parse.urlencode(
                    {"search_query": f'all:"{name}"', "start": 0, "max_results": 8}
                ),
                CACHE / "arxiv" / f"finish_{tic}_{slug(name)}.xml",
                timeout=35,
            )
            time.sleep(1.2)
            fetch(
                "https://zenodo.org/api/records?"
                + urllib.parse.urlencode({"q": f'"{name}"', "size": 8}),
                CACHE / "zenodo" / f"finish_{tic}_{slug(name)}.json",
                timeout=30,
            )
            time.sleep(0.2)

    ads(
        'collection:astronomy AND (title:"DM Sge" OR abs:"DM Sge" OR keyword:"DM Sge")',
        "dm_sge_titleabs",
    )
    ads(
        'collection:astronomy AND (title:"Özdarcan" OR abs:"KIC 5039441" OR full:"KIC 5039441")',
        "ozdarcan_kic",
    )
    fetch(
        "https://export.arxiv.org/api/query?"
        + urllib.parse.urlencode(
            {"search_query": 'all:"KIC 5039441"', "start": 0, "max_results": 8}
        ),
        CACHE / "arxiv" / "finish_kic5039441.xml",
    )
    fetch(
        "https://export.arxiv.org/api/query?"
        + urllib.parse.urlencode(
            {
                "search_query": 'ti:"APOGEE and Kepler view of late-type eclipsing binaries"',
                "start": 0,
                "max_results": 5,
            }
        ),
        CACHE / "arxiv" / "finish_ozdarcan.xml",
    )
    print("DONE finish", flush=True)


if __name__ == "__main__":
    main()
