import numpy as np, glob, sys, os

tic = sys.argv[1] if len(sys.argv) > 1 else '458740670'
which = sys.argv[2] if len(sys.argv) > 2 else 'A'
pairs = {'458740670': (6.262763, 7.020949), '271186951': (1.731640, 2.094467),
         '414475823': (3.478030, 3.657508), '466187603': (2.215994, 3.821443),
         '29046597': (2.231111, 3.094958)}[tic]
P = pairs['AB'.index(which)]
d = f'teams/deepseek3/cache/five_laps/{tic}'
files = sorted(glob.glob(d + '/qlp_*.npz') + glob.glob(d + '/spoc_*.npz'))
t = []; y = []; sec = []
for f in files:
    z = np.load(f)
    tt = z['t'].astype(float); yy = z['f'].astype(float)
    m = np.isfinite(tt) & np.isfinite(yy) & (yy > 0)
    t.append(tt[m]); y.append(yy[m] / np.median(yy[m]))
    sec.append(np.full(m.sum(), int(os.path.basename(f).split('_')[1].split('.')[0])))
t = np.concatenate(t); y = np.concatenate(y); sec = np.concatenate(sec)
ph = (t / P) % 1.0
# find c0 from global profile
nb = 500; idx = np.minimum((ph * nb).astype(int), nb - 1)
med = np.array([np.median(y[idx == i]) if np.any(idx == i) else np.nan for i in range(nb)])
c0 = (np.nanargmin(med) + 0.5) / nb
rel = ((ph - c0 + 0.5) % 1.0) - 0.5
print('c0', c0)

for half in [0]:
    out = []
    for s in sorted(set(sec)):
        m = (sec == s) & (np.abs(rel) < 0.035)
        ts = t[m]; ys = y[m]; rs = rel[m]
        if len(ts) < 20:
            continue
        # subtract local out-of-eclipse level: use median at 0.03-0.05
        base = np.median(y[(sec == s) & (np.abs(rel) > 0.04) & (np.abs(rel) < 0.08)])
        w = np.clip(base - ys, 0, None)
        # weighted mean time
        tw = np.sum(w * ts) / np.sum(w)
        # the eclipse center in the folded phase: epoch time near mean(t)
        # shift in phase relative to c0
        phase_c = (tw / P) % 1.0
        dph = ((phase_c - c0 + 0.5) % 1.0) - 0.5
        print(f'sector {s:4d} tw={tw:.5f} dphase={dph:+.5f} dtime={dph*P*1440:+.1f} min base={base:.4f} n={len(ts)}')
        out.append((s, dph * P))
    # linear fit of delta vs time to see period error
    tt = np.array([np.mean(t[sec == s]) for s, _ in out]); dd = np.array([d for _, d in out])
    A = np.vstack([np.ones(len(tt)), tt - tt.mean()]).T
    co, *_ = np.linalg.lstsq(A, dd, rcond=None)
    print('linear slope d(delta)/dt=%.3e  -> dP/P=%.3e  dP=%.5f' % (co[1], co[1], co[1] * P))
