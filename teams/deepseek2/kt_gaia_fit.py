"""Gaia DR4 epoch photometry: template depth with free centre shift (supporting)."""
import pathlib, numpy as np, pandas as pd
ROOT = pathlib.Path("teams/deepseek2/cache/kill_two_tippers")
OUT = ROOT / "gaia"

def wrap(x, P): return ((x + 0.5 * P) % P) - 0.5 * P

for tic, P, T0, h, hp in [("349202681", 9.04078807, 1494.166719, 0.1513, 0.1870), ("453535118", 3.47619079, 1601.603065, 0.0608, 0.0600)]:
    x = pd.read_csv(OUT / f"gaia_{tic}_phases.csv")
    t = x.btjd.to_numpy(float); mag = x.g_mag.to_numpy(float)
    xp = wrap(t - T0, P)
    print("====", tic, "n", len(t))
    for tag, off, hh, pp, shmax in [("primary", xp, h, 4.0, 0.05), ("secondary", wrap(x["xs"].to_numpy(float), P), hp, 4.0, 0.10 if tic == "349202681" else 0.05)]:
        med = np.median(mag)
        best = None
        for sh in np.arange(-shmax, shmax + 0.0005, 0.0005):
            G = np.exp(-np.log(2) * np.minimum((np.abs(off - sh) / hh) ** pp, 700.0))
            S2 = np.sum(G * G)
            if S2 < 1e-9: continue
            A = np.sum(G * (mag - med)) / S2
            score = A * A * S2 if A > 0 else 0
            if best is None or score > best[0]:
                best = (score, sh, A, S2)
        score, sh, A, S2 = best
        G = np.exp(-np.log(2) * np.minimum((np.abs(off - sh) / hh) ** pp, 700.0))
        r = mag - med - A * G
        sig = 1.4826 * np.median(np.abs(r - np.median(r)))
        eA = sig / np.sqrt(S2)
        print("  %s: depth=%.4f +- %.4f mag (frac %.4f) shift=%+.4f d n_in(G>0.2)=%d SNR=%.1f resid_mad=%.4f" % (tag, A, eA, 1 - 10 ** (-0.4 * A), sh, int((G > 0.2).sum()), A / eA, sig))
