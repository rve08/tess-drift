"""Round 2: permutation false-alarm rate for the frozen detection rule.

For every star with at least seven primary sector measurements in times.csv
the primary O-C values are randomly permuted among the fixed observed sector
times for B shuffles.  Measurement errors stay attached to their sector time
positions (the instruction is to shuffle the O-C values).  The complete frozen
primary detection rule is recomputed on every shuffle:
  1 n_p >= 7;
  2 max(delta-BIC quadratic, sinusoid) > 20;
  3 peak-to-peak O-C >= 5 median floored error;
  4 after dropping any single sector, delta-BIC still > 10.
The same weighted fixed-error BIC definition as Round 1 is used.

The hatted-residual algebra is vectorised over sectors/frequencies/shuffles so
that 1000 shuffles of all 87 eligible stars are practical.
"""

from __future__ import annotations

import argparse
import math
import pathlib
import time

import numpy as np
import pandas as pd


TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]
CACHE = TEAM / "cache"
FREQS = np.linspace(0.2, 2.0, 401)


class BICProjector:
    """Weighted least-squares projections for linear/quadratic/sinusoid BIC."""

    def __init__(self, t, sigma):
        self.t = np.asarray(t, float)
        self.sigma = np.asarray(sigma, float)
        self.n = len(t)
        self.T = float(np.ptp(t))
        self.x = (self.t - np.mean(t)) / self.T
        sw = 1.0 / self.sigma
        self.sw = sw
        self.ln = math.log(self.n)
        x = self.x
        ones = np.ones(self.n)

        def prep(X):
            Xw = X * sw[:, None]
            R = np.linalg.inv(Xw.T @ Xw)
            return Xw, R

        self.Xlin, self.Rlin = prep(np.column_stack([ones, x]))
        self.Xquad, self.Rquad = prep(np.column_stack([ones, x, x * x]))
        F = len(FREQS)
        Xws = np.empty((F, self.n, 4), dtype=float)
        for i, f in enumerate(FREQS):
            X = np.column_stack(
                [ones, x, np.cos(2 * np.pi * f * x),
                 np.sin(2 * np.pi * f * x)]
            )
            Xws[i] = X * sw[:, None]
        self.Xsin = Xws
        self.Rsin = np.linalg.inv(
            np.einsum("fni,fnj->fij", Xws, Xws)
        )
        # Frequency blocks must line up with the row dimension when this is
        # used as a matrix (n x F*4): transpose F,n,4 -> n,F,4 first.
        self.Xsin_flat = Xws.transpose(1, 0, 2).reshape(self.n, F * 4)

    def _chi2(self, Xw, R, Yw, sumsq):
        G = Yw @ Xw
        explained = np.einsum("bi,ij,bj->b", G, R, G)
        return sumsq - explained

    def delta_bic(self, Y):
        """Y shape (B,n); returns dBIC_quad, dBIC_sin (arrays B)."""
        Y = np.atleast_2d(np.asarray(Y, float))
        Yw = Y * self.sw[None, :]
        sumsq = np.sum(Yw * Yw, axis=1)
        chi_lin = self._chi2(self.Xlin, self.Rlin, Yw, sumsq)
        chi_quad = self._chi2(self.Xquad, self.Rquad, Yw, sumsq)
        B = Y.shape[0]
        F = len(FREQS)
        G = (Yw @ self.Xsin_flat).reshape(B, F, 4)
        explained = np.einsum("bfi,fij,bfj->bf", G, self.Rsin, G)
        chi_sin = sumsq[:, None] - explained
        chi_sin_min = np.min(chi_sin, axis=1)
        dquad = chi_lin - chi_quad - self.ln
        dsin = chi_lin - chi_sin_min - 3.0 * self.ln
        return dquad, dsin


def rule4_for_candidates(t, sigma, Ycand, verbose=False):
    """For each candidate row of Ycand, compute whether all leave-one-out
    delta-BIC values stay >10.  Returns boolean array (and min_loo, with
    early-failed candidates carrying a value <=10)."""
    M, n = Ycand.shape
    if M == 0:
        return np.zeros(0, dtype=bool), np.zeros(0)
    active = np.ones(M, dtype=bool)
    minloo = np.full(M, np.inf)
    for j in range(n):
        idx = np.flatnonzero(active)
        if len(idx) == 0:
            break
        keep = np.ones(n, dtype=bool)
        keep[j] = False
        proj = BICProjector(t[keep], sigma[keep])
        dq, ds = proj.delta_bic(Ycand[idx][:, keep])
        db = np.maximum(dq, ds)
        minloo[idx] = np.minimum(minloo[idx], db)
        active[idx] = minloo[idx] > 10.0
        if verbose:
            print(f"      loo drop {j}: active_before={len(idx)} "
                  f"remaining={int(active.sum())}", flush=True)
    return active, minloo


def run(shuffles=1000, out_prefix="cache/false_alarm", seed=20261224,
        verbose=False, max_stars=None):
    times = pd.read_csv(TEAM / "times.csv", dtype={"tic": int})
    p = times[times["type"] == "p"].sort_values(["tic", "sector"])
    all_tics = sorted(times["tic"].unique())
    rows, details = [], []
    rng = np.random.default_rng(seed)
    t_start = time.monotonic()
    eligible = [tic for tic in all_tics if (p["tic"] == tic).sum() >= 7]
    if max_stars is not None:
        eligible = eligible[:max_stars]
    for si, tic in enumerate(eligible):
        d = p[p["tic"] == tic]
        t = d["time_btjd"].to_numpy(float)
        sig = d["err_seconds"].to_numpy(float)
        y = d["oc_seconds"].to_numpy(float)
        n = len(y)
        proj = BICProjector(t, sig)
        # Observed values first as a self-check against Round 1 flags.csv.
        dqo, dso = proj.delta_bic(y[None, :])
        dbobs = float(max(dqo[0], dso[0]))
        p2p = float(np.ptp(y))
        mederr = float(np.median(sig))
        rule3 = p2p >= 5.0 * mederr
        # B random permutations of the O-C values across fixed times.
        Y = np.empty((shuffles, n), float)
        for b in range(shuffles):
            Y[b] = rng.permutation(y)
        dq, ds = proj.delta_bic(Y)
        db = np.maximum(dq, ds)
        rule2 = db > 20.0
        cand = rule2 & rule3
        fire = np.zeros(shuffles, dtype=bool)
        minloo = np.full(shuffles, np.nan)
        n_cand = int(cand.sum())
        if n_cand:
            passed, ml = rule4_for_candidates(t, sig, Y[cand], verbose=verbose)
            idx = np.flatnonzero(cand)
            fire[idx[passed]] = True
            minloo[idx] = ml
        n_fire = int(fire.sum())
        rows.append(dict(
            tic=int(tic), n_p=n, shuffles=shuffles,
            observed_delta_bic=dbobs, observed_rule3=bool(rule3),
            observed_p2p_s=p2p, observed_median_err_s=mederr,
            n_rule2= int(rule2.sum()), n_rule2_and_rule3=n_cand,
            n_fire=n_fire, rate=n_fire / shuffles,
            perm_delta_bic_median=float(np.median(db)),
            perm_delta_bic_q95=float(np.quantile(db, 0.95)),
            perm_delta_bic_max=float(np.max(db)),
        ))
        details.append(dict(
            tic=int(tic), observed_delta_bic=dbobs,
            perm_fires=np.flatnonzero(fire).tolist(),
        ))
        print(f"[{si+1}/{len(eligible)}] tic={tic} n={n} "
              f"obs_dbic={dbobs:.1f} obs_rule3={rule3} "
              f"R2={int(rule2.sum())} R2&R3={n_cand} fires={n_fire} "
              f"rate={n_fire/shuffles:.4f} ({time.monotonic()-t_start:.0f}s)",
              flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(out_prefix + "_per_star.csv", index=False)
    # aggregate and save
    total_fire = int(out["n_fire"].sum())
    total_trials = int(out["shuffles"].sum())
    print(f"TOTAL fires={total_fire}/{total_trials} "
          f"rate={total_fire/total_trials:.5f} stars={len(out)} "
          f"stars_with_any_fire={(out['n_fire']>0).sum()} "
          f"elapsed={time.monotonic()-t_start:.0f}s")
    return out, details


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shuffles", type=int, default=1000)
    ap.add_argument("--out-prefix", default=str(CACHE / "false_alarm"))
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--max-stars", type=int, default=None)
    args = ap.parse_args()
    run(args.shuffles, args.out_prefix, verbose=args.verbose,
        max_stars=args.max_stars)
