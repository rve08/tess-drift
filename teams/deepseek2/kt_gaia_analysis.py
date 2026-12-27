"""Supporting Gaia DR4 epoch-photometry check: do Gaia visits (2014-2017 G) catch eclipses?"""
import pathlib, numpy as np, pandas as pd
ROOT = pathlib.Path("teams/deepseek2/cache/kill_two_tippers")
OUT = ROOT / "gaia"

def wrap(x, P): return ((x + 0.5 * P) % P) - 0.5 * P

CONF = {"349202681": dict(P=9.04078807, T0=1494.166719, h=0.1513, hs=0.1870, sep=[4.058566, -0.0007386, 9.8007e-07], T0s7=1494.15269, half=False),
        "453535118": dict(P=3.47619079, T0=1601.603065, h=0.0608, hs=0.0600, sep=None, half=True)}

for tic, c in CONF.items():
    d = pd.read_csv(OUT / f"gaia_epoch_phot_{tic}.csv")
    print("\n########", tic, "rows", len(d))
    print("g_obs_time range", d.g_obs_time.min(), d.g_obs_time.max(), " => BTJD", d.g_obs_time.min() - 1802.5, d.g_obs_time.max() - 1802.5)
    print("g_mag finite", d.g_mag.notna().sum(), "g_flux finite", d.g_flux.notna().sum(), "g_over_err percentiles", np.nanpercentile(d.g_flux_over_error, [1, 10, 50, 90, 99]).round(1))
    x = d[d.g_mag.notna() & d.g_obs_time.notna()].copy()
    t = x.g_obs_time.to_numpy(float) - 1802.5
    x["btjd"] = t
    mag = x.g_mag.to_numpy(float)
    P = c["P"]; T0 = c["T0"]
    xp = wrap(t - T0, P)
    if c["half"]:
        xs = wrap(xp + 0.5 * P, P)
    else:
        tp = t - xp
        n7 = (tp - c["T0s7"]) / P
        s = c["sep"][0] + c["sep"][1] * n7 + c["sep"][2] * n7 * n7
        xs = wrap(xp - s, P)
    x["xp"] = xp; x["xs"] = xs
    med = np.median(mag); mad = 1.4826 * np.median(np.abs(mag - med))
    print("G mag median %.4f mad %.4f ; range %.4f..%.4f" % (med, mad, mag.min(), mag.max()))
    for tag, pp, h in [("primary", xp, c["h"]), ("secondary", xs, c["h"] if c["half"] else c["hs"])]:
        # expected in-eclipse visits: |offset| < h (within half width)
        m = np.abs(pp) < h
        print("  %s: visits with |phase offset|<HWHM: %d ; |off|<1.5HWHM: %d ; min offset %.4f d" % (tag, m.sum(), (np.abs(pp) < 1.5 * h).sum(), np.min(np.abs(pp))))
        for i in np.argsort(np.abs(pp))[:8]:
            print("     btjd %.2f off=%+.4f d (%.2f h) G=%.4f  dmag=%+.4f" % (t[i], pp[i], pp[i] * 24, mag[i], mag[i] - med))
    # simple depth estimate using template at fixed phase and baseline, free depth in mag
    def depth(h, off, p=4.0):
        G = np.exp(-np.log(2) * np.minimum((np.abs(off) / h) ** p, 700.0))
        S2 = np.sum(G * G)
        if S2 < 1e-9: return np.nan, np.nan, 0
        A = np.sum(G * (mag - med)) / S2
        e = mad / np.sqrt(S2)
        return A, e, int((G > 0.2).sum())
    print("  template depth primary: %.4f +- %.4f mag (n_in=%d)" % depth(c["h"], xp))
    print("  template depth secondary: %.4f +- %.4f mag (n_in=%d)" % depth(c["hs"], xs))
    # save points
    x[["btjd", "g_mag", "g_flux", "g_flux_over_error", "xp", "xs"]].to_csv(OUT / f"gaia_{tic}_phases.csv", index=False)
