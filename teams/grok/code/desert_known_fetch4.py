"""Holl 2026, remaining Gaia docs, Tang/Zasche papers, post-DR4 desert searches."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\desert_known")
for sub in ("ads", "arxiv", "pages", "papers"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

UA = "tess-drift-grok/70 (research lookup)"
TOKEN = os.environ.get("ADS_TOKEN", "").strip()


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


def main() -> None:
    log = []
    queries = {
        "holl_eb_catalogue.json": 'title:"second Gaia catalogue of eclipsing binary"',
        "holl_2026_title.json": 'author:"Holl" AND title:eclipsing AND year:2026',
        "siopis_2026.json": 'author:"Siopis" AND year:2026 AND eclipsing',
        "wuma_desert_exact.json": 'abs:"W UMa desert" OR abs:"W Uma desert" OR full:"W UMa desert"',
        "desert_after_dr4.json": 'abs:desert AND abs:("Gaia DR4" OR "Gaia Data Release 4") AND year:2026',
        "tang_v551.json": 'bibcode:2025NewA..11702357T',
        "ibvs6033.json": "bibcode:2012IBVS.6033....1B",
        "zasche2018.json": "bibcode:2018A&A...620A.172Z",
        "green2023.json": "bibcode:2023MNRAS.522...29G",
        "tokovinin2022.json": "bibcode:2022A&A...659A..59T",
    }
    for name, q in queries.items():
        log.append(ads(q, CACHE / "ads" / name))
        time.sleep(0.35)

    pages = {
        "gdr4_bib.html": "https://gea.esac.esa.int/archive/documentation/GDR4/bib.html",
        "gdr4_eb_qa.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_eb/ssec_cu7var_eb_qa.html",
        "gdr4_eb_processing.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_eb/ssec_cu7var_eb_processing.html",
        "gdr4_nss_eb.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_eclipsing_bin/",
        "gdr4_nss_eb_issues.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_eclipsing_bin/ssec_cu4nss_eclipsing_bin_issues.html",
        "gdr4_nss_eb_overview.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_eclipsing_bin/ssec_ccu4nss_eclipsing_bin_overview.html",
        "gdr4_dm_eb.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_variability/ssec_dm_vari_eclipsing_binary.html",
        "gdr4_dm_nss.html": "https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_non--single_stars/ssec_dm_nss_two_body_orbit.html",
        "gdr4_papers.html": "https://www.cosmos.esa.int/web/gaia/dr4-papers",
        "holl_arxiv_search.xml": "http://export.arxiv.org/api/query?search_query=ti:%22second+Gaia+catalogue+of+eclipsing%22&start=0&max_results=5",
        "desert_arxiv.xml": "http://export.arxiv.org/api/query?search_query=all:%22W+UMa+desert%22+OR+all:%22W+Uma+desert%22&start=0&max_results=20",
        "tang_arxiv.xml": "http://export.arxiv.org/api/query?search_query=all:%22V551+Dra%22+OR+all:%22V551+Draconis%22&start=0&max_results=10",
        "ibvs6033.pdf": "https://ibvs.konkoly.hu/pub/ibvs/6001/6033.pdf",
        "newa_v551_doi.html": "https://doi.org/10.1016/j.newast.2025.102357",
    }
    for name, url in pages.items():
        log.append(fetch(url, CACHE / "pages" / name if name.endswith((".html", ".xml")) else CACHE / "papers" / name))
        time.sleep(0.3)

    (CACHE / "fetch4_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for r in log if r.get("ok"))
    print(f"fetch4 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
