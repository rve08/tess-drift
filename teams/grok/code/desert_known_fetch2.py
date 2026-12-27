"""Second-wave downloads: Islam Zenodo catalogue, author files, Gaia, catalogues."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(r".")
CACHE = ROOT / "teams" / "grok" / "cache" / "desert_known"
for sub in ("zenodo", "gaia", "vizier", "simbad", "asassn", "ads", "arxiv", "pages"):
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


def download_zenodo_files(recid: str, tag: str, log: list) -> None:
    meta_path = CACHE / "zenodo" / f"{tag}_{recid}.json"
    if not meta_path.exists() or meta_path.stat().st_size < 50:
        log.append(fetch(f"https://zenodo.org/api/records/{recid}", meta_path))
        time.sleep(0.3)
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception as exc:
        log.append({"ok": False, "error": str(exc), "url": f"parse {tag}"})
        return
    outdir = CACHE / "zenodo" / tag
    outdir.mkdir(parents=True, exist_ok=True)
    for f in meta.get("files") or []:
        key = f.get("key")
        url = ((f.get("links") or {}).get("self")) or f"https://zenodo.org/api/records/{recid}/files/{urllib.parse.quote(key)}/content"
        dest = outdir / key
        if dest.exists() and dest.stat().st_size > 20:
            log.append({"ok": True, "url": url, "bytes": dest.stat().st_size, "skipped": True})
            continue
        log.append(fetch(url, dest, timeout=240))
        time.sleep(0.3)


def main() -> None:
    log = []

    log.append(fetch("https://zenodo.org/api/records/25408167", CACHE / "zenodo" / "islam_25408167.json"))
    time.sleep(0.3)
    log.append(fetch("https://zenodo.org/records/25408167", CACHE / "zenodo" / "islam_25408167.html"))
    time.sleep(0.3)
    download_zenodo_files("25408167", "islam", log)
    download_zenodo_files("24817706", "taubenheim", log)
    download_zenodo_files("24946743", "badul", log)

    log.append(fetch("https://zenodo.org/api/records/25307447", CACHE / "zenodo" / "badul_25307447.json"))
    time.sleep(0.3)
    download_zenodo_files("25307447", "badul_v2", log)

    ids = [s[1] for s in STARS]
    for i in range(0, len(ids), 3):
        batch = ",".join(ids[i : i + 3])
        n = i // 3
        for attempt in range(4):
            rec = tap(
                "SELECT source_id, solution_type, period, period_error "
                f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({batch})",
                CACHE / "gaia" / f"dr4_nss_{n}.json",
            )
            log.append(rec)
            if rec.get("ok"):
                break
            time.sleep(3)
        time.sleep(0.6)
        for attempt in range(4):
            rec = tap(
                "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
                f"WHERE source_id IN ({batch})",
                CACHE / "gaia" / f"dr4_eb_{n}.json",
            )
            log.append(rec)
            if rec.get("ok"):
                break
            time.sleep(3)
        time.sleep(0.6)
        rec = tap(
            "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
            f"WHERE source_id IN ({batch})",
            CACHE / "gaia" / f"dr4_source_{n}.json",
        )
        log.append(rec)
        time.sleep(0.6)
        rec = tap(
            "SELECT source_id, nss_solution_type, period, period_error "
            f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({batch})",
            CACHE / "gaia" / f"dr3_nss_{n}.json",
        )
        log.append(rec)
        time.sleep(0.6)

    viz = "https://vizier.cfa.harvard.edu/viz-bin/asu-txt"
    for tic, gaia, ra, dec in STARS:
        url = viz + "?" + urllib.parse.urlencode(
            {"-source": "B/vsx/vsx", "-c": f"{ra} {dec}", "-c.rs": "2"}
        )
        log.append(fetch(url, CACHE / "vizier" / f"vsx_{tic}.txt"))
        time.sleep(0.3)
        url = (
            "https://asas-sn.osu.edu/variables.csv?"
            + urllib.parse.urlencode({"ra": ra, "dec": dec, "radius": 0.05})
        )
        log.append(fetch(url, CACHE / "asassn" / f"cone_{tic}.csv"))
        time.sleep(0.4)
        url = "https://simbad.cfa.harvard.edu/simbad/sim-id?" + urllib.parse.urlencode(
            {"Ident": f"TIC {tic}", "output.format": "ASCII"}
        )
        log.append(fetch(url, CACHE / "simbad" / f"tic_{tic}.txt"))
        time.sleep(0.3)
        url = "https://simbad.cfa.harvard.edu/simbad/sim-id?" + urllib.parse.urlencode(
            {"Ident": f"Gaia DR3 {gaia}", "output.format": "ASCII"}
        )
        log.append(fetch(url, CACHE / "simbad" / f"gaia_{tic}.txt"))
        time.sleep(0.3)
        log.append(ads(f'full:"{gaia}" OR full:"Gaia DR3 {gaia}" OR full:"Gaia DR4 {gaia}"', CACHE / "ads" / f"gaia_{tic}.json"))
        time.sleep(0.3)
        q = urllib.parse.urlencode({"search_query": f"all:{gaia}", "start": 0, "max_results": 15})
        log.append(fetch(f"http://export.arxiv.org/api/query?{q}", CACHE / "arxiv" / f"gaia_{tic}.xml"))
        time.sleep(0.35)

    # Named-author ADS searches.
    for name, q in {
        "borkovits.json": 'author:"Borkovits" AND year:2015-2026',
        "mitnyan.json": 'author:"Mitnyan" AND year:2018-2026',
        "zasche.json": 'author:"Zasche" AND year:2015-2026 AND abs:eclips',
        "canli.json": 'author:"Canli"',
        "taubenheim.json": 'author:"Taubenheim"',
        "badul.json": 'author:"Badul"',
        "holl2026.json": 'author:"Holl" AND year:2026 AND Gaia',
        "wuma_desert.json": 'abs:("W UMa" OR "W Uma" OR contact) AND abs:(tertiary OR triple OR companion) AND year:2020-2026',
        "dr4_eb_issues.json": 'abs:"Gaia DR4" AND abs:(eclipsing OR "eclipsing binary") AND year:2026',
    }.items():
        log.append(ads(q, CACHE / "ads" / name, rows=40))
        time.sleep(0.35)

    docs = {
        "gdr4_known_issues.html": "https://www.cosmos.esa.int/web/gaia/dr4-known-issues",
        "gdr4_docs.html": "https://gea.esac.esa.int/archive/documentation/GDR4/index.html",
        "gdr4_eb.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_eb/ssec_cu7var_eb_intro.html",
        "gdr4_eb_issues.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_eb/",
        "gdr4_nss.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/",
        "gea_home.html": "https://gea.esac.esa.int/archive/",
        "dr4_news.html": "https://www.cosmos.esa.int/web/gaia/data-release-4",
    }
    for name, url in docs.items():
        log.append(fetch(url, CACHE / "pages" / name))
        time.sleep(0.3)

    (CACHE / "fetch2_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for r in log if r.get("ok"))
    print(f"fetch2 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
