"""Test the one-orbit timing signal in Gaia epoch photometry alone.

For a fixed outer orbit shape (from the joint one-orbit solution), a small
arrival-time change shifts the inner-binary phase by
Delta phi = -(tau_seconds / 86400) / P_in.  The linearised photometric
response is proportional to the derivative of the fitted inner-period
Fourier template.  This gives a two-parameter (C,D) test with the same
light-time basis as the clock.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from two_bodies_lib import TEAM, TREF, basis_clock, kepler_E

CKMS = 299792.458
TICS = ["130734172", "380393525", "351246771"]
SIDS = {"351246771": 6442511009119203200, "130734172": 6157974270482214016,
        "380393525": 5804891636211140224}
best_tied = json.loads((TEAM / "two_bodies_tied_best.json").read_text())
eb = pd.read_csv(TEAM / "cache" / "new_hidden" / "gaia" / "vari_eclipsing_binary.csv")

rows = []
for tic in TICS:
    p = pd.read_csv(TEAM / "cache" / "new_hidden" / "gaia" / f"{tic}_PHOTOMETRY.csv")
    v = eb[eb.source_id == SIDS[tic]].iloc[0]
    t_raw = p.g_obs_time.to_numpy(float)
    t = t_raw - 1802.5
    f = p.g_flux.to_numpy(float)
    med = np.median(f)
    y = f / med - 1.0
    ph = (v.frequency * (t_raw - v.reference_time)) % 1.0
    pin = 1.0 / v.frequency
    x = np.array(best_tied[tic]["M1_quad"]["x"])
    P, e, phi = np.exp(x[0]), x[1], x[2]
    b = basis_clock(t, P, e, phi)
    for KK in [6, 8, 10, 12]:
        cols = [np.ones(len(y))]
        for k in range(1, KK + 1):
            cols += [np.cos(2 * np.pi * k * ph), np.sin(2 * np.pi * k * ph)]
        X0 = np.column_stack(cols)
        q0, *_ = np.linalg.lstsq(X0, y, rcond=None)
        r0 = y - X0 @ q0
        # derivative with respect to inner phase (cycles), from the null template
        der = np.zeros(len(y))
        for k in range(1, KK + 1):
            der += 2 * np.pi * k * (-q0[2 * k - 1] * np.sin(2 * np.pi * k * ph)
                                    + q0[2 * k] * np.cos(2 * np.pi * k * ph))
        # flux per one-second light-time coefficient (tau=C*b1+D*b2 seconds)
        scale = der * (-1.0 / (pin * 86400.0))
        X1 = np.column_stack([X0, scale * b[:, 0], scale * b[:, 1]])
        q1, *_ = np.linalg.lstsq(X1, y, rcond=None)
        r1 = y - X1 @ q1
        rss0, rss1 = float(r0 @ r0), float(r1 @ r1)
        dof1 = len(y) - X1.shape[1]
        F = ((rss0 - rss1) / 2) / (rss1 / dof1)
        from scipy.stats import f as fdist
        pval = float(fdist.sf(max(F, 0), 2, dof1))
        C, D = q1[-2], q1[-1]
        pref = 2 * np.pi * CKMS / (P * 86400.0)
        K = float(pref * np.sqrt(C * C + D * D * (1 - e * e)))
        rows.append(dict(tic=tic, K_inner_harm=KK, n=len(y), P_out=P, e=e,
                         chi2_rel_null=rss0, chi2_rel_timing=rss1,
                         dchi2_rel=rss0 - rss1, F=F, p=pval, K_timing_kms=K))
        print(tic, "K", KK, "n", len(y), "dRSS", round(rss0 - rss1, 6),
              "F", round(F, 3), "p", round(pval, 4), "Ktim", round(K, 2), flush=True)
pd.DataFrame(rows).to_csv(TEAM / "two_bodies_gaia_brightness.csv", index=False)
