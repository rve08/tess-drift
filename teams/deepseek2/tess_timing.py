"""Own per-sector eclipse timing of TIC 158631654 from TESS FFI light curves.

Rule (RULE_heavy_dark.md): fold each sector at the Gaia eclipse period, build
one eclipse template, fit one time shift per sector and eclipse type to the
folded curve.  No individual eclipse is timed.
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
LC = TEAM / "cache" / "lc"

# Gaia DR4 EclipsingSpectroSB1 period (orientation / starting value only)
P_GAIA = 1.7870458807155059
TP_GAIA = -0.4486327906065082 - 1802.5
T0_GAIA = TP_GAIA - 0.001871320427631884
# The Gaia eclipse epoch is 0.1567 in phase away from the TESS minimum; this
# offset is measured from the TESS folded light curve itself (tess_look.py).
PHASE_PRIMARY = 0.1567
T0 = T0_GAIA + PHASE_PRIMARY * P_GAIA
P = P_GAIA
W = 0.060  # half window in phase


def load_sectors(flux_col="PDCSAP_FLUX"):
    out = []
    for f in sorted(glob.glob(str(LC / "*tess-spoc*.fits"))):
        h = fits.open(f)
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        y = np.asarray(d[flux_col], float)
        q = np.asarray(d["QUALITY"], int)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0)
        t, y = t[m], y[m]
        sec = int(h[0].header.get("SECTOR", 0))
        cad = float(np.nanmedian(np.diff(t)) * 86400)
        # normalise by the median out-of-eclipse level
        ph = ((t - T0) / P + 0.5) % 1 - 0.5
        oot = (np.abs(ph) > 0.08) & (np.abs(np.abs(ph) - 0.5) > 0.08)
        med = np.median(y[oot]) if oot.sum() > 20 else np.median(y)
        out.append(dict(sector=sec, t=t, y=y / med, cadence=cad))
    return out


def local_u(t, center):
    """Phase in [-0.5,0.5) relative to an eclipse centre (0 or 0.5)."""
    return ((t - (T0 + center * P)) / P + 0.5) % 1 - 0.5


def build_template(sectors, centers=(0.0, 0.5), shifts=None, cadence_max=400.0,
                   nbins=241, smooth=9, use_nights=None):
    """Binned median eclipse profile (rel_flux-1) on a regular phase grid.

    shifts: dict (center) -> dict sector -> phase shift to align.
    Only sectors with cadence <= cadence_max give shape.
    """
    if shifts is None:
        shifts = {c: {} for c in centers}
    grid = np.linspace(-W, W, nbins)
    tpl = {}
    for c in centers:
        xs, ys = [], []
        for z in sectors:
            if z["cadence"] > cadence_max:
                continue
            u = local_u(z["t"], c) - shifts[c].get(z["sector"], 0.0)
            m = np.abs(u) < W
            if m.sum() < 50:
                continue
            xs.append(u[m])
            ys.append(z["y"][m] - 1.0)
        x = np.concatenate(xs)
        y = np.concatenate(ys)
        edges = np.linspace(-W, W, nbins + 1)
        idx = np.digitize(x, edges) - 1
        vals = np.full(nbins, np.nan)
        for k in range(nbins):
            m = idx == k
            if m.sum() >= 4:
                vals[k] = np.median(y[m])
        # fill gaps by interpolation
        g = np.isfinite(vals)
        vals = np.interp(grid, grid[g], vals[g])
        vals = savgol_filter(vals, smooth, 3)
        # template baseline is zero far from the centre already (median OOT)
        vals -= np.median(vals[np.abs(grid) > 0.9 * W])
        tpl[c] = (grid, vals)
    return tpl


def fit_shift(sector_data, template, center, n_grid=161, broad=0.006):
    """Fit y = a0 + a1*u + a2*T(u-delta). Return delta(phase), err, coeffs, n, chi2."""
    t = sector_data["t"]
    y = sector_data["y"]
    u = local_u(t, center)
    m = np.abs(u) < W
    if m.sum() < 10:
        return None
    u = u[m]
    y = y[m]
    g, v = template[center]

    def prof(delta, use_mask=None):
        T = np.interp(u - delta, g, v, left=0.0, right=0.0)
        A = np.c_[np.ones_like(u), u, T]
        if use_mask is not None:
            A = A[use_mask]
            yy = y[use_mask]
        else:
            yy = y
        q, *_ = np.linalg.lstsq(A, yy, rcond=None)
        r = yy - A @ q
        return q, r

    # coarse grid then Brent refinement
    grid = np.linspace(-broad, broad, n_grid)
    chis = []
    for d in grid:
        q, r = prof(d)
        chis.append(np.sum(r * r))
    chis = np.array(chis)
    d0 = grid[np.argmin(chis)]
    res = minimize_scalar(lambda d: np.sum(prof(d)[1] ** 2),
                          bounds=(d0 - 2 * (grid[1] - grid[0]), d0 + 2 * (grid[1] - grid[0])),
                          method="bounded", options={"xatol": 1e-9})
    delta = res.x
    # one robust clipping pass
    q, r = prof(delta)
    sig = 1.4826 * np.median(np.abs(r - np.median(r)))
    keep = np.abs(r) < 4 * max(sig, 1e-6)
    if keep.sum() >= 20:
        res2 = minimize_scalar(lambda d: np.sum(prof(d, keep)[1] ** 2),
                               bounds=(delta - 0.0015, delta + 0.0015), method="bounded",
                               options={"xatol": 1e-9})
        delta = res2.x
        q, r = prof(delta, keep)
        sig = 1.4826 * np.median(np.abs(r - np.median(r)))
    else:
        keep = np.ones_like(u, dtype=bool)
    # curvature of chi2(delta) -> sigma(delta)
    dd = 1e-4
    c0 = np.sum(prof(delta, keep)[1] ** 2)
    cp = np.sum(prof(delta + dd, keep)[1] ** 2)
    cm = np.sum(prof(delta - dd, keep)[1] ** 2)
    curv = (cp - 2 * c0 + cm) / dd**2
    if curv > 0:
        err = np.sqrt(2.0 / curv)
    else:
        err = np.nan
    # also an empirical error from total least squares covariance
    T = np.interp(u - delta, g, v, left=0.0, right=0.0)
    A = np.c_[np.ones_like(u), u, T]
    Ak = A[keep]
    rk = y[keep] - Ak @ q
    dof = max(1, keep.sum() - 4)
    s2 = np.sum(rk**2) / dof
    try:
        cov = s2 * np.linalg.inv(Ak.T @ Ak)
        # delta sensitivity: dT/ddelta via numerical derivative
        dT = (np.interp(u - delta - dd, g, v, left=0, right=0)
              - np.interp(u - delta + dd, g, v, left=0, right=0)) / (2 * dd)
        B = np.c_[np.ones_like(u), u, T, -q[2] * dT]
        Bk = B[keep]
        cb = s2 * np.linalg.inv(Bk.T @ Bk)
        err_lin = np.sqrt(cb[3, 3])
    except np.linalg.LinAlgError:
        err_lin = np.nan
    return dict(delta=delta, err_stat=err, err_lin=err_lin, amp=q[2],
                n=int(keep.sum()), rms=sig, keep=keep, u=u, y=y)


def measure_all(sectors, templates, shifts=None):
    if shifts is None:
        shifts = {0.0: {}, 0.5: {}}
    rows = []
    detail = []
    for z in sectors:
        for c, typ in ((0.0, "p"), (0.5, "s")):
            r = fit_shift(z, templates, c)
            if r is None:
                continue
            delta = r["delta"]
            shifts[c][z["sector"]] = delta
            # cycle numbers: all eclipses contributing to this sector fold
            u = local_u(z["t"], c)
            m = np.abs(u) < W
            n_all = np.unique(np.round((z["t"][m] - (T0 + c * P)) / P).astype(int))
            # only cycles with reasonably many points in the window
            cnt = {int(n): int(np.sum(np.round((z["t"][m] - (T0 + c * P)) / P).astype(int) == n)) for n in n_all}
            good = [n for n, k in cnt.items() if k >= max(4, 0.2 * np.median(list(cnt.values())))]
            if len(good) == 0:
                good = list(cnt)
            nrep = int(np.median(good))
            t_meas = T0 + (c + delta) * P + nrep * P
            detail.append(dict(sector=z["sector"], type=typ, delta_phase=delta,
                               delta_sec=delta * P * 86400, err_phase_stat=r["err_stat"],
                               err_phase_lin=r["err_lin"], amp=r["amp"], rms=r["rms"],
                               n=r["n"], n_eclipses=len(good), cadence=z["cadence"]))
            e_phase = r["err_lin"] if np.isfinite(r["err_lin"]) else r["err_stat"]
            rows.append(dict(tic=158631654, type=typ, sector=z["sector"], time_btjd=t_meas,
                             cycle=nrep,
                             err_seconds=np.hypot(np.nan_to_num(e_phase) * P * 86400, 5.0),
                             n_eclipses=len(good)))
    return pd.DataFrame(rows), pd.DataFrame(detail), shifts


def linear_ephemeris(df):
    """Fit one shared period and separate T0 for p and s; return oc(sec), model."""
    n = df["cycle"].to_numpy(float)
    t = df["time_btjd"].to_numpy(float)
    sig = df["err_seconds"].to_numpy(float) / 86400.0
    typ = df["type"].to_numpy()
    X = np.zeros((len(df), 3))
    X[:, 0] = 1.0
    X[:, 1] = (typ == "s").astype(float)
    X[:, 2] = n
    for it in range(4):
        q, *_ = np.linalg.lstsq(X / sig[:, None], t / sig, rcond=None)
        r = t - X @ q
        chi2 = np.sum((r / sig) ** 2)
        dof = len(t) - 3
        s = np.sqrt(chi2 / dof)
        keep = np.abs(r) < 4 * np.sqrt(chi2 / dof) * sig
        if keep.all():
            break
        X, t, sig, n, typ = X[keep], t[keep], sig[keep], n[keep], typ[keep]
        df = df[keep].copy()
    oc = (t - X @ q) * 86400.0
    # covariance for the linear parameters
    cov = np.linalg.inv((X / sig[:, None]).T @ (X / sig[:, None]))
    return df, q, cov, oc, chi2, dof, s


if __name__ == "__main__":
    flux_col = sys.argv[1] if len(sys.argv) > 1 else "PDCSAP_FLUX"
    suffix = "sap" if flux_col == "SAP_FLUX" else "pdcsap"
    sectors = load_sectors(flux_col)
    print("sectors", [(z["sector"], round(z["cadence"])) for z in sectors])
    templates = build_template(sectors)
    shifts = {0.0: {}, 0.5: {}}
    for iteration in range(3):
        df, det, shifts = measure_all(sectors, templates, shifts)
        print(f"\n-- iteration {iteration} --")
        print(det[["sector", "type", "delta_sec", "err_phase_stat", "err_phase_lin", "amp", "rms", "n"]].round(3).to_string(index=False))
        templates = build_template(sectors, shifts=shifts)
    df, q, cov, oc, chi2, dof, s = linear_ephemeris(df)
    df["oc_seconds"] = oc
    print("\nlinear ephemeris: T0_p=%.6f T0_s-T0_p=%.6f P=%.9f" % (q[0], q[1], q[2]))
    print("period err = %.3e d; chi2=%.1f dof=%d red=%.2f" % (np.sqrt(cov[2, 2]) * s, chi2, dof, s**2))
    print(df[["sector", "type", "time_btjd", "cycle", "oc_seconds", "err_seconds", "n_eclipses"]].round(2).to_string(index=False))
    print("peak-to-peak p:", np.ptp(df.loc[df.type == "p", "oc_seconds"]), "median err p:", df.loc[df.type == "p", "err_seconds"].median())
    print("peak-to-peak s:", np.ptp(df.loc[df.type == "s", "oc_seconds"]), "median err s:", df.loc[df.type == "s", "err_seconds"].median())
    df.to_csv(TEAM / f"tess_oc_{suffix}.csv", index=False)
    det.to_csv(TEAM / f"tess_shift_detail_{suffix}.csv", index=False)
    # save templates
    for c, name in ((0.0, "primary"), (0.5, "secondary")):
        g, v = templates[c]
        pd.DataFrame({"phase": g, "rel_flux_minus_1": v}).to_csv(
            TEAM / f"template_{name}_{suffix}.csv", index=False)
