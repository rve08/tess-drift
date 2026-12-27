"""Input readers and pair-cleaned ground-based series for job 63-ds4-a."""
import json
import os
import re
import numpy as np
import pandas as pd

TEAM = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(TEAM, "cache", "second_dip")
TICS = ["441738417", "170185718", "387107961", "176615103", "187261476", "430002604",
        "431878376"]


def load_info():
    d = pd.read_csv(os.path.join(TEAM, "unsearched_ranked.csv"), dtype={"tic": str})
    d["tic"] = d["tic"].str.replace(r"\.0$", "", regex=True)
    return d.set_index("tic")


def load_outer():
    d = pd.read_csv(os.path.join(TEAM, "all_candidate_nss.csv"), dtype={"tic": str})
    return d.sort_values("period", ascending=False).drop_duplicates("tic").set_index("tic")


def read_asassn_header(tic):
    p = os.path.join(RAW, "asassn_%s.csv" % tic)
    lines = open(p, encoding="utf-8").read().splitlines()
    h = next(i for i, l in enumerate(lines) if l.startswith("bjd,"))
    d = pd.read_csv(p, skiprows=h)
    obj = json.loads([l for l in lines if l.startswith("# object:")][0].split("object:", 1)[1])
    return d, obj


def load_asassn(tic):
    d, obj = read_asassn_header(tic)
    d["tt"] = d["bjd"] - 2457000.0
    return d, obj


def read_gaia(tic):
    p = os.path.join(RAW, "gaia_epoch_%s.csv" % tic)
    lines = open(p, encoding="utf-8").read().splitlines()
    h = next(i for i, l in enumerate(lines) if not l.startswith("#") and l.strip())
    g = pd.read_csv(p, skiprows=h)
    g["tt"] = g["bjd_tdb_g"] - 2457000.0
    return g


def asassn_residual_nights(tic, info):
    """Nightly good-quality g/V curves after removing a phase curve at P_pair."""
    d, obj = load_asassn(tic)
    ap = float(obj["default_aperture"])
    d = d[(d.detected == 1) & ((d.quality.astype(int) & 1559) == 0) &
          np.isfinite(d.mag) & (d.mag < 30) & (np.abs(d.aperture - ap) < 1e-6)].copy()
    P = float(info.loc[tic, "pair_lap_d"])
    d["phase"] = (d.tt / P) % 1.0
    out = []
    for (band, field), g in d.groupby(["band", "field"]):
        g = g.sort_values("bjd").copy()
        if len(g) < 20:
            continue
        nb = 80
        bins = np.minimum((g.phase.values * nb).astype(int), nb - 1)
        cs = np.full(nb, np.nan)
        for k in range(nb):
            q = g.mag.values[bins == k]
            if len(q) >= 3:
                cs[k] = np.median(q)
        fi = np.isfinite(cs)
        if fi.sum() < 20:
            continue
        cen = (np.arange(nb) + 0.5) / nb
        tmpl = np.interp(g.phase.values, np.r_[cen[fi] - 1, cen[fi], cen[fi] + 1],
                         np.r_[cs[fi], cs[fi], cs[fi]])
        g["resid"] = g.mag.values - tmpl
        g["night"] = np.cumsum(np.r_[True, np.diff(g.bjd.values) > 0.25]) + 1000
        nn = g.groupby("night").agg(t=("tt", "median"), resid=("resid", "median"),
                                    mag=("mag", "median"), err=("mag_err", "median"),
                                    n=("tt", "size"), q=("quality", "max"),
                                    bjd_min=("bjd", "min"), bjd_max=("bjd", "max")).reset_index()
        nn["field"] = field
        nn["band"] = band
        out.append(nn)
    if not out:
        return pd.DataFrame()
    n0 = pd.concat(out, ignore_index=True)
    parts = []
    for (band, field), g in n0.groupby(["band", "field"]):
        g = g.sort_values("t").copy()
        s = pd.Series(g.resid.values, index=pd.to_timedelta(g.t - g.t.min(), unit="D"))
        base = s.rolling("60D", center=True, min_periods=5).median()
        base = base.fillna(s.median())
        g["dm"] = g.resid.values - base.values
        parts.append(g)
    n = pd.concat(parts, ignore_index=True)
    return n


def asassn_residual_exposures(tic, info):
    """Exposure-level residual after the same pair-phase and slow baseline model."""
    d, obj = load_asassn(tic)
    ap = float(obj["default_aperture"])
    d = d[(d.detected == 1) & ((d.quality.astype(int) & 1559) == 0) &
          np.isfinite(d.mag) & (d.mag < 30) & (np.abs(d.aperture - ap) < 1e-6)].copy()
    P = float(info.loc[tic, "pair_lap_d"])
    d["phase"] = (d.tt / P) % 1.0
    out = []
    for (band, field), g in d.groupby(["band", "field"]):
        g = g.sort_values("bjd").copy()
        if len(g) < 20:
            continue
        nb = 80
        bins = np.minimum((g.phase.values * nb).astype(int), nb - 1)
        cs = np.full(nb, np.nan)
        for k in range(nb):
            q = g.mag.values[bins == k]
            if len(q) >= 3:
                cs[k] = np.median(q)
        fi = np.isfinite(cs)
        if fi.sum() < 20:
            continue
        cen = (np.arange(nb) + 0.5) / nb
        tmpl = np.interp(g.phase.values, np.r_[cen[fi] - 1, cen[fi], cen[fi] + 1],
                         np.r_[cs[fi], cs[fi], cs[fi]])
        g["resid"] = g.mag.values - tmpl
        g["night"] = np.cumsum(np.r_[True, np.diff(g.bjd.values) > 0.25]) + 1000
        nn = g.groupby("night").agg(t=("tt", "median"), resid=("resid", "median")).reset_index()
        s = pd.Series(nn.resid.values, index=pd.to_timedelta(nn.t - nn.t.min(), unit="D"))
        base = s.rolling("60D", center=True, min_periods=5).median().fillna(s.median())
        # Baseline as a function of nightly time, interpolated back to exposures.
        g["base"] = np.interp(g.tt.values, nn.t.values, base.values)
        g["dm_exp"] = g.resid.values - g.base.values
        g["field"] = field
        g["band"] = band
        out.append(g[["tt", "bjd", "mag", "mag_err", "quality", "phase", "resid",
                      "dm_exp", "night", "field", "band"]])
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def parse_asas3(tic):
    """Return (metadata list, rows) from the partial-but-complete ASAS-3 ASCII payload."""
    p = os.path.join(RAW, "asas3_%s.dat" % tic)
    if not os.path.exists(p):
        return [], pd.DataFrame()
    lines = open(p, "rb").read().decode("ascii", "replace").splitlines()
    if not any(l.startswith("#ndata=") for l in lines):
        return [], pd.DataFrame()
    blocks = []
    rows = []
    headers = [i for i, l in enumerate(lines) if l.startswith("#") and "HJD" in l]
    prev = 0
    for hi in headers:
        meta = {}
        for h in lines[prev:hi]:
            m = re.match(r"#(\w+)=\s*(.*)", h)
            if m:
                meta[m.group(1)] = m.group(2).strip()
        cols = lines[hi].lstrip("#").split()
        j = hi + 1
        vals = []
        while j < len(lines) and not lines[j].startswith("#") and lines[j].strip():
            vals.append(lines[j].split())
            j += 1
        if vals:
            blocks.append(dict(meta=meta, columns=cols, vals=vals,
                               declared=int(meta.get("ndata", len(vals))), actual=len(vals)))
        prev = j
    for bi, b in enumerate(blocks):
        for v in b["vals"]:
            if len(v) != len(b["columns"]):
                continue
            try:
                row = {c: float(x) for c, x in zip(b["columns"], v) if c not in ("GRADE",)}
                row["GRADE"] = v[b["columns"].index("GRADE")]
            except Exception:
                continue
            row.update(block=bi + 1, nheader=b["meta"].get("nheader", 0),
                       ra_h=b["meta"].get("ra", ""), dec_h=b["meta"].get("dec", ""),
                       dataset=b["meta"].get("dataset", ""))
            rows.append(row)
    return blocks, pd.DataFrame(rows)
