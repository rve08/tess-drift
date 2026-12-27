"""Two-eclipse fit to the photometry, with a secondary at the other conjunction."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from giant_light import (
    Dataset, TEAM, load_asassn, load_gaia, profile_gen, wrap_phase,
)

AS = load_asassn()
GA = load_gaia()
sets = {d.name: d for d in [
    Dataset("ASASSN_g", AS[AS.band == "g"].t, AS[AS.band == "g"].mag,
            AS[AS.band == "g"].mag_err, AS[AS.band == "g"].camera, AS[AS.band == "g"].band),
    Dataset("ASASSN_V", AS[AS.band == "V"].t, AS[AS.band == "V"].mag,
            AS[AS.band == "V"].mag_err, AS[AS.band == "V"].camera, AS[AS.band == "V"].band),
    Dataset("ASASSN_gV", AS.t, AS.mag, AS.mag_err, AS.camera, AS.band),
    Dataset("Gaia_G", GA.t, GA.mag, GA.mag_err, np.zeros(len(GA)), np.zeros(len(GA))),
]}
fits = pd.read_csv(TEAM / "giant_light_fits.csv")

def fit_two(name):
    ds = sets[name]
    f = fits[(fits.dataset == name) & (fits.model == "generalized_gaussian")].iloc[0]
    ds.jitter = float(f.jitter_mag)
    sig = np.sqrt(ds.magerr**2 + ds.jitter**2)
    base = np.column_stack([(ds.base_groups == g).astype(float) for g in ds.base_names])
    # amplitude-group indicator columns shared by both eclipse profiles
    ind = [(ds.amp_groups == g).astype(float) for g in ds.amp_names]
    P0, T00, w0, p0 = float(f.P), float(f.T0), float(f.w_phase), float(f.p)
    ph0 = (T00 / P0) % 1
    x0 = np.array([np.log(P0), ph0, np.log(w0), p0, 0.315, np.log(0.55 * w0), p0])
    lo = np.array([np.log(P0) - .03, .2, np.log(.005), 1, .10, np.log(.003), 1])
    hi = np.array([np.log(P0) + .03, .85, np.log(.25), 8, .48, np.log(.25), 8])
    def resid(x):
        P = np.exp(x[0]); ph0x = x[1]; w1 = np.exp(x[2]); p1 = x[3]
        delta = x[4]; w2 = np.exp(x[5]); p2 = x[6]
        ph = (ds.t / P) % 1
        s1 = profile_gen(wrap_phase(ds.t, P, ph0x * P), w1, p1)
        s2 = profile_gen(wrap_phase(ds.t, P, (ph0x + delta) * P), w2, p2)
        cols = [base]
        for indg in ind:
            cols += [(indg * s1)[:, None], (indg * s2)[:, None]]
        X = np.column_stack(cols)
        q = np.linalg.lstsq(X / sig[:, None], ds.mag / sig, rcond=None)[0]
        r = ds.mag - X @ q
        return r / sig
    rr = least_squares(resid, x0, bounds=(lo, hi), max_nfev=15000,
                       ftol=1e-13, xtol=1e-13, gtol=1e-13, x_scale="jac")
    P = np.exp(rr.x[0]); ph0x = rr.x[1]; w1 = np.exp(rr.x[2]); p1 = rr.x[3]
    delta = rr.x[4]; w2 = np.exp(rr.x[5]); p2 = rr.x[6]
    s1 = profile_gen(wrap_phase(ds.t, P, ph0x * P), w1, p1)
    s2 = profile_gen(wrap_phase(ds.t, P, (ph0x + delta) * P), w2, p2)
    cols = [base]
    for indg in ind:
        cols += [(indg * s1)[:, None], (indg * s2)[:, None]]
    X = np.column_stack(cols)
    q = np.linalg.lstsq(X / sig[:, None], ds.mag / sig, rcond=None)[0]
    chi2 = float(rr.fun @ rr.fun)
    # q layout: baselines, then for each amp group the two amplitudes
    amps1 = []; amps2 = []
    for j in range(len(ind)):
        amps1.append(float(q[base.shape[1] + 2 * j])); amps2.append(float(q[base.shape[1] + 2 * j + 1]))
    row = dict(
        dataset=name, P=P, phase0=ph0x % 1, T0=float((ph0x % 1) * P),
        w1=w1, p1=p1, FWHM1=2 * w1 * P, W10_1=2 * w1 * (-np.log(.1)) ** (1 / p1) * P,
        delta_phase=delta, w2=w2, p2=p2, FWHM2=2 * w2 * P,
        W10_2=2 * w2 * (-np.log(.1)) ** (1 / p2) * P,
        amp1=amps1[0] if len(amps1) == 1 else amps1,
        amp2=amps2[0] if len(amps2) == 1 else amps2,
        amp_names=ds.amp_names, chi2=chi2, rms_mag=float(np.sqrt(np.mean((rr.fun * sig) ** 2))),
        n=len(ds.t), k=base.shape[1] + 2 * len(ind) + 7, success=rr.success,
        jitter_mag=ds.jitter,
    )
    print(row, flush=True)
    return row

rows = [fit_two(name) for name in ["ASASSN_g", "ASASSN_V", "ASASSN_gV", "Gaia_G"]]
pd.DataFrame(rows).to_csv(TEAM / "giant_two_eclipse_fits.csv", index=False)
(TEAM / "giant_two_eclipse_fits.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
