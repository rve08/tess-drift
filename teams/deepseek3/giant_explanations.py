"""Quantitative checks of the ordinary alternatives for TIC 150085705."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from giant_light import load_asassn, profile_gen, wrap_phase
from giant_rv import TEAM
from giant_rv import load as rvload, rv_model

A = load_asassn()
d = A[A.band == "g"].copy()
fits = pd.read_csv(TEAM / "giant_light_fits.csv")
f = fits[(fits.dataset == "ASASSN_g") & (fits.model == "generalized_gaussian")].iloc[0]
j = float(f.jitter_mag); P = float(f.P); T0 = float(f.T0); w = float(f.w_phase); pw = float(f.p)
t = d.t.to_numpy(); y = d.mag.to_numpy()
sig = np.sqrt(d.mag_err.to_numpy() ** 2 + j * j)
cams = ["bk", "bG", "bo"]
base = np.column_stack([(d.camera == c).to_numpy(float) for c in cams])
phi = 2 * np.pi * (t - T0) / P


def lfit(X):
    q = np.linalg.lstsq(X / sig[:, None], y / sig, rcond=None)[0]
    r = y - X @ q
    return dict(chi2=float(np.sum((r / sig) ** 2)), rms=float(np.sqrt(np.mean(r * r))), q=q)


specs = {
    "constant": (base, 3),
    "sinusoid_P": (np.column_stack([base, np.cos(phi), np.sin(phi)]), 5),
    "ellipsoidal_P_over_2": (np.column_stack([base, np.cos(2 * phi), np.sin(2 * phi)]), 5),
    "sinusoid_P_and_P_over_2": (
        np.column_stack([base, np.cos(phi), np.sin(phi), np.cos(2 * phi), np.sin(2 * phi)]), 7
    ),
}
for kmax in [3, 4, 5]:
    X = [base]
    for k in range(1, kmax + 1):
        X += [np.cos(k * phi), np.sin(k * phi)]
    specs[f"fourier_{kmax}"] = (np.column_stack(X), 3 + 2 * kmax)

shape = profile_gen(wrap_phase(t, P, T0), w, pw)
specs["single_fade_profile"] = (np.column_stack([base, shape]), 8)

rows = []
for name, (X, k) in specs.items():
    r = lfit(X)
    coef = r["q"]
    amps = None
    if name == "sinusoid_P":
        amps = [float(np.hypot(coef[-2], coef[-1]))]
    elif name == "ellipsoidal_P_over_2":
        amps = [float(np.hypot(coef[-2], coef[-1]))]
    elif name.startswith("fourier_"):
        kk = int(name.split("_")[1])
        amps = [float(np.hypot(coef[3 + 2 * (k - 1)], coef[4 + 2 * (k - 1)]))
                for k in range(1, kk + 1)]
    rows.append(dict(
        model=name, k=k, chi2=r["chi2"], rms_mag=r["rms"],
        BIC_ls=r["chi2"] + k * np.log(len(t)), harmonic_amplitudes_mag=amps,
    ))
mt = pd.DataFrame(rows)
mt["dBIC_vs_fade"] = mt.BIC_ls - float(mt.loc[mt.model == "single_fade_profile", "BIC_ls"].iloc[0])
mt.to_csv(TEAM / "giant_light_alternatives.csv", index=False)
print(mt.to_string(index=False), flush=True)

# Exact ephemeris of the two conjunctions from the RV solution.
theta = np.load(TEAM / "cache" / "giant" / "rv_global_theta.npy")
rv = rvload()
tr = rv.t.to_numpy(); yr = rv.radial_velocity.to_numpy()


def conjunction(P, tp, e, omega_rad, target_deg):
    nu = np.radians(target_deg) - omega_rad
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    M = E - e * np.sin(E)
    return tp + M / (2 * np.pi) * P


Pr, tpr, er, omr, Kr, gar, jr = __import__("giant_rv").unpack(theta)
t_front = conjunction(Pr, tpr, er, omr, 90.0)
t_back = conjunction(Pr, tpr, er, omr, 270.0)
print("RV P,e,tp,omega_deg", Pr, er, tpr, np.degrees(omr) % 360, flush=True)
print("raw conjunctions", t_front, t_back, flush=True)

# Fit ephemeris from the gV dip (not from RV).  Compare at the middle of
# the combined ASASSN coverage, t = 2800 BTJD.
fg = fits[(fits.dataset == "ASASSN_gV") & (fits.model == "generalized_gaussian")].iloc[0]
Pph, T0ph = float(fg.P), float(fg.T0)
for label, tc in [("front", t_front), ("back", t_back)]:
    # translate the RV conjunction by whole RV periods to the ASASSN epoch
    near = tc + round((2800 - tc) / Pr) * Pr
    ph = (near - T0ph) / Pph
    off = (ph - round(ph)) * Pph
    print(label, "near", near, "photometric phase offset days", off, "cycles", off / Pph, flush=True)

# Cycle-by-cycle mean magnitude around the predicted front and back
# conjunctions, compared with the out-of-fade baseline of the fitted model.
# These are observed values minus the single-fade model.
def residual_model():
    sh = profile_gen(wrap_phase(t, P, T0), w, pw)
    X = np.column_stack([base, sh])
    q = np.linalg.lstsq(X / sig[:, None], y / sig, rcond=None)[0]
    return y - X @ q, q

r, qdip = residual_model()
front = t_front + np.arange(-7, 8) * Pr
back = t_back + np.arange(-7, 8) * Pr
for name, times in [("predicted_front", front), ("predicted_back", back)]:
    for half in [float(fg.FWHM_days) / 2, float(fg.W10_days) / 2]:
        percycle = []
        for tc in times:
            m = np.abs(t - tc) < half
            if m.sum() >= 3:
                percycle.append((int(m.sum()), float(np.mean(r[m])), float(np.median(r[m]))))
        vals = np.array([v[1] for v in percycle])
        print(name, "half", round(half, 1), "cycles", len(vals),
              "mean residual mag", vals.mean() if len(vals) else None,
              "std across cycles", vals.std(ddof=1) if len(vals) > 1 else None,
              "se", vals.std(ddof=1) / np.sqrt(len(vals)) if len(vals) > 1 else None,
              "percycle", percycle[:4], flush=True)

# Basic geometric numbers for a normal stellar eclipse.
M1 = 7.3172264; M2 = 12.371623; Mt = M1 + M2
a_au = (Mt * (Pr / 365.25) ** 2) ** (1 / 3)
R1_rsun = np.sqrt((10 ** 1.8464 * M1) / 10 ** 4.438) * 1.0
# above formula: g/g_sun = 10^(logg-4.438); R/Rsun=sqrt(M/Msun * gsun/g)
R1_rsun = np.sqrt(M1 * 27420.0 / (10 ** 1.8464))
flux_depth = {
    "g_ASASSN": float(1 - 10 ** (-0.4 * float(fg.amp[0] if False else f.amp))),
}
# in the ASASSN_gV fit the amplitude array was written as a string in CSV
amp_names = eval(str(fg.amp_names))
amps = eval(str(fg.amp))
amp_by = dict(zip(amp_names, amps))
for b in ("g", "V"):
    flux_depth[f"ASASSN_{b}"] = float(1 - 10 ** (-0.4 * amp_by[b]))
print("flux depths", flux_depth, flush=True)
print("Mtot", Mt, "aAU", a_au, "aRsun", a_au * 215.032, "R1_rsun_from_logg", R1_rsun, flush=True)
summary = dict(
    P_photo=P, T0_photo=T0, P_joint=float(fg.P), T0_joint=float(fg.T0),
    FWHM_joint=float(fg.FWHM_days), W10_joint=float(fg.W10_days),
    W05_joint=float(fg.W05_days), jitter_mag=float(j),
    front_raw=float(t_front), back_raw=float(t_back),
    flux_depths=flux_depth, M1=M1, M2=M2, Mtot=Mt, a_rel_AU=float(a_au),
    a_rel_Rsun=float(a_au * 215.032), R1_from_logg_Rsun=float(R1_rsun),
    Rsum_required_FWHM_Rsun=float(a_au * 215.032 * np.sin(np.pi * float(fg.FWHM_days) / float(fg.P))),
    Rsum_required_W10_Rsun=float(a_au * 215.032 * np.sin(np.pi * float(fg.W10_days) / float(fg.P))),
)
(TEAM / "giant_explanations.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2), flush=True)
