"""58-ds2-a: find the inner pair period from TESS, build a phase template, subtract it."""
from __future__ import annotations

import numpy as np
import pandas as pd

import triple_lib as tl

THRESH = {"421256472": 0.985, "270848701": 0.96, "353151196": 0.90}
P0 = {"421256472": 2.324, "270848701": 0.90854, "353151196": 2.775323}


def clusters(t, y, thr):
    m = y < thr
    tt, yy = t[m], y[m]
    if len(tt) == 0:
        return []
    cuts = np.where(np.diff(tt) > 0.05)[0] + 1
    out = []
    for g in np.split(np.arange(len(tt)), cuts):
        if len(g) < 3:
            continue
        # centre = time of minimum flux (parabolic-ish: weighted mean of deepest points)
        ymin = yy[g].min()
        deep = g[yy[g] < ymin + 0.3 * (1 - ymin)]
        tc = np.mean(tt[deep])
        out.append((tc, 1 - ymin, len(g), tt[g[0]], tt[g[-1]]))
    return out


allrows = []
for tic in ["421256472", "270848701", "353151196"]:
    rs = tl.primary(tic)
    ev = []
    for r in rs:
        for tc, dep, n, a, b in clusters(r["t"], r["y"], THRESH[tic]):
            ev.append(dict(tic=tic, sector=r["sector"], prov=r["prov"], t=tc, depth=dep,
                           n=n, a=a, b=b))
    e = pd.DataFrame(ev).sort_values("t")
    print("\n==========", tic, "events", len(e))
    # fit linear ephemeris: t = T0 + n P.  Use nearest-integer cycles from P0.
    t = e.t.values
    n = np.round((t - t[0]) / P0[tic]).astype(int)
    # robust: fit, then re-round
    for _ in range(5):
        A = np.vstack([np.ones_like(n), n]).T
        coef, *_ = np.linalg.lstsq(A, t, rcond=None)
        T0, P = coef
        n = np.round((t - T0) / P).astype(int)
    resid = t - (T0 + n * P)
    print(f"P={P:.7f} d  T0={T0:.5f} BTJD  rms={resid.std()*86400:.1f} s  max|res|={np.abs(resid).max()*86400:.1f} s")
    e["cycle"] = n
    e["resid_s"] = resid * 86400
    print(e.groupby("sector").resid_s.agg(["count", "mean", "std"]).round(1).to_string())
    allrows.append(e)
    # per-sector period check
    for sec, g in e.groupby("sector"):
        if len(g) >= 4:
            nn = g.cycle.values
            A = np.vstack([np.ones_like(nn), nn]).T
            c, *_ = np.linalg.lstsq(A, g.t.values, rcond=None)
            print(f"   s{sec}: P={c[1]:.7f} T0={c[0]:.4f}")

ev = pd.concat(allrows)
ev.to_csv(tl.OUT / "pair_eclipse_times.csv", index=False)

# ---------- templates and residuals ----------
for tic in ["421256472", "270848701", "353151196"]:
    e = ev[ev.tic == tic]
    n = e.cycle.values
    A = np.vstack([np.ones_like(n), n]).T
    coef, *_ = np.linalg.lstsq(A, e.t.values, rcond=None)
    T0, P = coef
    rs = tl.primary(tic)
    # phase template: 400 bins over the full period, median in each bin from all sectors
    nb = 400
    ph_all, y_all = [], []
    for r in rs:
        ph = ((r["t"] - T0) / P) % 1.0
        ph_all.append(ph)
        y_all.append(r["y"])
    ph_all = np.concatenate(ph_all)
    y_all = np.concatenate(y_all)
    bi = np.minimum((ph_all * nb).astype(int), nb - 1)
    prof = np.array([np.median(y_all[bi == i]) if (bi == i).sum() > 5 else np.nan for i in range(nb)])
    # fill nan by interpolation
    good = np.isfinite(prof)
    prof = np.interp(np.arange(nb), np.arange(nb)[good], prof[good])
    # smooth slightly (3-bin)
    prof_s = np.convolve(np.r_[prof[-1], prof, prof[0]], [0.25, 0.5, 0.25], mode="valid")
    np.save(tl.OUT / f"template_{tic}.npy", prof_s)
    with open(tl.OUT / f"ephem_{tic}.txt", "w") as fh:
        fh.write(f"{T0:.6f} {P:.8f}\n")
    print(f"\n{tic}: template saved; P={P:.7f} T0={T0:.5f}; min depth={1-prof_s.min():.4f}")
    # residuals per sector
    for r in rs:
        ph = ((r["t"] - T0) / P) % 1.0
        idx = np.minimum((ph * nb).astype(int), nb - 1)
        res = r["y"] / prof_s[idx] - 1.0
        r["res"] = res
        print(f"   s{r['sector']:3d} {r['prov']:10s} resid std={res.std():.5f} "
              f"p0.1={np.percentile(res,0.1):.4f} min={res.min():.4f}")
    np.savez(tl.OUT / f"resid_{tic}.npz",
             **{f"s{r['sector']}_{r['prov']}_t": r["t"] for r in rs},
             **{f"s{r['sector']}_{r['prov']}_res": r["res"] for r in rs})
