"""Time individual eclipses of V498 Cygni with the fixed pair templates."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

import v498_timing as vt

TEAM = pathlib.Path(__file__).resolve().parent


def load_template(pair, c):
    p = TEAM / f"v498_template_{pair}_{int(c*2)}_pdcsap.csv"
    d = pd.read_csv(p)
    return d.phase.to_numpy(), d.rel_flux_minus_1.to_numpy()


def fit_one_eclipse(t, y, u, g, v, broad=0.008):
    if len(t) < 40:
        return None

    def prof(delta, mask=None):
        T = np.interp(u - delta, g, v, left=0.0, right=0.0)
        A = np.c_[np.ones_like(u), u, u * u, T]
        if mask is not None:
            A = A[mask]
            yy = y[mask]
        else:
            yy = y
        q, *_ = np.linalg.lstsq(A, yy, rcond=None)
        r = yy - A @ q
        return q, r

    grid = np.linspace(-broad, broad, 81)
    chis = np.array([np.sum(prof(d)[1] ** 2) for d in grid])
    d0 = grid[np.argmin(chis)]
    step = grid[1] - grid[0]
    res = minimize_scalar(lambda d: np.sum(prof(d)[1] ** 2),
                          bounds=(d0 - 2 * step, d0 + 2 * step), method="bounded",
                          options={"xatol": 1e-10})
    delta = res.x
    q, r = prof(delta)
    return delta, r.std(), len(t), q[3]


if __name__ == "__main__":
    sectors = vt.load_sectors("PDCSAP_FLUX")
    rows = []
    for pairname in ("A", "B"):
        pair = vt.PAIR[pairname]
        other = vt.PAIR["B" if pairname == "A" else "A"]
        for c, typ in ((0.0, "p"), (0.5, "s")):
            g, v = load_template(pairname, c)
            for z in sectors:
                t, y = z["t"], z["y"]
                u = vt.phase_center(t, pair["P"], pair["T0"], c)
                ok = (np.abs(u) < pair["W"]) & vt.other_eclipse_mask(t, other)
                cyc = np.round((t - (pair["T0"] + c * pair["P"])) / pair["P"]).astype(int)
                for N in np.unique(cyc[ok]):
                    m = ok & (cyc == N)
                    if m.sum() < 40:
                        continue
                    r = fit_one_eclipse(t[m], y[m], u[m], g, v)
                    if r is None:
                        continue
                    delta, rms, n, amp = r
                    # error estimate from the shallow-vs-deep residuals is crude;
                    # use 1/sqrt(N)*duration-like scaling below after a bootstrap
                    t_meas = pair["T0"] + (N + c + delta) * pair["P"]
                    rows.append(dict(tic=13968858, pair=pairname, type=typ, sector=z["sector"],
                                     cycle=int(N), time_btjd=t_meas, delta_phase=delta,
                                     rms=rms, n=n, amp=amp))
    df = pd.DataFrame(rows)
    df.to_csv(TEAM / "v498_eclipse_times_pdcsap.csv", index=False)
    print("eclipses timed:", len(df))
    print(df.groupby(["pair", "type"]).agg(n=("rms", "size"), rms_med=("rms", "median")).to_string())
    print(df.head(20).round(5).to_string(index=False))

    # per-sector comparison: scatter of individual eclipse times around sector mean
    for (pn, ty), d in df.groupby(["pair", "type"]):
        print(f"\n{pn} {ty}: per-sector eclipse-time scatter (s)")
        for s, dd in d.groupby("sector"):
            # use phase-derived time differences relative to each eclipse's cycle
            # cycle numbers are close; reduce time to O-C vs mean
            tt = dd.time_btjd.to_numpy()
            # remove a linear trend in cycle using median period (for scatter only)
            cyc = dd.cycle.to_numpy(float)
            co = np.polyfit(cyc, tt, 1)
            rr = (tt - np.polyval(co, cyc)) * 86400
            print(f"  sector {s}: n={len(dd)} scatter rms={rr.std():.1f} s range={np.ptp(rr):.0f}")
