"""Final retries and remaining papers for job 70."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\desert_known")
UA = "tess-drift-grok/70 (research lookup)"
TOKEN = os.environ.get("ADS_TOKEN", "").strip()
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def fetch(url: str, dest: Path, headers: dict | None = None, timeout: int = 180) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req_headers = {"User-Agent": UA}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
            dest.write_bytes(data)
            return {"ok": True, "status": getattr(resp, "status", 200), "bytes": len(data), "url": url}
    except Exception as exc:
        dest.write_text(json.dumps({"url": url, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc), "url": url}


def ads(q: str, dest: Path, rows: int = 20) -> dict:
    if not TOKEN:
        dest.write_text(json.dumps({"q": q, "error": "ADS_TOKEN missing"}), encoding="utf-8")
        return {"ok": False, "error": "ADS_TOKEN missing"}
    url = "https://api.adsabs.harvard.edu/v1/search/query?" + urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,author,year,identifier,doi", "rows": rows}
    )
    return fetch(url, dest, headers={"Authorization": f"Bearer {TOKEN}"})


def tap(query: str, dest: Path) -> dict:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query}
    ).encode()
    req = urllib.request.Request(
        TAP, data=data, headers={"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded"}
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            dest.write_bytes(resp.read())
            return {"ok": True, "url": "TAP", "bytes": dest.stat().st_size}
    except Exception as exc:
        dest.write_text(json.dumps({"query": query, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc), "url": "TAP"}


def retry_tap(query: str, dest: Path, n: int = 6) -> dict:
    rec = {"ok": False}
    for _ in range(n):
        rec = tap(query, dest)
        if rec.get("ok"):
            return rec
        time.sleep(5)
    return rec


def main() -> None:
    log = []
    log.append(
        retry_tap(
            "SELECT source_id, nss_solution_type, period, period_error FROM gaiadr3.nss_two_body_orbit "
            "WHERE source_id IN (5493098592736312448)",
            CACHE / "gaia" / "dr3_nss_3.json",
        )
    )
    time.sleep(1)
    log.append(
        retry_tap(
            "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
            "WHERE source_id IN (5493098592736312448)",
            CACHE / "gaia" / "dr4_eb_3.json",
        )
    )

    for ident, dest in [
        ("TIC 144767136", CACHE / "simbad" / "tic_144767136.txt"),
        ("TIC 365680941", CACHE / "simbad" / "tic_365680941.txt"),
        ("Gaia DR3 2169977701707489024", CACHE / "simbad" / "gaia_365680941.txt"),
        ("TIC 462488564", CACHE / "simbad" / "tic_462488564.txt"),
        ("TIC 307047854", CACHE / "simbad" / "tic_307047854.txt"),
        ("UCAC4 707-078893", CACHE / "simbad" / "ucac4_365680941.txt"),
        ("2MASS J20483599+5121311", CACHE / "simbad" / "2mass_365680941.txt"),
    ]:
        url = "https://simbad.cfa.harvard.edu/simbad/sim-id?" + urllib.parse.urlencode(
            {"Ident": ident, "output.format": "ASCII"}
        )
        log.append(fetch(url, dest))
        time.sleep(0.6)

    time.sleep(8)
    url = "https://asas-sn.osu.edu/variables?" + urllib.parse.urlencode(
        {"ra": 266.830617744552, "dec": -62.3797132786783, "radius": 0.05, "selected_survey": "all"}
    )
    log.append(fetch(url, CACHE / "asassn" / "cone_307047854.html"))

    papers = {
        "green_2211.html": "https://arxiv.org/html/2211.06194",
        "zari_1810.html": "https://arxiv.org/html/1810.09819",
        "borkovits_2201.html": "https://arxiv.org/html/2201.01243",
        "elbadry_2608.html": "https://arxiv.org/html/2608.06453",
        "openorbit.html": "https://arxiv.org/html/2612.30798",
        "zasche_2022.html": "https://arxiv.org/html/2208.04042",
        "unpaywall_tang.json": "https://api.unpaywall.org/v2/10.1016/j.newast.2025.102357?email=tess-drift-grok@example.com",
        "tang_ads.html": "https://ui.adsabs.harvard.edu/abs/2025NewA..11702357T/abstract",
        "tang_doi.html": "https://doi.org/10.1016/j.newast.2025.102357",
        "ibvs6033.pdf": "https://ibvs.konkoly.hu/pub/ibvs/6001/6033.pdf",
        "v551_arxiv.xml": "http://export.arxiv.org/api/query?search_query=all:%22V551+Dra%22+OR+all:%22V551+Draconis%22&start=0&max_results=10",
        "desert_2026.xml": "http://export.arxiv.org/api/query?search_query=all:%22W+UMa%22+AND+all:desert+AND+all:2026&start=0&max_results=20",
        "contact_desert.xml": "http://export.arxiv.org/api/query?search_query=all:%22period+desert%22+AND+all:contact&start=0&max_results=10",
        "holl_eb_arxiv.xml": "http://export.arxiv.org/api/query?search_query=ti:%22second+Gaia+catalogue+of+eclipsing%22&start=0&max_results=5",
        "siopis_arxiv.xml": "http://export.arxiv.org/api/query?search_query=ti:%22astrophysical+modelling%22+AND+au:Siopis&start=0&max_results=5",
    }
    for name, url in papers.items():
        dest_dir = CACHE / ("arxiv" if name.endswith(".xml") else "papers")
        log.append(fetch(url, dest_dir / name))
        time.sleep(0.4)

    viz = "https://vizier.cfa.harvard.edu/viz-bin/asu-txt"
    coords = [
        ("207496306", 246.93402971978799, 56.766449254391397),
        ("141621375", 89.216028762999002, -74.002792758532195),
        ("331549024", 329.92064277248198, 68.595784438759196),
        ("144767136", 192.087299795951, -38.037424293257899),
        ("137752520", 175.144071616177, 56.998786902044301),
        ("365680941", 312.14985460869002, 51.358583032858199),
        ("462488564", 151.3249656154, -58.157754568953003),
        ("264218477", 294.80555400171198, 66.092031476910194),
        ("307047854", 266.830617744552, -62.379713278678302),
        ("267897033", 115.407969684477, -51.033900651920398),
    ]
    for tic, ra, dec in coords:
        for tag, source in [
            ("mowlavi_dr3", "I/358/ebv3"),
            ("mitnyan_aa", "J/A+A/685/A43/table1"),
        ]:
            url = viz + "?" + urllib.parse.urlencode(
                {"-source": source, "-c": f"{ra} {dec}", "-c.rs": "2", "-out.max": "20"}
            )
            log.append(fetch(url, CACHE / "vizier" / f"{tag}_{tic}.txt"))
            time.sleep(0.25)

    ads_q = {
        "bib_green_nss.json": "bibcode:2023A&A...674A..34G",
        "bib_mowlavi.json": "bibcode:2023A&A...674A..16M",
        "bib_2019mnras.json": "bibcode:2019MNRAS.490.3158C",
        "bib_2014aspc.json": "bibcode:2014ASPC..485..223B",
        "nsvs_2827877.json": 'full:"NSVS 2827877"',
        "gsc_03881.json": 'full:"GSC 03881-00579" OR full:"GSC 03881-0579"',
        "ucac4_141.json": 'full:"UCAC4 080-006938"',
        "tyc_4462.json": 'full:"TYC 4462-2836-1"',
        "ztf_264.json": 'full:"ZTF J193913.32+660531.2"',
        "ztf_137.json": 'full:"ZTF J114034.58+565955.7"',
        "ucac4_365.json": 'full:"UCAC4 707-078893"',
        "holl_eb_title.json": 'title:"second Gaia catalogue of eclipsing"',
        "wuma_desert_2026.json": 'abs:"W UMa" AND abs:desert AND year:2026',
        "contact_40_150.json": 'abs:contact AND abs:tertiary AND abs:"40" AND abs:"150" AND year:2026',
        "vari_eb_nss.json": 'full:"vari_eclipsing_binary" AND full:"nss_two_body_orbit" AND year:2026',
    }
    for name, q in ads_q.items():
        log.append(ads(q, CACHE / "ads" / name))
        time.sleep(0.35)

    # Badul final-set files if listed on the opened records.
    for recid in ("24946743", "25307447"):
        log.append(fetch(f"https://zenodo.org/api/records/{recid}", CACHE / "zenodo" / f"badul_{recid}_retry.json"))
        time.sleep(0.3)

    (CACHE / "fetch6_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for r in log if r.get("ok"))
    print(f"fetch6 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
