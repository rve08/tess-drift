import numpy as np, glob, sys, os, json

tic = sys.argv[1] if len(sys.argv) > 1 else '458740670'
which = sys.argv[2] if len(sys.argv) > 2 else 'A'
pairs = {'458740670': (6.262763, 7.020949), '271186951': (1.731640, 2.094467),
         '414475823': (3.478030, 3.657508), '466187603': (2.215994, 3.821443),
         '29046597': (2.231111, 3.094958)}[tic]
P = pairs['AB'.index(which)]
d = f'teams/deepseek3/cache/five_laps/{tic}'
files = sorted(glob.glob(d + '/qlp_*.npz') + glob.glob(d + '/spoc_*.npz'))
t = []; y = []; sec = []; src = []
for f in files:
    z = np.load(f)
    tt = z['t'].astype(float); yy = z['f'].astype(float)
    m = np.isfinite(tt) & np.isfinite(yy) & (yy > 0)
    t.append(tt[m]); y.append(yy[m] / np.median(yy[m]))
    sec.append(np.full(m.sum(), int(os.path.basename(f).split('_')[1].split('.')[0])))
    src.append(np.full(m.sum(), os.path.basename(f).split('_')[0]))
t = np.concatenate(t); y = np.concatenate(y); sec = np.concatenate(sec); src = np.concatenate(src)
print('n', len(t))

# global phase profile to find the eclipse center
ph = (t / P) % 1.0
nb = 500
idx = np.minimum((ph * nb).astype(int), nb - 1)
med = np.array([np.median(y[idx == i]) if np.any(idx == i) else np.nan for i in range(nb)])
i0 = np.nanargmin(med)
c0 = (i0 + 0.5) / nb
print('deepest bin phase', i0 / nb, 'med', med[i0], 'c0', c0)

# refine the period from the phase drift? start with fixed P. Build template around c0,
# using phase relative to c0 (so center at 0)
rel = ((ph - c0 + 0.5) % 1.0) - 0.5
win = np.abs(rel) < 0.06
print('window points', win.sum())

# template: median in 0.0015 phase bins
edges = np.arange(-0.06, 0.06001, 0.0015)
centers = 0.5 * (edges[1:] + edges[:-1])
tmpl = np.array([np.median(y[win & (rel >= edges[i]) & (rel < edges[i + 1])])
                 if np.any(win & (rel >= edges[i]) & (rel < edges[i + 1])) else np.nan
                 for i in range(len(centers))])
# fill nan by interpolation
ok = np.isfinite(tmpl)
tmpl = np.interp(centers, centers[ok], tmpl[ok])
# baseline estimate
base = np.median(y[win & (np.abs(rel) > 0.045)])
print('baseline', base, 'tmpl min', tmpl.min())

# per-sector shift: grid delta (days), evaluate template at rel - delta/P
deltas = np.linspace(-0.15, 0.15, 601)  # days
res = []
for s in sorted(set(sec)):
    m = (sec == s) & win
    ts = t[m]; ys = y[m]; rs = rel[m]
    if len(ts) < 30:
        continue
    # only evaluate on a subset to speed up
    best = None
    for dd in deltas:
        r2 = ((rs - dd / P + 0.5) % 1.0) - 0.5
        mm = np.abs(r2) < 0.06
        if mm.sum() < 20:
            continue
        model = np.interp(r2[mm], centers, tmpl)
        # constant offset via median of residual
        c = np.median(ys[mm] - model)
        chi2 = np.sum((ys[mm] - model - c) ** 2)
        if best is None or chi2 < best[0]:
            best = (chi2, dd, c, mm.sum())
    if best is not None:
        chi2, dd, c, nn = best
        res.append((s, dd, chi2 / max(nn, 1), nn, np.sqrt(np.mean((ys - np.interp(((rs - dd/P + 0.5) % 1.0) - 0.5, centers, tmpl)) ** 2))))
        print(f'sector {s:4d}: delta={dd*1440:+8.2f} min  rms={np.sqrt(chi2/nn):.4f}  n={nn}')

print('per sector days offsets:', [(int(s), round(dd, 5)) for s, dd, *_ in res])
