"""Check ASAS-SN light curves at the Gaia orbit conjunction/width of top candidates."""
import pathlib
import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "more_giants" / "asassn"
RNG = np.random.default_rng(777)
NB = 1000

res = pd.read_csv(TEAM / "more_giants.csv")
tg = pd.read_csv(TEAM / "more_giants_followup_targets.csv")
rows = []
for i, t in tg.iterrows():
    sid = int(t.source_id)
    f = OUT / f"{sid}_lc.csv"
    if not f.exists():
        continue
    # locate the detected Gaia row: choose one with matching period & raw_hit
    q = res[(res.source_id == sid) & (res.raw_hit == True)].copy()
    if len(q) == 0:
        q = res[res.source_id == sid].copy()
    q["dd"] = np.abs(q.period.astype(float) - float(t.period))
    g = q.sort_values("dd").iloc[0]
    P = float(g.period); tc = float(g.tc); h = float(g.half_width_phase)
    try:
        d = pd.read_csv(f, comment="#", low_memory=False)
    except Exception as e:
        print("read fail", sid, e); continue
    d = d[(d.detected == 1) & np.isfinite(d.mag)].copy()
    d["tt"] = d.bjd.astype(float) - 2457000.0
    for band in ("g", "V"):
        z = d[d.band == band]
        if len(z) < 20:
            continue
        tt = z.tt.to_numpy(); mm = z.mag.to_numpy()
        ph = ((tt - tc) / P + 0.5) % 1 - 0.5
        for hh in (h, min(0.25, 2 * h)):
            iw = np.abs(ph) <= hh
            ow = np.abs(ph) > 2 * hh
            if iw.sum() < 3 or ow.sum() < 10:
                resrow = dict(source_id=sid, band=band, h_phase=hh, n_in=int(iw.sum()), n_out=int(ow.sum()),
                              depth_mag=np.nan, depth_err=np.nan, sn=np.nan,
                              n_laps_cov=0, n_laps_dip=0)
                rows.append(resrow); continue
            delta = float(np.median(mm[iw]) - np.median(mm[ow]))
            ai = RNG.integers(0, iw.sum(), (NB, iw.sum())); ao = RNG.integers(0, ow.sum(), (NB, ow.sum()))
            se = float(np.std(np.median(mm[iw][ai], axis=1) - np.median(mm[ow][ao], axis=1), ddof=1))
            k = np.round((tt - tc) / P).astype(int)
            cov = dip = 0
            for kk in np.unique(k[iw]):
                m = (k == kk) & iw
                if m.sum() >= 1:
                    cov += 1
                    if np.median(mm[m]) - np.median(mm[ow]) > 0.4 * delta and delta > 0:
                        dip += 1
            rows.append(dict(source_id=sid, band=band, h_phase=float(hh), n_in=int(iw.sum()),
                             n_out=int(ow.sum()), depth_mag=delta, depth_err=se,
                             sn=float(delta / se) if se > 0 else np.nan,
                             n_laps_cov=int(cov), n_laps_dip=int(dip)))
        print(sid, band, "n", len(z), "h", round(h, 4), "rows so far", len(rows), flush=True)

r = pd.DataFrame(rows)
r.to_csv(TEAM / "more_giants_asasn_summary.csv", index=False)
print("saved", len(r), flush=True)
print(r[(r.h_phase == r.groupby(["source_id", "band"]).h_phase.transform("min"))].to_string())
