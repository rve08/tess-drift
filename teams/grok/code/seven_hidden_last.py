"""Last seven-hidden lookups. Short stdout. ADS_TOKEN never printed."""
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
        "J020924",
        "J142052",
        "J162446",
        "J015935",
        "J221521",
        "J091039",
        "J064443",
        "J001315",
        "J012511",
    ]
)


def ads(q: str, name: str, rows: int = 10) -> None:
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


def fetch(url: str, dest: Path, timeout: int = 45) -> None:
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
    for attempt in range(5):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=80) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            (CACHE / "gaia" / f"{name}.json").write_text(body, encoding="utf-8")
            print("TAP", name, "ok", len(body), flush=True)
            time.sleep(1.0)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(3 + attempt * 3)
    (CACHE / "gaia" / f"{name}.json").write_text(
        type(last).__name__ + ": " + str(last), encoding="utf-8"
    )
    print("TAP", name, "FAIL", type(last).__name__, flush=True)


def grep_file(path: Path) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = [n for n in NEEDLES if n in text]
    print("GREP", path.name, "hits", ",".join(hits) if hits else "none", "bytes", path.stat().st_size, flush=True)


def main() -> None:
    print("start last", flush=True)
    tap(
        "SELECT source_id, nss_solution_type FROM gaiadr3.nss_non_linear_spectro "
        f"WHERE source_id IN ({IDS})",
        "dr3_nls_type",
    )
    tap(
        "SELECT source_id FROM gaiadr3.nss_acceleration_astro "
        f"WHERE source_id IN ({IDS})",
        "dr3_acc3",
    )
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
        f"WHERE source_id IN ({IDS})",
        "dr3_nss_p3",
    )

    for tic, uid in {
        "241124870": "447e8a95-58dd-59ab-b655-907ba4313784",
        "258090106": "d24adb2f-388b-5673-becc-96d0f90ced9a",
        "28006159": "9f1efda0-af7d-54ef-af60-670273a887c7",
    }.items():
        fetch(
            f"https://asas-sn.osu.edu/variables/{uid}",
            CACHE / "pages" / f"asassn_detail_{tic}.html",
            timeout=35,
        )

    for s in STARS:
        tic = s["tic"]
        fetch(
            f"https://simbad.harvard.edu/simbad/sim-id?Ident=TIC+{tic}&output.format=ASCII",
            CACHE / "simbad" / f"harvard_ascii_{tic}.txt",
            timeout=30,
        )
        fetch(
            f"https://simbad.u-strasbg.fr/simbad/sim-id?Ident=Gaia+DR3+{s['gaia_dr4']}&output.format=ASCII",
            CACHE / "simbad" / f"ustrasbg_{tic}.txt",
            timeout=30,
        )

    tables = [
        (
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/MNRAS/520/2386/extrap&-out.max=unlimited",
            "rowan_extrap_full.tsv",
        ),
        (
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/MNRAS/527/3995/targets&-out.max=unlimited",
            "kostov2024_targets_full.tsv",
        ),
        (
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJS/254/10/table2&-out.max=unlimited",
            "wuma_latkovic_full.tsv",
        ),
        (
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/357/tboasb1&-out.max=5",
            "dr3_sb1_probe.tsv",
        ),
        (
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/MNRAS/455/4136/table2&-out.max=unlimited",
            "kep_etv_t2_full2.tsv",
        ),
    ]
    for url, name in tables:
        dest = CACHE / "vizier" / name
        fetch(url, dest, timeout=90)
        grep_file(dest)

    for s in STARS:
        url = (
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/357/tboasb1&Source="
            + s["gaia_dr4"]
            + "&-out.max=5"
        )
        dest = CACHE / "vizier" / f"h_sb1_{s['tic']}.tsv"
        fetch(url, dest, timeout=40)

    papers = [
        ("https://articles.adsabs.harvard.edu/pdf/2015CoSka..45...28K", "kjurkchieva2015.pdf"),
        ("https://arxiv.org/html/2308.07148", "rowan2023b.html"),
    ]
    for url, name in papers:
        dest = CACHE / "pages" / name
        fetch(url, dest, timeout=50)
        if dest.suffix in {".html", ".txt"}:
            grep_file(dest)

    ads('full:"V1175 Her" OR abs:"V1175 Her"', "name_v1175b")
    ads('full:"NN Lyn" OR abs:"NN Lyn"', "name_nnlynb")
    ads('full:"V1175 Herculis"', "name_v1175c")
    ads('abs:"NSVS 1776195"', "name_nsvs_abs")
    ads('full:"TYC 1518-913"', "tyc_258b")
    print("done last", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
