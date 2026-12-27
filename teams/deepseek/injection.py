"""Injection-recovery test for the sector-folded timing method.

The injection sample is the 20 quietest unflagged N stars (from the real
Round-1 measurement) that have at least seven usable primary sectors.  For
each star and each amplitude A in {20, 60, 200} s, a smooth time drift with
peak-to-peak A after subtraction of its best straight line is added by
warping the time stamps of each sector by a constant offset.  The complete
timing and frozen detection-rule pipeline is then rerun from the FITS files.
Two drift shapes are tested: quadratic and sinusoidal (one full cycle across
the observed sector-time span).
"""

from __future__ import annotations

import argparse
import pathlib
import time

import numpy as np
import pandas as pd
from astropy.io import fits

import make_tables as mt
import run_measure as rm


TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]
CACHE = TEAM / "cache"
LCDIR = CACHE / "lc"


def sector_centres(tic):
    out = {}
    for f in sorted((LCDIR / str(tic)).glob("*.fits")):
        sector = int(f.name.split("-s")[1][:4])
        hdr = fits.getheader(f, 1)
        if "TSTART" in hdr and "TSTOP" in hdr:
            out[sector] = 0.5 * (float(hdr["TSTART"]) + float(hdr["TSTOP"]))
        else:
            d = fits.getdata(f, 1, columns=["TIME"])
            out[sector] = float(np.median(d["TIME"]))
    return out


def drift_offsets(centres, shape, amplitude):
    """Return {sector: offset_s} whose linear-detrended p2p equals amplitude."""
    secs = np.array(sorted(centres), dtype=int)
    t = np.array([centres[int(s)] for s in secs], dtype=float)
    t0 = float(np.mean(t))
    span = float(np.ptp(t))
    if shape == "quadratic":
        raw = ((t - t0) / span) ** 2
    elif shape == "sinusoid":
        # exactly one cycle across the observed sector-time span
        raw = np.sin(2.0 * np.pi * (t - t.min()) / span)
    else:
        raise ValueError(shape)
    # Remove the best straight line so that the reported amplitude is the
    # peak-to-peak of the part the frozen linear-ephemeris rule actually sees.
    coef = np.polyfit(t - t0, raw, 1)
    residual = raw - np.polyval(coef, t - t0)
    pp = float(np.ptp(residual))
    if pp <= 0:
        raise ValueError("zero drift")
    scale = amplitude / pp
    return {int(s): float(v * scale) for s, v in zip(secs, residual)}


def evaluate(mm):
    """Apply the same ephemeris fit and frozen rule used by make_tables."""
    if len(mm) == 0:
        return dict(flagged=False, cls="N", dbic=np.nan, p2p=np.nan,
                    mederr=np.nan, min_loo=np.nan, n_p=0, r_ps=np.nan)
    eph, m, beta = mt.fit_shared_ephemeris(mm)
    if eph is None or not np.isfinite(eph["P_d"]) or eph["P_d"] <= 0:
        return dict(flagged=False, cls="N", dbic=np.nan, p2p=np.nan,
                    mederr=np.nan, min_loo=np.nan, n_p=0, r_ps=np.nan)
    p = m[m["type"] == "p"].sort_values("sector")
    s = m[m["type"] == "s"].sort_values("sector")
    n_p = len(p)
    ocp = p["oc_seconds"].to_numpy(float)
    errp = p["err_seconds"].to_numpy(float)
    tp = p["time_btjd"].to_numpy(float)
    p2p = float(np.max(ocp) - np.min(ocp)) if n_p else np.nan
    mederr = float(np.median(errp)) if n_p else np.nan
    model = mt.models_bic(tp, ocp, errp) if n_p >= 5 else dict(
        dbic=np.nan, dbic_quad=np.nan, dbic_sin=np.nan, p_sin=np.nan
    )
    loo = []
    if n_p >= 6:
        for i in range(n_p):
            keep = np.ones(n_p, dtype=bool)
            keep[i] = False
            loo.append(mt.models_bic(tp[keep], ocp[keep], errp[keep])["dbic"])
    min_loo = float(np.nanmin(loo)) if loo else np.nan
    shared = sorted(set(p["sector"]) & set(s["sector"]))
    r_ps = np.nan
    if len(shared) >= 3:
        mp = p.set_index("sector")["oc_seconds"]
        ms = s.set_index("sector")["oc_seconds"]
        r_ps = mt.pearson(mp.loc[shared].to_numpy(float),
                          ms.loc[shared].to_numpy(float))
    rule1 = n_p >= 7
    rule2 = bool(np.isfinite(model["dbic"]) and model["dbic"] > 20)
    rule3 = bool(np.isfinite(p2p) and np.isfinite(mederr) and p2p >= 5 * mederr)
    rule4 = bool(np.isfinite(min_loo) and min_loo > 10)
    flagged = bool(rule1 and rule2 and rule3 and rule4)
    cls = "N"
    if flagged:
        if len(shared) >= 7 and np.isfinite(r_ps) and r_ps > 0.7:
            cls = "T"
        elif len(shared) >= 7 and np.isfinite(r_ps) and r_ps < -0.5:
            cls = "A"
        else:
            cls = "U"
    return dict(
        flagged=flagged, cls=cls,
        dbic=float(model["dbic"]), dbic_quad=float(model["dbic_quad"]),
        dbic_sin=float(model["dbic_sin"]), p2p=p2p, mederr=mederr,
        min_loo=min_loo, n_p=int(n_p), n_s=int(len(s)),
        n_shared=int(len(shared)), r_ps=float(r_ps), rule1=bool(rule1),
        rule2=bool(rule2), rule3=bool(rule3), rule4=bool(rule4),
        P_d=float(eph["P_d"]),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--amplitudes", nargs="+", type=float,
                        default=[20.0, 60.0, 200.0])
    parser.add_argument("--shapes", nargs="+",
                        default=["quadratic", "sinusoid"])
    parser.add_argument("--nstars", type=int, default=20)
    parser.add_argument("--out", default=str(TEAM / "injection_results.csv"))
    args = parser.parse_args()

    flags = pd.read_csv(CACHE / "flag_details.csv")
    candidates = flags[(flags["class"] == "N") & (flags["n_p"] >= 7)].copy()
    # Deterministic selection: the quietest baseline O-C peak-to-peak values.
    sample = candidates.sort_values(["peak_to_peak_s", "tic"]).head(args.nstars)
    tics = [int(x) for x in sample["tic"]]
    print("injection sample:", tics, flush=True)
    print("baseline p2p range:", sample["peak_to_peak_s"].min(),
          sample["peak_to_peak_s"].max(), flush=True)
    centres = {tic: sector_centres(tic) for tic in tics}
    rows = []
    t_start = time.monotonic()
    for shape in args.shapes:
        for amp in args.amplitudes:
            for tic in tics:
                offs = drift_offsets(centres[tic], shape, amp)
                res = rm.process_star(
                    tic, injection=lambda _tic, sector, _t: offs.get(sector, 0.0)
                )
                mm = pd.DataFrame(res["measurements"])
                ev = evaluate(mm)
                # Effective injected p2p on the sectors actually used by the
                # primary timing solution (for reporting only).
                p = mm[mm["type"] == "p"] if len(mm) else mm
                eff = np.nan
                if len(p):
                    vals = np.array([offs.get(int(s), 0.0) for s in p["sector"]])
                    if len(vals):
                        coef = np.polyfit(
                            p["time_btjd"].to_numpy(float) - np.mean(p["time_btjd"]),
                            vals, 1)
                        eff = float(np.ptp(vals - np.polyval(
                            coef, p["time_btjd"].to_numpy(float)
                            - np.mean(p["time_btjd"]))))
                row = dict(
                    tic=tic, shape=shape, amplitude_s=amp,
                    injected_p2p_used_s=eff, recovered_flag=ev["flagged"],
                    recovered_class=ev["cls"], n_p=ev["n_p"], n_s=ev["n_s"],
                    delta_bic=ev["dbic"], p2p_s=ev["p2p"],
                    med_err_s=ev["mederr"], min_loo=ev["min_loo"],
                    r_ps=ev["r_ps"], rule1=ev["rule1"], rule2=ev["rule2"],
                    rule3=ev["rule3"], rule4=ev["rule4"],
                    amp_ratio=ev["p2p"] / amp if np.isfinite(ev["p2p"]) else np.nan,
                )
                rows.append(row)
                print(f"{shape:9s} A={amp:5.1f} tic={tic} "
                      f"flag={int(ev['flagged'])} p2p={ev['p2p']:.1f} "
                      f"dbic={ev['dbic']:.1f} ({time.monotonic()-t_start:.0f}s)",
                      flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(args.out, index=False, float_format="%.6g")
    print("\nSummary (recovered = frozen rule fires after injection)")
    print(out.groupby(["shape", "amplitude_s"])["recovered_flag"]
          .agg(["sum", "count", "mean"]).to_string())
    print("WROTE", args.out)


if __name__ == "__main__":
    main()
