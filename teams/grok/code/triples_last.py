"""Last catalogue lookups for 9-novelty-triples. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "triples"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
IDS = (
    "1931502219567603456,458889050537771648,3095637127870898688,"
    "2083748708463645952,2061233871414590208"
)


def fetch(url: str, dest: Path, timeout: int = 70) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


def ads(q: str, name: str) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author", "rows": 12, "start": 0}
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
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"))
    time.sleep(0.35)


def tap(sql: str, name: str) -> None:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / "gaia" / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, "ok", len(body))
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            print("TAP", name, "retry", attempt, last[:120])
            time.sleep(3 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(last or "fail", encoding="utf-8")


def main() -> None:
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id IN ({IDS})",
        "dr4_acc_all",
    )
    tap(
        "SELECT source_id, frequency, model_type FROM gaiadr3.vari_eclipsing_binary "
        f"WHERE source_id IN ({IDS})",
        "dr3_eb_all",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        f"WHERE source_id IN ({IDS})",
        "dr4_eb_all",
    )
    tap(
        "SELECT source_id, solution_type, period, period_error, eccentricity "
        "FROM gaiadr4.nss_two_body_orbit WHERE source_id=1931502219567603456",
        "dr4_nss_155",
    )

    pages = {
        "asassn_tables.html": "https://vizier.idia.ac.za/viz-bin/VizieR-3?-source=II/366",
        "asassn_155b.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/vstars&-c=346.04016+42.18781&-c.rs=30&-out.max=5",
        "asassn_445.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/vstars&-c=36.22455+58.15429&-c.rs=30&-out.max=5",
        "asassn_278.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/vstars&-c=307.50365+48.60708&-c.rs=30&-out.max=5",
        "asassn_bv.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/vstars&-c=119.68821+5.62326&-c.rs=30&-out.max=5",
        "asassn_v498.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/vstars&-c=305.79510+39.16230&-c.rs=30&-out.max=5",
        "hip_38987.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/239/hip_main&HIP=38987&-out=HIP,HD,Vmag,Plx,B-V&-out.max=3",
        "hd_bvcmi.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=III/135A/catalog&HIP=38987&-out=HD,HIP,DM,SpType&-out.max=3",
        "wds_bvcmi.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/wds/wds&-c=119.68821+5.62326&-c.rs=20&-out.max=5",
        "nss_dr3_vizier.tsv": "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/357/tbooc&Source=1931502219567603456&-out.max=3",
        "ibvs4659.html": "https://www.konkoly.hu/cgi-bin/IBVS?4659",
        "arxiv_kostov101.xml": "http://export.arxiv.org/api/query?search_query=ti:%22eclipsing+quadruple%22+AND+au:Kostov&start=0&max_results=8",
        "arxiv_rappaport9.xml": "http://export.arxiv.org/api/query?search_query=ti:%22nine+compact+triply+eclipsing%22&start=0&max_results=3",
        "arxiv_cza4.xml": "http://export.arxiv.org/api/query?search_query=ti:%22Four+new+compact+triply+eclipsing%22&start=0&max_results=3",
    }
    for name, url in pages.items():
        fetch(url, CACHE / "pages" / name)
        time.sleep(0.45)

    ads('object:"V0761 Per"', "obj_v761")
    ads('object:"V498 Cyg"', "obj_v498")
    ads('object:"NSVS 6143186"', "obj_nsvs155")
    ads('object:"BV CMi"', "obj_bvcmi2")
    ads('identifier:"HIP 38987"', "id_hip38987")
    ads('title:"Close binary systems in multiple stars"', "title_zakirov2009")
    ads("arXiv:2309.14200", "arxiv_k101")
    ads("arXiv:2510.27470", "arxiv_k52")
    ads('full:"V0761 Per"', "full_v761")
    ads('full:"NSVS 6143186"', "full_nsvs155")
    ads('author:Kostov year:2024-2026 quadruple', "kostov_quad")
    ads('author:Czavalinga year:2023-2026', "cza_ads")


if __name__ == "__main__":
    main()
