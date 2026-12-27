"""Second-wave downloads: remaining ADS, arXiv, journal, missing-paper searches."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(r".")
CACHE = ROOT / "teams" / "grok" / "cache" / "references"
for sub in ("ads", "arxiv", "journal", "search", "zenodo"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

UA = "tess-drift-grok/74 (research lookup)"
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


def ads(q: str, dest: Path, rows: int = 10) -> dict:
    url = "https://api.adsabs.harvard.edu/v1/search/query?" + urllib.parse.urlencode(
        {
            "q": q,
            "fl": "bibcode,title,author,year,pub,volume,page,identifier,doi,abstract",
            "rows": rows,
        }
    )
    return fetch(url, dest, headers={"Authorization": f"Bearer {TOKEN}"})


def main() -> None:
    log = []
    ads_q = {
        "Mkrtichian2022": 'author:Mkrtichian year:2022 Galaxies',
        "Pojmanski2002": "bibcode:2002AcA....52..397P",
        "Zhu2016": "bibcode:2016AJ....151..107Z",
        "Zhu2016b": 'author:Zhu year:2016 title:V548',
        "Yang2016abs": "bibcode:2016AJ....152...49Y",
        "Tang2025abs": "bibcode:2025NewA..11702357T",
        "Bellm2019id": "bibcode:2019PASP..131a8002B",
        "Ricker2015id": "bibcode:2015JATIS...1a4003R",
        "Shappee2014id": "bibcode:2014ApJ...788...48S",
        "Kochanek2017id": "bibcode:2017PASP..129j4502K",
        "Huang2020id": "bibcode:2020RNAAS...4..204H",
        "Conroy2020id": "bibcode:2020ApJS..250...34C",
        "PHOEBE2016": 'title:"Physics of Eclipsing Binaries" author:Prsa year:2016',
        "GaiaDR4": 'title:"Gaia Data Release 4" year:2026',
        "triply_eclipsing": 'abs:"triply eclipsing" year:2014-2026',
        "wrong_period_gaia": 'abs:("wrong period" OR "incorrect period" OR "period alias") AND abs:Gaia AND abs:eclips',
        "tertiary_pulsator": 'abs:pulsat AND abs:tertiary AND abs:eclips',
        "disc_eclipse": 'abs:("disc eclips" OR "disk eclips" OR "epsilon Aurigae" OR "EE Cep")',
        "Rappaport_triply_contact": 'author:Rappaport abs:contact abs:("triply eclipsing" OR "third-body eclipse") year:2025-2026',
        "Islam_158631654": 'abs:158631654 OR abs:"TIC 158631654"',
        "V548_timing": 'abs:"V548 Cyg" AND abs:(timing OR period OR third)',
        "Mkrtichian_V548": 'abs:"V548 Cyg" author:Mkrtichian',
        "Zasche_triply": 'author:Zasche abs:"triply eclipsing"',
        "Derekas_triply": 'abs:"HD 181068"',
        "Carter_KOI126": 'abs:"KOI-126"',
        "Borkovits_triply_list": 'author:Borkovits abs:"triply eclipsing"',
        "Mowlavi_DR3_EB": "bibcode:2023A&A...674A..16M",
        "Gaia_DR3_NSS": 'title:"Gaia Data Release 3" abs:"non-single"',
        "Claret_k2": "arXiv:2107.10765",
        "V401_Cyg_or_disc": 'abs:"V339 Cas"',
        "epsilon_Aur": 'title:"epsilon Aurigae" year:2010-2026',
        "EE_Cep": 'abs:"EE Cep"',
        "KH_15D": 'abs:"KH 15D"',
        "period_wrong_DR3": 'abs:Gaia AND abs:DR3 AND abs:eclips AND abs:(alias OR harmonic OR "wrong period")',
        "pulsating_third": 'abs:"third body" AND abs:pulsat AND abs:eclips AND year:2010-2026',
        "Liakos_ETV": 'author:Liakos abs:pulsat abs:eclips',
        "Southworth_DEB": 'author:Southworth title:"debcat"',
    }
    for key, q in ads_q.items():
        log.append({"key": key, **ads(q, CACHE / "ads" / f"{key}.json", rows=15)})
        time.sleep(0.25)

    extra_arxiv = [
        "1902.01932",  # Bellm
        "1406.0151",  # Ricker
        "1310.2241",  # Shappee
        "1706.07060",  # Kochanek
        "2011.06459",  # Huang
        "2006.16951",  # Conroy 2020
        "2011.06459",
    ]
    for aid in extra_arxiv:
        log.append(fetch(f"https://arxiv.org/abs/{aid}", CACHE / "arxiv" / f"{aid}_abs.html"))
        time.sleep(0.2)
        log.append(fetch(f"https://arxiv.org/html/{aid}", CACHE / "arxiv" / f"{aid}.html"))
        time.sleep(0.2)
        log.append(fetch(f"http://export.arxiv.org/api/query?id_list={aid}", CACHE / "arxiv" / f"{aid}_api.xml"))
        time.sleep(0.2)

    journals = {
        "galaxies_mkrtichian.html": "https://www.mdpi.com/2075-4434/10/5/97",
        "galaxies_mkrtichian_pdf.html": "https://www.mdpi.com/2075-4434/10/5/97/pdf",
        "actaa_pojmanski.html": "https://www.acta-astronomica.eu/abstract.php?num=2002/52/397",
        "aj_zhu.html": "https://iopscience.iop.org/article/10.3847/0004-6256/151/4/107",
        "aj_yang.html": "https://iopscience.iop.org/article/10.3847/0004-6256/152/2/49",
        "newa_tang.html": "https://www.sciencedirect.com/science/article/pii/S1384107625000123",
        "mnras_thornton.html": "https://academic.oup.com/mnras/article/548/1/stag515",
        "universe_borkovits.html": "https://www.mdpi.com/2218-1997/12/4/107",
        "aa_rappaport.html": "https://www.aanda.org/articles/aa/abs/2026/10/aa62373-26/aa62373-26.html",
        "pasp_bellm.html": "https://iopscience.iop.org/article/10.1088/1538-3873/aaecbe",
        "jatis_ricker.html": "https://www.spiedigitallibrary.org/journals/journal-of-astronomical-telescopes-instruments-and-systems/volume-1/issue-1/014003/Transiting-Exoplanet-Survey-Satellite/10.1117/1.JATIS.1.1.014003.full",
        "rnaas_huang.html": "https://iopscience.iop.org/article/10.3847/2515-5172/abca2e",
        "canli_pdf": "https://zenodo.org/api/records/25568330/files/Canli_2026_TIC421256472_compact_triple_star.pdf/content",
    }
    for name, url in journals.items():
        dest = CACHE / ("zenodo" if name.startswith("canli") else "journal") / name
        log.append(fetch(url, dest))
        time.sleep(0.3)

    searches = {
        "arxiv_triply.xml": "http://export.arxiv.org/api/query?search_query=all:%22triply+eclipsing%22&start=0&max_results=20",
        "arxiv_wuma_desert.xml": "http://export.arxiv.org/api/query?search_query=all:%22W+UMa+desert%22&start=0&max_results=10",
        "arxiv_gaia_wrong_period.xml": "http://export.arxiv.org/api/query?search_query=all:%22Gaia%22+AND+all:%22eclipsing%22+AND+all:%22period%22+AND+all:%22DR4%22&start=0&max_results=15",
        "arxiv_tertiary_pulsator.xml": "http://export.arxiv.org/api/query?search_query=all:pulsating+AND+all:tertiary+AND+all:eclipsing&start=0&max_results=15",
        "arxiv_disc_eclipse.xml": "http://export.arxiv.org/api/query?search_query=all:%22disc%22+AND+all:eclipsing+AND+all:binary+AND+all:occult&start=0&max_results=15",
        "arxiv_rappaport_contact.xml": "http://export.arxiv.org/api/query?search_query=au:Rappaport+AND+all:contact+AND+all:triple&start=0&max_results=10",
        "arxiv_v548.xml": "http://export.arxiv.org/api/query?search_query=all:%22V548+Cyg%22&start=0&max_results=10",
        "arxiv_150085705.xml": "http://export.arxiv.org/api/query?search_query=all:%22150085705%22&start=0&max_results=5",
    }
    for name, url in searches.items():
        log.append(fetch(url, CACHE / "search" / name))
        time.sleep(0.25)

    (CACHE / "fetch2_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for row in log if row.get("ok"))
    print(f"done {ok}/{len(log)}")
    for row in log:
        if not row.get("ok"):
            print("FAIL", row.get("key") or row.get("url"), row.get("error"))


if __name__ == "__main__":
    main()
