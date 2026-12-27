"""Round 1c driver: time data/extended.csv with the unchanged Round 1 pipeline.

timing.py and ephemeris.py are imported, not edited. Injection is not repeated.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

from detect_io import write_csv
from run_round1 import CACHE, analyse_curve, fmt
from timing import load_star

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[1]
EXTENDED = PROJECT / "data" / "extended.csv"


def load_extended():
    with EXTENDED.open(newline="") as f:
        return list(csv.DictReader(f))


def run_measure(rows):
    times_rows = []
    flag_rows = []
    failed_rows = []
    n = len(rows)
    for i, row in enumerate(rows, 1):
        tic = int(row["tic"])
        print(f"[{i:3d}/{n}] TIC {tic}", flush=True)
        try:
            lc = load_star(CACHE, tic)
            eclipses, meta, eph, sectors, det = analyse_curve(
                tic, lc, float(row["t0_btjd"]), float(row["period_d"])
            )
            if not any(s["type"] == "p" for s in sectors):
                raise RuntimeError("no sector-averaged primary times")
            for s in sectors:
                times_rows.append(
                    {
                        "tic": tic,
                        "type": s["type"],
                        "sector": s["sector"],
                        "time_btjd": f"{s['time_btjd']:.8f}",
                        "cycle": s["cycle"],
                        "oc_seconds": f"{s['oc_seconds']:.4f}",
                        "err_seconds": f"{s['err_seconds']:.4f}",
                        "n_eclipses": s["n_eclipses"],
                    }
                )
            flag_rows.append(
                {
                    "tic": tic,
                    "class": det["class"],
                    "delta_bic": fmt(det["delta_bic"], 3),
                    "peak_to_peak_s": fmt(det["peak_to_peak_s"], 3),
                    "median_err_s": fmt(det["median_err_s"], 3),
                    "r_ps": fmt(det["r_ps"], 4),
                    "note": det["note"],
                }
            )
            print(
                f"         sectors p/s={det['n_primary_sectors']}/{det['n_secondary_sectors']} "
                f"dBIC={fmt(det['delta_bic'],1)} class={det['class'] or '-'} "
                f"P={eph['period']:.8f}",
                flush=True,
            )
        except Exception as exc:  # noqa: BLE001
            reason = f"{type(exc).__name__}: {exc}"
            failed_rows.append({"tic": tic, "reason": reason})
            print(f"         FAIL {reason}", flush=True)
    return times_rows, flag_rows, failed_rows


def main():
    rows = load_extended()
    times_rows, flag_rows, failed_rows = run_measure(rows)
    write_csv(
        ROOT / "times_extended.csv",
        times_rows,
        ["tic", "type", "sector", "time_btjd", "cycle", "oc_seconds", "err_seconds", "n_eclipses"],
    )
    write_csv(
        ROOT / "flags_extended.csv",
        flag_rows,
        ["tic", "class", "delta_bic", "peak_to_peak_s", "median_err_s", "r_ps", "note"],
    )
    write_csv(ROOT / "failed_extended.csv", failed_rows, ["tic", "reason"])
    n_flag = sum(1 for r in flag_rows if r["class"])
    summary = ROOT / "code" / "measure_extended_summary.txt"
    summary.write_text(
        f"measured={len(flag_rows)} failed={len(failed_rows)} flagged={n_flag} "
        f"times_rows={len(times_rows)}\n",
        encoding="utf-8",
    )
    print(summary.read_text(encoding="utf-8"))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
