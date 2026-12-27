"""Plant fake second pairs into two real cleaned sectors and run the SAME final rule.

Depths 0.2, 0.5, 2.0 per cent (primary), secondary 30% of primary at phase 0.5,
duration 2 h, period log-uniform 0.5-10 d. 20 trials per depth per star on
the first 8 stars (in target order) that have >=2 usable cleaned sectors.
The two sectors are chosen at random without replacement per trial (a fair
test of what the two-sector rule can recover). Results are checkpointed after
every trial.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import time
import traceback

import numpy as np
import pandas as pd

import second_pairs_lib as L

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "second_pairs"
RESDIR = CACHE / "residuals"
SEARCHDIR = CACHE / "search"
OUT = TEAM / "second_pairs_injection_results.csv"
OUT_JSON = CACHE / "injection_results.json"
DEPTHS = [0.002, 0.005, 0.020]
DUR = 2.0 / 24.0


def find_stars(nstars=8):
    t = pd.read_csv(TEAM / "second_pairs_targets.csv").sort_values("order")
    out = []
    for _, tr in t.iterrows():
        tic = int(tr.tic)
        p = SEARCHDIR / f"{tic}_prep.json"
        r = RESDIR / f"{tic}.npz"
        if not (p.exists() and r.exists()):
            continue
        prep = json.loads(p.read_text())
        ok = [s for s in prep["sectors"] if s.get("ok")]
        if len(ok) >= 2:
            out.append((tic, float(tr.pair_period_d), [int(s["sector"]) for s in ok]))
        if len(out) >= nstars:
            break
    return out


def valid_period(P, pair_period):
    return len(L.period_exclusion_fails(P, pair_period)) == 0


def inject(y, t, P, t0, depth, dur=DUR):
    # primary at t0+kP, secondary at t0+(k+0.5)P with 30% depth
    for shift, d in [(0.0, depth), (0.5 * P, 0.3 * depth)]:
        u = (t - t0 - shift)
        k = np.round(u / P)
        sel = np.abs(u - k * P) <= 0.5 * dur
        y[sel] -= d


def run_trial(star, secs, P, t0, depth, arr, pair_period, rng):
    t_parts, y_parts, dy_parts = [], [], []
    peaks = []
    secdata = {}
    for sec in secs:
        tt = arr[f"s{sec}_t"].astype(float).copy()
        yy = arr[f"s{sec}_y"].astype(float).copy()
        inject(yy, tt, P, t0, depth)
        g = L.grid_search_sector(tt, yy)
        if g is None:
            continue
        tt_mid = float(0.5 * (tt.min() + tt.max()))
        secdata[sec] = {"tt": tt, "yy": yy, "sig": g["sig"], "t_mid": tt_mid}
        for p in g["peaks"]:
            peaks.append({**p, "sector": sec, "t_mid": tt_mid})
        t_parts.append(tt); y_parts.append(yy)
        madp = 1.4826 * np.median(np.abs(yy - np.median(yy)))
        dy_parts.append(np.full(len(yy), madp if madp > 0 else 1e-4))
    if len(secdata) < 2 or not peaks:
        return {"found_P": np.nan, "Z": 0.0, "pass": False,
                "recovered": False, "fails": ["no_usable_sector_or_peaks"]}
    all_t = np.concatenate(t_parts); all_y = np.concatenate(y_parts)
    all_dy = np.concatenate(dy_parts)
    o = np.argsort(all_t); all_t, all_y, all_dy = all_t[o], all_y[o], all_dy[o]
    T = float(all_t.max() - all_t.min())
    fams = L.broad_families(peaks, 27.0)
    fam = fams[0]
    tr = L.global_refine_family(fam, secdata, all_t, all_y, all_dy, None, T)
    if tr is None:
        return {"found_P": np.nan, "Z": 0.0, "pass": False,
                "recovered": False, "fails": ["global_none"]}
    tr["fails"] = list(tr["fails"]) + L.period_exclusion_fails(tr["P"], pair_period)
    tr["pass"] = len(tr["fails"]) == 0
    ratios = [1.0, 0.5, 2.0, 1.0 / 3.0, 3.0, 0.25, 4.0]
    near = any(abs(tr["P"] / (P * r) - 1.0) <= 0.01 for r in ratios)
    return {"found_P": float(tr["P"]), "Z": float(tr["Z_total"]),
            "pass": bool(tr["pass"]), "recovered": bool(tr["pass"] and near),
            "fails": ";".join(tr["fails"]), "near_planted": bool(near),
            "S_local_family": float(fam["S_local"]),
            "global_S": float(tr["S_global_bls"])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stars", type=int, default=8)
    ap.add_argument("--trials", type=int, default=20)
    args = ap.parse_args()
    stars = find_stars(args.stars)
    print("stars:", stars, flush=True)
    rng = np.random.default_rng(20261226)
    if OUT.exists():
        old = pd.read_csv(OUT)
    else:
        old = pd.DataFrame()
    done_keys = set(zip(old.star, old.depth_pct, old.trial)) if len(old) else set()
    allrows = []
    for depth in DEPTHS:
        for tic, pair_period, secs in stars:
            arr = np.load(RESDIR / f"{tic}.npz")
            for trial in range(args.trials):
                key = (tic, round(depth * 100, 3), trial)
                if key in done_keys:
                    continue
                # valid random period, log-uniform 0.5-10 d
                for _ in range(1000):
                    P = float(np.exp(rng.uniform(np.log(0.5), np.log(10.0))))
                    if valid_period(P, pair_period):
                        break
                ss = rng.choice(len(secs), size=2, replace=False)
                chosen = [int(secs[i]) for i in ss]
                t0 = float(rng.uniform(0, P)) + float(rng.choice([arr[f"s{s}_t"].min() for s in secs]))
                t0 = float(t0)
                ts = time.time()
                try:
                    res = run_trial(tic, chosen, P, t0, depth, arr, pair_period, rng)
                except Exception as exc:  # noqa: BLE001
                    res = {"found_P": np.nan, "Z": 0.0, "pass": False,
                           "recovered": False, "fails": f"EXC {type(exc).__name__}: {exc}"}
                    traceback.print_exc()
                row = {
                    "star": tic, "depth_pct": round(depth * 100, 3),
                    "trial": trial, "P_planted_d": P, "t0_planted": t0,
                    "sector1": chosen[0], "sector2": chosen[1],
                    "seconds": round(time.time() - ts, 2), **res,
                }
                allrows.append(row)
                if len(allrows) % 10 == 0:
                    pd.DataFrame(allrows).to_csv(OUT, index=False)
                    print(f"{len(allrows)} new trials; last {tic} {depth*100:.1f}% "
                          f"P={P:.4f} rec={res['recovered']} pass={res['pass']} "
                          f"Z={res['Z']:.1f} t={row['seconds']}s", flush=True)
                # checkpoint after every trial (cheap: a few hundred rows)
                df = pd.DataFrame(allrows)
                if len(old):
                    df = pd.concat([old, df], ignore_index=True)
                df.to_csv(OUT, index=False)
    df = pd.read_csv(OUT)
    print("total rows", len(df), flush=True)
    print(df.groupby(["depth_pct"]).recovered.agg(["count", "sum", "mean"]).to_string(), flush=True)


if __name__ == "__main__":
    main()
