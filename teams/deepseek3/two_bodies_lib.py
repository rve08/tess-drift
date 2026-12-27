"""Shared loaders and linear model builders for job 44."""
from __future__ import annotations

import csv
import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "new_hidden"
TWO = TEAM / "cache" / "two_bodies"
TREF = 1800.0
TICS = ["130734172", "380393525", "351246771"]


def kepler_E(M, e, niter=25):
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M) / (1 - e * np.cos(M) + 1e-300)
    for _ in range(niter):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    return E


def load_clock(tic, include_v=False, instrument=None, band=None, unwrapped=True):
    d = pd.read_csv(TEAM / "new_hidden_clock_oc_unwrapped.csv", dtype={"tic": str})
    g = d[d.tic == tic].copy()
    if instrument == "TESS":
        g = g[g.instrument == "TESS"]
    elif instrument == "ASASSN":
        g = g[g.instrument == "ASASSN"]
    elif not include_v:
        g = g[~((g.instrument == "ASASSN") & (g.band != "g"))]
    if band is not None:
        g = g[g.band == band]
    g = g.sort_values("t_centre").reset_index(drop=True)
    t = g.t_centre.to_numpy(float)
    y = g.delay_s.to_numpy(float)
    s = g.delay_err_s.to_numpy(float)
    ist = (g.instrument.to_numpy() == "TESS").astype(float)
    return t, y, s, ist, g


def load_rv(tic):
    d = pd.read_csv(CACHE / "gaia" / f"{tic}_RVS_SINGLE.csv")
    valid = d.rv_validity_flag.astype(str).str.lower().isin(["true", "1", "t"])
    rv = pd.to_numeric(d.radial_velocity, errors="coerce")
    er = pd.to_numeric(d.radial_velocity_error, errors="coerce")
    m = valid & np.isfinite(rv) & np.isfinite(er) & (er > 0)
    q = d[m].copy()
    t = q.obs_time_rv.to_numpy(float) - 1802.5
    v = rv[m].to_numpy(float)
    s = np.maximum(er[m].to_numpy(float), 0.1)
    o = np.argsort(t)
    return t[o], v[o], s[o]


def _arr(s):
    return [x.strip() for x in s.strip().strip("()[]{}").split(",")]


def _farr(s):
    return np.array([float(x) if x.lower() not in ("", "nan", "null") else np.nan for x in _arr(s)])


def load_astrometry(tic):
    path = TWO / "gaia" / f"{tic}_ASTROMETRY.csv"
    rows = []
    skipped = []
    with open(path, newline="", encoding="utf-8") as fh:
        for i, r in enumerate(csv.DictReader(fh)):
            try:
                psi = _farr(r["scan_pos_angle"])
                w = _farr(r["centroid_pos_al"])
                e = _farr(r["centroid_pos_error_al"])
                u = np.array([x.strip().lower() in ("true", "1", "t") for x in _arr(r["used_by_agis_al"])])
                tt = np.array([int(x) for x in _arr(r["obs_time_tcb"])], float)
                pf = float(r["parallax_factor_al"])
            except Exception as exc:
                skipped.append((i, repr(exc)[:80]))
                continue
            ex = float(r["agis_source_excess_noise"]) if r["agis_source_excess_noise"].strip() else 0.0
            if not np.isfinite(pf):
                skipped.append((i, "bad pf"))
                continue
            k = [j for j in range(1, 10)
                 if u[j] and np.isfinite(psi[j]) and np.isfinite(w[j]) and np.isfinite(e[j])
                 and e[j] > 0 and abs(w[j]) < 100]
            if len(k) < 3:
                skipped.append((i, f"{len(k)} CCDs"))
                continue
            sig = np.sqrt(e[k] ** 2 + ex ** 2)
            wt = 1 / sig**2
            wm = float(np.sum(w[k] * wt) / np.sum(wt))
            chi = float(np.sum(((w[k] - wm) / sig) ** 2))
            sm = float(np.sqrt(1 / np.sum(wt)))
            if len(k) > 1 and chi > len(k) - 1:
                sm *= np.sqrt(chi / (len(k) - 1))
            t = float(np.mean(tt[k]) / 86400e9 - 1802.5 + float(r["obs_time_bary_corr"]) / 86400e9)
            rows.append(dict(row=i, t=t, psi=float(np.mean(psi[k])), w=wm, sig=sm,
                             pf=pf, nccd=len(k), chi2_ccd=chi, multipeak="t" in r["multipeak"].lower()))
    return pd.DataFrame(rows).sort_values("t").reset_index(drop=True), skipped


def astro_null(t, psi_deg, pf):
    tmid = np.mean(t)
    y = (t - tmid) / 365.25
    s, c = np.sin(np.radians(psi_deg)), np.cos(np.radians(psi_deg))
    return np.column_stack([s, c, pf, y * s, y * c])


def basis_clock(t, P, e, phi):
    E = kepler_E(2 * np.pi * (t - TREF) / P + phi, e)
    return np.column_stack([np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)])


def basis_rv(t, P, e, phi):
    E = kepler_E(2 * np.pi * (t - TREF) / P + phi, e)
    den = 1 - e * np.cos(E)
    return np.column_stack([np.cos(E) / den, np.sin(E) / den])


def basis_astro(t, psi_deg, P, e, phi):
    E = kepler_E(2 * np.pi * (t - TREF) / P + phi, e)
    x = np.cos(E) - e
    y = np.sqrt(1 - e * e) * np.sin(E)
    s, c = np.sin(np.radians(psi_deg)), np.cos(np.radians(psi_deg))
    return np.column_stack([x * s, x * c, y * s, y * c])


def inner_cols(t, tic, K):
    targets = pd.read_csv(CACHE / "targets.csv", dtype={"ID": str})
    pin = float(targets.loc[targets.ID == tic, "P_in"].iloc[0])
    cols = []
    for k in range(1, K + 1):
        a = 2 * np.pi * k * t / pin
        cols += [np.cos(a), np.sin(a)]
    return np.column_stack(cols)


def wls(D, y, sig):
    A = D / sig[:, None]
    q = np.linalg.lstsq(A, y / sig, rcond=None)[0]
    r = (y - D @ q) / sig
    return float(r @ r), q, r
