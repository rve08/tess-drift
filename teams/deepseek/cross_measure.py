"""Measure primary-eclipse depth and FWHM per TESS sector for job 3-cross-377278259.

Implements the pre-written rule in rule_cross_377278259.md.  Reads the
already-downloaded SPOC 120-s light curves for the target and prefixed
controls, fits each individual primary eclipse with a generalised Gaussian
eclipse on a quadratic local baseline, and bootstraps single eclipses to get
a per-sector mean and error.
"""
from __future__ import annotations

import argparse
import pathlib
import time

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares


TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "cross_377278259"
FILES = CACHE / "files.csv"
OUT = TEAM / "cross_377278259_measurements"


def load_meta():
    rows = []
    for _, r in pd.read_csv(FILES).iterrows():
        with fits.open(r.path) as h:
            h0, h1 = h[0].header, h[1].header
            rows.append(dict(
                tic=int(r.tic), sector=int(r.sector), path=r.path,
                tmag=float(r.tmag), period_d=float(r.period_d),
                morph=float(r.morph), filename=r.filename,
                camera=h0.get("CAMERA"), ccd=h0.get("CCD"),
                crowdsap=h1.get("CROWDSAP"), flfrcsap=h1.get("FLFRCSAP"),
                tessmag=h0.get("TESSMAG"), teff=h0.get("TEFF"),
                exposure=h1.get("EXPOSURE"),
            ))
    return pd.DataFrame(rows)


def load_channel(path, flux_col, err_col):
    d = fits.getdata(path, 1)
    good = (
        (d["QUALITY"] == 0) & np.isfinite(d["TIME"])
        & np.isfinite(d[flux_col]) & (d[flux_col] > 0)
        & np.isfinite(d[err_col]) & (d[err_col] > 0)
    )
    t = np.asarray(d["TIME"][good], float)
    f = np.asarray(d[flux_col][good], float)
    e = np.asarray(d[err_col][good], float)
    med = float(np.median(f))
    return t, f / med, e / med


def folded_profile(t, f, P, nb=2000):
    phase = (t / P) % 1.0
    edges = np.linspace(0, 1, nb + 1)
    idx = np.clip(np.searchsorted(edges, phase, side="right") - 1, 0, nb - 1)
    order = np.argsort(idx, kind="stable")
    si, sy = idx[order], f[order]
    starts = np.r_[0, np.flatnonzero(np.diff(si)) + 1]
    ends = np.r_[starts[1:], len(si)]
    med = np.full(nb, np.nan)
    for a, b in zip(starts, ends):
        med[int(si[a])] = float(np.median(sy[a:b]))
    ii = np.arange(nb)
    ok = np.isfinite(med)
    med = np.interp(ii, ii[ok], med[ok], period=nb)
    sm = gaussian_filter1d(med, 1.5, mode="wrap")
    return (edges[:-1] + edges[1:]) / 2.0, sm, med


def profile_properties(profile, center=None, search_phase=None):
    """Find a dip (or local dip nearest center) and estimate depth/HWHM."""
    ph, sm, med = profile
    nb = len(sm)
    baseline = float(np.median(sm))
    if center is None:
        k = int(np.argmin(sm))
    else:
        d = ((ph - center + 0.5) % 1.0) - 0.5
        m = np.abs(d) <= search_phase
        if not m.any():
            k = int(np.argmin(sm))
        else:
            k = int(np.where(m)[0][np.argmin(sm[m])])
    depth = baseline - float(sm[k])
    half = baseline - 0.5 * depth
    # Walk out from the minimum to the first half-depth crossing.
    steps = 0
    i = k
    while steps < nb and sm[i % nb] <= half:
        i -= 1
        steps += 1
    left = steps
    steps = 0
    i = k
    while steps < nb and sm[i % nb] <= half:
        i += 1
        steps += 1
    right = steps
    hwhm_phase = 0.5 * (left + right) / nb
    return dict(k=k, phi=float(ph[k]), h_phase=float(hwhm_phase),
                depth=float(depth), baseline=baseline)


def fit_eclipse(t, f, t_pred, W, h0, P, dtmax):
    m = np.abs(t - t_pred) <= W
    tt, ff = t[m], f[m]
    npts = len(tt)
    core = np.sum(np.abs(tt - t_pred) <= h0 * 1.5)
    if npts < 50 or core < 10:
        return dict(ok=False, reason=f"too few points n={npts}, core={core}")
    x = (tt - t_pred) / W
    base_out = ff[np.abs(tt - t_pred) > 1.5 * h0]
    b0 = float(np.median(base_out)) if len(base_out) >= 5 else 1.0
    d0 = max(0.002, b0 - float(np.min(ff)))
    hmax = 0.5 * W
    h_init = min(max(h0, 0.006), hmax * 0.8)
    D0 = min(max(d0, 0.003), 0.5)
    # Parameters: tc, logD, logh, logn, c0, c1, c2
    p0 = np.array([t_pred, math.log(D0), math.log(h_init), math.log(2.0),
                   b0, 0.0, 0.0])
    lo = np.array([t_pred - dtmax, math.log(1e-4), math.log(0.004),
                   math.log(1.0), 0.0, -1.0, -1.0])
    hi = np.array([t_pred + dtmax, math.log(0.6), math.log(hmax),
                   math.log(20.0), 2.0, 1.0, 1.0])
    if h_init <= 0.004:
        h_init = 0.008
        p0[2] = math.log(h_init)
    if hmax <= 0.004:
        return dict(ok=False, reason="window too narrow")

    def resid(p):
        tc, logD, logh, logn, c0, c1, c2 = p
        D, h, n = math.exp(logD), math.exp(logh), math.exp(logn)
        z = np.abs((tt - tc) / h)
        with np.errstate(over="ignore", under="ignore", invalid="ignore"):
            shape = np.exp(-math.log(2.0) * np.power(z, n))
        shape = np.where(np.isfinite(shape), shape, 0.0)
        return c0 + c1 * x + c2 * x * x - D * shape - ff

    try:
        res = least_squares(resid, p0, bounds=(lo, hi), max_nfev=250,
                            xtol=1e-10, ftol=1e-10, gtol=1e-10)
    except Exception as e:
        return dict(ok=False, reason=f"least_squares exception {e}")
    tc, logD, logh, logn, c0, c1, c2 = res.x
    D, h, n = math.exp(logD), math.exp(logh), math.exp(logn)
    ok = bool(np.isfinite(D) and np.isfinite(h) and D > 0 and h > 0)
    reason = ""
    # Reject an optimum pinned on the allowed centre/width boundaries unless
    # it converged to a physically interior solution.
    if not res.success:
        reason = f"optimizer success=False ({res.message})"
        ok = False
    if abs(tc - t_pred) > 0.985 * dtmax:
        reason = "centre pinned at search boundary"
        ok = False
    if h >= hmax * 0.985 or h <= 0.00401:
        reason = "width pinned at boundary"
        ok = False
    chi2red = float(np.sum(res.fun ** 2) / max(1, npts - 7))
    rms = float(np.sqrt(np.mean(res.fun ** 2)))
    return dict(
        ok=ok, reason=reason, tc=float(tc), D=float(D), h_days=float(h),
        dur_h=float(2 * h * 24.0), n_exp=float(n), c0=float(c0),
        c1=float(c1), c2=float(c2), npts=int(npts), core=int(core),
        chi2red=chi2red, rms=rms, nfev=int(res.nfev),
        success=bool(res.success),
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tics", default=None)
    ap.add_argument("--boot", type=int, default=2000)
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    meta = load_meta()
    if args.tics:
        meta = meta[meta.tic.isin([int(x) for x in args.tics.split(",")])]
    target = 377278259
    # target's supplied ephemeris (we still locate each sector's eclipse locally)
    P_override = {target: 2.5221279}
    all_eclipse_rows = []
    t_start = time.monotonic()
    for tic, gm in meta.groupby("tic", sort=True):
        tic = int(tic)
        P = P_override.get(tic, float(gm.iloc[0].period_d))
        # Load PDCSAP for all sectors of this star first (needed for global profile).
        datasets = {}
        for _, row in gm.sort_values("sector").iterrows():
            s = int(row.sector)
            t, fpdc, epdc = load_channel(row.path, "PDCSAP_FLUX", "PDCSAP_FLUX_ERR")
            ts, fsap, esap = load_channel(row.path, "SAP_FLUX", "SAP_FLUX_ERR")
            datasets[s] = dict(row=row, t_pdc=t, f_pdc=fpdc, e_pdc=epdc,
                               t_sap=ts, f_sap=fsap, e_sap=esap)
        # Global PDCSAP folded profile to identify the primary eclipse phase.
        tt_all = np.concatenate([datasets[s]["t_pdc"] for s in datasets])
        ff_all = np.concatenate([datasets[s]["f_pdc"] for s in datasets])
        prof_g = folded_profile(tt_all, ff_all, P)
        gp = profile_properties(prof_g)
        phi_g = gp["phi"]
        h_glob = gp["h_phase"] * P
        print(f"tic {tic} P={P:.8f} global phi={phi_g:.5f} "
              f"depth~{gp['depth']:.4f} hwhm~{h_glob*24:.3f}h", flush=True)
        # per-sector local profile near the global primary phase
        for s in sorted(datasets):
            ds = datasets[s]
            for channel, tkey, fkey in [
                ("pdcsap", "t_pdc", "f_pdc"), ("sap", "t_sap", "f_sap")
            ]:
                t = ds[tkey]
                f = ds[fkey]
                if channel == "pdcsap":
                    prof = prof_g if False else folded_profile(t, f, P)
                else:
                    prof = folded_profile(t, f, P)
                # Per the rule, the primary phase of each sector is the
                # deepest dip in that sector's own folded PDCSAP profile.
                # (The global fold is only a fallback width estimate; it can
                # smear when the catalogue period has small phase drift.)
                pp = profile_properties(prof)
                phi_s = pp["phi"]
                h_loc = pp["h_phase"] * P
                h0 = h_loc if (np.isfinite(h_loc) and 0.003 < h_loc < 0.25) else h_glob
                W = float(max(0.12, 3.5 * h0))
                W = min(W, 0.25 * P)
                dtmax = float(min(0.08, 0.03 * P))
                # all eclipses predicted from this sector's local phase
                nmin = int(np.floor(t.min() / P - phi_s)) - 1
                nmax = int(np.ceil(t.max() / P - phi_s)) + 1
                idx = 0
                for n in range(nmin, nmax + 1):
                    tp = P * (n + phi_s)
                    if tp - W < t.min() or tp + W > t.max():
                        continue
                    fit = fit_eclipse(t, f, tp, W, h0, P, dtmax)
                    idx += 1
                    row = dict(
                        tic=tic, sector=s, channel=channel, eclipse=idx,
                        period_used=P, t_pred=tp, W_d=W, h_init_d=h0,
                        phi_sector=phi_s, n_index=n,
                        camera=ds["row"].camera, ccd=ds["row"].ccd,
                        crowdsap=ds["row"].crowdsap,
                        crowd_source=("PDCSAP" if channel == "pdcsap" else "SAP"),
                    )
                    row.update({k: v for k, v in fit.items() if k != "reason"})
                    row["reason"] = fit.get("reason", "")
                    all_eclipse_rows.append(row)
            print(f"  tic {tic} sector {s}: phi={phi_s:.5f} "
                  f"h0={h0*24:.3f}h W={W:.4f}d", flush=True)
        # checkpoint after each star
        pd.DataFrame(all_eclipse_rows).to_csv(OUT / "eclipses_partial.csv", index=False)
        print(f"  completed tic {tic}; rows so far {len(all_eclipse_rows)} "
              f"elapsed {time.monotonic()-t_start:.0f}s", flush=True)
    ec = pd.DataFrame(all_eclipse_rows)
    ec.to_csv(OUT / "eclipses.csv", index=False)
    valid = ec[ec["ok"] == True].copy()
    # Aggregate per sector/channel with bootstrap over single eclipses.
    sec_rows = []
    rng = np.random.default_rng(20261225)
    for (tic, sector, channel), g in valid.groupby(["tic", "sector", "channel"]):
        n = len(g)
        if n < 2:
            continue
        D = g.D.to_numpy(float)
        dur = g.dur_h.to_numpy(float)
        B = args.boot
        boots_D = np.empty(B); boots_dur = np.empty(B)
        for b in range(B):
            ix = rng.integers(0, n, n)
            boots_D[b] = D[ix].mean(); boots_dur[b] = dur[ix].mean()
        row0 = g.iloc[0]
        sec_rows.append(dict(
            tic=int(tic), sector=int(sector), channel=channel,
            n_eclipses=n, depth=float(D.mean()), depth_err=float(boots_D.std(ddof=1)),
            dur_h=float(dur.mean()), dur_err_h=float(boots_dur.std(ddof=1)),
            depth_boot=boots_D, dur_boot=boots_dur,
            tmid=float(g.tc.mean()), camera=row0.camera, ccd=row0.ccd,
            crowdsap=row0.crowdsap,
            crowd_min=float(g.crowdsap.min()), crowd_max=float(g.crowdsap.max()),
            depth_med=float(np.median(D)), dur_med_h=float(np.median(dur)),
            D_min=float(D.min()), D_max=float(D.max()),
            dur_min=float(dur.min()), dur_max=float(dur.max()),
        ))
    # save bootstrap arrays separately
    boot_arrays = {}
    for r in sec_rows:
        key = f"{r['tic']}_{r['sector']}_{r['channel']}"
        boot_arrays[key + "_depth"] = r["depth_boot"]
        boot_arrays[key + "_dur"] = r["dur_boot"]
    np.savez_compressed(OUT / "bootstrap_arrays.npz", **boot_arrays)
    out = pd.DataFrame([{k: v for k, v in r.items() if not k.endswith("_boot")}
                        for r in sec_rows])
    out.to_csv(OUT / "sectors.csv", index=False)
    print("WROTE", OUT / "eclipses.csv", "valid", int(valid.shape[0]),
          "of", len(ec), "eclipses;", len(out), "sector rows")
    print(out.to_string(index=False))


import math

if __name__ == "__main__":
    main()
