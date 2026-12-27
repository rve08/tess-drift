"""Label the 100 long-eclipse stars from opened cache. Short stdout."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "long_eclipses"
CSV_IN = Path(__file__).resolve().parents[3] / "teams" / "claude" / "chat2" / "long_eclipses.csv"
OUT_CSV = ROOT / "long_eclipses_novelty.csv"


def load_pos():
    out = {}
    for path in sorted((CACHE / "gaia").glob("pos_*.json")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if text.lstrip().startswith("{"):
            for row in json.loads(text).get("data", []):
                out[str(row[0])] = (float(row[1]), float(row[2]), float(row[3]))
    return out


def tsv_rows(path: Path):
    if not path.exists():
        return "missing", []
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout", "timed out")):
        return "fail", []
    lines = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    header = None
    rows = []
    for ln in lines:
        if ln.startswith("---") or set(ln) <= {"-", "\t", " "}:
            continue
        cols = [c.strip() for c in ln.split("\t")]
        if header is None:
            header = cols
            continue
        if cols and cols[0] in {"deg", "d", "mag"}:
            continue
        rec = dict(zip(header, cols))
        rows.append(rec)
    return "ok", rows


def fnum(val):
    if val is None:
        return None
    s = str(val).strip()
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def matches_long(period, lap, short):
    if period is None or lap is None or short is None:
        return False
    if period <= 2.0 or period <= 3.0 * short:
        return False
    for target in (lap, 2.0 * lap, 0.5 * lap):
        if target > 0 and abs(period - target) / target <= 0.10:
            return True
    return False


def nearest(rows, ra, dec, rakey="RAJ2000", deckey="DEJ2000"):
    best = None
    best_sep = 1e9
    for row in rows:
        r = fnum(row.get(rakey) or row.get("_RAJ2000") or row.get("RA_ICRS"))
        d = fnum(row.get(deckey) or row.get("_DEJ2000") or row.get("DE_ICRS"))
        if r is None or d is None:
            continue
        dra = (r - ra) * math.cos(math.radians((d + dec) / 2.0))
        sep = 3600.0 * math.hypot(dra, d - dec)
        if sep < best_sep:
            best_sep = sep
            best = row
    return best, best_sep


def gaia_eb(prefix: str):
    out = {}
    opened = 0
    failed = 0
    for path in sorted((CACHE / "gaia").glob(f"{prefix}_*.json")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if not text.lstrip().startswith("{"):
            failed += 1
            continue
        opened += 1
        for row in json.loads(text).get("data", []):
            freq = row[1]
            if freq:
                out[str(row[0])] = 1.0 / float(freq)
    return out, opened, failed


def zenodo_hits(stars):
    ids = {s["gaia_dr4"]: s for s in stars}
    tics = {s["tic"]: s for s in stars if s["tic"]}
    hits = {s["gaia_dr4"]: [] for s in stars}

    def add(gid, source, period, extra):
        if gid in hits:
            hits[gid].append((source, period, extra))

    path = CACHE / "zenodo" / "25597508" / "triples_catalog.csv"
    if path.exists():
        for row in csv.DictReader(path.open(encoding="utf-8")):
            gid = row.get("gaia_dr4_source_id", "").strip()
            add(gid, "Zenodo 25597508 triples_catalog", fnum(row.get("P_out_d")), f"P_in={row.get('P_in_d')}")
            add(gid, "Zenodo 25597508 triples_catalog P_in", fnum(row.get("P_in_d")), "inner")
    path = CACHE / "zenodo" / "25597508" / "ltte_all_fits.csv"
    if path.exists():
        for row in csv.DictReader(path.open(encoding="utf-8")):
            gid = row.get("gaia_dr4_source_id", "").strip()
            add(gid, "Zenodo 25597508 ltte_all_fits", fnum(row.get("P_out")), f"P_in={row.get('P_in')}")
    path = CACHE / "zenodo" / "25327250" / "gaia_dr4_compact_triple_candidates_catalog_v2.0.0.csv"
    if path.exists():
        for row in csv.DictReader(path.open(encoding="utf-8")):
            gid = row.get("source_id", "").strip()
            add(gid, "Zenodo 25327250 catalog", fnum(row.get("P_out_days")), f"P_eb={row.get('P_eb_days')}")
            add(gid, "Zenodo 25327250 catalog P_eb", fnum(row.get("P_eb_days")), "eb")
            add(gid, "Zenodo 25327250 catalog P_eb_gaia", fnum(row.get("P_eb_gaia_days")), "gaia_eb")
    path = CACHE / "zenodo" / "25226268" / "ephemerides.csv"
    if path.exists():
        for row in csv.DictReader(path.open(encoding="utf-8")):
            gid = row.get("gaia_dr4_source_id", "").strip()
            add(gid, "Zenodo 25226268 ephemerides", fnum(row.get("period_d")), row.get("tic"))
    path = CACHE / "zenodo" / "25226268" / "already_published.csv"
    if path.exists():
        for row in csv.DictReader(path.open(encoding="utf-8")):
            tic = row.get("tic", "").strip()
            if tic in tics:
                gid = tics[tic]["gaia_dr4"]
                add(gid, "Zenodo 25226268 already_published", fnum(row.get("period_d")), row.get("earlier_source"))
    return hits


def main() -> None:
    stars = list(csv.DictReader(CSV_IN.open(encoding="utf-8")))
    pos = load_pos()
    eb, eb_ok, eb_fail = gaia_eb("dr3eb")
    eb4, eb4_ok, eb4_fail = gaia_eb("dr4eb")
    zhits = zenodo_hits(stars)
    lookup = {k: 0 for k in ("vsx", "asassn", "atlas", "gcvs", "dr3eb", "simbad", "zenodo")}
    fail = {k: 0 for k in lookup}
    rows_out = []
    counts = {
        "KNOWN WITH THE LONG PERIOD": 0,
        "KNOWN WITH A WRONG PERIOD": 0,
        "KNOWN AS VARIABLE ONLY": 0,
        "NOT FOUND": 0,
    }

    for star in stars:
        gid = star["gaia_dr4"]
        lap = float(star["lap_d"])
        short = float(star["gaia_wrong_period_d"])
        ra, dec, gmag = pos[gid]
        evidence = []
        periods = []
        variable = False
        named = False

        for key, period_keys, name_keys, type_keys in (
            ("vsx", ("Period",), ("Name",), ("Type",)),
            ("asassn", ("Per",), ("ASASSN-V",), ("Type",)),
            ("atlas", ("fp-period", "fp-lngfitper"), ("ATOID",), ("Class",)),
            ("gcvs", ("Period",), ("GCVS", "VarName"), ("VarType",)),
            ("dr3eb", (), ("Source",), ()),
        ):
            path = CACHE / "vizier" / f"{key}_{gid}.tsv"
            status, rows = tsv_rows(path)
            if status == "ok":
                lookup[key] += 1
            else:
                fail[key] += 1
                continue
            if key == "dr3eb":
                # VizieR EB by cone; also TAP below
                row, sep = nearest(rows, ra, dec, "RA_ICRS", "DE_ICRS") if rows else (None, None)
                if row and (sep is None or sep <= 30):
                    variable = True
                    freq = fnum(row.get("Freq") or row.get("frequency"))
                    per = (1.0 / freq) if freq else None
                    evidence.append(f"Gaia DR3 VizieR EB period {per}")
                    if per:
                        periods.append(("Gaia DR3 VizieR I/358/veb", per))
                continue
            row, sep = nearest(rows, ra, dec)
            if not row or sep is None or sep > 10:
                continue
            nm = next((row.get(k) for k in name_keys if row.get(k)), "")
            typ = next((row.get(k) for k in type_keys if row.get(k)), "")
            if "Gaia DR3 " in nm:
                other = nm.split("Gaia DR3 ", 1)[1].strip()
                if other and other != gid:
                    continue
            if nm or typ:
                variable = True
                named = named or bool(nm)
            for pk in period_keys:
                per = fnum(row.get(pk))
                if per:
                    periods.append((f"{key} {nm} {typ}".strip(), per))
                    evidence.append(f"{key} {nm} {typ} period {per}")
                    break
            else:
                if nm or typ:
                    evidence.append(f"{key} {nm} {typ} no period")

        if gid in eb:
            lookup["dr3eb"] += 0  # TAP counted separately
            variable = True
            periods.append(("Gaia DR3 TAP vari_eclipsing_binary", eb[gid]))
            evidence.append(f"Gaia DR3 TAP EB period {eb[gid]:.6f}")
        if gid in eb4:
            variable = True
            periods.append(("Gaia DR4 TAP vari_eclipsing_binary", eb4[gid]))
            evidence.append(f"Gaia DR4 TAP EB period {eb4[gid]:.6f}")

        simbad_ok = False
        for cand in (
            CACHE / "simbad" / f"cds_{gid}.html",
            CACHE / "simbad" / f"{gid}.html",
        ):
            if cand.exists():
                text = cand.read_text(encoding="utf-8", errors="replace")
                if not text.startswith(("HTTPError", "URLError", "Timeout")):
                    simbad_ok = True
                    if "No astronomical object found" not in text and "Identifier not found" not in text:
                        if "otype" in text.lower() or "Basic data" in text or "V*" in text or "EB" in text:
                            variable = True
                            evidence.append("SIMBAD page opened")
        if simbad_ok:
            lookup["simbad"] += 1
        else:
            fail["simbad"] += 1

        lookup["zenodo"] += 1
        for source, per, extra in zhits[gid]:
            variable = True
            if per:
                periods.append((source, per))
                evidence.append(f"{source} period {per} {extra}")
            else:
                evidence.append(f"{source} {extra}")

        long_hits = [(src, per) for src, per in periods if matches_long(per, lap, short)]
        any_period = [(src, per) for src, per in periods if per]
        if long_hits:
            label = "KNOWN WITH THE LONG PERIOD"
            page, per = long_hits[0]
        elif any_period:
            label = "KNOWN WITH A WRONG PERIOD"
            page, per = any_period[0]
        elif variable or named:
            label = "KNOWN AS VARIABLE ONLY"
            page, per = (evidence[0] if evidence else "opened catalogue"), None
        else:
            label = "NOT FOUND"
            page, per = "opened catalogues", None
        counts[label] += 1
        rows_out.append(
            {
                "gaia_dr4": gid,
                "tic": star["tic"],
                "name": star["name"],
                "G": star["G"],
                "lap_d": star["lap_d"],
                "short_d": star["gaia_wrong_period_d"],
                "label": label,
                "page": page,
                "period_d": "" if per is None else f"{per:.6f}",
                "evidence": " | ".join(evidence)[:500],
            }
        )

    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_out[0]))
        w.writeheader()
        w.writerows(rows_out)

    nobody = counts["KNOWN WITH A WRONG PERIOD"] + counts["KNOWN AS VARIABLE ONLY"] + counts["NOT FOUND"]
    print("n", len(stars))
    print("nobody_lists_long", nobody)
    print("counts", counts)
    print("lookup", lookup)
    print("fail", fail)
    print("dr3eb_tap_batches_ok", eb_ok, "fail", eb_fail, "stars_with_eb", len(eb))
    print("dr4eb_tap_batches_ok", eb4_ok, "fail", eb4_fail, "stars_with_eb", len(eb4))
    print("wrote", OUT_CSV)


if __name__ == "__main__":
    main()
