"""Circular dust-cloud stream: compact blobs trailing the companion at various phase lags."""
import numpy as np
from scipy.optimize import least_squares
import disc_model_fit as F
import disc_model_lib as D

RS = F.RS
GEO = F.GEO


def model(phi, star, pars, n):
    """pars = [(lag,R,tau), ...] flattened: for cloud 1 lag,R,tau; cloud2 lag,R,tau; ...
    (lag is fixed to 0 for the first cloud if caller passes lag=0)."""
    trans = np.ones(len(phi))
    for i in range(n):
        lag, R, tau = pars[3 * i:3 * i + 3]
        x, y = GEO[star].xy(np.asarray(phi) - lag)
        f = D.cover_many(x, y, RS[star], R, R, 0.0)
        trans *= (1 - np.clip(f * tau, 0, .999))
    return -2.5 * np.log10(np.clip(trans, 1e-3, 1))


def fit(star, data, n, fixed_lag0=True, starts=None, max_nfev=400):
    phi = data.phi.values; y = data.dmag.values; s = data.err.values

    def unpack(p):
        pars = []
        k = 0
        for i in range(n):
            if i == 0 and fixed_lag0:
                lag = 0.0
            else:
                lag = p[k]; k += 1
            R = p[k]; tau = p[k + 1]; k += 2
            pars += [lag, R, tau]
        return pars

    def resid(p):
        return (model(phi, star, unpack(p), n) - y) / s
    lo = []; hi = []
    for i in range(n):
        if i == 0 and fixed_lag0:
            pass
        else:
            lo += [0.0]; hi += [0.6]
        lo += [0.02, 0.0]; hi += [1.5, 0.95]
    lo = np.array(lo); hi = np.array(hi)
    best = None
    for st in starts:
        st = np.clip(np.array(st, float), lo + 1e-6, hi - 1e-6)
        sol = least_squares(resid, st, bounds=(lo, hi), max_nfev=max_nfev, xtol=1e-11, ftol=1e-11)
        chi = float(sol.fun @ sol.fun)
        if best is None or chi < best[0]:
            best = (chi, sol.x.copy(), sol)
    return best


if __name__ == "__main__":
    import time
    t0 = time.time()
    dA = F.binned_curve("A")
    starts = [[lag, R, tau] for lag in [0.065, 0.0765, 0.085] for R, tau in [(.45, .9), (.3, .9), (.6, .8)]]
    bA = fit("A", dA, 1, fixed_lag0=False, starts=starts)
    print("A circle1 chi2", round(bA[0], 1), np.round(bA[1], 3), "sec", round(time.time() - t0, 1), flush=True)
    np.save("disc_circle_best_A.npy", bA[1])
    dB = F.binned_curve("B")
    startsB = []
    for l1 in [0.14, 0.17, 0.2]:
        for l2 in [0.29, 0.32, 0.35]:
            for R0, t0 in [(.15, .35), (.17, .3)]:
                for R1, t1 in [(.3, .2), (.45, .15), (.25, .3)]:
                    for R2, t2 in [(.55, .2), (.7, .15), (.4, .3)]:
                        startsB.append([R0, t0, l1, R1, t1, l2, R2, t2])
    bB = fit("B", dB, 3, fixed_lag0=True, starts=startsB, max_nfev=400)
    print("B circle3 chi2", round(bB[0], 1), np.round(bB[1], 3), "sec", round(time.time() - t0, 1), flush=True)
    np.save("disc_circle_best_B.npy", bB[1])
