"""Fit a trapezoid to each TESS eclipse event of the 89 long-eclipse stars.

For each row of the shared events table (subset of the 89) load the locally
downloaded light curve for (TIC, sector), fit one eclipse with a trapezoid
(centre, depth, total length, ingress/egress fractions, linear baseline).
Writes odd_tess_events.csv and odd_tess_stars.csv.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
TESS = TEAM / "cache" / "odd" / "tess"
WEIGHED = {
    "394277090", "357031563", "287996698", "283270571", "196433833",
    "143149326", "9825807", "283027405", "107947020", "100527598", "400590337",
}
CACHE = {}


def load_lc(tic, sec):
    key = (str(tic), int(sec))
    if key in CACHE:
        return CACHE[key]
    path = TESS / f"{tic}_s{int(sec):04d}.fits"
    hdul = fits.open(path)
    d = hdul[1].data
    cols = d.columns.names
    q = np.asarray(d["QUALITY"]).astype(float) if "QUALITY" in cols else np.zeros(len(d))
    t = np.asarray(d["TIME"], float)
    if "PDCSAP_FLUX" in cols:
        y = np.asarray(d["PDCSAP_FLUX"], float)
        yerr = np.asarray(d["PDCSAP_FLUX_ERR"], float) if "PDCSAP_FLUX_ERR" in cols else None
        m = (q == 0) & np.isfinite(t) & np.isfinite(y)
        if m.sum() < 100 and "SAP_FLUX" in cols:
            y = np.asarray(d["SAP_FLUX"], float)
            yerr = np.asarray(d["SAP_FLUX_ERR"], float) if "SAP_FLUX_ERR" in cols else None
            m = (q == 0) & np.isfinite(t) & np.isfinite(y)
    else:
        y = np.asarray(d["SAP_FLUX"], float)
        yerr = np.asarray(d["SAP_FLUX_ERR"], float) if "SAP_FLUX_ERR" in cols else None
        m = (q == 0) & np.isfinite(t) & np.isfinite(y)
        if m.sum() < 100:
            m = ((q.astype(int) & 4096) == 0) & np.isfinite(t) & np.isfinite(y)
    t = t[m]
    y = y[m]
    if yerr is not None:
        yerr = yerr[m]
    med = np.nanmedian(y)
    y = y / med
    if yerr is not None:
        yerr = yerr / med
    o = np.argsort(t)
    CACHE[key] = (t[o], y[o], None if yerr is None else yerr[o])
    return CACHE[key]


def trap_shape(u, qin, qout):
    """Trapezoid: u=2(t-t0)/T in [-1,1]. qin/qout are fractions of T for each edge."""
    a = np.abs(u)
    q = np.where(u < 0, qin, qout)
    out = np.zeros_like(u)
    full = a <= np.maximum(1 - 2 * q, 0)
    out[full & (a <= 1)] = 1.0
    edge = (a > np.maximum(1 - 2 * q, 0)) & (a < 1)
    out[edge] = (1 - a[edge]) / (2 * q[edge])
    return out


def fit_event(t, y, c0, L0, depth0, window=None):
    """Fit one symmetric and one asymmetric trapezoid. Return dict."""
    if window is None:
        window = max(2.0 * L0, 0.22)
    sel = np.abs(t - c0) < window
    tt, yy = t[sel], y[sel]
    if len(tt) < 30:
        return None
    # robust scatter from points away from the eclipse centre
    out = np.abs(tt - c0) > max(0.65 * L0, 0.04)
    if out.sum() > 10:
        sig0 = 1.4826 * np.median(np.abs(yy[out] - np.median(yy[out])))
    else:
        sig0 = 1.4826 * np.median(np.abs(yy - np.median(yy)))
    sig0 = max(sig0, 1e-4)

    def model(p, asym=False):
        if asym:
            t0, dep, T, qi, qo, b, m = p
        else:
            t0, dep, T, q, b, m = p
            qi = qo = q
        u = 2 * (tt - t0) / T
        return b + m * (tt - t0) - dep * trap_shape(u, qi, qo)

    best = None
    for Tinit in [L0, max(0.7 * L0, 0.05), max(1.5 * L0, 0.08)]:
        for qinit in [0.08, 0.35]:
            p0 = [c0, max(depth0, 0.005), Tinit, qinit, 1.0, 0.0]
            lo = [c0 - max(0.45 * L0, 0.03), 0.0, 0.008, 0.002, 0.5, -0.5]
            hi = [c0 + max(0.45 * L0, 0.03), 1.0, max(4.0 * L0, 1.0), 0.5, 1.5, 0.5]
            p0 = np.clip(p0, np.array(lo) + 1e-9, np.array(hi) - 1e-9)
            try:
                r = least_squares(lambda p: (yy - model(p)) / sig0, p0, bounds=(lo, hi),
                                  loss="soft_l1", f_scale=1.0, max_nfev=200, x_scale=[0.01, 0.05, 0.05, 0.1, 0.01, 0.001])
            except Exception:
                continue
            cost = float(np.sum(np.minimum((r.fun) ** 2, 25.0)))
            if best is None or cost < best[0]:
                best = (cost, r.x, r)
    if best is None:
        return None
    cost, p, r = best
    # refine with asymmetric ingress/egress from the symmetric solution
    p0a = [p[0], p[1], p[2], p[3], p[3], p[4], p[5]]
    loa = [c0 - max(0.45 * L0, 0.03), 0.0, 0.008, 0.002, 0.002, 0.5, -0.5]
    hia = [c0 + max(0.45 * L0, 0.03), 1.0, max(4.0 * L0, 1.0), 0.5, 0.5, 1.5, 0.5]
    p0a = np.clip(p0a, np.array(loa) + 1e-9, np.array(hia) - 1e-9)
    try:
        ra = least_squares(lambda p: (yy - model(p, asym=True)) / sig0, p0a, bounds=(loa, hia),
                           loss="soft_l1", f_scale=1.0, max_nfev=300,
                           x_scale=[0.01, 0.05, 0.05, 0.1, 0.1, 0.01, 0.001])
        pa = ra.x
    except Exception:
        pa = None

    res = (yy - model(p)) / sig0
    ok = np.abs(res) < 5
    chi2red = float(np.mean(res[ok] ** 2))
    # fractional uncertainty on depth from the local jacobian, scaled by scatter
    try:
        cov = np.linalg.inv(r.jac.T @ r.jac) * max(chi2red, 1.0)
        err_depth = float(np.sqrt(cov[1, 1]))
        err_T = float(np.sqrt(cov[2, 2]))
        err_t0 = float(np.sqrt(cov[0, 0]))
    except Exception:
        err_depth = err_T = err_t0 = np.nan
    out = dict(
        t0_fit=float(p[0]), depth_fit=float(p[1]), T14_d=float(p[2]), q_edge=float(p[3]),
        base=float(p[4]), slope=float(p[5]), chi2red=chi2red, npts=len(tt),
        err_depth=err_depth, err_T14=err_T, err_t0=err_t0,
        window_d=float(window), success=bool(r.success),
    )
    if pa is not None:
        out.update(q_in=float(pa[3]), q_out=float(pa[4]), depth_asym=float(pa[1]),
                   T14_asym=float(pa[2]), t0_asym=float(pa[0]),
                   asym=(float(pa[4]) - float(pa[3])) / max(float(pa[3] + pa[4]), 1e-4))
    return out


def main():
    L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv",
                    dtype={"gaia_dr4": str, "tic": str})
    L["tic_s"] = L["tic"].fillna("").str.replace(".0", "", regex=False)
    sub = L[~L["tic_s"].isin(WEIGHED)].copy()
    gset = set(sub["gaia_dr4"].astype(str))
    E = pd.read_csv(TEAM.parent / "claude" / "shared" / "check_long_eclipses_events.csv",
                    dtype={"g": str, "tic": str})
    E["tic_s"] = E["tic"].fillna("").str.replace(".0", "", regex=False)
    ev = E[E["g"].isin(gset) & E["sector"].notna()].copy().reset_index(drop=True)
    print("events", len(ev), flush=True)

    rows = []
    for k, r in ev.iterrows():
        tic, sec = str(r["tic_s"]), int(r["sector"])
        try:
            t, y, ye = load_lc(tic, sec)
        except Exception as exc:
            print("load fail", tic, sec, repr(exc)[:100], flush=True)
            rows.append(dict(r.to_dict(), fit_note="load fail"))
            continue
        c0 = float(r["date"] + (r["shift"] if np.isfinite(r["shift"]) else 0.0))
        L0 = float(r["L"]) if np.isfinite(r["L"]) and r["L"] > 0 else 0.3
        depth0 = float(r["depth"]) if np.isfinite(r["depth"]) else 0.1
        out = fit_event(t, y, c0, L0, depth0)
        if out is None:
            rows.append(dict(r.to_dict(), fit_note="no fit"))
            continue
        out["fit_note"] = ""
        rows.append(dict(r.to_dict(), **out))
        print(k, tic, sec, "c0=%.3f L=%.3f dep0=%.3f -> t0=%.3f dep=%.3f T=%.3f q=%.2f qin=%.2f qout=%.2f chi2=%.2f" % (
            c0, L0, depth0, out["t0_fit"], out["depth_fit"], out["T14_d"], out["q_edge"],
            out.get("q_in", np.nan), out.get("q_out", np.nan), out["chi2red"]), flush=True)

    R = pd.DataFrame(rows)
    R.to_csv(TEAM / "odd_tess_events.csv", index=False)
    print("wrote odd_tess_events.csv", len(R), flush=True)


if __name__ == "__main__":
    main()
