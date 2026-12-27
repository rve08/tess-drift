import numpy as np, glob, sys

tic = sys.argv[1] if len(sys.argv) > 1 else '458740670'
pairs = {'458740670': (6.262763, 7.020949), '271186951': (1.731640, 2.094467),
         '414475823': (3.478030, 3.657508), '466187603': (2.215994, 3.821443),
         '29046597': (2.231111, 3.094958)}[tic]
d = f'teams/deepseek3/cache/five_laps/{tic}'
ts = []
for f in sorted(glob.glob(d + '/qlp_*.npz') + glob.glob(d + '/spoc_*.npz')):
    z = np.load(f)
    t = z['t'].astype(float); y = z['f'].astype(float)
    m = np.isfinite(t) & np.isfinite(y) & (y > 0)
    ts.append((t[m], y[m] / np.median(y[m])))
t = np.concatenate([x[0] for x in ts]); y = np.concatenate([x[1] for x in ts])

for k, P in zip('AB', pairs):
    print('\n=== pair', k, 'P', P)
    for half in (0.0, 0.5):
        ph = ((t / P) + half) % 1.0
        # bin 0.004 ; print around lowest
        nb = 250
        idx = np.minimum((ph * nb).astype(int), nb - 1)
        med = np.array([np.median(y[idx == i]) if np.any(idx == i) else np.nan for i in range(nb)])
        i0 = np.nanargmin(med)
        # find width: bins below 0.995 (outside)
        out = np.nanmedian(med)
        print('half', half, 'deepest bin', i0 / nb, 'med', med[i0], 'outside med', out)
        # print bins within +-10 of deepest
        js = [(i0 + j) % nb for j in range(-10, 11)]
        print(' '.join(f'{(i0+j)/nb % 1:.3f}:{(med[(i0+j)%nb]):.4f}' for j in range(-10, 11)))
