"""51-ds3-b: FWHM per sector from a Fourier baseline fitted OUTSIDE the eclipses,
then one generalized Gaussian per eclipse to the baseline-subtracted profile.

This replaces the unstable joint polynomial/Fourier + two-eclipse fit of
tipper_fit.py; see rule_kill_four_tippers_addendum.md.
"""
from __future__ import annotations

import glob
import os
import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "kill_four_tippers"
OUT = D / "tess"

PHASES = {"311730600": (0.40, 0.90), "343482122": (0.92, 0.42),
          "386212252": (0.41, 0.885), "115396972": (0.34, 0.82)}
GAIA = {"311730600": "5855910831165802880", "343482122": "5832340398580067328",
        "386212252": "3028014688866810880", "115396972": "4533913957533027328"}


def cd(x):
    return ((x + 0.5) % 1.0) - 0.5


def robust_sigma(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def fit_sector(tic, sec, z, P, pp, ps, tref, freq, durp, durs, K=3):
    t = np.asarray(z["t"], float)
    f = np.asarray(z["f"], float)
    e = np.asarray(z["e"], float)
    good = np.isfinite(f) & (f > 0)
    t, f, e = t[good], f[good], e[good]
    med0 = np.median(f)
    y = f / med0
    ph = ((t - tref) * freq) % 1.0
    # coverage
    cov = {}
    for nm, c, dur in [("p", pp, durp), ("s", ps, durs)]:
        d = cd(ph - c)
        inw = np.abs(d) < max(0.8 * dur, 0.02)
        cov[nm] = (int(inw.sum()), int((inw & (d < 0)).sum()), int((inw & (d > 0)).sum()))
    if min(cov["p"][0], cov["s"][0]) < 8 or min(cov["p"][1], cov["p"][2], cov["s"][1], cov["s"][2]) < 2:
        return dict(tic=tic, sector=int(sec), n=len(y), provenance=str(z["provenance"]),
                    exptime=float(z["exptime"]), error=f"coverage {cov}")
    # out-of-eclipse mask: 0.80 of Gaia duration (which is close to total width)
    out = (np.abs(cd(ph - pp)) > 0.80 * durp) & (np.abs(cd(ph - ps)) > 0.80 * durs)
    cols = [np.ones(len(y))]
    for k in range(1, K + 1):
        cols += [np.cos(2 * np.pi * k * ph), np.sin(2 * np.pi * k * ph)]
    X = np.column_stack(cols)
    beta = np.linalg.lstsq(X[out], y[out], rcond=None)[0]
    base = X @ beta
    r = y - base
    rec = dict(tic=tic, sector=int(sec), n=len(y), provenance=str(z["provenance"]),
               exptime=float(z["exptime"]), tmid=float(np.mean(t)),
               tmin=float(t.min()), tmax=float(t.max()),
               out_frac=float(out.mean()),
               base_rms=float(np.std(r[out])),
               base_med=float(np.median(base)))
    for nm, c, dur in [("p", pp, durp), ("s", ps, durs)]:
        win = np.abs(cd(ph - c)) < min(0.16, max(0.07, 2.2 * dur))
        x = ph[win]
        rr = r[win]
        d = cd(x - c)
        # initial from binned profile
        bc = np.floor((d + 0.16) / 0.002).astype(int)
        med = pd.Series(rr).groupby(bc).median()
        if len(med) < 10:
            rec[f"fwhm_{nm}_h"] = np.nan
            rec[f"error_{nm}"] = "too few phase bins"
            continue
        A0 = float(np.clip(-med.min() if med.min() < 0 else 0.01, 0.002, 0.98))
        i0 = float(d[np.argmin(rr)])
        h0 = max(0.002, 0.55 * dur)
        x0 = np.array([A0, h0, 2.5, i0])
        lo = np.array([0.001, 0.001, 1.1, -0.05])
        hi = np.array([1.2, 0.25, 8.0, 0.05])
        x0 = np.minimum(np.maximum(x0, lo + 1e-8), hi - 1e-8)
        fun = lambda q: -(q[0] * np.exp(-np.power(np.abs((d - q[3]) / q[1]), q[2]))) - rr
        try:
            res = least_squares(fun, x0, bounds=(lo, hi), x_scale="jac",
                                max_nfev=500, ftol=1e-12, xtol=1e-12, gtol=1e-12)
            A, h, pw, off = res.x
            fwhm_phase = 2 * h * np.log(2) ** (1.0 / pw)
            fwhm_h = fwhm_phase * P * 24.0
            rms = float(np.sqrt(np.mean(res.fun ** 2)))
            J = res.jac
            try:
                cov = np.linalg.inv(J.T @ J) * (np.sum(res.fun ** 2) / max(1, len(rr) - 4))
                sig_h, sig_p = np.sqrt(max(cov[1, 1], 0)), np.sqrt(max(cov[2, 2], 0))
                rel = np.sqrt(sig_h ** 2 + (np.log(np.log(2)) / pw ** 2 * sig_p) ** 2)
                err = fwhm_h * rel
            except Exception:
                err = np.nan
            rec.update({f"depth_{nm}": float(A), f"fwhm_{nm}_h": float(fwhm_h),
                        f"fwhm_{nm}_err_h": float(err), f"p_{nm}": float(pw),
                        f"centre_off_{nm}": float(off), f"fit_rms_{nm}": rms})
        except Exception as exc:
            rec[f"error_{nm}"] = repr(exc)[:100]
    return rec


def main():
    eb = pd.read_csv(D / "gaia_eb.csv", dtype={"source_id": str}).set_index("source_id")
    rows = []
    for tic in PHASES:
        g = eb.loc[GAIA[tic]]
        P = 1.0 / float(g.frequency)
        tref, freq = float(g.reference_time), float(g.frequency)
        durp = float(g.derived_primary_ecl_duration)
        durs = float(g.derived_secondary_ecl_duration)
        K = 3 if P < 10 else 2
        for path in sorted(glob.glob(str(OUT / f"{tic}_*.npz"))):
            sec = int(os.path.basename(path).split("_")[1].split(".")[0])
            z = np.load(path)
            rec = fit_sector(tic, sec, z, P, PHASES[tic][0], PHASES[tic][1],
                             tref, freq, durp, durs, K)
            rows.append(rec)
            print(tic, sec, rec.get("provenance"), rec.get("exptime"),
                  ("SKIP " + rec["error"]) if "error" in rec else
                  "p dep %.3f fwhm %.3f+-%.3f | s dep %.3f fwhm %.3f+-%.3f | pwr %.2f %.2f off %.3f %.3f rms %.4f %.4f" % (
                      rec["depth_p"], rec["fwhm_p_h"], rec["fwhm_p_err_h"],
                      rec["depth_s"], rec["fwhm_s_h"], rec["fwhm_s_err_h"],
                      rec["p_p"], rec["p_s"], rec["centre_off_p"], rec["centre_off_s"],
                      rec["fit_rms_p"], rec["fit_rms_s"]), flush=True)
            pd.DataFrame(rows).to_csv(TEAM / "tipper_width_sectors.csv", index=False)
    pd.DataFrame(rows).to_csv(TEAM / "tipper_width_sectors.csv", index=False)
    print("done", len(rows), flush=True)


if __name__ == "__main__":
    main()
