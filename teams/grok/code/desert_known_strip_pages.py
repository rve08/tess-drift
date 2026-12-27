"""Strip HTML from Gaia pages and print matching lines."""
from __future__ import annotations

import html
import re
from pathlib import Path

PAGES = Path(r".\teams\grok\cache\desert_known\pages")
KEYS = re.compile(
    r"eclips|vari_eclipsing|nss_two_body|known issue|period|Holl|orbit table|disagree|inconsist|wrong",
    re.I,
)


def strip(text: str) -> str:
    text = re.sub(r"(?is)<script.*?>.*?</script>", " ", text)
    text = re.sub(r"(?is)<style.*?>.*?</style>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n", text)
    return text


def main() -> None:
    for path in sorted(PAGES.glob("*.html")):
        raw = path.read_text(encoding="utf-8", errors="replace")
        if raw.startswith("{"):
            print(f"=== {path.name} FAILED JSON ===")
            print(raw[:300])
            continue
        text = strip(raw)
        out = path.with_suffix(".txt")
        out.write_text(text, encoding="utf-8")
        print(f"=== {path.name} chars={len(text)} ===")
        hits = [ln.strip() for ln in text.splitlines() if KEYS.search(ln)]
        for ln in hits[:40]:
            print(ln[:240])


if __name__ == "__main__":
    main()
