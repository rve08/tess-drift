"""Measure sector-averaged primary and secondary eclipse times for all pilot stars.

Usage:
    python run_measure.py                 # all 100 pilot stars, process pool
    python run_measure.py 25078924 ...    # selected TIC IDs, sequential

Outputs (in cache/):
    measurements.csv   one row per successful primary/secondary sector shift
    diagnostics.csv    per-star/per-sector fit diagnostics incl. failures
    run_measure.log    console log
Then run make_tables.py to fit the shared linear ephemeris and make the
deliverable times.csv / flags.csv / failed.csv.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import os
import pathlib
import sys
import time
import traceback

import numpy as np
import pandas as pd

import timing_core as tc


TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]
CACHE = TEAM / "cache"
LCDIR = CACHE / "lc"
PILOT = ROOT / "data" / "pilot.csv"


def sector_of(path: pathlib.Path) -> int:
    return int(path.name.split("-s")[1][:4])


def process_star(tic: int, injection=None,
                 flux_column: str = "PDCSAP_FLUX",
                 err_column: str = "PDCSAP_FLUX_ERR") -> dict:
    pilot = pd.read_csv(PILOT, dtype={"tic": int}).set_index("tic")
    row = pilot.loc[tic]
    P, t0 = float(row.period_d), float(row.t0_btjd)
    morph = float(row.morph)
    half = tc.half_window(morph)
    R = tc.search_radius(half)
    nphase = tc.n_phase_bins(half)
    files = sorted((LCDIR / str(tic)).glob("*.fits"))
    diag = []
    measurements = []
    status = dict(
        tic=int(tic), n_files=len(files), half=half, R=R, nphase=nphase,
        status="", reason="",
    )
    if not files:
        status["status"] = "failed"
        status["reason"] = "no downloaded light curves"
        return dict(status=status, measurements=measurements, diagnostics=diag)

    data = {}
    dets = {}
    for f in files:
        sector = sector_of(f)
        try:
            t, y, e = tc.load_sector(f, flux_column, err_column)
        except Exception as exc:
            diag.append(dict(tic=int(tic), sector=sector, type="",
                             ok=False, reason=f"FITS read: {type(exc).__name__}: {exc}"))
            continue
        if injection is not None:
            # Injection test hook: warp the time axis by a known per-sector
            # offset (seconds).  The flux values themselves are untouched.
            delta_s = float(injection(int(tic), int(sector), t))
            t = t + delta_s / 86400.0
        if len(t) < 200:
            diag.append(dict(tic=int(tic), sector=sector, type="",
                             ok=False, reason=f"only {len(t)} quality-zero finite points"))
            continue
        det = tc.detect_dips(t, y, t0, P, half, nphase)
        if det is None:
            diag.append(dict(tic=int(tic), sector=sector, type="",
                             ok=False, reason="folded profile detection failed"))
            continue
        data[sector] = (t, y, e)
        dets[sector] = det
        diag.append(dict(
            tic=int(tic), sector=sector, type="detect", ok=True, reason="",
            p_phase=det["p_phase"], p_prom=det["p_prom"],
            s_phase=det["s_phase"], s_prom=det["s_prom"],
            primary_snr=det["primary_snr"], secondary_snr=det["secondary_snr"],
            n_dips=det["n_dips"], sec_detected=det["sec_detected"],
        ))
    if not data:
        status["status"] = "failed"
        status["reason"] = "no usable sectors after reading/dip detection"
        return dict(status=status, measurements=measurements, diagnostics=diag)

    # Common secondary phase relative to primary, from sectors where the raw
    # folded profile shows a significant second dip.
    sec_ds = [float(tc.wrap(dets[s]["s_phase"] - dets[s]["p_phase"]))
              for s in data if dets[s]["sec_detected"]]
    q_global = tc.circular_median_phase(sec_ds) if len(sec_ds) >= 2 else None
    status["n_sec_detected_sectors"] = len(sec_ds)
    status["q_global"] = q_global

    # Per-sector detrending and folded residual profiles.  The masking uses
    # this sector's own folded dip phases, so even a large phase drift does
    # not cause the eclipse to be treated as a baseline trend.
    profiles = {}
    for s in data:
        t, y, e = data[s]
        det = dets[s]
        p_phase = det["p_phase"]
        s_mask = float(tc.wrap(p_phase + (q_global if q_global is not None else 0.5)))
        try:
            yd, _ = tc.time_detrend(
                t, y, e, t0, P, [p_phase, s_mask], half, degree=3, gap=0.5
            )
            prof = tc.phase_bins(t, yd, e, t0, P, nphase)
            if len(prof) < 40:
                raise ValueError(f"only {len(prof)} phase bins")
            ph, r, w, base, rms = tc.subtract_fourier(
                prof, [p_phase, s_mask], half, order=3
            )
            profiles[s] = (ph, r, w)
            diag.append(dict(
                tic=int(tic), sector=s, type="prepare", ok=True, reason="",
                n_bins=len(prof), baseline_rms=rms,
            ))
        except Exception as exc:
            diag.append(dict(
                tic=int(tic), sector=s, type="prepare", ok=False,
                reason=f"{type(exc).__name__}: {exc}",
            ))

    if not profiles:
        status["status"] = "failed"
        status["reason"] = "all sector profiles failed preprocessing"
        return dict(status=status, measurements=measurements, diagnostics=diag)

    def record_results(kind, res, center):
        ok_count = 0
        for s, rr in res.items():
            t = data[s][0]
            ok = bool(rr["ok"])
            diag.append(dict(
                tic=int(tic), sector=s, type=kind, ok=ok,
                reason=rr.get("reason", ""), p_phase=None, p_prom=None,
                s_phase=None, s_prom=None, primary_snr=None,
                secondary_snr=None, n_dips=None, sec_detected=None,
                n_bins=None, baseline_rms=None,
                shift_phase=rr["shift"], total_phase=rr["total_phase"],
                delta_phase=rr["delta"], err_phase=rr["err_phase"],
                chi2=rr["chi2"], ndata=rr["ndata"], dof=rr["dof"],
                scale=rr["scale"], pinned=rr["pinned"],
            ))
            if not ok:
                continue
            raw_err_s = float(rr["err_phase"] * P * 86400.0)
            if not np.isfinite(raw_err_s) or raw_err_s <= 0:
                continue
            total_phase = float(rr["total_phase"])
            tmid = float(np.median(t))
            n = int(round((tmid - t0) / P - total_phase))
            t_meas = float(t0 + (n + total_phase) * P)
            if not (t.min() - P < t_meas < t.max() + P):
                diag[-1]["ok"] = False
                diag[-1]["reason"] = "representative epoch outside sector"
                continue
            n_ecl, within, kk = tc.eclipse_cycles(t, t0, P, total_phase, half)
            if n_ecl < 1:
                diag[-1]["ok"] = False
                diag[-1]["reason"] = "no eclipse cycles with data"
                continue
            measurements.append(dict(
                tic=int(tic), type=kind, sector=int(s), time_btjd=t_meas,
                cycle=int(n), raw_err_s=raw_err_s, n_eclipses=int(n_ecl),
                total_phase=total_phase, shift_phase=rr["shift"],
                chi2=rr["chi2"], dof=rr["dof"], scale=rr["scale"],
                ndata=rr["ndata"],
            ))
            ok_count += 1
        return ok_count

    # ---- primary ----------------------------------------------------------
    p_init = {s: dets[s]["p_phase"] for s in profiles}
    try:
        pres, phist = tc.measure_type(profiles, 0.0, p_init, half, R)
        status["primary_fit_ok_sectors"] = record_results("p", pres, 0.0)
    except Exception as exc:
        status["primary_error"] = f"{type(exc).__name__}: {exc}"
        status["primary_fit_ok_sectors"] = 0

    # ---- secondary --------------------------------------------------------
    if q_global is not None and len(sec_ds) >= 2:
        s_init = {}
        for s in profiles:
            det = dets[s]
            if det["sec_detected"]:
                s_init[s] = float(tc.wrap(det["s_phase"] - q_global))
            else:
                # If the raw profile did not show the secondary, start from
                # the primary phase plus the common phase separation.
                s_init[s] = float(det["p_phase"])
        try:
            sres, shist = tc.measure_type(profiles, float(q_global), s_init, half, R)
            status["secondary_fit_ok_sectors"] = record_results(
                "s", sres, float(q_global)
            )
        except Exception as exc:
            status["secondary_error"] = f"{type(exc).__name__}: {exc}"
            status["secondary_fit_ok_sectors"] = 0
    else:
        status["secondary_fit_ok_sectors"] = 0

    p_ok = sum(1 for m in measurements if m["type"] == "p")
    s_ok = sum(1 for m in measurements if m["type"] == "s")
    status["n_primary"] = p_ok
    status["n_secondary"] = s_ok
    status["status"] = "ok" if p_ok > 0 else "failed"
    if p_ok == 0:
        status["reason"] = "no usable primary sector shift"
    return dict(status=status, measurements=measurements, diagnostics=diag)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("tics", nargs="*", type=int)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--tag", default="")
    parser.add_argument("--outprefix", default="")
    args = parser.parse_args()
    pilot = pd.read_csv(PILOT, dtype={"tic": int})
    tics = args.tics if args.tics else list(pilot["tic"].astype(int))
    t0 = time.monotonic()
    results = []
    if args.tics or args.workers <= 1:
        for i, tic in enumerate(tics):
            try:
                r = process_star(tic)
            except Exception:
                r = dict(status=dict(tic=tic, status="crashed",
                                     reason=traceback.format_exc()),
                         measurements=[], diagnostics=[])
            results.append(r)
            print(f"[{i+1}/{len(tics)}] {tic} {r['status']['status']} "
                  f"p={r['status'].get('n_primary', 0)} "
                  f"s={r['status'].get('n_secondary', 0)} "
                  f"q={r['status'].get('q_global')} "
                  f"({time.monotonic()-t0:.0f}s)", flush=True)
    else:
        # Keep linear algebra single-threaded in each worker; the parallelism
        # is across stars.
        def init_worker():
            os.environ.setdefault("OMP_NUM_THREADS", "1")
            os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
            os.environ.setdefault("MKL_NUM_THREADS", "1")
        with cf.ProcessPoolExecutor(max_workers=args.workers,
                                    initializer=init_worker) as pool:
            futures = {pool.submit(process_star, tic): tic for tic in tics}
            for i, fut in enumerate(cf.as_completed(futures)):
                tic = futures[fut]
                try:
                    r = fut.result()
                except Exception:
                    r = dict(status=dict(tic=tic, status="crashed",
                                         reason=traceback.format_exc()),
                             measurements=[], diagnostics=[])
                results.append(r)
                print(f"[{i+1}/{len(tics)}] {tic} {r['status']['status']} "
                      f"p={r['status'].get('n_primary', 0)} "
                      f"s={r['status'].get('n_secondary', 0)} "
                      f"q={r['status'].get('q_global')} "
                      f"({time.monotonic()-t0:.0f}s)", flush=True)

    prefix = args.outprefix
    if not prefix:
        prefix = str(CACHE / ("measure" if not args.tag else f"measure_{args.tag}"))
    statuses = pd.DataFrame([r["status"] for r in results]).sort_values("tic")
    meas = pd.DataFrame([m for r in results for m in r["measurements"]])
    diags = pd.DataFrame([d for r in results for d in r["diagnostics"]])
    statuses.to_csv(prefix + "_status.csv", index=False)
    meas.to_csv(prefix + "_measurements.csv", index=False)
    diags.to_csv(prefix + "_diagnostics.csv", index=False)
    print(f"WROTE {prefix}_*.csv elapsed={time.monotonic()-t0:.0f}s "
          f"stars={len(statuses)} meas={len(meas)}")


if __name__ == "__main__":
    main()
