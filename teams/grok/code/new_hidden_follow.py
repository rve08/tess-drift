"""Fill 29-grok-a gaps: TIC, Gaia, cones, ADS names. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "new_hidden"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TICS = [
    "373241833",
    "351246771",
    "22042280",
    "152177726",
    "79180548",
    "380393525",
    "130734172",
    "92628769",
    "376904498",
]


def fetch(url: str, dest: Path, timeout: int = 40) -> bool:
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
    for attempt in range(4):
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


def ads(q: str, name: str, rows: int = 12) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    dest = CACHE / "ads" / f"{name}.json"
    if dest.exists() and dest.stat().st_size > 40 and "error" not in dest.read_text(encoding="utf-8", errors="replace")[:80]:
        print("ADS", name, "skip", flush=True)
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


def parse_exofop(path: Path) -> dict[str, str]:
    rec: dict[str, str] = {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return rec
    if isinstance(payload, list) and payload:
        payload = payload[0]
    if not isinstance(payload, dict):
        return rec
    coords = payload.get("coordinates") or {}
    basic = payload.get("basic_info") or {}
    rec["ra"] = str(coords.get("ra") or "")
    rec["dec"] = str(coords.get("dec") or "")
    names = str(basic.get("star_names") or "")
    rec["names"] = names
    m = re.search(r"Gaia DR3 (\d+)", names)
    if m:
        rec["gaia"] = m.group(1)
    return rec


def parse_tic(path: Path) -> dict[str, str]:
    rec: dict[str, str] = {}
    if not path.exists():
        return rec
    text = path.read_text(encoding="utf-8", errors="replace")
    rows = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    header = None
    data = None
    for ln in rows:
        if ln.startswith("---") or set(ln) <= {"-", "\t", " "}:
            continue
        cols = [c.strip() for c in ln.split("\t")]
        if header is None:
            header = cols
            continue
        if cols and (cols[0].isdigit() or (len(cols) > 1 and cols[1].isdigit())):
            data = cols
            break
    if not header or not data:
        return rec
    cols = {header[i]: data[i] if i < len(data) else "" for i in range(len(header))}
    rec["ra"] = cols.get("RAJ2000") or cols.get("_RAJ2000") or ""
    rec["dec"] = cols.get("DEJ2000") or cols.get("_DEJ2000") or ""
    rec["gaia"] = cols.get("GAIA") or ""
    rec["twomass"] = cols.get("TWOMASS") or ""
    return rec


def vsx_name(tic: str) -> str:
    path = CACHE / "vizier" / f"vsx_{tic}.tsv"
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    for ln in lines:
        if ln.startswith("OID") or ln.startswith("---") or ln.startswith("\t") or "deg" in ln[:20]:
            continue
        parts = ln.split("\t")
        if len(parts) > 2:
            return parts[1].strip()
    return ""


def main() -> None:
    stars = []
    for tic in TICS:
        fetch(
            f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json",
            CACHE / "exofop" / f"tic{tic}.json",
            timeout=45,
        )
        fetch(
            f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=IV/39/tic82&TIC={tic}&-out.max=5",
            CACHE / "vizier" / f"tic2_{tic}.tsv",
            timeout=35,
        )
        rec = {"tic": tic}
        rec.update(parse_tic(CACHE / "vizier" / f"tic2_{tic}.tsv"))
        exo = parse_exofop(CACHE / "exofop" / f"tic{tic}.json")
        rec["ra"] = rec.get("ra") or exo.get("ra") or ""
        rec["dec"] = rec.get("dec") or exo.get("dec") or ""
        rec["gaia"] = exo.get("gaia") or rec.get("gaia") or ""
        rec["names"] = exo.get("names") or ""
        rec["vsx"] = vsx_name(tic)
        stars.append(rec)
        print("STAR", tic, rec.get("ra"), rec.get("dec"), rec.get("gaia"), rec.get("vsx"), flush=True)

    (CACHE / "stars2.json").write_text(json.dumps(stars, indent=2), encoding="utf-8")
    gaia_ids = [s["gaia"] for s in stars if s.get("gaia") and s["gaia"].isdigit() and len(s["gaia"]) > 10]
    print("gaia ids", len(gaia_ids), flush=True)
    for i in range(0, len(gaia_ids), 3):
        batch = gaia_ids[i : i + 3]
        ids = ",".join(batch)
        n = i // 3
        tap(
            "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, non_single_star, radial_velocity, phot_variable_flag "
            f"FROM gaiadr3.gaia_source WHERE source_id IN ({ids})",
            f"dr3_src_{n}",
        )
        tap(
            f"SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({ids})",
            f"dr3_nss_{n}",
        )
        tap(
            f"SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary WHERE source_id IN ({ids})",
            f"dr3_eb_{n}",
        )
        tap(
            f"SELECT source_id, best_class_name FROM gaiadr3.vari_classifier_result WHERE source_id IN ({ids})",
            f"dr3_class_{n}",
        )
        tap(
            f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id IN ({ids})",
            f"dr4_src_{n}",
        )
        tap(
            "SELECT source_id, solution_type, period, eccentricity, inclination "
            f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})",
            f"dr4_nss_{n}",
        )
        tap(
            f"SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({ids})",
            f"dr4_eb_{n}",
        )
        tap(
            f"SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro WHERE source_id IN ({ids})",
            f"dr4_acc_{n}",
        )
        tap(
            f"SELECT source_id, nss_solution_type FROM gaiadr3.nss_non_linear_spectro WHERE source_id IN ({ids})",
            f"dr3_nls_{n}",
        )
        tap(
            f"SELECT source_id, solution_type FROM gaiadr4.nss_non_linear_spectro WHERE source_id IN ({ids})",
            f"dr4_nls_{n}",
        )
        tap(
            f"SELECT source_id, nss_solution_type FROM gaiadr3.nss_acceleration_astro WHERE source_id IN ({ids})",
            f"dr3_acc_{n}",
        )

    for s in stars:
        tic = s["tic"]
        ra, dec, gaia = s.get("ra") or "", s.get("dec") or "", s.get("gaia") or ""
        if ra and dec:
            cone = f"-c={ra}%20{dec}&-c.rs=30"
            for key, source in (
                ("vsx", "B/vsx/vsx"),
                ("asassn", "II/366/catv2021"),
                ("gcvs", "B/gcvs/gcvs_cat"),
                ("wds", "B/wds/wds"),
                ("sb9", "B/sb9/main"),
                ("atlas", "J/AJ/156/241/table4"),
                ("dr3eb", "I/358/veb"),
            ):
                fetch(
                    f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source={source}&{cone}&-out.max=20",
                    CACHE / "vizier" / f"{key}_{tic}.tsv",
                    timeout=35,
                )
        if gaia:
            fetch(
                f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/357/tbosb1&Source={gaia}&-out.max=10",
                CACHE / "vizier" / f"sb1_{tic}.tsv",
                timeout=35,
            )
            ads(f'full:"{gaia}" OR abs:"{gaia}"', f"gaia_{tic}")
        name = vsx_name(tic) or s.get("vsx") or ""
        queries = [f'abs:"TIC {tic}" OR title:"TIC {tic}" OR full:"TIC {tic}"']
        if name:
            queries.append(f'abs:"{name}" OR title:"{name}" OR full:"{name}"')
        if s.get("names"):
            for token in s["names"].split(","):
                token = token.strip()
                if token.startswith(("TYC ", "2MASS ", "HD ")):
                    queries.append(f'abs:"{token}" OR title:"{token}" OR full:"{token}"')
        for i, q in enumerate(queries):
            ads(q, f"name_{tic}_{i}")
        fetch(
            "https://arxiv.org/search/?"
            + urllib.parse.urlencode({"query": f"TIC {tic}", "searchtype": "all", "source": "header"}),
            CACHE / "arxiv" / f"html_tic_{tic}.html",
            timeout=35,
        )
        if name:
            fetch(
                "https://arxiv.org/search/?"
                + urllib.parse.urlencode({"query": name, "searchtype": "all", "source": "header"}),
                CACHE / "arxiv" / f"html_name_{tic}.html",
                timeout=35,
            )
    print("done follow", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
