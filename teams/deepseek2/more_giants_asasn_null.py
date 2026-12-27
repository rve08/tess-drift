"""ASAS-SN phase-rotation null for the follow-up stars: is the G-band dip phase special?"""
import pathlib
import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "more_giants" / "asassn"
RNG = np.random.default_rng(4321)
rows = []
tg = pd.read_csv(TEAM / "more_giants_followup_targets_all.csv")
res = pd.read_csv(TEAM / "more_giants.csv")
for _, t in tg.iterrows():
    sid = int(t.source_id)
    f = OUT / f"{sid}_lc.csv"
    if not f.exists():
        continue
    q = res[res.source_id == sid].copy()
    q["dd"] = (q.period.astype(float) - float(t.period)).abs()
    g = q.sort_values("dd").iloc[0]
    P = float(g.period); tc = float(g.tc); h = float(g.half_width_phase)
    try:
        d = pd.read_csv(f, comment="#", low_memory=False)
    except Exception:
        continue
    d = d[(d.detected == 1) & np.isfinite(d.mag)]
    d["tt"] = d.bjd.astype(float) - 2457000.0
    for band in ("g", "V"):
        z = d[d.band == band]
        if len(z) < 100:
            continue
        tt = z.tt.to_numpy(); mm = z.mag.to_numpy()
        ph = ((tt - tc) / P) % 1.0
        def meddepth(c):
            u = ((ph - c + 0.5) % 1.0) - 0.5
            iw = np.abs(u) <= h; ow = np.abs(u) > 2 * h
            if iw.sum() < 3 or ow.sum() < 10: return np.nan
            return float(np.median(mm[iw]) - np.median(mm[ow]))
        obs = meddepth(0.0)
        if not np.isfinite(obs): continue
        cs = RNG.random(400)
        null = np.array([meddepth(c) for c in cs])
        null = null[np.isfinite(null)]
        p = float((np.sum(null >= obs) + 1) / (len(null) + 1))
        rows.append(dict(source_id=sid, band=band, depth_mag=obs,
                         p_asassn=float(p), null_p95=float(np.percentile(null, 95)),
                         null_median=float(np.median(null))))
        print(sid, band, "depth", round(obs, 4), "nullmed", round(float(np.median(null)), 4),
              "p", round(p, 4), flush=True)
pd.DataFrame(rows).to_csv(TEAM / "more_giants_asasn_null.csv", index=False)
print("saved", len(rows))
