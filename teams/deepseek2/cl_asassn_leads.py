"""48-ds2-a: ASAS-SN per-season eclipse depth for TIC 19492883 at its true TESS period."""
import sys, pathlib
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import load_asassn, ROOT
from kt_tess_model import profile
OUT = ROOT / "asassn_season_19492883.csv"
P = 16.00459786; T0 = 1528.290593
OFF2 = -4.45131   # secondary centre = primary centre + OFF2
HP = 0.0573; PP = 2.45; HS = 0.0421; PS = 2.9

def wrap(x, P): return ((x + 0.5 * P) % P) - 0.5 * P

def local_fit(t, m, off, h, p, shift_max, base_mask, step=0.002):
    base = float(np.median(m[base_mask])) if base_mask.sum() >= 10 else float(np.median(m))
    d = m - base
    sig = 1.4826 * np.median(np.abs(d[base_mask] - np.median(d[base_mask]))) if base_mask.sum() >= 10 else 1.4826 * np.median(np.abs(d - np.median(d)))
    best = None
    for sh in np.arange(-shift_max, shift_max + step / 2, step):
        G = profile(wrap(off - sh, P), h, p)
        S2 = np.sum(G * G)
        if S2 < 1e-12: continue
        A = np.sum(G * d) / S2
        score = A * A * S2 if A > 0 else 0.0
        if best is None or score > best[0]:
            best = (score, sh, A, S2)
    if best is None:
        return dict(baseline=base, sig_oot=float(sig), shift_d=np.nan, shift_h=np.nan, depth_mag=np.nan, e_depth_mag=np.nan, snr=np.nan, n_in=0, n_eff=0.0, n=len(t))
    score, sh, A, S2 = best
    G = profile(wrap(off - sh, P), h, p)
    return dict(baseline=base, sig_oot=sig, shift_d=float(sh), shift_h=float(sh * 24), depth_mag=float(A), e_depth_mag=float(sig / np.sqrt(S2)), snr=float(A * np.sqrt(S2) / sig), n_in=int((G > 0.2).sum()), n_eff=float(np.sum(G) ** 2 / S2), n=len(t))

rows = []
d = load_asassn("19492883", quality0=True)
print("ASAS-SN 19492883 n", len(d), d.band.value_counts().to_dict())
for band in ["g", "V"]:
    x = d[d.band == band].copy().sort_values("btjd").reset_index(drop=True)
    med = np.median(x.mag); mad = 1.4826 * np.median(np.abs(x.mag - med))
    x = x[(x.mag > med - 8 * mad) & (x.mag < med + 0.8)].reset_index(drop=True)
    ts = np.sort(x.btjd.to_numpy(float)); br = np.where(np.diff(ts) > 60.0)[0]; starts = np.r_[ts[0], ts[br + 1]]
    x["sid"] = np.searchsorted(starts, x.btjd.to_numpy(float), side="right") - 1
    print("==", band, "n kept", len(x), "seasons", len(starts))
    for s, sub in x.groupby("sid"):
        if len(sub) < 20: continue
        t = sub.btjd.to_numpy(float); m = sub.mag.to_numpy(float)
        xp = wrap(t - T0, P); xs = wrap(xp - OFF2, P)
        base_mask = (np.abs(xp) > 0.07 * P) & (np.abs(xs) > 0.07 * P)
        for which, off, h, p in [("P", xp, HP, PP), ("S", xs, HS, PS)]:
            r = local_fit(t, m, off, h, p, 0.10, base_mask)
            r.update(tic="19492883", band=band, season=int(s), which=which, t_mean=float(t.mean()), t_start=float(t.min()), t_end=float(t.max()))
            rows.append(r)
            print("  %s s%2d n=%4d nin=%2d neff=%4.1f tmid=%7.1f shift=%+5.2fh depth=%+.4f+-%.4f mag snr=%+5.1f sig=%.4f" % (which, s, r["n"], r["n_in"], r["n_eff"], r["t_mean"], r["shift_h"], r["depth_mag"], r["e_depth_mag"], r["snr"], r["sig_oot"]), flush=True)
pd.DataFrame(rows).to_csv(OUT, index=False)
print("saved", OUT)

# simple trend stats for valid seasons
f = pd.DataFrame(rows)
def wls(x, y, e):
    x = np.asarray(x, float); y = np.asarray(y, float); e = np.asarray(e, float); m = np.isfinite(x) & np.isfinite(y) & (e > 0); x, y, e = x[m], y[m], e[m]
    W = 1/e**2; S=W.sum(); Sx=(W*x).sum(); Sy=(W*y).sum(); Sxx=(W*x*x).sum(); Sxy=(W*x*y).sum(); det=S*Sxx-Sx*Sx
    b=(S*Sxy-Sx*Sy)/det; eb=np.sqrt(S/det); return b, eb, b/eb, Sy/S, 1/np.sqrt(S), len(x)
for band in ["g", "V"]:
    for which in ["P", "S"]:
        q = f[(f.band == band) & (f.which == which) & (f.n_in >= 4) & (f.depth_mag > 0) & (f.depth_mag / f.e_depth_mag > 2)].sort_values("t_mean")
        if len(q) >= 2:
            b, eb, sg, mean, em, n = wls(q.t_mean, q.depth_mag, q.e_depth_mag)
            print("TREND %s %s n=%d seasons=%s slope=%+.4g+-%.3g mag/day (%+.1f sig) mean=%.4f+-%.4f mag" % (band, which, n, list(q.season.astype(int)), b, eb, sg, mean, em))
        else:
            print("TREND %s %s no valid seasons" % (band, which))
