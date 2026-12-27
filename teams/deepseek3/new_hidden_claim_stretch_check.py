"""Speed and clock stretch checks at claude2's claimed lap for the 29-dc stars."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import minimize, minimize_scalar

import new_hidden_clock_orbit as O

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "new_hidden"
GAIA = CACHE / "gaia"
CLAIM_P = {"373241833": 2190.0, "351246771": 1776.0, "22042280": 2563.0,
           "152177726": 3085.0, "79180548": 4029.0, "380393525": 2787.0,
           "130734172": 975.0, "92628769": 3832.0}
CLAIM_E = {"373241833": 0.53, "351246771": 0.42, "22042280": 0.34,
           "152177726": 0.14, "79180548": 0.39, "380393525": 0.75,
           "130734172": 0.39, "92628769": 0.48}
TICS = list(CLAIM_P)
TGT = pd.read_csv(CACHE / "targets.csv", dtype={"ID": str})
P_IN = dict(zip(TGT.ID, TGT.P_in.astype(float)))
SP = pd.read_csv(TEAM / "new_hidden_speeds.csv", dtype={"tic": str}).set_index("tic")


def kepler_E(M, e):
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M) / (1.0 - e * np.cos(M) + 1e-300)
    for _ in range(25):
        dE = (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
        E = E - dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    return E


def speed_load(tic):
    d = pd.read_csv(GAIA / f"{tic}_RVS_SINGLE.csv")
    valid = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
    rv = pd.to_numeric(d["radial_velocity"], errors="coerce")
    er = pd.to_numeric(d["radial_velocity_error"], errors="coerce")
    m = valid & np.isfinite(rv) & np.isfinite(er) & (er > 0)
    q = d[m]
    t = q["obs_time_rv"].to_numpy(float) - 1802.5
    v = rv[m].to_numpy(float)
    s = np.maximum(er[m].to_numpy(float), 0.1)
    o = np.argsort(t)
    return t[o], v[o], s[o]


def speed_chi(tic, P, e):
    t, v, s = speed_load(tic)
    K = int(SP.loc[tic, "K_inner"]); Pin = P_IN[tic]
    cols = [np.ones(len(t))]
    for k in range(1, K + 1):
        a = 2 * np.pi * k * t / Pin
        cols += [np.cos(a), np.sin(a)]
    B = np.column_stack(cols); w = 1 / s

    def c_of_phi(ph):
        M = 2 * np.pi * t / P + ph
        E = kepler_E(M, e)
        den = 1 - e * np.cos(E)
        D = np.column_stack([B, np.cos(E) / den, np.sin(E) / den])
        co, *_ = np.linalg.lstsq(D * w[:, None], v * w, rcond=None)
        r = (v - D @ co) * w
        return float(r @ r), co

    # optimize phi only
    phis = np.linspace(0, 2 * np.pi, 144, endpoint=False)
    vals = [c_of_phi(x)[0] for x in phis]
    j = int(np.argmin(vals))
    r = minimize_scalar(lambda x: c_of_phi(x)[0], bounds=(phis[j] - 0.1, phis[j] + 0.1), method="bounded")
    return float(r.fun), float(r.x)


def clock_chi(tic, P, e):
    d = pd.read_csv(TEAM / "new_hidden_clock_oc_unwrapped.csv", dtype={"tic": str})
    g = d[d.tic == tic].sort_values("t_centre")
    t = g.t_centre.values.astype(float); y = g.delay_s.values.astype(float)
    sig = g.delay_err_s.values.astype(float); ist = (g.instrument.values == "TESS").astype(float)

    def c(ph):
        return O.orbit_chi2_fixed(t, y, sig, ist, P, e, ph)[0]

    phis = np.linspace(0, 2 * np.pi, 144, endpoint=False)
    vals = [c(x) for x in phis]
    j = int(np.argmin(vals))
    r = minimize_scalar(c, bounds=(phis[j] - 0.1, phis[j] + 0.1), method="bounded")
    return float(r.fun), float(r.x)


if __name__ == "__main__":
    rows = []
    for tic in TICS:
        P = CLAIM_P[tic]; ec = CLAIM_E[tic]
        # speed free e at claim P: optimize e on grid
        best = (1e99, 0, 0)
        for e in np.linspace(0, 0.85, 18):
            c, ph = speed_chi(tic, P, e)
            if c < best[0]:
                best = (c, e, ph)
        cfix, phfix = speed_chi(tic, P, ec)
        # clock free e at claim P: use value from claim check (recompute by grid)
        cbest = (1e99, 0, 0)
        for e in np.linspace(0, 0.85, 18):
            cc, ph = clock_chi(tic, P, e)
            if cc < cbest[0]:
                cbest = (cc, e, ph)
        ccfix, phcfix = clock_chi(tic, P, ec)
        print(tic, "P", P, "e_claim", ec,
              "speed free e", round(best[1], 3), "dchi2(claim e)", round(cfix - best[0], 1),
              "| clock free e", round(cbest[1], 3), "dchi2(claim e)", round(ccfix - cbest[0], 1), flush=True)
        rows.append(dict(tic=tic, claim_P=P, claim_e=ec,
                         speed_e_free=best[1], speed_chi_free=best[0],
                         speed_chi_claim_e=cfix, speed_dchi2_claim_e=cfix - best[0],
                         clock_e_free=cbest[1], clock_chi_free=cbest[0],
                         clock_chi_claim_e=ccfix, clock_dchi2_claim_e=ccfix - cbest[0]))
        pd.DataFrame(rows).to_csv(TEAM / "new_hidden_claim_stretch_check.csv", index=False)
