"""Simple spherical two-star eclipse fit to TESS folded light curves,
to estimate r1/a, r2/a, inclination and flux ratio for 48-ds3-b.

No limb darkening; baseline is a low-order Fourier series (ellipsoidal,
reflection, spots); the eclipse loss is multiplicative.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = Path(__file__).resolve().parent
D = TEAM / "cache" / "two_dim"


def load(tic):
    rows = []
    for p in sorted((D / f"tess_{tic}").glob("*.npz")):
        z = np.load(p)
        rows.append(pd.DataFrame(dict(t=z["t"], f=z["f"], sector=int(p.stem))))
    d = pd.concat(rows, ignore_index=True)
    d["fn"] = np.nan
    for s, z in d.groupby("sector"):
        d.loc[z.index, "fn"] = z.f / np.median(z.f)
    return d[np.isfinite(d.fn)].copy()


def overlap_area(d, R, r):
    """area of overlap of circles radii R (occulted) and r (occulting)."""
    d = np.asarray(d, float)
    out = np.zeros_like(d)
    inside = d <= abs(R - r)
    out[inside] = np.pi * min(R, r) ** 2
    part = (d > abs(R - r)) & (d < R + r)
    dd = d[part]
    if dd.size:
        a1 = np.clip((dd ** 2 + R ** 2 - r ** 2) / (2 * dd * R), -1, 1)
        a2 = np.clip((dd ** 2 + r ** 2 - R ** 2) / (2 * dd * r), -1, 1)
        sq = np.sqrt(np.maximum(0, (-dd + R + r) * (dd + R - r)
                                * (dd - R + r) * (dd + R + r)))
        out[part] = R ** 2 * np.arccos(a1) + r ** 2 * np.arccos(a2) - 0.5 * sq
    return out


def model(par, phase, nhar=3):
    r1, r2, cosi, j = np.exp(par[0]), np.exp(par[1]), par[2], 1 / (1 + np.exp(-par[3]))
    phi0 = par[4]
    ph = phase - phi0
    # baseline Fourier series in cos/sin(2pi k phi)
    base = np.ones_like(ph)
    for k in range(1, nhar + 1):
        base = base + par[4 + 2 * k - 1] * np.cos(2 * np.pi * k * ph) \
                    + par[4 + 2 * k] * np.sin(2 * np.pi * k * ph)
    sini2 = 1 - cosi ** 2
    d = np.sqrt(1 - sini2 * np.cos(2 * np.pi * ph) ** 2)
    # behind star: at ph=0 (primary) star1 is behind star2 (deeper if S1>S2)
    behind_is_one = np.cos(2 * np.pi * ph) > 0
    Ao = overlap_area(d, r1, r2)  # symmetric in radii
    F = np.pi * (r1 ** 2 + r2 ** 2 * j)
    drop = np.where(behind_is_one, Ao * 1.0, Ao * j) / F
    return base * (1 - drop)


def fit(tic, init=None):
    d = load(tic)
    g = pd.read_csv(D / "gaia" / f"{tic}_vari_eclipsing_binary.csv").iloc[0]
    freq = float(g.frequency); tref = float(g.reference_time)
    phase = ((d.t.to_numpy() - tref) * freq) % 1.0
    y = d.fn.to_numpy()
    # bin to 200 phase bins to speed up and equalise
    nb = 200
    idx = np.minimum((phase * nb).astype(int), nb - 1)
    b = pd.DataFrame(dict(i=idx, p=phase, y=y)).groupby("i").agg(
        n=("y", "size"), p=("p", "mean"), y=("y", "mean"), s=("y", "std"))
    b = b[b.n >= 5]
    sig = np.maximum(b.s.to_numpy() / np.sqrt(b.n.to_numpy()), 1e-4)
    if init is None:
        # rough starting phase: deepest bin
        pdeep = float(b.loc[b.y.idxmin(), "p"])
        init = dict(r1=.25, r2=.2, cosi=.05, logit_j=-1.0, phi0=pdeep,
                    har=[0.0] * 6)
    par0 = np.array([np.log(init["r1"]), np.log(init["r2"]), init["cosi"],
                     init["logit_j"], init["phi0"], *init["har"]])

    def resid(par):
        return (model(par, b.p.to_numpy()) - b.y.to_numpy()) / sig

    lo = np.array([np.log(.02), np.log(.01), 0.0, -6, init["phi0"] - .2,
                   *([-1] * 6)])
    hi = np.array([np.log(.8), np.log(.8), .6, 2, init["phi0"] + .2,
                   *([1] * 6)])
    best = None
    rng = np.random.default_rng(1234)
    starts = [par0]
    for i in range(25):
        p = par0.copy()
        p[0] = np.log(rng.uniform(.08, .35)); p[1] = np.log(rng.uniform(.05, .3))
        p[2] = rng.uniform(.0, .15); p[3] = rng.uniform(-2, 0.5)
        p[4] = init["phi0"] + rng.uniform(-.02, .02)
        starts.append(p)
    for s in starts:
        sol = least_squares(resid, s, bounds=(lo, hi), max_nfev=2000,
                            ftol=1e-10, xtol=1e-10, gtol=1e-10)
        if best is None or sol.cost < best.cost:
            best = sol
    par = best.x
    r1, r2 = np.exp(par[0]), np.exp(par[1])
    cosi = par[2]
    j = 1 / (1 + np.exp(-par[3]))
    out = dict(tic=tic, n_bins=len(b), r1_a=float(r1), r2_a=float(r2),
               inclination_deg=float(np.degrees(np.arccos(cosi))),
               cosi=float(cosi), surface_brightness_ratio_2over1=float(j),
               flux_ratio_2over1=float((r2 / r1) ** 2 * j),
               phi0=float(par[4]), har=par[5:].tolist(),
               rms=float(np.std(best.fun * sig)),
               chi2=float(2 * best.cost), n=len(b))
    print(json.dumps(out, indent=1))
    return out, best, b


if __name__ == "__main__":
    allout = {}
    for tic in ["23871462", "146379120"]:
        out, best, b = fit(tic)
        allout[tic] = out
        np.save(TEAM / f"two_dim_lcfit_par_{tic}.npy", best.x)
    (TEAM / "two_dim_lcfit_summary.json").write_text(json.dumps(allout, indent=1))
