"""Extract readable text and keyword hits from opened papers."""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "cache" / "dark_objects" / "pages"
OUT = ROOT / "cache" / "dark_objects" / "text"
KEYS = re.compile(
    r"(period|eclipse|occult|dimm|fade|duration|depth|mag|day|year|colour|color|"
    r"achromat|grey|gray|infrared|disk|disc|ring|companion|giant|dwarf|"
    r"F star|B star|Be |M giant|PMS|T Tauri|month)",
    re.I,
)


def html_to_text(raw: str) -> str:
    raw = re.sub(r"(?is)<script[^>]*>.*?</script>", " ", raw)
    raw = re.sub(r"(?is)<style[^>]*>.*?</style>", " ", raw)
    raw = re.sub(r"(?is)<[^>]+>", " ", raw)
    raw = html.unescape(raw)
    raw = re.sub(r"[ \t]+", " ", raw)
    raw = re.sub(r"\n{3,}", "\n\n", raw)
    return raw


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = sorted(PAGES.glob("*.html"))
    for path in files:
        raw = path.read_text(encoding="utf-8", errors="replace")
        if raw.startswith("HTTPError") or raw.startswith("URLError") or len(raw) < 1500:
            print("SKIP", path.name, len(raw), raw[:60].replace("\n", " "))
            continue
        text = html_to_text(raw)
        dest = OUT / (path.stem + ".txt")
        dest.write_text(text, encoding="utf-8")
        print("TEXT", path.name, dest.stat().st_size)


if __name__ == "__main__":
    main()
