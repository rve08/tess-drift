"""Print I/357 data rows: table name, NSS model, period."""
from __future__ import annotations

from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "new_hidden" / "vizier"


def main() -> None:
    for path in sorted(CACHE.glob("i357_*.tsv")):
        print("FILE", path.name)
        table = ""
        header = None
        after_dash = False
        text = path.read_text(encoding="utf-8", errors="replace")
        for ln in text.splitlines():
            if ln.startswith("#Table"):
                table = ln.split(":", 1)[-1].strip()
                header = None
                after_dash = False
                continue
            if ln.startswith("#") or not ln.strip():
                continue
            parts = ln.split("\t")
            if header is None:
                header = parts
                continue
            if not after_dash:
                if parts and set("".join(parts)) <= {"-"}:
                    after_dash = True
                continue
            rec = {header[i]: parts[i].strip() if i < len(parts) else "" for i in range(len(header))}
            print(
                " ",
                table,
                rec.get("Source") or rec.get("GaiaDR3"),
                rec.get("NSSmodel"),
                "Per",
                rec.get("Per") or rec.get("Period"),
            )


if __name__ == "__main__":
    main()
