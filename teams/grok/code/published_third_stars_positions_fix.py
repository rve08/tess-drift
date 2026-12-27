"""Fill the two remaining positions from opened pages or a retry."""
from __future__ import annotations

import csv
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POS = ROOT / "cache" / "published_third_stars" / "positions.csv"
CACHE = ROOT / "cache" / "published_third_stars" / "pos"


def sexa_to_deg(ra: str, dec: str) -> tuple[float, float]:
    rh, rm, rs = [float(x) for x in ra.split()]
    sign = -1.0 if dec.startswith("-") else 1.0
    dd, dm, ds = [float(x) for x in dec.replace("+", "").replace("-", "").split()]
    return 15.0 * (rh + rm / 60.0 + rs / 3600.0), sign * (dd + dm / 60.0 + ds / 3600.0)


def main() -> None:
    with POS.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    ra, dec = sexa_to_deg("23 46 08.6", "+62 03 01.2")
    dest = CACHE / "exofop_441738417.json"
    try:
        with urllib.request.urlopen(
            "https://exofop.ipac.caltech.edu/tess/target.php?id=441738417&json", timeout=40
        ) as resp:
            dest.write_bytes(resp.read())
        payload = json.loads(dest.read_text(encoding="utf-8"))
        coords = payload.get("coordinates") or {}
        tic_ra = str(coords.get("ra") or "")
        tic_dec = str(coords.get("dec") or "")
    except Exception as exc:  # noqa: BLE001
        print("exofop fail", exc, flush=True)
        tic_ra = tic_dec = ""
    for rec in rows:
        if rec["star"] == "NSV 14698":
            rec.update(
                {
                    "ra": f"{ra:.8f}",
                    "dec": f"{dec:.8f}",
                    "paper_mag": "10.864",
                    "mag_kind": "Tmag",
                    "pos_src": "opened arXiv 2403.16657 Table 1",
                    "fail": "",
                }
            )
        if rec["star"] == "TIC 441738417" and tic_ra and tic_dec:
            rec.update(
                {
                    "ra": tic_ra,
                    "dec": tic_dec,
                    "pos_src": "opened ExoFOP TIC JSON",
                    "fail": "",
                }
            )
    fields = list(rows[0].keys())
    with POS.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    missing = [r["star"] for r in rows if not r.get("ra") or r.get("fail")]
    print("missing", missing, "tic", tic_ra, tic_dec, flush=True)


if __name__ == "__main__":
    main()
