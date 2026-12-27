"""Last-wave searches for 19-grok-a4. Short stdout. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "second_disc_laps"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TICS = ["458740670", "271186951", "414475823", "466187603", "29046597"]
GAIA = [
    "5351127310598407680",
    "5329659041142860032",
    "5880732619728164736",
    "5240486208614271488",
    "5328736825763543680",
]
NEEDLES = TICS + GAIA + [
    "V0339 Cas",
    "284435532",
    "427087807010098048",
    "ASASSN-V J084925",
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


def fetch(url: str, dest: Path, timeout: int = 50) -> None:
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
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=70) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / "gaia" / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, "ok", len(body), flush=True)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(
        type(last).__name__ + ": " + str(last), encoding="utf-8"
    )
    print("TAP", name, "FAIL", type(last).__name__, flush=True)


def grep(path: Path) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = [n for n in NEEDLES if n in text]
    print("GREP", path.name, ",".join(hits) if hits else "none", path.stat().st_size, flush=True)


def main() -> None:
    print("start a4 last", flush=True)
    ids = ",".join(GAIA[:3])
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
        f"WHERE source_id IN ({ids})",
        "quad_dr3_nss_a",
    )
    tap(
        "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit "
        f"WHERE source_id IN ({ids})",
        "quad_dr4_nss_a",
    )
    ids = ",".join(GAIA[3:])
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
        f"WHERE source_id IN ({ids})",
        "quad_dr3_nss_b",
    )
    tap(
        "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit "
        f"WHERE source_id IN ({ids})",
        "quad_dr4_nss_b",
    )

    for source, name in [
        ("J/MNRAS/527/3995/targets", "kostov2024_targets_full"),
        ("J/MNRAS/527/3995/bincomp", "kostov2024_bincomp"),
        ("J/MNRAS/527/3995/table1", "kostov2024_table1"),
        ("J/AJ/171/29/table1", "kostov2026_t1"),
        ("J/AJ/171/29/table2", "kostov2026_t2_full"),
        ("J/MNRAS/520/2386/extrap", "rowan2023_extrap"),
        ("J/other/IBVS/4906", "kinnunen2000"),
        ("V/164/stellar", "lamost_dr5_stellar"),
        ("V/162/dr8lrs", "lamost_dr8_guess"),
        ("J/ApJS/254/10/table2", "latkovic2021"),
    ]:
        fetch(
            f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source={source}&-out.max=unlimited",
            CACHE / "vizier" / f"{name}.tsv",
            timeout=90,
        )
        p = CACHE / "vizier" / f"{name}.tsv"
        if p.exists() and p.stat().st_size > 200:
            grep(p)

    pages = [
        ("https://arxiv.org/html/2309.14200", "kostov2024_re.html"),
        ("https://ar5iv.labs.arxiv.org/html/2309.14200", "kostov2024_ar5iv.html"),
        ("https://arxiv.org/html/2506.10703", "kostov2026_guess.html"),
        ("https://www.aanda.org/articles/aa/pdf/2022/09/aa44008-22.pdf", "zasche2022.pdf"),
        ("https://arxiv.org/html/2206.xxxxx", "skip.html"),
        ("http://simbad.cds.unistra.fr/simbad/sim-coo?Coord=9.490718%20%2B60.373201&Radius=10&Radius.unit=arcsec&submit=submit%20query", "simbad_disc.html"),
        ("https://simbad.harvard.edu/simbad/sim-coo?Coord=9.490718+%2B60.373201&Radius=10&Radius.unit=arcsec&submit=submit+query", "simbad_disc_harvard.html"),
        ("http://www.konkoly.hu/cgi-bin/IBVS?4906", "ibvs4906.html"),
        ("https://articles.adsabs.harvard.edu/pdf/2000IBVS.4906....1K", "kinnunen2000.pdf"),
    ]
    for url, name in pages:
        if name == "skip.html":
            continue
        dest = CACHE / "pages" / name
        fetch(url, dest, timeout=60)
        if dest.exists() and dest.stat().st_size > 200 and dest.suffix in {".html", ".pdf"}:
            grep(dest)

    ads('author:"Zasche" AND year:2022-2026 AND (abs:quadruple OR abs:"doubly eclipsing" OR abs:TESS)', "zasche_author", rows=20)
    ads('author:"Vaessen" AND year:2022-2026', "vaessen_author", rows=15)
    ads('author:"Adam" AND year:2022-2026 AND (abs:quadruple OR abs:"2+2") AND abs:TESS', "adam_author", rows=15)
    ads('full:"V339 Cas" OR abs:"V339 Cas"', "v339cas")
    ads('full:"00375777+6022235" OR full:"J003757.77+602223.5" OR full:"ZTFJ003757.77+602223.5"', "ztf_disc_name")
    for tic, names in [
        ("458740670", ['"2MASS J10431395-5753421"', '"TYC 8622-276-1"', '"5351127310598407680"']),
        ("271186951", ['"2MASS J08492539-4652049"', '"5329659041142860032"', '"ASASSN-V J084925"']),
        ("414475823", ['"2MASS J14565068-5741091"', '"5880732619728164736"']),
        ("466187603", ['"2MASS J11010515-6351145"', '"5240486208614271488"']),
        ("29046597", ['"2MASS J08503096-4735139"', '"5328736825763543680"']),
    ]:
        ads(" OR ".join(f"full:{n} OR abs:{n}" for n in names), f"names_{tic}")
    print("done a4 last", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
