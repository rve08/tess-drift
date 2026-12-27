"""Inventory opened new-hidden catalogue files. Short stdout."""
from __future__ import annotations

import json
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "new_hidden"
STARS = json.loads((CACHE / "stars2.json").read_text(encoding="utf-8"))
KEYS = [
    "vsx",
    "asassn",
    "gcvs",
    "wds",
    "sb9",
    "atlas",
    "dr3eb",
    "sb1",
    "kepler",
    "ogle",
    "tgv",
    "k2024",
    "rowan",
    "lamost",
    "wuma",
    "prsa",
    "k2026",
    "k2022tic",
]


def data_rows(path: Path) -> list[str]:
    if not path.exists():
        return ["MISSING"]
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout", "InvalidURL", "OSError")):
        return [text.splitlines()[0][:80]]
    rows = []
    started = False
    for ln in text.splitlines():
        if ln.startswith("---"):
            started = True
            continue
        if not started:
            continue
        if ln.strip() and not ln.startswith("#"):
            rows.append(ln[:180])
    return rows


def main() -> None:
    for s in STARS:
        tic = s["tic"]
        print("STAR", tic, s.get("vsx"), flush=True)
        for key in KEYS:
            path = CACHE / "vizier" / f"{key}_{tic}.tsv"
            rows = data_rows(path)
            if rows == ["MISSING"]:
                print(" ", key, "MISSING", flush=True)
            elif not rows:
                print(" ", key, "empty", flush=True)
            else:
                print(" ", key, len(rows), rows[0], flush=True)
        for name in (f"gaia_{tic}", f"name_{tic}_0", f"name_{tic}_1", f"name_{tic}_2", f"name_{tic}_3"):
            p = CACHE / "ads" / f"{name}.json"
            if not p.exists():
                print("  ADS", name, "MISSING", flush=True)
                continue
            rec = json.loads(p.read_text(encoding="utf-8"))
            print("  ADS", name, rec.get("numFound"), rec.get("error"), flush=True)


if __name__ == "__main__":
    main()
