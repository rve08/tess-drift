"""Search Gaia single-line RVS speeds for an outer 50--1500 d orbit.

Pre-registered in rule_standing_still.md and its addendum.  Baseline
removes the eclipsing pair's fundamental and second harmonic with a
constant; outer model has four linear columns (harmonics 1 and 2) and
is scanned on df=1/(8*baseline).  1000 permutations refit the baseline
and repeat the full masked scan.
"""
from __future__ import annotations

import argparse
import pathlib
import time

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "standing_still"
RAW = ROOT / "rvs" / "raw"
NULL = ROOT / "null"
OUT = TEAM / "standing_still_speed_results.csv"
FAIL = TEAM / "standing_still_failed.csv"

# Exclude +/-5 per cent in period around these alias clocks.
ALIASES = (63.0, 182.625, 365.25)


def load_rv(sid: str) -> pd.DataFrame:
    fp = RAW / f"{sid}.csv"
    d = pd.read_csv(fp)
    valid = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
    v = pd.to_numeric(d["radial_velocity"], errors="coerce")
    er = pd.to_numeric(d["radial_velocity_error"], errors="coerce")
    t = pd.to_numeric(d["obs_time_rv"], errors="coerce")
    m = valid & np.isfinite(v) & np.isfinite(er) & (er > 0) & np.isfinite(t)
    q = pd.DataFrame({"t": t[m], "v": v[m], "s": np.maximum(er[m], 0.1)})
    return q.sort_values("t").reset_index(drop=True)


def batched_orthonormal(A: np.ndarray) -> np.ndarray:
    """Modified Gram-Schmidt on A (nf,n,m); returns (nf,n,m)."""
    nf, n, m = A.shape
    Q = np.zeros_like(A)
    norm0 = np.linalg.norm(A, axis=1)
    for j in range(m):
        v = A[:, :, j].copy()
        for i in range(j):
            v -= np.sum(v * Q[:, :, i], axis=1)[:, None] * Q[:, :, i]
        nv = np.linalg.norm(v, axis=1)
        good = nv > 1e-12
        Q[good, :, j] = 0
        # vectorised normalisation for non-degenerate rows
        if good.any():
            Q[good, :, j] = v[good] / nv[good, None]
    return Q


def analyse(q: pd.DataFrame, freq_in: float, nshuf: int = 1000, seed: int = 0,
            alias_frac: float = 0.05):
    t = q.t.to_numpy(float)
    y = q.v.to_numpy(float)
    sig = q.s.to_numpy(float)
    w = 1.0 / sig
    n = len(t)
    T = float(t.max() - t.min())
    if n < 12 or T <= 0:
        return None, "too few valid speeds or zero baseline"
    # Inner-pair baseline: constant + two harmonics.
    cols0 = [np.ones(n)]
    for k in (1, 2):
        cols0 += [np.sin(2 * np.pi * k * freq_in * t),
                  np.cos(2 * np.pi * k * freq_in * t)]
    B = np.column_stack(cols0)
    Bw = B * w[:, None]
    Qbase, _ = np.linalg.qr(Bw, mode="reduced")
    coef, *_ = np.linalg.lstsq(Bw, y * w, rcond=None)
    fit = B @ coef
    resid = y - fit
    rw = resid * w

    # Frequency grid: 50 to 1500 d, df = 1/(8 T).
    df = 1.0 / (8.0 * T)
    fmin, fmax = 1.0 / 1500.0, 1.0 / 50.0
    nf = int(np.ceil((fmax - fmin) / df)) + 1
    freqs = np.linspace(fmin, fmax, nf)
    Pvals = 1.0 / freqs
    keep = np.ones(nf, dtype=bool)
    for p0 in ALIASES:
        keep &= np.abs(Pvals - p0) / p0 > alias_frac

    # Outer design for all frequencies, harmonics 1 and 2.
    phase = 2 * np.pi * freqs[:, None] * t[None, :]
    G = np.stack(
        [np.cos(phase), np.sin(phase), np.cos(2 * phase), np.sin(2 * phase)],
        axis=2,
    )
    G = G * w[None, :, None]
    # Project each column of each frequency off the baseline subspace.
    proj = np.einsum("fnm,np->fmp", G, Qbase)
    G -= np.einsum("fmp,np->fnm", proj, Qbase)
    U = batched_orthonormal(G)
    # Scan real data.
    proj_real = np.einsum("fnm,n->fm", U, rw)
    gain_f = np.sum(proj_real * proj_real, axis=1)
    gain_masked = gain_f.copy()
    gain_masked[~keep] = -np.inf
    kbest = int(np.argmax(gain_masked))
    gain_obs = float(gain_masked[kbest])
    best_P = float(Pvals[kbest])
    # Log the unrestricted peak and whether it was masked.
    kraw = int(np.argmax(gain_f))
    raw_P = float(Pvals[kraw])
    raw_gain = float(gain_f[kraw])

    # Residual permutations, refitting the baseline each time by projection.
    rng = np.random.default_rng(seed)
    perms = np.empty((n, nshuf), dtype=np.int32)
    for j in range(nshuf):
        perms[:, j] = rng.permutation(n)
    Yshuf = fit[:, None] + resid[perms]  # n x nshuf
    Yw = Yshuf * w[:, None]
    Rshuf = Yw - Qbase @ (Qbase.T @ Yw)
    # gains: for each frequency, sum over the at-most-four orthonormal columns
    # of (U_f^T Rshuf)^2, then max over the masked frequency grid.
    # einsum f n m, n s -> f m s
    C = np.einsum("fnm,ns->fms", U, Rshuf)
    gains = np.sum(C * C, axis=1)  # nf x nshuf
    gains_masked = gains.copy()
    gains_masked[~keep, :] = -np.inf
    null_max = np.max(gains_masked, axis=0)
    p = (1.0 + np.sum(null_max >= gain_obs - 1e-9)) / (nshuf + 1.0)
    # Add the best null period not needed for verdict; save its distribution.
    out = dict(
        source_id=q.attrs.get("source_id", ""),
        tic=None,
        n_visits=n, span_d=T, freq_in=freq_in,
        n_freq=nf, n_freq_masked=int(keep.sum()),
        best_period_d=best_P, gain_obs=gain_obs,
        p_periodov=(1.0 + int(np.sum(null_max >= gain_obs - 1e-9))) / (nshuf + 1.0),
        null_max_p99=float(np.quantile(null_max, 0.99)),
        null_max_max=float(null_max.max()), nshuf=nshuf,
        raw_best_period_d=raw_P, raw_gain=raw_gain,
        raw_best_in_alias_window=bool(not keep[kraw]),
        boundary_long=bool(best_P > 0.9 * T),
        inner_rms=float(np.sqrt(np.mean(resid**2))),
        resid_rms=float(np.std(resid)),
        base_coef_json=np.array2string(coef, precision=6, separator=","),
    )
    return out, null_max


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", type=int, default=0)
    ap.add_argument("--nshuf", type=int, default=1000)
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()
    NULL.mkdir(parents=True, exist_ok=True)
    targets = pd.read_csv(ROOT / "standing_still_targets.csv", dtype={"source_id": str})
    if args.only:
        targets = targets[targets.source_id.isin(args.only)]
    if args.test:
        targets = targets.head(args.test)
    have = {}
    if OUT.exists() and not args.only and not args.test:
        old = pd.read_csv(OUT, dtype={"source_id": str})
        have = {str(r.source_id): r.to_dict() for _, r in old.iterrows()}
    rows = list(have.values())
    done = set(have)
    fails = []
    for i, row in enumerate(targets.itertuples(index=False), 1):
        sid = str(row.source_id)
        if sid in done:
            continue
        st = time.time()
        try:
            q = load_rv(sid)
            if len(q) < 12:
                reason = f"only {len(q)} valid RVS visits"
                fails.append(dict(source_id=sid, reason=reason))
                print("FAIL", sid, reason, flush=True)
                pd.DataFrame(rows).to_csv(OUT, index=False)
                pd.DataFrame(fails).to_csv(FAIL, index=False)
                continue
            q.attrs["source_id"] = sid
            res, null = analyse(q, float(row.frequency), nshuf=args.nshuf,
                                seed=20261226 + int(sid) % 1000000)
            if res is None:
                fails.append(dict(source_id=sid, reason=str(null)))
                continue
            res["tic"] = None
            res["is_control"] = bool(row.is_control)
            res["rank"] = int(row.rank)
            rows.append(res)
            np.save(NULL / f"{sid}.npy", null)
            pd.DataFrame(rows).to_csv(OUT, index=False)
            pd.DataFrame(fails).to_csv(FAIL, index=False)
            print(
                f"{i}/{len(targets)} {sid} n={res['n_visits']} span={res['span_d']:.0f} "
                f"nf={res['n_freq']} bestP={res['best_period_d']:.2f} "
                f"gain={res['gain_obs']:.1f} p={res['p_periodov']:.4f} "
                f"rawP={res['raw_best_period_d']:.2f} aliasraw={res['raw_best_in_alias_window']} "
                f"{time.time()-st:.1f}s",
                flush=True,
            )
        except Exception as exc:
            import traceback
            traceback.print_exc()
            fails.append(dict(source_id=sid, reason=repr(exc)[:300]))
            pd.DataFrame(rows).to_csv(OUT, index=False)
            pd.DataFrame(fails).to_csv(FAIL, index=False)
    print("DONE rows", len(rows), "fails", len(fails), flush=True)


if __name__ == "__main__":
    main()
