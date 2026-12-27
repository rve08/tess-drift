"""Finish positions from MAST KIC, ExoFOP TIC, and OGLE ident.dat."""
from __future__ import annotations

import csv
import json
import re
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "published_third_stars"
POS = CACHE / "pos"
POS.mkdir(parents=True, exist_ok=True)
OUT = CACHE / "positions.csv"
SAMPLE = ROOT / "published_third_stars.csv"


def sexa_to_deg(ra: str, dec: str) -> tuple[float, float]:
    ra = ra.replace(":", " ").strip()
    dec = dec.replace(":", " ").strip()
    rh, rm, rs = [float(x) for x in ra.split()]
    sign = -1.0 if dec.startswith("-") else 1.0
    dd, dm, ds = [float(x) for x in dec.replace("+", "").replace("-", "").split()]
    return 15.0 * (rh + rm / 60.0 + rs / 3600.0), sign * (dd + dm / 60.0 + ds / 3600.0)


def fetch(url: str, dest: Path, tries: int = 4) -> bytes:
    if dest.exists() and dest.stat().st_size > 200:
        data = dest.read_bytes()
        if b"not currently reachable" not in data and b"Error=" not in data[:300]:
            return data
    last = b""
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as resp:
                data = resp.read()
            dest.write_bytes(data)
            return data
        except Exception as exc:  # noqa: BLE001
            last = (type(exc).__name__ + ": " + str(exc)).encode()
            time.sleep(1 + attempt)
    dest.write_bytes(last)
    return last


class MastRow(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.cells: list[str] = []
        self._cell: list[str] | None = None
        self._in_body = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "tbody":
            self._in_body = True
        elif tag == "td" and self._in_body:
            self._cell = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "td" and self._cell is not None:
            self.cells.append("".join(self._cell).strip())
            self._cell = None
        elif tag == "tbody":
            self._in_body = False

    def handle_data(self, data: str) -> None:
        if self._cell is not None:
            self._cell.append(data)


def parse_vizier_kic(path: Path) -> dict[str, str] | None:
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    if "not currently reachable" in text:
        return None
    for line in text.splitlines():
        parts = [p.strip() for p in line.split("\t")]
        if len(parts) >= 3 and parts[0].isdigit():
            return {
                "ra": parts[1],
                "dec": parts[2],
                "paper_mag": parts[3] if len(parts) > 3 else "",
                "mag_kind": "Kp",
                "pos_src": "opened VizieR V/133/kic",
            }
    return None


def mast_kic(kic: str) -> dict[str, str]:
    cached = parse_vizier_kic(POS / f"kic_{kic}.tsv")
    if cached:
        return {"star": f"KIC {kic}", **cached}
    dest = POS / f"mast_kic_{kic}.html"
    raw = fetch(
        f"https://archive.stsci.edu/kepler/kic10/search.php?kic_kepler_id={kic}&action=Search",
        dest,
    )
    parser = MastRow()
    parser.feed(raw.decode("utf-8", errors="replace"))
    cells = parser.cells
    if len(cells) >= 6 and cells[0] == kic:
        ra, dec = sexa_to_deg(cells[1], cells[2])
        return {
            "star": f"KIC {kic}",
            "ra": f"{ra:.8f}",
            "dec": f"{dec:.8f}",
            "paper_mag": cells[5],
            "mag_kind": "Kp",
            "pos_src": "opened MAST KIC10 search",
        }
    return {"star": f"KIC {kic}", "fail": "MAST KIC10 search gave no position"}


def exofop_tic(tic: str) -> dict[str, str]:
    dest = POS / f"exofop_{tic}.json"
    raw = fetch(f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json", dest)
    try:
        payload = json.loads(raw.decode("utf-8", errors="replace"))
        coords = payload.get("coordinates") or {}
        mag = ""
        # TESS magnitude if present in the opened JSON.
        basic = payload.get("basic_info") or {}
        for key in ("tess_mag", "tmag"):
            if basic.get(key):
                mag = str(basic.get(key))
        rec = {
            "star": f"TIC {tic}",
            "ra": str(coords.get("ra") or ""),
            "dec": str(coords.get("dec") or ""),
            "pos_src": "opened ExoFOP TIC JSON",
        }
        if mag:
            rec["paper_mag"] = mag
            rec["mag_kind"] = "Tmag"
        if rec["ra"] and rec["dec"]:
            return rec
    except Exception:
        pass
    return {"star": f"TIC {tic}", "fail": "ExoFOP TIC JSON gave no position"}


def load_ogle() -> dict[str, dict[str, str]]:
    ident = POS / "ogle_ident.dat"
    ecl = POS / "ogle_ecl.dat"
    fetch("https://ogle.astrouw.edu.pl/ogle/ogle4/OCVS/blg/ecl/ident.dat", ident, tries=3)
    fetch("https://ogle.astrouw.edu.pl/ogle/ogle4/OCVS/blg/ecl/ecl.dat", ecl, tries=3)
    out: dict[str, dict[str, str]] = {}
    if ident.exists() and ident.stat().st_size > 1000:
        for line in ident.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.startswith("OGLE-BLG-ECL-"):
                continue
            name = line[0:19].strip()
            ra = f"{line[25:27]} {line[28:30]} {line[31:36]}"
            dec = f"{line[37]}{line[38:40]} {line[41:43]} {line[44:48]}"
            try:
                rad, decd = sexa_to_deg(ra, dec)
            except ValueError:
                continue
            out[name] = {
                "star": name,
                "ra": f"{rad:.8f}",
                "dec": f"{decd:.8f}",
                "pos_src": "opened OGLE ident.dat",
            }
    if ecl.exists() and ecl.stat().st_size > 1000:
        for line in ecl.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.startswith("OGLE-BLG-ECL-"):
                continue
            name = line[0:19].strip()
            if name not in out:
                continue
            imag = line[21:27].strip()
            vmag = line[28:34].strip()
            if vmag:
                out[name]["paper_mag"] = vmag
                out[name]["mag_kind"] = "V"
            elif imag:
                out[name]["paper_mag"] = imag
                out[name]["mag_kind"] = "I"
    return out


def paper_positions() -> dict[str, dict[str, str]]:
    # Reuse the previous positions file for stars already placed from opened pages.
    out: dict[str, dict[str, str]] = {}
    if OUT.exists():
        with OUT.open(encoding="utf-8", newline="") as fh:
            for rec in csv.DictReader(fh):
                if rec.get("ra") and not rec.get("fail"):
                    out[rec["star"]] = rec
    return out


def main() -> None:
    with SAMPLE.open(encoding="utf-8", newline="") as fh:
        sample = list(csv.DictReader(fh))
    stars = []
    seen = set()
    for rec in sample:
        if rec["star"] not in seen:
            stars.append(rec["star"])
            seen.add(rec["star"])

    results = paper_positions()
    todo_kic = [s.split()[1] for s in stars if s.startswith("KIC ") and s not in results]
    todo_tic = [s.split()[1] for s in stars if s.startswith("TIC ") and s not in results]
    todo_ogle = [s for s in stars if s.startswith("OGLE-BLG-ECL-") and s not in results]
    print("have", len(results), "kic", len(todo_kic), "tic", len(todo_tic), "ogle", len(todo_ogle), flush=True)

    def pool(fn, items, label, workers):
        done = 0
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(fn, item): item for item in items}
            for fut in as_completed(futs):
                rec = fut.result()
                results[rec["star"]] = rec
                done += 1
                if done % 25 == 0 or done == len(items):
                    print(label, done, "/", len(items), flush=True)
                    write(results)

    pool(mast_kic, todo_kic, "kic", 5)
    pool(exofop_tic, todo_tic, "tic", 4)

    print("downloading OGLE ident/ecl", flush=True)
    ogle = load_ogle()
    print("ogle catalogue", len(ogle), flush=True)
    for name in todo_ogle:
        results[name] = ogle.get(name) or {"star": name, "fail": "OGLE ident.dat has no row"}

    for star in stars:
        if star not in results:
            results[star] = {"star": star, "fail": "no opened position for this name"}
    write(results)
    ok = sum(1 for s in stars if results.get(s, {}).get("ra") and not results.get(s, {}).get("fail"))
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
