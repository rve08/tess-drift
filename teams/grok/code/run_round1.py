"""Round 1 driver: time the pilot, write deliverables, run injection tests."""
from __future__ import annotations

import csv
import math
import sys
import traceback
from pathlib import Path

import numpy as np

from detect_io import write_csv
from ephemeris import detect, fit_linear_ephemeris, sector_average
from inject import quadratic_drift, sinusoidal_drift
from timing import load_star, time_star

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[1]
CACHE = ROOT / "cache"
PILOT = PROJECT / "data" / "pilot.csv"


def load_pilot():
    with PILOT.open(newline="") as f:
        return list(csv.DictReader(f))


def analyse_curve(tic, lc, t0, period):
    eclipses, meta = time_star(tic, lc, t0, period)
    eph = fit_linear_ephemeris(eclipses)
    sectors = sector_average(eclipses, eph)
    det = detect(sectors)
    return eclipses, meta, eph, sectors, det


def analyse_star(row):
    tic = int(row["tic"])
    t0 = float(row["t0_btjd"])
    period = float(row["period_d"])
    lc = load_star(CACHE, tic)
    return analyse_curve(tic, lc, t0, period)


def fmt(x, nd=6):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return ""
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def run_measure(pilot):
    times_rows = []
    flag_rows = []
    failed_rows = []
    star_cache = {}
    for i, row in enumerate(pilot, 1):
        tic = int(row["tic"])
        print(f"[{i:3d}/100] TIC {tic}", flush=True)
        try:
            lc = load_star(CACHE, tic)
            eclipses, meta, eph, sectors, det = analyse_curve(
                tic, lc, float(row["t0_btjd"]), float(row["period_d"])
            )
            if not any(s["type"] == "p" for s in sectors):
                raise RuntimeError("no sector-averaged primary times")
            star_cache[tic] = (lc, row, det)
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
    return times_rows, flag_rows, failed_rows, star_cache


def run_injection(star_cache):
    """Inject 20/60/200 s drifts into unflagged stars with >=10 primary sectors."""
    candidates = []
    for tic, (lc, row, det) in star_cache.items():
        med_err = det.get("median_err_s", float("nan"))
        p2p = det.get("peak_to_peak_s", float("nan"))
        if det["n_primary_sectors"] >= 10 and not det["flagged"]:
            # the frozen rule needs peak-to-peak >= 5x median error, so the
            # injection sample is the quietest unflagged stars
            if med_err == med_err and med_err > 40:
                continue
            if p2p == p2p and p2p > 150:
                continue
            candidates.append((tic, lc, row, det))
    candidates.sort(key=lambda x: (x[3].get("median_err_s", 1e9), -x[3]["n_primary_sectors"]))
    chosen = candidates[:12]
    amplitudes = [20.0, 60.0, 200.0]
    results = []
    for tic, lc, row, det in chosen:
        t0 = float(row["t0_btjd"])
        period = float(row["period_d"])
        span = float(lc.time.max() - lc.time.min())
        sin_period = max(40.0, span / 2.0)
        for amp in amplitudes:
            for shape, maker in (
                ("quadratic", lambda curve, a=amp: quadratic_drift(curve, a)),
                ("sinusoid", lambda curve, a=amp, p=sin_period: sinusoidal_drift(curve, a, p)),
            ):
                injected = maker(lc)
                try:
                    _, _, _, sectors, det_i = analyse_curve(tic, injected, t0, period)
                    recovered = bool(det_i["flagged"])
                    results.append(
                        {
                            "tic": tic,
                            "shape": shape,
                            "p2p_s": amp,
                            "recovered": recovered,
                            "class": det_i["class"],
                            "delta_bic": det_i["delta_bic"],
                            "peak_to_peak_s": det_i["peak_to_peak_s"],
                            "median_err_s": det_i["median_err_s"],
                            "n_primary_sectors": det_i["n_primary_sectors"],
                            "note": det_i["note"],
                        }
                    )
                    print(
                        f"inject TIC {tic} {shape} {amp:.0f}s -> "
                        f"{'RECOVERED' if recovered else 'miss'} "
                        f"dBIC={det_i['delta_bic']:.1f} p2p={det_i['peak_to_peak_s']:.1f}",
                        flush=True,
                    )
                except Exception as exc:  # noqa: BLE001
                    results.append(
                        {
                            "tic": tic,
                            "shape": shape,
                            "p2p_s": amp,
                            "recovered": False,
                            "class": "",
                            "delta_bic": float("nan"),
                            "peak_to_peak_s": float("nan"),
                            "median_err_s": float("nan"),
                            "n_primary_sectors": 0,
                            "note": f"injection fit failed: {exc}",
                        }
                    )
                    print(f"inject TIC {tic} {shape} {amp:.0f}s FAIL {exc}", flush=True)
    return chosen, results


def write_injection_md(chosen, results, path: Path):
    lines = [
        "# Injection-recovery tests",
        "",
        "Fake drifts were added to real SPOC 120 s light curves by resampling:",
        "`f_new(t) = f_old(t - dt(t))`, so every eclipse moves later by `dt`.",
        "Two drift shapes were used, each with peak-to-peak amplitude 20, 60 and 200 s:",
        "",
        "- quadratic: `dt` is a parabola, zero at mid-baseline and largest at the ends",
        "- sinusoid: one cycle over half the star's observed baseline",
        "",
        "The same bisector pipeline and the frozen detection rule were then run.",
        "A trial counts as recovered if the star is flagged.",
        "Stars were chosen from the measured sample: unflagged on the real data,",
        "at least 10 sectors with a primary time, median error below 40 s,",
        "and real peak-to-peak O-C below 150 s. Up to 12 such stars were used.",
        "The frozen rule requires peak-to-peak O-C of at least 5 times the median error,",
        "and the error floor is 5 s, so a 20 s drift is below the detection threshold",
        "unless the measured scatter is unusually small.",
        "",
        f"Stars used ({len(chosen)}): " + ", ".join(str(t[0]) for t in chosen),
        "",
        "## Recovery counts",
        "",
        "| drift | 20 s | 60 s | 200 s |",
        "|---|---|---|---|",
    ]
    for shape in ("quadratic", "sinusoid"):
        cells = []
        for amp in (20.0, 60.0, 200.0):
            subset = [r for r in results if r["shape"] == shape and r["p2p_s"] == amp]
            n = len(subset)
            k = sum(1 for r in subset if r["recovered"])
            cells.append(f"{k}/{n}")
        lines.append(f"| {shape} | " + " | ".join(cells) + " |")
    lines += ["", "## Per-trial results", "",
              "tic,shape,p2p_s,recovered,class,delta_bic,peak_to_peak_s,median_err_s,n_primary_sectors,note"]
    for r in results:
        lines.append(
            ",".join(
                [
                    str(r["tic"]),
                    r["shape"],
                    f"{r['p2p_s']:.0f}",
                    "yes" if r["recovered"] else "no",
                    r["class"],
                    fmt(r["delta_bic"], 2),
                    fmt(r["peak_to_peak_s"], 2),
                    fmt(r["median_err_s"], 2),
                    str(r["n_primary_sectors"]),
                    '"' + str(r["note"]).replace('"', "'") + '"',
                ]
            )
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    pilot = load_pilot()
    if mode in ("all", "measure"):
        times_rows, flag_rows, failed_rows, star_cache = run_measure(pilot)
        write_csv(
            ROOT / "times.csv",
            times_rows,
            ["tic", "type", "sector", "time_btjd", "cycle", "oc_seconds", "err_seconds", "n_eclipses"],
        )
        write_csv(
            ROOT / "flags.csv",
            flag_rows,
            ["tic", "class", "delta_bic", "peak_to_peak_s", "median_err_s", "r_ps", "note"],
        )
        write_csv(ROOT / "failed.csv", failed_rows, ["tic", "reason"])
        # persist a small summary for NOTES.md
        summary = ROOT / "code" / "measure_summary.txt"
        n_flag = sum(1 for r in flag_rows if r["class"])
        summary.write_text(
            f"measured={len(flag_rows)} failed={len(failed_rows)} flagged={n_flag} "
            f"times_rows={len(times_rows)}\n",
            encoding="utf-8",
        )
        print(summary.read_text(encoding="utf-8"))
    else:
        star_cache = {}

    if mode in ("all", "inject"):
        if not star_cache:
            # reload curves for injection after a measure-only run
            star_cache = {}
            flags = {int(r["tic"]): r for r in csv.DictReader((ROOT / "flags.csv").open(newline=""))}
            failed = {int(r["tic"]) for r in csv.DictReader((ROOT / "failed.csv").open(newline=""))}
            times = list(csv.DictReader((ROOT / "times.csv").open(newline="")))
            for row in pilot:
                tic = int(row["tic"])
                if tic in failed or tic not in flags:
                    continue
                n_p = len({int(t["sector"]) for t in times if int(t["tic"]) == tic and t["type"] == "p"})
                med_err = flags[tic]["median_err_s"]
                p2p = flags[tic]["peak_to_peak_s"]
                det = {
                    "n_primary_sectors": n_p,
                    "flagged": bool(flags[tic]["class"].strip()),
                    "median_err_s": float(med_err) if med_err.strip() else float("nan"),
                    "peak_to_peak_s": float(p2p) if p2p.strip() else float("nan"),
                }
                try:
                    lc = load_star(CACHE, tic)
                except Exception:
                    continue
                star_cache[tic] = (lc, row, det)
        chosen, results = run_injection(star_cache)
        write_injection_md(chosen, results, ROOT / "injection.md")
        print(f"wrote injection.md with {len(results)} trials")


if __name__ == "__main__":
    main()
