"""64-ds2-a helpers: Gaia epoch-photometry single faint visits (rule: RULE_single_faint_visits.md)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses_gaia"
CSVD = OUT / "epoch_csv"
NHARM = 4
CLIP = 3.0
NDRAW = 600

CONTROLS = [322159738, 353151196, 270848701, 396654438, 421256472, 170740143,
            265274458, 66893949, 298714297, 276162169, 178010808, 185615681,
            358795247, 14839347, 42565581, 321978218]
NEW6 = [322159738, 353151196, 270848701, 396654438, 421256472, 170740143]
GAIA = {322159738: 270031882460719360, 353151196: 4515264384911734016,
        270848701: 5329503318496519680, 396654438: 5786621090154074240,
        421256472: 5772491919057111424, 170740143: 2073575717651114752,
        265274458: 2228101077501418240, 66893949: 1870771652581668352,
        298714297: 1849392443551822848, 276162169: 2054971259344550528,
        178010808: 3057233935495286528, 185615681: 5639580479597482112,
        358795247: 4538147214732828032, 14839347: 2058085351143518464,
        42565581: 3116700197246549632, 321978218: 4973506334166805376}


def parse_ints(s):
    """parse a Gaia tuple/int string e.g. '(0, 0, 128)' into an int array."""
    if isinstance(s, (int, np.integer)):
        return np.array([int(s)])
    if isinstance(s, float):
        return np.array([int(s)]) if np.isfinite(s) else np.array([], int)
    try:
        txt = str(s).strip()
        if txt.startswith("("):
            txt = txt.strip("()")
        vals = [int(float(v)) for v in txt.split(",") if v.strip() not in ("", "nan", "NaN")]
        return np.array(vals, int)
    except Exception:  # noqa: BLE001
        return np.array([], int)


def load_epoch(sid):
    """load epoch CSV; returns dict of arrays for visits with finite g_mag and g time."""
    x = pd.read_csv(CSVD / f"{sid}.csv", low_memory=False)
    t = x.g_obs_time.values.astype(float) - 1802.5
    g = x.g_mag.values.astype(float)
    gerr = x.g_flux_error.values.astype(float) / x.g_flux.values.astype(float) * 1.0857
    ok = np.isfinite(t) & np.isfinite(g) & np.isfinite(gerr) & (gerr > 0)
    t, g, gerr = t[ok], g[ok], gerr[ok]
    x = x.loc[ok].reset_index(drop=True)
    n = len(t)
    # warning flags: any of first 10 CCD processing flags, or any xp_ccd_info_flags
    warn = np.zeros(n, bool)
    if "phot_ccd_proc_flags" in x.columns:
        for i, s in enumerate(x.phot_ccd_proc_flags.values):
            a = parse_ints(s)
            if a.size:
                k = 10 if a.size >= 10 else a.size
                if a[:k].max() > 0:
                    warn[i] = True
    if "xp_ccd_info_flags" in x.columns:
        for i, s in enumerate(x.xp_ccd_info_flags.values):
            a = parse_ints(s)
            if a.size and a.max() > 0:
                warn[i] = True
    d = dict(t=t, g=g, gerr=gerr, warn=warn)
    for band in ("bp", "rp"):
        m = x[band + "_mag"].values.astype(float) if band + "_mag" in x.columns else np.full(n, np.nan)
        fe = x[band + "_flux_error"].values.astype(float) if band + "_flux_error" in x.columns else np.full(n, np.nan)
        fx = x[band + "_flux"].values.astype(float) if band + "_flux" in x.columns else np.full(n, np.nan)
        d[band] = m
        d[band + "_ok"] = np.isfinite(m) & np.isfinite(fe) & (fe > 0) & np.isfinite(fx) & (fx > 0)
    # raw flags for reporting
    for c in ("transit_acq_flags", "transit_proc_flags"):
        d[c] = x[c].values if c in x.columns else np.full(n, np.nan)
    return d


def _design(t, phi):
    tt = (t - t.mean()) / 1000.0
    cols = [np.ones(len(t)), tt]
    for k in range(1, NHARM + 1):
        cols += [np.cos(2 * np.pi * k * phi), np.sin(2 * np.pi * k * phi)]
    return np.vstack(cols).T


def fit_resid(t, m, phi, w=None):
    """robust Fourier + linear fit; returns residual for every visit, robust scatter.
    w: inverse-variance weights or None.  Clipping is used for the fit only."""
    X = _design(t, phi)
    keep = np.ones(len(t), bool)
    sw = None if w is None else np.sqrt(w)
    for _ in range(2):
        if sw is None:
            coef, *_ = np.linalg.lstsq(X[keep], m[keep], rcond=None)
        else:
            coef, *_ = np.linalg.lstsq(X[keep] * sw[keep, None], m[keep] * sw[keep], rcond=None)
        res = m - X @ coef
        mad = 1.4826 * np.median(np.abs(res[keep] - np.median(res[keep])))
        keep = np.abs(res) < CLIP * max(mad, 0.002)
    s = 1.4826 * np.median(np.abs(res - np.median(res)))
    s = max(s, 0.001)
    return res, s, int(keep.sum())


def faint_visits(st, pair_p, tp_out, min_visits=12):
    """Return (all-visit diagnostics DataFrame, faint DataFrame or None)."""
    t = st["t"]
    n = len(t)
    if n < min_visits:
        return None, None
    phi = ((t - tp_out) / pair_p) % 1.0
    res = {}
    s = {}
    for band in ("g", "bp", "rp"):
        m = st["g"] if band == "g" else st[band]
        if band == "g":
            w = 1.0 / np.maximum(st["gerr"], 0.002) ** 2
            r, sb, nk = fit_resid(t, m, phi, w)
            res[band] = r; s[band] = sb
        else:
            okb = st[band + "_ok"]
            if okb.sum() < min_visits:
                return None, None
            rb, sb, nk = fit_resid(t[okb], m[okb], phi[okb], None)
            rr = np.full(n, np.nan)
            rr[okb] = rb
            res[band] = rr; s[band] = sb
    df = pd.DataFrame({"t_btjd": t, "g_mag": st["g"], "bp_mag": st["bp"], "rp_mag": st["rp"],
                       "res_g": res["g"], "res_bp": res["bp"], "res_rp": res["rp"],
                       "s_g": s["g"], "s_bp": s["bp"], "s_rp": s["rp"],
                       "warning": st["warn"]})
    df["g_ok"] = np.isfinite(df.res_g)
    df["faint"] = ((df.res_g >= np.maximum(0.04, 5 * df.s_g)) &
                   (df.res_bp >= 5 * df.s_bp) & (df.res_rp >= 5 * df.s_rp))
    f = df[df.faint].copy()
    return df, f


# ------------------------------------------------------------------ orbits
def tp_btjd(row):
    return float(row.t_periastron) + 936.875


def sample_params(row, rng, ndraw=NDRAW):
    """nominal P,e,omega(rad),Tp and MC draws.

    Addendum 1 (see RULE_single_faint_visits_addendum.md): the covariance index order is
    claude2's dates.py order: [w, e, P, T] = indices [6, 9, 10, 11] of the 12-parameter
    covariance, NOT [5, 6, 7, 9] as in the old tdates.py.  Also uses the no-table w-T
    correlation trick of claude2's dates.draws().
    """
    P = float(row.period)
    Tp = tp_btjd(row)
    e = float(row.eccentricity) if pd.notna(row.eccentricity) else 0.0
    om = float(row.arg_periastron) if pd.notna(row.arg_periastron) else 0.0
    om = np.radians(om)
    Pe = float(row.period_error) if pd.notna(row.period_error) else 0.0
    Tpe = float(row.t_periastron_error) if pd.notna(row.t_periastron_error) else 0.0
    ee = float(row.eccentricity_error) if pd.notna(row.eccentricity_error) else 0.0
    ome = float(row.arg_periastron_error) if pd.notna(row.arg_periastron_error) else 0.0
    sig = np.array([np.radians(ome), ee, Pe, Tpe])
    C = np.eye(4)
    co = row.correlations
    src = "no table"
    if (isinstance(co, str) and co.strip() not in ("nan", "") and
            len(co.strip("()").split(",")) == 66 and
            row.solution_type in ("Orbital", "OrbitalAlternative")):
        v = np.array([float(x) for x in co.strip("()").split(",")])
        M = np.eye(12)
        k = 0
        for j in range(1, 12):
            for i in range(j):
                M[i, j] = M[j, i] = v[k]
                k += 1
        ix = [6, 9, 10, 11]
        C = np.nan_to_num(M[np.ix_(ix, ix)])
        np.fill_diagonal(C, 1.0)
        src = "table"
    S = C * np.outer(sig, sig)
    v, U = np.linalg.eigh(S)
    z = rng.standard_normal((ndraw, 4)) * np.sqrt(np.maximum(v, 0)) @ U.T
    if src == "no table" and sig[0] > 0 and sig[3] > 0:
        z[:, 0] = z[:, 3] / sig[3] * sig[0]
    Pd = P + z[:, 2]
    ed = np.clip(e + z[:, 1], 0.0, 0.98)
    omd = om + z[:, 0]
    Tpd = Tp + z[:, 3]
    return P, e, om, Tp, Pd, ed, omd, Tpd


def nu_of(t, P, e, Tp):
    M = 2 * np.pi * (t - Tp) / P
    E = np.asarray(M, float).copy()
    for _ in range(40):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))


def conj_time(u_rad, P, e, om, Tp):
    """time (BTJD) of outer phase u for one orbit; scalar or arrays."""
    nu = u_rad - om
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    M = E - e * np.sin(E)
    return Tp + P * M / (2 * np.pi)


def phase_geometry(t_vis, P, e, om, Tp, Pd, ed, omd, Tpd):
    """u(t), nearest conjunction time tc, its MC sigma, du to 90/270 for visits."""
    nu = nu_of(t_vis, P, e, Tp)
    u = np.degrees((nu + om) % (2 * np.pi))
    du90 = (u - 90 + 180) % 360 - 180
    du270 = (u - 270 + 180) % 360 - 180
    use270 = np.abs(du270) < np.abs(du90)
    t0_90 = conj_time(np.pi / 2, P, e, om, Tp)
    t0_270 = conj_time(3 * np.pi / 2, P, e, om, Tp)
    tc = np.where(use270, t0_270 + np.round((t_vis - t0_270) / P) * P,
                  t0_90 + np.round((t_vis - t0_90) / P) * P)
    # MC sigma of the nearest conjunction: compute for unique rounded tc
    sig = np.empty(len(t_vis))
    uniq = np.unique(np.round(tc, 3))
    for uc in uniq:
        k270 = abs(((uc - t0_270) / P + 0.5) % 1 - 0.5) < abs(((uc - t0_90) / P + 0.5) % 1 - 0.5)
        u_target = 3 * np.pi / 2 if k270 else np.pi / 2
        td = conj_time(u_target, Pd, ed, omd, Tpd)
        tt = td + np.round((uc - td) / Pd) * Pd
        s = max(float(np.std(tt)), 0.005)
        sig[np.round(tc, 3) == uc] = s
    return u, tc, sig, du90, du270, use270
