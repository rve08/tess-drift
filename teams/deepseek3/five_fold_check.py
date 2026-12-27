import numpy as np, glob, os, sys

tic = sys.argv[1] if len(sys.argv) > 1 else '458740670'
pairs = {'458740670': (6.262763, 7.020949), '271186951': (1.731640, 2.094467),
         '414475823': (3.478030, 3.657508), '466187603': (2.215994, 3.821443),
         '29046597': (2.231111, 3.094958)}[tic]
d = f'teams/deepseek3/cache/five_laps/{tic}'
ts = []
for f in sorted(glob.glob(d + '/qlp_*.npz') + glob.glob(d + '/spoc_*.npz')):
    z = np.load(f)
    t = z['t'].astype(float); y = z['f'].astype(float)
    m = np.isfinite(t) & np.isfinite(y)
    t, y = t[m], y[m]
    med = np.median(y)
    print(os.path.basename(f), len(t), 't', round(t.min(), 2), round(t.max(), 2), 'med', med)
    ts.append((os.path.basename(f), t, y / med))
allt = np.concatenate([x[1] for x in ts]); ally = np.concatenate([x[2] for x in ts])
for k, P in zip('AB', pairs):
    for j in range(2):
        ph = ((allt / P) + j * 0.5) % 1.0
        # bins 50: median relative flux
        b = np.linspace(0, 1, 51)
        idx = np.digitize(ph, b) - 1
        med = np.array([np.median(ally[idx == i]) if np.any(idx == i) else np.nan for i in range(50)])
        imin = np.nanargmin(med)
        print(f'pair {k} P={P} j={j}: deepest bin {imin/50:.2f}-{(imin+1)/50:.2f} med={med[imin]:.4f} '
              f'min={np.nanmin(med):.4f} scatter={np.nanstd(med):.4f}')
