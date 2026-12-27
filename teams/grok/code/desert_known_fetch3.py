"""Third-wave downloads: retries, papers, VizieR catalogues, Canli Zenodo, Gaia docs."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(r".")
CACHE = ROOT / "teams" / "grok" / "cache" / "desert_known"
for sub in ("zenodo", "gaia", "vizier", "simbad", "asassn", "ads", "arxiv", "pages", "papers"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

UA = "tess-drift-grok/70 (research lookup)"
TOKEN = os.environ.get("ADS_TOKEN", "").strip()
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"

STARS = [
    ("207496306", "1431129011933593088", 246.93402971978799, 56.766449254391397),
    ("141621375", "4650148760537753728", 89.216028762999002, -74.002792758532195),
    ("331549024", "2223170012666814720", 329.92064277248198, 68.595784438759196),
    ("144767136", "6152991421224406784", 192.087299795951, -38.037424293257899),
    ("137752520", "844975377436992896", 175.144071616177, 56.998786902044301),
    ("365680941", "2169977701707489024", 312.14985460869002, 51.358583032858199),
    ("462488564", "5258459615928600704", 151.3249656154, -58.157754568953003),
    ("264218477", "2248715619148751360", 294.80555400171198, 66.092031476910194),
    ("307047854", "5911275369098430976", 266.830617744552, -62.379713278678302),
    ("267897033", "5493098592736312448", 115.407969684477, -51.033900651920398),
]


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


def ads(q: str, dest: Path, rows: int = 25) -> dict:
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


def retry_tap(query: str, dest: Path, n: int = 5) -> dict:
    rec = {"ok": False}
    for _ in range(n):
        rec = tap(query, dest)
        if rec.get("ok"):
            return rec
        time.sleep(4)
    return rec


def main() -> None:
    log = []

    # Retry failed Gaia queries.
    ids = [s[1] for s in STARS]
    for i in range(0, len(ids), 3):
        batch = ",".join(ids[i : i + 3])
        n = i // 3
        log.append(
            retry_tap(
                "SELECT source_id, nss_solution_type, period, period_error "
                f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({batch})",
                CACHE / "gaia" / f"dr3_nss_{n}.json",
            )
        )
        time.sleep(0.7)
        log.append(
            retry_tap(
                "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
                f"WHERE source_id IN ({batch})",
                CACHE / "gaia" / f"dr4_source_{n}.json",
            )
        )
        time.sleep(0.7)
        log.append(
            retry_tap(
                "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
                f"WHERE source_id IN ({batch})",
                CACHE / "gaia" / f"dr4_eb_{n}.json",
            )
        )
        time.sleep(0.7)

    # Retry failed SIMBAD TIC lookups.
    for tic, gaia, ra, dec in STARS:
        dest = CACHE / "simbad" / f"tic_{tic}.txt"
        text = dest.read_text(encoding="utf-8", errors="replace") if dest.exists() else ""
        if (not dest.exists()) or text.startswith("{") or "Identifier not found" in text or dest.stat().st_size < 80:
            url = "https://simbad.cds.unistra.fr/simbad/sim-id?" + urllib.parse.urlencode(
                {"Ident": f"TIC {tic}", "output.format": "ASCII"}
            )
            log.append(fetch(url, dest))
            time.sleep(0.5)
        destg = CACHE / "simbad" / f"gaia_{tic}.txt"
        textg = destg.read_text(encoding="utf-8", errors="replace") if destg.exists() else ""
        if (not destg.exists()) or textg.startswith("{") or destg.stat().st_size < 80:
            url = "https://simbad.cds.unistra.fr/simbad/sim-id?" + urllib.parse.urlencode(
                {"Ident": f"Gaia DR3 {gaia}", "output.format": "ASCII"}
            )
            log.append(fetch(url, destg))
            time.sleep(0.5)

    # ASAS-SN retry: HTML cone and CSV.
    for tic, gaia, ra, dec in STARS:
        url = "https://asas-sn.osu.edu/variables?" + urllib.parse.urlencode(
            {"ra": ra, "dec": dec, "radius": 0.05, "selected_survey": "all"}
        )
        log.append(fetch(url, CACHE / "asassn" / f"cone_{tic}.html"))
        time.sleep(0.4)
        url = "https://asas-sn.osu.edu/variables.csv?" + urllib.parse.urlencode(
            {"ra": ra, "dec": dec, "radius": 0.05}
        )
        log.append(fetch(url, CACHE / "asassn" / f"cone_{tic}_retry.csv"))
        time.sleep(0.4)

    # Name ADS searches.
    for name, q in {
        "hd62482.json": 'full:"HD 62482" OR full:"HD62482"',
        "tyc7771.json": 'full:"TYC 7771-349-1" OR full:"TYC 7771-00349-1"',
        "asassn_307.json": 'full:"ASASSN-V J174719.38-622246.3"',
        "wise_264.json": 'full:"WISE J193913.3+660531"',
        "wise_267.json": 'full:"WISE J074137.9-510202"',
        "gds_462.json": 'full:"GDS_J1005181-580928"',
        "holl_author_2026.json": 'author:"Holl, B" AND year:2026',
        "holl_gaia_eb.json": 'author:"Holl" AND abs:"eclipsing" AND year:2023-2026',
        "wuma_third_period.json": 'abs:("W UMa" OR "W Uma") AND abs:(tertiary OR triple) AND abs:(period) AND year:2015-2026',
        "contact_companion_period.json": 'abs:"contact binaries" AND abs:(companion OR tertiary) AND abs:period AND year:2020-2026',
        "islam_ads.json": 'author:"Islam" AND abs:"Gaia DR4" AND year:2026',
        "openorbit.json": 'abs:OpenOrbit OR full:OpenOrbit AND year:2026',
    }.items():
        log.append(ads(q, CACHE / "ads" / name, rows=30))
        time.sleep(0.35)

    # Papers and arXiv HTML/PDF.
    papers = {
        "tang_v551.html": "https://arxiv.org/html/2507.15830",
        "tang_v551_abs.html": "https://arxiv.org/abs/2507.15830",
        "zasche_2018.html": "https://arxiv.org/html/1808.03573",
        "zasche_2018_abs.html": "https://arxiv.org/abs/1808.03573",
        "ibvs_6033.html": "https://ibvs.konkoly.hu/pub/ibvs/6001/6033.pdf",
        "newa_v551.html": "https://arxiv.org/abs/2506.00000",
        "mitnyan.html": "https://arxiv.org/html/2402.01486",
        "borkovits_2604.html": "https://arxiv.org/html/2604.04004",
        "czavalinga.html": "https://arxiv.org/html/2212.02903",
        "borkovits_2502.html": "https://arxiv.org/html/2502.09480",
        "islam.html": "https://arxiv.org/html/2612.32025",
        "gaia_proc.html": "https://arxiv.org/html/2612.04623",
        "damerdji.html": "https://arxiv.org/html/2612.07386",
        "holl_search.xml": "http://export.arxiv.org/api/query?search_query=au:Holl+AND+all:Gaia+AND+all:eclipsing&start=0&max_results=20",
        "holl_2026.xml": "http://export.arxiv.org/api/query?search_query=au:Holl+AND+all:DR4&start=0&max_results=20",
        "openorbit.xml": "http://export.arxiv.org/api/query?search_query=all:OpenOrbit+AND+all:Gaia&start=0&max_results=10",
        "tang_search.xml": "http://export.arxiv.org/api/query?search_query=all:%22V551+Dra%22&start=0&max_results=10",
        "hd62482_search.xml": "http://export.arxiv.org/api/query?search_query=all:%22HD+62482%22&start=0&max_results=10",
    }
    for name, url in papers.items():
        log.append(fetch(url, CACHE / "papers" / name))
        time.sleep(0.35)

    # VizieR catalogues named in the job.
    viz = "https://vizier.cfa.harvard.edu/viz-bin/asu-txt"
    cats = [
        ("czavalinga", "J/A+A/670/A75"),
        ("mowlavi_eb", "J/A+A/674/A16"),
        ("borkovits2016", "J/MNRAS/455/4136"),
        ("zasche2022", "J/A+A/664/A96"),
        ("mitnyan_try", "J/A+A/685/A43"),
        ("chen_ztf", "J/ApJS/249/18"),
    ]
    for tic, gaia, ra, dec in STARS:
        for tag, source in cats:
            url = viz + "?" + urllib.parse.urlencode(
                {"-source": source, "-c": f"{ra} {dec}", "-c.rs": "2", "-out.max": "20"}
            )
            log.append(fetch(url, CACHE / "vizier" / f"{tag}_{tic}.txt"))
            time.sleep(0.25)

    # Canli Zenodo search.
    log.append(
        fetch(
            "https://zenodo.org/api/records?q=Canli&size=25",
            CACHE / "zenodo" / "canli_search.json",
        )
    )
    time.sleep(0.3)
    log.append(
        fetch(
            "https://zenodo.org/api/records?q=quantavane&size=25",
            CACHE / "zenodo" / "quantavane_search.json",
        )
    )
    time.sleep(0.3)

    docs = {
        "gdr4_known_issues.html": "https://www.cosmos.esa.int/web/gaia/dr4-known-issues",
        "gdr4_docs.html": "https://gea.esac.esa.int/archive/documentation/GDR4/index.html",
        "gdr4_eb.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_eb/ssec_cu7var_eb_intro.html",
        "gdr4_eb_sec.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_eb/",
        "gdr4_nss.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/",
        "gdr4_var.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/",
        "gea_home.html": "https://gea.esac.esa.int/archive/",
        "dr4_news.html": "https://www.cosmos.esa.int/web/gaia/data-release-4",
        "gdr4_known_issues2.html": "https://www.cosmos.esa.int/web/gaia/dr4-known-issues#",
        "gdr3_known_issues.html": "https://www.cosmos.esa.int/web/gaia/dr3-known-issues",
    }
    for name, url in docs.items():
        dest = CACHE / "pages" / name
        if dest.exists() and dest.stat().st_size > 200 and not dest.read_text(encoding="utf-8", errors="replace").startswith("{"):
            log.append({"ok": True, "url": url, "bytes": dest.stat().st_size, "skipped": True})
            continue
        log.append(fetch(url, dest))
        time.sleep(0.3)

    (CACHE / "fetch3_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for r in log if r.get("ok"))
    print(f"fetch3 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
