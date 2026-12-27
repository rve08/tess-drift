"""Run the per-sector template timing for all six stars and all datasets; save tidy tables.

Two-pass: the first pass gives the eclipse amplitudes; sectors/types whose
eclipse is not covered (amp <= 0.3) are removed and the template is rebuilt
from the real eclipse sectors only.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import other_timing as pt

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "other_planets"


def mask_from(out, amp_min=0.3):
    return {typ: {sec for sec, r in res.items()
                  if r.get("amp", 0) > amp_min and np.isfinite(r.get("err_lin", np.nan))}
            for typ, res in out.items()}


def main():
    rows = []
    for tic in pt.STARS:
        print("=====", tic, flush=True)
        for kind, ds in pt.datasets(tic):
            out = pt.measure_dataset(tic, ds)
            for rnd in range(4):
                mk = mask_from(out)
                n_before = {t: sum(1 for r in v.values() if r.get("amp", 0) > 0.3)
                            for t, v in out.items()}
                out2 = pt.measure_dataset(tic, ds, only=mk)
                # did the mask change? (compare valid sets)
                mk2 = mask_from(out2)
                out = out2
                if mk2 == mk:
                    break
                print("   mask changed", {t: len(v) for t, v in mk.items()}, "->",
                      {t: len(v) for t, v in mk2.items()}, flush=True)
            print("  --", kind, [(z["sector"], z["prov"]) for z in ds], flush=True)
            P = pt.STARS[tic]["P"]
            for typ in ("p", "s"):
                for z in ds:
                    r = out.get(typ, {}).get(z["sector"])
                    if r is None:
                        continue
                    c0 = pt.STARS[tic]["c"][typ]
                    t = z["t"]
                    qc = c0 + r["delta"]
                    v = pt.wrap((t / P) % 1.0 - qc)
                    mm = np.abs(v) < pt.STARS[tic]["W"][typ]
                    kk = np.round(t[mm] / P - qc).astype(int)
                    ne = int(len(np.unique(kk))) if len(kk) else 0
                    rows.append(dict(tic=tic, kind=kind, type=typ, sector=int(z["sector"]),
                                     prov=z["prov"], delta=float(r["delta"]),
                                     err=float(r["err"]), err_lin=float(r["err_lin"]),
                                     amp=float(r["amp"]), rms=float(r["rms"]),
                                     n=int(r["n"]), nkeep=int(r["nkeep"]),
                                     n_eclipses=ne,
                                     tmin=float(t.min()), tmax=float(t.max()),
                                     tmid=float(np.mean(t))))
            pd.DataFrame(rows).to_csv(OUT / "planet_shift_raw.csv", index=False)
            print("   saved rows", len(rows), flush=True)


if __name__ == "__main__":
    main()
