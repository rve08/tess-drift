"""Joint clock+speed consistency fit (common P, e and periastron date).

Also reports chi2 after renormalising each data set to its own best reduced
chi2, so the 3 extra common constraints can be judged (~chi2_3 if consistent).
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
import clock_nine_lib as L
import clock_nine_orbit as O

TICS = [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]
TREF = 2000.0
oc = pd.read_csv(L.TEAM / "clock_nine_oc.csv")
md = pd.read_csv(L.TEAM / "clock_nine_models.csv").set_index("tic")
spd = pd.read_csv(L.TEAM.parent / "deepseek2" / "speeds_nine.csv").set_index("tic")


def speed_data(tic):
    d = pd.read_csv(f"teams/deepseek2/cache/speeds9/{tic}_RVS_SINGLE.csv")
    valid = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
    rv = pd.to_numeric(d["radial_velocity"], errors="coerce")
    er = pd.to_numeric(d["radial_velocity_error"], errors="coerce")
    m = valid & np.isfinite(rv) & np.isfinite(er) & (er > 0)
    t = d.loc[m, "obs_time_rv"].astype(float).values - 1802.5
    v = rv[m].values.astype(float)
    s = np.maximum(er[m].values.astype(float), 0.1)
    return t, v, s


def basis_clock(t, P, e, phi, ist):
    M = 2 * np.pi * (t - TREF) / P + phi
    E = O.kepler_E(M, e)
    b1 = np.cos(E) - e
    b2 = np.sqrt(1 - e * e) * np.sin(E)
    x = (t - t.mean()) / 1000.0
    return np.column_stack([np.ones(len(t)), x, ist, b1, b2])


def basis_speed(t, P, e, phi):
    M = 2 * np.pi * (t - TREF) / P + phi
    E = O.kepler_E(M, e)
    den = 1 - e * np.cos(E)
    return np.column_stack([np.ones(len(t)), np.cos(E) / den, np.sin(E) / den])


def fit_joint(tc, yc, sc, ist, ts, vs, ss, P, e, phi, bounded=True):
    """Least-squares joint fit; linear coefficients included in the parameter vector."""
    Ac = basis_clock(tc, P, e, phi, ist)
    As = basis_speed(ts, P, e, phi)
    wc = 1 / sc; ws = 1 / ss
    coc, *_ = np.linalg.lstsq(Ac * wc[:, None], yc * wc, rcond=None)
    cos, *_ = np.linalg.lstsq(As * ws[:, None], vs * ws, rcond=None)
    p0 = np.r_[P, e, phi, coc, cos]

    def resid(p):
        P, ee, ph = p[:3]
        Ac = basis_clock(tc, P, ee, ph, ist)
        As = basis_speed(ts, P, ee, ph)
        rc = (yc - Ac @ p[3:8]) / sc
        rs = (vs - As @ p[8:]) / ss
        return np.r_[rc, rs]

    lo = np.r_[300.0, 0.0, phi - 4 * np.pi, -np.inf * np.ones(8)]
    hi = np.r_[6000.0, 0.85, phi + 4 * np.pi, np.inf * np.ones(8)]
    if not bounded:
        lo = np.r_[1.0, 0.0, -np.inf, -np.inf * np.ones(8)]
        hi = np.r_[1e7, 0.99, np.inf, np.inf * np.ones(8)]
    sol = least_squares(resid, p0, bounds=(lo, hi), max_nfev=1000, xtol=1e-11, ftol=1e-11)
    return sol.cost * 2, sol.x


def main():
    rows = []
    for tic in TICS:
        g = oc[oc.tic == tic].sort_values("t_centre").reset_index(drop=True)
        tc = g.t_centre.values.astype(float); yc = g.delay_s.values.astype(float)
        sc = g.delay_err_s.values.astype(float); ist = (g.instrument.values == "TESS").astype(float)
        ts, vs, ss = speed_data(tic)
        c = md.loc[tic]; s = spd.loc[tic]
        nclk = len(tc); nspd = len(ts)
        dof_clk = max(1, nclk - 8); dof_spd = max(1, nspd - 6)
        chi2_clk = float(c.chi2_orb); chi2_spd = float(s.chi2_orbit)
        # starts: clock best and speed best
        starts = []
        for P0, e0, T0 in [(float(c.P_out), float(c.e), float(c.t_peri_near)),
                           (float(s.P), float(s.e), float(s.date_peri_btjd))]:
            phi0 = (-2 * np.pi * (T0 - TREF) / P0) % (2 * np.pi)
            starts.append((P0, e0, phi0))
        # raw errors
        best = None
        for P0, e0, phi0 in starts:
            try:
                ch, x = fit_joint(tc, yc, sc, ist, ts, vs, ss, P0, e0, phi0)
                if best is None or ch < best[0]:
                    best = (ch, x)
            except Exception:
                pass
        # scaled errors: each data set's best reduced chi2
        scale_c = np.sqrt(max(1.0, chi2_clk / dof_clk))
        scale_s = np.sqrt(max(1.0, chi2_spd / dof_spd))
        best_sc = None
        for P0, e0, phi0 in starts:
            try:
                ch, x = fit_joint(tc, yc, sc * scale_c, ist, ts, vs, ss * scale_s, P0, e0, phi0)
                if best_sc is None or ch < best_sc[0]:
                    best_sc = (ch, x)
            except Exception:
                pass
        ch, x = best
        chs, xs = best_sc
        rows.append(dict(
            tic=int(tic), n_clock=nclk, n_speed=nspd,
            chi2_clock_sep=chi2_clk, chi2_speed_sep=chi2_spd,
            chi2_joint=float(ch), dchi2_joint_vs_sep=float(ch - chi2_clk - chi2_spd),
            P_joint=float(x[0]), e_joint=float(x[1]),
            Tperi_joint=float(TREF - x[2] * x[0] / (2 * np.pi)),
            scale_clock=float(scale_c), scale_speed=float(scale_s),
            chi2_joint_scaled=float(chs), dof_scaled=int(dof_clk + dof_spd),
            dchi2_joint_scaled=float(chs - dof_clk - dof_spd),
            P_joint_scaled=float(xs[0]), e_joint_scaled=float(xs[1]),
            Tperi_joint_scaled=float(TREF - xs[2] * xs[0] / (2 * np.pi)),
            lock=bool(x[0] < 300.02 or x[0] > 5999.98),
        ))
        print(tic, "joint raw", round(ch, 1), "sep", round(chi2_clk + chi2_spd, 1),
              "dchi2", round(ch - chi2_clk - chi2_spd, 1),
              " | scaled dchi2", round(chs - dof_clk - dof_spd, 1),
              "P", round(x[0], 1), "e", round(x[1], 3), flush=True)
    pd.DataFrame(rows).to_csv(L.TEAM / "clock_nine_joint_fit.csv", index=False)


if __name__ == "__main__":
    main()
