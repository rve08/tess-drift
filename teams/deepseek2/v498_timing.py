"""Own eclipse timing for V498 Cygni (TIC 13968858), job 7-v498cyg.

SPOC 120-s PDCSAP light curves, six sectors.  Each pair has its own empirical
template for primary and secondary eclipse; one shift per sector and type.
The other pair's eclipses and the other eclipse of the same pair are masked
when building/fitting a template.
"""
from __future__ import annotations

import glob
import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import minimize_scalar
from scipy.signal import savgol_filter

TEAM = pathlib.Path(__file__).resolve().parent
LC = TEAM / "cache" / "v498" / "lc"

# Southworth 2022 (arXiv:2201.02516) equations 3 and 4, converted from BJD to BTJD
PAIR = {
    "A": dict(P=3.484806, T0=1723.1091, W=0.145, mask_other=0.09),
    "B": dict(P=1.438457, T0=1727.4821, W=0.080, mask_other=0.15),
}


def load_sectors(flux_col="PDCSAP_FLUX"):
    out = []
    for f in sorted(LC.glob("*.fits")):
        h = fits.open(f)
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        y = np.asarray(d[flux_col], float)
        q = np.asarray(d["QUALITY"], int)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0)
        t, y = t[m], y[m]
        med = np.median(y)
        out.append(dict(sector=int(h[0].header["SECTOR"]), t=t, y=y / med,
                        cadence=float(np.median(np.diff(t)) * 86400)))
    return out


def phase_center(t, P, T0, c):
    """Phase in [-0.5,0.5) relative to centre c (0 or 0.5)."""
    return ((t - (T0 + c * P)) / P + 0.5) % 1 - 0.5


def other_eclipse_mask(t, other, shifts=None):
    """True where the data are OUTSIDE the other pair's eclipses."""
    P = other["P"]
    T0 = other["T0"]
    W = other["mask_other"]
    ok = np.ones_like(t, dtype=bool)
    for c in (0.0, 0.5):
        u = phase_center(t, P, T0, c)
        if shifts is not None:
            u = u - shifts.get(c, 0.0)
        ok &= np.abs(u) > W
    return ok


def build_template(sectors, pair, pairname, c, shifts=None, nbins=241, smooth=11):
    other = PAIR["B" if pairname == "A" else "A"]
    grid = np.linspace(-pair["W"], pair["W"], nbins)
    xs, ys = [], []
    for z in sectors:
        t, y = z["t"], z["y"]
        u = phase_center(t, pair["P"], pair["T0"], c)
        if shifts is not None:
            u = u - shifts.get((pairname, c), {}).get(z["sector"], 0.0)
        m = (np.abs(u) < pair["W"]) & other_eclipse_mask(t, other)
        if m.sum() < 50:
            continue
        xs.append(u[m])
        ys.append(y[m] - 1.0)
    x = np.concatenate(xs)
    y = np.concatenate(ys)
    edges = np.linspace(-pair["W"], pair["W"], nbins + 1)
    idx = np.digitize(x, edges) - 1
    vals = np.full(nbins, np.nan)
    for k in range(nbins):
        m = idx == k
        if m.sum() >= 4:
            vals[k] = np.median(y[m])
    g = np.isfinite(vals)
    vals = np.interp(grid, grid[g], vals[g])
    vals = savgol_filter(vals, smooth, 3)
    vals -= np.median(vals[np.abs(grid) > 0.85 * pair["W"]])
    return grid, vals


def fit_shift(z, pair, pairname, template, c, broad=0.008, ngrid=161):
    other = PAIR["B" if pairname == "A" else "A"]
    t, y = z["t"], z["y"]
    u = phase_center(t, pair["P"], pair["T0"], c)
    m = (np.abs(u) < pair["W"]) & other_eclipse_mask(t, other)
    if m.sum() < 20:
        return None
    u, y = u[m], y[m]
    g, v = template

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

    grid = np.linspace(-broad, broad, ngrid)
    chis = np.array([np.sum(prof(d)[1] ** 2) for d in grid])
    d0 = grid[np.argmin(chis)]
    step = grid[1] - grid[0]
    res = minimize_scalar(lambda d: np.sum(prof(d)[1] ** 2),
                          bounds=(d0 - 2 * step, d0 + 2 * step), method="bounded",
                          options={"xatol": 1e-10})
    delta = res.x
    q, r = prof(delta)
    sig = 1.4826 * np.median(np.abs(r - np.median(r)))
    keep = np.abs(r) < 4 * max(sig, 1e-6)
    if keep.sum() >= 30:
        res2 = minimize_scalar(lambda d: np.sum(prof(d, keep)[1] ** 2),
                               bounds=(delta - 0.0015, delta + 0.0015), method="bounded",
                               options={"xatol": 1e-10})
        delta = res2.x
        q, rk = prof(delta, keep)
        sig = 1.4826 * np.median(np.abs(rk - np.median(rk)))
    else:
        q, rk = prof(delta)
        keep = np.ones_like(keep, dtype=bool)
    # linear covariance error on shift via numerical derivative of template
    T = np.interp(u - delta, g, v, left=0.0, right=0.0)
    dd = 2e-5
    dT = (np.interp(u - delta - dd, g, v, left=0, right=0)
          - np.interp(u - delta + dd, g, v, left=0, right=0)) / (2 * dd)
    B = np.c_[np.ones_like(u), u, u * u, T, -q[3] * dT]
    Bk = B[keep]
    dof = max(1, keep.sum() - 5)
    s2 = np.sum(rk**2) / dof
    try:
        cb = s2 * np.linalg.inv(Bk.T @ Bk)
        err = np.sqrt(cb[4, 4])
    except np.linalg.LinAlgError:
        err = np.nan
    return dict(delta=delta, err=err, amp=q[3], rms=sig, n=int(keep.sum()), keep=keep,
                u=u, y=y, n_grid=int(m.sum()))


def measure(sectors, templates, shifts):
    rows, det = [], []
    for pairname in ("A", "B"):
        pair = PAIR[pairname]
        for c, typ in ((0.0, "p"), (0.5, "s")):
            tpl = templates[(pairname, c)]
            for z in sectors:
                r = fit_shift(z, pair, pairname, tpl, c)
                if r is None:
                    continue
                shifts.setdefault((pairname, c), {})[z["sector"]] = r["delta"]
                # cycles present in the fitted window
                u = phase_center(z["t"], pair["P"], pair["T0"], c)
                m = (np.abs(u) < pair["W"]) & other_eclipse_mask(
                    z["t"], PAIR["B" if pairname == "A" else "A"])
                cyc_all = np.round((z["t"][m] - (pair["T0"] + c * pair["P"])) / pair["P"]).astype(int)
                vals, cnts = np.unique(cyc_all, return_counts=True)
                good = vals[cnts >= max(5, 0.2 * np.median(cnts))]
                if len(good) == 0:
                    good = vals
                nrep = int(np.median(good))
                t_meas = pair["T0"] + (c + r["delta"]) * pair["P"] + nrep * pair["P"]
                err_sec = r["err"] * pair["P"] * 86400
                rows.append(dict(tic=13968858, pair=pairname, type=typ, sector=z["sector"],
                                 time_btjd=t_meas, cycle=nrep,
                                 err_seconds=np.hypot(np.nan_to_num(err_sec), 5.0),
                                 n_eclipses=len(good)))
                det.append(dict(pair=pairname, type=typ, sector=z["sector"],
                                delta_phase=r["delta"], delta_seconds=r["delta"] * pair["P"] * 86400,
                                err_seconds=err_sec, amp=r["amp"], rms=r["rms"],
                                n=r["n"], n_eclipses=len(good), cadence=z["cadence"]))
    return pd.DataFrame(rows), pd.DataFrame(det)


def linear_ephemeris(df):
    """Separate p/s epochs, one shared period per pair."""
    out = []
    result = {}
    for pairname in ("A", "B"):
        d = df[df["pair"] == pairname].copy()
        t = d.time_btjd.to_numpy(float)
        sig = d.err_seconds.to_numpy(float) / 86400.0
        n = d.cycle.to_numpy(float)
        typ = d.type.to_numpy()
        X = np.c_[np.ones(len(d)), (typ == "s").astype(float), n]
        for _ in range(3):
            q, *_ = np.linalg.lstsq(X / sig[:, None], t / sig, rcond=None)
            r = t - X @ q
            chi2 = np.sum((r / sig) ** 2)
            keep = np.abs(r) < 4 * np.sqrt(chi2 / (len(d) - 3)) * sig
            if keep.all():
                break
            d, t, sig, n, typ, X = d[keep], t[keep], sig[keep], n[keep], typ[keep], X[keep]
        oc = (t - X @ q) * 86400.0
        cov = np.linalg.inv((X / sig[:, None]).T @ (X / sig[:, None]))
        d["oc_seconds"] = oc
        out.append(d)
        result[pairname] = dict(q=q, chi2=chi2, dof=len(d) - 3,
                                P=q[2], T0p=q[0], T0s=q[0] + q[1],
                                sp=np.sqrt(cov[2, 2]) * np.sqrt(chi2 / (len(d) - 3)))
    return pd.concat(out), result


if __name__ == "__main__":
    flux_col = sys.argv[1] if len(sys.argv) > 1 else "PDCSAP_FLUX"
    suffix = "sap" if flux_col == "SAP_FLUX" else "pdcsap"
    sectors = load_sectors(flux_col)
    print("sectors", [(z["sector"], len(z["t"]), round(z["cadence"])) for z in sectors])
    shifts = {}
    for it in range(3):
        templates = {}
        for pairname in ("A", "B"):
            for c in (0.0, 0.5):
                templates[(pairname, c)] = build_template(
                    sectors, PAIR[pairname], pairname, c, shifts=shifts)
        rows, det = measure(sectors, templates, shifts)
        print(f"\n-- iteration {it} --")
        print(det.groupby(["pair", "type"]).agg(
            n=("n", "mean"), rms=("rms", "mean"),
            err_avg=("err_seconds", "mean")).round(3).to_string())
    rows, lin = linear_ephemeris(rows)
    for pairname in ("A", "B"):
        r = lin[pairname]
        print("\n%s linear: T0p=%.6f T0s-T0p=%.6f P=%.6f +- %.6f chi2=%.1f dof=%d"
              % (pairname, r["T0p"], r["q"][1], r["P"], r["sp"], r["chi2"], r["dof"]))
        d = rows[rows.pair == pairname]
        print(d[["sector", "type", "oc_seconds", "err_seconds", "cycle", "n_eclipses"]].round(1).to_string(index=False))
        print("  p p2p=%.1f median_err=%.1f ; s p2p=%.1f median_err=%.1f"
              % (np.ptp(d[d.type=="p"].oc_seconds), d[d.type=="p"].err_seconds.median(),
                 np.ptp(d[d.type=="s"].oc_seconds) if len(d[d.type=="s"]) else np.nan,
                 d[d.type=="s"].err_seconds.median() if len(d[d.type=="s"]) else np.nan))
    rows.to_csv(TEAM / f"v498_oc_{suffix}.csv", index=False)
    det.to_csv(TEAM / f"v498_shift_detail_{suffix}.csv", index=False)
    # templates
    for (pn, c), (g, v) in templates.items():
        pd.DataFrame({"phase": g, "rel_flux_minus_1": v}).to_csv(
            TEAM / f"v498_template_{pn}_{int(c*2)}_{suffix}.csv", index=False)
