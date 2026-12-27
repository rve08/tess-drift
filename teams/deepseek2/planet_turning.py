"""Own exact-geometry conversion of the measured eclipse-gap drift into apsidal
turning omega_dot (deg/cycle), using a stretch e sin(omega) (Gaia speeds or
eclipse widths).

The eclipse gap phase f is a nonlinear function of (e, omega):
  conjunction true anomalies theta = +-pi/2 - omega;
  mean anomalies from Kepler; f = (M2-M1)/2pi mod 1.
We solve e cos(omega) for the observed f and the given e sin(omega), then
omega_dot = [drift/(P*86400)] / (df/domega).
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "planet_claim"

# which of our template types is the DEEPER (primary) eclipse
PRIMARY = {253270207: "p", 457579488: "p", 123951716: "s",
           82893635: "p", 139699256: "p", 158330804: "p"}

# stretches: our own width measurements (5% depth level) and Gaia-speed values
ES_WIDTH = {253270207: 0.263, 457579488: 0.466, 123951716: 0.176,
            82893635: 0.338, 139699256: 0.031, 158330804: 0.217}
ES_GAIA = {253270207: 0.272, 123951716: 0.22, 82893635: 0.429,
           139699256: 0.04, 158330804: 0.298, 457579488: 0.477}


def gap_phase(e, w):
    """Phase from the main eclipse (companion in front) to the second one."""
    M = []
    for th in (np.pi / 2 - w, -np.pi / 2 - w):
        E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(th / 2),
                           np.sqrt(1 + e) * np.cos(th / 2))
        M.append(E - e * np.sin(E))
    return ((M[1] - M[0]) / (2 * np.pi)) % 1.0


def solve_c(f, es):
    """Find e cos(omega) with e sin(omega)=es giving gap phase f (both signs tried)."""
    for sgn in (+1, -1):
        arr = np.linspace(-0.94, 0.94, 3761)
        v = ((np.array([gap_phase(np.hypot(c, sgn * es), np.arctan2(sgn * es, c)) for c in arr]) - f + 0.5) % 1) - 0.5
        k = np.where(v[1:] * v[:-1] <= 0)[0]
        if len(k):
            k = k[0]
            lo, hi = arr[k], arr[k + 1]
            vlo = v[k]
            for _ in range(50):
                mid = 0.5 * (lo + hi)
                vm = ((gap_phase(np.hypot(mid, sgn * es), np.arctan2(sgn * es, mid)) - f + 0.5) % 1) - 0.5
                if vm * vlo > 0:
                    lo = mid
                else:
                    hi = mid
            c = 0.5 * (lo + hi)
            return c, np.hypot(c, es), np.arctan2(sgn * es, c)
    return np.nan, np.nan, np.nan


def dfdw(e, w, h=1e-5):
    return (gap_phase(e, w + h) - gap_phase(e, w - h)) / (2 * h)


def main():
    gaps = pd.read_csv(OUT / "planet_gaps.csv")
    summ = pd.read_csv(OUT / "planet_gap_summary.csv")
    rows = []
    for tic in PRIMARY:
        g = gaps[(gaps.tic == tic) & (gaps.kind == "clean")]
        if len(g) == 0:
            continue
        dg = g.dg.to_numpy(float)
        if PRIMARY[tic] == "p":
            f = float(np.mod(np.mean(dg), 1.0))
        else:
            f = float(np.mod(-np.mean(dg), 1.0))
        for kind in ("clean", "qlp_rep"):
            s = summ[(summ.tic == tic) & (summ.kind == kind)]
            if not len(s):
                continue
            slope = float(s.slope_s_per_yr.iloc[0])
            errf = float(s.slope_err_scaled_s_per_yr.iloc[0])
            if not np.isfinite(errf):
                errf = float(s.slope_err_formal_s_per_yr.iloc[0])
            if PRIMARY[tic] == "s":
                slope = -slope
            P = float(gaps[gaps.tic == tic].attrs.get("P", np.nan)) if False else None
            from planet_timing import STARS
            P = STARS[tic]["P"]
            a = slope * P / 365.25  # s/lap
            ae = errf * P / 365.25
            for label, es in (("width", ES_WIDTH[tic]), ("gaia", ES_GAIA[tic])):
                if not np.isfinite(es):
                    continue
                c, e, w = solve_c(f, es)
                if not np.isfinite(c):
                    continue
                d = dfdw(e, w)
                per = (180 / np.pi) * 1e3 / (d * P * 86400)  # 1e-3 deg/cycle per s/lap
                turning = a * per
                ter = abs(ae * per)
                rows.append(dict(tic=tic, kind=kind, stretch=label, es=es, f=f,
                                 ecosw=c, e=e, w_deg=np.degrees(w),
                                 drift_s_per_lap=a, drift_err=ae,
                                 dfdw=d, turning_1e3=turning,
                                 turning_err_1e3=ter))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "planet_turning_own.csv", index=False)
    pd.set_option("display.width", 300)
    print(out[["tic", "kind", "stretch", "es", "f", "ecosw", "e", "drift_s_per_lap",
               "turning_1e3", "turning_err_1e3"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
