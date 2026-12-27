"""58-ds2-a: matched-filter dip search and fake-window test (eclipses masked in time)."""
from __future__ import annotations

import numpy as np
import pandas as pd

import triple_lib as tl

# primary ephemerides: (T0, P). For 270848701 eclipses repeat every P/2.
EPH = {"421256472": (1630.90650, 2.32455533),
       "270848701": (1551.81068, 0.45415990),
       "353151196": (1683.87546, 2.77532231)}
HALF = {"421256472": False, "270848701": True, "353151196": False}
MASK = {"421256472": 0.10, "270848701": 0.075, "353151196": 0.12}  # days each side
CAND = [("421256472", 65, 3094.42, 3094.80), ("421256472", 101, 4103.52, 4103.75),
        ("353151196", 54, 2790.09, 2790.28), ("353151196", 54, 2790.92, 2791.12),
        ("353151196", 81, 3526.30, 3526.45)]
WIDTHS = np.array([0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5])


def template_res(t, y, T0, P, nb=400):
    ph = ((t - T0) / P) % 1.0
    bi = np.minimum((ph * nb).astype(int), nb - 1)
    prof = np.full(nb, np.nan)
    for i in range(nb):
        mm = bi == i
        if mm.sum() >= 2:
            prof[i] = np.median(y[mm])
    good = np.isfinite(prof)
    prof = np.interp(np.arange(nb), np.arange(nb)[good], prof[good])
    prof = np.convolve(np.r_[prof[-1], prof, prof[0]], [0.25, 0.5, 0.25], mode="valid")
    return y / prof[bi] - 1.0


def eclipse_mask(t, tic):
    T0, P = EPH[tic]
    if HALF[tic]:
        phase = ((t - T0) / P) % 0.5 * 2  # 0..2
        # eclipses at phase 0 and 0.5 of the full period; here P is full period
        ph = ((t - T0) / P) % 1.0
        d = np.minimum(ph, 1 - ph) * P
        d2 = np.abs(ph - 0.5) * P
        return (d < MASK[tic]) | (d2 < MASK[tic])
    ph = ((t - T0) / P) % 1.0
    d = np.minimum(ph, 1 - ph) * P
    # secondary offset ~ -2802 s = -0.0324 d from half period
    d2 = np.abs(ph - 0.4883) * P
    return (d < MASK[tic]) | (d2 < MASK[tic])


def box_series(t, res, width, sig):
    o = np.argsort(t)
    ts, rs = t[o], res[o]
    cs = np.r_[0.0, np.cumsum(rs)]
    lo = np.searchsorted(ts, ts - width / 2)
    hi = np.searchsorted(ts, ts + width / 2)
    n = hi - lo
    mean = (cs[hi] - cs[lo]) / np.maximum(n, 1)
    signif = -mean / (sig / np.sqrt(np.maximum(n, 1)))
    return ts, signif, n


rows = []
for tic in ["421256472", "270848701", "353151196"]:
    T0, P = EPH[tic]
    for r in tl.primary(tic):
        t, y = r["t"], r["y"]
        res = template_res(t, y, T0, P)
        keep = ~eclipse_mask(t, tic)
        t, res = t[keep], res[keep]
        sig = 1.4826 * np.median(np.abs(res - np.median(res)))
        # best peak over widths
        best = (0.0, 0.0, 0.0, 0.0)
        for w in WIDTHS:
            ts, s, n = box_series(t, res, w, sig)
            i = int(np.nanargmax(s))
            if s[i] > best[0]:
                # empirical p of this peak among all valid windows of same width
                valid = n >= 3
                p = float((s[valid] >= s[i]).mean())
                best = (float(s[i]), float(ts[i]), float(w), p)
        # candidates
        cs = [c for c in CAND if c[0] == tic and c[1] == r["sector"]]
        out = []
        for _, _, a, b in cs:
            w = b - a
            ts, s, n = box_series(t, res, w, sig)
            m = (ts >= a) & (ts <= b)
            if m.any():
                st = float(s[m].max())
                valid = n >= 3
                p = float((s[valid] >= st).mean())
                out.append((st, p))
            else:
                out.append((np.nan, np.nan))
        rows.append(dict(tic=tic, sector=r["sector"], prov=r["prov"], sig=sig,
                         best_sig=best[0], best_t=best[1], best_w=best[2], best_p=best[3],
                         cand_sig=out[0][0] if out else np.nan,
                         cand_p=out[0][1] if out else np.nan,
                         n_cand=len(out)))
        print(f"{tic} s{r['sector']:3d} {r['prov']:10s} sig={sig:.5f} "
              f"best={best[0]:5.1f} at {best[1]:.2f} w={best[2]:.2f} p={best[3]:.4f} | "
              + " ".join(f"cand {st:.1f} p={pp:.4f}" for st, pp in out if np.isfinite(st)))

pd.DataFrame(rows).to_csv(tl.OUT / "matched_filter.csv", index=False)
