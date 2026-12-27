"""54-ds3-a part 3b: TESS eclipse clock for the final stayers.

Same per-sector phase-shift construction as right_followup_tess_timing.py,
read from cache/the35/tess_<tic> (SPOC/TESS-SPOC PDCSAP quality 0 else QLP SAP).
Compares the O-C series with the VIMO outer-orbit light-time prediction
    model(t) = K0 * a_AU * (r/a) sin(nu+omega) sin i
and fits a quadratic time baseline plus a free scale A.
"""
from __future__ import annotations

import glob
import json
import os
import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "the35"
NB = 400
SEC_PER_DAY = 86400.0
K0 = 499.004783836  # light seconds per AU


def load_tess(tic):
    rows = []
    for p in sorted(glob.glob(str(D / f"tess_{tic}" / "*.npz"))):
        z = np.load(p)
        sec = int(os.path.splitext(os.path.basename(p))[0])
        rows.append(pd.DataFrame(dict(t=z["t"], f=z["f"], sector=sec,
                                      provenance=str(z["provenance"]),
                                      exptime=float(z["exptime"]))))
    if not rows:
        return None
    d = pd.concat(rows, ignore_index=True)
    d = d[np.isfinite(d.f) & (d.f > 0)].copy()
    for s, g in d.groupby("sector"):
        med = np.median(g.f)
        d.loc[g.index, "fn"] = g.f / med
    return d[np.isfinite(d.fn)].copy()


def bin_phase(ph, y, n=NB):
    idx = np.floor((ph % 1.0) * n).astype(int) % n
    df = pd.DataFrame(dict(i=idx, y=y))
    g = df.groupby("i").agg(med=("y", "median"), n=("y", "size"))
    return g


def build_template(d, shifts, n=NB):
    ph = ((d.phase.to_numpy() + d.sector.map(shifts).to_numpy(float)) % 1.0)
    g = bin_phase(ph, d.fn.to_numpy(), n)
    x = (g.index.to_numpy() + 0.5) / n
    y = g.med.to_numpy()
    if len(x) < n:
        xf = (np.arange(n) + 0.5) / n
        yf = np.interp(xf, np.r_[x - 1, x, x + 1], np.r_[y, y, y])
        x, y = xf, yf
    return x, y


def eval_template(x, y, ph):
    return np.interp(ph % 1.0, np.r_[x - 1, x, x + 1], np.r_[y, y, y])


def fit_star(tic, freq, ref, max_iter=12):
    d = load_tess(tic)
    if d is None:
        return None, dict(tic=tic, error="no TESS light curve")
    if d.sector.nunique() < 2:
        return None, dict(tic=tic, n_sectors=int(d.sector.nunique()),
                          error="fewer than 2 TESS sectors")
    d["phase"] = ((d.t - ref) * freq) % 1.0
    d = d.sort_values("t").reset_index(drop=True)
    sectors = sorted(d.sector.unique())
    secs = {}
    for s, g in d.groupby("sector"):
        ph = g.phase.to_numpy()
        b = bin_phase(ph, g.fn.to_numpy())
        secs[s] = dict(phc=(b.index.to_numpy() + 0.5) / NB, med=b.med.to_numpy(),
                       n=b.n.to_numpy(), tmid=float(np.median(g.t)),
                       exptime=float(g.exptime.iloc[0]), prov=str(g.provenance.iloc[0]),
                       npts=len(g))
    shifts = {s: 0.0 for s in sectors}
    for it in range(max_iter):
        x, y = build_template(d, shifts)
        new = {}
        for s in sectors:
            b = secs[s]
            ok = b["n"] >= 3
            if ok.sum() < 20:
                new[s] = shifts[s]
                continue
            grid = np.arange(-0.06, 0.06 + 1e-9, 0.0005)
            loss = np.empty(len(grid))
            for i, dd in enumerate(grid):
                loss[i] = np.sum((b["med"][ok] - eval_template(x, y, b["phc"][ok] + dd)) ** 2)
            new[s] = float(grid[int(np.argmin(loss))])
        arr = np.array([new[s] for s in sectors])
        mean = np.mean(arr)
        for s in sectors:
            new[s] -= mean
        delta_change = max(abs(new[s] - shifts[s]) for s in sectors)
        shifts = new
        if delta_change < 2e-5:
            break
    x, y = build_template(d, shifts)
    rows = []
    for s in sectors:
        b = secs[s]
        ok = b["n"] >= 3
        if ok.sum() < 20:
            continue
        grid = shifts[s] + np.arange(-0.01, 0.01 + 1e-9, 0.00002)
        loss = np.array([np.sum((b["med"][ok] - eval_template(x, y, b["phc"][ok] + dd)) ** 2)
                         for dd in grid])
        j = int(np.argmin(loss))
        dmin = float(grid[j])
        chi = float(loss[j])
        dof = max(1, int(ok.sum()) - 1)
        red = chi / dof
        target = chi + red
        i = j
        lo = dmin
        while i > 0 and loss[i] < target:
            i -= 1
        if i > 0:
            lo = grid[i] + (grid[i + 1] - grid[i]) * (target - loss[i]) / (loss[i + 1] - loss[i])
        i = j
        hi = dmin
        while i < len(grid) - 1 and loss[i] < target:
            i += 1
        if i < len(grid) - 1:
            hi = grid[i - 1] + (grid[i] - grid[i - 1]) * (target - loss[i - 1]) / (loss[i] - loss[i - 1])
        sig_d = max(dmin - lo, hi - dmin, 1e-6)
        rows.append(dict(sector=int(s), tmid=b["tmid"], exptime=b["exptime"],
                         provenance=b["prov"], npts=b["npts"], nbin=int(ok.sum()),
                         delta_phase=dmin,
                         oc_s=-dmin / freq * SEC_PER_DAY,
                         oc_err_s=sig_d / freq * SEC_PER_DAY,
                         shift_searched=shifts[s], red_chi2=red))
    oc = pd.DataFrame(rows).sort_values("tmid")
    return oc, dict(tic=tic, n_sectors=int(d.sector.nunique()),
                    n_points=int(len(d)), niters=it + 1, freq=freq,
                    period=1.0 / freq, sectors=sectors)


def los_g(t, P, e, tp, omega_deg, incl_deg):
    """(r/a) sin(nu+omega) sin i (dimensionless light-time curve)."""
    M = 2 * np.pi * (t - tp) / P
    M = np.mod(M, 2 * np.pi)
    E = M.copy()
    for _ in range(30):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-13:
            break
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = 1 - e * np.cos(E)
    return r * np.sin(nu + np.radians(omega_deg)) * np.sin(np.radians(incl_deg))


def fit_orbit(tmid, y, sig, P, e, tp, omega, incl, aAU):
    Klt = K0 * aAU
    gg = los_g(tmid, P, e, tp, omega, incl)
    tt = (tmid - tmid.mean()) / 365.25
    # use a quadratic baseline only when there are enough sectors; otherwise
    # the quadratic baseline plus the orbit amplitude would exhaust the dof.
    if len(tmid) >= 6:
        B = np.column_stack([np.ones(len(tmid)), tt, tt ** 2])
    else:
        B = np.column_stack([np.ones(len(tmid)), tt])
    W = 1 / sig ** 2
    chi_base = float(np.sum(W * (y - B @ np.linalg.lstsq(B * np.sqrt(W)[:, None], y * np.sqrt(W), rcond=None)[0]) ** 2))
    # simple linear baseline too
    B1 = B[:, :2]
    chi_lin = float(np.sum(W * (y - B1 @ np.linalg.lstsq(B1 * np.sqrt(W)[:, None], y * np.sqrt(W), rcond=None)[0]) ** 2))
    X = np.column_stack([B, Klt * gg])
    co = np.linalg.lstsq(X * np.sqrt(W)[:, None], y * np.sqrt(W), rcond=None)[0]
    chi_mod = float(np.sum(W * (y - X @ co) ** 2))
    cov = np.linalg.inv(X.T @ (W[:, None] * X))
    scale = float(co[-1])
    scale_err = float(np.sqrt(max(cov[-1, -1], 0)))
    return dict(chi2_quad=chi_base, chi2_lin=chi_lin, chi2_quad_scale=chi_mod,
                scale=scale, scale_err=scale_err,
                dchi2=chi_base - chi_mod, dbic=chi_base - chi_mod - 2 * np.log(len(tmid)),
                dof=max(1, len(tmid) - X.shape[1]),
                red_chi2_scale=chi_mod / max(1, len(tmid) - X.shape[1]))


def main():
    vet = pd.read_csv(TEAM / "the35_vet.csv", dtype={"source_id": str})
    stay = vet[vet.stay == True].sort_values("rank_right")
    r = pd.read_csv(TEAM / "right_measure_194.csv", dtype={"source_id": str}).set_index("source_id")
    r["plx_c"] = r.plx + r.plx_bias
    orb = pd.read_csv(TEAM.parent / "deepseek" / "cache" / "gaia_194" / "vimo_orbits.csv",
                      dtype={"source_id": str}).set_index("source_id")
    eb = pd.read_csv(TEAM / "cache" / "right_measure_194" / "vari_eclipsing_binary_all.csv",
                     dtype={"source_id": str}).set_index("source_id")
    out = []
    for _, q in stay.iterrows():
        sid, tic = q.source_id, str(int(q.tic))
        e = eb.loc[sid]
        oc, info = fit_star(tic, float(e.frequency), float(e.reference_time))
        if oc is None:
            print(sid, "TESS:", info, flush=True)
            res = dict(source_id=sid, rank_right=int(q.rank_right))
            res.update(info)
            out.append(res)
            continue
        oc["source_id"] = sid
        oc["tic"] = tic
        o = orb.loc[sid]
        aAU = float(o.semi_major_axis) / float(r.loc[sid].plx_c)
        res = fit_orbit(oc.tmid.to_numpy(float), oc.oc_s.to_numpy(float),
                        oc.oc_err_s.to_numpy(float),
                        float(o.period), float(o.eccentricity),
                        float(o.t_periastron) + 936.875,
                        float(o.arg_periastron), float(o.inclination), aAU)
        res.update(source_id=sid, rank_right=int(q.rank_right), **info)
        res["n_sectors"] = int(oc.shape[0])
        res["P_out_d"] = float(o.period)
        res["K_lt_s"] = K0 * aAU * np.sin(np.radians(float(o.inclination)))
        out.append(res)
        print(sid, "TESS sectors", oc.shape[0], res, flush=True)
        oc.to_csv(TEAM / f"the35_tess_oc_{sid}.csv", index=False)
        pd.DataFrame(out).to_csv(TEAM / "the35_tess_clock.csv", index=False)
    pd.DataFrame(out).to_csv(TEAM / "the35_tess_clock.csv", index=False)


if __name__ == "__main__":
    main()
