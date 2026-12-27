"""58-ds2-b fakes: Gaia-era line-up dates for the 175 FAR stars (longest-period row = outer orbit)."""
from __future__ import annotations

import numpy as np
import pandas as pd

import tdates as td

OUT = td.OUT


def main():
    far = pd.read_csv(OUT / "far_ids.csv")
    orb = pd.read_csv(OUT / "nss_far_all.csv")
    out = []
    rng = np.random.default_rng(20261227)
    for sid in far.gaia_dr4.astype("int64"):
        g = orb[orb.source_id == sid]
        if len(g) == 0:
            continue
        # outer = longest period; pair = shortest period
        row = g.sort_values("period").iloc[-1]
        pair = g.sort_values("period").iloc[0]
        if not np.isfinite(row.period) or row.period < 15:
            continue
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
            C = M[np.ix_([5, 6, 7, 9], [5, 6, 7, 9])]
        S = C * np.outer(sig, sig)
        L = np.linalg.cholesky(S + np.eye(4) * 1e-18)
        z = rng.standard_normal((td.NDRAW, 4)) @ L.T
        Pd, ed, omd, Tpd = P + z[:, 0], np.clip(e + z[:, 2], 0, 0.98), np.radians(om + z[:, 3]), Tp + z[:, 1]
        evs = []
        for u in (np.pi / 2, 3 * np.pi / 2):
            t0 = td.conj_times(P, e, np.radians(om), Tp, u, 0)
            nlo = int(np.floor((td.T0G - t0) / P)) - 1
            nhi = int(np.ceil((td.T1G - t0) / P)) + 1
            for n in range(nlo, nhi + 1):
                tc = t0 + n * P
                if not (td.T0G <= tc <= td.T1G):
                    continue
                tbase_d = td.conj_times(Pd, ed, omd, Tpd, u, 0)
                kk = np.round((tc - tbase_d) / Pd)
                tt = tbase_d + kk * Pd
                s = max(float(np.std(tt)), 0.005)
                evs.append((tc, s))
        evs.sort()
        wins = []
        for tc, s in evs:
            a = max(td.T0G, tc - (2 * s + 0.5)); b = min(td.T1G, tc + (2 * s + 0.5))
            if b > a:
                wins.append((a, b))
        wins.sort(); merged = []
        for a, b in wins:
            if merged and a <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], b))
            else:
                merged.append((a, b))
        lensum = sum(b - a for a, b in merged)
        out.append(dict(gaia_dr4=int(sid), P=P, e=e, omega_deg=om, Tp_btjd=Tp,
                        pair_lap_d=float(pair.period), med_err_d=float(np.median([x[1] for x in evs])),
                        n_conj=len(evs), win_frac=lensum / td.TSPAN, tilt=float(row.inclination) if pd.notna(row.inclination) else np.nan,
                        incl_err=float(row.inclination_error) if pd.notna(row.inclination_error) else np.nan,
                        G=float("nan")))
    d = pd.DataFrame(out)
    d.to_csv(OUT / "far_dates.csv", index=False)
    print(d.shape)
    print(d.head().to_string())


if __name__ == "__main__":
    main()
