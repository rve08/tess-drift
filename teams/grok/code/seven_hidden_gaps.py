"""Fill remaining seven-hidden novelty gaps. Short stdout. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "seven_hidden"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))
IDS = ",".join(s["gaia_dr4"] for s in STARS)
NEEDLES = []
for s in STARS:
    NEEDLES.extend([s["tic"], s["gaia_dr4"]])
NEEDLES.extend(
    [
        "V1175 Her",
        "V1069 Per",
        "NN Lyn",
        "NSVS 1776195",
        "TYC 5957",
        "TYC 2782",
        "TYC 2309",
        "TYC 1518",
        "TYC 3277",
        "TYC 3684",
        "ASASSN-V J020924",
        "ASASSN-V J142052",
        "ASASSN-V J162446",
        "ASASSN-V J015935",
        "ASASSN-V J221521",
        "ASASSN-V J091039",
        "J020924.42",
        "J142052.60",
        "J162446.22",
        "J015935.58",
        "J221521.23",
        "J091039.89",
        "J064443",
        "J001315",
        "J012511",
    ]
)


def ads(q: str, name: str, rows: int = 12) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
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
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 40) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def tap(sql: str, name: str) -> None:
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=70) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / "gaia" / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, "ok", len(body), flush=True)
            time.sleep(0.8)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    (CACHE / "gaia" / f"{name}.json").write_text(
        type(last).__name__ + ": " + str(last), encoding="utf-8"
    )
    print("TAP", name, "FAIL", type(last).__name__, flush=True)


def vizier(host: str, source: str, extra: str, name: str, maxn: str = "20") -> None:
    url = f"https://{host}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max={maxn}"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=50)


def grep_file(path: Path) -> None:
    if not path.exists():
        print("GREP", path.name, "missing", flush=True)
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = [n for n in NEEDLES if n in text]
    print("GREP", path.name, "hits", ",".join(hits) if hits else "none", "bytes", path.stat().st_size, flush=True)


def main() -> None:
    print("start gaps", flush=True)
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_non_linear_spectro "
        f"WHERE source_id IN ({IDS})",
        "dr3_nls_period",
    )
    tap(
        "SELECT source_id, nss_solution_type FROM gaiadr3.nss_acceleration_astro "
        f"WHERE source_id IN ({IDS})",
        "dr3_acc2",
    )
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
        f"WHERE source_id IN ({IDS})",
        "dr3_nss_period2",
    )
    tap(
        "SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit "
        f"WHERE source_id IN ({IDS})",
        "dr4_nss_period2",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id IN ({IDS})",
        "dr4_acc2",
    )

    details = {
        "232530517": "7e5b6144-abd6-526d-b163-1a5a718670bf",
        "241124870": "447e8a95-58dd-59ab-b655-907ba4313784",
        "258090106": "d24adb2f-388b-5673-becc-96d0f90ced9a",
        "28006159": "9f1efda0-af7d-54ef-af60-670273a887c7",
        "39718089": "deee03c2-d2cc-5ae1-b837-959e3473c66f",
        "63562828": "4d7f4ed1-e32e-5d0b-bdb8-17f1b91a7f36",
    }
    for tic, uid in details.items():
        fetch(
            f"https://asas-sn.osu.edu/variables/{uid}",
            CACHE / "pages" / f"asassn_detail_{tic}.html",
            timeout=30,
        )

    for s in STARS:
        tic = s["tic"]
        gaia = s["gaia_dr4"]
        ra = s["ra"]
        dec = s["dec"]
        fetch(
            f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+{tic}&output.format=ASCII",
            CACHE / "simbad" / f"cds_tic_{tic}.txt",
            timeout=25,
        )
        fetch(
            "https://simbad.cds.unistra.fr/simbad/sim-tap/sync?request=doQuery&lang=adql&format=tsv&query="
            + urllib.parse.quote(
                f"SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE ids LIKE '%Gaia DR3 {gaia}%'"
            ),
            CACHE / "simbad" / f"tap_gaia_{tic}.tsv",
            timeout=25,
        )
        vizier(
            "vizier.cfa.harvard.edu",
            "B/vsx/vsx",
            f"-c={ra}%20{dec}&-c.rs=60",
            f"h_vsx60_{tic}",
        )
        vizier(
            "vizier.idia.ac.za",
            "II/366/catalog",
            f"-c={ra}%20{dec}&-c.rs=30",
            f"asassn_i_{tic}",
        )
        vizier(
            "vizier.cfa.harvard.edu",
            "J/ApJS/258/16/table2",
            f"TIC={tic}",
            f"prsa_t2_{tic}",
        )
        fetch(
            f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}",
            CACHE / "exofop" / f"tic{tic}.html",
            timeout=25,
        )

    tables = [
        ("J/MNRAS/455/4136", "kep_etv_cat"),
        ("J/MNRAS/455/4136/table2", "kep_etv_t2"),
        ("J/MNRAS/455/4136/table3", "kep_etv_t3"),
        ("J/MNRAS/520/2386", "rowan_cat"),
        ("J/MNRAS/520/2386/table1", "rowan_t1"),
        ("J/MNRAS/520/2386/table5", "rowan_t5"),
        ("J/MNRAS/527/3995", "kostov2024_cat"),
        ("J/MNRAS/527/3995/table2", "kostov2024_t2"),
        ("J/ApJS/254/10/table1", "lamost_eb_t1"),
        ("J/ApJS/254/10", "lamost_eb_cat"),
        ("J/AJ/162/13/table1", "tess_n_eb_t1"),
        ("I/357/tboasb1c", "dr3_sb1c"),
        ("I/357/sb1c", "dr3_sb1c2"),
        ("J/A+A/674/A34/table1", "gaia_nss_paper"),
        ("J/MNRAS/529/4840", "wdbp"),
        ("J/AJ/171/29/table1", "kostov2026_t1"),
        ("B/vsx/vsx", "vsx_v1175"),
    ]
    for source, name in tables:
        extra = "-out.max=5"
        if name == "vsx_v1175":
            extra = "Name=V1175%20Her&-out.max=5"
        vizier("vizier.cfa.harvard.edu", source, extra, f"probe_{name}", maxn="5")

    full = [
        ("J/MNRAS/455/4136/table2", "kep_etv_t2_full"),
        ("J/MNRAS/520/2386/table1", "rowan_t1_full"),
        ("J/MNRAS/527/3995/table2", "kostov2024_t2_full"),
        ("J/ApJS/254/10/table1", "lamost_eb_full"),
        ("J/AJ/171/29/table1", "kostov2026_t1_full"),
        ("I/357/sb1c", "dr3_sb1c_nine"),
    ]
    for source, name in full:
        extra = "-out.max=unlimited"
        if name == "dr3_sb1c_nine":
            extra = f"Source={STARS[0]['gaia_dr4']}&-out.max=5"
        vizier("vizier.cfa.harvard.edu", source, extra, name, maxn="unlimited")
        grep_file(CACHE / "vizier" / f"{name}.tsv")

    papers = [
        ("https://arxiv.org/html/2402.01486", "mitnyan2024.html"),
        ("https://arxiv.org/html/2604.04004", "borkovits2026.html"),
        ("https://arxiv.org/html/2212.02903", "czavalinga2023.html"),
        ("https://arxiv.org/html/2211.05283", "chen2022.html"),
        ("https://arxiv.org/html/2411.18854", "shi2022.html"),
        ("https://arxiv.org/html/2309.12258", "rowan2023.html"),
        ("https://arxiv.org/html/2206.12425", "kostov2022.html"),
        ("https://arxiv.org/html/2309.14200", "kostov2024.html"),
        ("https://arxiv.org/html/2502.09480", "borkovits2025kep.html"),
        ("https://ar5iv.labs.arxiv.org/html/2203.05394", "prsa2022.html"),
        ("https://arxiv.org/html/2107.07401", "lamost_eb.html"),
    ]
    for url, name in papers:
        dest = CACHE / "pages" / name
        fetch(url, dest, timeout=60)
        grep_file(dest)

    ads('full:"V1175 Her" OR abs:"V1175 Her" OR object:"V1175 Her"', "name_v1175")
    ads('full:"V1069 Per" OR abs:"V1069 Per"', "name_v1069")
    ads('full:"NN Lyn" OR abs:"NN Lyn" OR object:"NN Lyn"', "name_nnlyn")
    ads('full:"NSVS 1776195" OR abs:"NSVS 1776195"', "name_nsvs1776195")
    ads('full:"ASASSN-V J020924.42+310926.9" OR full:"ASASSN-V J020924.42+310927.9"', "name_asassn_635")
    ads('full:"ASASSN-V J142052.60+355256.5"', "name_asassn_232")
    ads('full:"ASASSN-V J162446.22+213903.3"', "name_asassn_258")
    ads('full:"ASASSN-V J015935.58+530248.2"', "name_asassn_241")
    ads('full:"ASASSN-V J221521.23+283325.1"', "name_asassn_280")
    ads('full:"ASASSN-V J091039.89+455701.4"', "name_asassn_397")
    ads('full:"2MASS J02092442+3109278"', "tm_635")
    ads('full:"2MASS J14205260+3552565"', "tm_232")
    ads('full:"2MASS J16244622+2139032"', "tm_258")
    ads('full:"2MASS J01593556+5302485"', "tm_241")
    ads('full:"2MASS J22152121+2833250"', "tm_280")
    ads('full:"2MASS J01251125+5118208"', "tm_354")
    ads('full:"2MASS J09103988+4557015"', "tm_397")
    ads('full:"2MASS J06444308-1929136"', "tm_490b")
    ads('full:"2MASS J00131520+3834498"', "tm_194b")
    ads('abs:"847.62" AND abs:Gaia', "sb1_847")
    ads('abs:"1401.78" AND abs:Gaia', "sb1_1401")
    ads('year:2022-2026 AND abs:LAMOST AND abs:eclipsing AND (abs:ETV OR abs:"eclipse timing" OR abs:triple)', "lamost_etv2", rows=20)
    ads('year:2018-2026 AND abs:OGLE AND abs:"eclipse timing" AND abs:triple', "ogle_etv_papers", rows=15)
    ads('year:2016-2026 AND abs:Kepler AND abs:"eclipse timing" AND abs:Borkovits', "kepler_etv_papers", rows=15)
    print("done gaps", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
