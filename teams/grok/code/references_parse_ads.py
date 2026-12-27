"""Parse ADS JSON for 74-grok-a-references."""
from __future__ import annotations

import json
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\references\ads")
OUT = Path(r".\teams\grok\cache\references\ads_summary.txt")


def main() -> None:
    lines = []
    for path in sorted(CACHE.glob("*.json")):
        raw = path.read_text(encoding="utf-8", errors="replace")
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            lines.append(f"## {path.stem}\nNOT JSON: {raw[:200]}\n")
            continue
        docs = data.get("response", {}).get("docs", [])
        lines.append(f"## {path.stem}  n={len(docs)}")
        if not docs:
            lines.append(raw[:400])
            lines.append("")
            continue
        for i, doc in enumerate(docs[:5]):
            authors = doc.get("author") or []
            lines.append(f"- hit {i+1}")
            lines.append(f"  bibcode: {doc.get('bibcode')}")
            lines.append(f"  title: {doc.get('title')}")
            lines.append(f"  year: {doc.get('year')}")
            lines.append(f"  pub: {doc.get('pub')}")
            lines.append(f"  volume: {doc.get('volume')}")
            lines.append(f"  page: {doc.get('page')}")
            lines.append(f"  doi: {doc.get('doi')}")
            lines.append(f"  identifier: {doc.get('identifier')}")
            lines.append(f"  authors ({len(authors)}): {'; '.join(authors[:12])}")
            if len(authors) > 12:
                lines.append(f"  ... +{len(authors)-12} more")
        lines.append("")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(OUT)
    print("\n".join(lines[:80]))


if __name__ == "__main__":
    main()
