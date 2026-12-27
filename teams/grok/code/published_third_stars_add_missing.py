"""Add Hajdu 2019 rows skipped by the short-ID filter, plus second LTTE laps."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "published_third_stars.csv"
POS = ROOT / "cache" / "published_third_stars" / "positions.csv"
IDENT = ROOT / "cache" / "published_third_stars" / "pos" / "ogle_ident.dat"
ECL = ROOT / "cache" / "published_third_stars" / "pos" / "ogle_ecl.dat"


def sexa_to_deg(ra: str, dec: str) -> tuple[float, float]:
    rh, rm, rs = [float(x) for x in ra.replace(":", " ").split()]
    sign = -1.0 if dec.startswith("-") else 1.0
    dd, dm, ds = [float(x) for x in dec.replace("+", "").replace("-", "").replace(":", " ").split()]
    return 15.0 * (rh + rm / 60.0 + rs / 3600.0), sign * (dd + dm / 60.0 + ds / 3600.0)


def ogle_pos(name: str) -> dict[str, str]:
    ident_line = ""
    for line in IDENT.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(name):
            ident_line = line
            break
    if not ident_line:
        raise SystemExit(f"no ident row for {name}")
    ra = f"{ident_line[25:27]} {ident_line[28:30]} {ident_line[31:36]}"
    dec = f"{ident_line[37]}{ident_line[38:40]} {ident_line[41:43]} {ident_line[44:48]}"
    rad, decd = sexa_to_deg(ra, dec)
    mag = ""
    for line in ECL.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(name):
            mag = line.split()[1]
            break
    return {
        "star": name,
        "ra": f"{rad:.8f}",
        "dec": f"{decd:.8f}",
        "paper_mag": mag,
        "mag_kind": "V" if mag and mag != "-" else "",
        "g_paper": "",
        "pos_src": "opened OGLE ident.dat",
        "fail": "",
    }


def main() -> None:
    with SAMPLE.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
        fields = list(rows[0].keys())
    have = {(r["paper"], r["star"], r["lap_d"]) for r in rows}

    extra = [
        # Opened arXiv 1903.00674 Table 2 / VizieR table2
        ("OGLE-BLG-ECL-000065", "2050.5", "197.6", "0.56", "31.6 Rsun", "0.212209"),
        ("OGLE-BLG-ECL-000072", "2240.5", "637.2", "0.59", "72.5 Rsun", "0.213604"),
        ("OGLE-BLG-ECL-000074", "1207.2", "70.3", "0.77", "64.1 Rsun", "0.198408"),
        ("OGLE-BLG-ECL-000106", "2154.3", "886.4", "0.08", "37.0 Rsun", "0.218233"),
    ]
    for star, lap, err, stretch, swing, inner in extra:
        key = ("Hajdu et al. 2019 arXiv 1903.00674", star, lap)
        if key in have:
            continue
        rows.append(
            {
                "paper": "Hajdu et al. 2019 arXiv 1903.00674",
                "star": star,
                "lap_d": lap,
                "lap_err_d": err,
                "stretch": stretch,
                "swing": swing,
                "inner_period_d": inner,
                "baseline_d": "",
                "n_laps": "",
                "gaia_dr4": "",
                "sep_arcsec": "",
                "g_mag": "",
                "gaia_outer_d": "",
                "gaia_outer_err_d": "",
                "gaia_solution": "",
                "dr3_outer_d": "",
                "compare": "",
                "note": "opened arXiv HTML Table 2 and VizieR J/MNRAS/485/2562/table2; paper gives no single observing baseline in days",
            }
        )

    second = [
        # Opened arXiv 1903.00674 Table 4 d rows / VizieR table4 P3
        ("OGLE-BLG-ECL-136469", "1633.45", "115.30", "0.23", "45.26 Rsun", "0.681115"),
        ("OGLE-BLG-ECL-153291", "2077.10", "339.21", "0.16", "46.27 Rsun", "0.283085"),
        ("OGLE-BLG-ECL-165849", "2026.46", "298.60", "0.3", "203.77 Rsun", "0.276678"),
        ("OGLE-BLG-ECL-259162", "2036.21", "224.98", "0.30", "188.41 Rsun", "0.35592"),
    ]
    for star, lap, err, stretch, swing, inner in second:
        key = ("Hajdu et al. 2019 arXiv 1903.00674", star, lap)
        if key in have:
            continue
        rows.append(
            {
                "paper": "Hajdu et al. 2019 arXiv 1903.00674",
                "star": star,
                "lap_d": lap,
                "lap_err_d": err,
                "stretch": stretch,
                "swing": swing,
                "inner_period_d": inner,
                "baseline_d": "",
                "n_laps": "",
                "gaia_dr4": "",
                "sep_arcsec": "",
                "g_mag": "",
                "gaia_outer_d": "",
                "gaia_outer_err_d": "",
                "gaia_solution": "",
                "dr3_outer_d": "",
                "compare": "",
                "note": "opened arXiv HTML Table 4 second LTTE lap; VizieR J/MNRAS/485/2562/table4 P3; paper gives no single observing baseline in days",
            }
        )

    with SAMPLE.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    with POS.open(encoding="utf-8", newline="") as fh:
        pos_rows = list(csv.DictReader(fh))
        pos_fields = list(pos_rows[0].keys())
    have_pos = {r["star"] for r in pos_rows}
    for star, *_rest in extra:
        if star not in have_pos:
            pos_rows.append(ogle_pos(star))
    with POS.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=pos_fields)
        writer.writeheader()
        writer.writerows(pos_rows)

    under = sum(1 for r in rows if r.get("lap_d") and float(r["lap_d"]) < 3000)
    print("rows", len(rows), "under3000", under, "positions", len(pos_rows), flush=True)


if __name__ == "__main__":
    main()
