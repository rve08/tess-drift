import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "teams/deepseek2")
import four_timing as ft
import four_timing2 as ft2
from kill219_timing import load_tess, SPEC

TEAM = pathlib.Path(__file__).resolve().parent
secs = load_tess()
rows = []
for lab in ("A", "B"):
    sp = SPEC[lab]
    P, cs, PO, co = sp["P"], sp["c"], sp["otherP"], sp["oc"]
    for typ, c in zip(("p", "s"), cs):
        grid, vals, nt = ft.build_u_template(secs, P, c, PO, co)
        for z in secs:
            tm = np.median(z["t"])
            for half, m in (("a", z["t"] < tm), ("b", z["t"] >= tm)):
                zz = dict(z)
                zz["t"], zz["y"] = z["t"][m], z["y"][m]
                r = ft2.fit_shift(zz, P, grid, vals, c, PO, co, 0.0)
                if r is None:
                    continue
                rows.append(dict(pair=lab, type=typ, sector=z["sector"],
                                 half=half, tmid=float(np.median(zz["t"])),
                                 delta=r["delta"], err=r["err"],
                                 amp=r["amp"], n=r["n"], rms=r["rms"]))
pd.DataFrame(rows).to_csv(TEAM / "kill219_halfshifts.csv", index=False)

for lab in ("A", "B"):
    d = pd.DataFrame(rows)
    d = d[d.pair == lab]
    P = SPEC[lab]["P"]
    cs = SPEC[lab]["c"]
    rr = []
    for i, r in d.iterrows():
        ci = 0 if r.type == "p" else 1
        n = int(round(r.tmid / P - cs[ci] - r.delta))
        rr.append(dict(type=r.type, sector=r.sector, half=r.half, t=(n + cs[ci] + r.delta) * P,
                       n=n, err=r.err, delta=r.delta))
    rr = pd.DataFrame(rr).sort_values("t")
    t = rr.t.to_numpy()
    typ = (rr.type == "s").to_numpy(float)
    n = rr.n.to_numpy(float)
    sig = np.maximum(rr.err.to_numpy() * P * 86400, 5.0)
    X = np.c_[np.ones(len(t)), typ, n]
    q = np.linalg.lstsq(X / sig[:, None], t / sig, rcond=None)[0]
    res = (t - X @ q) * 86400
    print("\n", lab, "P", q[2], "n", len(t), "chi2", np.sum((res / sig) ** 2))
    print("OC p", np.round(res[typ == 0], 1), "s", np.round(res[typ == 1], 1))
    # fit sinusoid in the O-C, separate offsets
    out = []
    for Pout in np.exp(np.linspace(np.log(80), np.log(1000), 6000)):
        w = 2 * np.pi / Pout
        A = np.c_[(typ == 0), (typ == 1), np.cos(w * t), np.sin(w * t)]
        qq = np.linalg.lstsq(A / sig[:, None], res / sig, rcond=None)[0]
        r = res - A @ qq
        out.append((np.sum((r / sig) ** 2), Pout, np.hypot(qq[2], qq[3])))
    out.sort()
    for z in out[:8]:
        print("  P %.1f chi2 %.1f amp %.0f s" % (z[1], z[0], z[2]))
