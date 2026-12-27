"""Novelty search for 19-grok-b. Short stdout. ADS_TOKEN never printed."""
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


def fetch(url: str, dest: Path, timeout: int = 50) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 80 and not dest.read_text(encoding="utf-8", errors="replace").startswith(("HTTPError", "URLError", "Timeout", "timeout")):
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


def positions(stars: list[dict]) -> None:
    ids = [s["gaia_dr4"] for s in stars]
    batches = [ids[i : i + 3] for i in range(0, len(ids), 3)]
    print("positions batches", len(batches), flush=True)

    def one(batch: list[str], n: int) -> str:
        sql = (
            "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
            f"WHERE source_id IN ({','.join(batch)})"
        )
        ok = tap(sql, CACHE / "gaia" / f"pos_{n:03d}.json")
        return f"{n}:{'ok' if ok else 'fail'}"

    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(one, batch, i) for i, batch in enumerate(batches)]
        done = 0
        for fut in as_completed(futs):
            done += 1
            if done % 10 == 0 or done == len(batches):
                print("positions", done, "/", len(batches), fut.result(), flush=True)


def load_positions() -> dict[str, tuple[float, float, float]]:
    out: dict[str, tuple[float, float, float]] = {}
    for path in sorted((CACHE / "gaia").glob("pos_*.json")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if not text.lstrip().startswith("{"):
            continue
        payload = json.loads(text)
        for row in payload.get("data", []):
            out[str(row[0])] = (float(row[1]), float(row[2]), float(row[3]) if row[3] is not None else float("nan"))
    return out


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
            url = f"{VIZIER}?-source={source}&-c={ra}%20{dec}&-c.rs=30&-out.max=20"
            jobs.append((url, CACHE / "vizier" / f"{key}_{gid}.tsv"))
        jobs.append(
            (
                f"https://simbad.cds.unistra.fr/simbad/sim-coo?Coord={ra}%20{dec}&Radius=30&Radius.unit=arcsec&submit=submit%20query",
                CACHE / "simbad" / f"cds_{gid}.html",
            )
        )
    print("cone jobs", len(jobs), flush=True)
    ok = fail = 0
    for i, (url, dest) in enumerate(jobs, 1):
        timeout = 20 if "simbad" in str(dest) else 40
        if fetch(url, dest, timeout=timeout):
            ok += 1
        else:
            fail += 1
        if i % 50 == 0 or i == len(jobs):
            print("cones", i, "/", len(jobs), "ok", ok, "fail", fail, flush=True)
        time.sleep(0.15)


def dr3_eb_tap(stars: list[dict], pos: dict[str, tuple[float, float, float]]) -> None:
    ids = [s["gaia_dr4"] for s in stars if s["gaia_dr4"] in pos]
    batches = [ids[i : i + 3] for i in range(0, len(ids), 3)]
    print("dr3 eb batches", len(batches), flush=True)

    def one(batch: list[str], n: int) -> str:
        sql = (
            "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
            f"WHERE source_id IN ({','.join(batch)})"
        )
        ok = tap(sql, CACHE / "gaia" / f"dr3eb_{n:03d}.json")
        return f"{n}:{'ok' if ok else 'fail'}"

    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(one, batch, i) for i, batch in enumerate(batches)]
        done = 0
        for fut in as_completed(futs):
            done += 1
            if done % 10 == 0 or done == len(batches):
                print("dr3eb", done, "/", len(batches), fut.result(), flush=True)


def zenodo() -> None:
    for rec in ("25597508", "25327250", "25226268"):
        dest = CACHE / "zenodo" / f"{rec}.json"
        fetch(f"https://zenodo.org/api/records/{rec}", dest, timeout=60)
        print("zenodo meta", rec, dest.stat().st_size if dest.exists() else 0, flush=True)
        if not dest.exists() or dest.stat().st_size < 50:
            continue
        try:
            meta = json.loads(dest.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print("zenodo meta", rec, "bad json", flush=True)
            continue
        files = meta.get("files") or []
        print("zenodo files", rec, len(files), flush=True)
        for item in files:
            name = item.get("key") or item.get("filename") or "file"
            link = (item.get("links") or {}).get("self") or item.get("links", {}).get("download")
            if not link:
                continue
            safe = "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in name)
            fetch(link, CACHE / "zenodo" / rec / safe, timeout=90)
            print("zenodo get", rec, safe, flush=True)


def ads_arxiv(stars: list[dict]) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    bright = sorted(stars, key=lambda r: float(r["G"]))[:25]
    print("ads arxiv brightest", len(bright), flush=True)
    for star in bright:
        gid = star["gaia_dr4"]
        queries = [f'full:"{gid}" OR abs:"{gid}"']
        if star.get("tic"):
            queries.append(f'full:"TIC {star["tic"]}" OR abs:"TIC {star["tic"]}" OR full:"{star["tic"]}"')
        if star.get("name"):
            queries.append(f'full:"{star["name"]}" OR abs:"{star["name"]}"')
        q = " OR ".join(f"({item})" for item in queries)
        params = urllib.parse.urlencode(
            {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": 10, "start": 0}
        )
        dest = CACHE / "ads" / f"{gid}.json"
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
        fetch(
            "https://export.arxiv.org/api/query?"
            + urllib.parse.urlencode({"search_query": aq, "start": 0, "max_results": 5}),
            CACHE / "arxiv" / f"{gid}.xml",
            timeout=40,
        )


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    stars = load_stars()
    print("stars", len(stars), flush=True)
    positions(stars)
    pos = load_positions()
    print("positions loaded", len(pos), flush=True)
    zenodo()
    dr3_eb_tap(stars, pos)
    cones(stars, pos)
    ads_arxiv(stars)
    print("done long eclipses search", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
