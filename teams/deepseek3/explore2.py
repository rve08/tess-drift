import pandas as pd, numpy as np

p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['t'] = q.bjd - 2455197.5

for (b, c), g in q.groupby(['band', 'camera']):
    med = g.mag.median()
    g = g.sort_values('t')
    deep = g[g.mag > med + 0.12]
    # cluster by time gaps > 25 d
    clusters = []
    cur = []
    for _, r in deep.iterrows():
        if cur and r.t - cur[-1].t > 25:
            clusters.append(pd.DataFrame(cur)); cur = []
        cur.append(r)
    if cur: clusters.append(pd.DataFrame(cur))
    print(f'\n=== {b} {c} med={med:.3f}  clusters={len(clusters)}')
    for cl in clusters:
        print(f"  t {cl.t.min():8.2f}-{cl.t.max():8.2f} (mid {cl.t.mean():8.2f}) n={len(cl):3d} "
              f"maxdmag={(cl.mag.max()-med):.3f} meddmag={(cl.mag-med).median():.3f}")
    # all gaps: show every point around clusters of wide deep
    # count points in the out-of-dip baseline
    print('  n out', (g.mag <= med + 0.12).sum())
