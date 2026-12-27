import pathlib, numpy as np, collections
p=pathlib.Path("cache/odd_eclipses/scanangle/tess")
d=collections.defaultdict(list)
for f in p.glob("*.npz"):
    z=np.load(f); tic,sec=f.stem.rsplit("_",1)
    d[tic].append((int(sec),str(z["provenance"]),len(z["t"]),float(z["t"].min()),float(z["t"].max())))
for tic in sorted(d): print(tic,len(d[tic]),"sectors",sorted(x[0] for x in d[tic]),"provs",collections.Counter(x[1] for x in d[tic]))
