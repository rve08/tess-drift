"""51-ds3-a follow-up: TESS eclipse-clock measurement for the best five.

For each TESS sector: normalise the light curve, fold at the Gaia EB frequency,
build a common phase-binned template iteratively, and fit one phase shift per
sector.  Then compare the per-sector O-C (seconds) with the light-time prediction
of the Gaia VIMO orbit (a_V sin i / c; Keplerian z(t)).
"""
from __future__ import annotations

import glob
import json
import os
import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import brentq

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "right_measure_194" / "followup"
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
    d = pd.concat(rows, ignore_index=True)
    # normalise each sector by its median; clip negatives/garbage
    d = d[np.isfinite(d.f) & (d.f > 0)].copy()
    for s, g in d.groupby("sector"):
        med = np.median(g.f)
        d.loc[g.index, "fn"] = g.f / med
    d = d[np.isfinite(d.fn)].copy()
    return d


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
    # light smoothing of empty/single bins: if a bin is missing fill by periodic interp
    if len(x) < n:
        xf = np.arange(n) + 0.5
        # cyclic nearest fill
        yf = np.interp(xf, np.r_[x - 1, x, x + 1], np.r_[y, y, y])
        x = xf / n
        y = yf
    return x, y


def eval_template(x, y, ph):
    """periodic linear interpolation; x sorted in (0,1)"""
    return np.interp(ph % 1.0, np.r_[x - 1, x, x + 1], np.r_[y, y, y])


def fit_star(tic, freq, orbit, max_iter=12):
    d = load_tess(tic)
    d["phase"] = ((d.t - float(orbit["t_ref_phase0"])) * freq) % 1.0
    d = d.sort_values("t").reset_index(drop=True)
    sectors = sorted(d.sector.unique())
    secs = {}
    for s, g in d.groupby("sector"):
        ph = g.phase.to_numpy()
        b = bin_phase(ph, g.fn.to_numpy())
        # centers of bins in global phase grid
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
            dd = grid[int(np.argmin(loss))]
            new[s] = float(dd)
        # centre the mean shift
        arr = np.array([new[s] for s in sectors])
        # unwrap relative changes: new is absolute total shift relative to template
        mean = np.mean(arr)
        for s in sectors:
            new[s] -= mean
        delta_change = max(abs(new[s] - shifts[s]) for s in sectors)
        shifts = new
        if delta_change < 2e-5:
            break
    # final template and per-sector uncertainty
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
        # Δχ² = red (i.e. 1σ when reduced chi2=1)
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
                         # positive delta_phase puts the sector earlier; define
                         # O-C = -(delta_phase)/freq in seconds so a late eclipse
                         # is positive (checked against job 46's TESS O-C).
                         delta_phase=dmin, oc_s=-dmin / freq * SEC_PER_DAY,
                         oc_err_s=sig_d / freq * SEC_PER_DAY, shift_searched=shifts[s],
                         red_chi2=red))
    oc = pd.DataFrame(rows).sort_values("tmid")
    return oc, dict(tic=tic, n_sectors=int(d.nunique() if False else d.sector.nunique()),
                    n_points=int(len(d)), niters=it + 1, freq=freq, period=1.0 / freq,
                    sectors=sectors)


def kepler_g(t, P, e, tp, omega_deg, incl_deg):
    """Return (r/a)*sin(nu+omega) (dimensionless, in [-1,1])."""
    M = 2 * np.pi * (t - tp) / P
    E = M.copy()
    for _ in range(30):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-13:
            break
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = 1 - e * np.cos(E)
    return r * np.sin(nu + np.radians(omega_deg)) * np.sin(np.radians(incl_deg))


def main():
    res = pd.read_csv(TEAM / "right_measure_194.csv", dtype={"source_id": str}).head(5)
    eb = pd.read_csv(TEAM / "cache" / "right_measure_194" / "vari_eclipsing_binary_all.csv",
                     dtype={"source_id": str}).set_index("source_id")
    orb = pd.read_csv(TEAM.parent / "deepseek" / "cache" / "gaia_194" / "vimo_orbits.csv",
                      dtype={"source_id": str}).set_index("source_id")
    ticmap = pd.read_csv(D / "top5_tic.csv", dtype={"source_id": str})
    all_oc = []
    summary = {}
    for _, r in res.iterrows():
        sid = r.source_id
        ticid = ticmap[ticmap.source_id == sid].iloc[0]
        tic = str(int(ticid["ID"]))
        if not glob.glob(str(D / f"tess_{tic}" / "*.npz")):
            print("NO TESS for", sid, tic, flush=True)
            summary[sid] = dict(tic=tic, source_id=sid, error="no TESS SPOC/TESS-SPOC/QLP light curve")
            continue
        g = eb.loc[sid]
        o = orb.loc[sid]
        freq = float(g.frequency)
        # phase zero for folding: Gaia vari_eclipsing_binary reference_time
        orb_rec = dict(t_ref_phase0=float(g.reference_time))
        oc, info = fit_star(tic, freq, orb_rec)
        if len(oc) == 0:
            summary[sid] = dict(tic=tic, source_id=sid, error="no timed sectors", **info)
            continue
        oc["source_id"] = sid
        oc["tic"] = tic
        all_oc.append(oc)
        # light-time model
        P = float(o.period)
        e = float(o.eccentricity)
        tp = 936.875 + float(o.t_periastron)
        omega = float(o.arg_periastron)
        inc = float(o.inclination)
        aAU = float(o.semi_major_axis) / float(r.plx_c)
        K = K0 * aAU * np.sin(np.radians(inc))
        tmid = oc.tmid.to_numpy()
        gg = kepler_g(tmid, P, e, tp, omega, inc)
        y = oc.oc_s.to_numpy()
        sig = np.maximum(oc.oc_err_s.to_numpy(), 1e-3)
        W = 1 / sig ** 2
        # model 0: constant only
        c0 = np.sum(W * y) / np.sum(W)
        chi0 = float(np.sum(W * (y - c0) ** 2))
        # model 1: c + s*K*g
        X = np.column_stack([np.ones_like(tmid), K * gg])
        A = X.T @ (W[:, None] * X)
        b = X.T @ (W * y)
        par = np.linalg.solve(A, b)
        cov = np.linalg.inv(A)
        chi1 = float(np.sum(W * (y - X @ par) ** 2))
        tt = (tmid - tmid.mean()) / 365.25
        # quadratic time baseline, with and without the light-time term
        Xq = np.column_stack([np.ones_like(tmid), tt, tt ** 2])
        try:
            par_q = np.linalg.solve(Xq.T @ (W[:, None] * Xq), Xq.T @ (W * y))
            chi_q = float(np.sum(W * (y - Xq @ par_q) ** 2))
        except Exception:
            chi_q = np.nan
        X4 = np.column_stack([Xq, K * gg])
        try:
            par4 = np.linalg.solve(X4.T @ (W[:, None] * X4), X4.T @ (W * y))
            cov4 = np.linalg.inv(X4.T @ (W[:, None] * X4))
            chi4 = float(np.sum(W * (y - X4 @ par4) ** 2))
        except Exception:
            par4 = np.array([np.nan] * 4)
            cov4 = np.full((4, 4), np.nan)
            chi4 = np.nan
        # model 2: constant + linear time + s*K*g
        X2 = np.column_stack([np.ones_like(tmid), tt, K * gg])
        A2 = X2.T @ (W[:, None] * X2)
        try:
            par2 = np.linalg.solve(A2, X2.T @ (W * y))
            cov2 = np.linalg.inv(A2)
            chi2 = float(np.sum(W * (y - X2 @ par2) ** 2))
        except Exception:
            par2 = np.array([np.nan] * 3)
            cov2 = np.full((3, 3), np.nan)
            chi2 = np.nan
        # model 3: constant + linear only
        X3 = X2[:, :2]
        A3 = X3.T @ (W[:, None] * X3)
        try:
            par3 = np.linalg.solve(A3, X3.T @ (W * y))
            chi3 = float(np.sum(W * (y - X3 @ par3) ** 2))
        except Exception:
            chi3 = np.nan
        out = dict(
            tic=tic, source_id=sid, n_sectors=len(oc), n_points=info["n_points"],
            period=1.0 / freq, K_lt_s=K, P_out_d=P, e_out=e, incl=inc,
            oc_s=float(oc.oc_s.iloc[0]),
            chi2_const=chi0, chi2_const_scale=chi1,
            scale=float(par[1]), scale_err=float(np.sqrt(max(cov[1, 1], 0))),
            chi2_const_linear=chi3, chi2_const_linear_scale=chi2,
            chi2_quad=chi_q,
            chi2_quad_scale=chi4,
            scale_quad=float(par4[3]) if np.isfinite(par4[3]) else None,
            scale_quad_err=float(np.sqrt(max(cov4[3, 3], 0))) if np.isfinite(cov4[3, 3]) else None,
            red_chi2_quad=float(chi_q / max(1, len(oc) - 3)) if np.isfinite(chi_q) else None,
            red_chi2_quad_scale=float(chi4 / max(1, len(oc) - 4)) if np.isfinite(chi4) else None,
            scale_with_linear=float(par2[2]) if np.isfinite(par2[2]) else None,
            scale_with_linear_err=float(np.sqrt(cov2[2, 2])) if np.isfinite(cov2[2, 2]) else None,
            linear_s_per_year=float(par2[1]) if np.isfinite(par2[1]) else None,
            linear_only_s_per_year=float(par3[1]) if np.isfinite(par3[1]) else None,
            reduced_chi2_scale=float(chi1 / max(1, len(oc) - 2)),
            reduced_chi2_const=float(chi0 / max(1, len(oc) - 1)),
        )
        summary[sid] = out
        print(json.dumps(out, indent=1), flush=True)
        print(oc[["sector", "tmid", "npts", "exptime", "oc_s", "oc_err_s", "red_chi2"]].to_string(index=False), flush=True)
        pd.DataFrame([out]).to_csv(TEAM / f"right_followup_tess_timing_bar_{sid}.csv", index=False)
        (TEAM / "right_followup_tess_timing.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")

    if all_oc:
        pd.concat(all_oc, ignore_index=True).to_csv(TEAM / "right_followup_tess_oc.csv", index=False)
    (TEAM / "right_followup_tess_timing.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print("done", len(summary), flush=True)


if __name__ == "__main__":
    main()
