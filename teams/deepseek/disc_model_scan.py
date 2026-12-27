"""Random/coarse search for the best single-ellipse fit (independent check of local LS)."""
import numpy as np
from scipy.optimize import minimize_scalar
import disc_model_fit as F
import disc_model_lib as D


def best_tau(mfrac, y, s):
    # model dmag = -2.5 log10(1 - tau*f); find tau by scalar minimisation in [0,1]
    def chi(tau):
        m = -2.5 * np.log10(np.clip(1 - tau * mfrac, 1e-3, 1))
        return np.sum(((m - y) / s) ** 2)
    r = minimize_scalar(chi, bounds=(0, 1), method="bounded", options={"xatol": 1e-5})
    return r.fun, r.x


def scan(star, amax, n=4000, seed=1):
    data = F.binned_curve(star)
    phi = data.phi.values; y = data.dmag.values; s = data.err.values
    geo = F.GEO[star]
    x, yc = geo.xy(phi)
    front = (geo.z(phi) < 0) if star == "B" else (geo.z(phi) > 0)
    rng = np.random.default_rng(seed)
    best = (1e99, None)
    for k in range(n):
        la = np.exp(rng.uniform(np.log(0.03), np.log(amax)))
        lb = np.exp(rng.uniform(np.log(0.03), np.log(amax)))
        th = rng.uniform(0, np.pi)
        f = D.cover_many(x, yc, F.RS[star], la, lb, th) * front
        if f.max() <= 0:
            continue
        chi, tau = best_tau(f, y, s)
        if chi < best[0]:
            best = (chi, (la, lb, th, tau))
    return best


if __name__ == "__main__":
    for star, amax in [("A", 0.871), ("A", 3.0), ("B", 0.759), ("B", 3.0)]:
        import time
        t = time.time()
        b = scan(star, amax, n=6000, seed=42 + int(amax * 100))
        print(star, amax, "chi", round(b[0], 1), "params", np.round(b[1], 3), "sec", round(time.time() - t, 1), flush=True)
