"""62-ds-a: own eclipse times from the fitted disc light curve (step 3, v2).

Uses the parametric inner-pair model (smooth template) and a per-eclipse
time shift.  No binned empirical template artefacts.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import dm_sge_fold as F
import dm_sge_shapefit as S

TEAM, OUT = F.TEAM, F.OUT
SECTORS = F.SECTORS
P_FIX, T0_FIX = 2.77532231, 1683.87546
DIP_MASK = S.DIP_MASK
NGRID = 30000
PHGRID = np.arange(NGRID) / NGRID


def build_grid(par7):
    p = np.r_[par7, np.zeros(len(SECTORS))]
    return S.model(p, PHGRID, np.zeros(NGRID, int), [])


def load_sector(sec, ap, mask):
    t, y = F.load_own(sec, ap, mask)
    ph = ((t - T0_FIX) / P_FIX) % 1.0
    oot = ((ph > 0.2) & (ph < 0.3)) | ((ph > 0.7) & (ph < 0.8))
    y = y / np.median(y[oot])
    for lo, hi in DIP_MASK.get(sec, []):
        mm = (t > lo) & (t < hi)
        t, y = t[~mm], y[~mm]
    ph = ((t - T0_FIX) / P_FIX) % 1.0
    oot = ((ph > 0.2) & (ph < 0.3)) | ((ph > 0.7) & (ph < 0.8))
    sig = 1.4826 * np.median(np.abs(y[oot] - np.median(y[oot])))
    return t, y, sig


def main(ap="f2", mask="02048"):
    par = np.load(TEAM / f"dm_sge_shape_fit_{ap}_{mask}.npy")
    m = build_grid(par[:7])
    data = {sec: load_sector(sec, ap, mask) for sec in SECTORS}
    rows = []
    dts = np.arange(-0.0035, 0.003501, 0.00002)
    for sec in SECTORS:
        t, y, sig = data[sec]
        n0 = int(np.floor((t.min() - T0_FIX) / (P_FIX / 2)))
        n1 = int(np.ceil((t.max() - T0_FIX) / (P_FIX / 2)))
        for n in range(n0, n1 + 1):
            tc = T0_FIX + n * P_FIX / 2
            kind = "p" if n % 2 == 0 else "s"
            mm = np.abs(t - tc) < 0.115
            if mm.sum() < 6:
                continue
            tt, yy = t[mm], y[mm]
            chi = np.empty(len(dts))
            for i, dt in enumerate(dts):
                ph = ((tt - (tc + dt)) / P_FIX) % 1.0
                v = np.interp(ph, PHGRID, m, period=1.0)
                A = np.column_stack([np.ones_like(v), v])
                co = np.linalg.lstsq(A, yy, rcond=None)[0]
                r = yy - A @ co
                chi[i] = np.sum(r**2) / sig**2
            i0 = int(np.argmin(chi))
            if 0 < i0 < len(dts) - 1:
                y0, y1, y2 = chi[i0 - 1], chi[i0], chi[i0 + 1]
                den = y0 - 2 * y1 + y2
                off = 0.5 * (y0 - y2) / den if den > 0 else 0.0
                dt = dts[i0] + off * (dts[1] - dts[0])
                err = np.sqrt(2.0 / den) * (dts[1] - dts[0]) if den > 0 else np.nan
                chired = y1 / max(1, len(yy) - 3)
            else:
                dt, err, chired = dts[i0], np.nan, np.nan
            rows.append(dict(sec=sec, n=n, kind=kind, tc=tc, tobs=tc + dt, dt=dt,
                             dt_err=err, chi2red=chired, npts=int(mm.sum())))
    d = pd.DataFrame(rows)
    # linear ephemeris from primaries only (robust: sigma from scatter)
    p = d[d.kind == "p"].copy()
    co = np.polyfit(p.n / 2.0, p.tobs, 1)   # slope = P (since x=n/2), intercept T0
    P = co[0]; T0 = co[1]
    d["oc_s"] = (d.tobs - (T0 + d.n * P / 2)) * 86400
    print(f"linear ephemeris primaries: P={P:.8f} T0={T0:.6f}")
    print("primary O-C rms %.1f s (n=%d), secondary rms %.1f s (n=%d)" %
          (d[d.kind == "p"].oc_s.std(), (d.kind == "p").sum(),
           d[d.kind == "s"].oc_s.std(), (d.kind == "s").sum()))
    print(d.groupby(["sec", "kind"])["oc_s"].agg(["mean", "std", "count"]).to_string())
    d.to_csv(TEAM / f"dm_sge_timing2_{ap}_{mask}.csv", index=False)
    print(d[d.kind == "p"][["sec", "n", "tobs", "dt", "dt_err", "oc_s"]].to_string(index=False))
    return d, P, T0


if __name__ == "__main__":
    for ap, mask in [("f2", "02048"), ("f2", "0"), ("f1", "02048")]:
        print("\n=====", ap, mask)
        d, P, T0 = main(ap, mask)
