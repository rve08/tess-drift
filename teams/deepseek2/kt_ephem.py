"""48-ds2-0: global eclipse ephemerides from own TESS per-sector centre times.

Uses primary series only (TESS-SPOC PDCSAP S11/38/65 + QLP SAP S99-102 for
453535118; QLP SAP S7/34/61/88 for 349202681).  Fits T = T0 + P*N for
primary and secondary; for 349202681 the primary-secondary separation is
time-dependent and fitted with a line/quadratic.  Writes ephemeris.json and
oc_times.csv.
"""
import json, pathlib
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

ROOT = pathlib.Path("teams/deepseek2/cache/kill_two_tippers")
d = pd.read_csv(ROOT / "tess_sector_fits.csv")
d["tic"] = d.tic.astype(str)
out = {}

def wlin(x, y, e):
    x = np.asarray(x, float); y = np.asarray(y, float); e = np.asarray(e, float)
    W = 1.0 / e ** 2
    S = W.sum(); Sx = (W * x).sum(); Sy = (W * y).sum(); Sxx = (W * x * x).sum(); Sxy = (W * x * y).sum()
    det = S * Sxx - Sx * Sx
    a = (Sxx * Sy - Sx * Sxy) / det
    b = (S * Sxy - Sx * Sy) / det
    ea = np.sqrt(Sxx / det); eb = np.sqrt(S / det)
    cov = np.array([[Sxx, -Sx], [-Sx, S]]) / det
    return a, b, ea, eb, cov

for tic, P0 in [("349202681", 9.04), ("453535118", 3.47624)]:
    x = d[d.tic == tic]
    if tic == "349202681":
        x = x[(x.prov == "QLP") & (x.kind == "SAP_FLUX")].sort_values("sector")
    else:
        a = x[(x.prov == "TESS-SPOC") & (x.kind == "PDCSAP_FLUX")]
        b = x[(x.prov == "QLP") & (x.kind == "SAP_FLUX") & (x.sector >= 99)]
        x = pd.concat([a, b]).sort_values("sector")
    Tp = x.T_p.to_numpy(float); Ts = x.T_s.to_numpy(float); Tp_e = x.e_T_p.to_numpy(float); Ts_e = x.e_T_s.to_numpy(float)
    sec = x.sector.to_numpy(int)
    # cycle numbers from primary times
    N = [0]
    for i in range(1, len(Tp)):
        N.append(int(round((Tp[i] - Tp[0]) / P0)) + (N[-1] - int(round((Tp[i - 1] - Tp[0]) / P0))))
    N = np.array(N)
    print("\n====", tic, "N", N, "sectors", sec)
    a, b, ea, eb, cov = wlin(N, Tp, Tp_e)
    P = b; T0 = a
    res_p = Tp - (T0 + P * N)
    print("PRIMARY linear: T0=%.6f +- %.6f  P=%.8f +- %.8f d   chi2=%.2f (dof %d)" % (T0, ea, P, eb, np.sum((res_p / Tp_e) ** 2), len(N) - 2))
    print("   O-C min:", np.round(res_p * 1440, 2), "formal sigma:", np.round(Tp_e * 1440, 2))
    # quadratic terms for O-C
    if len(N) > 3:
        X = np.column_stack([np.ones(len(N)), N, N * N])
        W = 1 / Tp_e
        cf, *_ = np.linalg.lstsq(X * W[:, None], Tp * W, rcond=None)
        res2 = Tp - X @ cf
        print("   quadratic O-C coeff: T0=%.6f P=%.8f Q=%.3e d/cycle^2 (dQ*Nspan^2=%.2f min); chi2=%.2f" % (cf[0], cf[1], cf[2], cf[2] * (N[-1] ** 2) * 1440, np.sum((res2 / Tp_e) ** 2)))
    # secondary: assign same N (epoch of nearby primary)
    # Determine S = Ts - Tp modulo P0 near expected separation
    sep = []
    for i in range(len(Tp)):
        s = Ts[i] - Tp[i]
        # choose multiple of P nearest to sep expected ~0.45*9.04 or ~-0.5*3.476
        if tic == "349202681":
            # positive ~4.0 d
            s = s + P0 * round((4.0 - s) / P0)
        else:
            # near -P/2 (secondary before primary) or +P/2; choose nearest -P/2
            s = s + P0 * round((-P0 / 2 - s) / P0)
        sep.append(s)
    sep = np.array(sep)
    print("   sep (days):", np.round(sep, 6), " sigma:", np.round(np.sqrt(Ts_e ** 2 + Tp_e ** 2), 6))
    if tic == "349202681":
        # fit quadratic separation vs N
        X = np.column_stack([np.ones(len(N)), N, N * N])
        esep = np.sqrt(Ts_e ** 2 + Tp_e ** 2)
        W = 1 / esep
        cf, *_ = np.linalg.lstsq(X * W[:, None], sep * W, rcond=None)
        r = sep - X @ cf
        print("   SEP quadratic in N: c0=%.6f c1=%.7f c2=%.4e d/cyc^2 ; chi2=%.2f dof %d ; resid min %.2f" % (cf[0], cf[1], cf[2], np.sum((r / esep) ** 2), len(N) - 3, np.min(r) * 1440))
        print("   SEP O-C (min):", np.round(r * 1440, 2), " e(min):", np.round(esep * 1440, 2))
        # linear sep too
        al, bl, eal, ebl, _ = wlin(N, sep, esep)
        rl = sep - (al + bl * N)
        print("   SEP linear: c0=%.6f c1=%.7f; chi2=%.2f; resid min %s" % (al, bl, np.sum((rl / esep) ** 2), np.round(rl * 1440, 2)))
        out[tic] = dict(P=float(P), eP=float(eb), T0=float(T0), eT0=float(ea), N=list(map(int, N)), sectors=list(map(int, sec)),
                        T_p=list(map(float, Tp)), e_T_p=list(map(float, Tp_e)), T_s=list(map(float, Ts)), e_T_s=list(map(float, Ts_e)),
                        sep=list(map(float, sep)), sep_quad=list(map(float, cf)), sep_linear=[float(al), float(bl)], P0_ref=float(P0))
    else:
        # secondary times: form continuous cycles; secondary offset relative to primary is -P/2 approx; fit Ts = T0s + Ps*N
        as_, bs, eas, ebs, _ = wlin(N, Ts, Ts_e)
        rs = Ts - (as_ + bs * N)
        print("   SECONDARY linear: T0s=%.6f +- %.6f Ps=%.8f +- %.8f chi2=%.2f  O-C min %s" % (as_, eas, bs, ebs, np.sum((rs / Ts_e) ** 2), np.round(rs * 1440, 2)))
        print("   Ps - Pp = %.8f +- %.8f d" % (bs - P, np.hypot(ebs, eb)))
        # common period fit to both
        out[tic] = dict(P=float(P), eP=float(eb), T0=float(T0), eT0=float(ea), N=list(map(int, N)), sectors=list(map(int, sec)),
                        T_p=list(map(float, Tp)), e_T_p=list(map(float, Tp_e)), T_s=list(map(float, Ts)), e_T_s=list(map(float, Ts_e)),
                        sep=list(map(float, sep)), Psec=float(bs), ePsec=float(ebs), T0sec=float(as_), eT0sec=float(eas), P0_ref=float(P0))

(ROOT / "ephemeris.json").write_text(json.dumps(out, indent=1))
print("saved ephemeris.json")
