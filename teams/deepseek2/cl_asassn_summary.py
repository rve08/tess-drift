import pathlib, glob, io
import pandas as pd, numpy as np
ROOT = pathlib.Path("teams/deepseek2/cache/changing_leads/asassn")
IDS = ["19492883", "455509774", "356318101", "279563154", "242294505", "240968435", "66033395", "80379953", "48207256"]
for tic in IDS:
    f = ROOT / f"lc_{tic}.csv"
    if not f.exists():
        print(tic, "NO ASAS-SN LC"); continue
    lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
    meta = [l for l in lines if l.startswith("#")]
    body = [l for l in lines if not l.startswith("#")]
    obj = [l for l in meta if l.startswith("# object:")]
    d = pd.read_csv(io.StringIO("\n".join(body)))
    g = d[(d.quality == 0) & (d.detected == 1) & np.isfinite(d.mag) & (d.mag < 30) & (d.mag > 0) & (d.mag_err > 0)].copy()
    print("====", tic, "rows", len(d), "q0det", len(g), "bands", d.band.value_counts().to_dict(), "q0 bands", g.band.value_counts().to_dict())
    if obj: print("   ", obj[0][:230])
    for b, x in g.groupby("band"):
        print("    band %s n=%d bjd %.1f..%.1f mag med %.3f std %.4f min %.3f max %.3f err_med %.4f cams %s" % (b, len(x), x.bjd.min(), x.bjd.max(), x.mag.median(), x.mag.std(), x.mag.min(), x.mag.max(), x.mag_err.median(), sorted(x.camera.unique())[:18]))
