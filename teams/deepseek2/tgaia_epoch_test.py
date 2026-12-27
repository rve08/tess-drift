"""58-ds2-b: test Gaia epoch photometry for third-star line-up dips (top 400 stars).

For each star: outer phase u(t) and per-visit date error from the Gaia orbit; in-line-up =
|t - t_conj| < 2 sigma + 0.5 d; take out the pair's own curve with a 4-harmonic Fourier fit
in pair phase + linear time; T = (mean res_in - mean res_out)/(s sqrt(1/nin + 1/nout));
fakes = 200 random outer-phase shifts of the same windows.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

TEAM = __import__("pathlib").Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses_gaia"
CSVD = OUT / "epoch_csv"
NDRAW = 300


def get_orbit_row(sid, orb, orbit_type, P_list):
    g = orb[orb.source_id == sid]
    gg = g[g.solution_type == orbit_type]
    if len(gg) == 0:
        gg = g
    if len(gg) == 0:
        return None
    return gg.iloc[np.argmin(np.abs(gg.period.values - P_list))]


def draws(row, P, e, omega_deg, Tp, rng, n=NDRAW):
    Pe = float(row.period_error) if pd.notna(row.period_error) else 0.0
    Tpe = float(row.t_periastron_error) if pd.notna(row.t_periastron_error) else 0.0
    ee = float(row.eccentricity_error) if pd.notna(row.eccentricity_error) else 0.0
    ome = float(row.arg_periastron_error) if pd.notna(row.arg_periastron_error) else 0.0
    sig = np.array([Pe, Tpe, ee, ome])
    C = np.eye(4)
    co = row.correlations
    if (isinstance(co, str) and co.strip() not in ("nan", "") and
            len(co.strip("()").split(",")) == 66 and row.solution_type in ("Orbital", "OrbitalPoorlyConstrained")):
        v = np.array([float(x) for x in co.strip("()").split(",")])
        M = np.eye(12)
        k = 0
        for j in range(1, 12):
            for i in range(j):
                M[i, j] = M[j, i] = v[k]
                k += 1
        C = M[np.ix_([5, 6, 7, 9], [5, 6, 7, 9])]
    S = C * np.outer(sig, sig)
    L = np.linalg.cholesky(S + np.eye(4) * 1e-18)
    z = rng.standard_normal((n, 4)) @ L.T
    return P + z[:, 0], np.clip(e + z[:, 2], 0, 0.98), np.radians(omega_deg + z[:, 3]), Tp + z[:, 1]


def nu_of(t, P, e, Tp):
    M = 2 * np.pi * (t - Tp) / P
    E = M.copy()
    for _ in range(30):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))


def conj_nominal(t_visit, P, e, om, Tp, target_rad):
    """nominal conjunction time nearest to the visit for the target u (90 or 270 deg)."""
    nu = target_rad - om
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    M = E - e * np.sin(E)
    tb = Tp + P * M / (2 * np.pi)
    k = np.round((t_visit - tb) / P)
    return tb + k * P


def test_star(sid, drow, orb, rng):
    f = CSVD / f"{sid}.csv"
    if not f.exists():
        return None
    try:
        x = pd.read_csv(f, low_memory=False)
    except Exception:
        return None
    if len(x) == 0 or "g_obs_time" not in x.columns:
        return None
    t = x.g_obs_time.values.astype(float) - 1802.5
    g = x.g_mag.values.astype(float)
    gerr = x.g_flux_error.values.astype(float) / x.g_flux.values.astype(float) * 1.0857
    ok = np.isfinite(t) & np.isfinite(g) & np.isfinite(gerr) & (gerr > 0)
    # quality cut: first 10 CCD processing flags all zero (bad photometry has 64/72/128 there)
    if "phot_ccd_proc_flags" in x.columns:
        def _f(s):
            if isinstance(s, str):
                return np.array([int(v) for v in s.strip("()").split(",") if v.strip() != ""])
            try:
                return np.array([int(v) for v in s])
            except Exception:
                return np.zeros(12, int)
        fv = np.array([_f(s) for s in x.phot_ccd_proc_flags.values])
        if fv.ndim == 2 and fv.shape[1] >= 10:
            ok &= (fv[:, :10].max(axis=1) == 0)
    t, g, gerr = t[ok], g[ok], gerr[ok]
    if len(t) < 15:
        return None
    P, e, omdeg, Tp = drow.P, drow.e, drow.omega_deg, drow.Tp_btjd
    om = np.radians(omdeg)
    row = get_orbit_row(sid, orb, drow.orbit_type, P)
    if row is None:
        return None
    Pd, ed, omd, Tpd = draws(row, P, e, omdeg, Tp, rng)
    # outer phase u for each visit
    nu = nu_of(t, P, e, Tp)
    u = np.degrees((nu + om) % (2 * np.pi))
    du90 = (u - 90 + 180) % 360 - 180
    du270 = (u - 270 + 180) % 360 - 180
    use270 = np.abs(du270) < np.abs(du90)
    # per-visit date error: nearest conjunction for the closer of 90/270
    tc = np.where(use270,
                  conj_nominal(t, P, e, om, Tp, 3 * np.pi / 2),
                  conj_nominal(t, P, e, om, Tp, np.pi / 2))
    # MC sigma for each unique conjunction time
    uniq = np.unique(np.round(tc, 3))
    sig_map = {}
    for uc in uniq:
        target = 3 * np.pi / 2 if np.abs((uc - conj_nominal(uc, P, e, om, Tp, 3 * np.pi / 2))) < \
            np.abs((uc - conj_nominal(uc, P, e, om, Tp, np.pi / 2))) else np.pi / 2
        nu_d = target - omd
        E_d = 2 * np.arctan2(np.sqrt(1 - ed) * np.sin(nu_d / 2), np.sqrt(1 + ed) * np.cos(nu_d / 2))
        M_d = E_d - ed * np.sin(E_d)
        td = Tpd + Pd * M_d / (2 * np.pi)
        kk = np.round((uc - td) / Pd)
        tt = td + kk * Pd
        sig_map[uc] = max(float(np.std(tt)), 0.005)
    sig = np.array([sig_map[round(x, 3)] for x in tc])
    inw = np.abs(t - tc) < (2 * sig + 0.5)
    nin = int(inw.sum())
    nout = int((~inw).sum())
    if nin < 2 or nout < 5:
        return None
    # pair curve: Fourier in pair phase + linear time
    Pp = float(drow.pair_lap_d)
    phi = ((t - Tp) / Pp) % 1.0
    tt = (t - t.mean()) / 1000.0
    cols = [np.ones(len(t)), tt]
    for k in range(1, 5):
        cols += [np.cos(2 * np.pi * k * phi), np.sin(2 * np.pi * k * phi)]
    X = np.vstack(cols).T
    w = 1 / np.maximum(gerr, 0.002) ** 2
    keep = np.ones(len(t), bool)
    for _ in range(2):
        coef, *_ = np.linalg.lstsq(X[keep] * np.sqrt(w[keep])[:, None], g[keep] * np.sqrt(w[keep]), rcond=None)
        res = g - X @ coef
        mad = 1.4826 * np.median(np.abs(res[keep] - np.median(res[keep])))
        keep = np.abs(res) < 3 * max(mad, 0.002)
    s = 1.4826 * np.median(np.abs(res - np.median(res)))
    s = max(s, 0.001)
    Tstat = (res[inw].mean() - res[~inw].mean()) / (s * np.sqrt(1 / nin + 1 / nout))
    # simple raw-mag version
    Traw = (np.median(g[inw]) - np.median(g[~inw])) / (1.4826 * np.median(np.abs(g - np.median(g))) *
                                                        np.sqrt(1 / nin + 1 / nout))
    # fakes: random outer-phase shifts (same per-visit phase threshold)
    duthr = 360.0 * (2 * sig + 0.5) / P  # angle (deg) of the window around 90/270
    Tf = []
    for j in range(200):
        sh = rng.uniform(0, 360)
        us = (u + sh) % 360
        d90 = np.abs((us - 90 + 180) % 360 - 180)
        d270 = np.abs((us - 270 + 180) % 360 - 180)
        inw_f = (d90 < duthr) | (d270 < duthr)
        n1 = int(inw_f.sum()); n2 = len(t) - n1
        if n1 < 2 or n2 < 5:
            continue
        Tf.append((res[inw_f].mean() - res[~inw_f].mean()) / (s * np.sqrt(1 / n1 + 1 / n2)))
    Tf = np.array(Tf)
    pfake = float((Tf >= Tstat).mean()) if len(Tf) else np.nan
    # BP / RP
    out = dict(gaia_dr4=int(sid), tic=float(drow.tic), G=float(drow.G), P=P, e=float(e),
               tilt=float(drow.tilt), pair_lap_d=Pp, win_frac=float(drow.win_frac),
               E_visits=float(drow.E_visits), n_vis=int(len(t)), n_in=nin, n_out=nout,
               med_err_d=float(drow.med_err_d), T_G=float(Tstat), T_G_raw=float(Traw),
               p_fake=pfake, s_res=float(s), sig_Tf=float(Tf.std()) if len(Tf) else np.nan)
    xok = x.loc[ok].reset_index(drop=True)
    for band, col, ecol, fcol in [("bp", "bp_mag", "bp_flux_error", "bp_flux"),
                                  ("rp", "rp_mag", "rp_flux_error", "rp_flux")]:
        if col not in xok.columns:
            continue
        m = xok[col].values.astype(float)
        fe = xok[ecol].values.astype(float)
        fx = xok[fcol].values.astype(float)
        okb = np.isfinite(m) & (fe > 0) & (fx > 0)
        if okb.sum() < 20:
            continue
        phib = ((t[okb] - Tp) / Pp) % 1.0
        ttb = (t[okb] - t[okb].mean()) / 1000.0
        cols_b = [np.ones(int(okb.sum())), ttb]
        for k in range(1, 5):
            cols_b += [np.cos(2 * np.pi * k * phib), np.sin(2 * np.pi * k * phib)]
        Xb = np.vstack(cols_b).T
        coefb, *_ = np.linalg.lstsq(Xb, m[okb], rcond=None)
        resb = m[okb] - Xb @ coefb
        sb = max(1.4826 * np.median(np.abs(resb - np.median(resb))), 0.001)
        inb = inw[okb]
        if inb.sum() >= 2 and (~inb).sum() >= 5:
            Tb = (resb[inb].mean() - resb[~inb].mean()) / (sb * np.sqrt(1 / inb.sum() + 1 / (~inb).sum()))
            out[f"T_{band}"] = float(Tb)
            out[f"nin_{band}"] = int(inb.sum())
            out[f"s_{band}"] = float(sb)
    return out


def main():
    dates = pd.read_csv(OUT / "gaia_dates_1554.csv")
    top = pd.read_csv(OUT / "top400_usable.csv")
    orb = pd.read_csv(OUT / "nss_orbit_all.csv")
    d = top
    rows = []
    rng = np.random.default_rng(20261226)
    for i, r in d.iterrows():
        try:
            out = test_star(int(r.gaia_dr4), r, orb, rng)
        except Exception as exc:  # noqa: BLE001
            print("ERR", r.gaia_dr4, repr(exc)[:150], flush=True)
            out = None
        if out is not None:
            rows.append(out)
        if (i + 1) % 25 == 0:
            print(i + 1, len(rows), flush=True)
            pd.DataFrame(rows).to_csv(OUT / "gaia_epoch_test_partial.csv", index=False)
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "gaia_epoch_test.csv", index=False)
    print("done", res.shape)
    if len(res):
        print(res.T_G.describe().round(2).to_dict())
        print(res.sort_values("T_G", ascending=False).head(20).to_string())


if __name__ == "__main__":
    main()
