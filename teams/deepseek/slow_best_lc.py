"""62-ds-b: quick own QLP look at one sector per candidate (durations/depths)."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd
import requests
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "slow_lc"
OUT.mkdir(parents=True, exist_ok=True)
T = "https://mast.stsci.edu/api/v0/invoke"
s = pd.read_csv(TEAM / "slow_sample83.csv")
BAD = {14, 15, 80, 85, 99, 100, 101, 102, 103, 104, 105}
CANDS = [388198040, 356787834, 238899811, 255618973, 353374816, 393227936, 91357417, 199753459, 353374816]


def mast_products(tic):
    cache = OUT / f"{tic}_products.csv"
    if cache.exists():
        return pd.read_csv(cache)
    req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 2000,
           "params": {"columns": "obs_id,provenance_name,sequence_number,t_exptime,dataURL",
                      "filters": [{"paramName": "target_name", "values": [str(tic)]},
                                  {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
    r = requests.post(T, data={"request": json.dumps(req)}, timeout=120)
    d = pd.DataFrame(r.json().get("data", []))
    d = d[d.dataURL.astype(str).str.endswith(("_lc.fits", "_llc.fits"))]
    d.to_csv(cache, index=False)
    return d


def measure(tic):
    row = s[s.tic.astype(int) == tic].iloc[0]
    dips = np.array([float(x) for x in str(row.dip_times_btjd).split()])
    prod = mast_products(tic)
    q = prod[prod.provenance_name == "QLP"].copy()
    if len(q) == 0:
        return tic, "no QLP"
    for dt in dips:
        sec = int(np.floor(1 + (dt - 1325.0) / 27.4))
        z = q[q.sequence_number.astype(int).isin([sec, sec - 1, sec + 1])]
        z = z[~z.sequence_number.astype(int).isin(BAD)]
        if len(z) == 0:
            continue
        # prefer 600/200 s, largest coverage; take first
        rr = z.sort_values("t_exptime").iloc[0]
        fn = OUT / f"{tic}_s{int(rr.sequence_number):04d}.fits"
        if not fn.exists():
            url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + requests.utils.quote(str(rr.dataURL), safe="")
            rrget = requests.get(url, timeout=180)
            if rrget.status_code != 200 or len(rrget.content) < 10000:
                continue
            fn.write_bytes(rrget.content)
        with fits.open(fn) as h:
            d = h[1].data
            t = np.asarray(d["TIME"], float); y = np.asarray(d["SAP_FLUX"], float)
            qual = np.asarray(d["QUALITY"]).astype(int)
        k = np.isfinite(t + y) & (qual == 0) & (y > 0)
        t, y = t[k], y[k]
        if len(t) < 100:
            continue
        within = [x for x in dips if t.min() - .1 < x < t.max() + .1]
        if not within:
            continue
        base = np.percentile(y, 90)
        y = y / base
        outs = []
        for x in within:
            w = (t > x - 0.5) & (t < x + 0.5)
            if w.sum() < 10:
                continue
            tt, yy = t[w], y[w]
            i = int(np.argmin(yy)); dep = 1 - yy[i]; half = 1 - dep / 2
            l = i; r = i
            while l > 0 and yy[l - 1] < half: l -= 1
            while r < len(yy) - 1 and yy[r + 1] < half: r += 1
            outs.append((round(float(tt[i]), 3), round(float(dep), 3), round(float(tt[r] - tt[l]), 3)))
        if outs:
            return tic, dict(sector=int(rr.sequence_number), exptime=rr.t_exptime, dips=outs)
    return tic, "no usable sector"


for tic in dict.fromkeys(CANDS):
    tic, res = measure(int(tic))
    print(tic, res, flush=True)
