"""Inventory seven-hidden cache. Prints short summaries only."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "seven_hidden"
TICS = [
    "63562828",
    "232530517",
    "258090106",
    "194386142",
    "49086824",
    "241124870",
    "28006159",
    "354158980",
    "39718089",
]


def peek(path: Path, n: int = 400) -> str:
    if not path.exists():
        return "MISSING"
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    if text.startswith(("HTTPError", "TimeoutError", "URLError", "InvalidURL", "gaierror")):
        return "FAIL " + text[:120].replace("\n", " ")
    return f"OK {len(raw)}B " + text[:n].replace("\n", " | ")


def main() -> None:
    stars_path = CACHE / "stars.json"
    if stars_path.exists():
        stars = json.loads(stars_path.read_text(encoding="utf-8"))
        print("STARS", len(stars))
        for s in stars:
            print(
                "STAR",
                s.get("tic"),
                s.get("gaia_dr4"),
                s.get("ra"),
                s.get("dec"),
                s.get("tmag"),
                s.get("P_in"),
            )
    else:
        print("STARS MISSING")

    print("\n== GAIA TAP ==")
    gaia = CACHE / "gaia"
    if gaia.exists():
        for p in sorted(gaia.glob("*.json")):
            text = p.read_text(encoding="utf-8", errors="replace")
            if text.startswith(("HTTPError", "TimeoutError")):
                print(p.name, "FAIL", text[:80])
                continue
            try:
                payload = json.loads(text)
                data = payload.get("data", payload)
                print(p.name, "rows", len(data) if isinstance(data, list) else "?", "bytes", len(text))
            except json.JSONDecodeError:
                print(p.name, "NOTJSON", text[:80])

    print("\n== PER STAR FILES ==")
    for tic in TICS:
        print("\n---", tic, "---")
        for folder, pattern in [
            ("exofop", f"*{tic}*"),
            ("vsx", f"*{tic}*"),
            ("simbad", f"*{tic}*"),
            ("pages", f"*{tic}*"),
            ("vizier", f"*{tic}*"),
            ("ads", f"*{tic}*"),
            ("arxiv", f"*{tic}*"),
        ]:
            d = CACHE / folder
            if not d.exists():
                continue
            files = sorted(d.glob(pattern))
            for p in files:
                print(folder, p.name, peek(p, 180))

    print("\n== ADS OTHER ==")
    ads = CACHE / "ads"
    if ads.exists():
        for p in sorted(ads.glob("*.json")):
            if any(t in p.name for t in TICS):
                continue
            try:
                rec = json.loads(p.read_text(encoding="utf-8"))
                print(p.name, "n", rec.get("numFound"), rec.get("error"), "docs", len(rec.get("docs") or []))
            except Exception as exc:  # noqa: BLE001
                print(p.name, "BAD", type(exc).__name__)

    print("\n== FULL TABLES / PAPERS ==")
    for folder in ("vizier", "pages"):
        d = CACHE / folder
        if not d.exists():
            continue
        for p in sorted(d.iterdir()):
            if any(t in p.name for t in TICS):
                continue
            print(folder, p.name, peek(p, 120))


if __name__ == "__main__":
    main()
