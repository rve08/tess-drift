"""Joint clock + Gaia speed + Gaia position fit for four hidden third stars.

Rule: teams/deepseek/rule_four_hidden.md
"""
from __future__ import annotations
import csv
import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
DS2 = TEAM.parent / "deepseek2"
CACHE = DS2 / "cache" / "speeds9"
AU_LIGHT_S = 499.004783836
C_KMS = 299792.458
TREF = 2500.0
TICS = [63562828, 241124870, 28006159, 354158980]
GAIA = {
    63562828: "300608235676352512",
    241124870: "360074463074725120",
    28006159: "1894125215132974080",
    354158980: "406816763954160768",
}


def kepler_E(M, e, niter=30):
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M) / (1.0 - e * np.cos(M) + 1e-300)
    for _ in range(niter):
        f = E - e * np.sin(E) - M
        fp = 1.0 - e * np.cos(E)
        dE = f / fp
        E = E - dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    return E


def arr(s):
    return [x.strip() for x in s.strip().strip("()[]{}").split(",")]


def load_g_phot(tic):
    """transit_id -> (g_mag, bp_mag-rp_mag) from GPT's cached Gaia epoch photometry."""
    p = TEAM.parent / "gpt" / "cache" / "slide" / f"{GAIA[tic]}_EPOCH_PHOTOMETRY.csv"
    out = {}
    if p.exists():
        with open(p, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                try:
                    g = float(r["g_mag"])
                except Exception:
                    continue
                out[r["transit_id"]] = g
    return out


def load_astro(tic):
    """Transit-level along-scan centroid, same construction as speeds9_positions,
    plus transit g magnitude."""
    path = CACHE / f"{tic}_ASTROMETRY.csv"
    gphot = load_g_phot(tic)
    V = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            try:
                pf = float(r["parallax_factor_al"])
                bary = float(r["obs_time_bary_corr"])
            except Exception:
                continue
            if not (np.isfinite(pf) and np.isfinite(bary)):
                continue
            t = arr(r["obs_time_tcb"])
            try:
                psi = arr(r["scan_pos_angle"])
                w = arr(r["centroid_pos_al"])
                e = arr(r["centroid_pos_error_al"])
                u = arr(r["used_by_agis_al"])
            except Exception:
                continue
            if not t:
                continue
            k = []
            for i in range(len(t)):
                if i == 0:
                    continue
                ui = u[i].lower() in ("true", "1", "t")
                if not ui:
                    continue
                if w[i].lower() in ("nan", "null", "", "none") or e[i].lower() in ("nan", "null", "", "none"):
                    continue
                k.append(i)
            if len(k) < 1:
                continue
            try:
                ww = np.array([float(w[i]) for i in k])
                ps = np.radians(float(psi[k[0]]))
                tmid = np.mean([int(t[i]) for i in k]) / 86400e9 - 1802.5 + bary / 86400e9
                gm = gphot.get(r.get("transit_id", ""), float("nan"))
            except Exception:
                continue
            if not np.isfinite(tmid) or not np.all(np.isfinite(ww)):
                continue
            med = np.median(ww)
            mad = 1.48 * np.median(np.abs(ww - med))
            g = np.abs(ww - med) < 5 * max(0.05, mad)
            if g.sum() < 1:
                g = np.ones(len(ww), bool)
            wval = ww[g].mean()
            eval_ = max(0.05, ww[g].std() / np.sqrt(g.sum()))
            V.append(dict(t=tmid, psi=ps, pf=pf, w=wval, e=eval_, nccd=int(g.sum()),
                          g=gm, multipeak=("t" in r["multipeak"].lower())))
    V.sort(key=lambda z: z["t"])
    t = np.array([v["t"] for v in V], float)
    w = np.array([v["w"] for v in V], float)
    e = np.array([v["e"] for v in V], float)
    psi = np.array([v["psi"] for v in V], float)
    pf = np.array([v["pf"] for v in V], float)
    g = np.array([v["g"] for v in V], float)
    # standardise g (some rows may be nan): use median where missing
    if not np.all(np.isfinite(g)):
        g[~np.isfinite(g)] = np.nanmedian(g)
    dn = 10 ** (0.4 * (g - np.percentile(g, 10))) - 1.0
    return dict(t=t, w=w, e=e, psi=psi, pf=pf, g=g, dn=dn, tref=t.min(), span=t.max() - t.min(),
                multipeak=np.array([v["multipeak"] for v in V], bool))


def load_rv(tic):
    d = pd.read_csv(CACHE / f"{tic}_RVS_SINGLE.csv")
    valid = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
    rv = pd.to_numeric(d["radial_velocity"], errors="coerce")
    er = pd.to_numeric(d["radial_velocity_error"], errors="coerce")
    m = valid & np.isfinite(rv) & np.isfinite(er) & (er > 0)
    t = d.loc[m, "obs_time_rv"].astype(float).to_numpy() - 1802.5
    v = rv[m].to_numpy(float)
    s = np.maximum(er[m].to_numpy(float), 0.1)
    o = np.argsort(t)
    return dict(t=t[o], v=v[o], s=s[o])


def load_clock(tic):
    d = pd.read_csv(TEAM / "clock_nine_oc.csv")
    g = d[d.tic == tic].sort_values("t_centre").reset_index(drop=True)
    t = g.t_centre.to_numpy(float)
    y = g.delay_s.to_numpy(float)
    s = g.delay_err_s.to_numpy(float)
    band = g.band.astype(str).to_numpy()
    instr = g.instrument.astype(str).to_numpy()
    return dict(t=t, y=y, s=s, ist=(instr == "TESS").astype(float),
                iv=(band == "V").astype(float), ig=(band == "g").astype(float))


def load_star(tic):
    oc = load_clock(tic)
    rv = load_rv(tic)
    ast = load_astro(tic)
    return dict(tic=tic, oc=oc, rv=rv, ast=ast)


# ----------------------------------------------------------------------------
# orbit pieces
# ----------------------------------------------------------------------------

def orbit_shape(t, P, e, T_peri):
    M = 2 * np.pi * (t - T_peri) / P
    E = kepler_E(M, e)
    X = np.cos(E) - e
    Y = np.sqrt(1 - e * e) * np.sin(E)
    den = 1.0 - e * np.cos(E)
    return E, X, Y, den


def delay_shape(t, P, e, T_peri, omega):
    E, X, Y, den = orbit_shape(t, P, e, T_peri)
    return np.sin(omega) * X + np.cos(omega) * Y


def velocity_shape(t, P, e, T_peri, omega):
    """d(delay_shape)/dt in 1/s (to be multiplied by K_delay in s and c in km/s)."""
    E, X, Y, den = orbit_shape(t, P, e, T_peri)
    n_sec = 2 * np.pi / (P * 86400.0)
    return n_sec * (-np.sin(omega) * np.sin(E) + np.cos(omega) * np.sqrt(1 - e * e) * np.cos(E)) / den


def sky_unit(t, P, e, T_peri, omega, inc, node, psi):
    """Along-scan projection of a unit-semimajor-axis Kepler orbit (returns (n,))."""
    E, X, Y, den = orbit_shape(t, P, e, T_peri)
    ci = np.cos(inc)
    so, co = np.sin(node), np.cos(node)
    sw, cw = np.sin(omega), np.cos(omega)
    A = co * cw - so * sw * ci
    B = so * cw + co * sw * ci
    F = -co * sw - so * cw * ci
    G = -so * sw + co * cw * ci
    de = A * X + F * Y
    dnorth = B * X + G * Y
    return np.sin(psi) * de + np.cos(psi) * dnorth


# linear design matrices -----------------------------------------------------

def design_clock(t, ist, iv):
    dt = (t - TREF) / 1000.0
    return np.column_stack([np.ones(len(t)), dt, iv, ist])


def design_rv(t, p_in):
    ph = 2 * np.pi * (t - TREF) / p_in
    return np.column_stack([np.ones(len(t)), np.sin(ph), np.cos(ph)])


def design_astro(t, psi):
    yr = (t - TREF) / 365.25
    return np.column_stack([np.sin(psi), np.cos(psi), yr * np.sin(psi), yr * np.cos(psi)])


# ----------------------------------------------------------------------------
# full model
# ----------------------------------------------------------------------------

class StarData:
    def __init__(self, tic, pin):
        s = load_star(tic)
        self.tic = tic
        self.pin = pin
        o, v, a = s["oc"], s["rv"], s["ast"]
        self.tc, self.yc, self.sc = o["t"], o["y"], o["s"]
        self.ist, self.iv = o["ist"], o["iv"]
        self.tv, self.yv, self.sv = v["t"], v["v"], v["s"]
        self.ta, self.ya, self.sa = a["t"], a["w"], a["e"]
        self.psi, self.pf, self.dn = a["psi"], a["pf"], a["dn"]
        self.Dc = design_clock(self.tc, self.ist, self.iv)
        self.Dv = design_rv(self.tv, pin)
        self.Da = design_astro(self.ta, self.psi)
        self.wc = 1.0 / self.sc
        self.wv = 1.0 / self.sv
        self.wa = 1.0 / self.sa
        # scales for the per-dataset error normalisation
        self.cscale = 1.0
        self.vscale = 1.0
        self.ascale = 1.0

    def weights(self):
        return (self.wc / self.cscale, self.wv / self.vscale, self.wa / self.ascale)


def chi2_theta(theta, D: StarData, want_parts=False):
    """theta = logP, e, T_peri, omega, inc, node, a12_AU, S, plx.

    Linear parameters are solved by weighted least squares inside.
    Returns chi2 (or residual vector, or dict)."""
    logP, e, Tp, omega, inc, node, a12, S, plx = theta
    P = np.exp(logP)
    if not (300 < P < 8000) or not (0 <= e < 0.95) or not (0 < inc < np.pi):
        return 1e20
    # clock orbit term: amplitude K_del * shape
    K_del = a12 * AU_LIGHT_S * np.sin(inc)
    dshape = delay_shape(D.tc, P, e, Tp, omega)
    # RV orbit term : d(delay)/dt with K_del seconds -> km/s
    vshape = velocity_shape(D.tv, P, e, Tp, omega)
    vorb = K_del * C_KMS * vshape  # km/s per unit coefficient
    # astro orbit term
    usky = sky_unit(D.ta, P, e, Tp, omega, inc, node, D.psi)
    aorb = plx * a12 * (1.0 - S - D.dn * S) * usky  # mas

    wc, wv, wa = D.weights()
    # clock
    yc = D.yc - K_del * dshape
    Xc = D.Dc
    coc, *_ = np.linalg.lstsq(Xc * wc[:, None], yc * wc, rcond=None)
    rc = (yc - Xc @ coc) * wc
    # rv: orbit column linear coefficient f_v
    yv = D.yv
    Xv = np.column_stack([D.Dv, vorb])
    cov, *_ = np.linalg.lstsq(Xv * wv[:, None], yv * wv, rcond=None)
    rv = (yv - Xv @ cov) * wv
    # astro: subtract parallax term (plx*pf), then 4 baseline columns
    ya = D.ya - plx * D.pf - aorb
    Xa = D.Da
    coa, *_ = np.linalg.lstsq(Xa * wa[:, None], ya * wa, rcond=None)
    ra = (ya - Xa @ coa) * wa
    if want_parts:
        return dict(chi2=float(rc @ rc + rv @ rv + ra @ ra), rc=rc, rv=rv, ra=ra,
                    coc=coc, cov=cov, coa=coa, f_v=float(cov[-1]), K_del=K_del)
    return np.concatenate([rc, rv, ra])


def fit_star(D: StarData, theta0, bounds=None, max_nfev=400):
    from scipy.optimize import least_squares
    def fun(x):
        r = chi2_theta(x, D)
        if np.isscalar(r):
            return np.full(len(D.tc) + len(D.tv) + len(D.ta), 1e6)
        return r
    lo, hi = bounds
    x0 = np.clip(theta0, np.array(lo) + 1e-9, np.array(hi) - 1e-9)
    sol = least_squares(fun, x0, bounds=(lo, hi), max_nfev=max_nfev,
                        xtol=1e-12, ftol=1e-12, gtol=1e-12, x_scale="jac")
    parts = chi2_theta(sol.x, D, want_parts=True)
    return sol, parts
