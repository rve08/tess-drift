"""Longer-clock follow-up for the top-ten average-clock leads.

Measure a common phase shift (delay) of the double-eclipse TESS template in
ASAS-SN, ASAS-3 and Gaia epoch-photometry blocks.  The delay in seconds is the
same 'average clock' coordinate as the TESS midpoint O-C (common shift of both
eclipses; apsidal separation changes are left to the separate amplitudes).
"""
from __future__ import annotations
import argparse, pathlib
import numpy as np, pandas as pd
from scipy.optimize import minimize_scalar

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "hidden_clock"
LN2 = np.log(2.0)


def load_valid():
    d = pd.read_csv(TEAM / "turn_sector_times.csv")
    d = d[d["valid"] == True].copy()
    good = ((d.e_dp > 0) & (d.e_ds > 0) & (d.dp >= 5 * d.e_dp) &
            (d.ds >= 5 * d.e_ds) &
            (np.maximum(d.hp_h, d.hs_h) < 0.12 * d.P * 24))
    return d[good].copy()


VALID = load_valid()


def ephemeris(tic):
    g = VALID[VALID.tic == tic].sort_values("mean_time")
    P = float(g.P.iloc[0])
    d = dict(P=P, t0p=float(g.Tp.min()), Dmed=float(np.median(g.sep_min) / 1440.0),
             dp=float(np.median(g.dp)), ds=float(np.median(g.ds)),
             hp=float(np.median(g.hp_h)), hs=float(np.median(g.hs_h)),
             nsec=len(g), span=float(g.mean_time.max()-g.mean_time.min()))
    return d


def prof(x_hours, h):
    z = np.abs(x_hours) / h
    return np.exp(-LN2 * np.minimum(z ** 4, 700.0))


def block_fit(t, y, sig, band, eph, nband=None, grid=241, min_in=8, min_pts=35):
    """Fit one delay dm (days) for a block.

    y = c0_b + c1_b*u + c2_b*u^2 + Ap_b*dip_primary(t-dm) + As_b*dip_secondary(t-dm)
    with band-specific linear nuisance and primary/secondary amplitudes.
    Returns dict(dm_s, err_s, n, chi2red, nin, ok, ...).
    """
    t = np.asarray(t, float); y = np.asarray(y, float); sig = np.asarray(sig, float)
    band = np.asarray(band)
    P = eph["P"]; t0p = eph["t0p"]; D = eph["Dmed"]
    if len(t) < min_pts:
        return dict(ok=False, reason=f"only {len(t)} points", n=len(t))
    if nband is None:
        nband = len(np.unique(band))
    u = (t - np.median(t)) / (np.ptp(t) if np.ptp(t) > 0 else 1.0)

    def design(dm, bandval):
        dt = t - dm - t0p
        p1 = ((dt + 0.5 * P) % P) - 0.5 * P
        p2 = ((dt - D + 0.5 * P) % P) - 0.5 * P
        dip1 = prof(p1 * 24.0, eph["hp"]) * eph["dp"]
        dip2 = prof(p2 * 24.0, eph["hs"]) * eph["ds"]
        cols = [np.ones(len(t)), u, u * u, dip1, dip2]
        X = np.column_stack(cols)
        w = 1.0 / sig
        m = band == bandval
        Xw = X[m] * w[m, None]; yw = y[m] * w[m]
        beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
        r = yw - Xw @ beta
        return float(r @ r), beta

    bands = np.unique(band)
    # count in-eclipse points using a zero shift as a guide
    def nin_at(dm):
        dt = t - dm - t0p
        p1 = ((dt + 0.5 * P) % P) - 0.5 * P
        p2 = ((dt - D + 0.5 * P) % P) - 0.5 * P
        return int(np.count_nonzero((np.abs(p1 * 24) < 1.5 * eph["hp"]) |
                                    (np.abs(p2 * 24) < 1.5 * eph["hs"])))

    # coarse grid on [-P/2, P/2]
    grid_dm = np.linspace(-0.5 * P, 0.5 * P, grid, endpoint=False)
    chis = np.array([sum(design(z, b)[0] for b in bands) for z in grid_dm])
    j = int(np.argmin(chis))
    step = grid_dm[1] - grid_dm[0]
    lo, hi = grid_dm[j] - step, grid_dm[j] + step
    try:
        r = minimize_scalar(lambda z: sum(design(z, b)[0] for b in bands),
                            bounds=(lo, hi), method="bounded",
                            options=dict(xatol=1e-6))
        dm = float(r.x); chi = float(r.fun)
    except Exception:
        dm = float(grid_dm[j]); chi = float(chis[j])
    n = len(t); dof = n - 5 * len(bands) - 1
    chi2red = chi / max(dof, 1)
    nin = nin_at(dm)
    # local curvature -> formal error (scaled by chi2red)
    h = max(1e-5, 0.002 * P)
    c0 = sum(design(dm, b)[0] for b in bands)
    cplus = sum(design(dm + h, b)[0] for b in bands)
    cminus = sum(design(dm - h, b)[0] for b in bands)
    curv = (cplus + cminus - 2 * c0) / (h * h)
    if curv > 0 and np.isfinite(curv):
        err_d = np.sqrt(2.0 / curv) * np.sqrt(max(1.0, chi2red))
    else:
        err_d = np.inf
    ok = (n >= min_pts and nin >= min_in and np.isfinite(err_d) and err_d < 0.25 * P)
    return dict(ok=bool(ok), dm_d=dm, dm_s=dm * 86400.0,
                err_d=float(err_d), err_s=float(err_d * 86400.0),
                chi2=chi, chi2red=float(chi2red), n=n, nin=nin, dof=dof)


def read_asassn(tic):
    p = ROOT / "asassn" / str(tic) / "lc.csv"
    lines = p.read_text(encoding="utf-8").splitlines()
    hi = next(i for i, l in enumerate(lines) if not l.startswith("#"))
    d = pd.read_csv(p, skiprows=hi, comment="#")
    d = d[(d.quality == 0) & (d.detected == True) &
          np.isfinite(d.bjd) & np.isfinite(d.mag) & np.isfinite(d.mag_err) &
          (d.mag_err > 0)].copy()
    d["t"] = d.bjd.astype(float) - 2457000.0
    d["band"] = d.band.astype(str)
    for b, g in d.groupby("band"):
        med = np.median(g.mag)
        fac = 10.0 ** (-0.4 * (g.mag - med))
        d.loc[g.index, "y"] = fac.values - 1.0
        d.loc[g.index, "sig"] = (0.921034 * g.mag_err * fac).values
    return d[np.isfinite(d.y) & (d.sig > 0)].copy()


def read_asas3(tic):
    p = ROOT / "asas3" / str(tic) / "good.csv"
    if not p.exists():
        return None
    d = pd.read_csv(p)
    if not len(d):
        return None
    d = d[np.isfinite(d.MAG_0) & np.isfinite(d.MER_0) & (d.MER_0 > 0)].copy()
    d["t"] = d.btjd.astype(float)
    med = np.median(d.MAG_0)
    fac = 10.0 ** (-0.4 * (d.MAG_0 - med))
    d["y"] = fac - 1.0
    d["sig"] = 0.921034 * d.MER_0 * fac
    d["band"] = "V"
    for ds in d["dataset"].unique():
        m = d.dataset == ds
        # ASAS-3 datasets are independent comparison fields: recentre each one
        d.loc[m, "y"] = d.loc[m, "y"] - np.median(d.loc[m, "y"])
    return d[["t", "y", "sig", "band", "dataset"]].copy()


def read_gaia(tic):
    p = ROOT / "gaia_phot" / f"{tic}_PHOTOMETRY.csv"
    if not p.exists():
        return None
    d = pd.read_csv(p)
    d = d[np.isfinite(d.g_obs_time) & np.isfinite(d.g_flux) &
          np.isfinite(d.g_flux_error) & (d.g_flux > 0) &
          (d.g_flux_error > 0)].copy()
    if not len(d):
        return None
    med = np.median(d.g_flux)
    # Gaia epoch-photometry g_obs_time is BJD(TDB) - 2455197.5; convert to BTJD.
    d["t"] = d.g_obs_time.astype(float) - 1802.5
    d["y"] = d.g_flux / med - 1.0
    d["sig"] = d.g_flux_error / med
    d = d[(d.sig > 0) & np.isfinite(d.y) & np.isfinite(d.sig)].copy()
    d["band"] = "G"
    return d[["t", "y", "sig", "band"]].copy()


def asassn_blocks(d, block_days=180.0, minpts=40):
    t0 = d.t.min()
    d = d.copy()
    d["block"] = np.floor((d.t - t0) / block_days).astype(int)
    out = []
    for b, g in d.groupby("block"):
        if len(g) < minpts:
            continue
        # keep bands with >= 20 points
        bc = g.band.value_counts()
        g = g[g.band.isin(bc[bc >= 20].index)]
        if len(g) < minpts:
            continue
        out.append(g)
    return out


def asas3_blocks(d, block_days=365.0, minpts=40):
    if d is None:
        return []
    t0 = d.t.min(); d = d.copy()
    d["block"] = np.floor((d.t - t0) / block_days).astype(int)
    return [g for _, g in d.groupby("block") if len(g) >= minpts]


def gaia_blocks(d, block_days=365.0, minpts=50):
    if d is None:
        return []
    t0 = d.t.min(); d = d.copy()
    d["block"] = np.floor((d.t - t0) / block_days).astype(int)
    return [g for _, g in d.groupby("block") if len(g) >= minpts]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tic", type=int)
    args = ap.parse_args()
    eph = ephemeris(args.tic)
    print(eph)
    for name, reader, blockf in (("asassn", read_asassn, asassn_blocks),
                                 ("asas3", read_asas3, asas3_blocks),
                                 ("gaia", read_gaia, gaia_blocks)):
        d = reader(args.tic)
        if d is None:
            print(name, "no data"); continue
        blocks = blockf(d)
        print(name, "points", len(d), "blocks", len(blocks))
        for g in blocks[:30]:
            r = block_fit(g.t.values, g.y.values, g.sig.values,
                          g.band.values, eph)
            print(" ", round(float(g.t.mean()), 1), "n", r.get("n"),
                  "nin", r.get("nin"), "ok", r.get("ok"),
                  "dm_s", round(r.get("dm_s", np.nan), 1),
                  "err_s", round(r.get("err_s", np.nan), 1),
                  "chi2red", round(r.get("chi2red", np.nan), 2))
