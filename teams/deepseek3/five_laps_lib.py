"""Eclipse timing helpers for job 26-ds2-b-five-laps (deepseek3).

Own code: mask one pair, build the other pair's TESS template, fit one
delay per ASAS-SN band-block and per TESS sector.  See
rule_five_laps.md + rule_five_laps_addendum.md.
"""
import glob
import os
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar, least_squares

TEAM = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(TEAM))
CACHE = os.path.join(TEAM, 'cache', 'five_laps')

TIC_ORDER = ['271186951', '414475823', '466187603', '29046597', '458740670']
PERIODS = {
    '458740670': (6.262763, 7.020949),
    '271186951': (1.731640, 2.094467),
    '414475823': (3.478030, 3.657508),
    '466187603': (2.215994, 3.821443),
    '29046597': (2.231111, 3.094958),
}


def load_tess(tic):
    """All downloaded TESS sectors: list of dicts sector, kind, t, f."""
    out = []
    for fn in sorted(glob.glob(os.path.join(CACHE, tic, '*.npz'))):
        base = os.path.basename(fn)
        kind, sec = base.split('_')[0], int(base.split('_')[1].split('.')[0])
        z = np.load(fn)
        t = np.asarray(z['t'], float)
        y = np.asarray(z['f'], float)
        m = np.isfinite(t) & np.isfinite(y) & (y > 0)
        if m.sum() < 100:
            continue
        t = t[m]
        y = y[m] / np.median(y[m])
        out.append(dict(sector=sec, kind=kind, t=t, f=y))
    out.sort(key=lambda d: d['sector'])
    return out


def load_asassn(tic):
    p = os.path.join(CACHE, tic, 'asassn_lc.csv')
    df = pd.read_csv(p, comment='#')
    q = df[(df.quality == 0) & (df.detected == 1) &
           np.isfinite(df.mag) & np.isfinite(df.mag_err) &
           (df.mag_err > 0) & (df.mag_err < 0.5)].copy()
    q['t'] = q.bjd.astype(float) - 2457000.0
    q['band'] = q.band.astype(str)
    q['f'] = np.nan
    q['sig'] = np.nan
    for band, g in q.groupby('band'):
        m0 = np.median(g.mag)
        f = 10.0 ** (-0.4 * (g.mag - m0))
        q.loc[g.index, 'f'] = f
        q.loc[g.index, 'sig'] = 0.4 * np.log(10.0) * f * g.mag_err
    return q[np.isfinite(q.f) & np.isfinite(q.sig) & (q.sig > 0)].reset_index(drop=True)


def circular_median_profile(phase, flux, nb=600):
    idx = np.minimum((phase * nb).astype(int), nb - 1)
    med = np.full(nb, np.nan)
    cnt = np.zeros(nb, int)
    for i in range(nb):
        m = idx == i
        cnt[i] = m.sum()
        if cnt[i]:
            med[i] = np.median(flux[m])
    # fill empty bins by nearest interpolation over the circle
    if np.isnan(med).any():
        ok = np.isfinite(med)
        xs = (np.arange(nb) + 0.5) / nb
        if ok.sum() < 10:
            return med, cnt
        xx = np.r_[xs[ok] - 1, xs[ok], xs[ok] + 1]
        yy = np.r_[med[ok], med[ok], med[ok]]
        med = np.interp(xs, xx, yy)
    return med, cnt


def smooth_circ(a, k=1):
    if k <= 0:
        return a
    ker = np.array([1, 2, 3, 2, 1], float) if k == 1 else np.ones(2 * k + 1)
    ker /= ker.sum()
    return np.convolve(np.r_[a[-k:], a, a[:k]], ker, mode='same')[k:-k]


def find_windows(profile, nb, min_depth=0.012):
    """Locate primary and secondary eclipse windows in a folded profile.

    Returns list of dicts centre (bin-centre phase), depth, hw (half width
    at 12% of depth, in phase units), window hw = 1.7*hw + 2/nb.
    """
    xs = (np.arange(nb) + 0.5) / nb
    base = np.median(profile)
    dip = base - profile
    sm = smooth_circ(dip, 1)
    i0 = int(np.nanargmax(sm))
    peak = sm[i0]
    if peak < min_depth:
        return []
    noise = 1.4826 * np.median(np.abs(dip - np.median(dip)))
    out = []

    def make_window(center):
        c = float(xs[center])
        # contiguous region around center where smoothed dip > 12% of peak
        thr = 0.12 * sm[center]
        left = 0
        while left < nb and sm[(center - left - 1) % nb] > thr:
            left += 1
        right = 0
        while right < nb and sm[(center + right + 1) % nb] > thr:
            right += 1
        hw = 0.5 * (left + right + 1) / nb  # half width at 12 per cent
        return dict(center=c, depth=float(sm[center]),
                    hw=float(hw), window=float(1.05 * hw + 2.0 / nb),
                    peak_unsmoothed=float(dip[center]))

    out.append(dict(name='p', **make_window(i0)))
    # secondary: deepest point outside +-0.15 phase of primary
    dist = np.abs(((xs - xs[i0] + 0.5) % 1.0) - 0.5)
    sm2 = sm.copy()
    sm2[dist < 0.15] = -np.inf
    i1 = int(np.nanargmax(sm2))
    if sm2[i1] > max(min_depth, 0.03 * peak) and sm2[i1] > 0.01:
        out.append(dict(name='s', **make_window(i1)))
    return out


def mask_phase(ph, windows, factor=1.25):
    """Boolean: point lies inside (or near) any of the windows."""
    m = np.zeros(len(ph), bool)
    for w in windows:
        hw = min(0.5, w['window'] * factor)
        d = np.abs(((ph - w['center'] + 0.5) % 1.0) - 0.5)
        m |= d <= hw
    return m


def build_template(tess, P, windows, nb=600):
    """Phase-folded median TESS profile after masking the other pair."""
    phs, fs = [], []
    for d in tess:
        phs.append((d['t'] / P) % 1.0)
        fs.append(d['f'])
    ph = np.concatenate(phs)
    y = np.concatenate(fs)
    med, cnt = circular_median_profile(ph, y, nb)
    xs = (np.arange(nb) + 0.5) / nb
    # baseline from points outside all windows
    out = np.ones(nb, bool)
    for w in windows:
        hw = w['window'] * 1.2
        out &= np.abs(((xs - w['center'] + 0.5) % 1.0) - 0.5) > hw
    if out.sum() < 20:
        out = np.abs(med - np.median(med)) < 0.01
    base = np.median(med[out])
    med = med / base
    return dict(phase=xs, flux=med, count=cnt, base=base)


def template_dip(template, phase):
    """Periodic linear interpolation of 1 - template."""
    xs = template['phase']
    yy = 1.0 - template['flux']
    ph = phase % 1.0
    ext_x = np.r_[xs - 1.0, xs, xs + 1.0]
    ext_y = np.r_[yy, yy, yy]
    return np.interp(ph, ext_x, ext_y)


def weighted_fit(X, y, sig):
    """Return coef and chi2 for weighted linear least squares."""
    w = 1.0 / sig
    Xw = X * w[:, None]
    yw = y * w
    co, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    r = yw - Xw @ co
    return co, float(r @ r)


def window_matrices(ph, windows):
    n, nw = len(ph), len(windows)
    M = np.zeros((n, nw))
    Xloc = np.zeros((n, nw))
    for j, w in enumerate(windows):
        d = ((ph - w['center'] + 0.5) % 1.0) - 0.5
        m = np.abs(d) <= w['window']
        M[:, j] = m.astype(float)
        Xloc[:, j] = d * m
    return M, Xloc


def design_for_shift(t, y, sig, ph, windows, template, P, shift_days,
                     ncols=None, return_active=False):
    """Design for one trial delay.

    Per window: constant, local linear slope, and its own template
    amplitude (3 columns per window).  Dip amplitudes are constrained
    non-negative (an eclipse is a dip); windows whose amplitude would be
    negative get amplitude 0.
    """
    nw = len(windows)
    M, Xloc = window_matrices(ph, windows)
    dip = -template_dip(template, ph - shift_days / P)
    active = [j for j in range(nw) if M[:, j].sum() >= 4]
    while True:
        cols = []
        for j in range(nw):
            cols.append(M[:, j])
            cols.append(Xloc[:, j])
            cols.append(dip * M[:, j] if j in active else np.zeros(len(ph)))
        X = np.column_stack(cols)
        co, chi2 = weighted_fit(X, y, sig)
        neg = [j for j in active if co[3 * j + 2] <= 0]
        if not neg or not active:
            break
        active = [j for j in active if j not in neg]
    if return_active:
        return co, chi2, active
    return co, chi2


def fit_block(t, y, sig, P, template, windows, search=0.12, step=0.0005,
              min_pts=8, ncols=None):
    """Fit one delay (days) for a block/sector using the pair's windows."""
    ph = (t / P) % 1.0
    inwin = np.zeros(len(t), bool)
    for w in windows:
        d = ((ph - w['center'] + 0.5) % 1.0) - 0.5
        inwin |= np.abs(d) <= w['window']
    if inwin.sum() < min_pts:
        return None
    t = t[inwin]
    y = y[inwin]
    sig = sig[inwin]
    ph = (t / P) % 1.0
    nw = len(windows)
    ncols = 3 * nw
    grid = np.arange(-search, search + 0.5 * step, step)
    chi = np.empty(len(grid))
    for i, sd in enumerate(grid):
        _, chi[i] = design_for_shift(t, y, sig, ph, windows, template, P, sd, ncols)
    j = int(np.argmin(chi))
    best = float(grid[j])
    lo = max(-search, best - 2 * step)
    hi = min(search, best + 2 * step)
    res = minimize_scalar(
        lambda sd: design_for_shift(t, y, sig, ph, windows, template, P, sd, ncols)[1],
        bounds=(lo, hi), method='bounded', options=dict(xatol=1e-7))
    sd = float(res.x) if res.fun < chi[j] else best
    co, chi2, active = design_for_shift(t, y, sig, ph, windows, template, P, sd,
                                        ncols, return_active=True)
    n = len(t)
    k = 2 * nw + len(active) + 1
    dof = max(1, n - k)
    chi2red = chi2 / dof
    # local curvature -> sigma_sd
    h = max(step * 0.5, 0.00008)
    _, cp = design_for_shift(t, y, sig, ph, windows, template, P, sd + h, ncols)
    _, cm = design_for_shift(t, y, sig, ph, windows, template, P, sd - h, ncols)
    curv = (cp + cm - 2 * chi2) / (h * h)
    sig_curv = np.sqrt(2.0 / curv) if curv > 0 else np.nan
    # posterior width over the whole grid: this accounts for multi-modal
    # chi2 surfaces of sparse ASAS-SN blocks
    dchi = chi - np.min(chi)
    wgrid = np.exp(-0.5 * np.clip(dchi, 0, 700))
    var_grid = float(np.sum(wgrid * (grid - sd) ** 2) / np.sum(wgrid))
    v = max(var_grid, sig_curv ** 2 if np.isfinite(sig_curv) else 0.0)
    sig_sd = np.sqrt(v) * np.sqrt(max(1.0, chi2red))
    amp = float(co[2]) if 0 in active else 0.0
    if not np.isfinite(amp) or amp <= 0:
        return None
    # amplitude error (fixed shift); add inactive windows as zero columns
    X = np.zeros((n, nw * 3))
    M, Xloc = window_matrices(ph, windows)
    dip = -template_dip(template, ph - sd / P)
    for jj in range(nw):
        X[:, 3 * jj] = M[:, jj]
        X[:, 3 * jj + 1] = Xloc[:, jj]
        X[:, 3 * jj + 2] = dip * M[:, jj]
    used = [3 * jj for jj in range(nw)] + [3 * jj + 1 for jj in range(nw)] + \
           [3 * jj + 2 for jj in active]
    Xu = X[:, used]
    wgt = 1.0 / sig
    Xw = Xu * wgt[:, None]
    try:
        cov = np.linalg.inv(Xw.T @ Xw) * max(1.0, chi2red)
        pos = used.index(2)
        amp_err = float(np.sqrt(cov[pos, pos]))
    except (np.linalg.LinAlgError, ValueError):
        amp_err = np.nan
    amp_sec = float(co[5]) if nw > 1 and 1 in active else np.nan
    return dict(shift_days=sd, delay_s=sd * 86400.0,
                err_s=sig_sd * 86400.0, chi2=chi2, chi2red=chi2red,
                n=int(n), amp=amp, amp_err=amp_err, amp_sec=amp_sec,
                snr=float(amp / amp_err) if amp_err and amp_err > 0 else np.nan,
                t_ref=float(np.mean(t)), span_days=float(t.max() - t.min()),
                other_min_chi2=float(np.min(chi[(np.abs(grid - best) > 0.01)])),
                ncols=int(ncols))


def fit_block_cam(tt, yy, ss, P, template, windows, groups, search=0.08,
                  step=0.0006, min_pts=8):
    """ASAS-SN block fit with per-camera-field zero-point offsets.

    All block points (other pair masked) are used: per (camera, field)
    constant + one global linear time term + one non-negative template
    amplitude per eclipse window + the delay.
    """
    ph = (tt / P) % 1.0
    nw = len(windows)
    wm = []
    for w in windows:
        d = ((ph - w['center'] + 0.5) % 1.0) - 0.5
        wm.append((np.abs(d) <= w['window']).astype(float))
    inwin = np.zeros(len(tt), bool)
    for m in wm:
        inwin |= m.astype(bool)
    if inwin.sum() < min_pts:
        return None
    uniq, gidx = np.unique(groups, return_inverse=True)
    ng = len(uniq)
    x = (tt - tt.mean()) / max(1e-9, tt.max() - tt.min())
    B0 = np.zeros((len(tt), ng + 1))
    for k in range(ng):
        B0[:, k] = (gidx == k).astype(float)
    B0[:, -1] = x
    def chi(sd):
        # active set is local to this trial (no path dependence between calls)
        active = [j for j in range(nw) if wm[j].sum() >= 3]
        dip = -template_dip(template, ph - sd / P)
        while True:
            cols = [B0] + [(dip * wm[j])[:, None] for j in active]
            X = np.hstack(cols)
            co, c2 = weighted_fit(X, yy, ss)
            neg = [j for j in active if co[ng + 1 + active.index(j)] <= 0]
            if not neg or not active:
                break
            active = [j for j in active if j not in neg]
        return co, c2, X, active

    grid = np.arange(-search, search + 0.5 * step, step)
    chi_arr = np.empty(len(grid))
    for i, sd in enumerate(grid):
        chi_arr[i] = chi(sd)[1]
    j = int(np.argmin(chi_arr))
    best = float(grid[j])
    res = minimize_scalar(lambda sd: chi(sd)[1],
                          bounds=(max(-search, best - 2 * step),
                                  min(search, best + 2 * step)),
                          method='bounded', options=dict(xatol=1e-7))
    sd = float(res.x) if res.fun < chi_arr[j] else best
    co, c2, X, active = chi(sd)
    n = len(tt)
    k = ng + 1 + len(active) + 1
    dof = max(1, n - k)
    chi2red = c2 / dof
    h = max(step * 0.5, 0.00008)
    _, cp, _, _ = chi(sd + h)
    _, cm, _, _ = chi(sd - h)
    curv = (cp + cm - 2 * c2) / (h * h)
    sig_curv = np.sqrt(2.0 / curv) if curv > 0 else np.nan
    dchi = chi_arr - np.min(chi_arr)
    wg = np.exp(-0.5 * np.clip(dchi, 0, 700))
    var_grid = float(np.sum(wg * (grid - sd) ** 2) / np.sum(wg))
    sig_sd = np.sqrt(max(var_grid, sig_curv ** 2 if np.isfinite(sig_curv) else 0.0)) \
        * np.sqrt(max(1.0, chi2red))
    amp = float(co[ng + 1 + active.index(0)]) if 0 in active else 0.0
    if not np.isfinite(amp) or amp <= 0:
        return None
    amp_sec = float(co[ng + 1 + active.index(1)]) if 1 in active else np.nan
    # amplitude error from the fixed-shift linear covariance (scaled)
    used = list(range(ng + 1)) + [ng + 1 + j for j in range(len(active))]
    Xu = X[:, used]
    wgt = 1.0 / ss
    Xw = Xu * wgt[:, None]
    try:
        cov = np.linalg.inv(Xw.T @ Xw) * max(1.0, chi2red)
        if 0 in active:
            pos = used.index(ng + 1 + active.index(0))
            amp_err = float(np.sqrt(max(cov[pos, pos], 0.0)))
        else:
            amp_err = np.nan
    except np.linalg.LinAlgError:
        amp_err = np.nan
    return dict(shift_days=sd, delay_s=sd * 86400.0, err_s=sig_sd * 86400.0,
                chi2=c2, chi2red=chi2red, n=int(inwin.sum()), n_block=int(n),
                amp=amp, amp_err=amp_err, amp_sec=amp_sec,
                snr=float(amp / amp_err) if amp_err and amp_err > 0 else np.nan,
                t_ref=float(np.mean(tt[inwin])),
                span_days=float(tt.max() - tt.min()),
                other_min_chi2=float(np.min(chi_arr[(np.abs(grid - best) > 0.01)])),
                ncols=int(k))


def block_id_asassn(t, width=100.0, anchor=-365.0):
    return np.floor((t - anchor) / width).astype(int)


def measure_star(tic, nb=600, block_width=100.0, anchor=-365.0,
                 n_min_asassn=7, search=0.12, verbose=True):
    """Measure delays of both pairs for one star.  Returns DataFrame."""
    tess = load_tess(tic)
    asn = load_asassn(tic)
    rows = []
    info = {}
    periods = PERIODS[tic]
    pmap = dict(zip('AB', periods))
    # initial windows per pair from TESS fold
    wins = {}
    for name, P in zip('AB', periods):
        ph = np.concatenate([(d['t'] / P) % 1.0 for d in tess])
        fy = np.concatenate([d['f'] for d in tess])
        med, _ = circular_median_profile(ph, fy, nb)
        wins[name] = find_windows(med, nb)
        info[name] = dict(P=P, windows=wins[name])
    # templates with the other pair masked at the point level
    for name, P in zip('AB', periods):
        other = 'B' if name == 'A' else 'A'
        P_other = pmap['B' if name == 'A' else 'A']
        phs, fs = [], []
        for d in tess:
            pho = (d['t'] / P_other) % 1.0
            keep = ~mask_phase(pho, wins[other], factor=1.25)
            phs.append((d['t'][keep] / P) % 1.0)
            fs.append(d['f'][keep])
        ph = np.concatenate(phs)
        fy = np.concatenate(fs)
        med, cnt = circular_median_profile(ph, fy, nb)
        xs = (np.arange(nb) + 0.5) / nb
        out = np.ones(nb, bool)
        for w in wins[name]:
            out &= np.abs(((xs - w['center'] + 0.5) % 1.0) - 0.5) > w['window'] * 1.2
        if out.sum() < 20:
            out = np.abs(med - np.median(med)) < 0.01
        base = np.median(med[out])
        med = med / base
        info[name]['template'] = dict(phase=xs, flux=med, count=cnt, base=base)
    # TESS sector delays
    for name, P in zip('AB', periods):
        other = 'B' if name == 'A' else 'A'
        P_other = pmap['B' if name == 'A' else 'A']
        w = wins[name]
        tmpl = info[name]['template']
        for d in tess:
            t = d['t']
            y = d['f']
            ph = (t / P) % 1.0
            pho = (t / P_other) % 1.0
            keep = ~mask_phase(pho, wins[other], factor=1.25)
            # robust sigma from out-of-eclipse points of this sector
            out = np.ones(len(t), bool)
            for ww in w:
                out &= np.abs(((ph - ww['center'] + 0.5) % 1.0) - 0.5) > ww['window'] * 1.2
            out &= keep
            if out.sum() < 20:
                continue
            sig_out = 1.4826 * np.median(np.abs(y[out] - np.median(y[out])))
            if not np.isfinite(sig_out) or sig_out <= 0:
                sig_out = np.std(y[out])
            sig = np.full(len(t), sig_out)
            r = fit_block(t[keep], y[keep], sig[keep], P, tmpl, w,
                          search=search, min_pts=20)
            if r is None:
                continue
            rows.append(dict(tic=tic, pair=name, period_d=P, instr='TESS',
                             band=d['kind'], block=f"s{d['sector']:03d}",
                             sector=d['sector'], t_ref=r['t_ref'],
                             delay_s=r['delay_s'], err_s=r['err_s'],
                             n_pts=r['n'], chi2red=r['chi2red'], amp=r['amp'],
                             amp_err=r['amp_err'], amp_sec=r['amp_sec'], snr=r['snr'],
                             span_days=r['span_days'], other_min_chi2=r['other_min_chi2']))
            if verbose:
                print(f"{tic} {name} TESS s{d['sector']} {d['kind']} n={r['n']} "
                      f"delay={r['delay_s']:+8.1f} +- {r['err_s']:6.1f} s "
                      f"chi2r={r['chi2red']:.2f} amp={r['amp']:.3f}+-{r['amp_err']:.3f}",
                      flush=True)
    # ASAS-SN per band 100-day blocks
    for name, P in zip('AB', periods):
        other = 'B' if name == 'A' else 'A'
        P_other = pmap['B' if name == 'A' else 'A']
        w = wins[name]
        tmpl = info[name]['template']
        for band, g in asn.groupby('band'):
            if len(g) < 150:
                continue
            t = g.t.to_numpy()
            y = g.f.to_numpy()
            sig = g.sig.to_numpy()
            bid = block_id_asassn(t, block_width, anchor)
            for b in sorted(set(bid)):
                m = bid == b
                if m.sum() < 25:
                    continue
                tt, yy, ss = t[m], y[m], sig[m]
                cam = pd.Categorical(g.camera.to_numpy()[m]).codes.astype(int)
                fld = pd.Categorical(g.field.to_numpy()[m]).codes.astype(int)
                grp = cam * 1000 + fld
                ph = (tt / P) % 1.0
                pho = (tt / P_other) % 1.0
                keep = ~mask_phase(pho, wins[other], factor=1.25)
                if keep.sum() < 25:
                    continue
                r = fit_block_cam(tt[keep], yy[keep], ss[keep], P, tmpl, w, grp[keep],
                                  search=search, min_pts=n_min_asassn)
                if r is None:
                    continue
                rows.append(dict(tic=tic, pair=name, period_d=P, instr='ASASSN',
                                 band=band, block=f"b{b:+04d}", sector=-1,
                                 t_ref=r['t_ref'], delay_s=r['delay_s'],
                                 err_s=r['err_s'], n_pts=r['n'],
                                 chi2red=r['chi2red'], amp=r['amp'],
                                 amp_err=r['amp_err'], amp_sec=r['amp_sec'], snr=r['snr'],
                                 span_days=r['span_days'],
                                 other_min_chi2=r['other_min_chi2']))
                if verbose:
                    print(f"{tic} {name} {band:>2} b{b:+04d} n={r['n']:3d} "
                          f"delay={r['delay_s']:+9.1f} +- {r['err_s']:6.1f} s "
                          f"chi2r={r['chi2red']:.2f} amp={r['amp']:.3f}+-{r['amp_err']:.3f}",
                          flush=True)
    df = pd.DataFrame(rows)
    return df, info

# ---------------------------------------------------------------------------
# Contact-binary (W UMa-like) star TIC 271186951: both pairs vary over the
# whole orbit.  Fit both pair templates and BOTH delays simultaneously so
# neither pair's variation is left as a contaminant.
# ---------------------------------------------------------------------------

def _template_curve(tm, ph):
    """Linear periodic interpolation of (template flux - 1)."""
    xs = tm['phase']
    yy = tm['flux'] - 1.0
    return np.interp(ph % 1.0, np.r_[xs - 1.0, xs, xs + 1.0], np.r_[yy, yy, yy])


def fit_contact_block(t, y, P1, P2, T1, T2, groups=None, search=0.05,
                      grid_n=21, refit=True):
    """2-D template timing (delay_A, delay_B) for one block/sector.

    y = c(block group) + slope*x + aA*(T_A(phi_A-sA/P1)-1) + aB*(T_B(...)-1).
    Returns None if the fit is degenerate or an amplitude is negative.
    """
    n = len(t)
    x = (t - t.mean()) / max(1e-9, (t.max() - t.min()))
    if groups is None:
        B0 = np.ones((n, 1))
        ng = 1
    else:
        _, gi = np.unique(groups, return_inverse=True)
        ng = int(gi.max()) + 1
        B0 = np.zeros((n, ng))
        for k in range(ng):
            B0[:, k] = (gi == k).astype(float)
    B0 = np.column_stack([B0, x])
    ph1 = (t / P1) % 1.0
    ph2 = (t / P2) % 1.0

    def linear(sa, sb):
        d1 = _template_curve(T1, ph1 - sa / P1)
        d2 = _template_curve(T2, ph2 - sb / P2)
        X = np.column_stack([B0, d1, d2])
        co, c2 = weighted_fit(X, y, np.ones(n))
        return co, c2, X

    # coarse grid
    g = np.linspace(-search, search, grid_n)
    best = (np.inf, 0.0, 0.0)
    for sa in g:
        for sb in g:
            c2 = linear(sa, sb)[1]
            if c2 < best[0]:
                best = (c2, float(sa), float(sb))

    if not refit:
        co, c2, _ = linear(best[1], best[2])
        return dict(sa=best[1], sb=best[2], chi2=c2, co=co, nb=ng, n=n)

    starts = [(best[1], best[2])]
    # also try a few next-best well separated coarse minima
    vals = []
    for sa in g:
        for sb in g:
            vals.append((linear(sa, sb)[1], sa, sb))
    vals.sort()
    for c2, sa, sb in vals[1:60]:
        if all((abs(sa - s0) > 0.012 or abs(sb - s1) > 0.012) for s0, s1 in starts):
            starts.append((float(sa), float(sb)))
        if len(starts) >= 4:
            break
    out = []
    for s0 in starts:
        def resid(p):
            co, c2, X = linear(p[0], p[1])
            return y - X @ co
        try:
            sol = least_squares(resid, s0, bounds=([-search, -search], [search, search]),
                                max_nfev=300, xtol=1e-12, ftol=1e-12, gtol=1e-12)
            co, c2, X = linear(sol.x[0], sol.x[1])
            dof = max(1, n - (ng + 1 + 4))
            out.append((c2, sol, co, dof))
        except Exception:
            continue
    if not out:
        return None
    out.sort(key=lambda r: r[0])
    c2, sol, co, dof = out[0]
    if co[-2] <= 0 or co[-1] <= 0:
        return None
    # sig=1 here: the absolute chi2 is tiny, so the covariance scale is
    # chi2/dof (the residual flux variance), NOT max(1, chi2red).
    s2 = c2 / dof
    try:
        J = sol.jac
        cov = np.linalg.inv(J.T @ J) * s2
        ea = float(np.sqrt(max(cov[0, 0], 0.0)))
        eb = float(np.sqrt(max(cov[1, 1], 0.0)))
    except Exception:
        ea = eb = np.nan
    # multimodality: other refined local minima within Delta-chi2 < 9
    for other in out[1:5]:
        dc = (other[0] - c2) / max(s2, 1e-30)
        if dc < 9.0:
            ea = max(ea, abs(float(other[1].x[0]) - sol.x[0]))
            eb = max(eb, abs(float(other[1].x[1]) - sol.x[1]))
    return dict(sa=float(sol.x[0]), sb=float(sol.x[1]), chi2=c2, chi2red=s2,
                ea=ea, eb=eb, ampA=float(co[-2]), ampB=float(co[-1]),
                co=co, nb=ng, n=n, dof=dof)


def measure_contact_star(tic='271186951', nb=600, block_width=100.0,
                         anchor=-365.0, search=0.05, verbose=True):
    """Simultaneous two-pair timing for the contact binary 271186951."""
    tess = load_tess(tic)
    asn = load_asassn(tic)
    PA, PB = PERIODS[tic]

    def win_of(P, mask=None):
        phs, fy = [], []
        for d in tess:
            k = np.ones(len(d['t']), bool)
            if mask is not None:
                P2, w2 = mask
                k = ~mask_phase((d['t'] / P2) % 1.0, w2, 1.25)
            phs.append((d['t'][k] / P) % 1.0)
            fy.append(d['f'][k])
        med, _ = circular_median_profile(np.concatenate(phs), np.concatenate(fy), nb)
        xs = (np.arange(nb) + 0.5) / nb
        base = np.median(med)
        return med / base, find_windows(med, nb), dict(phase=xs, flux=med / base)

    profB, wB, TB = win_of(PB)
    profA, wA, _ = win_of(PA)
    # template A with pair B eclipses masked
    phs, fy = [], []
    for d in tess:
        k = ~mask_phase((d['t'] / PB) % 1.0, wB, 1.25)
        phs.append((d['t'][k] / PA) % 1.0)
        fy.append(d['f'][k])
    med, cnt = circular_median_profile(np.concatenate(phs), np.concatenate(fy), nb)
    xs = (np.arange(nb) + 0.5) / nb
    base = np.median(med)
    TA = dict(phase=xs, flux=med / base)
    info = dict(A=dict(P=PA, windows=wA, template=TA), B=dict(P=PB, windows=wB, template=TB))
    rows = []
    for d in tess:
        t = d['t']; y = d['f']
        r = fit_contact_block(t, y, PA, PB, TA, TB, groups=None, search=search)
        if r is None:
            continue
        rows.append(dict(tic=tic, pair='A', period_d=PA, instr='TESS', band=d['kind'],
                         block=f"s{d['sector']:03d}", sector=d['sector'],
                         t_ref=float(np.mean(t)), delay_s=r['sa'] * 86400.0,
                         err_s=r['ea'] * 86400.0, n_pts=r['n'],
                         chi2red=r['chi2red'], amp=r['ampA'], amp_err=np.nan,
                         amp_sec=r['ampB'], snr=np.nan,
                         span_days=float(t.max() - t.min()), other_min_chi2=np.nan))
        rows.append(dict(tic=tic, pair='B', period_d=PB, instr='TESS', band=d['kind'],
                         block=f"s{d['sector']:03d}", sector=d['sector'],
                         t_ref=float(np.mean(t)), delay_s=r['sb'] * 86400.0,
                         err_s=r['eb'] * 86400.0, n_pts=r['n'],
                         chi2red=r['chi2red'], amp=r['ampB'], amp_err=np.nan,
                         amp_sec=r['ampA'], snr=np.nan,
                         span_days=float(t.max() - t.min()), other_min_chi2=np.nan))
        if verbose:
            print(f"{tic} TESS s{d['sector']} n={r['n']} A {r['sa']*86400:+8.1f}+-{r['ea']*86400:5.1f} "
                  f"B {r['sb']*86400:+8.1f}+-{r['eb']*86400:5.1f} chi2r={r['chi2red']:.2f}", flush=True)
    for band, g in asn.groupby('band'):
        if len(g) < 150:
            continue
        t = g.t.to_numpy(); y = g.f.to_numpy()
        bid = block_id_asassn(t, block_width, anchor)
        for b in sorted(set(bid)):
            m = bid == b
            if m.sum() < 40:
                continue
            tt, yy = t[m], y[m]
            cam = pd.Categorical(g.camera.to_numpy()[m]).codes.astype(int)
            fld = pd.Categorical(g.field.to_numpy()[m]).codes.astype(int)
            grp = cam * 1000 + fld
            r = fit_contact_block(tt, yy, PA, PB, TA, TB, groups=grp, search=search)
            if r is None:
                continue
            t_ref = float(np.mean(tt))
            for pair, key, ek, ampk, amps in (('A', 'sa', 'ea', 'ampA', 'ampB'),
                                              ('B', 'sb', 'eb', 'ampB', 'ampA')):
                rows.append(dict(tic=tic, pair=pair, period_d=(PA if pair == 'A' else PB),
                                 instr='ASASSN', band=band, block=f"b{b:+04d}", sector=-1,
                                 t_ref=t_ref, delay_s=r[key] * 86400.0,
                                 err_s=r[ek] * 86400.0, n_pts=r['n'],
                                 chi2red=r['chi2red'], amp=r[ampk], amp_err=np.nan,
                                 amp_sec=r[amps], snr=np.nan,
                                 span_days=float(tt.max() - tt.min()),
                                 other_min_chi2=np.nan))
            if verbose:
                print(f"{tic} {band} b{b:+04d} n={r['n']} A {r['sa']*86400:+8.1f}+-{r['ea']*86400:6.1f} "
                      f"B {r['sb']*86400:+8.1f}+-{r['eb']*86400:6.1f} chi2r={r['chi2red']:.2f}", flush=True)
    df = pd.DataFrame(rows)
    return df, info
