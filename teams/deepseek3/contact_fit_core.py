"""Weighted linear fit of differential-correction contact models to TIC 322159738.

Data are the two permitted GPT r15 light curves.  The independent noise
sigmas are the point residuals of a 12-harmonic Fourier fit (plus a cubic
per sector), measured in contact_data_diag.py.  For a fixed physical curve S,
the model is  poly_s(t) + beta * [S(phase)-1]  with a separate cubic baseline
per sector and one shared pair light share beta.  The sector-19 30-minute
integration is represented by a symmetric phase boxcar.
"""
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
P = 0.25804628
SIGMA = {"s19": 0.0031486638, "s59": 0.0050025223}
PH0 = {"s19": 0.036375, "s59": 0.033925}
EXPTIME_D = {"s19": 0.020833333, "s59": 0.000555556}


def periodic_interp(grid_flux, ph):
    n = len(grid_flux)
    x = np.arange(n) / n
    xx = np.r_[x - 1, x, x + 1]
    ff = np.r_[grid_flux, grid_flux, grid_flux]
    return np.interp(ph, xx, ff)


def boxcar_phase(grid_flux, ph, width_phase, nsub=31):
    offsets = (np.arange(nsub) + 0.5) / nsub - 0.5
    acc = np.zeros_like(ph, dtype=float)
    for off in offsets:
        acc += periodic_interp(grid_flux, (ph + off * width_phase) % 1.0)
    return acc / nsub


def align_model(grid_flux):
    """Shift a periodic model so its deepest minimum is at phase 0."""
    c = np.asarray(grid_flux, float)
    c = c / c.mean()
    k = int(np.argmin(c))
    return np.roll(c, -k)


def load_segments():
    s19 = np.genfromtxt(ROOT.parent / "gpt" / "contact_19.csv", delimiter=",", names=True)
    s59 = np.genfromtxt(ROOT.parent / "gpt" / "contact_59.csv", delimiter=",", names=True)
    t19, f19 = np.asarray(s19["btjd"], float), np.asarray(s19["r15"], float)
    keep = ~((t19 >= 1818.55) & (t19 <= 1819.80))
    t19, f19 = t19[keep], f19[keep]
    t59, f59 = np.asarray(s59["btjd"], float), np.asarray(s59["r15"], float)
    segs = []
    for name, t, f in [("s19", t19, f19), ("s59", t59, f59)]:
        y = f / np.mean(f)
        tc = (t - np.mean(t)) / (0.5 * (t.max() - t.min()))
        B = np.column_stack([np.ones_like(tc), tc, tc**2, tc**3])
        ph = (t / P - PH0[name]) % 1.0
        segs.append(dict(name=name, t=t, y=y, ph=ph, B=B, sigma=SIGMA[name], weight=1.0 / SIGMA[name] ** 2, exptime=EXPTIME_D[name]))
    return segs


def model_components(segs, grid_flux, smooth=True, include_s19=True):
    S = align_model(grid_flux)
    ws = []
    for seg in segs:
        if seg["name"] == "s19":
            w = boxcar_phase(S, seg["ph"], seg["exptime"] / P) if smooth else periodic_interp(S, seg["ph"])
            w = w - 1.0
        else:
            w = periodic_interp(S, seg["ph"]) - 1.0
        ws.append(w)
    return ws


def build_linear(segs, ws=None, include_s19=True):
    Ys, Bs, Ws, weight_blocks = [], [], [], []
    for seg, w in zip(segs, ws):
        if seg["name"] == "s19" and not include_s19:
            continue
        Ys.append(seg["y"]); Bs.append(seg["B"]); Ws.append(w); weight_blocks.append(np.full(len(seg["y"]), seg["weight"]))
    Y = np.concatenate(Ys); W = np.concatenate(Ws); weight = np.concatenate(weight_blocks)
    # Block-diagonal per-sector cubic baselines (separate coefficients for s19 and s59).
    B = np.zeros((len(Y), sum(b.shape[1] for b in Bs)))
    off = 0; col = 0
    for b in Bs:
        B[off:off + len(b), col:col + b.shape[1]] = b
        off += len(b); col += b.shape[1]
    return Y, B, W, weight


def weighted_fit(X, y, w):
    sw = np.sqrt(w)
    c, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    r = y - X @ c
    return c, float(np.sum(w * r**2)), r


def score(grid_flux, segs=None, free_beta=True, fixed_beta=None, smooth=True, include_s19=True, seps=None):
    if segs is None:
        segs = load_segments()
    ws = model_components(segs, grid_flux, smooth=smooth)
    Y, B, W, weight = build_linear(segs, ws, include_s19=include_s19)
    out = {"n": len(Y)}
    if free_beta:
        c, chi2, r = weighted_fit(np.column_stack([B, W]), Y, weight)
        beta = float(c[-1]); bcoef = c[:-1]
    else:
        beta = float(fixed_beta)
        c, chi2, r = weighted_fit(B, Y - beta * W, weight)
        bcoef = c
    out.update(beta=beta, chi2=chi2, dof=int(len(Y) - B.shape[1] - (1 if free_beta else 0)),
               chi2red=chi2 / (len(Y) - B.shape[1] - (1 if free_beta else 0)),
               rms=float(np.sqrt(np.mean(r**2))))
    # sector diagnostics
    off = 0
    for seg in segs:
        if seg["name"] == "s19" and not include_s19:
            continue
        n = len(seg["y"])
        out[seg["name"] + "_chi2"] = float(np.sum(seg["weight"] * r[off:off + n] ** 2))
        out[seg["name"] + "_rms"] = float(np.sqrt(np.mean(r[off:off + n] ** 2)))
        off += n
    return out
