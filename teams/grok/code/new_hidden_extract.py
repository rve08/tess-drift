"""Print short VSX/ASAS-SN/GCVS/ATLAS fields from new_hidden cones."""
from __future__ import annotations

from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "new_hidden" / "vizier"


def parse_tsv(path: Path) -> tuple[list[str], list[list[str]]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    header = None
    rows: list[list[str]] = []
    after_dash = False
    for ln in text.splitlines():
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
        if parts and set("".join(parts)) <= {"-"}:
            continue
        rows.append(parts)
    return header or [], rows


def col(header: list[str], row: list[str], *names: str) -> str:
    for name in names:
        if name in header:
            i = header.index(name)
            if i < len(row):
                return row[i].strip()
    return ""


def main() -> None:
    for path in sorted(CACHE.glob("*.tsv")):
        if not path.name.split("_")[0] in {"vsx", "asassn", "gcvs", "atlas", "ogle", "wds", "sb9", "rowan", "k2024", "tgv"}:
            continue
        header, rows = parse_tsv(path)
        print(path.name, "ncols", len(header), "nrows", len(rows), "cols", ",".join(header[:12]))
        for row in rows[:3]:
            bits = []
            for name in (
                "Name",
                "ASAS-SN",
                "GCVS",
                "ATLAS",
                "OID",
                "Type",
                "ML_classification",
                "class",
                "Period",
                "period",
                "Per",
                "RAJ2000",
                "DEJ2000",
                "_RAJ2000",
                "_DEJ2000",
                "GaiaDR3",
                "Source",
            ):
                val = col(header, row, name)
                if val:
                    bits.append(f"{name}={val}")
            print(" ", " | ".join(bits) if bits else row[:8])


if __name__ == "__main__":
    main()
