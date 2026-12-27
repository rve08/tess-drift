"""TIC 170740143: inner-pair eclipse-clock swing on the 675.7-day Gaia orbit.

Template-shift O-C for each TESS sector (two own apertures + QLP SAP check),
then a fixed-period sinusoid fit against a straight line, with shuffled-time
fakes.  Also converts the Gaia astrometric orbit and the dip depth to a third
star mass and radius estimate.
"""
from __future__ import annotations
import json, pathlib
import numpy as np, pandas as pd
from scipy.optimize import minimize_scalar
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
LC = TEAM / "cache" / "kill_two_more" / "lc" / "aperture_lc_multiradius.csv"
QLP = TEAM / "cache" / "kill_two_more" / "qlp_probe"
TIC = 170740143
P_IN = 2.1513777
P_OUT = 675.6726973103142


def shift_series(t, y, tmpl, nb, lo=-0.03, hi=0.03):
    """fit y = a + b*T(phase-delta); return delta, err."""
    ph = (t / P_IN) % 1.0
    n = len(y)

    def chi(delta):
        x = (ph - delta) % 1.0 * nb
        i0 = np.floor(x).astype(int) % nb
        f = x - np.floor(x)
        T = tmpl[i0] * (1 - f) + tmpl[(i0 + 1) % nb] * f
        X = np.c_[np.ones(n), T]
        co, *_ = np.linalg.lstsq(X, y, rcond=None)
        r = y - X @ co
        return float(r @ r)

    ds = np.linspace(lo, hi, 61)
    vals = np.array([chi(d) for d in ds]); j = int(vals.argmin())
    res = minimize_scalar(chi, bounds=(ds[max(j - 2, 0)], ds[min(j + 2, len(ds) - 1)]),
                          method="bounded", options={"xatol": 1e-12})
    d0 = float(res.x); c0 = float(res.fun)
    h = 1e-4
    d2 = (chi(d0 + h) + chi(d0 - h) - 2 * c0) / h ** 2
    s2 = c0 / max(n - 3, 1)
    err = float(np.sqrt(2 * s2 / d2)) if d2 > 0 else np.nan
    return d0, err, c0


def build_template(t, y, nb=400):
    ph = (t / P_IN) % 1.0
    bi = np.clip((ph * nb).astype(int), 0, nb - 1)
    out = np.full(nb, np.nan)
    for b in range(nb):
        m = bi == b
        if m.any():
            out[b] = np.median(y[m])
    ok = np.isfinite(out)
    out = np.interp(np.arange(nb), np.where(ok)[0], out[ok], period=nb)
    return out


def main():
    d = pd.read_csv(LC)
    z = d[(d.tic == TIC) & d.good].copy()
    results = {}
    oc_rows = []
    for col in ["f08", "f15"]:
        z["n"] = z[col] / z.groupby("sector")[col].transform("median")
        tmpl = build_template(z.t.values, z.n.values)
        rows = []
        for s, g in z.groupby("sector"):
            delta, err, chi = shift_series(g.t.values, g.n.values, tmpl, 400)
            oc = delta * P_IN * 86400.0
            oc_rows.append(dict(source="aperture_" + col, sector=int(s),
                                t=float(g.t.mean()), oc_s=float(oc),
                                err_s=float(err * P_IN * 86400), chi2=float(chi),
                                n=len(g)))
            rows.append((s, g.t.mean(), oc, err * P_IN * 86400))
        results[col] = rows
        print(col, "O-C:", [(int(r[0]), round(r[2], 1), round(r[3], 1)) for r in rows])

    # QLP SAP cross-check (all 8 sectors available in qlp_probe)
    qrows = []
    for p in sorted(QLP.glob("hlsp_qlp_tess_ffi_s*-0000000170740143_tess_*_llc.fits")):
        sec = int(p.name.split("_s")[1].split("-")[0])
        with fits.open(p) as h:
            dd = h[1].data
            t = np.array(dd["TIME"], float); q = np.array(dd["QUALITY"], int)
            f = np.array(dd["SAP_FLUX"], float)
        g = (q == 0) & np.isfinite(f) & (f > 0)
        if g.sum() < 50: continue
        qrows.append(pd.DataFrame(dict(sector=sec, t=t[g], f=f[g])))
    if qrows:
        q = pd.concat(qrows, ignore_index=True)
        q["n"] = q.f / q.groupby("sector").f.transform("median")
        tmpl = build_template(q.t.values, q.n.values)
        qres = []
        for s, g in q.groupby("sector"):
            delta, err, chi = shift_series(g.t.values, g.n.values, tmpl, 400)
            oc_rows.append(dict(source="QLP_SAP", sector=int(s), t=float(g.t.mean()),
                                oc_s=float(delta * P_IN * 86400),
                                err_s=float(err * P_IN * 86400), chi2=float(chi), n=len(g)))
            qres.append((s, g.t.mean(), delta * P_IN * 86400, err * P_IN * 86400))
        print("QLP SAP O-C:", [(int(r[0]), round(r[2], 1), round(r[3], 1)) for r in qres])

    oc = pd.DataFrame(oc_rows)
    oc.to_csv(TEAM / "kill_two_more_oc.csv", index=False)

    # fits to the two own apertures (and QLP)
    fit_results = {}
    for src in sorted(oc.source.unique()):
        q = oc[oc.source == src].sort_values("t")
        t = q.t.values.astype(float); y = q.oc_s.values; e = q.err_s.values
        tm = t.mean()
        def wls(X):
            w = 1 / e ** 2
            C = np.linalg.inv((X * w[:, None]).T @ X)
            b = C @ (X.T @ (w * y))
            r = y - X @ b
            chi = float(np.sum((r / e) ** 2))
            return b, chi, C
        Xlin = np.c_[np.ones(len(t)), t - tm]
        Xsin = np.c_[Xlin, np.cos(2 * np.pi * t / P_OUT), np.sin(2 * np.pi * t / P_OUT)]
        b0, c0, _ = wls(Xlin); b1, c1, C1 = wls(Xsin)
        amp = float(np.hypot(b1[2], b1[3]))
        # covariance-based amplitude error (errors already the curvature errors)
        cov = C1 * max(1.0, c1 / max(len(t) - 4, 1))
        samp = np.random.default_rng(11).multivariate_normal(b1, cov, 20000)
        amperr = float(np.std(np.hypot(samp[:, 2], samp[:, 3])))
        # shuffled-time fakes: shuffle O-C values among epochs, keep errors
        rng = np.random.default_rng(12)
        ns = 10000; cnt = 0
        for _ in range(ns):
            yp = rng.permutation(y)
            w = 1 / e ** 2
            def chi_of(X):
                Cx = np.linalg.inv((X * w[:, None]).T @ X); bb = Cx @ (X.T @ (w * yp))
                rr = yp - X @ bb; return float(np.sum((rr / e) ** 2))
            if chi_of(Xlin) - chi_of(Xsin) >= c0 - c1:
                cnt += 1
        fit_results[src] = dict(n=len(t), P_out=P_OUT, amp_s=amp, amp_err=amperr,
                         chi2_lin=float(c0), chi2_sin=float(c1),
                         delta_chi2=float(c0 - c1), p_shuffle=float((1 + cnt) / (1 + ns)))
        print(src, fit_results[src])

    # Third-star mass from the Gaia outer orbit (photocentre a = 0.7539 mas,
    # parallax 1.7354 mas; innermost pair mass from Gaia SB1 mass function).
    a_ang_mas = 0.7538811845285721; plx_mas = 1.735430192100386
    a_au = (a_ang_mas / plx_mas)  # both mas -> AU ratio not direct! see below
    # 1 mas at 1 mas parallax = 1 AU / 1000?  distance pc = 1000/plx_mas;
    # angular a in mas -> physical AU = (a_mas/1000) * 1000/plx_mas
    a_au = (a_ang_mas / 1000.0) * (1000.0 / plx_mas)
    P_yr = P_OUT / 365.25
    fm = a_au ** 3 / P_yr ** 2   # M3^3/(M12+M3)^2 for a = pair barycentre orbit
    # light-time amplitude for this a
    K_expected = a_au * 149597870700.0 / 299792458.0
    mass_solutions = {}
    for m12 in (1.6, 2.0, 2.2):
        # solve m3^3 = fm*(m12+m3)^2
        from scipy.optimize import brentq
        f = lambda m3: m3 ** 3 - fm * (m12 + m3) ** 2
        try:
            m3 = brentq(f, 1e-4, 20.0)
        except Exception:
            m3 = np.nan
        mass_solutions[m12] = float(m3)
    summary = dict(oc_rows=len(oc), fits=fit_results, a_au=float(a_au), f_mass_au=float(fm),
                   K_expected_s=float(K_expected), m3_from_astrometry=mass_solutions)
    (TEAM / "kill_two_more_oc_summary.json").write_text(
        json.dumps(summary, indent=2, default=str), encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
