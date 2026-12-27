"""Round 4 order test, run locally on our own Round-1d extended times.

Statistic: the weighted fixed-error BIC improvement over a straight line,
D = max(delta-BIC_quadratic, delta-BIC_sinusoid).  One shared period is
already removed by the Round-1 linear ephemeris in oc_seconds.  The sinusoid
is searched over periods from the observed time span down to 1/12 of that
span: f = P_span / P_s runs from 1 to 12 cycles per span on a grid with
spacing 0.025 (441 frequencies); the quadratic is always included.
All 5000 null draws shuffle the complete (value, error) primary-O-C pairs
among the fixed sector times.  p is the share of null draws with D >= D_obs.

Output columns: tic,n_sectors,ratio,p.  ratio = D_obs / Q95(null) (a
descriptive signal-to-null-95% ratio; p is the formal permutation estimate).

Checkpoints are written per star so the run is resumable.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import time

import numpy as np
import pandas as pd


TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache"
ORDER_CKPT = CACHE / "round1d_order_checkpoints"
FREQS = np.linspace(1.0, 12.0, 441)


def design_freqs(x):
    """Return (F,n,4) sinusoid design matrices [1,x,cos,sin]."""
    F = len(FREQS)
    n = len(x)
    X = np.empty((F, n, 4), dtype=float)
    for i, f in enumerate(FREQS):
        X[i, :, 0] = 1.0
        X[i, :, 1] = x
        X[i, :, 2] = np.cos(2.0 * np.pi * f * x)
        X[i, :, 3] = np.sin(2.0 * np.pi * f * x)
    return X


def _chi2_fixed(Xw, X, Y, W, sumsq):
    """Weighted chi-square for fixed design X (n,k) and batch rows.

    Xw = W[:,:,None]*X[None]; Y and W are (B,n); sumsq is (B,).
    """
    G = np.einsum("bn,nk->bk", Y * W, X, optimize=True)
    A = np.matmul(Xw.transpose(0, 2, 1), Xw)  # (B,k,k)
    beta = np.linalg.solve(A, G[:, :, None])[:, :, 0]
    explained = np.einsum("bk,bk->b", G, beta)
    return sumsq - explained


def compute_stats(t, y, sigma, shuffles, rng, chunk=5000):
    """Return observed D and (B,) null D array for one star."""
    t = np.asarray(t, float)
    y = np.asarray(y, float)
    sigma = np.asarray(sigma, float)
    n = len(y)
    T = float(np.ptp(t))
    x = (t - np.mean(t)) / T
    x2 = x * x
    Xlin = np.column_stack([np.ones(n), x])
    Xquad = np.column_stack([np.ones(n), x, x2])
    Xsin = design_freqs(x)
    ln = math.log(n)

    def model_chi(Yb, Sb):
        # Yb, Sb: (B,n); weights = 1/Sb^2
        W = 1.0 / (Sb * Sb)
        sumsq = np.sum(Yb * Yb * W, axis=1)
        Wlin = W[:, :, None] * Xlin[None]
        chi_lin = _chi2_fixed(Wlin, Xlin, Yb, W, sumsq)
        Wquad = W[:, :, None] * Xquad[None]
        chi_quad = _chi2_fixed(Wquad, Xquad, Yb, W, sumsq)
        best = np.full(len(Yb), np.inf)
        for i in range(len(FREQS)):
            Xi = Xsin[i]
            Wi = W[:, :, None] * Xi[None]
            chi = _chi2_fixed(Wi, Xi, Yb, W, sumsq)
            best = np.minimum(best, chi)
        dq = chi_lin - chi_quad - ln
        ds = chi_lin - best - 3.0 * ln
        return dq, ds

    # observed order
    dqo, dso = model_chi(y[None, :], sigma[None, :])
    D_obs = float(max(dqo[0], dso[0]))
    # permutations of paired values+errors
    null = np.empty(shuffles, dtype=float)
    done = 0
    while done < shuffles:
        b = min(chunk, shuffles - done)
        # argsort of uniform random matrix gives independent uniform perms
        P = np.argsort(rng.random((b, n)), axis=1)
        rows = np.arange(b)[:, None]
        Yp = y[P]
        Sp = sigma[P]
        dq, ds = model_chi(Yp, Sp)
        null[done:done + b] = np.maximum(dq, ds)
        done += b
    return D_obs, null, _pvalue(null, D_obs)


def _pvalue(null, D_obs):
    return float(np.count_nonzero(null >= D_obs) / len(null))


def summarise(D_obs, null, p):
    q50 = float(np.median(null))
    q95 = float(np.quantile(null, 0.95))
    # Prefer the 95th percentile denominator so ratio is positive and
    # interpretable as observed strength relative to a high null quantile.
    ratio = D_obs / q95 if q95 > 0 else float("nan")
    return dict(D_obs=float(D_obs), null_median=q50, null_q95=q95,
                null_max=float(np.max(null)), ratio=float(ratio), p=float(p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shuffles", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=20261224)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--out", default=str(TEAM / "order_extended.csv"))
    args = ap.parse_args()
    ORDER_CKPT.mkdir(parents=True, exist_ok=True)
    times = pd.read_csv(TEAM / "times_extended.csv", dtype={"tic": int})
    p = times[times["type"] == "p"].sort_values(["tic", "sector"])
    tics = sorted(times["tic"].unique())
    tics = tics[args.start:]
    if args.limit is not None:
        tics = tics[:args.limit]
    rows = []
    t0 = time.monotonic()
    processed = 0
    for i, tic in enumerate(tics):
        ck = ORDER_CKPT / f"{tic}.json"
        if ck.exists():
            with open(ck, "r", encoding="utf-8") as handle:
                row = json.load(handle)
            rows.append(row)
            continue
        d = p[p["tic"] == tic]
        n = len(d)
        if n < 6:
            row = dict(
                tic=int(tic), n_sectors=int(n), ratio=None, p=None,
                D_obs=None, null_median=None, null_q95=None, null_max=None,
                note="not enough primary sectors for order test",
            )
        else:
            t = d["time_btjd"].to_numpy(float)
            y = d["oc_seconds"].to_numpy(float)
            sig = d["err_seconds"].to_numpy(float)
            # Per-star deterministic seed makes checkpoints independent of
            # processing order/partitions.
            rng = np.random.default_rng(int(args.seed) + int(tic))
            D_obs, null, pval = compute_stats(t, y, sig, args.shuffles, rng)
            row = dict(tic=int(tic), n_sectors=int(n),
                       **summarise(D_obs, null, pval), note="")
            row["D_obs"] = float(row["D_obs"])
        with open(ck, "w", encoding="utf-8") as handle:
            json.dump(row, handle, allow_nan=False)
        rows.append(row)
        processed += 1
        print(f"[{i+1}/{len(tics)}] tic={tic} n={n} "
              f"D={row.get('D_obs')} p={row.get('p')} "
              f"ratio={row.get('ratio')} ({time.monotonic()-t0:.0f}s)",
              flush=True)
    out = pd.DataFrame(rows)
    out = out.sort_values("tic")
    # exact required columns first
    out[["tic", "n_sectors", "ratio", "p"]].to_csv(args.out, index=False,
                                                    float_format="%.10g")
    out.to_csv(CACHE / "round1d_order_details.csv", index=False,
               float_format="%.10g")
    print(f"WROTE {args.out} rows={len(out)}")


if __name__ == "__main__":
    main()
