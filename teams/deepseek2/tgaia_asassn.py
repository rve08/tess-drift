"""58-ds2-b: ASAS-SN follow-up for the top 20 Gaia-epoch T_G stars (<=100 requests)."""
from __future__ import annotations

import json
import pathlib
import time

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses_gaia"
AS = OUT / "asassn"
AS.mkdir(exist_ok=True)
BASE = "https://asassn-v3.ifa.hawaii.edu/v3"
S = requests.Session()
S.headers.update({"User-Agent": "tess-drift-deepseek2/1.0 (research; anonymous)"})

res = pd.read_csv(OUT / "gaia_epoch_test.csv", dtype={"gaia_dr4": str})
top = res.sort_values("T_G", ascending=False).head(20)
dates = pd.read_csv(OUT / "gaia_dates_1554.csv", dtype={"gaia_dr4": str})
top = top.merge(dates[["gaia_dr4", "omega_deg", "Tp_btjd"]], on="gaia_dr4", how="left")


def get(url, **kw):
    for k in range(3):
        try:
            r = S.get(url, timeout=120, **kw)
            if r.status_code == 200:
                return r
            print("status", r.status_code, url[:90], flush=True)
        except Exception as exc:  # noqa: BLE001
            print("err", repr(exc)[:100], flush=True)
        time.sleep(4 + 4 * k)
    return None


def u_of(t, P, e, om_deg, Tp):
    M = 2 * np.pi * (t - Tp) / P
    E = M.copy()
    for _ in range(30):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return np.degrees((nu + np.radians(om_deg)) % (2 * np.pi))


rows = []
for i, r in top.iterrows():
    sid = str(r.gaia_dr4)
    rf = AS / f"resolve_{sid}.json"
    lf = AS / f"lc_{sid}.csv"
    if not rf.exists():
        q = get(f"{BASE}/resolve", params={"q": f"DR4 {sid}"})
        if q is None:
            continue
        rf.write_text(q.text, encoding="utf-8")
    try:
        j = json.loads(rf.read_text())
        cand = j.get("candidates") or []
        if not cand:
            print("no candidate", sid, flush=True)
            continue
        star_id = cand[0].get("star_id")
        if not lf.exists():
            q = get(f"{BASE}/stars/{star_id}/lc", params={"format": "csv", "cols": "full"})
            if q is None:
                continue
            lf.write_bytes(q.content)
            time.sleep(1.5)
    except Exception as exc:  # noqa: BLE001
        print("err", sid, repr(exc)[:100], flush=True)
        continue
    if lf.stat().st_size < 500:
        print("small", sid, flush=True)
        continue
    lines = lf.read_text(encoding="utf-8", errors="replace").splitlines()
    hdr = [k for k, l in enumerate(lines) if not l.startswith("#")][0]
    d = pd.read_csv(lf, skiprows=hdr)
    m = (d.quality == 0) & (d.detected == 1) & np.isfinite(d.mag) & (d.mag > 5) & (d.mag < 20) & \
        (d.mag_err > 0) & (d.mag_err < 0.3)
    d = d[m].copy()
    if len(d) < 30:
        print("few", sid, len(d), flush=True)
        continue
    t = d.bjd.values - 2457000.0
    P, e, om, Tp = r.P, r.e, r.omega_deg, r.Tp_btjd
    u = u_of(t, P, e, om, Tp)
    du = np.minimum(np.abs((u - 90 + 180) % 360 - 180), np.abs((u - 270 + 180) % 360 - 180))
    thr = 360 * (2 * r.med_err_d + 0.5) / P
    inw = du < thr
    mag = d.mag.values
    # pair curve: Fourier in pair phase + linear
    pair = r.pair_lap_d
    phi = ((t - Tp) / pair) % 1.0
    X = np.vstack([np.ones(len(t)), (t - t.mean()) / 1000] +
                  [f(2 * np.pi * k * phi) for k in range(1, 4) for f in (np.cos, np.sin)]).T
    coef, *_ = np.linalg.lstsq(X, mag, rcond=None)
    rv = mag - X @ coef
    s = max(1.4826 * np.median(np.abs(rv - np.median(rv))), 0.003)
    nin = int(inw.sum()); nout = int((~inw).sum())
    if nin < 2 or nout < 5:
        print("skip", sid, nin, nout, flush=True)
        continue
    T = (rv[inw].mean() - rv[~inw].mean()) / (s * np.sqrt(1 / nin + 1 / nout))
    rows.append(dict(gaia_dr4=sid, tic=float(r.tic), G=float(r.G), P=P, T_G=float(r.T_G),
                     p_fake=float(r.p_fake), n_asassn=len(t), n_in=nin, n_out=nout,
                     med_err_d=float(r.med_err_d), T_asassn=float(T), s_asassn=float(s),
                     asassn_dmed=float(rv[inw].mean() - rv[~inw].mean())))
    print(i, sid, "n", len(t), "nin", nin, "T_asassn", round(T, 2), flush=True)
    time.sleep(1.5)

out = pd.DataFrame(rows)
out.to_csv(OUT / "gaia_epoch_asassn_top20.csv", index=False)
print("done", out.shape)
if len(out):
    print(out.to_string())
