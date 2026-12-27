"""Job 66-ds4-a: loaders and night tables for the six full-check stars.

Reads only local caches (TESS npz, ASAS-SN/Gaia csv from job 63, ZTF from
cache/full_check_ztf).  Writes full_check_<tic>_nights.csv (ASAS-SN + Gaia +
ZTF night-level series) and full_check_tess_resid_<tic>.npz (cleaned TESS).
"""
import io
import json
import os
import glob
import sys
import numpy as np
import pandas as pd

TEAM = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TEAM)
import search_lib as SL  # noqa: E402

TICS = ["130730352", "221722175", "134357753", "259983537", "363084592", "282622566"]
FULL = ["130730352", "221722175"]
SHORT = ["134357753", "259983537", "363084592", "282622566"]


def info():
    return pd.read_csv(os.path.join(TEAM, "next_400_info.csv"), dtype={"tic": str}).set_index("tic")


def orbit_row(tic, r=None):
    """The Gaia DR4 Orbital row (longest period) for a TIC."""
    if r is None:
        r = info().loc[tic]
    nss = pd.read_csv(os.path.join(TEAM, "full_check_gaia_nss_raw.csv"))
    q = nss[(nss.source_id == int(r.gaia_dr4)) & (nss.solution_type == "Orbital")]
    return q.sort_values("period").iloc[-1]


def eb_row(tic, r=None):
    if r is None:
        r = info().loc[tic]
    eb = pd.read_csv(os.path.join(TEAM, "full_check_gaia_variable_raw.csv"))
    q = eb[eb.source_id == int(r.gaia_dr4)]
    return q.iloc[0]


def gaia_source_row(tic, r=None):
    if r is None:
        r = info().loc[tic]
    gs = pd.read_csv(os.path.join(TEAM, "full_check_gaia_source.csv"))
    gs["source_id"] = gs.source_id.astype(str).str.replace(r"\.0$", "", regex=True)
    return gs[gs.source_id == str(int(r.gaia_dr4))].iloc[0]


def load_tess(tic):
    S = SL.load_star(tic)
    t = np.concatenate([x["t"] for x in S])
    y = np.concatenate([x["flux"] for x in S])
    sec = np.concatenate([np.full(len(x["t"]), x["sector"]) for x in S])
    return t, y, sec, S


def tess_resid(tic):
    """Pair-removed TESS residual from the same frozen cleaner (cached)."""
    p = os.path.join(TEAM, "full_check_tess_resid_%s.npz" % tic)
    if os.path.exists(p):
        z = np.load(p)
        return z["t"], z["r"], z["sector"]
    r = info().loc[tic]
    S = SL.load_star(tic)
    C = SL.clean(S, float(r.pair_lap_d))
    t = np.concatenate([x[1] for x in C])
    rr = np.concatenate([x[2] for x in C])
    sec = np.concatenate([np.full(len(x[1]), x[0]) for x in C])
    np.savez_compressed(p, t=t, r=rr, sector=sec)
    return t, rr, sec


def _asassn_raw(tic):
    raw = open(os.path.join(TEAM, "cache", "next400_seconddip", tic + "_lc.csv"), "rb").read()
    lines = raw.decode("utf-8", "replace").splitlines()
    h = next(i for i, l in enumerate(lines) if l.startswith("bjd,"))
    d = pd.read_csv(io.StringIO("\n".join(lines[h:])))
    obj = json.loads([l for l in lines if l.startswith("# object:")][0].split("object:", 1)[1])
    d["tt"] = d.bjd - 2457000.0
    return d, float(obj["default_aperture"])


def asassn_exposures(tic):
    """Exposure-level pair-phase + 60 d baseline residuals (same recipe as job 63)."""
    r = info().loc[tic]
    P = float(r.pair_lap_d)
    d, ap = _asassn_raw(tic)
    d = d[(d.detected == 1) & ((d.quality.astype(int) & 1559) == 0) &
          np.isfinite(d.mag) & (d.mag < 30) & (np.abs(d.aperture - ap) < 1e-6)].copy()
    out = []
    for (band, field), g in d.groupby(["band", "field"]):
        g = g.sort_values("bjd").copy()
        if len(g) < 20:
            continue
        ph = ((g.tt.values / P) % 1.0)
        nb = 80
        bi = np.minimum((ph * nb).astype(int), nb - 1)
        cs = np.full(nb, np.nan)
        for k in range(nb):
            q = g.mag.values[bi == k]
            if len(q) >= 3:
                cs[k] = np.median(q)
        fi = np.isfinite(cs)
        if fi.sum() < 20:
            continue
        cen = (np.arange(nb) + .5) / nb
        tm = np.interp(ph, np.r_[cen[fi] - 1, cen[fi], cen[fi] + 1],
                       np.r_[cs[fi], cs[fi], cs[fi]])
        g["resid"] = g.mag.values - tm
        g["night"] = np.cumsum(np.r_[True, np.diff(g.bjd.values) > .25]) + 1000
        nn = g.groupby("night").agg(t=("tt", "median"), resid=("resid", "median")).reset_index().sort_values("t")
        s = pd.Series(nn.resid.values, index=pd.to_timedelta(nn.t - nn.t.min(), unit="D"))
        base = s.rolling("60D", center=True, min_periods=5).median().fillna(s.median())
        g["base"] = np.interp(g.tt.values, nn.t.values, base.values)
        g["dm_exp"] = g.resid.values - g.base.values
        g["band"] = band
        g["field"] = field
        out.append(g[["tt", "mag", "mag_err", "quality", "dm_exp", "band", "field", "night"]])
    E = pd.concat(out, ignore_index=True).sort_values("tt")
    return E


def gaia_epoch(tic):
    lines = open(os.path.join(TEAM, "cache", "next400_seconddip", tic + "_gaia.csv")).read().splitlines()
    h = next(i for i, l in enumerate(lines) if l.startswith("transit_id,"))
    g = pd.read_csv(io.StringIO("\n".join(lines[h:])))
    g["tt"] = g.bjd_tdb_g - 2457000.0
    g = g[np.isfinite(g.g_mag) & ((g.q_g.astype(int) & 55) == 0)].copy()
    g["dm"] = g.g_mag - np.median(g.g_mag)
    return g


def ztf_epoch(tic):
    p = os.path.join(TEAM, "cache", "full_check_ztf", tic + ".csv")
    if not os.path.exists(p) or os.path.getsize(p) < 200:
        return pd.DataFrame()
    d = pd.read_csv(p)
    if len(d) == 0:
        return d
    d["tt"] = d.mjd - 56999.5
    d = d[np.isfinite(d.mag) & (d.catflags == 0)].copy()
    if len(d) == 0:
        return d
    d["band"] = d.filtercode.astype(str)
    return d


def nightify(t, val, gap):
    """Group sorted points into nights (gap > gap days) -> DataFrame t, dm, n."""
    order = np.argsort(t)
    t = np.asarray(t)[order]; val = np.asarray(val)[order]
    if len(t) == 0:
        return pd.DataFrame(columns=["t", "dm", "n"])
    grp = np.cumsum(np.r_[True, np.diff(t) > gap]) + 1000
    d = pd.DataFrame(dict(t=t, dm=val, g=grp))
    n = d.groupby("g").agg(t=("t", "median"), dm=("dm", "median"), n=("t", "size"),
                           t_lo=("t", "min"), t_hi=("t", "max")).reset_index(drop=True)
    return n


def build_night_tables(tic):
    """One row per dataset night: dataset, t, dm, n, t_lo, t_hi."""
    rows = []
    E = asassn_exposures(tic)
    for (band, field), g in E.groupby(["band", "field"]):
        n = nightify(g.tt.values, g.dm_exp.values, 0.25)
        n["dataset"] = "asassn_" + band + "_" + field
        n["kind"] = "asassn"
        rows.append(n)
    g = gaia_epoch(tic)
    # Gaia transits are individual measurements, not a nightly average: keep
    # one row per transit (the "night" unit of this dataset).
    n = pd.DataFrame(dict(t=g.tt.values, dm=g.dm.values, n=1,
                          t_lo=g.tt.values, t_hi=g.tt.values))
    n["dataset"] = "gaia_G"
    n["kind"] = "gaia"
    rows.append(n)
    z = ztf_epoch(tic)
    if len(z):
        for band, gg in z.groupby("band"):
            # remove a 30-d running median baseline if enough nights
            n = nightify(gg.tt.values, gg.mag.values, 0.25)
            s = pd.Series(n.dm.values, index=pd.to_timedelta(n.t - n.t.min(), unit="D"))
            base = s.rolling("30D", center=True, min_periods=5).median().fillna(s.median())
            n["dm"] = n.dm.values - base.values
            n["dataset"] = "ztf_" + band
            n["kind"] = "ztf"
            rows.append(n)
    N = pd.concat(rows, ignore_index=True)
    return N


if __name__ == "__main__":
    for tic in TICS:
        N = build_night_tables(tic)
        N.to_csv(os.path.join(TEAM, "full_check_%s_nights.csv" % tic), index=False)
        t, r, sec = tess_resid(tic)
        print(tic, "nights", len(N), N.groupby("dataset").size().to_dict(),
              "clean TESS n", len(t), flush=True)
