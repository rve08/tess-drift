"""51-ds3-b: per-sector generalized-Gaussian eclipse fits for four tipper targets.

v2: a phase-Fourier baseline (k=1..3) captures ellipsoidal/reflection variation
instead of a time polynomial.  Primary+secondary are fitted simultaneously,
with a 5-node Gauss-Legendre exposure average over each cadence.
"""
from __future__ import annotations

import glob
import os
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "kill_four_tippers"
OUT = D / "tess"

PHASES = {
    "311730600": (0.40, 0.90),
    "343482122": (0.92, 0.42),
    "386212252": (0.41, 0.885),
    "115396972": (0.34, 0.82),
}
GAIA = {"311730600": "5855910831165802880", "343482122": "5832340398580067328",
        "386212252": "3028014688866810880", "115396972": "4533913957533027328"}
NODES, WEIGHTS = np.polynomial.legendre.leggauss(5)
NODES = np.asarray(NODES, float)
WEIGHTS = np.asarray(WEIGHTS, float)


def circ_dist(x):
    return ((x + 0.5) % 1.0) - 0.5


def build_x0(y, phi, K, pp, ps, durp, durs, depthp, depths):
    out = np.ones(len(y), bool)
    out &= np.abs(circ_dist(phi - pp)) > 1.3 * durp
    out &= np.abs(circ_dist(phi - ps)) > 1.3 * durs
    cols = [np.ones(len(y))]
    for k in range(1, K + 1):
        cols += [np.cos(2 * np.pi * k * phi), np.sin(2 * np.pi * k * phi)]
    X = np.column_stack(cols)
    try:
        beta = np.linalg.lstsq(X[out], y[out], rcond=None)[0]
    except Exception:
        beta = np.zeros(X.shape[1])
    hp = max(1e-3, 0.58 * durp)
    hs = max(1e-3, 0.58 * durs)
    return beta, np.array([np.log(max(depthp, 0.003)), np.log(hp), 2.5, 0.0,
                           np.log(max(depths, 0.002)), np.log(hs), 2.5, 0.0], float)


def fit_one(tic, sec, d, P, pp, ps, tref, freq, durp, durs, K=3):
    t = d.t.to_numpy(float)
    f = d.f.to_numpy(float)
    good = np.isfinite(f) & (f > 0)
    t, f = t[good], f[good]
    med = np.median(f)
    y = f / med
    exp = float(d.exptime.iloc[0])
    # coverage of both eclipses: enough points on both sides of the expected centre
    phi = ((t - tref) * freq) % 1.0
    cov = {}
    for name, c, dur in [("p", pp, durp), ("s", ps, durs)]:
        x = circ_dist(phi - c)
        inwin = np.abs(x) < max(0.65 * dur, 0.015)
        n = int(inwin.sum())
        left = int((inwin & (x < 0)).sum())
        right = int((inwin & (x > 0)).sum())
        cov[name] = (n, left, right)
    if min(cov["p"][0], cov["s"][0]) < 8 or min(cov["p"][1], cov["p"][2], cov["s"][1], cov["s"][2]) < 2:
        return dict(tic=tic, sector=int(sec), n=len(y), exptime=exp,
                    provenance=str(d.provenance.iloc[0]),
                    error=f"eclipse coverage too poor: {cov}")
    # initial depths from Gaia-derived magnitudes
    depthp = 1 - 10 ** (-0.4 * float(durp_mag[tic][0]))
    depths = 1 - 10 ** (-0.4 * float(durp_mag[tic][1]))
    beta, extra0 = build_x0(y, phi, K, pp, ps, durp, durs, depthp, depths)
    x0 = np.r_[beta, extra0]
    nbase = len(beta)
    # parameter bounds
    lo = np.r_[[0.5] + [-0.7] * (nbase - 1),
               np.log(0.001), np.log(0.001), 1.1, -0.08,
               np.log(0.001), np.log(0.001), 1.1, -0.08]
    hi = np.r_[[1.5] + [0.7] * (nbase - 1),
               np.log(0.99), np.log(0.4), 8.0, 0.08,
               np.log(0.99), np.log(0.4), 8.0, 0.08]
    x0 = np.minimum(np.maximum(x0, lo + 1e-9), hi - 1e-9)
    # put the two p exponents on the initial centre at their initial values
    # (extra0 indices: logAp,loghp,pp,dp,logAs,loghs,ps,ds)
    tt_ph = (t - tref) * freq

    def model(q, times=None):
        if times is None:
            tt = t[:, None] + 0.5 * exp * NODES[None, :]
        else:
            tt = times[:, None] + 0.5 * exp * NODES[None, :]
        ph = ((tt - tref) * freq) % 1.0
        b = q[0] + sum(q[2 * k - 1] * np.cos(2 * np.pi * k * ph) +
                       q[2 * k] * np.sin(2 * np.pi * k * ph) for k in range(1, K + 1))
        Ap, hp, ppow, dp = np.exp(q[nbase]), np.exp(q[nbase + 1]), q[nbase + 2], q[nbase + 3]
        As, hs, psow, ds = np.exp(q[nbase + 4]), np.exp(q[nbase + 5]), q[nbase + 6], q[nbase + 7]
        rp = circ_dist(ph - (pp + dp))
        rs = circ_dist(ph - (ps + ds))
        val = b - Ap * np.exp(-np.power(np.abs(rp / hp), ppow)) \
                - As * np.exp(-np.power(np.abs(rs / hs), psow))
        return np.average(val, axis=1, weights=WEIGHTS)

    try:
        res = least_squares(lambda q: model(q) - y, x0, bounds=(lo, hi),
                            x_scale="jac", max_nfev=500, ftol=1e-12, xtol=1e-12,
                            gtol=1e-12)
        q = res.x
        rms = float(np.sqrt(np.mean(res.fun ** 2)))
        J = res.jac
        try:
            cov = np.linalg.inv(J.T @ J) * (np.sum(res.fun ** 2) / max(1, len(y) - len(q)))
        except Exception:
            cov = np.full((len(q), len(q)), np.nan)
        out = dict(tic=tic, sector=int(sec), n=len(y), exptime=exp,
                   provenance=str(d.provenance.iloc[0]), rms=rms,
                   tmin=float(t.min()), tmax=float(t.max()),
                   tmid=float(np.mean(t)), span=float(t.max() - t.min()))
        for name, off in [("p", nbase), ("s", nbase + 4)]:
            A, h, pw, dp = np.exp(q[off]), np.exp(q[off + 1]), q[off + 2], q[off + 3]
            fwhm_phase = 2 * h * (np.log(2) ** (1.0 / pw))
            fwhm_d = fwhm_phase * P
            sigA = np.sqrt(max(cov[off, off], 0)) if np.isfinite(cov[off, off]) else np.nan
            sigh = np.sqrt(max(cov[off + 1, off + 1], 0)) if np.isfinite(cov[off + 1, off + 1]) else np.nan
            sigp = np.sqrt(max(cov[off + 2, off + 2], 0)) if np.isfinite(cov[off + 2, off + 2]) else np.nan
            rel = np.sqrt(sigh ** 2 + (np.log(np.log(2)) / pw ** 2 * sigp) ** 2)
            out.update({f"depth_{name}_flux": float(A),
                        f"depth_{name}_err": float(A * sigA),
                        f"fwhm_{name}_d": float(fwhm_d),
                        f"fwhm_{name}_err_d": float(fwhm_d * rel),
                        f"fwhm_{name}_h": float(fwhm_d * 24),
                        f"p_exp_{name}": float(pw),
                        f"p_exp_{name}_err": float(sigp),
                        f"phase_shift_{name}": float(dp),
                        f"centre_phase_{name}": float((pp if name == "p" else ps) + dp)})
        return out
    except Exception as exc:
        return dict(tic=tic, sector=int(sec), n=len(y), exptime=exp,
                    provenance=str(d.provenance.iloc[0]), error=repr(exc)[:250])


durp_mag = {"311730600": (0.534064, 0.506505), "343482122": (0.222051, 0.127552),
            "386212252": (0.241563, 0.131038), "115396972": (0.112903, 0.031363)}


def main():
    eb = pd.read_csv(D / "gaia_eb.csv", dtype={"source_id": str}).set_index("source_id")
    rows = []
    for tic in PHASES:
        g = eb.loc[GAIA[tic]]
        P = 1.0 / float(g.frequency)
        tref = float(g.reference_time)
        freq = float(g.frequency)
        K = 3 if P < 10 else 2
        for path in sorted(glob.glob(str(OUT / f"{tic}_*.npz"))):
            sec = int(os.path.basename(path).split("_")[1].split(".")[0])
            z = np.load(path)
            d = pd.DataFrame(dict(t=z["t"], f=z["f"], e=z["e"],
                                  provenance=str(z["provenance"]), exptime=float(z["exptime"])))
            r = fit_one(tic, sec, d, P, PHASES[tic][0], PHASES[tic][1], tref, freq,
                        float(g.derived_primary_ecl_duration), float(g.derived_secondary_ecl_duration), K=K)
            rows.append(r)
            if "error" in r:
                print(tic, sec, "SKIP", r["error"], flush=True)
            else:
                print(tic, sec, r["provenance"], r["exptime"], "rms %.4f" % r["rms"],
                      "depth %.4f %.4f" % (r["depth_p_flux"], r["depth_s_flux"]),
                      "FWHM h %.3f %.3f" % (r["fwhm_p_h"], r["fwhm_s_h"]),
                      "p %.2f %.2f" % (r["p_exp_p"], r["p_exp_s"]),
                      "dphi %.3f %.3f" % (r["phase_shift_p"], r["phase_shift_s"]), flush=True)
            pd.DataFrame(rows).to_csv(TEAM / "tipper_sector_fits.csv", index=False)
    pd.DataFrame(rows).to_csv(TEAM / "tipper_sector_fits.csv", index=False)
    print("done", len(rows), flush=True)


if __name__ == "__main__":
    main()
