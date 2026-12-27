"""58-ds2-a: ASAS-SN conjunction test with an empirically fitted inner-eclipse dilution."""
from __future__ import annotations

import numpy as np
import pandas as pd

import triple_lib as tl

ORB = {"421256472": dict(P=77.69206421205187, e=0.2771307596891657, om=189.96243592792752,
                          Tp=-33.240053068577694, T0i=1630.90650, Pi=2.32455533),
       "270848701": dict(P=42.96334810158679, e=0.05765830003508687, om=280.90895981257904,
                          Tp=-6.300131195544876, T0i=1551.81068, Pi=0.45415990),
       "353151196": dict(P=133.2521245622329, e=0.08053036567329318, om=189.8045349203492,
                          Tp=19.366149328839583, T0i=1683.87546, Pi=2.77532231)}


def u_of_btjd(tb, P, e, om_deg, Tp):
    M = 2 * np.pi * ((tb + 1802.5 - Tp) / P)
    E = M.copy()
    for _ in range(40):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return np.degrees((nu + np.radians(om_deg)) % (2 * np.pi))


def inner_template(tic, T0, P, nb=400):
    rs = tl.primary(tic)
    t = np.concatenate([r["t"] for r in rs])
    y = np.concatenate([r["y"] for r in rs])
    ph = ((t - T0) / P) % 1.0
    bi = np.minimum((ph * nb).astype(int), nb - 1)
    prof = np.full(nb, np.nan)
    for i in range(nb):
        m = bi == i
        if m.sum() >= 2:
            prof[i] = np.median(y[m])
    good = np.isfinite(prof)
    return np.interp(np.arange(nb), np.arange(nb)[good], prof[good])


for tic, o in ORB.items():
    d = pd.read_csv(tl.OUT / f"asassn_corr_{tic}.csv")
    tb = d.btjd.values
    u = d.u.values
    du = d.du.values
    band = d.band.values
    tpl = d.tpl.values
    dmag = -2.5 * np.log10(tpl)  # positive in eclipse
    mag = d.mag.values
    print(f"\n===== {tic}: n={len(d)}; ASAS-SN points with tpl<0.9: "
          f"{np.sum(tpl<0.9)}, <0.95: {np.sum(tpl<0.95)}")
    for b in ["g", "V"]:
        m = band == b
        if m.sum() < 20:
            continue
        # fit mag = m0 + A*dmag + slope*time (linear)
        X = np.vstack([np.ones(m.sum()), dmag[m], (tb[m] - np.mean(tb[m])) / 1000]).T
        coef, *_ = np.linalg.lstsq(X, mag[m], rcond=None)
        m0, A, sl = coef
        corr = mag[m] - A * dmag[m] - sl * (tb[m] - np.mean(tb[m])) / 1000
        med = np.median(corr)
        mad = 1.4826 * np.median(np.abs(corr - med))
        print(f"  band {b}: n={m.sum()} fit A={A:.3f} slope={sl:.4f} mag/1000d; "
              f"median={med:.4f} MAD={mad:.4f}")
        for lim in [1, 2, 3, 5, 10]:
            mm = np.abs(du[m]) < lim
            if mm.sum():
                print(f"     |du|<{lim:2d}: n={mm.sum():4d} med={np.median(corr[mm])-med:+.4f} "
                      f"mean={corr[mm].mean()-med:+.4f} >2.5MAD={np.sum(corr[mm]>med+2.5*mad):3d} "
                      f"({np.mean(corr[mm]>med+2.5*mad):.3f})")
        # outside baseline fraction
        mm = np.abs(du[m]) >= 10
        print(f"     |du|>=10: n={mm.sum():4d} >2.5MAD frac={np.mean(corr[mm]>med+2.5*mad):.3f}")
        # per-lap: find laps with points within |du|<2 and report median corr
        laps = np.round((tb[m] + 1802.5 - o["Tp"]) / o["P"]).astype(int)
        print("     laps with |du|<2 (lap, n, med_corr-med):")
        for lap in np.unique(laps[np.abs(du[m]) < 2]):
            mm = (laps == lap) & (np.abs(du[m]) < 2)
            print(f"       {lap}: n={mm.sum()} dmed={np.median(corr[mm])-med:+.4f} "
                  f"vals={np.round(corr[mm]-med,3).tolist()}")
