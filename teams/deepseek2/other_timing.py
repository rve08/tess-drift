"""Own per-sector eclipse timing for the six Thornton et al. planet-claim stars.

Method (see RULE_kill_planet_claim.md): per star, sector and eclipse type, fold
the sector on a fixed trial period and fit ONE phase shift to a common eclipse
template plus a local linear baseline.  No single eclipse is timed.  QLP times
are rebuilt from CADENCENO in the known bad-clock sectors.
"""
from __future__ import annotations

import glob
import pathlib
import re
import sys

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import minimize_scalar
from scipy.signal import savgol_filter

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "other_planets"
sys.path.insert(0, str(TEAM.parent / "claude" / "chat4" / "qlp_clock"))
from qlp_time import true_time  # noqa: E402

BAD = {14, 15, 80, 83, 85, 99, 100, 101, 102, 103, 104, 105}
PROVS = ("SPOC", "TESS-SPOC", "QLP")

# paper P [d], initial centres (phase at t/P mod 1), template half windows.
# "p" here is the deeper template dip (not necessarily the paper's primary at
# every epoch: for 196989952 the two eclipses exchange depth order between
# sectors); phases come from other_explore.py (500-bin folded median).
STARS = {
    274182408: dict(P=6.554, c={"p": 0.9327, "s": 0.4146}, W={"p": 0.055, "s": 0.075},
                    wsearch=0.060),
    396170777: dict(P=6.5656, c={"p": 0.9525, "s": 0.4434}, W={"p": 0.060, "s": 0.060},
                    wsearch=0.060),
    56023695: dict(P=8.177, c={"p": 0.6073, "s": 0.9838}, W={"p": 0.090, "s": 0.110},
                   wsearch=0.060),
    61656788: dict(P=4.3028, c={"p": 0.5235, "s": 0.9141}, W={"p": 0.050, "s": 0.060},
                   wsearch=0.050),
    252497283: dict(P=5.0403, c={"p": 0.5605, "s": 0.9804}, W={"p": 0.040, "s": 0.045},
                    wsearch=0.050),
    196989952: dict(P=7.281, c={"p": 0.0312, "s": 0.4369}, W={"p": 0.060, "s": 0.035},
                    wsearch=0.050),
    343127696: dict(P=4.672, c={"p": 0.0250, "s": 0.5546}, W={"p": 0.120, "s": 0.130},
                    wsearch=0.060),
    64366964: dict(P=4.459, c={"p": 0.3117, "s": 0.9222}, W={"p": 0.080, "s": 0.100},
                   wsearch=0.060),
    286310830: dict(P=8.3687, c={"p": 0.7172, "s": 0.2893}, W={"p": 0.045, "s": 0.050},
                    wsearch=0.050),
    399127035: dict(P=5.448, c={"p": 0.0160, "s": 0.4882}, W={"p": 0.030, "s": 0.035},
                    wsearch=0.060),
}

TREF = 0.0  # phases are (t/TREF)/P mod 1


def read_products():
    d = pd.read_csv(OUT / "mast_products_all.csv")
    return d


def star_sector_files(tic):
    """dict sector -> dict prov -> path"""
    files = sorted(glob.glob(str(OUT / "lc" / str(tic) / "*.fits")))
    by = {}
    for f in files:
        base = pathlib.Path(f).name
        if "tess-spoc" in base:
            p = "TESS-SPOC"
            sec = int(re.search(r"-s(\d{4})_", base).group(1))
        elif "qlp" in base:
            p = "QLP"
            sec = int(re.search(r"_s(\d{4})-", base).group(1))
        else:
            p = "SPOC"
            sec = int(re.search(r"-s(\d{4})-", base).group(1))
        by.setdefault(sec, {})[p] = f
    return by


def load_raw(path, tic, sec, prov, repair):
    h = fits.open(path)
    d = h[1].data
    cols = list(d.columns.names)
    t = np.asarray(d["TIME"], float)
    q = np.asarray(d["QUALITY"], int)
    if prov == "QLP":
        y = np.asarray(d["SAP_FLUX"], float)
    else:
        y = np.asarray(d["PDCSAP_FLUX"] if "PDCSAP_FLUX" in cols else "SAP_FLUX", float)
    h.close()
    m = np.isfinite(t) & np.isfinite(y) & (q == 0)
    t, y = t[m], y[m]
    if prov == "QLP" and repair and sec in BAD:
        # true_time needs the cadence number; read all rows then mask
        h = fits.open(path)
        d = h[1].data
        c = np.asarray(d["CADENCENO"], float)
        h.close()
        if sec in _clock_sectors():
            t = np.asarray(true_time(sec, c[m], _coord(tic)[0], _coord(tic)[1]), float)
        else:
            print(f"  no qlp clock for sector {sec}; raw TIME kept", flush=True)
    return t, y


_COORD = {}
_CLOCKCACHE = {}


def _coord(tic):
    if not _COORD:
        d = pd.read_csv(OUT / "mast_products_all.csv")
        for t, g in d.groupby("tic"):
            _COORD[int(t)] = (float(g.s_ra.iloc[0]), float(g.s_dec.iloc[0]))
    return _COORD[int(tic)]


def _clock_sectors():
    if not _CLOCKCACHE:
        import qlp_time
        _CLOCKCACHE.update(qlp_time._C)
    return _CLOCKCACHE


def datasets(tic):
    """Yield (kind, list of sector dicts)."""
    by = star_sector_files(tic)
    # clean: SPOC > TESS-SPOC > QLP(repair if bad), one per sector
    clean = []
    for sec in sorted(by):
        for p in PROVS:
            if p in by[sec]:
                t, y = load_raw(by[sec][p], tic, sec, p, repair=True)
                clean.append(dict(sector=sec, prov=p, t=t, y=y))
                break
    yield "clean", clean

    for kind, repair in (("qlp_raw", False), ("qlp_rep", True)):
        if all("QLP" in by[s] for s in by):
            arr = []
            for sec in sorted(by):
                t, y = load_raw(by[sec]["QLP"], tic, sec, "QLP", repair=repair)
                arr.append(dict(sector=sec, prov="QLP", t=t, y=y))
            yield kind, arr

    # provenance-pure subsets
    for prov in ("TESS-SPOC", "SPOC"):
        arr = []
        for sec in sorted(by):
            if prov in by[sec]:
                t, y = load_raw(by[sec][prov], tic, sec, prov, repair=True)
                arr.append(dict(sector=sec, prov=prov, t=t, y=y))
        if arr:
            yield "only_" + prov.replace("-", ""), arr


def wrap(x):
    return (x + 0.5) % 1.0 - 0.5


def _bin_template(v, dy, grid, nmin=3):
    edges = np.r_[grid[:-1], grid[-1] + (grid[1] - grid[0])]
    idx = np.digitize(v, edges) - 1
    val = np.full(len(grid), np.nan)
    for k in range(len(grid)):
        mm = idx == k
        if mm.sum() >= nmin:
            val[k] = np.median(dy[mm])
    good = np.isfinite(val)
    if good.sum() < 5:
        return None
    val = np.interp(grid, grid[good], val[good])
    return val


def build_template(sectors, c0, W, shifts, nb=161, smooth=7):
    # sparse single-sector cases (1800 s cadence) need fewer bins
    nwin = sum(int((np.abs(wrap((z["t"] / z["P"]) % 1.0 - c0 - shifts.get(z["sector"], 0.0))) < W).sum())
               for z in sectors)
    if nb == 161:
        nb = int(min(161, max(21, nwin // 4)))
        if nb < 60:
            smooth = 5
    grid = np.linspace(-W, W, nb)
    vv, yy = [], []
    for z in sectors:
        sh = shifts.get(z["sector"], 0.0)
        q = (z["t"] / z["P"]) % 1.0
        v = wrap(q - c0 - sh)
        m = np.abs(v) < W
        if m.sum():
            vv.append(v[m])
            yy.append(z["y"][m] / np.median(z["y"][m]) - 1.0 if False else z["y"][m] - 1.0)
    if not vv:
        return None
    v = np.concatenate(vv)
    y = np.concatenate(yy)
    val = _bin_template(v, y, grid, 3)
    if val is None:
        return None
    if smooth and smooth >= 3 and len(grid) > smooth + 2:
        val = savgol_filter(val, smooth, 2)
    base = np.median(val[np.abs(grid) > 0.8 * W])
    val = val - base
    # Fix the gauge: put the flux-deficit centroid of the template at v=0.
    # Otherwise rebuilding the template with updated shifts makes every shift
    # walk by the template offset each iteration.
    deficit = -np.minimum(val, 0.0)
    tot = deficit.sum()
    if tot > 0:
        vc = float((grid * deficit).sum() / tot)
        grid = grid - vc
    return grid, val


def coarse_shift(z, c0, wsearch, P, nb=None):
    """Rough centre of the dip in phase, searching c0 +- wsearch."""
    t, y = z["t"], z["y"]
    q = (t / P) % 1.0
    u = wrap(q - c0)
    m = np.abs(u) < wsearch
    if m.sum() < 8:
        return None
    # robust divide by local out-of-eclipse median
    med = np.median(y[m])
    yy = y[m] / med - 1.0
    uu = u[m]
    dur = abs(wsearch)
    if nb is None:
        nb = max(40, min(300, int(len(uu) / 8)))
    # bin by rank in u
    edges = np.linspace(-wsearch, wsearch, nb + 1)
    idx = np.digitize(uu, edges) - 1
    val = np.full(nb, np.nan)
    for k in range(nb):
        mm = idx == k
        if mm.sum() >= 1:
            val[k] = np.median(yy[mm])
    good = np.isfinite(val)
    if good.sum() < 5:
        return None
    k = np.nanargmin(val)
    # parabola refine with neighbours
    kk = k
    if 0 < k < nb - 1 and np.isfinite(val[k - 1:k + 2]).all():
        a, b, c = val[k - 1], val[k], val[k + 1]
        den = a - 2 * b + c
        if den > 0:
            kk = k + 0.5 * (a - c) / den
    return (edges[0] + (kk + 0.5) * (edges[1] - edges[0]))


def fit_shift(z, tpl, c0, P, W, delta0, broad=0.02, ngrid=81):
    """Fit y = a0 + a1*v + a2*T(v) with v=wrap(q-c0-delta)."""
    t, y = z["t"], z["y"]
    q = (t / P) % 1.0
    u0 = wrap(q - c0 - delta0)
    m = np.abs(u0) < W + abs(broad) + 0.01
    if m.sum() < 8:
        return None
    tt, yy = q[m], y[m]
    grid_t, val_t = tpl

    def sse(delta, keep=None):
        v = wrap(tt - c0 - delta)
        T = np.interp(v, grid_t, val_t, left=0.0, right=0.0)
        A = np.c_[np.ones_like(v), v, T]
        if keep is not None:
            A = A[keep]
            yv = yy[keep]
        else:
            yv = yy
        coef, *_ = np.linalg.lstsq(A, yv, rcond=None)
        r = yv - A @ coef
        return float(np.sum(r * r)), coef, r, v

    # coarse grid
    deltas = np.linspace(delta0 - broad, delta0 + broad, ngrid)
    ss = np.array([sse(d)[0] for d in deltas])
    d0 = deltas[int(np.argmin(ss))]
    step = deltas[1] - deltas[0]
    try:
        res = minimize_scalar(lambda d: sse(d)[0], bounds=(d0 - 2 * step, d0 + 2 * step),
                              method="bounded", options={"xatol": 1e-10})
        delta = float(res.x)
    except Exception:
        delta = float(d0)

    # robust clipping and refit
    s0, coef, r, v = sse(delta)
    sig = 1.4826 * np.median(np.abs(r - np.median(r)))
    keep = np.abs(r) < 4.0 * max(sig, 1e-6)
    if keep.sum() > 20 and keep.sum() < len(r):
        def sse_keep(d):
            vv = wrap(tt - c0 - d)
            T = np.interp(vv, grid_t, val_t, left=0.0, right=0.0)
            A = np.c_[np.ones_like(vv), vv, T][keep]
            co, *_ = np.linalg.lstsq(A, yy[keep], rcond=None)
            rr = yy[keep] - A @ co
            return float(np.sum(rr * rr)), co, rr, vv
        try:
            res = minimize_scalar(lambda d: sse_keep(d)[0],
                                  bounds=(delta - 1e-3, delta + 1e-3), method="bounded",
                                  options={"xatol": 1e-10})
            delta = float(res.x)
        except Exception:
            pass
        s0, coef, r, v = sse_keep(delta)
        wr = keep
    else:
        wr = np.ones(len(r), bool)

    # error from the second derivative of the unweighted SSE, scaled by residual variance
    h = max(1e-5, step * 5e-4)
    def chi2_unweighted(d):
        return sse(d)[0]
    c0s = chi2_unweighted(delta)
    cp = chi2_unweighted(delta + h)
    cm = chi2_unweighted(delta - h)
    curv = (cp - 2 * c0s + cm) / h ** 2
    ndata = int(np.sum(wr)) if keep.sum() > 20 and keep.sum() < len(r) else len(r)
    s2 = s0 / max(1, ndata - 4)
    if curv > 0:
        err = float(np.sqrt(2.0 * s2 / curv))
    else:
        err = np.nan
    # linear-covariance error (numeric model derivative)
    v = wrap(tt - c0 - delta)
    T = np.interp(v, grid_t, val_t, left=0.0, right=0.0)
    dT = (np.interp(v - h, grid_t, val_t, left=0.0, right=0.0)
          - np.interp(v + h, grid_t, val_t, left=0.0, right=0.0)) / (2 * h)
    B = np.c_[np.ones_like(v), v, T, -coef[2] * dT]
    if keep.sum() > 20 and keep.sum() < len(r):
        B = B[keep]
        rk = r
    else:
        rk = r
    try:
        s2b = np.sum(rk ** 2) / max(1, len(rk) - 4)
        cov = np.linalg.inv(B.T @ B) * s2b
        err_lin = float(np.sqrt(cov[3, 3]))
    except Exception:
        err_lin = np.nan
    return dict(delta=delta, err=err, err_lin=err_lin, amp=float(coef[2]),
                rms=float(sig), n=int(len(r)), nkeep=int(np.sum(wr)))


def measure_dataset(tic, dataset, n_iter=3, verbose=False, only=None):
    st = STARS[tic]
    P = st["P"]
    sects = []
    for z in dataset:
        zz = dict(z)
        zz["P"] = P
        zz["y"] = z["y"] / np.nanmedian(z["y"])
        sects.append(zz)
    out = {}
    for typ in ("p", "s"):
        c0 = st["c"][typ]
        W = st["W"][typ]
        ss = sects if only is None else [z for z in sects if z["sector"] in only.get(typ, ())]
        if not ss:
            out[typ] = {}
            continue
        shifts = {z["sector"]: coarse_shift(z, c0, st["wsearch"], P) or 0.0 for z in ss}
        for it in range(n_iter + 1):
            tpl = build_template(ss, c0, W, shifts)
            if tpl is None:
                break
            res = {}
            for z in ss:
                d0 = shifts[z["sector"]]
                r = fit_shift(z, tpl, c0, P, W, d0,
                              broad=0.02 if it == 0 else 0.008)
                if r is not None:
                    res[z["sector"]] = r
                    shifts[z["sector"]] = r["delta"]
            out[typ] = res
    return out


if __name__ == "__main__":
    only = [int(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else list(STARS)
    for tic in only:
        print("=====", tic, flush=True)
        for kind, ds in datasets(tic):
            print("  --", kind, [(z["sector"], z["prov"]) for z in ds], flush=True)
            out = measure_dataset(tic, ds)
            for typ in ("p", "s"):
                for sec, r in out.get(typ, {}).items():
                    print(f"    {typ} s{sec:<3} delta={r['delta']:+.5f} err={r['err']*1e3:7.3f} "
                          f"errlin={r['err_lin']*1e3:7.3f} amp={r['amp']:+.4f} n={r['n']}", flush=True)
