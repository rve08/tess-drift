"""Independent period and fade-shape fits for TIC 150085705.

Job 41-gpt-0-kill-giant.  Uses only the supplied ASAS-SN C file and Gaia DR4
epoch photometry.  Magnitudes are fitted as baseline plus a positive fade
amplitude times a normalized occultation profile (no ephemeris prior).
"""
from __future__ import annotations

import argparse
import json
import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution, least_squares

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "giant"
SEED = 150085705
OUT = D


def load_asassn():
    a = pd.read_csv(D / "asassn_C.csv", comment="#")
    a["t"] = a["bjd"] - 2457000.0
    a = a[(a.quality == 0) & (a.detected == 1)].copy()
    a = a[np.isfinite(a.mag) & np.isfinite(a.mag_err) & (a.mag_err > 0)]
    return a


def load_gaia():
    p = pd.read_csv(D / "gaia" / "PHOTOMETRY.csv")
    p = p[np.isfinite(p.g_flux) & np.isfinite(p.g_flux_error) & (p.g_flux > 0)].copy()
    # g_obs_time is BJD(TCB) - 2455197.5; convert to BTJD (BJD - 2457000).
    p["t"] = p.g_obs_time - 1802.5
    p["mag"] = -2.5 * np.log10(p.g_flux)
    p["mag_err"] = 1.0857362047581294 * p.g_flux_error / p.g_flux
    return p[["t", "mag", "mag_err", "g_flux", "bp_mag", "rp_mag"]].dropna(subset=["t", "mag", "mag_err"]).copy()


def wrap_phase(t, P, T0):
    return ((t - T0) / P + 0.5) % 1.0 - 0.5


def profile_gen(dp, w, p):
    return np.exp(-((np.abs(dp) / w) ** p))


def profile_trap(dp, h, frac_ing):
    wi = h * frac_ing
    a = np.abs(dp)
    out = np.zeros_like(a)
    out[a <= h - wi] = 1.0
    m = (a > h - wi) & (a < h)
    out[m] = (h - a[m]) / wi
    return out


class Dataset:
    def __init__(self, name, t, mag, magerr, base_groups, amp_groups):
        self.name = name
        self.t = np.asarray(t, float)
        self.mag = np.asarray(mag, float)
        self.magerr = np.asarray(magerr, float)
        self.base_groups = np.asarray(base_groups)
        self.amp_groups = np.asarray(amp_groups)
        self.base_names = list(pd.unique(self.base_groups))
        self.amp_names = list(pd.unique(self.amp_groups))
        self.jitter = 0.0

    def design(self, shape):
        cols = [(self.base_groups == g).astype(float) for g in self.base_names]
        cols += [(self.amp_groups == g).astype(float) * shape for g in self.amp_names]
        return np.column_stack(cols)

    def solve_linear(self, shape, weights=None):
        X = self.design(shape)
        if weights is None:
            weights = 1.0 / np.sqrt(self.magerr**2 + self.jitter**2)
        q, *_ = np.linalg.lstsq(X * weights[:, None], self.mag * weights, rcond=None)
        r = self.mag - X @ q
        chi2 = float(np.sum((r * weights) ** 2))
        return q, r, chi2

    def fit_gen(self):
        def obj(x):
            P, T0, logw, p = x
            if not (80 <= P <= 500):
                return 1e30
            shape = profile_gen(wrap_phase(self.t, P, T0), np.exp(logw), p)
            return self.solve_linear(shape)[2]

        res = differential_evolution(
            obj,
            bounds=[(100, 500), (0, 500), (np.log(0.003), np.log(0.3)), (1.0, 12.0)],
            seed=SEED + 3, maxiter=500, popsize=15, tol=1e-7, polish=False,
            updating="immediate", workers=1,
        )
        # polish with least_squares
        def resid(x):
            P, T0, logw, p = x
            shape = profile_gen(wrap_phase(self.t, P, T0), np.exp(logw), p)
            q, r, chi2 = self.solve_linear(shape)
            return r / np.sqrt(self.magerr**2 + self.jitter**2)
        rr = least_squares(
            resid, res.x,
            bounds=([80, -300, np.log(0.003), 1.0], [600, 1500, np.log(0.3), 12.0]),
            max_nfev=4000, ftol=1e-12, xtol=1e-12, gtol=1e-12,
        )
        P, T0, logw, p = rr.x
        w = np.exp(logw)
        shape = profile_gen(wrap_phase(self.t, P, T0), w, p)
        q, r, chi2 = self.solve_linear(shape)
        base = q[: len(self.base_names)]
        amps = q[len(self.base_names):]
        fwhm_days = 2 * w * P
        w10 = 2 * w * (-np.log(0.1)) ** (1.0 / p) * P
        w05 = 2 * w * (-np.log(0.05)) ** (1.0 / p) * P
        return dict(dataset=self.name, model="generalized_gaussian", P=P, T0=T0, w_phase=w,
                    p=p, FWHM_days=fwhm_days, W10_days=w10, W05_days=w05,
                    chi2=chi2, rms_mag=float(np.sqrt(np.mean(r**2))),
                    n=len(self.t), k_nonlinear=4, k_linear=len(q),
                    amp=float(amps[0]) if len(amps) == 1 else amps.tolist(),
                    baseline=base.tolist(), base_names=self.base_names,
                    amp_names=self.amp_names, success=rr.success)

    def fit_trap(self):
        def obj(x):
            P, T0, logh, frac = x
            shape = profile_trap(wrap_phase(self.t, P, T0), np.exp(logh), frac)
            return self.solve_linear(shape)[2]

        res = differential_evolution(
            obj,
            bounds=[(100, 500), (0, 500), (np.log(0.003), np.log(0.35)), (0.01, 0.99)],
            seed=SEED + 4, maxiter=500, popsize=15, tol=1e-7, polish=False,
            updating="immediate", workers=1,
        )
        def resid(x):
            P, T0, logh, frac = x
            shape = profile_trap(wrap_phase(self.t, P, T0), np.exp(logh), frac)
            q, r, chi2 = self.solve_linear(shape)
            return r / np.sqrt(self.magerr**2 + self.jitter**2)
        rr = least_squares(
            resid, res.x,
            bounds=([80, -300, np.log(0.003), 0.005], [600, 1500, np.log(0.35), 1.0]),
            max_nfev=4000, ftol=1e-12, xtol=1e-12, gtol=1e-12,
        )
        P, T0, logh, frac = rr.x
        h = np.exp(logh)
        shape = profile_trap(wrap_phase(self.t, P, T0), h, frac)
        q, r, chi2 = self.solve_linear(shape)
        base = q[: len(self.base_names)]
        amps = q[len(self.base_names):]
        return dict(dataset=self.name, model="trapezoid", P=P, T0=T0, h_phase=h,
                    ingress_fraction=frac, FWHM_days=(2 - frac) * h * P,
                    W10_days=2 * h * P, W05_days=2 * h * P,
                    chi2=chi2, rms_mag=float(np.sqrt(np.mean(r**2))),
                    n=len(self.t), k_nonlinear=4, k_linear=len(q),
                    amp=float(amps[0]) if len(amps) == 1 else amps.tolist(),
                    baseline=base.tolist(), base_names=self.base_names,
                    amp_names=self.amp_names, success=rr.success)


def estimate_jitter(ds, fit):
    """Robust out-of-dip scatter minus median formal error; used only for weights."""
    P, T0 = fit["P"], fit["T0"]
    if fit["model"] == "generalized_gaussian":
        shape = profile_gen(wrap_phase(ds.t, P, T0), fit["w_phase"], fit["p"])
    else:
        shape = profile_trap(wrap_phase(ds.t, P, T0), fit["h_phase"], fit["ingress_fraction"])
    q, r, _ = ds.solve_linear(shape)
    out = shape < 0.05
    mad = 1.4826 * np.median(np.abs(r[out] - np.median(r[out])))
    formal = np.median(ds.magerr[out])
    j = np.sqrt(max(0.0, mad * mad - formal * formal))
    return float(j)


def make_sets(asassn, gaia):
    sets = []
    g = asassn[asassn.band == "g"]
    sets.append(Dataset("ASASSN_g", g.t, g.mag, g.mag_err, g.camera, g.band))
    v = asassn[asassn.band == "V"]
    sets.append(Dataset("ASASSN_V", v.t, v.mag, v.mag_err, v.camera, v.band))
    both = asassn.copy()
    sets.append(Dataset("ASASSN_gV", both.t, both.mag, both.mag_err, both.camera, both.band))
    sets.append(Dataset("Gaia_G", gaia.t, gaia.mag, gaia.mag_err, np.zeros(len(gaia)), np.zeros(len(gaia))))
    return sets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jitter-iterate", action="store_true")
    args = ap.parse_args()
    a = load_asassn()
    g = load_gaia()
    sets = make_sets(a, g)
    rows = []
    for ds in sets:
        print("FITTING", ds.name, len(ds.t), flush=True)
        f1 = ds.fit_gen()
        # one pass jitter estimate from the smooth fit for robust weights
        ds.jitter = estimate_jitter(ds, f1)
        print(ds.name, "jitter mag", ds.jitter, flush=True)
        f1 = ds.fit_gen()
        f2 = ds.fit_trap()
        for f in (f1, f2):
            f["jitter_mag"] = ds.jitter
            rows.append(f)
            print({k: v for k, v in f.items() if k not in ("baseline", "amp_names", "base_names")}, flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(TEAM / "giant_light_fits.csv", index=False)
    (OUT / "light_fits.json").write_text(
        json.dumps([{k: (v if not isinstance(v, np.ndarray) else v.tolist())
                     for k, v in r.items()} for r in rows], indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
