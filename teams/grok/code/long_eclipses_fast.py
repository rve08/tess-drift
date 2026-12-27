"""Finish 19-grok-b lookups. Short stdout. ADS_TOKEN never printed."""
from __future__ import annotations

import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "long_eclipses"
CSV_IN = Path(__file__).resolve().parents[3] / "teams" / "claude" / "chat2" / "long_eclipses.csv"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
VIZIER = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
IDIA = "https://vizier.idia.ac.za/viz-bin/asu-tsv"


def good_file(path: Path) -> bool:
    if not path.exists() or path.stat().st_size < 40:
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    return not text.startswith(("HTTPError", "URLError", "Timeout", "timeout", "OSError"))


def fetch(url: str, dest: Path, timeout: int = 35) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if good_file(dest) and dest.stat().st_size > 80:
        return True
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        return True
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        return False


def tap(sql: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 40 and dest.read_text(encoding="utf-8", errors="replace").lstrip().startswith("{"):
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
            return True
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    return False


def load_stars() -> list[dict]:
    with CSV_IN.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def retry_positions(stars: list[dict]) -> None:
    ids = [s["gaia_dr4"] for s in stars]
    batches = [ids[i : i + 3] for i in range(0, len(ids), 3)]
    missing = []
    for i, batch in enumerate(batches):
        path = CACHE / "gaia" / f"pos_{i:03d}.json"
        if not (path.exists() and path.read_text(encoding="utf-8", errors="replace").lstrip().startswith("{")):
            missing.append((i, batch, path))
    print("position retries", len(missing), flush=True)
    for i, batch, path in missing:
        sql = (
            "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
            f"WHERE source_id IN ({','.join(batch)})"
        )
        ok = tap(sql, path)
        print("pos retry", i, "ok" if ok else "fail", flush=True)


def load_positions() -> dict[str, tuple[float, float, float]]:
    out: dict[str, tuple[float, float, float]] = {}
    for path in sorted((CACHE / "gaia").glob("pos_*.json")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if not text.lstrip().startswith("{"):
            continue
        for row in json.loads(text).get("data", []):
            out[str(row[0])] = (float(row[1]), float(row[2]), float(row[3]) if row[3] is not None else float("nan"))
    return out


def cone_one(url: str, dest: Path) -> str:
    if fetch(url, dest, timeout=35):
        return "ok"
    alt = url.replace("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", IDIA)
    if alt != url and fetch(alt, dest, timeout=35):
        return "ok"
    return "fail"


def cones(stars: list[dict], pos: dict[str, tuple[float, float, float]]) -> None:
    sources = [
        ("vsx", "B/vsx/vsx"),
        ("asassn", "II/366/catv2021"),
        ("atlas", "J/AJ/156/241/table4"),
        ("gcvs", "B/gcvs/gcvs_cat"),
        ("dr3eb", "I/358/veb"),
    ]
    jobs = []
    for star in stars:
        gid = star["gaia_dr4"]
        if gid not in pos:
            continue
        ra, dec, _ = pos[gid]
        for key, source in sources:
            dest = CACHE / "vizier" / f"{key}_{gid}.tsv"
            if good_file(dest) and dest.stat().st_size > 80:
                continue
            url = f"{VIZIER}?-source={source}&-c={ra}%20{dec}&-c.rs=30&-out.max=20"
            jobs.append((url, dest))
    print("vizier remaining", len(jobs), flush=True)
    ok = fail = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(cone_one, url, dest): dest for url, dest in jobs}
        done = 0
        for fut in as_completed(futs):
            done += 1
            if fut.result() == "ok":
                ok += 1
            else:
                fail += 1
            if done % 40 == 0 or done == len(jobs):
                print("vizier", done, "/", len(jobs), "ok", ok, "fail", fail, flush=True)


def simbad(stars: list[dict], pos: dict[str, tuple[float, float, float]]) -> None:
    jobs = []
    for star in stars:
        gid = star["gaia_dr4"]
        dest = CACHE / "simbad" / f"{gid}.html"
        if good_file(dest) and dest.stat().st_size > 200:
            continue
        if gid not in pos:
            continue
        ra, dec, _ = pos[gid]
        jobs.append((gid, ra, dec, dest))
    print("simbad remaining", len(jobs), flush=True)
    ok = fail = 0

    def one(item: tuple[str, float, float, Path]) -> str:
        gid, ra, dec, dest = item
        urls = [
            f"https://simbad.cds.unistra.fr/simbad/sim-coo?Coord={ra}%20{dec}&Radius=30&Radius.unit=arcsec&submit=submit%20query",
            f"https://simbad.u-strasbg.fr/simbad/sim-coo?Coord={ra}%20{dec}&Radius=30&Radius.unit=arcsec&submit=submit%20query",
            f"https://simbad.harvard.edu/simbad/sim-coo?Coord={ra}%20{dec}&Radius=30&Radius.unit=arcsec&submit=submit%20query",
        ]
        for url in urls:
            if fetch(url, dest, timeout=12):
                text = dest.read_text(encoding="utf-8", errors="replace")
                if "SIMBAD" in text or "Identifier" in text or "No astronomical" in text or "no object" in text.lower():
                    return "ok"
        sql = (
            "SELECT TOP 5 main_id, otype, ra, dec FROM basic "
            f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, 0.008333))=1"
        )
        tap_dest = CACHE / "simbad" / f"{gid}.json"
        data = urllib.parse.urlencode(
            {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
        ).encode()
        for host in (
            "https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
            "https://simbad.u-strasbg.fr/simbad/sim-tap/sync",
        ):
            try:
                req = urllib.request.Request(host, data=data, method="POST")
                with urllib.request.urlopen(req, timeout=12) as resp:
                    tap_dest.write_bytes(resp.read())
                dest.write_text("TAP " + tap_dest.read_text(encoding="utf-8", errors="replace")[:4000], encoding="utf-8")
                return "ok"
            except Exception as exc:  # noqa: BLE001
                dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        return "fail"

    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(one, item) for item in jobs]
        done = 0
        for fut in as_completed(futs):
            done += 1
            if fut.result() == "ok":
                ok += 1
            else:
                fail += 1
            if done % 20 == 0 or done == len(jobs):
                print("simbad", done, "/", len(jobs), "ok", ok, "fail", fail, flush=True)


def ads_arxiv(stars: list[dict]) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    bright = sorted(stars, key=lambda r: float(r["G"]))[:25]
    print("ads arxiv brightest", len(bright), flush=True)
    for star in bright:
        gid = star["gaia_dr4"]
        dest = CACHE / "ads" / f"{gid}.json"
        queries = [f'full:"{gid}" OR abs:"{gid}" OR identifier:"{gid}"']
        if star.get("tic"):
            queries.append(
                f'full:"TIC {star["tic"]}" OR abs:"TIC {star["tic"]}" OR identifier:"TIC {star["tic"]}" OR full:"{star["tic"]}"'
            )
        if star.get("name"):
            queries.append(f'full:"{star["name"]}" OR abs:"{star["name"]}" OR object:"{star["name"]}"')
        q = " OR ".join(f"({item})" for item in queries)
        params = urllib.parse.urlencode(
            {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": 15, "start": 0}
        )
        rec: dict
        try:
            req = urllib.request.Request(
                "https://api.adsabs.harvard.edu/v1/search/query?" + params,
                headers={"Authorization": f"Bearer {token}"},
            )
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
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
        print("ADS", gid, rec.get("numFound"), rec.get("error"), flush=True)
        time.sleep(0.35)
        aq = f'all:"{gid}"'
        if star.get("tic"):
            aq += f' OR all:"{star["tic"]}"'
        if star.get("name"):
            aq += f' OR all:"{star["name"]}"'
        fetch(
            "https://export.arxiv.org/api/query?"
            + urllib.parse.urlencode({"search_query": aq, "start": 0, "max_results": 8}),
            CACHE / "arxiv" / f"{gid}.xml",
            timeout=40,
        )


def zenodo_scan(stars: list[dict]) -> None:
    files = list((CACHE / "zenodo").rglob("*.csv"))
    print("zenodo csv files", len(files), flush=True)
    hits = 0
    for star in stars:
        gid = star["gaia_dr4"]
        tic = star.get("tic") or ""
        found = []
        for path in files:
            text = path.read_text(encoding="utf-8", errors="replace")
            if gid in text or (tic and tic in text):
                found.append(path.name)
        if found:
            hits += 1
            print("zenodo hit", gid, tic, ",".join(found), flush=True)
    print("zenodo stars hit", hits, flush=True)


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    stars = load_stars()
    print("stars", len(stars), flush=True)
    retry_positions(stars)
    pos = load_positions()
    print("positions loaded", len(pos), flush=True)
    zenodo_scan(stars)
    cones(stars, pos)
    simbad(stars, pos)
    ads_arxiv(stars)
    print("done long eclipses fast", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
