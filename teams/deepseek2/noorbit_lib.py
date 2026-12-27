"""Local copy of GPT's no-orbit photometry rules + my frozen long1/deep1 diagnostics."""
from pathlib import Path
import csv
import numpy as np

GPT = Path(__file__).resolve().parent.parent / "gpt" / "cache" / "noorbit"


def phot(path):
    rows = list(csv.DictReader(open(path)))
    f = np.array([[float(r[j] or np.nan) for j in ("g_obs_time", "g_flux", "bp_flux", "rp_flux")]
                  for r in rows if int(r["g_n_obs"] or 0) >= 5 and float(r["g_flux_over_error"] or 0) > 20]).reshape(-1, 4)
    f = f[np.isfinite(f[:, 0] + f[:, 1]) & (f[:, 1] > 0)]
    f = f[np.argsort(f[:, 0])]
    return f[:, 0], f[:, 1:]


def dips(f):
    y = 1 - f / np.nanmedian(f, axis=0)
    g, b, r = y.T
    mad = np.median(abs(g))
    low = (g >= max(.06, 2.5 * mad)) & (b >= .4 * g) & (r >= .4 * g) & (abs(b - r) <= np.maximum(.06, .5 * g))
    return g, mad, low


def runs(t, g, mad, low, allruns=False):
    k = np.flatnonzero(low)
    best = (0., 0, 0., 0., 0., 0.); rr = []
    if len(k) < 2 or mad > .05:
        return (best, rr) if allruns else best[0]
    for i in np.flatnonzero(np.diff(k) == 1):
        a = k[i]
        if i and k[i - 1] + 1 == a and t[k[i + 1]] - t[k[i - 1]] <= 60 and t[k[-1]] - t[k[i - 1]] <= 60:
            continue
        j = i + 1
        while j + 1 < len(k) and k[j + 1] == k[j] + 1 and t[k[j + 1]] - t[a] <= 60:
            j += 1
        b = k[j]; span = t[b] - t[a]; dep = np.median(g[a:b + 1]); n = b - a + 1
        score = np.sqrt(n) * dep * (1 + min(span, 10) / 5) / (.015 + mad) * (1 + int(span >= 1))
        v = (float(score), int(n), float(span), float(dep), float(t[a]), float(t[b]))
        best = max(best, v)
        if allruns:
            rr.append(v)
    return (best, rr) if allruns else best[0]


def sparse_and_additions(path):
    """GPT's no_sparse.py logic + my frozen long1 / deep1 diagnostics."""
    t, F = phot(path)
    out = dict(sparse_mad=np.nan, sparse_groups=0, sparse=0, sparse_score=0.0,
               sparse_n=0, sparse_span=0.0, sparse_depth=0.0,
               active_mad=np.nan, long1=0, long1_span=0.0, long1_n=0,
               long1_depth=0.0, long1_score=0.0, deep1=0, deep1_time=np.nan,
               deep1_depth=0.0)
    if len(t) < 25:
        return out
    g, b, r = (1 - F / np.nanmedian(F, axis=0)).T
    base = g[g <= .06]
    mad = np.median(abs(base - np.median(base)))
    c = (((b >= .4 * g) & (r >= .4 * g) & (abs(b - r) <= np.maximum(.06, .5 * g))) |
         (np.isnan(b) & (abs(r - g) < .06) & (r > .4 * g)) |
         (np.isnan(r) & (abs(b - g) < .06) & (b > .4 * g)))
    sel = c & (g >= max(.06, 2.5 * mad))
    score = runs(t, g, mad, sel, True)[0]
    j = c & (g > max(.1, 3 * mad))
    groups = np.split(t[j], np.flatnonzero(np.diff(t[j]) >= 1) + 1) if j.any() else []
    flag = mad <= .05 and len(groups) >= 3 and max(map(len, groups)) >= 2 and max(g[j]) >= .25
    out.update(sparse_mad=float(mad), sparse_groups=int(len(groups)), sparse=int(flag),
               sparse_score=float(score[0]), sparse_n=int(score[1]), sparse_span=float(score[2]),
               sparse_depth=float(score[3]))
    # long1: group colour-confirmed faint visits separated by <0.75 d (time gaps)
    idx = np.flatnonzero(sel)
    if len(idx):
        cuts = np.flatnonzero(np.diff(t[idx]) >= 0.75) + 1
        camps = np.split(idx, cuts)
        best = None
        for camp in camps:
            if len(camp) < 2:
                continue
            tt = t[camp]; gg = g[camp]; sp = tt[-1] - tt[0]
            if sp < 3 or sp > 60:
                continue
            med = float(np.median(gg)); dep = float(np.max(gg))
            if med >= .10 and dep >= max(.15, 3 * mad) and mad <= .05:
                sc = np.sqrt(len(camp)) * med * (1 + min(sp, 10) / 5) / (.015 + mad) * 2
                if best is None or sc > best[0]:
                    best = (float(sc), len(camp), float(sp), med)
        if best:
            out.update(long1=1, long1_score=best[0], long1_n=best[1], long1_span=best[2],
                       long1_depth=best[3])
        # deepest confirmed
        i = int(np.argmax(g[idx]))
        if g[idx[i]] >= .25:
            out.update(deep1=1, deep1_time=float(t[idx[i]]), deep1_depth=float(g[idx[i]]))
    return out
