"""62-ds-a: clean pair-template residuals and third-star dip centres/depths."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import dm_sge_fold as F

TEAM, OUT = F.TEAM, F.OUT
P, T0 = 2.77532231, 1683.87546

# windows to EXCLUDE when building the pair template (all third-star dips)
EXCL = {
    54: [(2790.02, 2790.36), (2790.86, 2791.16)],
    81: [(3525.38, 3525.62), (3526.27, 3526.48)],
}


def resid_sector(sec, ap="f2", mask="02048", nb=600):
    t, y = F.load_own(sec, ap, mask)
    ph = ((t - T0) / P) % 1.0
    oot = ((ph > 0.2) & (ph < 0.3)) | ((ph > 0.7) & (ph < 0.8))
    y = y / np.median(y[oot])
    keep = np.ones(len(t), bool)
    for lo, hi in EXCL.get(sec, []):
        keep &= ~((t > lo) & (t < hi))
    ph = ((t - T0) / P) % 1.0
    bi = np.minimum((ph * nb).astype(int), nb - 1)
    prof = np.full(nb, np.nan)
    for i in range(nb):
        m = (bi == i) & keep
        if m.sum() >= 2:
            prof[i] = np.median(y[m])
    good = np.isfinite(prof)
    prof = np.interp(np.arange(nb), np.arange(nb)[good], prof[good])
    res = y - prof[bi]
    oot_r = ((ph > 0.2) & (ph < 0.3)) | ((ph > 0.7) & (ph < 0.8))
    sig = 1.4826 * np.median(np.abs(res[oot_r] - np.median(res[oot_r])))
    return t, y, res, sig


def fit_dip(t, res, lo, hi, sig=None, model="cosine"):
    m = (t > lo) & (t < hi)
    tt, yy = t[m], res[m]
    if sig is None:
        sig = 0.002

    def shape(par):
        t0, D, w, A, B = par
        u = (tt - t0) / w
        if model == "cosine":
            s = 0.5 * (1 + np.cos(np.pi * np.clip(u, -1, 1)))
            s = np.where(np.abs(u) < 1, s, 0.0)
            return A + B * (tt - t0) - D * s
        if model == "gauss":
            return A + B * (tt - t0) - D * np.exp(-0.5 * u * u)
        if model == "trap":
            # flat bottom half-width 1, linear ingress to 1+|u|<=1+ing
            uu = np.abs(u)
            ing = 0.3
            s = np.clip((1 + ing - uu) / ing, 0, 1)
            return A + B * (tt - t0) - D * s

    p0 = [0.5 * (lo + hi), -yy.min() if yy.min() < 0 else 0.01,
          (hi - lo) / 4 if model != "trap" else (hi - lo) / 4, 0.0, 0.0]
    if model == "trap":
        p0[2] = (hi - lo) / 5
    bounds = ([lo, 0.0, 0.005, -0.1, -0.1], [hi, 1.0, (hi - lo), 0.1, 0.1])
    r = least_squares(lambda p: (shape(p) - yy) / sig, p0, bounds=bounds, x_scale="jac")
    cov = np.linalg.pinv(r.jac.T @ r.jac)
    sc = max(1.0, np.sum(r.fun**2) / max(1, len(yy) - 5))
    err = np.sqrt(np.abs(np.diag(cov)) * sc)
    return dict(t0=r.x[0], t0_err=err[0], D=r.x[1], D_err=err[1], w=r.x[2], w_err=err[2],
                A=r.x[3], B=r.x[4], rms=np.sqrt(np.mean((shape(r.x) - yy)**2)), n=len(yy),
                model=model)


if __name__ == "__main__":
    out = {}
    for sec in [54, 81]:
        for ap in ["f2", "f1"]:
            for mask in ["02048", "0"]:
                t, y, res, sig = resid_sector(sec, ap, mask)
                print(f"\n=== s{sec} {ap} {mask} sig={sig:.4f}")
                np.savez(OUT / f"cleanresid_s{sec:04d}_{ap}_{mask}.npz", t=t, y=y, res=res, sig=sig)
                wins = [(2790.03, 2790.35), (2790.87, 2791.14)] if sec == 54 else [(3525.38, 3525.62), (3526.27, 3526.48)]
                for j, (lo, hi) in enumerate(wins):
                    if np.sum((t > lo) & (t < hi)) < 5:
                        print(f" dip{j+1}: NO DATA in this aperture/quality mask (mask0 deletes the bit-2048 s54 dip)")
                        continue
                    for model in ["cosine", "gauss"]:
                        r = fit_dip(t, res, lo, hi, sig=sig, model=model)
                        print(f" dip{j+1} {model}: t0={r['t0']:.5f}+-{r['t0_err']:.5f} "
                              f"depth={r['D']:.4f} w={r['w']:.4f} rms={r['rms']:.5f} n={r['n']}")
                        r.update(sec=sec, ap=ap, mask=mask, dip=j + 1)
                        out.setdefault("rows", []).append(r)
    pd.DataFrame(out["rows"]).to_csv(TEAM / "dm_sge_dip_fits.csv", index=False)
