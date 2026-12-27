"""Retry SIMBAD for the 100 long-eclipse stars. Short stdout."""
from __future__ import annotations

import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "long_eclipses"
CSV_IN = Path(__file__).resolve().parents[3] / "teams" / "claude" / "chat2" / "long_eclipses.csv"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def load_pos() -> dict[str, tuple[float, float]]:
    out = {}
    for path in sorted((CACHE / "gaia").glob("pos_*.json")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if not text.lstrip().startswith("{"):
            continue
        for row in json.loads(text).get("data", []):
            out[str(row[0])] = (float(row[1]), float(row[2]))
    return out


def fetch(url: str, dest: Path, timeout: int = 25) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        return True
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        return False


def tap(sql: str, dest: Path) -> bool:
    data = urllib.parse.urlencode(
        {"request": "doQuery", "lang": "adql", "format": "json", "query": sql}
    ).encode()
    for url in (
        "https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
        "http://simbad.u-strasbg.fr/simbad/sim-tap/sync",
    ):
        try:
            req = urllib.request.Request(url, data=data, method="POST", headers=UA)
            with urllib.request.urlopen(req, timeout=40) as resp:
                dest.write_bytes(resp.read())
            return True
        except Exception as exc:  # noqa: BLE001
            dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
    return False


def main() -> None:
    stars = list(csv.DictReader(CSV_IN.open(encoding="utf-8")))
    pos = load_pos()
    # probe endpoints on first star
    gid0 = stars[0]["gaia_dr4"]
    ra, dec = pos[gid0]
    probes = {
        "probe_cds_coo.html": f"https://simbad.cds.unistra.fr/simbad/sim-coo?Coord={ra}+{dec}&Radius=30&Radius.unit=arcsec",
        "probe_strasbg_coo.html": f"http://simbad.u-strasbg.fr/simbad/sim-coo?Coord={ra}+{dec}&Radius=30&Radius.unit=arcsec",
        "probe_harvard_coo.html": f"https://simbad.harvard.edu/simbad/sim-coo?Coord={ra}+{dec}&Radius=30&Radius.unit=arcsec",
        "probe_sesame.txt": f"https://cds.unistra.fr/cgi-bin/nph-sesame/-oxp/SNV?Gaia%20DR3%20{gid0}",
    }
    for name, url in probes.items():
        ok = fetch(url, CACHE / "simbad" / name, timeout=25)
        print("probe", name, "ok" if ok else "fail", (CACHE / "simbad" / name).stat().st_size, flush=True)

    dest = CACHE / "simbad" / "probe_tap.json"
    ok = tap(
        "SELECT TOP 3 main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), "
        f"CIRCLE('ICRS', {ra}, {dec}, 0.01))=1",
        dest,
    )
    print("probe tap", "ok" if ok else "fail", dest.stat().st_size, flush=True)

    # If TAP works, query all stars in batches of 3
    probe_text = dest.read_text(encoding="utf-8", errors="replace")
    if probe_text.lstrip().startswith("{") or probe_text.lstrip().startswith("<"):
        ids = [s["gaia_dr4"] for s in stars]
        ok_n = fail_n = 0
        for i in range(0, len(ids), 3):
            batch = ids[i : i + 3]
            clauses = []
            for gid in batch:
                r, d = pos[gid]
                clauses.append(
                    "CONTAINS(POINT('ICRS', ra, dec), "
                    f"CIRCLE('ICRS', {r}, {d}, 0.008333))=1"
                )
            sql = (
                "SELECT main_id, ra, dec, otype, ids FROM basic WHERE "
                + " OR ".join(clauses)
            )
            out = CACHE / "simbad" / f"tap_{i//3:03d}.json"
            if tap(sql, out):
                ok_n += 1
            else:
                fail_n += 1
            if (i // 3) % 10 == 0:
                print("tap batch", i // 3, "ok", ok_n, "fail", fail_n, flush=True)
            time.sleep(0.2)
        print("tap done ok", ok_n, "fail", fail_n, flush=True)
    else:
        print("tap unusable", probe_text[:80], flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
