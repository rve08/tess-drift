"""Print remaining short catalogue fields."""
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


def col(header: list[str], row: list[str], name: str) -> str:
    if name not in header:
        return ""
    i = header.index(name)
    return row[i].strip() if i < len(row) else ""


def main() -> None:
    for tic in ["130734172", "152177726", "22042280", "373241833", "380393525", "79180548"]:
        path = CACHE / f"asassn_{tic}.tsv"
        header, rows = parse_tsv(path)
        if rows:
            print("ASASSN", tic, col(header, rows[0], "ASASSN-V"), col(header, rows[0], "Type"), col(header, rows[0], "Per"))
        path = CACHE / f"atlas_{tic}.tsv"
        header, rows = parse_tsv(path)
        if rows:
            print(
                "ATLAS",
                tic,
                col(header, rows[0], "ATOID"),
                "fp-period",
                col(header, rows[0], "fp-period"),
                "fp-lngfitper",
                col(header, rows[0], "fp-lngfitper"),
            )
        path = CACHE / f"gcvs_{tic}.tsv"
        header, rows = parse_tsv(path)
        if rows:
            print("GCVS", tic, col(header, rows[0], "GCVS"), col(header, rows[0], "VarType"), col(header, rows[0], "Period"))


if __name__ == "__main__":
    main()
