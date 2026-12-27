"""Fill remaining Gaia DR4 EB, SIMBAD, and paper greps. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "new_hidden"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
NEEDLES = [
    "373241833",
    "351246771",
    "22042280",
    "152177726",
    "79180548",
    "380393525",
    "130734172",
    "92628769",
    "376904498",
    "3294261566964506112",
    "6442511009119203200",
    "4604028263537352704",
    "5383865857727257856",
    "6478833650620523904",
    "5804891636211140224",
    "6157974270482214016",
    "6781133240123828608",
    "2579446685260933248",
    "V1514 Her",
    "V 1514 Her",
]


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
    dest = CACHE / "gaia" / f"{name}.json"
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
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", flush=True)


def grep_file(path: Path) -> None:
    if not path.exists():
        print("GREP", path.name, "missing", flush=True)
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = [n for n in NEEDLES if n in text]
    print("GREP", path.name, "hits", ",".join(hits) if hits else "none", "bytes", path.stat().st_size, flush=True)


def main() -> None:
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        "WHERE source_id = 5383865857727257856",
        "dr4_eb_152",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr3.nss_acceleration_astro "
        "WHERE source_id IN (3294261566964506112,6442511009119203200,4604028263537352704,"
        "5383865857727257856,6478833650620523904,5804891636211140224,"
        "6157974270482214016,6781133240123828608,2579446685260933248)",
        "dr3_acc_all",
    )
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
        "WHERE source_id = 5383865857727257856",
        "dr4_src_152",
    )

    for tic in [
        "373241833",
        "351246771",
        "22042280",
        "152177726",
        "79180548",
        "380393525",
        "130734172",
        "92628769",
        "376904498",
    ]:
        fetch(
            "https://simbad.u-strasbg.fr/simbad/sim-id?Ident="
            + urllib.parse.quote(f"TIC {tic}")
            + "&output.format=ASCII",
            CACHE / "simbad" / f"strasbg_tic_{tic}.txt",
            timeout=25,
        )
        time.sleep(0.3)

    papers = [
        "https://arxiv.org/html/2612.03650",
        "https://arxiv.org/html/2612.07386",
        "https://arxiv.org/html/2612.04293",
        "https://arxiv.org/html/2612.32025",
    ]
    for url in papers:
        name = url.rsplit("/", 1)[-1] + ".html"
        dest = CACHE / "pages" / name
        fetch(url, dest, timeout=60)
        grep_file(dest)

    # SuperWASP / ASAS catalogues
    stars = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))
    # stars.json may lack 3 stars; use stars2
    stars2 = json.loads((CACHE / "stars2.json").read_text(encoding="utf-8"))
    for s in stars2:
        ra, dec = s["ra"], s["dec"]
        cone = f"-c={ra}%20{dec}&-c.rs=20"
        for key, source in (
            ("swasp", "J/A+A/520/A10"),
            ("asas", "II/264/asas3"),
            ("ztfvar", "J/ApJS/249/18/table2"),
        ):
            fetch(
                f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source={source}&{cone}&-out.max=10",
                CACHE / "vizier" / f"{key}_{s['tic']}.tsv",
                timeout=35,
            )
            time.sleep(0.15)

    print("done gaps", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
