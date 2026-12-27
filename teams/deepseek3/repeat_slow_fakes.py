"""48-ds3-a: repeat the TIC 108039145 eclipse-clock test with correct
chi-square normalisation and 500 fakes per null family.

Own code and own ASAS-SN light curve (cache/slower_pair/asassn_C.csv).
The original slower_pair_clock.py returned the raw RSS reduction
(r0@r0 - r@r), which is not a chi-square; here it is divided by the
residual variance (right error) and a scan statistic is calibrated with
fake series.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

TEAM = Path(__file__).resolve().parent
D = TEAM / "cache" / "slower_pair"
PIN = 0.87490
KK = 20
PGRID = np.geomspace(100.0, 5000.0, 800)
NFAKE = 500
IDX_1750 = int(np.argmin(abs(PGRID - 1750)))
IDX_1702 = int(np.argmin(abs(PGRID - 1702)))


def load_band(band):
    a = pd.read_csv(D / "asassn_C.csv", comment="#")
    a = a[(a.quality == 0) & (a.detected == 1) & (a.band == band)].copy()
    t = a.bjd.to_numpy(float) - 2457000.0
    y = a.mag.to_numpy(float).copy()
    cam = a.camera.to_numpy()
    return t, y, cam


def base_design(t, cam):
    ph = (t / PIN) % 1.0
    cols = [np.ones(len(t)), (t - np.median(t)) / 1000.0]
    for k in range(1, KK + 1):
        cols += [np.cos(2 * np.pi * k * ph), np.sin(2 * np.pi * k * ph)]
    for c in sorted(set(cam))[1:]:
        cols.append((cam == c).astype(float))
    return np.column_stack(cols), ph


def fit_base(t, y, cam):
    X, ph = base_design(t, cam)
    q = np.linalg.lstsq(X, y, rcond=None)[0]
    der = np.zeros(len(t))
    for k in range(1, KK + 1):
        der += 2 * np.pi * k * (
            -q[2 + 2 * (k - 1)] * np.sin(2 * np.pi * k * ph)
            + q[3 + 2 * (k - 1)] * np.cos(2 * np.pi * k * ph)
        )
    tc = (t - np.median(t)) / 1000.0
    X = np.column_stack([X, der * tc])
    q = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ q
    dof = len(t) - np.linalg.matrix_rank(X)
    s2 = float(r @ r / dof)
    return X, der, q, r, s2, dof


class Scan:
    """Projection of the two timing columns for every P onto X-perp."""

    def __init__(self, t, X, der):
        self.N = len(t)
        Q, _ = np.linalg.qr(X)
        self.Q = Q
        p0 = (t - t.min())
        self.V = np.empty((len(PGRID), self.N, 2))
        self.Ginv = np.empty((len(PGRID), 2, 2))
        Psec = PIN * 86400.0
        for i, P in enumerate(PGRID):
            cc = np.cos(2 * np.pi * p0 / P)
            ss = np.sin(2 * np.pi * p0 / P)
            U = np.column_stack([der * cc / Psec, der * ss / Psec])
            V = U - Q @ (Q.T @ U)
            self.V[i] = V
            self.Ginv[i] = np.linalg.inv(V.T @ V)

    def delta_many(self, Y):
        """Y: N x F; returns F x len(PGRID) RSS reductions."""
        R = Y - self.Q @ (self.Q.T @ Y)
        out = np.empty((Y.shape[1], len(PGRID)))
        for i in range(len(PGRID)):
            c = self.V[i].T @ R  # 2 x F
            out[:, i] = np.einsum("if,ij,jf->f", c, self.Ginv[i], c)
        return out


def block_permute(r, t, L, rng):
    o = np.argsort(t)
    ts = t[o]
    rs = r[o]
    starts = np.floor((ts - ts.min()) / L).astype(int)
    blocks = [rs[starts == b] for b in np.unique(starts)]
    order = rng.permutation(len(blocks))
    out_sorted = np.empty_like(rs)
    pos = 0
    for j in order:
        n = len(blocks[j])
        out_sorted[pos:pos + n] = blocks[j]
        pos += n
    assert pos == len(rs)
    out = np.empty_like(r)
    out[o] = out_sorted
    return out


def run_band(band, seed=20261226):
    t, y, cam = load_band(band)
    X, der, q, r0, s2, dof = fit_base(t, y, cam)
    sc = Scan(t, X, der)
    d_obs = sc.delta_many(y[:, None])[0]
    imax = int(np.argmax(d_obs))
    Pbest = float(PGRID[imax])
    Psec = PIN * 86400.0
    p0 = t - t.min()
    U = np.column_stack([
        der * np.cos(2 * np.pi * p0 / Pbest) / Psec,
        der * np.sin(2 * np.pi * p0 / Pbest) / Psec,
    ])
    XA = np.column_stack([X, U])
    qA = np.linalg.lstsq(XA, y, rcond=None)[0]
    rA = y - XA @ qA
    dofA = len(t) - np.linalg.matrix_rank(XA)
    s2A = float(rA @ rA / dofA)
    mu_base = X @ q
    mu_alt = XA @ qA
    res_base = y - mu_base
    res_alt = y - mu_alt
    # residual variance of alt fit is smaller; for scaled chi2 of a fake we
    # always use that fake's own base-fit residual variance.
    tau_obs = np.sqrt(s2)  # sigma_eff of the base fit, mag

    rng = np.random.default_rng(seed + sum(map(ord, band)))
    families = ["white", "blocks30_base", "blocks30_alt", "blocks90_alt",
                "blocks200_alt"]
    Y = {f: np.empty((len(t), NFAKE)) for f in families}
    for fi in range(NFAKE):
        Y["white"][:, fi] = mu_base + rng.normal(0.0, tau_obs, len(t))
        Y["blocks30_base"][:, fi] = mu_base + block_permute(res_base, t, 30.0, rng)
        Y["blocks30_alt"][:, fi] = mu_base + block_permute(res_alt, t, 30.0, rng)
        Y["blocks90_alt"][:, fi] = mu_base + block_permute(res_alt, t, 90.0, rng)
        Y["blocks200_alt"][:, fi] = mu_base + block_permute(res_alt, t, 200.0, rng)

    pinvX = np.linalg.pinv(X)
    out = {
        "band": band, "n": int(len(t)), "KK": KK,
        "dof": int(dof), "p_base": int(X.shape[1]),
        "rms_base_mag": float(np.sqrt(s2)),
        "raw_delta_at_best": float(d_obs[imax]),
        "raw_delta_at_1750": float(d_obs[IDX_1750]),
        "dchi2_at_best": float(d_obs[imax] / s2),
        "dchi2_at_1750": float(d_obs[IDX_1750] / s2),
        "dchi2_at_1702": float(d_obs[IDX_1702] / s2),
        "Pbest": Pbest,
        "rms_alt_mag": float(np.sqrt(s2A)),
        "K_seconds_at_best": None,
        "families": {},
    }
    # amplitude at best period from the linear fit
    out["K_seconds_at_best"] = float(
        np.hypot(qA[-2], qA[-1]))
    Tfix_1750 = {}
    for f in families:
        YY = Y[f]
        Qb = pinvX @ YY  # p x F
        XtY = X.T @ YY
        rss = np.sum(YY * YY, axis=0) - np.sum(Qb * XtY, axis=0)
        s2f = np.maximum(rss, 1e-30) / dof
        D = sc.delta_many(YY)
        Tmax = D.max(axis=1) / s2f
        T1750 = D[:, IDX_1750] / s2f
        T1702 = D[:, IDX_1702] / s2f
        Tfix_1750[f] = T1750
        out["families"][f] = {
            "Tmax_obs": float(out["dchi2_at_best"]),
            "p_max": float((np.sum(Tmax >= out["dchi2_at_best"]) + 1) / (NFAKE + 1)),
            "n_ge": int(np.sum(Tmax >= out["dchi2_at_best"])),
            "median": float(np.median(Tmax)),
            "p95": float(np.percentile(Tmax, 95)),
            "max": float(Tmax.max()),
            "p_fixed_1750": float((np.sum(T1750 >= out["dchi2_at_1750"]) + 1) / (NFAKE + 1)),
            "p_fixed_1702": float((np.sum(T1702 >= out["dchi2_at_1702"]) + 1) / (NFAKE + 1)),
            "Tmax_fakes": None,
        }
        np.save(TEAM / f"repeat_slow_T_{band}_{f}.npy", Tmax)
    return out, Y, sc, s2, dof, Pbest


if __name__ == "__main__":
    res = {}
    for band in ["g", "V"]:
        print("=== band", band, flush=True)
        out, Y, sc, s2, dof, Pbest = run_band(band)
        res[band] = out
        d_obs = sc.delta_many(load_band(band)[1][:, None])[0]
        np.savez(TEAM / f"repeat_slow_scan_{band}.npz", dchi2=d_obs / s2, P=PGRID)
        print(json.dumps({k: v for k, v in out.items() if k != "families"}, indent=1))
        print(json.dumps(out["families"], indent=1))
    (TEAM / "repeat_slow_fakes_summary.json").write_text(json.dumps(res, indent=1))
