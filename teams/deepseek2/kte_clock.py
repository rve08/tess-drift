"""Clock-only free-period scan for 71-ds2-a-kill-the-eight (no Gaia input)."""
from __future__ import annotations
import json, sys, time
import numpy as np
import pandas as pd
import kte_lib as L

FEATS = ['pri', 'sec', 'top1', 'top2']
WIN = 0.08
PMIN, PMAX = 20.0, 300.0


def chunk_times(tic, flux, df, P):
    """Rebuild the window-selected cadence times for every row of the shift table."""
    st = L.load_star(tic, flux)
    t, s = st['t'], st['sec']
    out = []
    for _, r in df.iterrows():
        m = s == int(r.sector)
        tt = t[m]
        mid = 0.5 * (tt.min() + tt.max())
        sel = (tt < mid) if int(r.half) == 0 else (tt >= mid)
        tt = tt[sel]
        phi = (tt / P) % 1.0
        dphi = ((phi - float(r.feature_phase) + 0.5) % 1.0) - 0.5
        tw = tt[np.abs(dphi) <= WIN]
        out.append(tw)
    return out


def wave_cols(chunks, P):
    C = np.empty(len(chunks)); S = np.empty(len(chunks))
    for i, tw in enumerate(chunks):
        a = 2 * np.pi * tw / P
        C[i] = np.cos(a).mean(); S[i] = np.sin(a).mean()
    return C, S


def build_null(df, feats=FEATS, t0=None, deg=1):
    n = len(df)
    if t0 is None:
        t0 = float(np.average(df.t_mean, weights=1 / df.err_s ** 2))
    dt = (df.t_mean.to_numpy(float) - t0) / 1000.0
    cols = []
    for f in feats:
        m = (df.feature == f).to_numpy().astype(float)
        for d in range(deg + 1):
            cols.append(m * dt ** d)
    return np.column_stack(cols), t0, dt


def scan(tic, flux, df, nfake=500, seed=12345, verbose=True, deg=1):
    df = df.reset_index(drop=True)
    feats = [f for f in FEATS if (df.feature == f).any()]
    t0 = float(np.average(df.t_mean, weights=1 / df.err_s ** 2))
    y = df.delta_s.to_numpy(float)
    sig = df.err_s.to_numpy(float)
    w = 1.0 / sig ** 2
    sw = np.sqrt(w)
    Xn, _, _ = build_null(df, feats, t0, deg=deg)
    Xw = Xn * sw[:, None]
    Q, _ = np.linalg.qr(Xw)             # orthonormal basis, n x k
    yw = y * sw
    span = float(df.t_mean.max() - df.t_mean.min())
    dfreq = 1.0 / (10.0 * span)
    fmin, fmax = 1 / PMAX, 1 / PMIN
    nf = int(np.ceil((fmax - fmin) / dfreq)) + 1
    freqs = fmin + np.arange(nf) * dfreq
    periods = 1.0 / freqs
    P = float(df.P_in.iloc[0]) if 'P_in' in df else float(df.P_in.iloc[0])
    chunks = chunk_times(tic, flux, df, P)
    # consistency: number of points used in each window is df.n
    for i, tw in enumerate(chunks):
        if len(tw) != int(df.n.iloc[i]):
            print('WARN chunk n mismatch', i, len(tw), int(df.n.iloc[i]), flush=True)
    # residuals of null fit
    Qty = Q.T @ yw
    chi2_null = float(yw @ yw - Qty @ Qty)
    beta = np.linalg.lstsq(Xw, yw, rcond=None)[0]
    resid_w = yw - Xw @ beta
    resid = resid_w / sw
    # fake series: permute residuals within each feature
    rng = np.random.default_rng(seed)
    Y = np.empty((len(y), nfake))
    for k in range(nfake):
        rp = resid.copy()
        for f in feats:
            idx = np.where((df.feature == f).to_numpy())[0]
            rp[idx] = resid[rng.permutation(idx)]
        Y[:, k] = rp
    Yw = Y * sw[:, None]
    # QR of null part for fakes
    QtY = Q.T @ Yw
    norms_fake = (Yw * Yw).sum(axis=0) - (QtY * QtY).sum(axis=0)
    norm_real = float(yw @ yw - Qty @ Qty)
    real_gain = np.empty(len(periods))
    fake_max = np.zeros(nfake)
    for j, p in enumerate(periods):
        C, S = wave_cols(chunks, p)
        g1 = C * sw; g2 = S * sw
        g1 = g1 - Q @ (Q.T @ g1)
        g2 = g2 - Q @ (Q.T @ g2)
        # Gram-Schmidt
        n1 = float(g1 @ g1)
        if n1 < 1e-20:
            continue
        e1 = g1 / np.sqrt(n1)
        g2 = g2 - e1 * float(e1 @ g2)
        n2 = float(g2 @ g2)
        if n2 < 1e-20:
            continue
        e2 = g2 / np.sqrt(n2)
        c1 = float(e1 @ yw); c2 = float(e2 @ yw)
        real_gain[j] = c1 * c1 + c2 * c2
        z1 = e1 @ Yw; z2 = e2 @ Yw
        fg = z1 * z1 + z2 * z2
        fake_max = np.maximum(fake_max, fg)
    i = int(np.argmax(real_gain))
    bestP = float(periods[i]); best_gain = float(real_gain[i])
    pvalue = (1 + int((fake_max >= best_gain - 1e-12).sum())) / (1 + nfake)
    out = dict(tic=tic, flux=flux, n=int(len(y)), n_feats=len(feats), span=span,
               P_in=P, P_clock=bestP, gain=best_gain,
               gain_over_null_frac=best_gain / max(chi2_null, 1e-30),
               chi2_null=chi2_null, p_clock=float(pvalue),
               fake_med=float(np.median(fake_max)),
               fake_p95=float(np.percentile(fake_max, 95)),
               fake_max=float(fake_max.max()),
               nfake_ge=int((fake_max >= best_gain - 1e-12).sum()),
               nfake=nfake, freq_step=dfreq, best_index=i)
    # top peaks separated in frequency
    order = np.argsort(real_gain)[::-1]
    tops = []
    for j in order:
        f = freqs[j]
        if all(abs(f - ff) > 5 * dfreq for ff, _ in tops):
            tops.append((float(f), float(real_gain[j])))
        if len(tops) >= 8:
            break
    out['top_peaks'] = [(float(1 / f), g) for f, g in tops]
    if verbose:
        print(f"{tic} {flux}: n={len(y)} span={span:.1f} P_in={P:.9f} "
              f"P_clock={bestP:.3f} gain={best_gain:.1f} chi2null={chi2_null:.1f} "
              f"p={pvalue:.4f} f95={np.percentile(fake_max, 95):.1f}", flush=True)
        print('   tops', [(round(p, 2), round(g, 1)) for p, g in out['top_peaks'][:5]], flush=True)
    return out, real_gain, periods, chunks


def free_fit_at(tic, flux, df, P, deg=1):
    """Free sinusoid fit at a given P: returns dchi2 and amplitude/phase."""
    df = df.reset_index(drop=True)
    feats = [f for f in FEATS if (df.feature == f).any()]
    y = df.delta_s.to_numpy(float); sig = df.err_s.to_numpy(float)
    sw = 1 / sig
    Xn, t0, dt = build_null(df, feats, deg=deg)
    Xw = Xn * sw[:, None]
    Q, _ = np.linalg.qr(Xw)
    yw = y * sw
    P_in = float(df.P_in.iloc[0])
    chunks = chunk_times(tic, flux, df, P_in)
    C, S = wave_cols(chunks, P)
    G = np.column_stack([C, S]) * sw[:, None]
    G = G - Q @ (Q.T @ G)
    coef, *_ = np.linalg.lstsq(G, yw, rcond=None)
    rr = yw - G @ coef
    chi_wave = float(rr @ rr)
    chi_null = float(yw @ yw - (Q.T @ yw) @ (Q.T @ yw))
    amp_s = float(np.hypot(*coef))
    # phase of A cos + B sin = amp*cos(2pi t/P - phi0), phi0 = atan2(B,A)
    phase = float(np.degrees(np.arctan2(coef[1], coef[0])))
    return dict(dchi2=chi_null - chi_wave, chi2_null=chi_null, chi2_wave=chi_wave,
                A=float(coef[0]), B=float(coef[1]), amp_s=amp_s, phase_deg=phase)


if __name__ == '__main__':
    tic = sys.argv[1] if len(sys.argv) > 1 else '207496306'
    flux = sys.argv[2] if len(sys.argv) > 2 else 'SAP_FLUX'
    d = pd.read_csv(f'{L.TEAM}/kill_the_eight_shifts_{tic}_{flux}.csv')
    out, gains, periods, chunks = scan(tic, flux, d, nfake=int(sys.argv[3]) if len(sys.argv) > 3 else 500)
    print(json.dumps({k: v for k, v in out.items() if k != 'top_peaks'}, indent=1, default=float))
