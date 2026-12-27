"""Targeted eclipse-timing test in the ASAS-SN light curves."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.stats import f as fdist

from two_bodies_lib import TEAM, basis_clock, kepler_E

D = TEAM / "cache" / "dark_weight"
v = pd.read_csv(D / "gaia" / "vari_eclipsing_binary.csv").iloc[0]
nss = pd.read_csv(D / "gaia" / "nss_two_body_orbit.csv").iloc[0]
freq = float(v.frequency); pin = 1 / freq; ref = float(v.reference_time) - 1802.5
Pout = float(nss.period); eout = float(nss.eccentricity)
tp = 936.875 + float(nss.t_periastron)
ckms = 299792.458

# ASAS-SN is in BJD_TDB; convert to BTJD.
a = pd.read_csv(D / "asassn_C.csv", comment="#")
a = a[(a.quality == 0) & (a.detected == 1)].copy()
a["t"] = a.bjd - 2457000.0
rows = []
for band in ["g", "V"]:
    p = a[a.band == band].copy()
    t = p.t.to_numpy(float)
    y = 10 ** (-0.4 * (p.mag.to_numpy(float) - np.median(p.mag)))
    ph = (freq * (t - ref)) % 1.0
    b = basis_clock(t, Pout, eout, tp - 1800.0) if False else None
    # outer time-delay basis at ASASSN times
    E = kepler_E(2 * np.pi * (t - tp) / Pout, eout)
    b1 = np.cos(E) - eout
    b2 = np.sqrt(1 - eout * eout) * np.sin(E)
    for KK in [6, 8, 10, 12, 15, 20]:
        cols = [np.ones(len(y))]
        for k in range(1, KK + 1):
            cols += [np.cos(2 * np.pi * k * ph), np.sin(2 * np.pi * k * ph)]
        X0 = np.column_stack(cols)
        q0 = np.linalg.lstsq(X0, y, rcond=None)[0]
        r0 = y - X0 @ q0
        der = np.zeros(len(y))
        for k in range(1, KK + 1):
            der += 2 * np.pi * k * (-q0[2 * k - 1] * np.sin(2 * np.pi * k * ph)
                                    + q0[2 * k] * np.cos(2 * np.pi * k * ph))
        # delay tau = C*b1 + D*b2 seconds; phase in cycles changes by -tau/(pin*86400)
        sc = der * (-1.0 / (pin * 86400.0))
        for drift in [False, True]:
            cols2 = [X0, sc * b1, sc * b2]
            if drift:
                # A tiny error in the inner period is a linear phase drift.
                cols2.append((der * (t - np.mean(t)))[:, None])
            X1 = np.column_stack(cols2)
            q1 = np.linalg.lstsq(X1, y, rcond=None)[0]
            r1 = y - X1 @ q1
            rss0, rss1 = float(r0 @ r0), float(r1 @ r1)
            dof = len(y) - X1.shape[1]
            F = ((rss0 - rss1) / 2) / (rss1 / dof)
            pv = float(fdist.sf(max(F, 0), 2, dof))
            C,D = q1[-3 if drift else -2], q1[-2 if drift else -1]
            pref = 2 * np.pi * ckms / (Pout * 86400.0)
            K = float(pref*np.sqrt(C*C + D*D*(1-eout*eout)))
            rows.append(dict(band=band, drift=drift, K_harm=KK, n=len(y), rss0=rss0,
                             rss1=rss1, dchi2=rss0-rss1, F=F, p=pv, K_timing_kms=K))
            print(band, KK, "drift", drift, len(y), "rss0", round(rss0, 3),
                  "dRSS", round(rss0-rss1, 4), "F", round(F, 2), "p", pv,
                  "Ktim", round(K, 1), flush=True)
pd.DataFrame(rows).to_csv(TEAM / "dark_weight_asassn_timing.csv", index=False)
