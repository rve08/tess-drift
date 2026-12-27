"""Last 29-grok-a lookups. Short stdout. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "new_hidden"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
STARS = json.loads((CACHE / "stars2.json").read_text(encoding="utf-8"))
NEEDLES = []
for s in STARS:
    NEEDLES.extend(
        [
            s["tic"],
            s["gaia"],
            s.get("vsx") or "",
            "V1514 Her",
            "V 1514 Her",
            "ASAS J044020",
            "ASASSN-V J200135",
            "1SWASP J112047",
            "ASAS J210918",
            "ASASSN-V J171240",
            "SSS_J122755",
            "ASASSN-V J210314",
            "J044019",
            "J200135",
            "J175632",
            "J112047",
            "J210918",
            "J171240",
            "J122755",
            "J210314",
            "J011339",
        ]
    )
NEEDLES = [n for n in NEEDLES if n]


def fetch(url: str, dest: Path, timeout: int = 45) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 80:
        head = dest.read_text(encoding="utf-8", errors="replace")[:80]
        if not head.startswith(("HTTPError", "URLError", "Timeout", "InvalidURL", "OSError")):
            print("GET", dest.name, "skip", dest.stat().st_size, flush=True)
            return True
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
        return True
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)
        return False


def tap(sql: str, name: str) -> bool:
    dest = CACHE / "gaia" / f"{name}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.read_text(encoding="utf-8", errors="replace").lstrip().startswith("{"):
        print("TAP", name, "skip", flush=True)
        return True
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=80) as resp:
                dest.write_bytes(resp.read())
            print("TAP", name, "ok", dest.stat().st_size, flush=True)
            time.sleep(0.7)
            return True
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", flush=True)
    return False


def ads(q: str, name: str, rows: int = 15) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    dest = CACHE / "ads" / f"{name}.json"
    if dest.exists() and dest.stat().st_size > 40 and "error" not in dest.read_text(encoding="utf-8", errors="replace")[:80]:
        rec = json.loads(dest.read_text(encoding="utf-8"))
        print("ADS", name, "skip", rec.get("numFound"), flush=True)
        return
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
    dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def grep_file(path: Path) -> None:
    if not path.exists():
        print("GREP", path.name, "MISSING", flush=True)
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = [n for n in NEEDLES if n and n in text]
    print("GREP", path.name, path.stat().st_size, "hits", len(hits), ",".join(hits[:8]), flush=True)


def main() -> None:
    ids_b1 = "6478833650620523904,5383865857727257856,5804891636211140224"
    tap(
        f"SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary WHERE source_id IN ({ids_b1})",
        "dr3_eb_1",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro WHERE source_id IN (3294261566964506112,6442511009119203200,4604028263537352704)",
        "dr4_acc_0",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id IN (6478833650620523904,5383865857727257856,5804891636211140224)",
        "dr4_src_1b",
    )
    tap(
        "SELECT source_id, solution_type, period, eccentricity, center_of_mass_velocity, semi_amplitude_primary "
        "FROM gaiadr4.nss_two_body_orbit WHERE source_id = 6781133240123828608",
        "dr4_nss_926_full",
    )
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit WHERE source_id = 6781133240123828608",
        "dr3_nss_926",
    )
    tap(
        "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ("
        + ",".join(s["gaia"] for s in STARS)
        + ")",
        "dr4_nss_all",
    )

    queries = [
        ('identifier:"V1514 Her" OR abs:"V1514 Her" OR title:"V1514 Her"', "v1514"),
        ('abs:"V 1514 Her" OR title:"V 1514 Her" OR full:"V 1514 Her"', "v1514b"),
        ('abs:"1SWASP J112047.99-401142.8" OR identifier:"1SWASP J112047"', "swasp152"),
        ('abs:"ASAS J044020+1103.1" OR abs:"ASAS J044020"', "asas373"),
        ('abs:"ASAS J210918-4924.3" OR abs:"ASAS J210918"', "asas791"),
        ('abs:"ASASSN-V J200135.23-622843.1" OR abs:"ASASSN-V J200135"', "asn351"),
        ('abs:"ASASSN-V J171240.17-710312.8" OR abs:"ASASSN-V J171240"', "asn380"),
        ('abs:"ASASSN-V J210314.76-322705.4" OR abs:"ASASSN-V J210314"', "asn926"),
        ('abs:"ASASSN-V J044019.80+110306.3"', "asn373"),
        ('abs:"TYC 0686-00999-1" OR abs:"TYC 686-999-1"', "tyc373"),
        ('abs:"TYC 9090-00063-1" OR abs:"TYC 9090-63-1"', "tyc351"),
        ('abs:"TYC 7743-01193-1" OR abs:"TYC 7743-1193-1"', "tyc152"),
        ('abs:"TYC 8429-00217-1" OR abs:"TYC 8429-217-1"', "tyc791"),
        ('identifier:"3294261566964506112" OR abs:"3294261566964506112"', "id373"),
        ('identifier:"6442511009119203200" OR abs:"6442511009119203200"', "id351"),
        ('identifier:"4604028263537352704" OR abs:"4604028263537352704"', "id220"),
        ('identifier:"5383865857727257856" OR abs:"5383865857727257856"', "id152"),
        ('identifier:"6478833650620523904" OR abs:"6478833650620523904"', "id791"),
        ('identifier:"5804891636211140224" OR abs:"5804891636211140224"', "id380"),
        ('identifier:"6157974270482214016" OR abs:"6157974270482214016"', "id130"),
        ('identifier:"6781133240123828608" OR abs:"6781133240123828608"', "id926"),
        ('identifier:"2579446685260933248" OR abs:"2579446685260933248"', "id376"),
        ('abs:"2MASS J04401978+1103055"', "2m373"),
        ('abs:"2MASS J20013523-6228430"', "2m351"),
        ('abs:"2MASS J17563231+3248038"', "2m220"),
        ('abs:"2MASS J11204799-4011426"', "2m152"),
        ('abs:"2MASS J21091803-4924151"', "2m791"),
        ('abs:"2MASS J17124016-7103127"', "2m380"),
        ('abs:"2MASS J12275596-3528174"', "2m130"),
        ('abs:"2MASS J21031476-3227053"', "2m926"),
        ('abs:"2MASS J01133913+0836027"', "2m376"),
        ("year:2026 AND (abs:LAMOST) AND (abs:ETV OR abs:\"eclipse timing\" OR abs:triple)", "lamost_etv2"),
        ("year:2024-2026 AND (abs:\"ASAS-SN\") AND (abs:ETV OR abs:\"eclipse timing variation\")", "asassn_etv2"),
    ]
    for q, name in queries:
        ads(q, name)

    fetch(
        "https://arxiv.org/html/1909.09841",
        CACHE / "pages" / "arxiv_1909.09841.html",
        timeout=40,
    )
    fetch(
        "https://arxiv.org/pdf/1909.09841",
        CACHE / "pages" / "arxiv_1909.09841.pdf",
        timeout=40,
    )
    fetch(
        "https://ibvs.konkoly.hu/pub/ibvs/4801/4895.pdf",
        CACHE / "pages" / "ibvs4895.pdf",
        timeout=40,
    )
    fetch(
        "https://ui.adsabs.harvard.edu/link_gateway/2000IBVS.4895....1K/PUB_PDF",
        CACHE / "pages" / "ibvs4895_ads.pdf",
        timeout=40,
    )
    fetch(
        "https://arxiv.org/search/?query=V1514+Her&searchtype=all&source=header",
        CACHE / "arxiv" / "html_v1514.html",
        timeout=35,
    )
    fetch(
        "https://arxiv.org/search/?query=1SWASP+J112047.99-401142.8&searchtype=all&source=header",
        CACHE / "arxiv" / "html_swasp152.html",
        timeout=35,
    )

    for s in STARS:
        fetch(
            "https://simbad.cds.unistra.fr/simbad/sim-id?Ident="
            + urllib.parse.quote(f"TIC {s['tic']}")
            + "&output.format=ASCII",
            CACHE / "simbad" / f"cds_tic_{s['tic']}.txt",
            timeout=25,
        )
        fetch(
            "https://simbad.harvard.edu/simbad/sim-id?Ident="
            + urllib.parse.quote(f"TIC {s['tic']}")
            + "&output.format=ASCII",
            CACHE / "simbad" / f"harvard_tic2_{s['tic']}.html",
            timeout=20,
        )

    for s in STARS:
        ra, dec = s["ra"], s["dec"]
        cone = f"-c={ra}%20{dec}&-c.rs=30"
        for key, source in (
            ("ztf", "J/ApJS/249/18/table2"),
            ("prsa2", "J/ApJS/258/16/table2"),
            ("shi", "J/ApJS/259/50/table1"),
            ("czav", "J/A+A/670/A75/table1"),
            ("yang", "J/ApJS/249/31/table1"),
            ("kepler", "J/MNRAS/455/4136/table2"),
            ("ogle", "J/MNRAS/485/2562/table1"),
            ("tgv", "J/ApJS/259/66/table1"),
            ("k2024", "J/MNRAS/527/3995/targets"),
            ("rowan", "J/MNRAS/520/2386/extrap"),
            ("lamost", "J/ApJS/249/31/table1"),
            ("wuma", "J/ApJS/254/10/table2"),
        ):
            fetch(
                f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source={source}&{cone}&-out.max=20",
                CACHE / "vizier" / f"{key}_{s['tic']}.tsv",
                timeout=35,
            )

    seven = ROOT / "cache" / "seven_hidden" / "vizier"
    for name in (
        "kostov2022_full.tsv",
        "kostov2024_targets_full.tsv",
        "kostov2024_t2_full.tsv",
        "kostov2026_t1_full.tsv",
        "kostov2026_t2.tsv",
        "rowan_extrap_full.tsv",
        "rowan_t1_full.tsv",
        "czavalinga2023_full.tsv",
        "shi2022_full.tsv",
        "borkovits2016_full.tsv",
        "hajdu2019_full.tsv",
        "lamost_eb_full.tsv",
        "wuma_latkovic_full.tsv",
    ):
        grep_file(seven / name)
    for name in ("dr4_triples_2026.json", "lamost_etv.json", "asassn_etv.json"):
        grep_file(CACHE / "ads" / name)

    print("done last", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
