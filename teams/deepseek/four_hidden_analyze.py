"""Fit the joint model for the four stars, save best parameters and derived numbers."""
from __future__ import annotations
import json
import sys
import time

import numpy as np
import pandas as pd

import four_hidden_lib as L
import four_hidden_explore as E


def canonicalize_theta(x):
    """Bring the node and omega into a fixed [0,2pi) representation; keep inc."""
    y = np.array(x, float)
    y[3] = y[3] % (2 * np.pi)
    y[5] = y[5] % (2 * np.pi)
    return y


def derive(x, D, parts):
    P = float(np.exp(x[0])); e = float(x[1]); Tp = float(x[2]); om = float(x[3] % (2 * np.pi))
    inc = float(x[4]); node = float(x[5] % (2 * np.pi))
    a12 = float(x[6]); S = float(x[7]); plx = float(x[8])
    f_v = float(parts["f_v"])
    q = abs(f_v)
    Mtot = (a12 * (1 + q)) ** 3 / (P / 365.25) ** 2
    M3 = Mtot / (1 + q)
    Mpair = q * M3
    l3 = S / (1 + q)
    K12 = L.C_KMS * parts["K_del"] * 2 * np.pi / (P * 86400.0 * np.sqrt(1 - e * e))
    tilt = np.degrees(min(inc, np.pi - inc))
    return dict(P=P, e=e, Tp=Tp, omega_deg=np.degrees(om), inc_deg=np.degrees(inc),
                node_deg=np.degrees(node), a12=a12, S=S, plx=plx, f_v=f_v, q=q,
                Mtot=Mtot, M3=M3, Mpair=Mpair, l3=l3, K12=K12, K_obs=abs(f_v) * K12,
                tilt=tilt, a_phot=a12 * (1 - S), chi2=parts["chi2"],
                chi2_c=float(parts["rc"] @ parts["rc"]), chi2_v=float(parts["rv"] @ parts["rv"]),
                chi2_a=float(parts["ra"] @ parts["ra"]), K_del=float(parts["K_del"]),
                light_weighted_f=abs(1 - S), ratio_to_light_weighted=abs(f_v) / abs(1 - S))


def main(save=True):
    tics = [int(x) for x in sys.argv[1:]] or L.TICS
    rows = []
    thetas = {}
    for tic in tics:
        st = time.time()
        D, allres = E.run_star(tic, verbose=False)
        best = allres[0]
        x = canonicalize_theta(best[6])
        parts = L.chi2_theta(x, D, want_parts=True)
        d = derive(x, D, parts)
        d["tic"] = tic
        rows.append(d)
        thetas[str(tic)] = x.tolist()
        print(tic, {k: (round(v, 4) if isinstance(v, (float, np.floating)) else v) for k, v in d.items()}, flush=True)
        print("  elapsed", round(time.time() - st, 1), flush=True)
    if save:
        pd.DataFrame(rows).to_csv(L.TEAM / "four_hidden_best_raw.csv", index=False)
        (L.TEAM / "four_hidden_best_theta.json").write_text(json.dumps(thetas, indent=1))
    return rows


if __name__ == "__main__":
    main()
