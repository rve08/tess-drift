"""Print short opened-page snippets for V1175 Her papers."""
from __future__ import annotations

import re
from pathlib import Path

PAGES = Path(__file__).resolve().parents[1] / "cache" / "seven_hidden" / "pages"


def text_of(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="replace")
    raw = re.sub(r"<script[\s\S]*?</script>", " ", raw, flags=re.I)
    raw = re.sub(r"<style[\s\S]*?</style>", " ", raw, flags=re.I)
    raw = re.sub(r"<[^>]+>", " ", raw)
    raw = re.sub(r"\s+", " ", raw)
    return raw


def snippets(path: Path, needle: str, n: int = 6, width: int = 280) -> None:
    text = text_of(path)
    print("FILE", path.name, "len", len(text))
    start = 0
    found = 0
    low = text.lower()
    nd = needle.lower()
    while found < n:
        i = low.find(nd, start)
        if i < 0:
            break
        print(" ", text[max(0, i - 80) : i + width])
        found += 1
        start = i + len(needle)
    if found == 0:
        print("  NO", needle)


def main() -> None:
    snippets(PAGES / "chang2023_iop.html", "V1175 Her", 8)
    snippets(PAGES / "chang2023_iop.html", "third body", 4)
    snippets(PAGES / "chang2023_iop.html", "7.5", 4)
    snippets(PAGES / "lu2018_iop.html", "V1175 Her", 6)
    snippets(PAGES / "lu2018_iop.html", "third", 4)
    snippets(PAGES / "joshi2024.html", "V1175", 6)
    snippets(PAGES / "joshi2024_ar5iv.html", "V1175", 4)
    snippets(PAGES / "arxiv_v1175.html", "V1175", 4)


if __name__ == "__main__":
    main()
