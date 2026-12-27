"""58-ds2-a: Gaia epoch photometry (single brightness) vs outer-orbit conjunction phase."""
from __future__ import annotations

import numpy as np
import pandas as pd

import triple_lib as tl

ORB = {"421256472": (77.69206421205187, 0.2771307596891657, 189.96243592792752, -33.240053068577694, 1630.90650, 2.32455533),
       "270848701": (42.96334810158679, 0.05765830003508687, 280.90895981257904, -6.300131195544876, 1551.81068, 0.45415990),
       "353151196": (133.2521245622329, 0.08053036567329318, 189.8045349203492, 19.366149328839583, 1683.87546, 2.77532231)}


def u_of_gaia(tgaia, P, e, om_deg, Tp):
    M = 2 * np.pi * ((tgaia - Tp) / P)
    E = M.copy()
    for _ in range(40):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return np.degrees(np.arctan2(np.sin(nu + np.radians(om_deg)),
                                 np.cos(nu + np.radians(om_deg))))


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


rows = []
for tic, (P, e, om, Tp, T0i, Pi) in ORB.items():
    d = pd.read_csv(tl.OUT / "gaia_epoch" / f"{tic}.csv")
    prof = inner_template(tic, T0i, Pi)
    nb = len(prof)
    tgaia = d.g_obs_time.values
    u = u_of_gaia(tgaia, P, e, om, Tp)
    # signed distance to nearest multiple of 180 deg
    du = (u + 90) % 180 - 90
    ph = ((tgaia - 1802.5 - T0i) / Pi) % 1.0
    idx = np.minimum((ph * nb).astype(int), nb - 1)
    tpl = prof[idx]
    g_corr = d.g_mag.values + 2.5 * np.log10(tpl)
    print(f"\n===== {tic}: n={len(d)} |u| phase distance: "
          f"within10deg={np.sum(np.abs(du)<10)}, 20={np.sum(np.abs(du)<20)}, 30={np.sum(np.abs(du)<30)}, "
          f"45={np.sum(np.abs(du)<45)}")
    print(f"  inner template at visits: min={tpl.min():.3f} med={np.median(tpl):.3f}; "
          f"g_mag raw std={d.g_mag.std():.4f} corrected std={np.std(g_corr):.4f}")
    for k in [10, 20, 30, 45]:
        m = np.abs(du) < k
        if m.sum():
            f = g_corr[m]
            print(f"  |du|<{k:2d} deg: n={m.sum():2d} median={np.median(f):.5f} "
                  f"max={f.max():.5f} mean={f.mean():.5f}")
    weak = g_corr > np.median(g_corr) + 3 * 1.4826 * np.median(np.abs(g_corr - np.median(g_corr)))
    print("  faint visits (corrected > med+3 MAD):")
    for i in np.where(weak)[0]:
        print(f"    t_btjd={tgaia[i]-1802.5:.3f} u={u[i]:7.1f} du={du[i]:6.1f} g_mag={d.g_mag.values[i]:.4f} "
              f"tpl={tpl[i]:.3f} g_corr={g_corr[i]:.4f} g_err={d.g_flux_error.values[i]/d.g_flux.values[i]*1.0857:.4f}")
    # per-bin outer-phase: median corrected mag
    for a in range(-90, 90, 15):
        m = (du >= a) & (du < a + 15)
        if m.sum():
            print(f"   du [{a:+3d},{a+15:+3d}) n={m.sum():2d} med_corr={np.median(g_corr[m]):.5f}")
    dd = d.copy()
    dd["t_btjd"] = tgaia - 1802.5
    dd["u"] = u
    dd["du"] = du
    dd["tpl"] = tpl
    dd["g_corr"] = g_corr
    dd.to_csv(tl.OUT / f"gaia_epoch_corr_{tic}.csv", index=False)
    rows.append(dict(tic=tic, n=len(d), n_lt10=int((np.abs(du) < 10).sum()),
                     n_lt20=int((np.abs(du) < 20).sum()), n_lt30=int((np.abs(du) < 30).sum()),
                     std_raw=float(d.g_mag.std()), std_corr=float(np.std(g_corr))))
pd.DataFrame(rows).to_csv(tl.OUT / "gaia_epoch_summary.csv", index=False)
