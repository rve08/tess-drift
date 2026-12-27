"""Exploration: multi-start joint fits for the four hidden third stars."""
from __future__ import annotations
import itertools
import sys

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import four_hidden_lib as L


def initial_from_tables(tic):
    c = pd.read_csv(L.TEAM / "clock_nine.csv").set_index("tic")
    p = pd.read_csv(L.DS2 / "positions_nine.csv").set_index("tic")
    s = pd.read_csv(L.DS2 / "speeds_nine.csv").set_index("tic")
    Pc, ec, omc = float(c.loc[tic, "P_out_d"]), float(c.loc[tic, "stretch_e"]), np.radians(c.loc[tic, "omega_deg"])
    Tper = float(c.loc[tic, "date_peri_btjd"])
    Ks = float(c.loc[tic, "K_s"])
    inc = np.radians(p.loc[tic, "inc_deg"])
    Om = np.radians(p.loc[tic, "Omega_deg"])
    aph = float(p.loc[tic, "a_phot_mas"])
    plx = float(p.loc[tic, "plx_mas"])
    Psp = float(s.loc[tic, "P"])
    return dict(c=c, p=p, s=s, Pc=Pc, ec=ec, omc=omc, Tper=Tper, Ks=Ks, inc=inc, Om=Om,
                aph=aph, plx=plx, Psp=Psp)


def theta_from(P, e, Tp, omega, inc, node, a12, S, plx):
    return np.array([np.log(P), e, Tp, omega, inc, node, a12, S, plx])


def try_start(D, theta0, nfev=250):
    lo = np.array([np.log(300.0), 0.0, theta0[2] - 900.0, -2 * np.pi, 0.03, -2 * np.pi, 0.05, -6.0, 0.05])
    hi = np.array([np.log(9000.0), 0.95, theta0[2] + 900.0, 4 * np.pi, np.pi - 0.03, 4 * np.pi, 100.0, 6.0, 60.0])
    x0 = np.clip(theta0, lo + 1e-6, hi - 1e-6)

    def fun(x):
        r = L.chi2_theta(x, D)
        if np.isscalar(r):
            return np.full(len(D.tc) + len(D.tv) + len(D.ta), 1e5)
        return r
    try:
        sol = least_squares(fun, x0, bounds=(lo, hi), max_nfev=nfev, xtol=1e-11, ftol=1e-11, x_scale="jac")
        return sol, L.chi2_theta(sol.x, D, want_parts=True)
    except Exception as ex:
        return None, None


def run_star(tic, verbose=True):
    info = initial_from_tables(tic)
    Pc, ec, omc, Tper, Ks = info["Pc"], info["ec"], info["omc"], info["Tper"], info["Ks"]
    inc, Om, aph, plx = info["inc"], info["Om"], info["aph"], info["plx"]
    c = info["c"]
    D = L.StarData(tic, float(c.loc[tic, "P_in_d"]))
    # representative P starts
    Ps = sorted(set([round(Pc), round(info["Psp"]), round(float(info["p"].loc[tic, "P"])),
                     round(0.5 * (Pc + info["Psp"])), 2400, 2800, 3200, 3600, 4200, 5000]))
    best = None
    allres = []
    for P0 in Ps:
        # shift Tper so the phase at TREF is compatible: keep Tperi nearest 2500 for this P
        Tp0 = Tper + np.round((L.TREF - Tper) / P0) * P0
        a12 = Ks * L.AU_LIGHT_S / np.sin(inc)
        F = aph / plx / a12
        for (om, ic, nd, S) in itertools.product([omc, omc + np.pi], [inc, np.pi - inc],
                                                 [Om, Om + np.pi], [1 - F, 1 + F]):
            th = theta_from(P0, min(ec, 0.9), Tp0, om, ic, nd, a12, S, plx)
            sol, parts = try_start(D, th, nfev=120)
            if sol is None:
                continue
            allres.append((float(sol.cost * 2), P0, om, ic, nd, S, sol.x.copy(), parts["chi2"]))
    allres.sort(key=lambda z: z[0])
    if verbose:
        print(f"=== {tic}: {len(allres)} starts, best chi2 {allres[0][0]:.1f}")
        for r in allres[:8]:
            x = r[6]
            print(f"  chi2 {r[0]:.2f} P0 {r[1]:6.0f} -> P {np.exp(x[0]):8.1f} e {x[1]:.3f} om {np.degrees(x[3])%360:6.1f} "
                  f"inc {np.degrees(x[4]):6.1f} node {np.degrees(x[5])%360:6.1f} a12 {x[6]:5.2f} S {x[7]:6.3f} plx {x[8]:5.2f}")
    return D, allres


if __name__ == "__main__":
    tics = [int(x) for x in sys.argv[1:]] or L.TICS
    for tic in tics:
        run_star(tic)
