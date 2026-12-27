"""58-ds2-a: ASAS-SN light curves folded on the Gaia outer lap (conjunction test)."""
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
    tgaia = tb + 1802.5
    M = 2 * np.pi * ((tgaia - Tp) / P)
    E = M.copy()
    for _ in range(40):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    u = np.degrees((nu + np.radians(om_deg)) % (2 * np.pi))
    return u


def inner_template(tic, T0, P, nb=400):
    t = np.concatenate([r["t"] for r in tl.primary(tic)])
    y = np.concatenate([r["y"] for r in tl.primary(tic)])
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
    f = tl.OUT / "asassn" / f"lc_{tic}.csv"
    lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
    hdr = [i for i, l in enumerate(lines) if not l.startswith("#")][0]
    d = pd.read_csv(f, skiprows=hdr)
    m = (d.quality == 0) & (d.detected == 1) & np.isfinite(d.mag) & (d.mag > 5) & \
        (d.mag < 20) & (d.mag_err > 0) & (d.mag_err < 0.5)
    d = d[m].copy()
    tb = d.bjd.values - 2457000.0
    u = u_of_btjd(tb, o["P"], o["e"], o["om"], o["Tp"])
    du = (u + 90) % 180 - 90
    prof = inner_template(tic, o["T0i"], o["Pi"])
    ph = ((tb - o["T0i"]) / o["Pi"]) % 1.0
    tpl = prof[np.minimum((ph * len(prof)).astype(int), len(prof) - 1)]
    mag_corr = d.mag.values + 2.5 * np.log10(tpl)
    med = np.median(mag_corr)
    mad = 1.4826 * np.median(np.abs(mag_corr - med))
    print(f"\n===== {tic}: total {len(d)} good points, t=[{tb.min():.1f},{tb.max():.1f}], "
          f"median_corr={med:.4f} MAD={mad:.4f}, bands={d.band.value_counts().to_dict()}")
    print(f"  |du|<5: {np.sum(np.abs(du)<5)}, <10: {np.sum(np.abs(du)<10)}, <20: {np.sum(np.abs(du)<20)}")
    for band in sorted(d.band.unique()):
        mb = d.band.values == band
        mc = mag_corr[mb]; madb = 1.4826 * np.median(np.abs(mc - np.median(mc)))
        print(f"  band {band}: n={mb.sum()}, med={np.median(mc):.4f}, MAD={madb:.4f}")
        for a, b in [(-90, -30), (-30, -10), (-10, 10), (10, 30), (30, 90)]:
            mm = mb & (du >= a) & (du < b)
            if mm.sum():
                print(f"     du [{a:+3d},{b:+3d}) n={mm.sum():4d} med={np.median(mag_corr[mm]):.4f} "
                      f"max={mag_corr[mm].max():.4f}")
    # faintest points near conjunction
    print("  points with |du|<15 and mag_corr > med+3MAD:")
    mm = (np.abs(du) < 15) & (mag_corr > med + 3 * mad)
    for i in np.where(mm)[0]:
        print(f"     t={tb[i]:.3f} u={u[i]:7.1f} du={du[i]:6.1f} band={d.band.values[i]} "
              f"mag={d.mag.values[i]:.4f} tpl={tpl[i]:.3f} corr={mag_corr[i]:.4f} err={d.mag_err.values[i]:.4f}")
    # deepest points overall
    idx = np.argsort(mag_corr)[::-1][:10]
    print("  10 faintest corrected:", ", ".join(f"t={tb[i]:.2f} du={du[i]:.0f} {d.band.values[i]} "
                                                f"corr={mag_corr[i]:.2f}" for i in idx))
    dd = d.copy()
    dd["btjd"] = tb
    dd["u"] = u
    dd["du"] = du
    dd["tpl"] = tpl
    dd["mag_corr"] = mag_corr
    dd.to_csv(tl.OUT / f"asassn_corr_{tic}.csv", index=False)
