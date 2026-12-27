"""Final 19-b labels from opened cache. No network."""
from __future__ import annotations

import csv
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "long_eclipses"
CSV_IN = Path(__file__).resolve().parents[3] / "teams" / "claude" / "chat2" / "long_eclipses.csv"
OUT_CSV = ROOT / "long_eclipses_novelty.csv"


def load_stars():
    with CSV_IN.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_pos():
    out = {}
    for path in sorted((CACHE / "gaia").glob("pos_*.json")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if text.lstrip().startswith("{"):
            for row in json.loads(text).get("data", []):
                out[str(row[0])] = (float(row[1]), float(row[2]))
    return out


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


def sex_to_deg(text, is_ra):
    text = (text or "").strip().replace(":", " ")
    parts = text.split()
    if len(parts) < 2:
        return fnum(text)
    sign = -1.0 if parts[0].startswith("-") else 1.0
    try:
        nums = [abs(float(p)) for p in parts]
    except ValueError:
        return None
    val = nums[0] + nums[1] / 60.0 + (nums[2] / 3600.0 if len(nums) > 2 else 0.0)
    if is_ra:
        return val * 15.0
    return sign * val


def sep_arcsec(ra1, dec1, ra2, dec2):
    dra = (ra1 - ra2) * math.cos(math.radians((dec1 + dec2) / 2.0))
    return 3600.0 * math.hypot(dra, dec1 - dec2)


def tsv_rows(path: Path):
    if not path.exists():
        return "missing", []
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout", "timeout")):
        return "failed", []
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
        if cols and cols[0] in {"deg", "d", "mag", '"h:m:s"'}:
            continue
        rows.append(dict(zip(header, cols)))
    return "opened", rows


def row_coords(row, gcvs=False):
    if gcvs:
        ra = sex_to_deg(row.get("RAJ2000", ""), True)
        dec = sex_to_deg(row.get("DEJ2000", ""), False)
        return ra, dec
    ra = fnum(row.get("RAJ2000") or row.get("RA_ICRS") or row.get("_RAJ2000"))
    dec = fnum(row.get("DEJ2000") or row.get("DE_ICRS") or row.get("_DEJ2000"))
    return ra, dec


def id_match(row, gid, tic):
    blob = " ".join(str(v) for v in row.values())
    if gid and gid in blob:
        return True
    if tic and tic in blob:
        return True
    return False


def pick_row(rows, ra, dec, gid, tic, gcvs=False):
    best = None
    best_sep = 1e9
    for row in rows:
        r, d = row_coords(row, gcvs=gcvs)
        if r is None or d is None:
            continue
        sep = sep_arcsec(ra, dec, r, d)
        matched = id_match(row, gid, tic)
        if sep > 30:
            continue
        if not matched and sep > 10:
            continue
        name = row.get("Name", "")
        if "Gaia DR3 " in name:
            other = name.split("Gaia DR3 ", 1)[1].strip()
            if other and other != gid and not matched:
                continue
        if sep < best_sep:
            best_sep = sep
            best = dict(row)
            best["_sep"] = sep
    return best


def matches_long(period, lap, short):
    if period is None or period <= 2.0 or period <= 3.0 * short:
        return False
    for target in (lap, 2.0 * lap, 0.5 * lap):
        if target > 0 and abs(period - target) / target <= 0.10:
            return True
    return False


def tap_periods(prefix):
    out = {}
    opened = 0
    for path in sorted((CACHE / "gaia").glob(f"{prefix}_*.json")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if not text.lstrip().startswith("{"):
            continue
        opened += 1
        for row in json.loads(text).get("data", []):
            if row[1]:
                out[str(row[0])] = 1.0 / float(row[1])
    return out, opened


def zenodo_hits(stars):
    hits = {s["gaia_dr4"]: [] for s in stars}
    tics = {s["tic"]: s["gaia_dr4"] for s in stars if s.get("tic")}

    def add(gid, source, period, extra=""):
        if gid in hits and period:
            hits[gid].append((source, period, extra))

    path = CACHE / "zenodo" / "25597508" / "triples_catalog.csv"
    if path.exists():
        for row in csv.DictReader(path.open(encoding="utf-8")):
            gid = (row.get("gaia_dr4_source_id") or "").strip()
            add(gid, "Zenodo 25597508 triples_catalog P_out", fnum(row.get("P_out_d")), "P_in=" + str(row.get("P_in_d")))
            add(gid, "Zenodo 25597508 triples_catalog P_in", fnum(row.get("P_in_d")))
    path = CACHE / "zenodo" / "25597508" / "ltte_all_fits.csv"
    if path.exists():
        for row in csv.DictReader(path.open(encoding="utf-8")):
            gid = (row.get("gaia_dr4_source_id") or "").strip()
            add(gid, "Zenodo 25597508 ltte_all_fits P_out", fnum(row.get("P_out")), "P_in=" + str(row.get("P_in")))
            add(gid, "Zenodo 25597508 ltte_all_fits P_in", fnum(row.get("P_in")))
    path = CACHE / "zenodo" / "25327250" / "gaia_dr4_compact_triple_candidates_catalog_v2.0.0.csv"
    if path.exists():
        for row in csv.DictReader(path.open(encoding="utf-8")):
            gid = (row.get("source_id") or "").strip()
            add(gid, "Zenodo 25327250 catalog P_out", fnum(row.get("P_out_days")), "P_eb=" + str(row.get("P_eb_days")))
            add(gid, "Zenodo 25327250 catalog P_eb", fnum(row.get("P_eb_days")))
            add(gid, "Zenodo 25327250 catalog P_eb_gaia", fnum(row.get("P_eb_gaia_days")))
    path = CACHE / "zenodo" / "25226268" / "ephemerides.csv"
    if path.exists():
        for row in csv.DictReader(path.open(encoding="utf-8")):
            gid = (row.get("gaia_dr4_source_id") or "").strip()
            add(gid, "Zenodo 25226268 ephemerides", fnum(row.get("period_d")))
    path = CACHE / "zenodo" / "25226268" / "already_published.csv"
    if path.exists():
        for row in csv.DictReader(path.open(encoding="utf-8")):
            tic = (row.get("tic") or "").strip()
            gid = tics.get(tic)
            if gid:
                add(gid, "Zenodo 25226268 already_published", fnum(row.get("period_d")))
    return hits


PAPERS = {
    "2105415749007167616": [
        ("Frandsen et al. 2013 arXiv HTML", 408.3241, "KIC 8410637 P=408.3241 d"),
    ],
    "542812230460690304": [
        ("ADS 2024BAAVC.201...36L abstract", 152.9415, "V1177 Cas P=152.9415 d"),
    ],
}


def main():
    stars = load_stars()
    pos = load_pos()
    dr3, dr3_batches = tap_periods("dr3eb")
    dr4, dr4_batches = tap_periods("dr4eb")
    zhits = zenodo_hits(stars)
    lookup = {k: 0 for k in ("vsx", "asassn", "atlas", "gcvs", "dr3eb", "simbad", "zenodo", "ads", "arxiv")}
    rows_out = []
    bright = {s["gaia_dr4"] for s in sorted(stars, key=lambda r: float(r["G"]))[:25]}

    zenodo_ok = all(
        (CACHE / "zenodo" / rec).exists()
        for rec in (
            "25597508/ltte_all_fits.csv",
            "25327250/gaia_dr4_compact_triple_candidates_catalog_v2.0.0.csv",
            "25226268/ephemerides.csv",
        )
    )

    for star in stars:
        gid = star["gaia_dr4"]
        tic = star.get("tic") or ""
        lap = float(star["lap_d"])
        short = float(star["gaia_wrong_period_d"])
        ra, dec = pos[gid]
        evidence = []
        periods = []
        variable = False

        specs = [
            ("vsx", False, ("Period",), ("Name",), ("Type",)),
            ("asassn", False, ("Per",), ("ASASSN-V",), ("Type",)),
            ("atlas", False, ("fp-lngfitper", "fp-period", "ls-Pday"), ("ATOID",), ("Class",)),
            ("gcvs", True, ("Period",), ("GCVS", "VarName"), ("VarType",)),
            ("dr3eb", False, (), ("Source",), ()),
        ]
        for key, gcvs, pkeys, nkeys, tkeys in specs:
            status, rows = tsv_rows(CACHE / "vizier" / f"{key}_{gid}.tsv")
            if status == "opened":
                lookup[key] += 1
            else:
                continue
            hit = pick_row(rows, ra, dec, gid, tic, gcvs=gcvs)
            if not hit:
                continue
            variable = True
            name = next((hit.get(k) for k in nkeys if hit.get(k)), "")
            typ = next((hit.get(k) for k in tkeys if hit.get(k)), "")
            if key == "dr3eb":
                freq = fnum(hit.get("Freq") or hit.get("frequency"))
                per = (1.0 / freq) if freq else None
                evidence.append(f"Gaia DR3 VizieR EB period={per} sep={hit['_sep']:.1f}")
                if per:
                    periods.append(("Gaia DR3 VizieR I/358/veb", per))
                continue
            got = False
            for pk in pkeys:
                per = fnum(hit.get(pk))
                if per:
                    periods.append((f"{key} {name} {typ} {pk}".strip(), per))
                    evidence.append(f"{key} {name} {typ} {pk}={per} sep={hit['_sep']:.1f}")
                    got = True
            if not got:
                evidence.append(f"{key} {name} {typ} no period sep={hit['_sep']:.1f}")

        if gid in dr3:
            variable = True
            periods.append(("Gaia DR3 TAP vari_eclipsing_binary", dr3[gid]))
            evidence.append(f"Gaia DR3 TAP EB period={dr3[gid]:.6f}")
        if gid in dr4:
            variable = True
            periods.append(("Gaia DR4 TAP vari_eclipsing_binary", dr4[gid]))
            evidence.append(f"Gaia DR4 TAP EB period={dr4[gid]:.6f}")

        if zenodo_ok:
            lookup["zenodo"] += 1
        for source, per, extra in zhits[gid]:
            variable = True
            periods.append((source, per))
            evidence.append(f"{source} period={per} {extra}".strip())

        for source, per, note in PAPERS.get(gid, []):
            variable = True
            periods.append((source, per))
            evidence.append(note)

        if gid in bright:
            ads_path = CACHE / "ads" / f"{gid}.json"
            names_path = CACHE / "ads" / f"names2_{gid}.json"
            if ads_path.exists() or names_path.exists():
                lookup["ads"] += 1
            arx = CACHE / "arxiv" / f"html_{gid}.html"
            if arx.exists() and not arx.read_text(encoding="utf-8", errors="replace").startswith(("HTTPError", "URLError")):
                lookup["arxiv"] += 1

        long_hits = [(src, per) for src, per in periods if matches_long(per, lap, short)]
        any_period = [(src, per) for src, per in periods if per]
        if long_hits:
            label = "KNOWN WITH THE LONG PERIOD"
            page, per = long_hits[0]
        elif any_period:
            label = "KNOWN WITH A WRONG PERIOD"
            page, per = any_period[0]
        elif variable:
            label = "KNOWN AS VARIABLE ONLY"
            page, per = (evidence[0] if evidence else "opened catalogue"), None
        else:
            label = "NOT FOUND"
            page, per = "opened catalogues", None

        rows_out.append(
            {
                "gaia_dr4": gid,
                "tic": tic,
                "name": star.get("name", ""),
                "G": star.get("G", ""),
                "lap_d": star.get("lap_d", ""),
                "short_d": star.get("gaia_wrong_period_d", ""),
                "label": label,
                "page": page,
                "period_d": "" if per is None else f"{per:.6f}",
                "evidence": " | ".join(evidence),
            }
        )

    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows_out[0].keys()))
        writer.writeheader()
        writer.writerows(rows_out)

    counts = Counter(r["label"] for r in rows_out)
    n_long = counts["KNOWN WITH THE LONG PERIOD"]
    print("stars", len(rows_out))
    print("nobody_lists_long", len(rows_out) - n_long)
    print("counts", dict(counts))
    print("lookup", lookup)
    print("dr3_tap_batches", dr3_batches, "stars", len(dr3))
    print("dr4_tap_batches", dr4_batches, "stars", len(dr4))
    for row in rows_out:
        if row["label"] == "KNOWN WITH THE LONG PERIOD":
            print("LONG", row["gaia_dr4"], row["tic"], row["page"], row["period_d"], "lap", row["lap_d"])


if __name__ == "__main__":
    main()
