"""Fit the single-ellipse model separately at the near and far conjunction branches."""
import numpy as np
from disc_model_fit2 import get_data, fit_single

BR = {"A": {"near": (0.03, 0.13), "far": (-0.33, -0.24)},
      "B": {"near": (0.31, 0.42), "far": (-0.04, 0.08)}}


def fit_branch(star, branch, nstarts=30, seed=3):
    d = get_data(star)
    lo_lag, hi_lag = BR[star][branch]
    # temporarily monkey-patch the lag bounds in fit_single
    import disc_model_fit2 as F2
    orig = F2.fit_single
    phi = d.phi.values; y = d.dmag.values; s = d.sig.values
    from scipy.optimize import least_squares
    rng = np.random.default_rng(seed)
    lo = np.array([lo_lag, 0.005, 0.005, -np.pi, 0.0])
    hi = np.array([hi_lag, 3.0, 3.0, np.pi, 1.0])
    starts = [[(lo_lag + hi_lag) / 2, 0.3, 0.25, 0.0, 0.7],
              [(lo_lag + hi_lag) / 2, 0.5, 0.15, 0.0, 0.6],
              [(lo_lag + hi_lag) / 2, 0.8, 0.1, 0.5, 0.4],
              [(lo_lag + hi_lag) / 2, 1.2, 0.1, -0.5, 0.5]]
    for _ in range(nstarts):
        starts.append([rng.uniform(lo_lag, hi_lag),
                       np.exp(rng.uniform(np.log(0.03), np.log(1.5))),
                       np.exp(rng.uniform(np.log(0.01), np.log(1.0))),
                       rng.uniform(-np.pi, np.pi), rng.uniform(0.1, 0.95)])
    best = None
    for st in starts:
        st = np.clip(np.array(st, float), lo + 1e-6, hi - 1e-6)
        try:
            sol = least_squares(lambda p: (F2.cover_model(phi, star, *p) - y) / s,
                                st, bounds=(lo, hi), max_nfev=600,
                                xtol=1e-11, ftol=1e-11)
            chi = float(sol.fun @ sol.fun)
            if best is None or chi < best[0]:
                best = (chi, sol.x.copy())
        except Exception as ex:
            print(" fail", ex)
    return best


if __name__ == "__main__":
    for star in ["A", "B"]:
        d = get_data(star)
        print("===", star, "N", len(d))
        for branch in ["near", "far"]:
            chi, p = fit_branch(star, branch)
            print(branch, "chi2", round(chi, 1), "rms_per_point", round(np.sqrt(chi / len(d)), 2),
                  "params lag,a,b,theta,tau", np.round(p, 3))
