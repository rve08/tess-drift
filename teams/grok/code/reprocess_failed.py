"""Retry stars that failed the first measurement pass and merge the results."""
from __future__ import annotations

import csv
from pathlib import Path

from detect_io import write_csv
from run_round1 import analyse_star, fmt, load_pilot

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    pilot = {r["tic"]: r for r in load_pilot()}
    failed = read_csv(ROOT / "failed.csv")
    times = read_csv(ROOT / "times.csv")
    flags = read_csv(ROOT / "flags.csv")
    still_failed = []
    recovered = 0
    for row in failed:
        tic = row["tic"]
        print(f"retry TIC {tic}", flush=True)
        try:
            eclipses, meta, eph, sectors, det = analyse_star(pilot[tic])
            if not any(s["type"] == "p" for s in sectors):
                raise RuntimeError("no sector-averaged primary times")
            for s in sectors:
                times.append(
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
            flags.append(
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
            recovered += 1
            print(
                f"  recovered sectors p/s={det['n_primary_sectors']}/{det['n_secondary_sectors']} "
                f"class={det['class'] or '-'}",
                flush=True,
            )
        except Exception as exc:  # noqa: BLE001
            still_failed.append({"tic": tic, "reason": f"{type(exc).__name__}: {exc}"})
            print(f"  still failed: {exc}", flush=True)

    times.sort(key=lambda r: (int(r["tic"]), r["type"], int(r["sector"])))
    flags.sort(key=lambda r: int(r["tic"]))
    write_csv(
        ROOT / "times.csv",
        times,
        ["tic", "type", "sector", "time_btjd", "cycle", "oc_seconds", "err_seconds", "n_eclipses"],
    )
    write_csv(
        ROOT / "flags.csv",
        flags,
        ["tic", "class", "delta_bic", "peak_to_peak_s", "median_err_s", "r_ps", "note"],
    )
    write_csv(ROOT / "failed.csv", still_failed, ["tic", "reason"])
    print(f"recovered={recovered} still_failed={len(still_failed)} times_rows={len(times)}")


if __name__ == "__main__":
    main()
