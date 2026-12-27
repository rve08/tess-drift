"""Own exact-geometry turning of the ten other Thornton candidates.

For each gap phase f = (secondary phase - primary phase) mod 1 and a stretch
magnitude s = |e sin omega|, find ALL eccentric-orbit roots of gap_phase(e,w)=f
and use the smallest-e (physical, continuous with the paper's small-e) branch.
The prior planet_turning.solve_c picked the first root and can land on the
high-e branch when f > 0.5; here both signs of s are scanned.

Stretches tried: our template width ratio at 5% depth (and 2/10/20% for a
range), our own Gaia DR4 per-visit RV Keplerian fits (planet_rvfit-style), and
Gaia DR4 nss_two_body_orbit e sin(omega) / e,omega for comparison.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import brentq

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "other_planets"

TICS = [274182408, 396170777, 56023695, 61656788, 252497283,
        196989952, 343127696, 64366964, 286310830, 399127035]


def gap_phase(e, w):
    out = []
    for th in (np.pi / 2 - w, -np.pi / 2 - w):
        E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(th / 2),
                           np.sqrt(1 + e) * np.cos(th / 2))
        out.append(E - e * np.sin(E))
    return ((out[1] - out[0]) / (2 * np.pi)) % 1.0


def dfdw(e, w, h=1e-5):
    return (gap_phase(e, w + h) - gap_phase(e, w - h)) / (2 * h)


def all_roots(f, smag):
    """All roots (c=e cosw, e, w, sign of e sinw) for |e sinw| = smag."""
    roots = []
    for sgn in (1, -1):
        es = sgn * abs(smag)
        arr = np.linspace(-0.94, 0.94, 4001)
        v = (np.array([gap_phase(np.hypot(c, es), np.arctan2(es, c)) for c in arr])
             - f + 0.5) % 1.0 - 0.5
        for k in np.where(v[1:] * v[:-1] <= 0)[0]:
            lo, hi = arr[k], arr[k + 1]

            def fun(c):
                return ((gap_phase(np.hypot(c, es), np.arctan2(es, c)) - f + 0.5) % 1.0) - 0.5
            try:
                c = brentq(fun, lo, hi)
            except Exception:
                continue
            e = float(np.hypot(c, es)); w = float(np.arctan2(es, c))
            roots.append(dict(ecosw=float(c), e=e, w=w, sgn=sgn, es=float(es)))
    roots.sort(key=lambda z: z["e"])
    return roots


def main():
    gaps = pd.read_csv(OUT / "planet_gaps.csv")
    summ = pd.read_csv(OUT / "planet_gap_summary.csv")
    widths = pd.read_csv(OUT / "planet_template_widths.csv")
    rv = pd.read_csv(OUT / "planet_rvfit.csv")
    nss = pd.read_csv(OUT / "gaia" / "nss_two_body_orbit.csv")
    best = pd.read_csv(OUT / "gaia" / "best_source.csv")
    mp = dict(zip(best.source_id.astype(int), best.tic.astype(int)))
    nss["tic"] = nss.source_id.map(mp)

    w5 = widths[(widths.kind == "clean") & (widths.frac == 0.05)]
    piv = w5.pivot_table(index="tic", columns="type", values="width_days")
    sw = ((piv["p"] - piv["s"]) / (piv["p"] + piv["s"])).abs().to_dict()
    # width stretch range over fracs 0.2 .. 0.01
    wrange = {}
    for tic in TICS:
        vals = []
        for fr in (0.2, 0.1, 0.05, 0.02, 0.01):
            q = widths[(widths.tic == tic) & (widths.kind == "clean") & (widths.frac == fr)]
            if len(q) == 2:
                pp = q[q.type == "p"].width_days.iloc[0]; ss = q[q.type == "s"].width_days.iloc[0]
                vals.append(abs((pp - ss) / (pp + ss)))
        wrange[tic] = (min(vals), max(vals)) if vals else (np.nan, np.nan)

    rows = []
    for tic in TICS:
        g = gaps[(gaps.tic == tic) & (gaps.kind == "clean")]
        f = float(np.mod(g.dg.mean(), 1.0))
        for kind in ("clean", "qlp_rep"):
            s = summ[(summ.tic == tic) & (summ.kind == kind)]
            if not len(s):
                continue
            G = float(s.slope_s_per_yr.iloc[0])
            Ge = float(s.slope_err_scaled_s_per_yr.iloc[0])
            if not np.isfinite(Ge):
                Ge = float(s.slope_err_formal_s_per_yr.iloc[0])
            # stretch candidates
            cand = [("width05", sw[tic], "template width ratio 5%")]
            cand.append(("width_lo", wrange[tic][0], "width ratio min over depth"))
            cand.append(("width_hi", wrange[tic][1], "width ratio max over depth"))
            r = rv[rv.tic == tic]
            if len(r):
                rr = r.iloc[0]
                es = abs(float(rr.esinw))
                # usable if valid RV flags majority and fit chi2/dof not terrible
                good = (float(rr.n_valid_flag) / max(1.0, float(rr.n)) > 0.8
                        and rr.chi2 / max(1, rr.dof) < 3.0 and es > 0.02)
                cand.append(("rv", es, f"own RVS Kepler (good={good})"))
            q = nss[(nss.tic == tic) & nss.solution_type.isin(
                ["EclipsingBinary", "EclipsingSpectroSB1", "SB1", "SB2"])]
            best_nss = None
            for _, row in q.iterrows():
                if not np.isfinite(row.eccentricity) or not np.isfinite(row.arg_periastron):
                    continue
                es = abs(row.eccentricity * np.sin(np.radians(row.arg_periastron)))
                if es == 0:
                    continue
                # only take solutions whose period is close to the measured gap period
                # (all eclipse/SB rows are at the inner period; skip the 1602 d outer)
                if row.period > 100:
                    continue
                if best_nss is None or es > 0:
                    best_nss = es
                    cand.append((f"nss_{row.solution_type}", es,
                                 f"NSS {row.subtype} P={row.period:.4f}"))
            for label, sm, note in cand:
                if not np.isfinite(sm) or sm <= 0:
                    continue
                roots = all_roots(f, sm)
                if not roots:
                    continue
                z = roots[0]  # smallest e
                d = dfdw(z["e"], z["w"])
                turning = G * 180e3 / (np.pi * d * 365.25 * 86400)
                terr = abs(Ge * 180e3 / (np.pi * d * 365.25 * 86400))
                rows.append(dict(tic=tic, kind=kind, stretch=label, note=note,
                                 es=sm, f=f, ecosw=z["ecosw"], e=z["e"],
                                 w_deg=np.degrees(z["w"]), dfdw=d,
                                 G_s_per_yr=G, G_err_s_per_yr=Ge,
                                 turning_1e3=turning, turning_err_1e3=terr,
                                 n_roots=len(roots)))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "other_turning_own.csv", index=False)
    pd.set_option("display.width", 300)
    print(out[["tic", "kind", "stretch", "es", "f", "ecosw", "e", "w_deg",
               "turning_1e3", "turning_err_1e3"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
