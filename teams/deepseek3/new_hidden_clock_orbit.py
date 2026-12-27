"""Weighted straight-line, parabola and stretched Keplerian light-time fits
to the nine clock O-C series, plus a vectorised 500-fake-series test.
"""
from __future__ import annotations
import numpy as np


def kepler_E(M, e, niter=14):
    """Solve Kepler E - e sin E = M by Newton (vectorised)."""
    E = M + e * np.sin(M) + 0.5 * e * e * np.sin(2 * M)
    for _ in range(niter):
        f = E - e * np.sin(E) - M
        E = E - f / (1.0 - e * np.cos(E))
    return E


def design_baseline(t, is_tess, quadratic=False):
    tg = (t - t.mean())
    cols = [np.ones(len(t)), tg / 1000.0]
    if quadratic:
        cols.append((tg / 1000.0) ** 2)
    if is_tess is not None:
        cols.append(np.asarray(is_tess, float))
    return np.column_stack(cols)


def weighted_chi2(A, y, sig, return_coef=False):
    w = 1.0 / sig
    co, *_ = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)
    r = (y - A @ co) / sig
    chi2 = float(r @ r)
    if return_coef:
        return chi2, co
    return chi2


def fit_linear_models(t, y, sig, is_tess):
    cl, col = weighted_chi2(design_baseline(t, is_tess, False), y, sig, True)
    cp, cop = weighted_chi2(design_baseline(t, is_tess, True), y, sig, True)
    return cl, cp, col, cop


def project_out(A, sw):
    """QR orthonormal basis for weighted nuisance columns A*sw."""
    Q, _ = np.linalg.qr(A * sw[:, None])
    return Q


def orbit_grid_real(t, y, sig, is_tess, Pgrid, egrid, phigrid):
    """Return chi2 grid shape (nP, ne, nphi) and the prepared objects."""
    N = len(t)
    sw = 1.0 / sig
    A = design_baseline(t, is_tess, False)
    Q = project_out(A, sw)
    yw = y * sw
    yperp = yw - Q @ (Q.T @ yw)
    sser = float(yperp @ yperp)
    xbase = 2.0 * np.pi * (t - t.mean())
    chi2 = np.empty((len(Pgrid), len(egrid), len(phigrid)))
    for ip, P in enumerate(Pgrid):
        M = (phigrid[None, :, None] + xbase[None, None, :] / P)
        e = egrid[:, None, None]
        E = kepler_E(M, e)
        b1 = np.cos(E) - e
        b2 = np.sqrt(1.0 - e * e) * np.sin(E)
        B = np.stack([b1 * sw[None, None, :], b2 * sw[None, None, :]], axis=-1)  # (ne,nphi,N,2)
        # project out nuisance
        B = B - np.einsum("ni,...ij->...nj", Q, np.einsum("ni,...nj->...ij", Q, B))
        h11 = np.einsum("...i,...i->...", B[..., 0], B[..., 0])
        h22 = np.einsum("...i,...i->...", B[..., 1], B[..., 1])
        h12 = np.einsum("...i,...i->...", B[..., 0], B[..., 1])
        v1 = np.einsum("...i,i->...", B[..., 0], yperp)
        v2 = np.einsum("...i,i->...", B[..., 1], yperp)
        det = h11 * h22 - h12 * h12
        chi2[ip] = sser - (h22 * v1 * v1 - 2 * h12 * v1 * v2 + h11 * v2 * v2) / det
    return chi2, dict(Q=Q, sw=sw, yperp=yperp, sser=sser, tmid=t.mean())


def orbit_grid_fakes(t, Yw_perp, sig, is_tess, Pgrid, egrid, phigrid, sserF, Q):
    """For a set of fake series already weighted/projected.

    Yw_perp: (F,N) weighted y projected off nuisance A.
    Returns grid array (nP,ne,nphi,F) of chi2 and best.
    """
    nP, ne, nphi = len(Pgrid), len(egrid), len(phigrid)
    F = Yw_perp.shape[0]
    sw = 1.0 / sig
    xbase = 2.0 * np.pi * (t - t.mean())
    best = np.full(F, np.inf)
    best_idx = np.zeros((F, 3), int)
    for ip, P in enumerate(Pgrid):
        M = (phigrid[None, :, None] + xbase[None, None, :] / P)
        e = egrid[:, None, None]
        E = kepler_E(M, e)
        b1 = np.cos(E) - e
        b2 = np.sqrt(1.0 - e * e) * np.sin(E)
        B = np.stack([b1 * sw[None, None, :], b2 * sw[None, None, :]], axis=-1)
        B = B - np.einsum("ni,...ij->...nj", Q, np.einsum("ni,...nj->...ij", Q, B))
        Mc = ne * nphi
        Bf = B.reshape(Mc, len(t), 2)
        h11 = np.einsum("mn,mn->m", Bf[..., 0], Bf[..., 0])
        h22 = np.einsum("mn,mn->m", Bf[..., 1], Bf[..., 1])
        h12 = np.einsum("mn,mn->m", Bf[..., 0], Bf[..., 1])
        det = h11 * h22 - h12 * h12
        v1 = Bf[..., 0].reshape(Mc, len(t)) @ Yw_perp.T  # (Mc,F)
        v2 = Bf[..., 1].reshape(Mc, len(t)) @ Yw_perp.T
        c2 = sserF[None, :] - (h22[:, None] * v1 * v1 - 2 * h12[:, None] * v1 * v2 +
                               h11[:, None] * v2 * v2) / det[:, None]
        j = np.argmin(c2, axis=0)  # (F,)
        mn = c2[j, np.arange(F)]
        upd = mn < best
        best[upd] = mn[upd]
        for f in np.where(upd)[0]:
            jj = j[f]
            best_idx[f] = (ip, jj // nphi, jj % nphi)
    return best, best_idx


def model_baseline(t, co, tmean, is_tess, quadratic=False):
    """Baseline model with coefficient vector matching design_baseline."""
    x = (t - tmean) / 1000.0
    vals = [np.ones(len(t)), x]
    if quadratic:
        vals.append(x * x)
    if is_tess is not None:
        vals.append(np.asarray(is_tess, float))
    out = np.zeros(len(t))
    for c, v in zip(co, vals):
        out += c * v
    return out


def orbit_model_full(t, params, tmean, is_tess):
    """params: P, e, phi0, then linear coefficients for [1,x,I_tess,C,D]."""
    P, e, phi0 = params[:3]
    co = params[3:]
    x = (t - tmean) / 1000.0
    M = 2 * np.pi * (t - tmean) / P + phi0
    E = kepler_E(M, e)
    b1 = np.cos(E) - e
    b2 = np.sqrt(1 - e * e) * np.sin(E)
    A = np.column_stack([np.ones(len(t)), x, np.asarray(is_tess, float), b1, b2])
    return A @ co


def orbit_chi2_fixed(t, y, sig, is_tess, P, e, phi0):
    """Weighted chi2 and linear coefficients for fixed P,e,phi0."""
    A = design_baseline(t, is_tess, False)
    M = 2 * np.pi * (t - t.mean()) / P + phi0
    E = kepler_E(M, e)
    b1 = np.cos(E) - e
    b2 = np.sqrt(1 - e * e) * np.sin(E)
    X = np.column_stack([A, b1, b2])
    w = 1.0 / sig
    co, *_ = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)
    r = (y - X @ co) / sig
    return float(r @ r), co
