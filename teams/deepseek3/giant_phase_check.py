"""Bootstrap comparison of RV conjunction phases with the observed fade centres."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from giant_rv import TEAM

rb = pd.read_csv(TEAM / "giant_rv_bootstrap.csv")
rb = rb[rb.success & (rb.lnL > rb.lnL.max() - 30)]
lb = pd.read_csv(TEAM / "giant_light_boot_ASASSN_gV.csv")
rng = np.random.default_rng(150085705 + 917)


def conj(P, tp, e, om, target):
    nu = np.radians(target) - om
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    return tp + (E - e * np.sin(E)) / (2 * np.pi) * P


out = {}
for name, target in [("front", 90.0), ("back", 270.0)]:
    diffs = []
    for _ in range(20000):
        r = rb.iloc[rng.integers(len(rb))]
        l = lb.iloc[rng.integers(len(lb))]
        tcref = 2800.0
        tc = conj(r.P, r.tp_BTJD, r.e, r.omega_rad, target)
        tc = tc + round((tcref - tc) / r.P) * r.P
        tf = l.T0 + round((tc - l.T0) / l.P) * l.P
        diffs.append((tc - tf) / l.P)
    a = np.array(diffs)
    out[name] = dict(
        median=float(np.median(a)), lo16=float(np.percentile(a, 16)),
        hi16=float(np.percentile(a, 84)), lo95=float(np.percentile(a, 2.5)),
        hi95=float(np.percentile(a, 97.5)),
        frac_abs_le_FWHM_half=float(np.mean(np.abs(a) <= 0.5 * 38.722 / 299.257)),
    )
    print(name, out[name])

# Given a fade of the measured FWHM, random phase chance to fall within
# half-FWHM of a *prescribed* conjunction.
fwhm_frac = 38.722 / 299.257
out["random_phase_within_half_FWHM"] = float(fwhm_frac)
out["random_phase_within_FWHM"] = float(fwhm_frac)  # same: total window = FWHM
(TEAM / "giant_phase_check.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
