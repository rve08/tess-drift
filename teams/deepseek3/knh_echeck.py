"""Check the claimed stretch e against our speed and brightness-clock fits at their lap."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import knh_claimed_check as CC
import knh_gaia_clock as GC

TEAM = pathlib.Path(__file__).resolve().parent
E_CLAIM = {"390299306": 0.9, "190498704": 0.47, "45813458": 0.33,
           "32304746": 0.28, "144637761": 0.72}
TICS = ["390299306"] + [t for t in CC.TGT.ID if t != "390299306"]


def speed_chi_e(tic, P, e):
    import pandas as pd
    d = pd.read_csv(CC.GAIA / f"{tic}_RVS_SINGLE.csv")
    valid = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
    rv = pd.to_numeric(d["radial_velocity"], errors="coerce")
    er = pd.to_numeric(d["radial_velocity_error"], errors="coerce")
    m = valid & np.isfinite(rv) & np.isfinite(er) & (er > 0)
    q = d[m]
    t = q["obs_time_rv"].to_numpy(float) - 1802.5
    v = rv[m].to_numpy(float); s = np.maximum(er[m].to_numpy(float), 0.1)
    o = np.argsort(t); t, v, s = t[o], v[o], s[o]
    K = int(CC.SP.loc[tic, "K_inner"]); Pin = CC.P_IN[tic]
    cols = [np.ones(len(t))]
    for k in range(1, K + 1):
        a = 2 * np.pi * k * t / Pin
        cols += [np.cos(a), np.sin(a)]
    B = np.column_stack(cols); w = 1 / s
    best = np.inf
    for ph in np.linspace(0, 2 * np.pi, 72, endpoint=False):
        M = 2 * np.pi * t / P + ph
        E = CC.kepler_E(M, e)
        den = 1 - e * np.cos(E)
        D = np.column_stack([B, np.cos(E) / den, np.sin(E) / den])
        co, *_ = np.linalg.lstsq(D * w[:, None], v * w, rcond=None)
        r = (v - D @ co) * w
        best = min(best, float(r @ r))
    return best


def gclk_chi_e(tic, P, e):
    d = pd.read_csv(CC.GAIA / f"gclk_{tic}_resid.csv")
    t = d.t.to_numpy(float); y = d.dt.to_numpy(float); s = d.err.to_numpy(float)
    B = GC.design_base(t); tmean = t.mean(); w = 1 / s
    best = np.inf
    for ph in np.linspace(0, 2 * np.pi, 72, endpoint=False):
        b1, b2 = GC.orbit_cols(t, P, e, ph, tmean)
        X = np.column_stack([B, b1, b2])
        co, *_ = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)
        r = (y - X @ co) * w
        best = min(best, float(r @ r))
    return best


if __name__ == "__main__":
    out = []
    for tic in TICS:
        if tic not in E_CLAIM:
            continue
        claim = CC.CLAIM[tic]; ec = E_CLAIM[tic]
        spfree, _, _, _ = CC.speed_fixedP(tic, claim)
        spfix = speed_chi_e(tic, claim, ec)
        gcfree, _, _, _ = CC.gclk_fixedP(tic, claim)
        gcfix = gclk_chi_e(tic, claim, ec)
        print(tic, "claimP", claim, "claim_e", ec,
              "speed dchi2(e claim - free)", round(spfix - spfree, 1),
              "gclk dchi2", round(gcfix - gcfree, 1), flush=True)
        out.append(dict(tic=tic, claimP=claim, claim_e=ec,
                        speed_chi_free=spfree, speed_chi_claim_e=spfix,
                        speed_dchi2=spfix - spfree, gclk_chi_free=gcfree,
                        gclk_chi_claim_e=gcfix, gclk_dchi2=gcfix - gcfree))
    pd.DataFrame(out).to_csv(TEAM / "knh_e_claim_check.csv", index=False)
