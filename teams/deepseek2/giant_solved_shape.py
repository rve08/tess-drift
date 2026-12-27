"""43-ds2-a: shape of the ASAS-SN fade of the giant C, lap by lap.

Pre-registered in RULE_giant_solved.md (sections 'Fade shape').
Writes giant_solved_shape.json and giant_solved_laps.csv.
"""
import json, pathlib
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "giant"
T = 1066.931585
P = 299.109647
W = 0.0594
RNG = np.random.default_rng(20261227)
NB = 1000

def load_band(band):
    d = pd.read_csv(OUT / "asassn_C.csv", comment="#", low_memory=False)
    z = d[(d.band == band) & (d.detected == 1) & np.isfinite(d.mag)].copy()
    z["t"] = z.bjd - 2457000.0
    return z.reset_index(drop=True)

def med_boot(x, rng=RNG, nb=NB):
    x = np.asarray(x, float)
    if len(x) == 0:
        return np.nan, np.nan
    idx = rng.integers(0, len(x), (nb, len(x)))
    med = np.median(x[idx], axis=1)
    return float(np.median(x)), float(np.std(med, ddof=1))

def depth_boot(t, m, ph, c=0.0, w=W, rng=RNG, nb=NB):
    u = ((ph - c + 0.5) % 1) - 0.5
    iw = np.abs(u) <= w
    ow = np.abs(u) > 2 * w
    if iw.sum() < 1 or ow.sum() < 3:
        return np.nan, np.nan, int(iw.sum()), int(ow.sum())
    res = np.empty(nb)
    ai = rng.integers(0, iw.sum(), (nb, iw.sum()))
    ao = rng.integers(0, ow.sum(), (nb, ow.sum()))
    mi = m[iw][ai]; mo = m[ow][ao]
    res = np.median(mi, axis=1) - np.median(mo, axis=1)
    return float(np.median(m[iw]) - np.median(m[ow])), float(np.std(res, ddof=1)), int(iw.sum()), int(ow.sum())

def trap_model(x, b, D, c, h, tau):
    """Symmetric trapezoid: 1 inside |x|<=h, linear to 0 at h+tau."""
    u = np.abs(x) - h
    s = np.where(u <= 0, 1.0, np.clip(1 - u / tau, 0, 1))
    return b + D * s

def trap_model_asym(x, b, D, c, h, tau_in, tau_out):
    u = np.abs(x - c)
    tau = np.where(x - c < 0, tau_in, tau_out)
    s = np.where(u <= h, 1.0, np.clip(1 - (u - h) / tau, 0, 1))
    return b + D * s

def fit_trap(ph, m, e, asym=False):
    x = ph.copy()
    b0 = np.median(m[np.abs(x) > 0.12]) if np.any(np.abs(x) > 0.12) else np.median(m)
    D0 = np.median(m[np.abs(x) <= W]) - b0
    if not np.isfinite(D0) or D0 <= 0:
        D0 = 0.25
    if asym:
        f = lambda p: (m - trap_model_asym(x, *p)) / e
        p0 = [b0, D0, 0.0, 0.030, 0.030, 0.030]
        lo = [b0 - 1, 0, -0.10, 0.005, 0.001, 0.001]
        hi = [b0 + 1, 0.8, 0.10, 0.09, 0.15, 0.15]
    else:
        f = lambda p: (m - trap_model(x, *p)) / e
        p0 = [b0, D0, 0.0, 0.030, 0.030]
        lo = [b0 - 1, 0, -0.10, 0.005, 0.001]
        hi = [b0 + 1, 0.8, 0.10, 0.09, 0.15]
    p0 = np.clip(p0, np.array(lo) + 1e-5, np.array(hi) - 1e-5)
    r = least_squares(f, p0, bounds=(lo, hi), max_nfev=8000)
    chi2 = float(np.sum(r.fun ** 2)); n = len(x); k = len(p0)
    out = dict(params=[float(v) for v in r.x], chi2=chi2, n=int(n), k=k,
               bic=chi2 + k * np.log(n), redchi2=chi2 / (n - k),
               success=bool(r.success))
    if asym:
        out.update(b=float(r.x[0]), D=float(r.x[1]), c=float(r.x[2]), h=float(r.x[3]),
                   tau_in=float(r.x[4]), tau_out=float(r.x[5]),
                   fwhm_phase=float(2 * r.x[3] + (r.x[4] + r.x[5]) / 2),
                   centre_time=float(T + r.x[2] * P),
                   lopsided=(float(r.x[4] - r.x[5]) / max(1e-9, (r.x[4] + r.x[5]) / 2)))
    else:
        out.update(b=float(r.x[0]), D=float(r.x[1]), c=float(r.x[2]), h=float(r.x[3]),
                   tau=float(r.x[4]), fwhm_phase=float(2 * r.x[3] + r.x[4]),
                   centre_time=float(T + r.x[2] * P))
    out["fwhm_days"] = out["fwhm_phase"] * P
    return out

def fit_sinusoid(ph, m, e, full_cycle=False):
    sel = np.ones(len(ph), bool) if full_cycle else (np.abs(ph) < 0.2)
    x = 2 * np.pi * ph[sel]
    y = m[sel]; ee = e[sel]
    A = np.c_[np.ones(sel.sum()), np.cos(x), np.sin(x)]
    wt = 1 / ee
    q, *_ = np.linalg.lstsq(A * wt[:, None], y * wt, rcond=None)
    r = y - A @ q
    chi2 = float(np.sum((r / ee) ** 2))
    n = int(sel.sum())
    var = float(np.sum((y - np.average(y, weights=1 / ee ** 2)) ** 2))
    var_res = float(np.sum(r ** 2))
    return dict(params=[float(v) for v in q], chi2=chi2, n=n, k=3,
                bic=chi2 + 3 * np.log(n), r2=float(1 - var_res / var),
                amp=float(np.hypot(q[1], q[2])), redchi2=chi2 / (n - 3))

def per_lap_metrics(z, ph, band):
    t = z.t.to_numpy(); m = z.mag.to_numpy(); e = z.mag_err.to_numpy()
    k = np.round((t - T) / P).astype(int)
    rows = []
    for kk in sorted(set(k)):
        s = k == kk
        if s.sum() < 8:
            continue
        x = ph[s]; y = m[s]; ee = e[s]
        iw = np.abs(x) <= W
        ow = (np.abs(x) > 2 * W) & (np.abs(x) < 0.2)
        if iw.sum() < 5 or ow.sum() < 10:
            continue
        d, se, nin, nout = depth_boot(t[s], y, x, 0.0, W)
        # tweak centre within +-w/3 for best depth (shape centre)
        cs = np.linspace(-0.02, 0.02, 21)
        ds = [np.median(y[np.abs(((x - c + 0.5) % 1) - 0.5) <= W]) - np.median(y[np.abs(((x - c + 0.5) % 1) - 0.5) > 2 * W]) for c in cs]
        cbest = float(cs[int(np.nanargmax(ds))])
        # binned profile for half-depth crossings
        bins = np.arange(-0.14, 0.1401, 0.01)
        bc = 0.5 * (bins[1:] + bins[:-1])
        prof = np.array([np.median(y[(x >= bins[i]) & (x < bins[i + 1])]) if ((x >= bins[i]) & (x < bins[i + 1])).sum() >= 1 else np.nan for i in range(len(bc))])
        good = np.isfinite(prof)
        b0 = float(np.median(y[ow]))
        half = b0 + d / 2 if np.isfinite(d) else np.nan
        win = wout = np.nan
        if good.sum() >= 5 and np.isfinite(half):
            pc = bc[good]; pm = prof[good]
            # linear interpolated crossing on the left of centre cbest
            left = pc < cbest; right = pc > cbest
            def cross(mask):
                if mask.sum() < 2:
                    return np.nan
                xx = pc[mask]; yy = pm[mask]
                # yy relative to half; find sign change
                d = yy - half
                for i in range(len(xx) - 1):
                    if np.isfinite(d[i]) and np.isfinite(d[i + 1]) and d[i] * d[i + 1] <= 0 and d[i] != d[i + 1]:
                        return float(xx[i] + d[i] / (d[i] - d[i + 1]) * (xx[i + 1] - xx[i]))
                return np.nan
            xl = cross(left); xr = cross(right)
            if np.isfinite(xl): win = cbest - xl
            if np.isfinite(xr): wout = xr - cbest
        rows.append(dict(band=band, lap=int(kk), n=int(s.sum()), n_in=nin, n_out=nout,
                         depth=float(d), depth_err=float(se), sn=float(d / se) if se > 0 else np.nan,
                         centre_offset_phase=cbest, centre_shift_days=float(cbest * P),
                         width_in_phase=float(win) if np.isfinite(win) else np.nan,
                         width_out_phase=float(wout) if np.isfinite(wout) else np.nan,
                         width_in_days=float(win * P) if np.isfinite(win) else np.nan,
                         width_out_days=float(wout * P) if np.isfinite(wout) else np.nan,
                         lopsided=float((wout - win) / ((wout + win) / 2)) if np.isfinite(win) and np.isfinite(wout) else np.nan))
    return rows

def main():
    result = dict(T=T, P=P, W=W)
    allrows = []
    for band in ("g", "V"):
        z = load_band(band)
        t = z.t.to_numpy(); m = z.mag.to_numpy(); e = z.mag_err.to_numpy()
        ph = ((t - T) / P + 0.5) % 1 - 0.5
        print("===", band, len(z), "t", t.min(), t.max())
        # centre scan
        cs = np.arange(-0.12, 0.1201, 0.004)
        depths = np.array([np.median(m[np.abs(((ph - c + 0.5) % 1) - 0.5) <= W]) -
                           np.median(m[np.abs(((ph - c + 0.5) % 1) - 0.5) > 2 * W]) for c in cs])
        ib = int(np.nanargmax(depths))
        cscan = float(cs[ib]); dscan = float(depths[ib])
        print("centre scan best c", cscan, "time", T + cscan * P, "depth", dscan)
        d0, se0, nin, nout = depth_boot(t, m, ph, 0.0, W)
        print("depth at T", d0, se0, nin, nout)
        res = dict(n=int(len(z)), tmin=float(t.min()), tmax=float(t.max()),
                   centre_scan_c=cscan, centre_scan_time=float(T + cscan * P),
                   centre_scan_depth=dscan,
                   depth_T=d0, depth_T_err=se0, n_in=nin, n_out=nout,
                   n_in_fraction=float(nin / len(z)))
        # radius fraction: in-window points vs phase coverage
        res["depth_fraction"] = float(d0 / 0.28)
        # global fits on |phi|<0.2
        sel = np.abs(ph) < 0.2
        print("local n", sel.sum())
        efloor = np.maximum(e[sel], 0.005)
        sym = fit_trap(ph[sel], m[sel], efloor, asym=False)
        asym = fit_trap(ph[sel], m[sel], efloor, asym=True)
        print("sym", {k: sym[k] for k in ("D", "c", "h", "tau", "fwhm_days", "chi2", "bic", "redchi2")})
        print("asym", {k: asym[k] for k in ("D", "c", "h", "tau_in", "tau_out", "fwhm_days", "lopsided", "chi2", "bic", "redchi2")})
        sin_local = fit_sinusoid(ph, m, e, full_cycle=False)
        sin_all = fit_sinusoid(ph, m, e, full_cycle=True)
        print("sin local", sin_local)
        print("sin all", sin_all)
        res["trapezoid_sym"] = sym
        res["trapezoid_asym"] = asym
        res["sin_local"] = sin_local
        res["sin_all"] = sin_all
        res["d_bic_asym_minus_sym"] = asym["bic"] - sym["bic"]
        res["d_bic_sym_minus_sin"] = sym["bic"] - sin_local["bic"]
        # second dip at phase 0.5
        d2, se2, ni2, no2 = depth_boot(t, m, ((ph - 0.5 + 0.5) % 1) - 0.5, 0.0, W)
        res["second_dip"] = dict(depth=d2, err=se2, sn=float(d2 / se2) if se2 > 0 else np.nan,
                                 n_in=ni2, n_out=no2)
        print("second dip", res["second_dip"])
        # per lap
        rows = per_lap_metrics(z, ph, band)
        res["per_lap"] = rows
        allrows += rows
        depths_pl = np.array([r["depth"] for r in rows])
        errs_pl = np.array([r["depth_err"] for r in rows])
        if len(depths_pl) >= 2:
            wm = np.sum(depths_pl / errs_pl ** 2) / np.sum(1 / errs_pl ** 2)
            chi2c = float(np.sum(((depths_pl - wm) / errs_pl) ** 2))
            res["lap_depth_chi2"] = chi2c
            res["lap_depth_dof"] = len(depths_pl) - 1
            res["lap_depth_chi2_red"] = chi2c / (len(depths_pl) - 1)
            res["lap_depth_wmean"] = float(wm)
            res["lap_depth_scatter"] = float(np.std(depths_pl, ddof=1))
            res["lap_depth_mean_of_errs"] = float(np.mean(errs_pl))
        wins = np.array([r["width_in_days"] for r in rows]); wouts = np.array([r["width_out_days"] for r in rows])
        res["lap_width_in_median"] = float(np.nanmedian(wins)) if np.any(np.isfinite(wins)) else np.nan
        res["lap_width_out_median"] = float(np.nanmedian(wouts)) if np.any(np.isfinite(wouts)) else np.nan
        res["lap_lopsided_values"] = [float(x) for x in [r["lopsided"] for r in rows] if np.isfinite(x)]
        result[band] = res
    pd.DataFrame(allrows).to_csv(TEAM / "giant_solved_laps.csv", index=False)
    (TEAM / "giant_solved_shape.json").write_text(json.dumps(result, indent=2, default=float))
    print("saved")

if __name__ == "__main__":
    main()
