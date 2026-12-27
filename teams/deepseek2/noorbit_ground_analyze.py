"""Summarize ZTF, ASAS-3 and ASAS-SN checks for the top-30 no-orbit candidates."""
import pathlib, re
import numpy as np
import pandas as pd
from astropy.timeseries import LombScargle

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "noorbit_ground"
TOP = pd.read_csv(TEAM / "dark_without_orbit_top30.csv")
RNG = np.random.default_rng(99)


def sep_arcsec(ra, dec, ra0, dec0):
    return np.hypot((ra - ra0) * np.cos(np.deg2rad(dec0)), dec - dec0) * 3600.0


def ls_period(t, y, err=None):
    if len(t) < 20:
        return np.nan, np.nan, 0
    yy = y - np.median(y)
    if np.ptp(yy) <= 0:
        return np.nan, np.nan, len(t)
    try:
        ls = LombScargle(t, yy, err)
        freq, power = ls.autopower(minimum_frequency=1 / 2000.0, maximum_frequency=1 / 2.0,
                                   samples_per_peak=4)
        k = int(np.argmax(power))
        try:
            fap = float(ls.false_alarm_probability(power[k], method="baluev"))
        except Exception:
            fap = np.nan
        return float(1 / freq[k]), fap, len(t)
    except Exception:
        return np.nan, np.nan, len(t)


def nightly(t, y):
    if len(t) == 0:
        return np.array([]), np.array([]), np.array([])
    day = np.floor(t).astype(int)
    rows = []
    for d in np.unique(day):
        m = day == d
        rows.append((float(np.median(t[m])), float(np.median(y[m])), int(m.sum())))
    a = np.array(rows)
    return a[:, 0], a[:, 1], a[:, 2].astype(int)


def summarize(t, y, label, event_start, event_end, out):
    """y = fractional loss (positive=fainter).  Returns dict additions."""
    if len(t) == 0:
        return
    mad = 1.4826 * np.median(abs(y - np.median(y)))
    thr = max(0.06, 3.5 * mad)
    nt, ny, nn = nightly(t, y)
    out[f"{label}_n"] = int(len(t))
    out[f"{label}_nights"] = int(len(nt))
    out[f"{label}_mad"] = float(mad)
    out[f"{label}_max_loss"] = float(np.max(y))
    # nights above threshold
    deep = ny >= thr
    out[f"{label}_deep_nights"] = int(deep.sum())
    if deep.any():
        out[f"{label}_deep_times"] = ";".join(f"{v:.1f}" for v in nt[deep][:30])
        out[f"{label}_deep_years"] = int(len(np.unique(np.floor(nt[deep] / 365.25))))
    else:
        out[f"{label}_deep_times"] = ""
        out[f"{label}_deep_years"] = 0
    ev = (t >= event_start - 1) & (t <= event_end + 1)
    out[f"{label}_event_n"] = int(ev.sum())
    if ev.sum() > 0:
        out[f"{label}_event_med"] = float(np.median(y[ev]))
        out[f"{label}_event_max"] = float(np.max(y[ev]))
    else:
        out[f"{label}_event_med"] = np.nan
        out[f"{label}_event_max"] = np.nan
    per, fap, nls = ls_period(nt, ny)
    out[f"{label}_ls_period"] = per
    out[f"{label}_ls_fap"] = fap


def parse_asas3(text):
    lines = text.splitlines()
    blocks = []; cur = None
    for ln in lines:
        if ln.startswith("#dataset="):
            if cur is not None: blocks.append(cur)
            cur = dict(rows=[], header=None)
        elif cur is None:
            continue
        elif ln.startswith("#") and "HJD" in ln and "MAG_0" in ln:
            cur["header"] = ln[1:].split()
        elif ln and not ln.startswith("#") and cur is not None:
            cur["rows"].append(ln.split())
    if cur is not None: blocks.append(cur)
    best = []
    for b in blocks:
        for r in b["rows"]:
            if len(r) < 13: continue
            try:
                hjd = float(r[0]); m2 = float(r[3]); mer = float(r[8]); grade = r[11]
            except Exception:
                continue
            if grade in ("A", "B") and np.isfinite(m2) and 0 < mer < 0.2 and m2 < 25:
                best.append((hjd - 5197.5, m2, mer))
    if not best:
        return np.array([]), np.array([])
    a = pd.DataFrame(best, columns=["t", "m", "e"]).drop_duplicates("t")
    med = np.median(a.m)
    return a.t.to_numpy(), 1 - 10 ** (-0.4 * (a.m.to_numpy() - med))


rows = []
for _, r in TOP.iterrows():
    sid = int(r.source_id); ra = float(r.ra); dec = float(r.dec)
    o = dict(source_id=sid, ra=ra, dec=dec, phot_g_mean_mag=r.phot_g_mean_mag,
             classifier=r.classifier_best_class_name, frequency=r.frequency,
             ea_period=(1.0 / r.frequency if np.isfinite(r.frequency) and r.frequency > 0 else np.nan),
             score=r.score, span=r.span, depth=r.depth, start=r.start, end=r.end,
             shuffle_p=r.shuffle_p, grouped_p=r.grouped_p, sparse=r["sparse"])
    # ZTF
    f = OUT / "ztf" / f"{sid}.csv"
    if f.exists() and f.stat().st_size > 200:
        try:
            d = pd.read_csv(f)
            d = d[(d.catflags == 0) & (d.magerr > 0) & (d.magerr < 0.08)]
            s = sep_arcsec(d.ra.to_numpy(float), d.dec.to_numpy(float), ra, dec)
            d = d[s < 1.6]
            if len(d):
                tt = d.hjd.to_numpy(float) - 2455197.5
                for fl in sorted(d.filtercode.astype(str).unique()):
                    z = d[d.filtercode.astype(str) == fl]
                    tm = z.hjd.to_numpy(float) - 2455197.5
                    mm = z.mag.to_numpy(float)
                    y = 1 - 10 ** (-0.4 * (mm - np.median(mm)))
                    summarize(tm, y, "ztf" + fl[:1], r.start, r.end, o)
        except Exception as e:
            o["ztf_error"] = repr(e)[:80]
    # ASAS-3
    f = OUT / "asas3" / f"{sid}.txt"
    if f.exists() and f.stat().st_size > 500:
        try:
            tt, y = parse_asas3(f.read_text(encoding="utf-8", errors="replace"))
            summarize(tt, y, "asas3", r.start, r.end, o)
        except Exception as e:
            o["asas3_error"] = repr(e)[:80]
    # ASAS-SN (only top10 fetched)
    f = OUT / "asassn" / f"{sid}_lc.csv"
    if f.exists() and f.stat().st_size > 1000:
        try:
            d = pd.read_csv(f, comment="#", low_memory=False)
            d = d[(d.detected == 1) & np.isfinite(d.mag)]
            for band in ("g", "V"):
                z = d[d.band == band]
                if len(z):
                    tt = z.bjd.to_numpy(float) - 2455197.5
                    mm = z.mag.to_numpy(float)
                    y = 1 - 10 ** (-0.4 * (mm - np.median(mm)))
                    summarize(tt, y, "asassn" + band, r.start, r.end, o)
        except Exception as e:
            o["asassn_error"] = repr(e)[:80]
    rows.append(o)
    print(sid, {k: v for k, v in o.items() if any(x in k for x in ["_n", "_mad", "_event_med", "_deep_years", "_ls_period"])}, flush=True)

out = pd.DataFrame(rows)
out.to_csv(TEAM / "dark_without_orbit_ground_summary.csv", index=False)
# compact display: which datasets cover the event and show losses
cols = [c for c in out.columns if c.endswith("_n") or c.endswith("_mad") or c.endswith("_event_n") or
        c.endswith("_event_med") or c.endswith("_deep_nights") or c.endswith("_deep_years") or c.endswith("_ls_period")]
print(out[["source_id", "ea_period"] + cols].to_string(index=False))
