import os, pandas as pd
tics = set(str(int(x)) for x in pd.read_csv('teams/deepseek2/cache/triple_eclipses_gaia/sfv_best15.csv').tic)
hits = {}
for dp, dn, fn in os.walk('teams'):
    for d in dn:
        for t in tics:
            if t in d:
                hits.setdefault(t, []).append(os.path.join(dp, d))
    for f in fn:
        for t in tics:
            if t in f:
                hits.setdefault(t, []).append(os.path.join(dp, f))
print({k: len(v) for k, v in hits.items()})
for k, v in list(hits.items())[:20]:
    print(k, v[:5])
