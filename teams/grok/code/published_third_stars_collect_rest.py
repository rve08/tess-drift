"""Add remaining opened papers to the published third-star sample."""
from __future__ import annotations

import csv
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "published_third_stars" / "arxiv"
OUT_CSV = ROOT / "published_third_stars.csv"
OUT_MD = ROOT / "published_third_stars.md"

spec = importlib.util.spec_from_file_location(
    "ex", Path(__file__).with_name("published_third_stars_extract.py")
)
ex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex)


def load_rows() -> list[dict[str, str]]:
    with OUT_CSV.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def larger_err(text: str) -> tuple[float | None, float | None]:
    raw = (text or "").replace("−", "-")
    m = re.search(
        r"([-+]?\d+(?:\.\d+)?)_\{([-+]?\d+(?:\.\d+)?)\}\^\{\+?([-+]?\d+(?:\.\d+)?)\}",
        raw,
    )
    if m:
        return float(m.group(1)), max(abs(float(m.group(2))), abs(float(m.group(3))))
    return ex.parse_value(raw)


def extract_borkovits2025b() -> list[dict[str, str]]:
    path = CACHE / "borkovits2025b.html"
    tables = ex.parse_tables(path)
    rows: list[dict[str, str]] = []
    for table in tables:
        if not table or len(table[0]) < 3:
            continue
        tics = [ex.kic_or_tic(c) for c in table[0][1:]]
        tics = [t for t in tics if t]
        if len(tics) != 2:
            continue
        p_row = a_row = e_row = None
        for row in table:
            label = (row[0] if row else "").lower()
            if label.startswith("p") and "day" in label:
                p_row = row
            elif label.startswith("a "):
                a_row = row
            elif label == "e" or label.startswith("e "):
                e_row = row
        if not p_row:
            continue
        vals = [c for c in p_row[1:] if c.strip()]
        if len(vals) < 4:
            continue
        a_vals = [c for c in (a_row or [])[1:] if c.strip()]
        e_vals = [c for c in (e_row or [])[1:] if c.strip()]
        for i, tic in enumerate(tics):
            inner, _ = larger_err(vals[2 * i])
            lap, err = larger_err(vals[2 * i + 1])
            if lap is None:
                continue
            stretch = ""
            swing = ""
            if len(e_vals) >= 2 * i + 2:
                ev, _ = larger_err(e_vals[2 * i + 1])
                stretch = "" if ev is None else f"{ev:.6g}"
            if len(a_vals) >= 2 * i + 2:
                av, _ = larger_err(a_vals[2 * i + 1])
                swing = "" if av is None else f"{av:.6g} Rsun"
            ex.add_row(
                rows,
                paper="Borkovits et al. 2025 arXiv 2510.04565",
                star=f"TIC {tic}",
                lap_d=f"{lap:.8g}",
                lap_err_d="" if err is None else f"{err:.8g}",
                stretch=stretch,
                swing=swing,
                inner_period_d="" if inner is None else f"{inner:.8g}",
                note="opened arXiv HTML photodynamical tables; asymmetric errors stored as the larger side",
            )
    return rows


def extract_zasche2022() -> list[dict[str, str]]:
    path = CACHE / "zasche2022.html"
    rows: list[dict[str, str]] = []
    for table in ex.parse_tables(path):
        head = " ".join(" ".join(r) for r in table[:3]).lower()
        if "outer orbit" not in head and "comment" not in head:
            continue
        for row in table:
            if len(row) < 11:
                continue
            comment = row[-1]
            if "?" in comment:
                continue
            m = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*d outer period", comment)
            if not m:
                continue
            name = re.sub(r"\s+", " ", row[2]).replace("∗", "").replace("*", "").strip() or row[3].strip()
            inner, _ = ex.parse_value(row[6])
            mag, _ = ex.parse_value(row[4])
            lap = float(m.group(1))
            note = "opened arXiv HTML Table 2 comment"
            if mag is not None:
                note += f"; Mag_max {mag}"
            ex.add_row(
                rows,
                paper="Zasche et al. 2022 arXiv 2205.03934 Table 2",
                star=name,
                lap_d=f"{lap:.8g}",
                inner_period_d="" if inner is None else f"{inner:.8g}",
                note=note,
            )
    return rows


def extract_zasche2026() -> list[dict[str, str]]:
    path = CACHE / "zasche2026a.html"
    rows: list[dict[str, str]] = []
    for table in ex.parse_tables(path):
        head = " ".join(table[0]).lower() if table else ""
        if "outer orbit" not in head:
            continue
        for row in table:
            if not row or "mean/eclipsing" not in row[0].lower() or "observed" not in row[0].lower():
                continue
            inner, ierr = ex.parse_value(row[1])
            lap, err = ex.parse_value(row[2])
            if lap is None:
                continue
            ex.add_row(
                rows,
                paper="Borkovits et al. 2026 arXiv 2609.25332 Table 6",
                star="TIC 366240660",
                lap_d=f"{lap:.8g}",
                lap_err_d="" if err is None else f"{err:.8g}",
                inner_period_d="" if inner is None else f"{inner:.8g}",
                note="opened arXiv HTML Table 6; outer lap from ASAS-SN archival data",
            )
    return rows


def main() -> None:
    rows = load_rows()
    # Drop any previous rest-paper rows if rerun.
    keep_prefix = (
        "Borkovits et al. 2025 arXiv 2510.04565",
        "Zasche et al. 2022",
        "Zasche et al. 2026",
        "Borkovits et al. 2026",
        "Borkovits/Zasche",
    )
    rows = [r for r in rows if not r["paper"].startswith(keep_prefix)]

    part = extract_borkovits2025b()
    rows.extend(part)
    ex.write_outputs(rows, f"Entered Borkovits 2025 ten triples: {len(part)} rows. Previous papers kept.")

    part = extract_zasche2022()
    rows.extend(part)
    ex.write_outputs(rows, f"Entered Zasche 2022: {len(part)} rows. Previous papers kept.")

    part = extract_zasche2026()
    rows.extend(part)
    ex.write_outputs(rows, f"Entered arXiv 2609.25332: {len(part)} rows. Previous papers kept.")
    print("DONE rest", len(rows), flush=True)
    for rec in rows[-20:]:
        print(rec["paper"], rec["star"], rec["lap_d"], rec["inner_period_d"], rec["stretch"], rec["swing"], flush=True)


if __name__ == "__main__":
    main()
