"""Light-curve cleaning and extra-dip search for job 61-ds4-a (deepseek4).
Mathematical structure follows claude2's dip.py/find.py (allowed starting point), rewritten for this job.
"""
import os, glob, time
import numpy as np

TEAM = os.path.abspath('teams/deepseek4')
WD = np.array([2, 4, 8, 16, 30]) / 24.0


def seg(t, gap=0.35):
    return np.r_[0, np.cumsum(np.diff(t) > gap)]


def slow(t, r, ok, w=3.0):
    """running median over w days inside each piece of data, from the good points"""
    o = np.zeros(len(t))
    g = seg(t, 1.2)
    for i in np.unique(g):
        j = np.where(g == i)[0]
        k = j[ok[j]]
        if len(k) < 10:
            o[j] = np.median(r[j])
            continue
        x = np.arange(t[j[0]], t[j[-1]] + 0.25, 0.25)
        v = np.array([np.median(r[k[abs(t[k] - a) < w / 2]]) if np.sum(abs(t[k] - a) < w / 2) > 5 else np.nan for a in x])
        f = np.isfinite(v)
        o[j] = np.interp(t[j], x[f], v[f]) if f.any() else 0
    return o


def templ(ph, y, ok, n):
    """median curve in n phase steps"""
    i = np.minimum((ph * n).astype(int), n - 1)
    c = np.full(n, np.nan)
    x = np.where(ok)[0]
    o = np.argsort(i[x], kind='stable')
    x = x[o]
    ii = i[x]
    st = np.searchsorted(ii, np.arange(n + 1))
    for k in range(n):
        if st[k + 1] - st[k] >= 2:
            c[k] = np.median(y[x[st[k]:st[k + 1]]])
    f = np.isfinite(c)
    if f.sum() < 0.5 * n:
        return None
    c = np.interp(np.arange(n), np.arange(n)[f], c[f], period=n)
    return np.interp(ph * n, np.arange(n) + 0.5, c, period=n)


def fold(t, y, te, P, ok, n, wide=0.12, k=25):
    """best lap near P: least scatter around the mean curve"""
    best = None
    L = np.ptp(t)
    dP = P * P / max(L, 1) * wide
    for p in np.r_[P, P + np.linspace(-dP, dP, k)]:
        m = templ((t / p) % 1, y, ok, n)
        if m is None:
            continue
        r = abs(y / m - 1)
        s = np.mean(np.minimum(r[ok], 6 * np.median(r[ok]) + 1e-4))
        if best is None or s < best[0]:
            best = (s, p, m)
    return best


def clean(S, P0):
    """take the pair out. S = list of sector dicts with t, flux."""
    out = []
    G = None
    if P0 > 4 and len(S) > 1:
        T = np.concatenate([x['t'] for x in S])
        Y = np.concatenate([x['flux'] / (1 + slow(x['t'], x['flux'] - 1, np.ones(len(x['t']), bool), 6.)) for x in S])
        te = max(x['cadence'] for x in S)
        best = None
        for mul in (1, 2, 0.5):
            P = P0 * mul
            n = int(np.clip(min(P / te, len(T) / 8), 12, 300))
            L = np.ptp(T)
            st = 0.3 * min(0.1, 0.03 * P) * P / L
            b = None
            for p in P + np.arange(-60, 61) * st:
                m = templ((T / p) % 1, Y, np.ones(len(T), bool), n)
                if m is None:
                    continue
                r = abs(Y / m - 1)
                q = np.mean(np.minimum(r, 0.3))
                if b is None or q < b[0]:
                    b = (q, p, n)
            if b and (best is None or b[0] * (1 + 0.05 * (mul == 2)) < best[0]):
                best = b
        if best:
            _, p, n = best
            ph = (T / p) % 1
            m = templ(ph, Y, np.ones(len(T), bool), n)
            k = abs(Y / m - 1) < 6 * 1.4826 * np.median(abs(Y / m - 1)) + 0.002
            m = templ(ph, Y, k, n)
            if m is not None:
                o = np.argsort(ph)
                G = (p, ph[o], m[o])
    for x in S:
        t, y, te, c = x['t'], x['flux'], x['cadence'], x.get('crowdsap', 1.0)
        al = np.ones(len(t), bool)
        y0 = y / (1 + slow(t, y - 1, al, max(2.5, min(6., 3 * P0))))
        cand = []
        for mul in (1, 2, 0.5):
            P = P0 * mul
            nc = np.ptp(t) / P
            if nc < 4:
                continue
            n = int(np.clip(min(P / te, len(t) / 8), 12, 220))
            b = fold(t, y0, te, P, al, n)
            if b:
                cand.append((b[0] * (1 + 0.05 * (mul == 2)), mul, b, n))
        if cand:
            _, mul, (sg, p, m), n = min(cand, key=lambda z: z[0])
            r = y0 / m - 1
            sd = 1.4826 * np.median(abs(r))
            good = abs(r) < 5 * sd + 0.002
            m2 = templ((t / p) % 1, y0, good, n)
            m = m2 if m2 is not None else m
        elif G:
            p, a, b = G
            m = np.interp((t / p) % 1, a, b, period=1.)
            mul = 1
        else:
            out.append((x['sector'], t, None, te, c))
            continue
        r = y0 / m - 1
        y1 = y / m - 1
        sd = 1.4826 * np.median(abs(r))
        good = abs(r) < 5 * sd + 0.001
        r = y1 - slow(t, y1, good, 3.)
        out.append((x['sector'], t, r, te, c, p, mul, m))
    return out


def boxes(t, r, te):
    """mean of the light in boxes of five lengths around every point; nan close to gaps"""
    cs = np.r_[0, np.cumsum(r)]
    g = seg(t)
    lo = np.array([t[g == i][0] for i in np.unique(g)])[g]
    hi = np.array([t[g == i][-1] for i in np.unique(g)])[g]
    O = []
    for w in WD:
        a = np.searchsorted(t, t - w / 2, 'left')
        b = np.searchsorted(t, t + w / 2, 'right')
        n = b - a
        m = (cs[b] - cs[a]) / np.maximum(n, 1)
        bad = (n < max(3, 0.6 * w / te)) | (t - lo < min(0.4, 0.25 + w / 2)) | (hi - t < min(0.4, 0.25 + w / 2))
        m[bad] = np.nan
        O.append(m)
    return np.array(O)


def signal(C):
    """for every point: strongest dip signal over the box lengths, its depth and length"""
    B = []
    for x in C:
        if x[2] is None:
            B.append(None)
            continue
        m = boxes(x[1], x[2], x[3])
        B.append(m)
    al = [np.concatenate([b[i] for b in B if b is not None] or [np.array([np.nan])]) for i in range(len(WD))]
    gl = np.array([1.4826 * np.nanmedian(abs(a - np.nanmedian(a))) for a in al])
    R = []
    for x, m in zip(C, B):
        if m is None:
            R.append(None)
            continue
        sg = np.array([1.4826 * np.nanmedian(abs(m[i] - np.nanmedian(m[i]))) if np.isfinite(m[i]).sum() > 0.4 * len(m[i]) else np.nan for i in range(len(WD))])
        sg = np.where(np.isfinite(sg), np.maximum(sg, 0.7 * gl), gl)
        z = -m / sg[:, None]
        z = np.where(np.isfinite(z) & (m < -0.003), z, 0)
        k = np.argmax(z, 0)
        R.append((z.max(0), -m[k, np.arange(len(k))], WD[k]))
    return R


def find_dips(tic, S, P0, nf=300, seed=1):
    """Return dict with all clean extra dips and per-sector status."""
    C = clean(S, P0)
    Z = signal(C)
    good = [(x, z) for x, z in zip(C, Z) if z is not None]
    if not good:
        return dict(tic=tic, fail='pair not removable', dips=[], nsec=len(S), nclean=0)
    t = np.concatenate([x[1] for x, z in good])
    zz = np.concatenate([z[0] for x, z in good])
    dp = np.concatenate([z[1] for x, z in good])
    wd = np.concatenate([z[2] for x, z in good])
    sec = np.concatenate([np.full(len(x[1]), x[0]) for x, z in good])
    te = np.concatenate([np.full(len(x[1]), x[3]) for x, z in good])
    out = []
    for x, z in good:
        s, tt, r, cad, crowd, p, mul, m = x
        if r is None:
            continue
        dt = float(cad)
        sd = 1.4826 * np.median(abs(r - np.median(r)))
        k = np.where(r < -max(3 * sd, 0.004))[0]
        if not len(k):
            continue
        # exclude points whose box signal is unavailable (gaps / edges)
        g = np.split(k, np.where((np.diff(k) > max(4, int(0.06 / dt))) | (np.diff(tt[k]) > 0.12))[0] + 1)
        # global indices in concatenated arrays
        start = np.where(sec == s)[0][0]
        for j in g:
            if len(j) < max(4, 0.06 / dt * 0.5):
                continue
            a, b = tt[j[0]], tt[j[-1]]
            L = b - a + dt
            fill = len(j) / (j[-1] - j[0] + 1)
            if L < 0.06 or L > 3 or fill < 0.6:
                continue
            seg_r = r[j[0]:j[-1] + 1]
            if len(j) > 3:
                d = -np.min(np.convolve(seg_r, np.ones(3) / 3, 'same'))
            else:
                d = -r[j].min()
            if d < 0.003:
                continue
            w = max(0.25, min(1.0, L))
            lft = (tt > a - w - 0.03) & (tt < a - 0.03)
            rgt = (tt > b + 0.03) & (tt < b + w + 0.03)
            if lft.sum() * dt < 0.45 * w or rgt.sum() * dt < 0.45 * w:
                continue
            q = max(abs(np.median(r[lft])), abs(np.median(r[rgt]))) / d
            if q > 0.3:
                continue
            tm = float(np.average(tt[j], weights=-r[j]))
            # strongest box signal at the dip centre
            gi = start + j[0] + int(np.argmin(r[j]))
            zc = float(zz[gi])
            dep = float(dp[gi]); leng = float(wd[gi])
            # repeated at this pair phase in other cycles (own-eclipse failure flag)
            rep = 0.0
            if p is not None and np.ptp(tt) > 2.2 * p and L < 0.6 * p:
                ph = ((tt - tm) / p + 0.5) % 1 - 0.5
                cy = np.round((tt - tm) / p)
                o = (abs(ph) * p < L / 2) & (cy != 0)
                v = [-np.min(np.convolve(r[o & (cy == zc0)], np.ones(3) / 3, 'same')) for zc0 in np.unique(cy[o]) if (o & (cy == zc0)).sum() >= 3]
                rep = float(np.max(v) / d) if v else 0.0
            # empirical p: random windows of same length in this star's light
            rng = np.random.default_rng(seed + int(tm * 1000) % 100000)
            f = []
            cov0 = np.sum(te[np.abs(t - tm) < L / 2])
            for _ in range(nf * 6):
                c = rng.choice(t)
                if abs(c - tm) < L:
                    continue
                qm = (t > c - L / 2) & (t < c + L / 2)
                if np.sum(te[qm]) < 0.5 * cov0:
                    continue
                f.append(zz[qm].max())
                if len(f) == nf:
                    break
            f = np.array(f)
            pemp = float((1 + np.sum(f >= zc)) / (1 + len(f))) if len(f) > 30 else None
            out.append(dict(tic=tic, sector=int(s), t=tm, L_h=float(L * 24), depth=float(d), z=zc,
                            depth_box=dep, len_box_h=float(leng * 24), p_emp=pemp, nf=int(len(f)),
                            rep=rep, q=float(q), fill=float(fill), sd=float(sd), cadence=float(dt),
                            crowdsap=float(crowd) if crowd == crowd else None,
                            pair_mul=float(mul) if mul is not None else None))
    out.sort(key=lambda x: -x['z'])
    noise = float(np.median([1.4826 * np.median(abs(x[2] - np.median(x[2]))) for x, z in good if x[2] is not None])) if good else 0.0
    return dict(tic=tic, fail=None, dips=out, nsec=len(S), nclean=len(good), noise=noise)


def load_star(tic):
    fs = sorted(glob.glob(os.path.join(TEAM, 'lc', str(tic), 's*.npz')))
    S = []
    for f in fs:
        z = np.load(f, allow_pickle=False)
        t = z['t'].astype(float); flux = z['flux'].astype(float)
        if len(t) < 50:
            continue
        S.append(dict(t=t, flux=flux, err=z['err'].astype(float), cadence=float(z['cadence']),
                      sector=int(z['sector']), prov=str(z['prov']), crowdsap=float(z['crowdsap'])))
    S.sort(key=lambda x: x['sector'])
    return S
