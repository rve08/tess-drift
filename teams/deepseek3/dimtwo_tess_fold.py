"""Quick TESS fold checks for the two 48-ds3-b targets."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

TEAM = Path(__file__).resolve().parent
D = TEAM / "cache" / "two_dim"
TICS = ["23871462", "146379120"]


def load(tic):
    rows = []
    for p in sorted((D / f"tess_{tic}").glob("*.npz")):
        z = np.load(p)
        rows.append(pd.DataFrame(dict(t=z["t"], f=z["f"], sector=int(p.stem),
                                      provenance=str(z["provenance"]),
                                      exptime=float(z["exptime"]))))
    return pd.concat(rows, ignore_index=True)


def one(tic):
    g = pd.read_csv(D / "gaia" / f"{tic}_vari_eclipsing_binary.csv").iloc[0]
    freq = float(g.frequency)
    tref = float(g.reference_time)
    d = load(tic)
    # normalise each sector by its median, and remove a per-sector offset
    d["fn"] = np.nan
    for s, z in d.groupby("sector"):
        med = np.nanmedian(z.f)
        d.loc[z.index, "fn"] = z.f / med
    d = d[np.isfinite(d.fn)].copy()
    d["phase"] = (d.t - tref) * freq % 1.0
    # Fourier fit on all data: per-sector offset + harmonics 1..6 and eclipses
    # captured by many harmonics; use 12 harmonics of the orbital frequency.
    ph2 = 2 * np.pi * d.phase.to_numpy()
    cols = [(d.sector.to_numpy() == s).astype(float) for s in sorted(d.sector.unique())]
    KK = 12
    for k in range(1, KK + 1):
        cols += [np.cos(k * ph2), np.sin(k * ph2)]
    X = np.column_stack(cols)
    q = np.linalg.lstsq(X, d.fn.to_numpy(), rcond=None)[0]
    r = d.fn.to_numpy() - X @ q
    # amplitudes of harmonics
    a0 = d.sector.nunique()
    amps = {}
    for k in range(1, 8):
        amps[k] = float(np.hypot(q[a0 + 2 * (k - 1)], q[a0 + 2 * (k - 1) + 1]))
    # binned folded curve
    bins = np.linspace(0, 1, 101)
    idx = np.digitize(d.phase, bins) - 1
    bm = pd.DataFrame(dict(bin=idx, fn=d.fn, r=r)).groupby("bin").agg(
        n=("fn", "size"), fn=("fn", "median"), r=("r", "median"))
    bm.to_csv(TEAM / f"two_dim_tess_fold_{tic}.csv")
    # eclipse depths: compare median of extreme phases to out-of-eclipse
    ib = bm.fn.idxmin()
    i2 = (bm.fn + (bm.fn.max() - bm.fn.min())).idxmin()
    # use known phases: primary from EB at 0.2647/0.2838
    p1 = float(g.derived_primary_ecl_phase)
    p2 = float(g.derived_secondary_ecl_phase)
    def depth(pc, w=.01):
        ph = np.minimum(abs(d.phase - pc), 1 - abs(d.phase - pc))
        inside = (ph < w)
        out = (ph > .12) & (ph < .38)
        return float(np.median(d.fn[out]) - np.median(d.fn[inside]))
    out = dict(tic=tic, n=len(d), sectors=[int(x) for x in sorted(d.sector.unique())],
               freq=freq, P=1 / freq, tref=tref,
               primary_phase=p1, secondary_phase=p2,
               tess_depth_primary=depth(p1), tess_depth_secondary=depth(p2),
               gaia_derived_depth_primary=float(g.derived_primary_ecl_depth),
               gaia_derived_depth_secondary=float(g.derived_secondary_ecl_depth),
               gaia_ellipsoidal_amp=float(g.geom_model_cosine_half_period_amplitude),
               fourier_amps=amps,
               rms_after_fourier=float(np.std(r)),
               fold_min_bin=int(ib), fold_min=float(bm.fn.min()),
               fold_max=float(bm.fn.max()))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    allout = {}
    for tic in TICS:
        allout[tic] = one(tic)
    (TEAM / "two_dim_tess_fold_summary.json").write_text(json.dumps(allout, indent=1))
