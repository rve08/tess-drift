"""Joint two-pair shared-period timing model for job 26-ds2-b-five-laps.

For fixed (P_out, e, phi0) the model is linear in the coefficients:

  delay_A = baseline_A(t) + cA1*(cos E - e) + cA2*sqrt(1-e^2) sin E
  delay_B = baseline_B(t) + cB1*(cos E - e) + cB2*sqrt(1-e^2) sin E

The two pairs share the outer period, eccentricity and outer phase, but
have independent amplitudes/linear combinations (so both the anti-phase
light-travel term and an in-phase pull term can be represented).
Baselines are independent per pair: constant, slope, TESS offset, V offset.
"""
from __future__ import annotations
import numpy as np
from scipy.optimize import least_squares


def kepler_E(M, e, niter=14):
    E = M + e * np.sin(M) + 0.5 * e * e * np.sin(2 * M)
    for _ in range(niter):
        f = E - e * np.sin(E) - M
        E = E - f / (1.0 - e * np.cos(E))
    return E


def build_baseline(t, is_tess, is_v, t0):
    """Adaptive nuisance baseline per pair: const, slope, TESS, V offsets."""
    cols = [np.ones(len(t)), (t - t0) / 1000.0]
    if 0 < is_tess.sum() < len(t):
        cols.append(is_tess.astype(float))
    if 0 < is_v.sum() < len(t):
        cols.append(is_v.astype(float))
    B = np.column_stack(cols)
    # drop duplicate / constant columns (keep at least const + slope)
    keep = [0, 1]
    for j in range(2, B.shape[1]):
        if np.allclose(B[:, j], B[:, j - 1]):
            continue
        keep.append(j)
    return B[:, keep]


def prepare_pair(df, tic, pair, t0=None, err_max=None, snr_min=None):
    g = df[(df.tic.astype(str) == str(tic)) & (df.pair == pair)].copy()
    g = g[np.isfinite(g.delay_s) & np.isfinite(g.err_s) & (g.err_s > 0)].copy()
    if err_max is not None:
        g = g[g.err_s <= err_max]
    if snr_min is not None and 'snr' in g:
        g = g[(g.snr.fillna(0) > snr_min)]
    g = g.sort_values('t_ref').reset_index(drop=True)
    t = g.t_ref.to_numpy(float)
    if t0 is None:
        t0 = np.mean(t) if len(t) else 0.0
    is_tess = (g.instr.to_numpy() == 'TESS').astype(float)
    is_v = (g.band.astype(str).to_numpy() == 'V').astype(float)
    return g, dict(t=t, y=g.delay_s.to_numpy(float), sig=g.err_s.to_numpy(float),
                   is_tess=is_tess, is_v=is_v, B=build_baseline(t, is_tess, is_v, t0),
                   t0=t0, n=len(t))


def design_pair(d, P, e, phi):
    t = d['t']
    M = 2.0 * np.pi * (t - d['t0']) / P + phi
    E = kepler_E(M, e)
    b1 = np.cos(E) - e
    b2 = np.sqrt(1.0 - e * e) * np.sin(E)
    return np.column_stack([d['B'], b1, b2])


def chi2_pair(d, P, e, phi):
    X = design_pair(d, P, e, phi)
    w = 1.0 / d['sig']
    co, *_ = np.linalg.lstsq(X * w[:, None], d['y'] * w, rcond=None)
    r = (d['y'] - X @ co) * w
    return float(r @ r), co


def chi2_base(d):
    w = 1.0 / d['sig']
    co, *_ = np.linalg.lstsq(d['B'] * w[:, None], d['y'] * w, rcond=None)
    r = (d['y'] - d['B'] @ co) * w
    return float(r @ r), co


def grid_pair(d, Pgrid, EGRID, PHIGRID):
    """chi2 on (P,e,phi) grid for one pair (projection method)."""
    t, y, sig = d['t'], d['y'], d['sig']
    sw = 1.0 / sig
    Q, _ = np.linalg.qr(d['B'] * sw[:, None])
    yw = y * sw
    yperp = yw - Q @ (Q.T @ yw)
    sser = float(yperp @ yperp)
    xbase = 2.0 * np.pi * (t - d['t0'])
    chi2 = np.empty((len(Pgrid), len(EGRID), len(PHIGRID)))
    for ip, P in enumerate(Pgrid):
        M = PHIGRID[None, :, None] + xbase[None, None, :] / P
        e = EGRID[:, None, None]
        E = kepler_E(M, e)
        b1 = (np.cos(E) - e) * sw[None, None, :]
        b2 = (np.sqrt(1.0 - e * e) * np.sin(E)) * sw[None, None, :]
        B = np.stack([b1, b2], axis=-1)  # (ne,nphi,N,2)
        B = B - np.einsum('ni,...ij->...nj', Q, np.einsum('ni,...nj->...ij', Q, B))
        h11 = np.einsum('...i,...i->...', B[..., 0], B[..., 0])
        h22 = np.einsum('...i,...i->...', B[..., 1], B[..., 1])
        h12 = np.einsum('...i,...i->...', B[..., 0], B[..., 1])
        v1 = np.einsum('...i,i->...', B[..., 0], yperp)
        v2 = np.einsum('...i,i->...', B[..., 1], yperp)
        det = h11 * h22 - h12 * h12
        chi2[ip] = sser - (h22 * v1 * v1 - 2 * h12 * v1 * v2 + h11 * v2 * v2) / det
    return chi2, dict(Q=Q, sw=sw, yperp=yperp, sser=sser)


def refine_joint(pairdata, P0, e0, phi0):
    """Refine (P,e,phi) by variable projection (linear params solved exactly)."""
    pairs = list(pairdata.values())

    def resid(theta):
        P = np.exp(theta[0])
        e = theta[1]
        phi = theta[2]
        out = []
        for d in pairs:
            X = design_pair(d, P, e, phi)
            w = 1.0 / d['sig']
            co, *_ = np.linalg.lstsq(X * w[:, None], d['y'] * w, rcond=None)
            out.append((d['y'] - X @ co) * w)
        return np.concatenate(out)

    theta0 = np.array([np.log(P0), float(np.clip(e0, 0.0, 0.84)), float(phi0)])
    lo = np.array([np.log(20.0), 0.0, phi0 - 3 * np.pi])
    hi = np.array([np.log(10000.0), 0.85, phi0 + 3 * np.pi])
    try:
        sol = least_squares(resid, theta0, bounds=(lo, hi), max_nfev=400,
                            xtol=1e-11, ftol=1e-11)
        chi2 = float(sol.fun @ sol.fun)
        x = sol.x
        P = float(np.exp(x[0]))
        n = len(sol.fun)
        dof = max(1, n - 3)
        try:
            J = sol.jac
            cov = np.linalg.inv(J.T @ J) * max(1.0, chi2 / dof)
            perr = float(np.sqrt(max(cov[0, 0], 0.0)) * P)  # logP -> P
            eerr = float(np.sqrt(max(cov[1, 1], 0.0)))
            phierr = float(np.sqrt(max(cov[2, 2], 0.0)))
        except Exception:
            perr = eerr = phierr = np.nan
        coefs = {}
        for name, d in pairdata.items():
            X = design_pair(d, P, x[1], x[2])
            w = 1.0 / d['sig']
            co, *_ = np.linalg.lstsq(X * w[:, None], d['y'] * w, rcond=None)
            coefs[name] = co
        return dict(chi2=chi2, P=P, e=float(x[1]), phi=float(x[2]),
                    P_err=perr, e_err=eerr, phi_err=phierr,
                    coefs=coefs, success=bool(sol.success), nfev=int(sol.nfev),
                    n=n, theta0=theta0)
    except Exception as ex:
        return None


def select_starts(chi2grid, Pgrid, EGRID, PHIGRID, nstart=10, sep=0.05):
    flat = np.asarray(chi2grid).ravel()
    order = np.argsort(flat)
    picks = []
    for idx in order[:5000]:
        ip, ie, iph = np.unravel_index(idx, chi2grid.shape)
        P = Pgrid[ip]
        if any(abs(np.log(P / p[0])) < sep for p in picks):
            continue
        picks.append((float(P), float(EGRID[ie]), float(PHIGRID[iph]), float(flat[idx])))
        if len(picks) >= nstart:
            break
    return picks


def fit_laps(df, tic, Pgrid, EGRID, PHIGRID, err_max=None, snr_min=None, nstart=10,
             verbose=True):
    gs = {}
    t0 = None
    for pair in 'AB':
        g, d = prepare_pair(df, tic, pair, t0=t0, err_max=err_max, snr_min=snr_min)
        if t0 is None and len(g):
            t0 = float(np.mean(g.t_ref))
        gs[pair] = (g, d)
    # rebuild both baselines with the common t0
    pairdata = {}
    for pair in 'AB':
        g, d = gs[pair]
        d['B'] = build_baseline(d['t'], d['is_tess'], d['is_v'], t0)
        d['t0'] = t0
        pairdata[pair] = d
    chibase = 0.0
    for pair in 'AB':
        c, _ = chi2_base(pairdata[pair])
        chibase += c
    grids = {}
    for pair in 'AB':
        grids[pair], _ = grid_pair(pairdata[pair], Pgrid, EGRID, PHIGRID)
    total = grids['A'] + grids['B']
    starts = select_starts(total, Pgrid, EGRID, PHIGRID, nstart=nstart)
    refs = []
    for P0, e0, phi0, cg in starts:
        r = refine_joint(pairdata, P0, e0, phi0)
        if r is not None:
            refs.append(r)
    refs = sorted(refs, key=lambda r: r['chi2'])
    if not refs:
        return None
    best = refs[0]
    # best distinct period: at least 25 per cent away in period
    alt = None
    for r in refs[1:]:
        if abs(np.log(r['P'] / best['P'])) > np.log(1.25):
            alt = r
            break
    if alt is None:
        # refine best grid point in the distinct region
        mask = np.abs(np.log(Pgrid / best['P'])) > np.log(1.25)
        if mask.any():
            sub = total[mask]
            j = np.unravel_index(np.argmin(sub), sub.shape)
            ip2 = np.where(mask)[0][j[0]]
            r = refine_joint(pairdata, Pgrid[ip2], EGRID[j[1]], PHIGRID[j[2]])
            if r is not None:
                alt = r
    chi2b = {p: chi2_base(pairdata[p])[0] for p in 'AB'}
    # per-pair chi2 at best joint shape
    perpair = {}
    for p in 'AB':
        c, co = chi2_pair(pairdata[p], best['P'], best['e'], best['phi'])
        perpair[p] = dict(chi2=c, chi2_base=chi2b[p], dchi2=chi2b[p] - c,
                          coefs=co.tolist(), Bcols=pairdata[p]['B'].shape[1],
                          n=pairdata[p]['n'])
    out = dict(tic=tic, chi2_base=chibase, chi2_best=best['chi2'],
               dchi2=chibase - best['chi2'], n_total=sum(pairdata[p]['n'] for p in 'AB'),
               n_A=pairdata['A']['n'], n_B=pairdata['B']['n'],
               P=best['P'], P_err=best['P_err'], e=best['e'], e_err=best['e_err'],
               phi=best['phi'], phi_err=best['phi_err'],
               chi2_red=best['chi2'] / max(1, best['n'] - (2 * 4 + 4 + 3)),
               alt_P=alt['P'] if alt else np.nan,
               alt_e=alt['e'] if alt else np.nan,
               alt_chi2=alt['chi2'] if alt else np.nan,
               alt_dchi2=chibase - alt['chi2'] if alt else np.nan,
               grid_best=float(total.min()), perpair=perpair,
               best_coefs={p: best['coefs'][p].tolist() for p in 'AB'},
               starts=[(s[0], s[1], s[2], s[3]) for s in starts],
               pairdata_n=[pairdata[p]['n'] for p in 'AB'])
    if verbose:
        print(f"{tic}: N={out['n_total']} (A {out['n_A']}, B {out['n_B']}) "
              f"chi2base={chibase:.1f} bestchi2={best['chi2']:.1f} "
              f"dchi2={out['dchi2']:.1f} P={out['P']:.1f}+-{out['P_err']:.1f} "
              f"e={out['e']:.2f}+-{out['e_err']:.2f} "
              f"alt={out['alt_P']:.1f} altchi2={out['alt_chi2']:.1f}", flush=True)
        for p in 'AB':
            print('   ', p, perpair[p])
    return out, pairdata, total
