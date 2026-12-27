"""Round 6: permutation false-alarm test for the RV period of TIC 32000625.

Own implementation of an eccentric radial-velocity period search on
teams/gpt/r5_rv_32000625.csv.  Only the supplied velocity values are shuffled
over the real observation dates; times, errors, and the inner-phase nuisance
terms remain fixed.  The complete period search is repeated for every draw.

Model for each trial (P,e,phase):
  rv = gamma + a cos(2*pi*phase_inner) + b sin(2*pi*phase_inner)
       + c1 cos(E)/(1-e cos E) + c2 sin(E)/(1-e cos E)
where E is the eccentric anomaly of the outer orbit.  This is the standard
Keplerian RV decomposition, with coefficients c1,c2 linear after projecting
out the constant and inner sinusoid.  Measurement errors get 2 km/s added in
quadrature.  Period range 100--3000 d, e in [0, 0.85].

Global search: a coarse grid of frequency f=1000/P (step 0.02), eccentricity
{0,.25,.5,.72,.85}, and 12 mean-anomaly phases (1 for circular) is evaluated
analytically for the linear coefficients.  For each e/phase lane the local
frequency minima are collected; the 60 lowest, distinct in period by >1%,
are refined continuously with bounded least_squares.  The same algorithm is
used on the real data and every shuffled realisation.

Outputs one JSON record per shuffle, appended/flushed immediately, so the
run is resumable and crash-safe.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import time

import numpy as np

import round6_search_dev as rv


TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache"
OUTDIR = CACHE / "round6_shuffles"


def make_search(t, ph, u, P, ee, mu, tmean, Q, k=60):
    nf = len(P) // 49

    def search(y, return_modes=False):
        chi, zz = rv.chi2_trials(t, ph, u, y, P, ee, mu, tmean, Q)
        cm = chi.reshape(nf, 49)
        mins = []
        for lane in range(49):
            col = cm[:, lane]
            idx = np.where(
                (col <= np.r_[np.inf, col[:-1]])
                & (col <= np.r_[col[1:], np.inf])
            )[0]
            for i in idx:
                mins.append((float(col[i]), int(i), lane))
        mins.sort()
        sel = []
        used = []
        for v, i, lane in mins:
            idx = i * 49 + lane
            per = float(P[idx])
            if any(abs(per / up - 1.0) < 0.01 for up in used):
                continue
            used.append(per)
            sel.append(idx)
            if len(sel) >= k:
                break
        polished = []
        for idx in sel:
            pr = rv.polish([1000.0 / P[idx], float(ee[idx]), float(mu[idx])],
                           t, ph, u, y, tmean, Q)
            polished.append(pr)
        polished.sort(key=lambda z: z["chi2"])
        unique = []
        for pr in polished:
            if all(abs(pr["P"] / q["P"] - 1.0) >= 0.01 for q in unique):
                unique.append(pr)
        best = unique[0]
        if return_modes:
            return best, unique, zz
        return best

    return search


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--count", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=20261224)
    ap.add_argument("--k", type=int, default=60)
    ap.add_argument("--freq-step", type=float, default=0.02)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    OUTDIR.mkdir(parents=True, exist_ok=True)
    out = pathlib.Path(args.out) if args.out else OUTDIR / (
        f"part_{args.start}_{args.start + args.count - 1}.jsonl"
    )
    t, y, err, ph, u = rv.load()
    X, Q = rv.setup(t, ph, u)
    tmean = float(t.mean())
    P, ee, mu = rv.coarse_grid(freq_step=args.freq_step)
    search = make_search(t, ph, u, P, ee, mu, tmean, Q, k=args.k)
    # observed data first (not counted as a shuffle)
    best, modes, zz = search(y, return_modes=True)
    obs = dict(observed=True, P=float(best["P"]), e=best["e"],
               tp=best["tp"], chi2=best["chi2"], zz=float(zz),
               modes=[dict(P=float(m["P"]), e=float(m["e"]),
                           chi2=float(m["chi2"]), success=m["success"])
                      for m in modes[:10]])
    print("OBSERVED", json.dumps(obs), flush=True)
    # write/append observed separately
    with open(CACHE / "round6_observed.json", "w", encoding="utf-8") as h:
        json.dump(obs, h, indent=2)
    done_existing = set()
    if out.exists():
        with open(out, "r", encoding="utf-8") as h:
            for line in h:
                if line.strip():
                    rec = json.loads(line)
                    done_existing.add(int(rec["shuffle"]))
    t0 = time.monotonic()
    with open(out, "a", encoding="utf-8") as h:
        for j in range(args.start, args.start + args.count):
            if j in done_existing:
                continue
            rng = np.random.default_rng(args.seed + j)
            ys = rng.permutation(y)
            best = search(ys)
            p = float(best["P"])
            rec = dict(shuffle=int(j), P=p, e=float(best["e"]),
                       tp=float(best["tp"]), chi2=float(best["chi2"]),
                       success=bool(best["success"]),
                       in_window=bool(abs(p - 751.0) <= 10.0))
            h.write(json.dumps(rec) + "\n")
            h.flush()
            if (j - args.start + 1) % 10 == 0 or j == args.start:
                print(f"shuffle {j} P={p:.3f} e={rec['e']:.3f} "
                      f"chi2={rec['chi2']:.2f} in={rec['in_window']} "
                      f"elapsed={time.monotonic()-t0:.1f}s", flush=True)
    print(f"DONE {args.start}..{args.start+args.count-1} "
          f"elapsed={time.monotonic()-t0:.1f}s out={out}")


if __name__ == "__main__":
    main()
