"""58-ds2-a: line-up (conjunction) dates from the Gaia DR4 outer orbit.

u = nu + omega = 0 or pi  (projected separation minimum).
BTJD = Gaia time - 1802.5.
Monte Carlo from the published 1-sigma errors (independent).
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses"
rng = np.random.default_rng(20261226)

d = pd.read_csv(OUT / "nss_orbit.csv")
# outer orbit row per star
pick = {
    "421256472": (5772491919057111424, "Orbital"),
    "270848701": (5329503318496519680, "SB1"),
    "353151196": (4515264384911734016, "Orbital"),
}


def nu_from_E(E, e):
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))


def E_from_nu(nu, e):
    return 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))


def conj_times(P, e, omega, Tp, u, t0, t1):
    """all times in [t0,t1] with nu+omega = u (mod 2pi)."""
    nu = u - omega
    E = E_from_nu(nu, e)
    M = E - e * np.sin(E)
    t = Tp + P * M / (2 * np.pi)
    k0 = np.floor((t0 - t) / P)
    k1 = np.ceil((t1 - t) / P)
    ks = np.arange(k0, k1 + 1)
    tt = t + ks * P
    return tt[(tt >= t0) & (tt <= t1)]


# BTJD range: 2018-01-01 to 2028-01-01.  BTJD = MJD - 56999.5 roughly; use astropy.
from astropy.time import Time  # noqa: E402

t0 = Time("2018-01-01T00:00:00", scale="tdb").jd - 2457000
t1 = Time("2028-01-01T00:00:00", scale="tdb").jd - 2457000
print("BTJD range", t0, t1)

rows = []
for tic, (sid, stype) in pick.items():
    r = d[(d.source_id == sid) & (d.solution_type == stype)].iloc[0]
    P, Pe = r.period, r.period_error
    e, ee = r.eccentricity, r.eccentricity_error
    om, ome = r.arg_periastron, r.arg_periastron_error
    Tp, Tpe = r.t_periastron, r.t_periastron_error
    inc = r.inclination if pd.notna(r.inclination) else np.nan
    print(f"\n{tic} {sid} {stype}: P={P:.5f}+-{Pe:.5f} e={e:.4f}+-{ee:.4f} "
          f"om={om:.2f}+-{ome:.2f} Tp={Tp:.3f}+-{Tpe:.3f} i={inc}")
    # nominal conjunction times
    for u, kind in [(0.0, "u0"), (np.pi, "upi")]:
        tt = conj_times(P, e, np.deg2rad(om), Tp, u, t0 + 1802.5, t1 + 1802.5)
        for t in tt:
            # MC errors: keep the event nearest the nominal time
            draws = []
            for _ in range(2000):
                Pd = rng.normal(P, Pe)
                ed = np.clip(rng.normal(e, ee), 0, 0.95)
                omd = np.deg2rad(rng.normal(om, ome))
                Tpd = rng.normal(Tp, Tpe)
                # find the conjunction nearest to t
                nu = u - omd
                E = E_from_nu(nu, ed)
                M = E - ed * np.sin(E)
                tb = Tpd + Pd * M / (2 * np.pi)
                k = np.round((t - tb) / Pd)
                draws.append(tb + k * Pd)
            draws = np.array(draws)
            lo, hi = np.percentile(draws, [16, 84])
            # z sign after conjunction: dz/dt = r sin i cos(u) * du/dt; du/dt>0
            # at u=0: after -> z>0 (behind); at u=pi: after -> z<0 (in front)
            side = "front->behind (u=0)" if u == 0 else "behind->front (u=pi)"
            rows.append(dict(tic=tic, gaia=sid, stype=stype, P=P, e=e, omega=om,
                             Tp_gaia=Tp, inc=inc, kind=kind, side=side,
                             t_gaia=t, t_btjd=t - 1802.5,
                             err_lo=(t - lo), err_hi=(hi - t),
                             err_sym=0.5 * (hi - lo)))
            print(f"  {kind} t_gaia={t:10.3f} BTJD={t-1802.5:10.3f} "
                  f"-{t-lo:6.2f}/+{hi-t:6.2f} d  {side}")

out = pd.DataFrame(rows)
out.to_csv(OUT / "lineup_dates.csv", index=False)
print("\nsaved", len(out), "events")
print(out.groupby(["tic", "kind"]).size())
