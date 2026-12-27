"""Collect positions and brightness for the published third-star sample."""
from __future__ import annotations

import csv
import json
import re
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "published_third_stars"
POS = CACHE / "pos"
POS.mkdir(parents=True, exist_ok=True)
OUT = CACHE / "positions.csv"
SAMPLE = ROOT / "published_third_stars.csv"
VIZIER = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"


def fetch(url: str, dest: Path, tries: int = 6) -> str:
    if dest.exists() and dest.stat().st_size > 200:
        text = dest.read_text(encoding="utf-8", errors="replace")
        if "database is not currently reachable" not in text and "Error=" not in text[:400]:
            return text
    last = ""
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=50) as resp:
                dest.write_bytes(resp.read())
            text = dest.read_text(encoding="utf-8", errors="replace")
            if "database is not currently reachable" in text or "QUERY_STATUS=ERROR" in text:
                last = "vizier unreachable"
                time.sleep(2 + attempt * 2)
                continue
            return text
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(2 + attempt * 2)
    dest.write_text(last, encoding="utf-8")
    return last


def parse_tsv_rows(text: str) -> list[list[str]]:
    rows = []
    started = False
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        if set(line.replace("\t", "").replace("-", "").replace(" ", "")) == set():
            started = True
            continue
        if line.startswith(" ") and "deg" in line:
            continue
        parts = [p.strip() for p in line.split("\t")]
        if parts and (parts[0].isdigit() or parts[0].startswith("OGLE") or parts[0].startswith("TIC") or started):
            if parts[0] in {"KIC", "TIC", "Star"}:
                continue
            rows.append(parts)
    return rows


def sexa_to_deg(ra: str, dec: str) -> tuple[float, float]:
    ra = ra.replace(":", " ").strip()
    dec = dec.replace(":", " ").strip()
    rh, rm, rs = [float(x) for x in ra.split()]
    sign = -1.0 if dec.startswith("-") else 1.0
    dd, dm, ds = [float(x) for x in dec.replace("+", "").replace("-", "").split()]
    return 15.0 * (rh + rm / 60.0 + rs / 3600.0), sign * (dd + dm / 60.0 + ds / 3600.0)


def load_sample() -> list[dict[str, str]]:
    with SAMPLE.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def paper_positions() -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    # Zasche 2020 VizieR stars table already opened.
    text = (CACHE / "vizier" / "cfa_zasche2020_index.tsv").read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        if not line or line.startswith("#") or line.startswith("Star") or line.startswith("-") or "h:m:s" in line:
            continue
        parts = [p.strip() for p in line.split("\t")]
        if len(parts) >= 3 and re.match(r"\d{2} \d{2}", parts[1]):
            ra, dec = sexa_to_deg(parts[1], parts[2])
            out[parts[0]] = {"ra": f"{ra:.8f}", "dec": f"{dec:.8f}", "pos_src": "opened VizieR J/A+A/643/A130 stars"}
    # Zasche 2022 Table 2 RA/Dec from opened HTML.
    html = (CACHE / "arxiv" / "zasche2022.html").read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(
        r">(\d{2} \d{2} \d{2}\.\d+)</td>\s*<td[^>]*>([+-]\d{2} \d{2} \d{2}\.\d+)</td>\s*<td[^>]*>([^<]+)",
        html,
    ):
        ra, dec = sexa_to_deg(m.group(1), m.group(2))
        name = re.sub(r"\s+", " ", m.group(3)).replace("∗", "").replace("*", "").strip()
        out[name] = {"ra": f"{ra:.8f}", "dec": f"{dec:.8f}", "pos_src": "opened arXiv 2205.03934 Table 2"}
    # Borkovits 2025b VizieR stars table.
    text = (CACHE / "vizier" / "cfa_borkovits2025b_index.tsv").read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        if not line.startswith("TIC "):
            continue
        parts = [p.strip() for p in line.split("\t")]
        if len(parts) >= 3:
            ra, dec = sexa_to_deg(parts[1], parts[2])
            out[parts[0]] = {"ra": f"{ra:.8f}", "dec": f"{dec:.8f}", "pos_src": "opened VizieR J/A+A/703/A153 stars"}
    # Zasche 2024 names carry coordinates.
    for rec in load_sample():
        m = re.search(r"J(\d{2})(\d{2})(\d{2}\.\d+)([+-])(\d{2})(\d{2})(\d{2}\.\d+)", rec["star"])
        if m:
            ra = 15.0 * (int(m.group(1)) + int(m.group(2)) / 60.0 + float(m.group(3)) / 3600.0)
            sign = -1.0 if m.group(4) == "-" else 1.0
            dec = sign * (int(m.group(5)) + int(m.group(6)) / 60.0 + float(m.group(7)) / 3600.0)
            out[rec["star"]] = {"ra": f"{ra:.8f}", "dec": f"{dec:.8f}", "pos_src": "coordinates in the opened star name"}
    # 2026 paper Table 1.
    out["TIC 366240660"] = {
        "ra": "7.40635",
        "dec": "63.60821",
        "g_paper": "11.376",
        "pos_src": "opened arXiv 2609.25332 Table 1",
    }
    return out


def kic_one(kic: str) -> dict[str, str]:
    dest = POS / f"kic_{kic}.tsv"
    text = fetch(f"{VIZIER}?-source=V/133/kic&KIC={kic}&-out=KIC,RAJ2000,DEJ2000,kepmag", dest)
    for parts in parse_tsv_rows(text):
        if parts and parts[0].lstrip("0") == kic.lstrip("0") or (parts and parts[0] == kic):
            mag = parts[3] if len(parts) > 3 else ""
            return {
                "star": f"KIC {kic}",
                "ra": parts[1],
                "dec": parts[2],
                "paper_mag": mag,
                "mag_kind": "Kp",
                "pos_src": "opened VizieR V/133/kic",
            }
    # fallback parse any numeric row
    for parts in parse_tsv_rows(text):
        if len(parts) >= 3:
            try:
                float(parts[1])
                float(parts[2])
            except ValueError:
                continue
            mag = parts[3] if len(parts) > 3 else ""
            return {
                "star": f"KIC {kic}",
                "ra": parts[1],
                "dec": parts[2],
                "paper_mag": mag,
                "mag_kind": "Kp",
                "pos_src": "opened VizieR V/133/kic",
            }
    return {"star": f"KIC {kic}", "fail": "VizieR V/133/kic gave no position"}


def tic_one(tic: str) -> dict[str, str]:
    dest = POS / f"tic_{tic}.tsv"
    text = fetch(
        f"{VIZIER}?-source=IV/39/tic82&TIC={tic}&-out=TIC,RAJ2000,DEJ2000,Tmag",
        dest,
    )
    for parts in parse_tsv_rows(text):
        if len(parts) >= 3:
            try:
                float(parts[1])
                float(parts[2])
            except ValueError:
                continue
            mag = parts[3] if len(parts) > 3 else ""
            return {
                "star": f"TIC {tic}",
                "ra": parts[1],
                "dec": parts[2],
                "paper_mag": mag,
                "mag_kind": "Tmag",
                "pos_src": "opened VizieR IV/39/tic82",
            }
    # ExoFOP fallback
    destj = POS / f"exofop_{tic}.json"
    raw = fetch(f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json", destj)
    try:
        payload = json.loads(raw)
        coords = payload.get("coordinates") or {}
        return {
            "star": f"TIC {tic}",
            "ra": str(coords.get("ra") or ""),
            "dec": str(coords.get("dec") or ""),
            "pos_src": "opened ExoFOP TIC JSON",
        }
    except Exception:
        return {"star": f"TIC {tic}", "fail": "VizieR TIC and ExoFOP gave no position"}


def ogle_one(name: str) -> dict[str, str]:
    dest = POS / f"ogle_{name}.tsv"
    text = fetch(
        f"{VIZIER}?-source=J/AcA/66/405/ident&Star={urllib.parse.quote(name)}&-out=Star,RAJ2000,DEJ2000",
        dest,
    )
    for line in text.splitlines():
        if line.startswith(name):
            parts = [p.strip() for p in line.split("\t")]
            if len(parts) >= 3:
                ra, dec = sexa_to_deg(parts[1], parts[2])
                rec = {
                    "star": name,
                    "ra": f"{ra:.8f}",
                    "dec": f"{dec:.8f}",
                    "pos_src": "opened VizieR J/AcA/66/405/ident",
                }
                mag_text = fetch(
                    f"{VIZIER}?-source=J/AcA/66/405/ecl&Star={urllib.parse.quote(name)}&-out=Star,Imag,Vmag",
                    POS / f"ogle_mag_{name}.tsv",
                )
                for mline in mag_text.splitlines():
                    if mline.startswith(name):
                        mp = [p.strip() for p in mline.split("\t")]
                        if len(mp) >= 3 and mp[2]:
                            rec["paper_mag"] = mp[2]
                            rec["mag_kind"] = "V"
                        elif len(mp) >= 2 and mp[1]:
                            rec["paper_mag"] = mp[1]
                            rec["mag_kind"] = "I"
                return rec
    return {"star": name, "fail": "VizieR OGLE ident gave no position"}


def main() -> None:
    sample = load_sample()
    known = paper_positions()
    stars = []
    seen = set()
    for rec in sample:
        if rec["star"] not in seen:
            stars.append(rec["star"])
            seen.add(rec["star"])

    results: dict[str, dict[str, str]] = {}
    todo_kic, todo_tic, todo_ogle, todo_other = [], [], [], []
    for star in stars:
        if star in known and known[star].get("ra"):
            results[star] = {"star": star, **known[star]}
        elif star.startswith("KIC "):
            todo_kic.append(star.split()[1])
        elif star.startswith("TIC "):
            todo_tic.append(star.split()[1])
        elif star.startswith("OGLE-BLG-ECL-"):
            todo_ogle.append(star)
        else:
            todo_other.append(star)

    print("known", len(results), "kic", len(todo_kic), "tic", len(todo_tic), "ogle", len(todo_ogle), "other", todo_other, flush=True)

    def run_pool(fn, items, label):
        done = 0
        with ThreadPoolExecutor(max_workers=2) as pool:
            futs = {pool.submit(fn, item): item for item in items}
            for fut in as_completed(futs):
                rec = fut.result()
                results[rec["star"]] = rec
                done += 1
                if done % 25 == 0 or done == len(items):
                    print(label, done, "/", len(items), flush=True)
                    write(results)

    run_pool(kic_one, todo_kic, "kic")
    run_pool(tic_one, todo_tic, "tic")
    run_pool(ogle_one, todo_ogle, "ogle")
    for star in todo_other:
        results[star] = {"star": star, "fail": "no opened position catalogue for this name"}
    write(results)
    ok = sum(1 for r in results.values() if r.get("ra") and not r.get("fail"))
    print("DONE positions", ok, "/", len(stars), flush=True)


def write(results: dict[str, dict[str, str]]) -> None:
    fields = ["star", "ra", "dec", "paper_mag", "mag_kind", "g_paper", "pos_src", "fail"]
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for star in sorted(results):
            rec = {k: results[star].get(k, "") for k in fields}
            rec["star"] = star
            writer.writerow(rec)


if __name__ == "__main__":
    main()
