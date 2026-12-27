"""Harmonic-template block timing for 25-ds-a-clock-nine (prototype)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.optimize import least_squares, minimize_scalar
import new_hidden_clock_lib as L


def build_template_design(phase, band, nband, Ks, mb_index, n_mb):
    """phase in cycles; band int array; mb_index (block* nband+band) mapped to 0..n_mb-1."""
    cols = []
    for b in range(nband):
        m = band == b
        K = Ks[b]
        for k in range(1, K + 1):
            cols.append(np.where(m, np.cos(2 * np.pi * k * phase), 0.0))
            cols.append(np.where(m, np.sin(2 * np.pi * k * phase), 0.0))
    for j in range(n_mb):
        cols.append((mb_index == j).astype(float))
    return np.column_stack(cols)


def split_coeffs(coef, Ks):
    """Return per-band harmonic coefficient arrays and the block-band constants."""
    out = []
    pos = 0
    for K in Ks:
        out.append(coef[pos:pos + 2 * K].reshape(K, 2))
        pos += 2 * K
    return out, coef[pos:]


def template_eval(coefs, phase, band, nband, Ks):
    val = np.zeros(len(phase))
    for b in range(nband):
        m = band == b
        if not m.any():
            continue
        ph = 2 * np.pi * phase[m]
        c = coefs[b]
        v = np.zeros(m.sum())
        for k in range(Ks[b]):
            v += c[k, 0] * np.cos((k + 1) * ph) + c[k, 1] * np.sin((k + 1) * ph)
        val[m] = v
    return val


def fit_template(t, y, sig, band, nband, phase0, Ks, block, nblock):
    """Fit template harmonics plus one constant per (block, band)."""
    mb_index = block * nband + band
    uniq, inv = np.unique(mb_index, return_inverse=True)
    n_mb = len(uniq)
    # group labels for compact constants: remap block,band? we can just use inverse
    X = build_template_design(phase0, band, nband, Ks, inv, n_mb)
    w = 1.0 / sig
    coef, *_ = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)
    model = X @ coef
    harm, consts = split_coeffs(coef, Ks)
    # constants indexed by compact unique id
    const_map = {}
    for j, u in enumerate(uniq):
        m = block == (u // nband)
        b = u % nband
        const_map[(int(u // nband), int(b))] = float(consts[j])
    return harm, const_map, model


def block_delay_fit(t, y, sig, band, block, harm, Ks, P, max_frac=0.25):
    """Fit delay for one block; return dict including formal error and chi2."""
    bands_here = np.unique(band)
    D_grid = np.linspace(-max_frac, max_frac, 241) * P * 86400.0

    def chi2_of(D):
        ph = t / P - D / (P * 86400.0)
        v = template_eval(harm, ph, band, len(Ks), Ks)
        r = y - v
        c2 = 0.0
        for b in bands_here:
            m = band == b
            w = 1.0 / sig[m] ** 2
            mu = np.sum(w * r[m]) / np.sum(w)
            c2 += np.sum(w * (r[m] - mu) ** 2)
        return c2

    chis = np.array([chi2_of(D) for D in D_grid])
    j = int(np.nanargmin(chis))
    lo = D_grid[max(0, j - 2)]
    hi = D_grid[min(len(D_grid) - 1, j + 2)]
    D0 = D_grid[j]

    # parameters: D, then one constant per band present
    def resid(p):
        D = p[0]
        ph = t / P - D / (P * 86400.0)
        v = template_eval(harm, ph, band, len(Ks), Ks)
        r = y - v
        out = r.copy()
        for ib, b in enumerate(bands_here):
            m = band == b
            out[m] = r[m] - p[1 + ib]
        return out / sig

    p0 = [D0] + [0.0] * len(bands_here)
    sol = least_squares(resid, p0, bounds=([D_grid[0]] + [-np.inf] * len(bands_here),
                                           [D_grid[-1]] + [np.inf] * len(bands_here)),
                        max_nfev=100, xtol=1e-10, ftol=1e-10)
    D = float(sol.x[0])
    r = sol.fun
    chi2 = float(r @ r)
    n = len(t)
    dof = max(1, n - len(p0))
    chi2red = chi2 / dof
    J = sol.jac
    try:
        cov = np.linalg.inv(J.T @ J)
        # Flux errors are normalised per sector (median 1); always scale the
        # covariance by the reduced chi2 so the delay error is the physical
        # residual-based error in seconds.
        varD = cov[0, 0] * max(chi2red, 1e-12)
        err = float(np.sqrt(max(varD, 0.0)))
    except Exception:
        err = float("nan")
    return dict(D=D, err=err, chi2=chi2, chi2red=chi2red, n=n, nbands=len(bands_here),
                success=bool(sol.success), Dgrid=D0)


def run_alignment(t, y, sig, band, block, nblock, Ks, P, iters=8, verbose=False):
    """Alternate template and per-block delay fits."""
    nband = len(Ks)
    D = np.zeros(nblock)
    harm = None
    for it in range(iters):
        phase = t / P - D[block] / (P * 86400.0)
        harm, cmap, model = fit_template(t, y, sig, band, nband, phase, Ks, block, nblock)
        newD = np.full(nblock, np.nan)
        errs = np.full(nblock, np.nan)
        for m in range(nblock):
            sel = block == m
            if sel.sum() == 0:
                continue
            r = block_delay_fit(t[sel], y[sel], sig[sel], band[sel], block[sel], harm, Ks, P)
            newD[m] = r["D"]
            errs[m] = r["err"]
        # gauge: keep mean delay zero by shifting template (re-fit template next iter)
        mu = np.nanmean(newD)
        # shift template by +mu? simply subtract mu from D; template will follow next iter
        D = newD - mu
        if verbose:
            print(" iter", it, "meanD", round(mu, 1), "rms grace", np.round(newD - newD.mean(), 1))
    # final template fit with final D
    phase = t / P - D[block] / (P * 86400.0)
    harm, cmap, model = fit_template(t, y, sig, band, nband, phase, Ks, block, nblock)
    # shift template so deepest minimum of reference band is at phase 0
    ref = int(np.argmax([np.sum(band == b) for b in range(nband)]))
    ph_grid = np.linspace(0, 1, 20001)[:-1]
    vv = template_eval(harm, ph_grid, np.full(len(ph_grid), ref), ref + 1, Ks[:1] if False else Ks)
    # template_eval expects bands of full nband; simpler direct eval for ref
    c = harm[ref]
    v = np.zeros(len(ph_grid))
    for k in range(Ks[ref]):
        v += c[k, 0] * np.cos(2 * np.pi * (k + 1) * ph_grid) + c[k, 1] * np.sin(2 * np.pi * (k + 1) * ph_grid)
    jm = int(np.argmin(v))
    phi_min = ph_grid[jm]
    # adjust delays and template: D' = D + phi_min*P*86400 ; W'=W(phi+phi_min)
    shift = phi_min
    newharm = []
    for b in range(nband):
        K = Ks[b]
        c = harm[b]
        newc = np.zeros_like(c)
        for k in range(K):
            kk = k + 1
            # cos(k x + k s) etc
            a, bb = c[k]
            # a cos(kx+ks)+b sin(kx+ks) = (a cos ks + b sin ks) cos kx + (-a sin ks + b cos ks) sin kx
            newc[k, 0] = a * np.cos(2 * np.pi * kk * shift) + bb * np.sin(2 * np.pi * kk * shift)
            newc[k, 1] = -a * np.sin(2 * np.pi * kk * shift) + bb * np.cos(2 * np.pi * kk * shift)
        newharm.append(newc)
    D_out = D + shift * P * 86400.0
    # per-block errors with new template (D unchanged by shift? model W'(phi - D'/(P*86400)) same)
    errs = np.full(nblock, np.nan)
    chi2s = np.full(nblock, np.nan)
    ns = np.zeros(nblock, int)
    for m in range(nblock):
        sel = block == m
        if sel.sum() == 0:
            continue
        rr = block_delay_fit(t[sel], y[sel], sig[sel], band[sel], block[sel], newharm, Ks, P)
        errs[m] = rr["err"]; chi2s[m] = rr["chi2"]; ns[m] = rr["n"]
    return dict(D=D_out, err=errs, chi2=chi2s, n=ns, harm=newharm,
                phi_min=phi_min, chi2red=None)
