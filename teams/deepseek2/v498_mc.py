"""Random-orbit control for the V498 lag test (RULE_quad_laps pass test 3)."""
from __future__ import annotations

import numpy as np
import pandas as pd

import v498_analysis as va

rng = np.random.default_rng(20261225)


def drss(t, y, sig, P, e, omega, tp, weighted=False):
    # linear only
    tm = 2600.0
    X0 = np.c_[np.ones_like(t), (t - tm) / 365.25]
    if weighted:
        q0, *_ = np.linalg.lstsq(X0 / sig[:, None], y / sig, rcond=None)
        rss0 = np.sum(((y - X0 @ q0) / sig) ** 2)
    else:
        q0, *_ = np.linalg.lstsq(X0, y, rcond=None)
        rss0 = np.sum((y - X0 @ q0) ** 2)
    q, r, _ = va.fit_linear(t, y, sig, P, e, omega, tp, include_M=True, weighted=weighted)
    if weighted:
        rss = np.sum((r / sig) ** 2)
    else:
        rss = np.sum(r * r)
    return rss0 - rss, rss, q


if __name__ == "__main__":
    for pair in ("A", "B"):
        for typ in (None, "p"):
            t, y, sig = va.get_pair(pair, typ)
            d0, rss, q = drss(t, y, sig, va.POUT, va.EOUT, va.OMEGA, va.TPERI,
                              weighted=False)
            out = []
            for _ in range(300):
                P = rng.uniform(100, 1500)
                tp = rng.uniform(0, P)
                d, _, _ = drss(t, y, sig, P, va.EOUT, va.OMEGA, tp, weighted=False)
                out.append(d)
            out = np.array(out)
            frac = np.mean(out >= d0)
            print("pair %s typ %s n=%d Gaia dRSS=%.3g random median=%.3g frac>=Gaia=%.3f "
                  "rank=%d/300" % (pair, typ or "ps", len(t), d0, np.median(out), frac,
                                  1 + np.sum(out >= d0)))
