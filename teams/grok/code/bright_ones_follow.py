"""Follow-up catalogues, Gaia, VSX, ASAS-SN, spectra archives. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "bright_ones"
for sub in ("ads", "gaia", "pages", "vizier", "archives", "vsx"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}

STARS = [
    ("321147653", "3095637127870898688", "119.688213001229", "+5.6232610091504203"),
    ("113923709", "5592225407141931648", "113.776407698032", "-32.434633263216497"),
    ("130688176", "4503619525993051904", "281.15732018038301", "+9.8471103116429699"),
    ("57917637", "2863702910993201408", "4.5517456297684502", "+33.852329940873297"),
    ("24886311", "3002031816050037632", "97.302045673509099", "-10.7087617212559"),
    ("288623219", "437467334206860544", "43.742370119378101", "+47.316360642641698"),
    ("200769617", "4734404577084153728", "50.537441799684103", "-52.936202785891702"),
    ("58038690", "4265388062393352064", "284.29985098309101", "-.54591576090838001"),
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


def fetch(url: str, dest: Path, timeout: int = 70) -> None:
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
    ids = [s[1] for s in STARS]
    for i in range(0, len(ids), 3):
        chunk = ",".join(ids[i : i + 3])
        tag = str(i // 3)
        tap(
            "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, non_single_star, "
            "radial_velocity, teff_gspphot FROM gaiadr3.gaia_source "
            f"WHERE source_id IN ({chunk})",
            f"dr3_src_{tag}",
        )
        tap(
            "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
            f"WHERE source_id IN ({chunk})",
            f"dr3_nss_{tag}",
        )
        tap(
            "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
            f"WHERE source_id IN ({chunk})",
            f"dr3_eb_{tag}",
        )
        tap(
            "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit "
            f"WHERE source_id IN ({chunk})",
            f"dr4_nss_{tag}",
        )

    tap(
        "SELECT source_id, nss_solution_type FROM gaiadr3.nss_acceleration_astro "
        "WHERE source_id IN (3095637127870898688)",
        "dr3_acc_bv",
    )
    tap(
        "SELECT source_id, nss_solution_type FROM gaiadr4.nss_acceleration_astro "
        "WHERE source_id IN (3095637127870898688)",
        "dr4_acc_bv",
    )

    for tic, gid, ra, dec in STARS:
        fetch(
            "https://vizier.idia.ac.za/viz-bin/votable?-source=B/vsx/vsx&-c="
            + urllib.parse.quote(f"{ra} {dec}")
            + "&-c.rs=30",
            CACHE / "vsx" / f"tic{tic}.xml",
        )
        fetch(
            "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/catv2021&-c="
            + urllib.parse.quote(f"{ra}{dec}")
            + "&-c.rs=30&-out.max=5",
            CACHE / "vizier" / f"asassn_{tic}.tsv",
        )
        fetch(
            f"https://asas-sn.osu.edu/variables?ra={ra}&dec={dec}&radius=0.5",
            CACHE / "pages" / f"asassn_{tic}.html",
        )
        ads(f'full:"{gid}" OR abs:"{gid}"', f"gaia_{tic}")
        time.sleep(0.2)

    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/sb9/main&-c=119.68821+5.62326&-c.rs=60&-out.max=10",
        CACHE / "vizier" / "sb9_cone_bv.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/sb9/main&Name=HIP%2038987&-out.max=5",
        CACHE / "vizier" / "sb9_hip38987.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/sb9/main&Name=HD%2065396&-out.max=5",
        CACHE / "vizier" / "sb9_name_hd.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/358/vclassre&Source=3095637127870898688&-out.max=5",
        CACHE / "vizier" / "gaia_eb_bv.tsv",
    )
    fetch(
        "https://www.konkoly.hu/pub/ibvs/4601/4659.pdf",
        CACHE / "pages" / "ibvs4659.pdf",
    )
    fetch(
        "https://ui.adsabs.harvard.edu/abs/1999IBVS.4659....1K",
        CACHE / "pages" / "ibvs4659_ads.html",
    )
    fetch(
        "https://link.springer.com/article/10.3103/S0884591309030015",
        CACHE / "pages" / "zakirov2009.html",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/VizieR?-source=J/other/KFNT/25.115",
        CACHE / "pages" / "zakirov_vizier.html",
    )

    fetch(
        "http://atlas.obs-hp.fr/elodie/E.cgi?c=o&o=HD65396",
        CACHE / "archives" / "elodie_hd65396.html",
    )
    fetch(
        "http://atlas.obs-hp.fr/elodie/E.cgi?c=o&o=HIP38987",
        CACHE / "archives" / "elodie_hip38987.html",
    )
    fetch(
        "https://archive.eso.org/wdb/wdb/eso/sched_rep_arc/query?wdbo=html&max_rows_returned=50&target=HD%2065396",
        CACHE / "archives" / "eso_hd65396.html",
    )
    fetch(
        "https://archive.eso.org/scienceportal/home?data_release_date=*:2026-12-25&pos=119.68821,5.62326&r=0.02",
        CACHE / "archives" / "eso_portal_bv.html",
    )
    fetch(
        "http://hermes-as.oma.be/",
        CACHE / "archives" / "hermes_home.html",
    )
    fetch(
        "https://www.mercator.iac.es/",
        CACHE / "archives" / "mercator_home.html",
    )

    ads('object:"HD 65396" OR identifier:"HD 65396"', "obj_hd65396")
    ads('object:"BV CMi" OR identifier:"BV CMi"', "obj_bvcmi")
    ads('object:"HIP 38987" OR identifier:"HIP 38987"', "obj_hip38987")
    ads('full:"HD 65396" OR identifier:"HD65396" OR object:"HD65396"', "hd65396b")
    ads('abs:"third light" AND (full:"BV CMi" OR full:"HD 65396" OR full:"HIP 38987")', "bv_l3")
    ads('full:"V0/N" OR full:"V0 / N"', "v0n")
    ads('title:"Gaia" AND title:"eclipsing" AND abs:"long-period"', "gaia_eb_lp")
    ads('author:"Mowlavi" AND title:"eclipsing-binary"', "mowlavi_eb")
    ads('full:"113923709" OR full:"TYC 7109-734-1" OR full:"TYC 7109-00734-1"', "name_113")
    ads('full:"130688176" OR full:"TYC 1029-1125-1" OR full:"TYC 1029-01125-1"', "name_130")
    ads('full:"57917637" OR full:"TYC 2269-1209-1"', "name_579")
    ads('full:"288623219" OR full:"TYC 3301-215-1"', "name_288")
    ads('full:"24886311" OR full:"2MASS J06291248-1042314"', "name_248")
    ads('full:"200769617" OR full:"2MASS J03220895-5256105"', "name_200")
    ads('full:"58038690" OR full:"2MASS J18571196-0032451"', "name_580")
    ads("2026RNAAS..10..323C", "chopard_bib")


if __name__ == "__main__":
    main()
