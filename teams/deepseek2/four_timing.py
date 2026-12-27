"""Measure primary/secondary eclipse times of both pairs for the four-lap stars."""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.signal import savgol_filter

import four_data as fd

TEAM = pathlib.Path(__file__).resolve().parent

# period and phase centers (phase = (t/P) mod 1; centers ordered deeper first)
SPEC = {
    "470026602": dict(PA=1.771909, PB=1.4224822,
                      cA=[0.9425, 0.4425], cB=[0.6225, 0.1225]),
    "306768262": dict(PA=2.611112, PB=1.7289645,
                      cA=[0.4775, 0.8775], cB=[0.5675, 0.0775]),
    "11479549": dict(PA=2.753438, PB=2.8234774,
                     cA=[0.2475, 0.7875], cB=[0.0225, 0.5325]),
    "195335089": dict(PA=1.134705, PB=0.67895,
                      cA=[0.0175, 0.5175], cB=[0.3125, 0.8175]),
}

W = 0.085       # half window, cycles
WM = 0.085      # other-pair masking half window, cycles
NBIN = 200


def circ_dist(ph, c):
    return np.abs(((ph - c + 0.5) % 1.0) - 0.5)


def build_u_template(secs, P, c, Pother, cother, W=W, WM=WM):
    us, ys = [], []
    for z in secs:
        ph = (z["t"] / P) % 1.0
        u = ((ph - c + 0.5) % 1.0) - 0.5
        m = np.abs(u) < W
        pho = (z["t"] / Pother) % 1.0
        for co in cother:
            m &= circ_dist(pho, co) > WM
        us.append(u[m])
        ys.append(z["y"][m] - 1.0)
    u = np.concatenate(us)
    y = np.concatenate(ys)
    edges = np.linspace(-W, W, NBIN + 1)
    idx = np.minimum(np.digitize(u, edges) - 1, NBIN - 1)
    grid = 0.5 * (edges[:-1] + edges[1:])
    vals = np.array([np.median(y[idx == k]) if (idx == k).sum() > 3 else np.nan
                     for k in range(NBIN)])
    ok = np.isfinite(vals)
    vals = np.interp(grid, grid[ok], vals[ok])
    vals = savgol_filter(vals, 7, 3, mode="interp")
    vals -= np.median(vals)
    return grid, vals, len(u)


def fit_shift(z, P, grid, vals, c, Pother, cother, W=W, WM=WM):
    ph = (z["t"] / P) % 1.0
    u = ((ph - c + 0.5) % 1.0) - 0.5
    m = np.abs(u) < W
    pho = (z["t"] / Pother) % 1.0
    for co in cother:
        m &= circ_dist(pho, co) > WM
    uu = u[m]
    yy = z["y"][m] - 1.0
    if len(uu) < 15:
        return None

    def prof(delta):
        T = np.interp(uu - delta, grid, vals)
        A = np.c_[np.ones_like(uu), uu, T]
        q, *_ = np.linalg.lstsq(A, yy, rcond=None)
        return q, yy - A @ q

    # coarse scan, the O-C can be ~0.005 cycles; scan enough
    ds = np.linspace(-0.035, 0.035, 141)
    chis = np.array([np.sum(prof(d)[1] ** 2) for d in ds])
    d0 = ds[np.argmin(chis)]
    step = ds[1] - ds[0]
    res = minimize_scalar(lambda d: np.sum(prof(d)[1] ** 2),
                          bounds=(d0 - 2 * step, d0 + 2 * step),
                          method="bounded", options={"xatol": 1e-11})
    delta = res.x
    q, r = prof(delta)
    rms = r.std()
    # chi2 curvature in flux^2; convert to cycles with observed scatter
    dd = 0.001
    c0 = np.sum(r ** 2)
    cp = np.sum(prof(delta + dd)[1] ** 2)
    cm = np.sum(prof(delta - dd)[1] ** 2)
    curv = (cp + cm - 2 * c0) / dd**2
    err = rms * np.sqrt(2 / max(curv, 1e-30))
    return dict(delta=delta, err=err, amp=q[2], rms=rms, n=len(uu))


def run_one(tic):
    sp = SPEC[tic]
    secs = fd.load(tic)
    print("\n================ TIC", tic)
    out = {}
    for lab in ("A", "B"):
        P = sp["P" + lab]
        cs = sp["c" + lab]
        PO = sp["PB" if lab == "A" else "PA"]
        co = sp["cB" if lab == "A" else "cA"]
        print("\n Pair", lab, "P", P, "centers", cs)
        for typ, c in zip(("p", "s"), cs):
            grid, vals, nt = build_u_template(secs, P, c, PO, co)
            rows = []
            for z in secs:
                r = fit_shift(z, P, grid, vals, c, PO, co)
                if r is None:
                    print("   ", typ, z["sector"], "no fit")
                    continue
                r.update(sector=z["sector"], type=typ, tmid=float(np.median(z["t"])))
                rows.append(r)
            print("  type", typ, "template n", nt,
                  "fits", [(q["sector"], round(q["delta"], 6), round(q["err"], 6),
                            round(q["amp"], 3), q["n"]) for q in rows])
            out.setdefault((lab, typ), []).extend(rows)
    return secs, out


def combine_times(tic, secs, out):
    sp = SPEC[tic]
    allrows = []
    for lab in ("A", "B"):
        P = sp["P" + lab]
        cs = sp["c" + lab]
        pdct = {q["sector"]: q for q in out.get((lab, "p"), [])}
        sdct = {q["sector"]: q for q in out.get((lab, "s"), [])}
        for sec in sorted(set(pdct) | set(sdct)):
            if sec not in pdct or sec not in sdct:
                continue
            rp = pdct[sec]
            rs = sdct[sec]
            nrep = int(round(rp["tmid"] / P - cs[0] - rp["delta"]))
            tp = (nrep + cs[0] + rp["delta"]) * P
            ts = (nrep + cs[1] + rs["delta"]) * P
            allrows.append(dict(pair=lab, sector=sec, nrep=nrep,
                                t_p=tp, t_s=ts,
                                p_delta=rp["delta"], s_delta=rs["delta"],
                                p_err=rp["err"], s_err=rs["err"],
                                p_rms=rp["rms"], s_rms=rs["rms"],
                                p_amp=rp["amp"], s_amp=rs["amp"],
                                p_n=rp["n"], s_n=rs["n"]))
    return pd.DataFrame(allrows)


def report_fit(tic, r):
    sp = SPEC[tic]
    for lab in ("A", "B"):
        d = r[r.pair == lab].sort_values("sector")
        if len(d) == 0:
            continue
        P = sp["P" + lab]
        print("\n  ", lab, "times table:")
        print(d[["sector", "nrep", "t_p", "t_s", "p_delta", "s_delta",
                 "p_err", "s_err", "p_amp", "s_amp", "p_rms", "s_rms"]]
              .round(6).to_string(index=False))
        # weighted shared-period linear ephemeris, separate p/s zero points
        t = np.r_[d.t_p.values, d.t_s.values]
        typ = np.r_[np.zeros(len(d)), np.ones(len(d))]
        nn = np.r_[d.nrep.values, d.nrep.values].astype(float)
        sig = np.r_[d.p_err.values, d.s_err.values] * P * 86400
        sig = np.maximum(sig, 5.0)
        X = np.c_[np.ones(len(t)), typ, nn]
        q, *_ = np.linalg.lstsq(X / sig[:, None], t / sig, rcond=None)
        res = (t - X @ q) * 86400
        print("   linear shared P %.9f  O-C p %s  s %s  chi2 %.1f/%d" %
              (q[2], np.round(res[typ == 0], 1), np.round(res[typ == 1], 1),
               np.sum((res / sig) ** 2), len(t) - 3))
        d = d.copy()
        d["p_oc_s"] = res[typ == 0]
        d["s_oc_s"] = res[typ == 1]
        # remove linear trend from p-s separation via slope estimate
        sep = (d.s_delta.values - d.p_delta.values) * P * 86400
        err_sep = np.hypot(d.p_err.values, d.s_err.values) * P * 86400
        tt = d.t_p.values
        Xs = np.c_[np.ones(len(tt)), (tt - tt.mean()) / 365.25]
        ws = 1 / np.maximum(err_sep, 5.0)
        qs, *_ = np.linalg.lstsq(Xs * ws[:, None], sep * ws, rcond=None)
        cov = np.linalg.inv((Xs * ws[:, None]).T @ (Xs * ws[:, None]))
        print("   separation s %s +- %s ; slope %.1f +- %.1f s/yr" %
              (np.round(sep, 1), np.round(err_sep, 1), qs[1], np.sqrt(cov[1, 1])))
        d.to_csv(TEAM / f"four_{tic}_{lab}_times.csv", index=False)


if __name__ == "__main__":
    for tic in SPEC:
        secs, out = run_one(tic)
        r = combine_times(tic, secs, out)
        report_fit(tic, r)
