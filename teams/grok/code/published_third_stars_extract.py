"""Extract published third-star laps from opened arXiv HTML tables."""
from __future__ import annotations

import csv
import html
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "published_third_stars" / "arxiv"
OUT_CSV = ROOT / "published_third_stars.csv"
OUT_MD = ROOT / "published_third_stars.md"
FIELDS = [
    "paper",
    "star",
    "lap_d",
    "lap_err_d",
    "stretch",
    "swing",
    "inner_period_d",
    "baseline_d",
    "n_laps",
    "gaia_dr4",
    "sep_arcsec",
    "g_mag",
    "gaia_outer_d",
    "gaia_outer_err_d",
    "gaia_solution",
    "dr3_outer_d",
    "compare",
    "note",
]


class TableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tables: list[list[list[str]]] = []
        self._table: list[list[str]] | None = None
        self._row: list[str] | None = None
        self._cell: list[str] | None = None
        self._skip = 0
        self._math = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ad = dict(attrs)
        cls = ad.get("class") or ""
        if tag == "table" and "ltx_equation" not in cls:
            self._table = []
        elif tag == "tr" and self._table is not None:
            self._row = []
        elif tag in {"td", "th"} and self._row is not None:
            self._cell = []
        elif self._cell is not None and ("ltx_note" in cls or tag == "cite"):
            self._skip += 1
        elif tag == "math" and self._cell is not None:
            if ad.get("alttext"):
                self._cell.append(ad["alttext"] or "")
            self._math = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "math":
            self._math = False
        elif tag in {"span", "cite", "sup"} and self._skip:
            self._skip -= 1
        elif tag in {"td", "th"} and self._cell is not None and self._row is not None:
            text = html.unescape("".join(self._cell))
            text = re.sub(r"\s+", " ", text).strip()
            self._row.append(text)
            self._cell = None
        elif tag == "tr" and self._row is not None and self._table is not None:
            if any(self._row):
                self._table.append(self._row)
            self._row = None
        elif tag == "table" and self._table is not None:
            if self._table:
                self.tables.append(self._table)
            self._table = None

    def handle_data(self, data: str) -> None:
        if self._skip or self._math or self._cell is None:
            return
        self._cell.append(data)


def parse_tables(path: Path) -> list[list[list[str]]]:
    parser = TableParser()
    parser.feed(path.read_text(encoding="utf-8", errors="replace"))
    return parser.tables


NUM = r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?"


def parse_value(text: str) -> tuple[float | None, float | None]:
    raw = (text or "").replace("−", "-").replace("–", "-")
    raw = raw.replace("\\pm", "±").replace("+/-", "±")
    raw = re.sub(r"\s+", " ", raw).strip()
    if not raw:
        return None, None
    m = re.search(rf"({NUM})\s*\(\s*({NUM})\s*\)", raw)
    if m:
        val = float(m.group(1))
        err_s = m.group(2)
        if "." in err_s:
            err = float(err_s)
        else:
            decimals = len(m.group(1).split(".")[1]) if "." in m.group(1) else 0
            err = float(err_s) * (10 ** (-decimals) if decimals else 1.0)
        return val, err
    m = re.search(rf"({NUM})\s*±\s*({NUM})", raw)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.search(rf"({NUM}).*\+\s*({NUM}).*-\s*({NUM})", raw)
    if m:
        return float(m.group(1)), max(float(m.group(2)), float(m.group(3)))
    m = re.search(rf"^({NUM})\s*±\s*$", raw)
    if m:
        return float(m.group(1)), None
    m = re.search(rf"^({NUM})$", raw)
    if m:
        return float(m.group(1)), None
    m = re.search(rf"({NUM})", raw)
    if m:
        return float(m.group(1)), None
    return None, None


def pair_pm(row: list[str], idx: int) -> tuple[float | None, float | None]:
    if idx >= len(row):
        return None, None
    val, err = parse_value(row[idx])
    mark = row[idx].replace("\\pm", "±")
    if val is not None and err is None and idx + 1 < len(row) and "±" in mark:
        nxt, _ = parse_value(row[idx + 1])
        err = nxt
    return val, err


def kic_or_tic(text: str) -> str:
    m = re.search(r"\d{5,}", text.replace(" ", ""))
    return m.group(0) if m else ""


def empty_row() -> dict[str, str]:
    return {k: "" for k in FIELDS}


def n_laps(baseline: str, lap: str) -> str:
    try:
        b = float(baseline)
        p = float(lap)
        if p > 0:
            return f"{b / p:.4f}"
    except ValueError:
        return ""
    return ""


def add_row(rows: list[dict[str, str]], **kwargs: str) -> None:
    rec = empty_row()
    rec.update({k: ("" if v is None else str(v)) for k, v in kwargs.items()})
    if rec["baseline_d"] and rec["lap_d"]:
        rec["n_laps"] = n_laps(rec["baseline_d"], rec["lap_d"])
    rows.append(rec)


def write_outputs(rows: list[dict[str, str]], note: str) -> None:
    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    kept = [r for r in rows if r["lap_d"] and float(r["lap_d"]) < 3000]
    OUT_MD.write_text(
        "# Published third-star laps versus Gaia DR4\n\n"
        "Grok, 2026-12-26. Job `59-grok-b-published-third-stars`.\n\n"
        "Rule fixed before target papers: `teams/grok/RULE_published_third_stars.md`, "
        "SHA-256 `D18EA5A84BE910650A250721C7B71B8F380F53F02A40419BF19D3B82FF2B7544`.\n\n"
        f"{note}\n\n"
        f"Rows collected so far: {len(rows)}. Rows with lap under 3000 d: {len(kept)}.\n",
        encoding="utf-8",
    )
    print("SAVED", len(rows), "kept", len(kept), flush=True)


def looks_like_header(row: list[str]) -> bool:
    blob = " ".join(row).lower()
    return any(
        k in blob
        for k in (
            "kic no",
            "tic no",
            "(day)",
            "[days]",
            "[day]",
            "parameter",
            "unit",
            "morph",
            "system",
        )
    )


def borkovits2016_baseline(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for table in parse_tables(path):
        head = " ".join(" ".join(r) for r in table[:3]).lower()
        if "data length" not in head:
            continue
        for row in table:
            star = kic_or_tic(row[0] if row else "")
            if not star or len(row) < 7:
                continue
            val, _ = parse_value(row[6])
            if val is not None:
                out[star] = f"{val:.0f}"
    return out


def extract_borkovits_family(
    path: Path,
    paper: str,
    prefix: str,
    baseline_map: dict[str, str] | None,
    default_baseline: str,
) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    for table in parse_tables(path):
        head = " ".join(table[0]).lower() if table else ""
        if "p_{2}" not in head:
            continue
        if "data length" in head or "p_{\\mathrm{anom}}" in head or "p_anom" in head:
            continue
        body = [r for r in table if r and not looks_like_header(r) and kic_or_tic(r[0])]
        if not body:
            continue
        if "delta" in head or "\\delta" in head:
            # P1, dP1, P2, a, e
            p2_i, a_i, e_i = 3, 4, 5
        else:
            # P1, P2, a, e
            p2_i, a_i, e_i = 2, 3, 4
        for row in body:
            star = kic_or_tic(row[0])
            if not star or star in seen or p2_i >= len(row):
                continue
            if paper.startswith("Borkovits et al. 2016") and star in {
                "10855535",
                "8045121",
                "8563964",
                "12508348",
                "11825204",
                "6287172",
                "7375612",
                "9612468",
            }:
                continue
            lap, err = parse_value(row[p2_i])
            if lap is None or lap <= 0:
                continue
            inner, _ = parse_value(row[1])
            stretch = ""
            swing = ""
            if e_i < len(row):
                e, _ = parse_value(row[e_i])
                stretch = "" if e is None else f"{e:.6g}"
            if a_i < len(row):
                a, _ = parse_value(row[a_i])
                swing = "" if a is None else f"{a:.6g} Rsun"
            base = default_baseline
            if baseline_map and star in baseline_map:
                base = baseline_map[star]
            add_row(
                rows,
                paper=paper,
                star=f"{prefix} {star}",
                lap_d=f"{lap:.8g}",
                lap_err_d="" if err is None else f"{err:.8g}",
                stretch=stretch,
                swing=swing,
                inner_period_d="" if inner is None else f"{inner:.8g}",
                baseline_d=base,
                note="opened arXiv HTML table",
            )
            seen.add(star)
    return rows


def extract_conroy(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    for table in parse_tables(path):
        head = " ".join(" ".join(r) for r in table[:2]).lower()
        if "p_{3}" not in head or "ltte" not in head:
            continue
        for row in table:
            if not row or looks_like_header(row):
                continue
            star = kic_or_tic(row[0])
            if not star or star in seen or len(row) < 4:
                continue
            inner, _ = parse_value(row[2])
            lap, err = parse_value(row[3])
            if lap is None or lap < 10:
                continue
            stretch = ""
            swing = ""
            if len(row) > 4:
                e, _ = parse_value(row[4])
                stretch = "" if e is None else f"{e:.6g}"
            if len(row) > 5:
                a, _ = parse_value(row[5])
                swing = "" if a is None else f"{a:.6g} s"
            add_row(
                rows,
                paper="Conroy et al. 2014 arXiv 1306.0512 Table 4",
                star=f"KIC {star}",
                lap_d=f"{lap:.8g}",
                lap_err_d="" if err is None else f"{err:.8g}",
                stretch=stretch,
                swing=swing,
                inner_period_d="" if inner is None else f"{inner:.8g}",
                note="opened arXiv HTML Table 4; paper says data through Q16 but gives no single baseline in days",
            )
            seen.add(star)
    return rows


def extract_hajdu2019(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    for table in parse_tables(path):
        head = " ".join(" ".join(r) for r in table[:2]).lower()
        if "p_{2}" not in head:
            continue
        for row in table:
            if not row or looks_like_header(row):
                continue
            star = kic_or_tic(row[0])
            if not star or len(star) < 4 or star in seen:
                continue
            # ID, T0, P1, P2±, err, a±, err, e±, err
            if len(row) < 8:
                continue
            p1, _ = parse_value(row[2])
            lap, err = pair_pm(row, 3)
            swing_v, _ = pair_pm(row, 5)
            stretch_v, _ = pair_pm(row, 7)
            if lap is None or p1 is None or p1 > 20:
                continue
            add_row(
                rows,
                paper="Hajdu et al. 2019 arXiv 1903.00674",
                star=f"OGLE-BLG-ECL-{int(star):06d}",
                lap_d=f"{lap:.8g}",
                lap_err_d="" if err is None else f"{err:.8g}",
                stretch="" if stretch_v is None else f"{stretch_v:.6g}",
                swing="" if swing_v is None else f"{swing_v:.6g} Rsun",
                inner_period_d=f"{p1:.8g}",
                note="opened arXiv HTML table; paper gives no single observing baseline in days",
            )
            seen.add(star)
    return rows


def extract_hajdu2022(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    for table in parse_tables(path):
        head = " ".join(" ".join(r) for r in table[:2]).lower()
        if "p_{2}" not in head:
            continue
        for row in table:
            if not row or looks_like_header(row):
                continue
            star = kic_or_tic(row[0])
            if not star or star in seen or len(row) < 5:
                continue
            p1, _ = parse_value(row[1])
            lap, err = parse_value(row[2])
            swing_v, _ = parse_value(row[3])
            stretch_v, _ = parse_value(row[4])
            if lap is None or p1 is None:
                continue
            add_row(
                rows,
                paper="Hajdu et al. 2022 arXiv 2110.02391",
                star=f"OGLE-BLG-ECL-{int(star):06d}",
                lap_d=f"{lap:.8g}",
                lap_err_d="" if err is None else f"{err:.8g}",
                stretch="" if stretch_v is None else f"{stretch_v:.6g}",
                swing="" if swing_v is None else f"{swing_v:.6g} Rsun",
                inner_period_d=f"{p1:.8g}",
                note="opened arXiv HTML table; asymmetric errors stored as the larger side",
            )
            seen.add(star)
    return rows


def extract_zasche2020(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for table in parse_tables(path):
        head = " ".join(" ".join(r) for r in table[:2]).lower()
        if "p_{3}" not in head:
            continue
        for row in table:
            if len(row) < 8 or looks_like_header(row):
                continue
            name = row[0].strip()
            if not name or name.lower() in {"parameter", "unit"}:
                continue
            inner, _ = parse_value(row[2])
            lap_yr, err_yr = parse_value(row[3])
            swing_v, _ = parse_value(row[4])
            stretch_v, _ = parse_value(row[7])
            if lap_yr is None or inner is None:
                continue
            lap = lap_yr * 365.25
            err = None if err_yr is None else err_yr * 365.25
            add_row(
                rows,
                paper="Zasche et al. 2020 arXiv 2012.03614 Table 2",
                star=name,
                lap_d=f"{lap:.8g}",
                lap_err_d="" if err is None else f"{err:.8g}",
                stretch="" if stretch_v is None else f"{stretch_v:.6g}",
                swing="" if swing_v is None else f"{swing_v:.6g} d",
                inner_period_d=f"{inner:.8g}",
                note="opened arXiv HTML Table 2; outer lap published in years, converted with 365.25 d/yr",
            )
    return rows


def extract_zasche2024(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for table in parse_tables(path):
        head = " ".join(" ".join(r) for r in table[:2]).lower()
        if "p_{3}" not in head:
            continue
        for row in table:
            if len(row) < 9 or looks_like_header(row):
                continue
            name = row[0].strip()
            if not name or name.lower() in {"system"}:
                continue
            inner, _ = parse_value(row[2])
            lap_yr, err_yr = parse_value(row[6])
            swing_v, _ = parse_value(row[7])
            stretch_v, _ = parse_value(row[8])
            if lap_yr is None or inner is None:
                continue
            lap = lap_yr * 365.25
            err = None if err_yr is None else err_yr * 365.25
            add_row(
                rows,
                paper="Zasche et al. 2024 arXiv 2403.16657 Table 3",
                star=name,
                lap_d=f"{lap:.8g}",
                lap_err_d="" if err is None else f"{err:.8g}",
                stretch="" if stretch_v is None else f"{stretch_v:.6g}",
                swing="" if swing_v is None else f"{swing_v:.6g} d",
                inner_period_d=f"{inner:.8g}",
                note="opened arXiv HTML Table 3; outer lap published in years, converted with 365.25 d/yr",
            )
    return rows


def main() -> None:
    rows: list[dict[str, str]] = []

    b16 = CACHE / "borkovits2016.html"
    base16 = borkovits2016_baseline(b16)
    part = extract_borkovits_family(
        b16, "Borkovits et al. 2016 arXiv 1510.08272", "KIC", base16, ""
    )
    rows.extend(part)
    write_outputs(rows, f"Entered Borkovits 2016: {len(part)} rows from opened HTML tables.")

    part = extract_conroy(CACHE / "conroy2014.html")
    rows.extend(part)
    write_outputs(rows, f"Entered Conroy 2014: {len(part)} rows. Previous papers kept.")

    part = extract_hajdu2019(CACHE / "hajdu2019.html")
    rows.extend(part)
    write_outputs(rows, f"Entered Hajdu 2019: {len(part)} rows. Previous papers kept.")

    part = extract_hajdu2022(CACHE / "hajdu2022.html")
    rows.extend(part)
    write_outputs(rows, f"Entered Hajdu 2022: {len(part)} rows. Previous papers kept.")

    part = extract_borkovits_family(
        CACHE / "mitnyan2024.html",
        "Mitnyan et al. 2024 arXiv 2402.01486",
        "TIC",
        None,
        "1278",
    )
    rows.extend(part)
    write_outputs(rows, f"Entered Mitnyan 2024: {len(part)} rows. Previous papers kept.")

    part = extract_borkovits_family(
        CACHE / "borkovits2025.html",
        "Borkovits et al. 2025 arXiv 2502.09480",
        "KIC",
        None,
        "",
    )
    rows.extend(part)
    write_outputs(rows, f"Entered Borkovits 2025 Kepler revisit: {len(part)} rows. Previous papers kept.")

    part = extract_zasche2020(CACHE / "zasche2020.html")
    rows.extend(part)
    write_outputs(rows, f"Entered Zasche 2020: {len(part)} rows. Previous papers kept.")

    part = extract_zasche2024(CACHE / "zasche2024.html")
    rows.extend(part)
    write_outputs(rows, f"Entered Zasche 2024: {len(part)} rows. Previous papers kept.")

    print("DONE extract", len(rows), flush=True)


if __name__ == "__main__":
    main()
