"""Last-wave papers, OGLE/ATLAS, spectra archives, PDF extracts. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "bright_ones"
for sub in ("ads", "gaia", "pages", "vizier", "archives"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
GIDS = [
    "3095637127870898688",
    "5592225407141931648",
    "4503619525993051904",
    "2863702910993201408",
    "3002031816050037632",
    "437467334206860544",
    "4734404577084153728",
    "4265388062393352064",
]
CONES = [
    ("321147653", "119.688213001229", "+5.6232610091504203"),
    ("113923709", "113.776407698032", "-32.434633263216497"),
    ("130688176", "281.15732018038301", "+9.8471103116429699"),
    ("57917637", "4.5517456297684502", "+33.852329940873297"),
    ("24886311", "97.302045673509099", "-10.7087617212559"),
    ("288623219", "43.742370119378101", "+47.316360642641698"),
    ("200769617", "50.537441799684103", "-52.936202785891702"),
    ("58038690", "284.29985098309101", "-.54591576090838001"),
]


def ads(q: str, name: str, rows: int = 15) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier", "rows": rows, "start": 0}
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
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"))
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 80) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:140])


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
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__)
            time.sleep(2 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(
        type(last).__name__ + ": " + str(last), encoding="utf-8"
    )
    print("TAP", name, "FAIL", type(last).__name__)


def main() -> None:
    tap(
        "SELECT source_id, nss_solution_type FROM gaiadr4.nss_acceleration_astro "
        "WHERE source_id IN (3095637127870898688)",
        "dr4_acc_bv_retry",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        "WHERE source_id IN (" + ",".join(GIDS[:3]) + ")",
        "dr4_eb_0",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        "WHERE source_id IN (" + ",".join(GIDS[3:6]) + ")",
        "dr4_eb_1",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        "WHERE source_id IN (" + ",".join(GIDS[6:]) + ")",
        "dr4_eb_2",
    )

    for gid in GIDS:
        fetch(
            "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/358/veb&Source="
            + gid
            + "&-out.max=5",
            CACHE / "vizier" / f"gaia_veb_{gid}.tsv",
        )
        time.sleep(0.2)

    for tic, ra, dec in CONES:
        fetch(
            "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/other/OGLE&-c="
            + urllib.parse.quote(f"{ra}{dec}")
            + "&-c.rs=30&-out.max=5",
            CACHE / "vizier" / f"ogle_guess_{tic}.tsv",
        )
        fetch(
            "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/AcA/66/405&-c="
            + urllib.parse.quote(f"{ra}{dec}")
            + "&-c.rs=30&-out.max=5",
            CACHE / "vizier" / f"ogle4_lmc_{tic}.tsv",
        )
        fetch(
            "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/AcA/66/421&-c="
            + urllib.parse.quote(f"{ra}{dec}")
            + "&-c.rs=30&-out.max=5",
            CACHE / "vizier" / f"ogle4_blg_{tic}.tsv",
        )
        fetch(
            "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/AJ/156/241&-c="
            + urllib.parse.quote(f"{ra}{dec}")
            + "&-c.rs=30&-out.max=5",
            CACHE / "vizier" / f"atlas_{tic}.tsv",
        )
        time.sleep(0.15)

    ads('identifier:"HD 65396"', "id_hd65396")
    ads('identifier:"HD65396"', "id_hd65396b")
    ads('"HD65396"', "hd65396_unquoted")
    ads('full:"HD65396"', "hd65396_fullbare")
    ads('abs:65396 AND abs:star', "hd65396_num")
    ads('identifier:"HIP 38987"', "id_hip38987")
    ads('identifier:"BV CMi"', "id_bvcmi")
    ads('full:"STF 1168" OR full:"STF1168"', "stf1168")
    ads('full:"BD+06 1840" OR full:"BD+06 1840"', "bd_retry")
    ads('title:"BV CMi"', "title_bvcmi")
    ads('abs:"radial velocity" AND (full:"HD 65396" OR full:"BV CMi" OR full:"HIP 38987")', "bv_rv")
    ads('full:"third light" AND full:"BV CMi"', "bv_thirdlight")
    ads("bibcode:2009KPCB...25..115Z", "zakirov_bib")
    ads("bibcode:1999IBVS.4659....1K", "ibvs_bib")
    ads('full:"113923709" OR full:"5592225407141931648"', "id_113b")
    ads('full:"130688176" OR full:"4503619525993051904"', "id_130b")
    ads('full:"57917637" OR full:"2863702910993201408"', "id_579b")
    ads('full:"24886311" OR full:"3002031816050037632"', "id_248b")
    ads('full:"288623219" OR full:"437467334206860544"', "id_288b")
    ads('full:"200769617" OR full:"4734404577084153728"', "id_200b")
    ads('full:"58038690" OR full:"4265388062393352064"', "id_580b")
    ads('author:"Chopard-Vilhem" AND year:2026', "chopard2026")
    ads('title:"first Gaia catalogue of eclipsing-binary"', "mowlavi_title")

    fetch("https://arxiv.org/pdf/2211.00929.pdf", CACHE / "pages" / "mowlavi2023.pdf")
    fetch("https://ar5iv.labs.arxiv.org/html/2211.00929", CACHE / "pages" / "mowlavi2023.html")
    fetch("https://arxiv.org/pdf/2211.00929", CACHE / "pages" / "mowlavi2023b.pdf")
    fetch(
        "https://iopscience.iop.org/article/10.3847/2515-5172/aebd86/pdf",
        CACHE / "pages" / "chopard2026.pdf",
    )
    fetch(
        "https://iopscience.iop.org/article/10.3847/2515-5172/aebd86",
        CACHE / "pages" / "chopard2026.html",
    )
    fetch(
        "https://www.aanda.org/articles/aa/pdf/2023/06/aa45330-22.pdf",
        CACHE / "pages" / "mowlavi_aa.pdf",
    )
    fetch(
        "https://ui.adsabs.harvard.edu/abs/2009KPCB...25..115Z",
        CACHE / "pages" / "zakirov_ads.html",
    )
    fetch(
        "https://www.konkoly.hu/pub/ibvs/4601/4659.pdf",
        CACHE / "pages" / "ibvs4659b.pdf",
    )
    fetch(
        "https://ftp.sai.msu.su/pub/groups/cluster/gcvs/gcvs/nl74/nl74.dat",
        CACHE / "pages" / "nl74.dat",
    )
    fetch(
        "https://sas.sai.msu.ru/~gcvs/gcvs/nl74/",
        CACHE / "pages" / "nl74.html",
    )

    fetch(
        "https://archive.eso.org/wdb/wdb/eso/eso_archive_main/query?wdbo=html/display&max_rows_returned=100&target=HD%2065396",
        CACHE / "archives" / "eso_main_hd.html",
    )
    fetch(
        "https://archive.eso.org/eso/eso_archive_main.html",
        CACHE / "archives" / "eso_main.html",
    )
    fetch(
        "http://atlas.obs-hp.fr/elodie/",
        CACHE / "archives" / "elodie_home.html",
    )
    fetch(
        "http://atlas.obs-hp.fr/elodie/E.cgi?c=i&o=HD065396",
        CACHE / "archives" / "elodie_hd065396.html",
    )
    fetch(
        "http://polarbase.irap.omp.eu/",
        CACHE / "archives" / "polarbase.html",
    )
    fetch(
        "http://atlas.obs-hp.fr/sophie/",
        CACHE / "archives" / "sophie_home.html",
    )
    fetch(
        "https://www.blancocuaresma.com/s/hermes/",
        CACHE / "archives" / "hermes_alt.html",
    )
    fetch(
        "https://sb9.astro.ulb.ac.be/mainform.cgi?stars=HD+65396",
        CACHE / "archives" / "sb9_ulb_hd.html",
    )
    fetch(
        "https://sb9.astro.ulb.ac.be/",
        CACHE / "archives" / "sb9_ulb.html",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/sb9/main&HIP=38987&-out.max=5",
        CACHE / "vizier" / "sb9_hipcol.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/239/hip_main&HIP=38987&-out=HIP,HD,Vmag,SpType&-out.max=3",
        CACHE / "vizier" / "hip_hd.tsv",
    )


if __name__ == "__main__":
    main()
