"""Moving-block residual bootstrap for the photometric fade parameters."""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from giant_light import (
    Dataset, D, SEED, TEAM, estimate_jitter, load_asassn, load_gaia,
    make_sets, profile_gen, wrap_phase,
)

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=300)
ap.add_argument("--block", type=int, default=50)
ap.add_argument("--names", type=str, default="ASASSN_g,ASASSN_V,ASASSN_gV,Gaia_G")
args = ap.parse_args()

sets = {ds.name: ds for ds in make_sets(load_asassn(), load_gaia())}
fits = pd.read_csv(TEAM / "giant_light_fits.csv")


def local_fit(ds, x0, xb):
    def resid(x):
        P, T0, logw, p = x
        sh = profile_gen(wrap_phase(ds.t, P, T0), np.exp(logw), p)
        q, r, _ = ds.solve_linear(sh)
        return r / np.sqrt(ds.magerr**2 + ds.jitter**2)
    rr = least_squares(resid, xb, bounds=(xb - x0, xb + x0), max_nfev=500,
                       ftol=1e-10, xtol=1e-10, gtol=1e-10)
    return rr.x


rows = []
for name in args.names.split(","):
    ds = sets[name]
    f = fits[(fits.dataset == name) & (fits.model == "generalized_gaussian")].iloc[0]
    ds.jitter = float(f.jitter_mag)
    P0, T00, w0, p0 = float(f.P), float(f.T0), float(f.w_phase), float(f.p)
    xbest = np.array([P0, T00, np.log(w0), p0])
    shape0 = profile_gen(wrap_phase(ds.t, P0, T00), w0, p0)
    q0, r0, _ = ds.solve_linear(shape0)
    model0 = ds.mag - r0
    # Keep P variants comfortably within the nearby period family.
    half = np.array([5.0, 30.0, 0.3, 0.8]) if name != "Gaia_G" else np.array([15.0, 80.0, 0.5, 1.5])
    bnd_lo = xbest - half
    bnd_hi = xbest + half
    lo = np.array([max(100, bnd_lo[0]), -300, np.log(0.003), 1.0])
    hi = np.array([min(600, bnd_hi[0]), 2500, np.log(0.3), 12.0])
    rng = np.random.default_rng(SEED + len(name) + 917)
    # Resample residual blocks within each baseline/amplitude group so
    # cameras with different zero points and jitter retain their own noise.
    group = np.array([f"{b}|{a}" for b, a in zip(ds.base_groups, ds.amp_groups)])
    order_by_group = []
    for g in np.unique(group):
        idx = np.where(group == g)[0]
        order_by_group.append(idx[np.argsort(ds.t[idx])])
    B = args.block
    store = []
    failures = 0
    for b in range(args.n):
        rstar = r0.copy()
        for idx in order_by_group:
            n = len(idx)
            if n <= 2:
                rstar[idx] += rng.choice(r0[idx], n, replace=True)
                continue
            chunks = []
            while sum(len(c) for c in chunks) < n:
                start = rng.integers(0, n)
                if start + B <= n:
                    chunks.append(r0[idx][start:start + B])
                else:
                    chunks.append(np.r_[r0[idx][start:], r0[idx][:B - (n - start)]])
            rstar[idx] = np.concatenate(chunks)[:n]
        # rstar currently contains the sampled residuals for every index.
        if b == 0:
            print(name, "groups", [(len(i), round(float(r0[i].std()), 4)) for i in order_by_group], flush=True)
        mag_orig = ds.mag.copy()
        ds.mag = model0 + rstar
        try:
            xb = local_fit(ds, half, xbest) if False else None
            # Use a generous starting box around the global photometric fit.
            def resid(x):
                sh = profile_gen(wrap_phase(ds.t, x[0], x[1]), np.exp(x[2]), x[3])
                _, r, _ = ds.solve_linear(sh)
                return r / np.sqrt(ds.magerr**2 + ds.jitter**2)
            rr = least_squares(resid, xbest, bounds=(lo, hi), max_nfev=800,
                               ftol=1e-10, xtol=1e-10, gtol=1e-10)
            P, T0, logw, p = rr.x
            w = np.exp(logw)
            sh = profile_gen(wrap_phase(ds.t, P, T0), w, p)
            q, _, _ = ds.solve_linear(sh)
            amps = q[len(ds.base_names):]
            store.append((P, T0, w, p, 2 * w * P, 2 * w * (-np.log(.1)) ** (1 / p) * P,
                          2 * w * (-np.log(.05)) ** (1 / p) * P,
                          *amps.tolist(), rr.success))
        except Exception as exc:
            failures += 1
            print("FAIL", name, b, repr(exc), flush=True)
        finally:
            ds.mag = mag_orig
        if (b + 1) % 50 == 0:
            print(name, b + 1, "failures", failures, flush=True)
    cols = ["P", "T0", "w_phase", "p", "FWHM_days", "W10_days", "W05_days"] + [
        f"amp_{a}" for a in ds.amp_names
    ] + ["success"]
    bdf = pd.DataFrame(store, columns=cols)
    bdf.to_csv(TEAM / f"giant_light_boot_{name}.csv", index=False)
    print(name, "bootstrap summary", flush=True)
    print(bdf.describe(percentiles=[.025, .16, .5, .84, .975]).to_string(), flush=True)
