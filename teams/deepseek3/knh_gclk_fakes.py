"""Permutation null for the Gaia-brightness-clock detections (next-hidden).

Each fake is the real linear-baseline fit plus its standardised residuals
permuted among epochs, then the SAME full grid search (P 300-20000 d,
e 0-0.85, all phases, amplitudes and signs free) is run.  Real and fakes
therefore have identical freedom (GPT fresh_eyes_2 part 2).
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import new_hidden_clock_orbit as O

TEAM = pathlib.Path(__file__).resolve().parent
GAIA = TEAM / "cache" / "kill_next_hidden" / "gaia"
TGT = pd.read_csv(TEAM / "cache" / "kill_next_hidden" / "targets.csv", dtype={"ID": str})
TICS = ["390299306"] + [t for t in TGT.ID if t != "390299306"]
PGRID = np.geomspace(300.0, 20000.0, 110)
EGRID = np.linspace(0.0, 0.85, 18)
PHIGRID = np.linspace(0.0, 2 * np.pi, 24, endpoint=False)
F = 500


def main():
    rows = []
    for tic in TICS:
        d = pd.read_csv(GAIA / f"gclk_{tic}_resid.csv")
        t = d.t.to_numpy(float); y = d.dt.to_numpy(float); sig = d.err.to_numpy(float)
        B = np.column_stack([np.ones(len(t)), (t - t.mean()) / 1000.0])
        w = 1.0 / sig
        Q, _ = np.linalg.qr(B * w[:, None])
        yw = y * w
        yperp = yw - Q @ (Q.T @ yw)
        n = len(t)
        chi2_line = float(np.sum(yw ** 2) - np.sum((yw @ Q) ** 2))
        grid, prep = O.orbit_grid_real(t, y, sig, None, PGRID, EGRID, PHIGRID)
        real_best = float(grid.min())
        real_dchi = chi2_line - real_best
        # residuals about the linear baseline in sigma units
        co = np.linalg.lstsq(B * w[:, None], y * w, rcond=None)[0]
        ry = (y - B @ co) / sig
        rng = np.random.default_rng(20261225 + int(tic))
        R = np.array([rng.permutation(ry) for _ in range(F)])  # (F,n)
        Yf = (B @ co)[None, :] + R * sig[None, :]
        Yw = Yf * w[None, :]
        Yperp = Yw - (Yw @ Q) @ Q.T
        sserF = np.sum(Yperp ** 2, axis=1)
        chi2_parF = np.sum(Yw ** 2, axis=1) - np.sum((Yw @ Q) ** 2, axis=1)
        bestF, idx = O.orbit_grid_fakes(t, Yperp, sig, None, PGRID, EGRID, PHIGRID, sserF, Q)
        dchiF = chi2_parF - bestF
        p = float(np.mean(dchiF >= real_dchi))
        nge = int(np.sum(dchiF >= real_dchi))
        med = float(np.median(dchiF)); p95 = float(np.percentile(dchiF, 95)); mx = float(dchiF.max())
        print(tic, "real grid dchi2", round(real_dchi, 2), "fake med/p95/max", round(med, 1),
              round(p95, 1), round(mx, 1), "n_ge", nge, "p", p, flush=True)
        rows.append(dict(tic=tic, n=n, nfake=F, real_dchi2_grid=real_dchi,
                         fake_median=med, fake_p95=p95, fake_max=mx, n_ge=nge, p=p))
        pd.DataFrame(rows).to_csv(TEAM / "knh_gclk_fakes_summary.csv", index=False)


if __name__ == "__main__":
    main()
