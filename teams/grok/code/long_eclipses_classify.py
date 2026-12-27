"""Classify 19-grok-b stars from opened cache files. No network."""
from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "long_eclipses"
CSV_IN = Path(__file__).resolve().parents[3] / "teams" / "claude" / "chat2" / "long_eclipses.csv"
OUT_CSV = ROOT / "long_eclipses_novelty.csv"


def load_stars() -> list[dict]:
    with CSV_IN.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_positions() -> dict[str, tuple[float, float]]:
    out: dict[str, tuple[float, float]] = {}
    for path in sorted((CACHE / "gaia").glob("pos_*.json")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if not text.lstrip().startswith("{"):
            continue
        for row in json.loads(text).get("data", []):
            out[str(row[0])] = (float(row[1]), float(row[2]))
    return out


def sep_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    dra = (ra1 - ra2) * math.cos(math.radians((dec1 + dec2) / 2.0))
    ddec = dec1 - dec2
    return 3600.0 * math.hypot(dra, ddec)


def parse_tsv(path: Path) -> tuple[str, list[dict]]:
    if not path.exists():
        return "missing", []
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout", "timeout")):
        return "failed", []
    if "Error=" in text and "#Table" not in text:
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


def fnum(value: str) -> float | None:
    value = (value or "").strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def matches_long(period: float, lap: float, short: float) -> bool:
    if period <= 2.0 or period <= 3.0 * short:
        return False
    for target in (lap, 2.0 * lap, 0.5 * lap):
        if target > 0 and abs(period - target) / target <= 0.10:
            return True
    return False


def closest(rows: list[dict], ra: float, dec: float, ra_keys: tuple[str, ...], dec_keys: tuple[str, ...]) -> dict | None:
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
            best["_sep"] = f"{sep:.2f}"
    if best is None or float(best["_sep"]) > 30.0:
        return None
    return best


def zenodo_hits(stars: list[dict]) -> dict[str, list[str]]:
    hits: dict[str, list[str]] = {s["gaia_dr4"]: [] for s in stars}
    files = [
        CACHE / "zenodo" / "25597508" / "triples_catalog.csv",
        CACHE / "zenodo" / "25327250" / "gaia_dr4_compact_triple_candidates_catalog_v2.0.0.csv",
        CACHE / "zenodo" / "25226268" / "ephemerides.csv",
        CACHE / "zenodo" / "25226268" / "already_published.csv",
    ]
    tables = []
    for path in files:
        if path.exists() and path.stat().st_size > 20:
            with path.open(encoding="utf-8", errors="replace") as fh:
                tables.append((path.name, list(csv.DictReader(fh))))
    for star in stars:
        gid = star["gaia_dr4"]
        tic = star.get("tic") or ""
        for name, rows in tables:
            for row in rows:
                blob = " ".join(str(v) for v in row.values())
                if gid in blob or (tic and tic in blob):
                    period = (
                        row.get("P_in_d")
                        or row.get("P_eb_days")
                        or row.get("period_d")
                        or row.get("period")
                        or ""
                    )
                    hits[gid].append(f"{name} period={period}")
                    break
    return hits


def dr3_tap_period(gid: str) -> float | None:
    for path in (CACHE / "gaia").glob("dr3eb_*.json"):
        text = path.read_text(encoding="utf-8", errors="replace")
        if not text.lstrip().startswith("{"):
            continue
        for row in json.loads(text).get("data", []):
            if str(row[0]) == gid and row[1]:
                return 1.0 / float(row[1])
    return None


def simbad_status(gid: str) -> tuple[str, str]:
    path = CACHE / "simbad" / f"{gid}.html"
    if not path.exists():
        return "missing", ""
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout", "timeout")):
        return "failed", text.splitlines()[0][:80]
    if "No astronomical object found" in text or "no object found" in text.lower():
        return "opened", ""
    m = re.search(r"Identifier[^<]*</[^>]+>\s*<[^>]+>([^<]+)", text)
    otype = ""
    if "otype" in text.lower() or "Variable" in text or "EB" in text:
        otype = "listed"
    name = m.group(1).strip() if m else "opened"
    return "opened", f"{name} {otype}".strip()


def main() -> None:
    stars = load_stars()
    pos = load_positions()
    zhits = zenodo_hits(stars)
    lookup = {k: 0 for k in ("vsx", "asassn", "atlas", "gcvs", "dr3eb", "simbad", "zenodo")}
    rows_out = []
    for star in stars:
        gid = star["gaia_dr4"]
        lap = float(star["lap_d"])
        short = float(star["gaia_wrong_period_d"]) if star.get("gaia_wrong_period_d") else 0.0
        ra, dec = pos.get(gid, (None, None))
        evidence = []
        periods = []
        variable = False
        long_hit = None

        if ra is not None:
            status, rows = parse_tsv(CACHE / "vizier" / f"vsx_{gid}.tsv")
            if status == "opened":
                lookup["vsx"] += 1
                hit = closest(rows, ra, dec, ("RAJ2000",), ("DEJ2000",))
                if hit:
                    variable = True
                    per = fnum(hit.get("Period", ""))
                    evidence.append(f"VSX {hit.get('Name','')} type={hit.get('Type','')} period={hit.get('Period','')} sep={hit['_sep']}")
                    if per:
                        periods.append(("VSX", per, hit.get("Name", "")))
            status, rows = parse_tsv(CACHE / "vizier" / f"asassn_{gid}.tsv")
            if status == "opened":
                lookup["asassn"] += 1
                hit = closest(rows, ra, dec, ("RAJ2000",), ("DEJ2000",))
                if hit:
                    variable = True
                    per = fnum(hit.get("Per", ""))
                    evidence.append(f"ASAS-SN {hit.get('ASASSN-V','')} type={hit.get('Type','')} period={hit.get('Per','')} sep={hit['_sep']}")
                    if per:
                        periods.append(("ASAS-SN", per, hit.get("ASASSN-V", "")))
            status, rows = parse_tsv(CACHE / "vizier" / f"atlas_{gid}.tsv")
            if status == "opened":
                lookup["atlas"] += 1
                hit = closest(rows, ra, dec, ("RAJ2000",), ("DEJ2000",))
                if hit:
                    variable = True
                    per = fnum(hit.get("ls-Pday", "")) or fnum(hit.get("fp-lngfitper", ""))
                    evidence.append(f"ATLAS {hit.get('ATOID','')} class={hit.get('Class','')} ls-Pday={hit.get('ls-Pday','')} sep={hit['_sep']}")
                    if per:
                        periods.append(("ATLAS", per, hit.get("ATOID", "")))
            status, rows = parse_tsv(CACHE / "vizier" / f"gcvs_{gid}.tsv")
            if status == "opened":
                lookup["gcvs"] += 1
                hit = closest(rows, ra, dec, ("RAJ2000",), ("DEJ2000",))
                if hit:
                    variable = True
                    per = fnum(hit.get("Period", ""))
                    evidence.append(f"GCVS {hit.get('GCVS','')} type={hit.get('VarType','')} period={hit.get('Period','')} sep={hit['_sep']}")
                    if per:
                        periods.append(("GCVS", per, hit.get("GCVS", "")))
            status, rows = parse_tsv(CACHE / "vizier" / f"dr3eb_{gid}.tsv")
            if status == "opened":
                lookup["dr3eb"] += 1
                hit = closest(rows, ra, dec, ("RA_ICRS", "RAJ2000"), ("DE_ICRS", "DEJ2000"))
                tap_per = dr3_tap_period(gid)
                if hit or tap_per:
                    variable = True
                    freq = fnum((hit or {}).get("Freq", ""))
                    per = (1.0 / freq) if freq else tap_per
                    evidence.append(f"Gaia DR3 EB period={per} sep={(hit or {}).get('_sep','tap')}")
                    if per:
                        periods.append(("GaiaDR3EB", per, gid))

        sim_status, sim_note = simbad_status(gid)
        if sim_status == "opened":
            lookup["simbad"] += 1
            if sim_note:
                evidence.append("SIMBAD " + sim_note)
                variable = True
        if zhits[gid]:
            lookup["zenodo"] += 1
            variable = True
            for item in zhits[gid]:
                evidence.append("Zenodo " + item)
                m = re.search(r"period=([0-9.]+)", item)
                if m:
                    periods.append(("Zenodo", float(m.group(1)), item))

        ads_path = CACHE / "ads" / f"{gid}.json"
        if ads_path.exists():
            rec = json.loads(ads_path.read_text(encoding="utf-8"))
            if rec.get("numFound"):
                evidence.append(f"ADS hits={rec.get('numFound')}")

        for source, per, name in periods:
            if matches_long(per, lap, short):
                long_hit = (source, per, name)
                break

        if long_hit:
            label = "KNOWN WITH THE LONG PERIOD"
            page = f"{long_hit[0]} {long_hit[2]}"
            period = f"{long_hit[1]:.6g}"
        elif periods:
            label = "KNOWN WITH A WRONG PERIOD"
            page = f"{periods[0][0]} {periods[0][2]}"
            period = f"{periods[0][1]:.6g}"
        elif variable:
            label = "KNOWN AS VARIABLE ONLY"
            page = evidence[0] if evidence else ""
            period = ""
        else:
            label = "NOT FOUND"
            page = ""
            period = ""

        rows_out.append(
            {
                "gaia_dr4": gid,
                "tic": star.get("tic", ""),
                "name": star.get("name", ""),
                "G": star.get("G", ""),
                "lap_d": star.get("lap_d", ""),
                "short_d": star.get("gaia_wrong_period_d", ""),
                "label": label,
                "page": page,
                "period_d": period,
                "evidence": " | ".join(evidence),
            }
        )

    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows_out[0].keys()))
        writer.writeheader()
        writer.writerows(rows_out)

    n_long = sum(1 for r in rows_out if r["label"] == "KNOWN WITH THE LONG PERIOD")
    print("stars", len(rows_out))
    print("nobody_lists_long", len(rows_out) - n_long)
    print("long", n_long)
    for key, val in lookup.items():
        print("lookup", key, val)
    from collections import Counter

    print(Counter(r["label"] for r in rows_out))


if __name__ == "__main__":
    main()
