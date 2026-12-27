"""76-ds-a: blind TESS verdicts for the 130 sampled Gaia DR4 stars.

Rule: rule_repeat_gaia_test.md.  Statistic: repeat_gaia_curve.dip_full (my 65-ds-a box-dip z).
Saves one JSON line per star (resume-safe) to cache/repeat_gaia/stage_results.jsonl.
"""
from __future__ import annotations

import json
import math
import multiprocessing as mp
import pathlib
import sys
import time

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "repeat_gaia"
sys.path.insert(0, str(TEAM))
from repeat_gaia_curve import dip_full, load_star, robust_sigma, WIDTHS200, WIDTHS2000  # noqa: E402

STAGE = OUT / "stage_results.jsonl"
FAMILIES = [("N", "orbit"), ("E", "eclipse")]
MULTS = [("one", 1.0), ("half", 0.5), ("double", 2.0)]


def small_rational(q, maxn=12, tol=0.005):
    best = None
    for den in range(1, maxn + 1):
        num = round(q * den)
        if num < 1 or num > maxn:
            continue
        err = abs(q - num / den) / (num / den)
        if err <= tol and (best is None or err < best[2]):
            best = (int(num), int(den), float(err))
    return best


def analyze_one(row):
    sid = int(row["source_id"])
    tic = int(row["tic"])
    N, E = float(row["N"]), float(row["E"])
    out = {"source_id": sid, "group": row["group"], "tic": tic, "N": N, "E": E,
           "eccentricity": row["eccentricity"], "gaia_only_call": row["gaia_only_call"],
           "g_median": row["g_median"], "gaia_depth": row.get("derived_primary_ecl_depth", np.nan),
           "has_lc": False, "npts": 0, "nsec": 0, "span": 0.0, "sigma": 0.0,
           "n_files": 0, "prov": ""}
    d = load_star(tic, row["ra"], row["dec"])
    if d is None:
        out["verdict"] = "no_light"
        out["reason"] = "no usable light curve"
        return out
    t, y, sec = d["t"], d["y"], d["sec"]
    sigma = robust_sigma(y)
    span = float(t.max() - t.min())
    out.update(has_lc=True, npts=int(len(t)), nsec=int(len(np.unique(sec))), span=span,
               sigma=float(sigma), n_files=len(d["files"]),
               prov=",".join(sorted(set(map(str, d["prov"])))))
    trials = []
    for fam, _ in FAMILIES:
        base = N if fam == "N" else E
        relerr = float(row["rel_err_N"] if fam == "N" else row["rel_err_E"])
        R = min(0.005, max(5.0 * relerr, 0.0005))
        for multname, mult in MULTS:
            P0 = base * mult
            nbins = 200 if P0 < 13 else 2000
            widths = WIDTHS200 if P0 < 13 else WIDTHS2000
            step = 0.5 * P0 / (nbins * max(span, 1.0))  # relative step: 0.5 phase bin drift
            n = max(1, int(math.ceil(R / step)))
            offs = np.linspace(-R, R, 2 * n + 1)
            best = None
            z_exact = None
            for off in offs:
                dd = dip_full(t, y, sec, P0 * (1.0 + off), nbins, widths, sigma=sigma)
                if abs(off) < 1e-15:
                    z_exact = dd["z"]
                if best is None or dd["z"] > best[0]["z"]:
                    best = (dd, float(off))
            dd, off = best
            tr = {"family": fam, "mult": multname, "P0": float(P0), "nbins": nbins,
                  "R": float(R), "n_off": int(len(offs)), "off": off, "P_best": float(P0 * (1 + off)),
                  "z_exact": float(z_exact if z_exact is not None else dd["z"])}
            tr.update(dd)
            trials.append(tr)
    out["trials"] = trials
    gd = out["gaia_depth"]
    gd_ok = np.isfinite(gd) and gd > 0
    for tr in trials:
        tr["present"] = bool(gd_ok and tr["z"] >= 20 and tr["depth"] >= 0.20 * gd and tr["ncyc"] >= 3)
    fam = {}
    for f, _ in FAMILIES:
        ft = [x for x in trials if x["family"] == f]
        best = max(ft, key=lambda x: x["z"])
        pres = [x for x in ft if x["present"]]
        fam[f] = {"score": float(max([x["z"] for x in pres], default=0.0)),
                  "present": bool(pres), "best_z": float(best["z"]),
                  "zexp": float(gd * math.sqrt(max(best["nwin"], 1)) / sigma) if (gd_ok and sigma > 0) else 0.0,
                  "best_trial": best["mult"]}
    out["family"] = fam
    zN, zE = fam["N"]["score"], fam["E"]["score"]
    pN, pE = fam["N"]["present"], fam["E"]["present"]
    if not gd_ok:
        verdict, reason = "cannot_tell", "gaia depth missing"
    elif pN and not pE:
        verdict, reason = "orbit", "N_only"
    elif pE and not pN:
        verdict, reason = "eclipse", "E_only"
    elif pN and pE:
        if zN >= 2 * zE:
            verdict, reason = "orbit", "N_2x"
        elif zE >= 2 * zN:
            verdict, reason = "eclipse", "E_2x"
        else:
            sr = small_rational(E / N)
            if sr is not None:
                verdict, reason = ("orbit", f"harmonic_N_{sr[0]}/{sr[1]}") if zN >= zE else \
                                  ("eclipse", f"harmonic_E_{sr[0]}/{sr[1]}")
            else:
                verdict, reason = "both", "both_independent"
    else:
        sensN = fam["N"]["zexp"] >= 10
        sensE = fam["E"]["zexp"] >= 10
        if sensN and sensE:
            verdict, reason = "undecided", "neither_seen"
        else:
            verdict, reason = "undecided", "cannot_tell"
    out["verdict"] = verdict
    out["reason"] = reason
    return out


def main():
    m = pd.read_csv(OUT / "sample_with_tics.csv")
    todo = m[m.tic.notna()].copy()
    done = {}
    if STAGE.exists():
        for line in STAGE.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                done[int(r["source_id"])] = r
    print("done already", len(done), "todo", len(todo) - len(done), flush=True)
    rows = todo[todo.source_id.astype("int64").map(lambda s: s not in done)].to_dict("records")
    t0 = time.time()
    if rows:
        # multiprocessing.Pool is blocked in this sandbox (WinError 5 on its named pipes):
        # run serially; resume from the JSONL after any interruption.
        with open(STAGE, "a", encoding="utf-8") as fh:
            for i, row in enumerate(rows):
                res = analyze_one(row)
                fh.write(json.dumps(res, default=lambda o: None) + "\n")
                fh.flush()
                print(i + 1, "/", len(rows), res["source_id"], res["verdict"], res["reason"],
                      res.get("npts", 0), round(time.time() - t0, 1), "s", flush=True)
    # final table
    allres = {}
    for line in STAGE.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            allres[int(r["source_id"])] = r
    print("total results", len(allres), flush=True)


if __name__ == "__main__":
    main()
