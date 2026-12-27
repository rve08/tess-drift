"""Last retries: Tang paper, Gaia EB, SIMBAD, Zasche arXiv, Mowlavi VizieR."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\desert_known")
UA = "tess-drift-grok/70 (research lookup)"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def fetch(url: str, dest: Path, timeout: int = 180) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
            dest.write_bytes(data)
            return {"ok": True, "status": getattr(resp, "status", 200), "bytes": len(data), "url": url}
    except Exception as exc:
        dest.write_text(json.dumps({"url": url, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc), "url": url}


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


def main() -> None:
    log = []
    rec = {"ok": False}
    for _ in range(8):
        rec = tap(
            "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
            "WHERE source_id IN (5493098592736312448)",
            CACHE / "gaia" / "dr4_eb_3.json",
        )
        if rec.get("ok"):
            break
        time.sleep(6)
    log.append(rec)

    for ident, dest in [
        ("TIC 144767136", CACHE / "simbad" / "tic_144767136.txt"),
        ("TIC 365680941", CACHE / "simbad" / "tic_365680941.txt"),
        ("Gaia DR3 2169977701707489024", CACHE / "simbad" / "gaia_365680941.txt"),
        ("TIC 462488564", CACHE / "simbad" / "tic_462488564.txt"),
        ("TIC 307047854", CACHE / "simbad" / "tic_307047854.txt"),
        ("2MASS J20483599+5121311", CACHE / "simbad" / "2mass_365680941.txt"),
    ]:
        url = "https://simbad.cds.unistra.fr/simbad/sim-id?" + urllib.parse.urlencode(
            {"Ident": ident, "output.format": "ASCII"}
        )
        log.append(fetch(url, dest))
        time.sleep(0.7)

    papers = {
        "tang_sd.html": "https://www.sciencedirect.com/science/article/pii/S1384107625000065",
        "tang_pdf.pdf": "https://www.sciencedirect.com/science/article/pii/S1384107625000065/pdfft",
        "tang_ads_pdf.pdf": "https://ui.adsabs.harvard.edu/link_gateway/2025NewA..11702357T/EPRINT_PDF",
        "tang_abs_ads.html": "https://ui.adsabs.harvard.edu/abs/2025NewA..11702357T/abstract",
        "zasche_2022_search.xml": "http://export.arxiv.org/api/query?search_query=ti:%22Multiply+eclipsing%22+AND+au:Zasche&start=0&max_results=5",
        "mowlavi_html.html": "https://arxiv.org/html/2211.00929",
        "green_nss.html": "https://arxiv.org/html/2206.05595",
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
        url = viz + "?" + urllib.parse.urlencode(
            {"-source": "I/358/veb", "-c": f"{ra} {dec}", "-c.rs": "2", "-out.max": "20"}
        )
        log.append(fetch(url, CACHE / "vizier" / f"mowlavi_veb_{tic}.txt"))
        time.sleep(0.25)

    (CACHE / "fetch7_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for r in log if r.get("ok"))
    print(f"fetch7 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
