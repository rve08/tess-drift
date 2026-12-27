"""58-ds2-b: Gaia-year line-up dates, errors and expected visits for the 1,554 unsearched stars.

Line-up: u = nu + omega = 90 or 270 deg.  Tp_BTJD = t_periastron + 936.875 (days since 2017.5).
Errors: 600 Monte-Carlo draws from the marginal errors, with the 12-parameter covariance
for Orbital / OrbitalPoorlyConstrained rows (row-major upper triangle).  Other solution
types: independent marginal errors (their correlation ordering is undocumented).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

TEAM = __import__("pathlib").Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses_gaia"

# Gaia DR4 time span: 2014-07-25 to 2020-05-28, BTJD (JD - 2457000)
T0G, T1G = -136.5, 1997.5
TSPAN = T1G - T0G
NG = 60.0  # assumed Gaia epoch-photometry visits per star (the job text says 30-70)
NDRAW = 600
rng = np.random.default_rng(20261226)


def conj_times(P, e, om_rad, Tp, u_rad, n):
    """n-th (or nearest) conjunction time (BTJD)."""
    nu = u_rad - om_rad
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    M = E - e * np.sin(E)
    return Tp + P * M / (2 * np.pi)


def sample_params(row):
    """return arrays P,e,om(rad),Tp(BTJD) of length NDRAW."""
    P = float(row.period)
    Tp = float(row.t_periastron) + 936.875
    e = float(row.eccentricity) if pd.notna(row.eccentricity) else 0.0
    om = float(row.arg_periastron) if pd.notna(row.arg_periastron) else 0.0
    Pe = float(row.period_error) if pd.notna(row.period_error) else 0.0
    Tpe = float(row.t_periastron_error) if pd.notna(row.t_periastron_error) else 0.0
    ee = float(row.eccentricity_error) if pd.notna(row.eccentricity_error) else 0.0
    ome = float(row.arg_periastron_error) if pd.notna(row.arg_periastron_error) else 0.0
    sig = np.array([Pe, Tpe, ee, ome])
    C = np.eye(4)
    co = row.correlations
    if (isinstance(co, str) and co.strip() not in ("nan", "") and
            len(co.strip("()").split(",")) == 66 and row.solution_type in ("Orbital", "OrbitalPoorlyConstrained")):
        v = np.array([float(x) for x in co.strip("()").split(",")])
        M = np.eye(12)
        k = 0
        for j in range(1, 12):
            for i in range(j):
                M[i, j] = M[j, i] = v[k]
                k += 1
        ix = [5, 6, 7, 9]
        C = M[np.ix_(ix, ix)]
    S = C * np.outer(sig, sig)
    L = np.linalg.cholesky(S + np.eye(4) * 1e-18)
    z = rng.standard_normal((NDRAW, 4)) @ L.T
    Pd = P + z[:, 0]
    Tpd = Tp + z[:, 1]
    ed = np.clip(e + z[:, 2], 0.0, 0.98)
    omd = om + z[:, 3]
    return P, e, np.radians(om), Tp, Pd, ed, np.radians(omd), Tpd


def main():
    lst = pd.read_csv(OUT / "unsearched_1554.csv")
    orb = pd.read_csv(OUT / "nss_orbit_all.csv")
    out = []
    for k, r in lst.iterrows():
        sid = int(r.gaia_dr4)
        g = orb[orb.source_id == sid]
        if len(g) == 0:
            continue
        # pick the row matching claude2's orbit_type and the claimed lap
        gg = g[g.solution_type == r.orbit_type]
        if len(gg) == 0:
            gg = g
        row = gg.iloc[np.argmin(np.abs(gg.period.values - r.outer_lap_d))]
        P, e, om, Tp, Pd, ed, omd, Tpd = sample_params(row)
        if not (np.isfinite(P) and P > 0):
            continue
        evs = []
        for u in (np.pi / 2, 3 * np.pi / 2):
            t0 = conj_times(P, e, om, Tp, u, 0)
            nlo = int(np.floor((T0G - t0) / P)) - 1
            nhi = int(np.ceil((T1G - t0) / P)) + 1
            ns = np.arange(nlo, nhi + 1)
            for n in ns:
                tc = t0 + n * P
                if not (T0G <= tc <= T1G):
                    continue
                # MC scatter of this particular event
                td = conj_times(Pd, ed, omd, Tpd, u, 0)
                kk = np.round((tc - td) / Pd)
                tt = td + kk * Pd
                sig = float(np.std(tt))
                sig = max(sig, 0.005)
                evs.append((tc, sig, 0 if u < np.pi else 1))
        evs.sort()
        # merge the windows [tc-(2sig+0.5), tc+(2sig+0.5)] clipped to the Gaia span
        wins = []
        for tc, sig, kind in evs:
            a = max(T0G, tc - (2 * sig + 0.5))
            b = min(T1G, tc + (2 * sig + 0.5))
            if b > a:
                wins.append((a, b))
        wins.sort()
        merged = []
        for a, b in wins:
            if merged and a <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], b))
            else:
                merged.append((a, b))
        lensum = sum(b - a for a, b in merged)
        n_conj = len(evs)
        medsig = np.median([x[1] for x in evs]) if evs else np.nan
        E = NG * lensum / TSPAN
        out.append(dict(gaia_dr4=sid, tic=r.tic, orbit_type=row.solution_type, P=P,
                        e=float(e), omega_deg=float(np.degrees(om)), Tp_btjd=float(Tp),
                        med_err_d=medsig, n_conj=n_conj, win_frac=lensum / TSPAN,
                        E_visits=E, n_win_merged=len(merged), tilt=float(r.tilt_deg),
                        tilt_err=float(r.tilt_err), G=float(r.G), pair_lap_d=float(r.pair_lap_d)))
    d = pd.DataFrame(out)
    d = d.sort_values("E_visits", ascending=False).reset_index(drop=True)
    d["rank"] = np.arange(1, len(d) + 1)
    d.to_csv(OUT / "gaia_dates_1554.csv", index=False)
    d.head(400).to_csv(OUT / "top400.csv", index=False)
    print(d.shape)
    print(d.head(20)[["gaia_dr4", "tic", "orbit_type", "P", "med_err_d", "n_conj", "win_frac",
                       "E_visits", "G", "pair_lap_d"]].round(3).to_string())
    print("E_visits quantiles", d.E_visits.quantile([0, .1, .25, .5, .75, .9, .99, 1]).round(1).to_dict())
    print("win_frac quantiles", d.win_frac.quantile([0, .1, .25, .5, .75, .9, .99, 1]).round(3).to_dict())


if __name__ == "__main__":
    main()
