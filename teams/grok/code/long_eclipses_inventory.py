"""Inventory opened 19-b cache files. No network."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "long_eclipses"
CSV_IN = Path(__file__).resolve().parents[3] / "teams" / "claude" / "chat2" / "long_eclipses.csv"


def load_stars():
    with CSV_IN.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_positions():
    out = {}
    for path in sorted((CACHE / "gaia").glob("pos_*.json")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if text.lstrip().startswith("{"):
            for row in json.loads(text).get("data", []):
                out[str(row[0])] = (float(row[1]), float(row[2]))
    return out


def fnum(value):
    value = (value or "").strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def sep_arcsec(ra1, dec1, ra2, dec2):
    dra = (ra1 - ra2) * math.cos(math.radians((dec1 + dec2) / 2.0))
    ddec = dec1 - dec2
    return 3600.0 * math.hypot(dra, ddec)


def parse_tsv(path: Path):
    if not path.exists():
        return "missing", []
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout", "timeout")):
        return "failed", []
    lines = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    if len(lines) < 3:
        return "opened", []
    header = lines[0].split("\t")
    rows = []
    for ln in lines[3:]:
        parts = ln.split("\t")
        if len(parts) < 2:
            continue
        rows.append({header[i]: parts[i].strip() if i < len(parts) else "" for i in range(len(header))})
    return "opened", rows


def closest(rows, ra, dec, ra_keys, dec_keys):
    best = None
    best_sep = 1e9
    for row in rows:
        raval = next((fnum(row.get(k, "")) for k in ra_keys if fnum(row.get(k, "")) is not None), None)
        decval = next((fnum(row.get(k, "")) for k in dec_keys if fnum(row.get(k, "")) is not None), None)
        if raval is None or decval is None:
            continue
        sep = sep_arcsec(ra, dec, raval, decval)
        if sep < best_sep:
            best_sep = sep
            best = dict(row)
            best["_sep"] = sep
    if best is None or best["_sep"] > 30:
        return None
    return best


def matches_long(period, lap, short):
    if period <= 2.0 or period <= 3.0 * short:
        return False
    for target in (lap, 2.0 * lap, 0.5 * lap):
        if target > 0 and abs(period - target) / target <= 0.10:
            return True
    return False


def main():
    stars = load_stars()
    pos = load_positions()
    counts = {k: 0 for k in ("vsx", "asassn", "atlas", "gcvs", "dr3eb")}
    hits = {k: 0 for k in counts}
    long_hits = []
    for star in stars:
        gid = star["gaia_dr4"]
        if gid not in pos:
            print("no pos", gid)
            continue
        ra, dec = pos[gid]
        lap = float(star["lap_d"])
        short = float(star["gaia_wrong_period_d"])
        specs = [
            ("vsx", ("RAJ2000",), ("DEJ2000",), "Period", "Name"),
            ("asassn", ("RAJ2000",), ("DEJ2000",), "Per", "ASASSN-V"),
            ("atlas", ("RAJ2000",), ("DEJ2000",), "ls-Pday", "ATOID"),
            ("gcvs", ("RAJ2000",), ("DEJ2000",), "Period", "GCVS"),
            ("dr3eb", ("RA_ICRS", "RAJ2000"), ("DE_ICRS", "DEJ2000"), "Freq", "Source"),
        ]
        for key, rak, deck, pcol, ncol in specs:
            status, rows = parse_tsv(CACHE / "vizier" / f"{key}_{gid}.tsv")
            if status == "opened":
                counts[key] += 1
            hit = closest(rows, ra, dec, rak, deck) if rows else None
            if not hit:
                continue
            hits[key] += 1
            if key == "dr3eb":
                freq = fnum(hit.get("Freq", ""))
                per = (1.0 / freq) if freq else None
            else:
                per = fnum(hit.get(pcol, ""))
            name = hit.get(ncol, "") or hit.get("Name", "")
            flag = ""
            if per and matches_long(per, lap, short):
                flag = " LONG"
                long_hits.append((gid, star.get("tic"), key, per, lap, short, name, hit["_sep"]))
            print(
                f"{key} {gid} tic={star.get('tic','')} {name} per={per} lap={lap} short={short} sep={hit['_sep']:.1f}{flag}"
            )
    print("opened", counts)
    print("hits", hits)
    print("long", len(long_hits))
    for item in long_hits:
        print("LONG", item)


if __name__ == "__main__":
    main()
