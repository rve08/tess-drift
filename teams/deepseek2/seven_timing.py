"""Own no-slope eclipse timing for the seven four-lap targets."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import seven_data as sd
from four_timing import build_u_template, W, WM, circ_dist
from four_timing2 import fit_shift

TEAM = pathlib.Path(__file__).resolve().parent

SPEC = {
    "309025182": dict(PA=1.4013281, PB=1.6804923,
                      cA=[0.497], cB=[0.258]),
    "250119205": dict(PA=2.42668, PB=5.0970194,
                      cA=[0.092, 0.593], cB=[0.203, 0.703]),
    "140328928": dict(PA=2.300023, PB=2.6959,
                      cA=[0.028, 0.492], cB=[0.382, 0.878]),
    "273919067": dict(PA=2.1394278, PB=3.1914457,
                      cA=[0.472, 0.973], cB=[0.632]),
    "278352276": dict(PA=12.3793232, PB=18.8164032,
                      cA=[0.207, 0.598], cB=[0.497]),
    "434452777": dict(PA=0.4499207, PB=8.041,
                      cA=[0.907], cB=[0.642, 0.142]),
    "190895730": dict(PA=0.4591238, PB=0.6589493,
                      cA=[0.542], cB=[0.743]),
}


def run_one(tic):
    sp = SPEC[tic]
    secs = sd.load(tic)
    print("\n================ TIC", tic)
    out = {}
    for lab in ("A", "B"):
        P = sp["P" + lab]
        cs = sp["c" + lab]
        PO = sp["PB" if lab == "A" else "PA"]
        co = sp["cB" if lab == "A" else "cA"]
        names = ["p", "s"] if len(cs) == 2 else ["p"]
        for typ, c in zip(names, cs):
            grid, vals, nt = build_u_template(secs, P, c, PO, co)
            rows = []
            for z in secs:
                r = fit_shift(z, P, grid, vals, c, PO, co, 0.0)
                if r is None:
                    print("  ", lab, typ, z["sector"], "no fit")
                    continue
                r.update(sector=z["sector"], tmid=float(np.median(z["t"])))
                rows.append(r)
            print(" ", lab, typ, "template", nt,
                  [(q["sector"], round(q["delta"], 6), round(q["err"], 6),
                    round(q["amp"], 3), q["n"]) for q in rows])
            out[(lab, typ)] = rows
    return secs, out


def combine(tic, secs, out):
    sp = SPEC[tic]
    allrows = []
    for lab in ("A", "B"):
        P = sp["P" + lab]
        cs = sp["c" + lab]
        names = ["p", "s"] if len(cs) == 2 else ["p"]
        pdct = {q["sector"]: q for q in out[(lab, "p")]}
        sdct = {q["sector"]: q for q in out.get((lab, "s"), [])}
        for sec in sorted(pdct):
            rp = pdct[sec]
            nrep = int(round(rp["tmid"] / P - cs[0] - rp["delta"]))
            tp = (nrep + cs[0] + rp["delta"]) * P
            if len(cs) == 2 and sec in sdct:
                rs = sdct[sec]
                ts = (nrep + cs[1] + rs["delta"]) * P
                d = dict(pair=lab, sector=sec, nrep=nrep, t_p=tp, t_s=ts,
                         p_delta=rp["delta"], s_delta=rs["delta"],
                         p_err=rp["err"], s_err=rs["err"],
                         p_rms=rp["rms"], s_rms=rs["rms"],
                         p_amp=rp["amp"], s_amp=rs["amp"],
                         p_n=rp["n"], s_n=rs["n"])
            else:
                d = dict(pair=lab, sector=sec, nrep=nrep, t_p=tp, t_s=np.nan,
                         p_delta=rp["delta"], s_delta=np.nan,
                         p_err=rp["err"], s_err=np.nan,
                         p_rms=rp["rms"], s_rms=np.nan,
                         p_amp=rp["amp"], s_amp=np.nan,
                         p_n=rp["n"], s_n=0)
            allrows.append(d)
    return pd.DataFrame(allrows)


if __name__ == "__main__":
    for tic in SPEC:
        secs, out = run_one(tic)
        r = combine(tic, secs, out)
        r.to_csv(TEAM / f"seven_{tic}_times.csv", index=False)
        print("\n saved", tic, len(r))
