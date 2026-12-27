"""Compare/tie the eclipse clock and Gaia speed stretched orbits (job 29-ds-c).

Fits one common (P, e, phi) to the clock O-C and the Gaia single RVs,
with separate linear amplitudes/baselines for each data set, and reports
delta-chi2 both raw and after scaling each data set to its own scatter.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.stats import chi2 as chi2dist

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "new_hidden"
GAIA = CACHE / "gaia"
TARGETS = pd.read_csv(CACHE / "targets.csv", dtype={"ID": str, "gaia_id": str})
P_IN = dict(zip(TARGETS.ID, TARGETS.P_in.astype(float)))
TREF = 1800.0


def kepler_E(M, e):
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M) / (1.0 - e * np.cos(M) + 1e-300)
    for _ in range(20):
        dE = (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
        E = E - dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    return E


def load_clock(tic):
    d = pd.read_csv(TEAM / "new_hidden_clock_oc_unwrapped.csv", dtype={"tic": str})
    g = d[d.tic == tic].sort_values("t_centre").reset_index(drop=True)
    return (g.t_centre.to_numpy(float), g.delay_s.to_numpy(float),
            g.delay_err_s.to_numpy(float), (g.instrument.values == "TESS").astype(float))


def load_rv(tic):
    d = pd.read_csv(GAIA / f"{tic}_RVS_SINGLE.csv")
    valid = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
    rv = pd.to_numeric(d["radial_velocity"], errors="coerce")
    er = pd.to_numeric(d["radial_velocity_error"], errors="coerce")
    m = valid & np.isfinite(rv) & np.isfinite(er) & (er > 0)
    q = d[m]
    t = q["obs_time_rv"].to_numpy(float) - 1802.5
    v = rv[m].to_numpy(float)
    s = np.maximum(er[m].to_numpy(float), 0.1)
    o = np.argsort(t)
    return t[o], v[o], s[o]


def inner_cols(t, tic, K):
    P = P_IN[tic]
    cols = []
    for k in range(1, K + 1):
        a = 2 * np.pi * k * t / P
        cols += [np.cos(a), np.sin(a)]
    return cols


def clock_design(t, ist, P, e, phi):
    M = 2 * np.pi * (t - TREF) / P + phi
    E = kepler_E(M, e)
    b1 = np.cos(E) - e
    b2 = np.sqrt(1 - e * e) * np.sin(E)
    return np.column_stack([np.ones(len(t)), t, ist, b1, b2])


def speed_design(t, tic, K, P, e, phi):
    M = 2 * np.pi * (t - TREF) / P + phi
    E = kepler_E(M, e)
    den = 1 - e * np.cos(E)
    C = np.cos(E) / den
    S = np.sin(E) / den
    cols = [np.ones(len(t))] + inner_cols(t, tic, K) + [C, S]
    return np.column_stack(cols)


def wls(D, y, sig):
    w = 1.0 / sig
    co, *_ = np.linalg.lstsq(D * w[:, None], y * w, rcond=None)
    r = (y - D @ co) * w
    return float(r @ r), co, r


def fit_joint(tic, P0, e0, phi0, scale_c, scale_s, starts=None):
    tcl, ycl, scl, ist = load_clock(tic)
    tsv, vsv, ssv = load_rv(tic)
    K = int(pd.read_csv(TEAM / "new_hidden_speeds.csv", dtype={"tic": str})
            .set_index("tic").loc[tic, "K_inner"])

    def resid(x):
        P = np.exp(x[0]); e = x[1]; phi = x[2]
        Dc = clock_design(tcl, ist, P, e, phi)
        rc = wls(Dc, ycl, scl * scale_c)[2]
        Ds = speed_design(tsv, tic, K, P, e, phi)
        rs = wls(Ds, vsv, ssv * scale_s)[2]
        return np.concatenate([rc, rs])

    if starts is None:
        starts = [(P0, e0, phi0)]
    locs = []
    for (Pst, est, phist) in starts:
        x0 = np.array([np.log(Pst), min(max(est, 1e-4), 0.84), phist])
        try:
            sol = least_squares(resid, x0,
                                bounds=([np.log(300.0), 0.0, phist - 2 * np.pi],
                                        [np.log(6000.0), 0.85, phist + 2 * np.pi]),
                                max_nfev=400, xtol=1e-12, ftol=1e-12, gtol=1e-12)
            locs.append((float(sol.fun @ sol.fun), np.exp(sol.x[0]), float(sol.x[1]),
                         float(sol.x[2])))
        except Exception as ex:
            print("  joint start failed", repr(ex)[:100], flush=True)
    locs.sort()
    return locs[0], (tcl, ycl, scl, ist, tsv, vsv, ssv, K)


def main():
    cm = pd.read_csv(TEAM / "new_hidden_clock_models.csv", dtype={"tic": str}).set_index("tic")
    sm = pd.read_csv(TEAM / "new_hidden_speeds.csv", dtype={"tic": str}).set_index("tic")
    rows = []
    joint_models = []
    for tic in TARGETS.ID:
        if tic not in cm.index or tic not in sm.index:
            print(tic, "missing clock or speed fit")
            continue
        c = cm.loc[tic]
        sp = sm.loc[tic]
        tcl, ycl, scl, ist = load_clock(tic)
        tsv, vsv, ssv = load_rv(tic)
        tmean_c = float(np.mean(tcl))
        K = int(sp.K_inner)
        phi_c = float(c.phi0) + 2 * np.pi * (TREF - tmean_c) / c.P_out
        phi_s = float(sp.phi) + 2 * np.pi * TREF / sp.P
        # separate best-fit chi2 values
        Dc = clock_design(tcl, ist, c.P_out, c.e, phi_c)
        chi2c, coc, _ = wls(Dc, ycl, scl)
        Ds = speed_design(tsv, tic, K, sp.P, sp.e, phi_s)
        chi2s, cos, _ = wls(Ds, vsv, ssv)
        n_c, n_s = len(tcl), len(tsv)
        k_c, k_s = 8, 6 + 2 * K
        red_c = max(1.0, chi2c / max(1, n_c - k_c))
        red_s = max(1.0, chi2s / max(1, n_s - k_s))

        starts = [(c.P_out, c.e, phi_c), (sp.P, sp.e, phi_s)]
        if np.isfinite(c.alt_P) and c.alt_P != c.P_out:
            starts.append((c.alt_P, c.alt_e, phi_c))
        if np.isfinite(sp.alt_P):
            # convert speed alt phi not stored in CSV; use its phi as approximation
            starts.append((sp.alt_P, sp.alt_e, phi_s))
        best, _ = fit_joint(tic, c.P_out, c.e, phi_c, 1.0, 1.0, starts)
        best_sc, _ = fit_joint(tic, best[1], best[2], best[3], np.sqrt(red_c), np.sqrt(red_s),
                               [(best[1], best[2], best[3])])
        chi2_joint = best[0]
        chi2_sep = chi2c + chi2s
        d_raw = chi2_joint - chi2_sep
        p_raw = float(chi2dist.sf(max(d_raw, 0), 3))
        scaled_sep = chi2c / red_c + chi2s / red_s
        d_sc = best_sc[0] - scaled_sep
        p_sc = float(chi2dist.sf(max(d_sc, 0), 3))

        Pj, ej, phij = best[1], best[2], best[3]
        # joint periastron nearest the mean of both data sets
        tperi_j0 = TREF - phij * Pj / (2 * np.pi)
        tref_mean = float(np.mean(np.r_[tcl, tsv]))
        tperi_j = tperi_j0 + np.round((tref_mean - tperi_j0) / Pj) * Pj
        # also compute joint periastron for the scaled fit
        Pjs, ejs = best_sc[1], best_sc[2]
        # separate periastra comparison (wrapped)
        pc = c.t_peri_near
        ps = sp.t_peri
        Pc, Ps = c.P_out, sp.P
        dperi_days = ((ps - pc + 0.5 * Pc) % Pc) - 0.5 * Pc
        date_err = np.sqrt((Pc / (2 * np.pi) * c.phi0_err) ** 2 +
                           (Ps / (2 * np.pi) * sp.phi_err) ** 2)
        zP = (Ps - Pc) / np.sqrt(c.P_out_err ** 2 + sp.P_err ** 2) if np.isfinite(sp.P_err) else np.nan
        ze = (sp.e - c.e) / np.sqrt(c.e_err ** 2 + sp.e_err ** 2) if np.isfinite(sp.e_err) else np.nan
        zdate = dperi_days / date_err if date_err > 0 else np.nan
        # sign correlation: clock delay derivative vs RV orbit
        tt = np.linspace(min(tsv.min(), tcl.min()), max(tsv.max(), tcl.max()), 400)
        Mc = 2 * np.pi * (tt - TREF) / c.P_out + phi_c
        Ec = kepler_E(Mc, c.e)
        dEdt = (2 * np.pi / c.P_out) / (1 - c.e * np.cos(Ec))
        b1 = np.cos(Ec) - c.e
        b2 = np.sqrt(1 - c.e * c.e) * np.sin(Ec)
        Cc, Dc_ = float(coc[-2]), float(coc[-1])
        ddelay = Cc * (-np.sin(Ec) * dEdt) + Dc_ * (np.sqrt(1 - c.e * c.e) * np.cos(Ec) * dEdt)
        Ms = 2 * np.pi * (tt - TREF) / sp.P + phi_s
        Es = kepler_E(Ms, sp.e)
        dens = 1 - sp.e * np.cos(Es)
        Cv = np.cos(Es) / dens
        Sv = np.sin(Es) / dens
        rv_orb = float(cos[-2]) * Cv + float(cos[-1]) * Sv
        corr = float(np.corrcoef(ddelay, rv_orb)[0, 1]) if np.std(ddelay) > 0 and np.std(rv_orb) > 0 else np.nan

        row = dict(tic=tic, n_clock=n_c, n_tess=int(ist.sum()), n_asassn=int((ist == 0).sum()),
                   n_speed=n_s, K_inner=K,
                   clock_P=c.P_out, clock_P_err=c.P_out_err, clock_e=c.e, clock_e_err=c.e_err,
                   clock_t_peri=c.t_peri_near, clock_K_s=c.K_s,
                   speed_P=sp.P, speed_P_err=sp.P_err, speed_e=sp.e, speed_e_err=sp.e_err,
                   speed_t_peri=sp.t_peri, speed_K_kms=sp.K_kms,
                   zP=zP, ze=ze, dperi_days=dperi_days, date_err=date_err, zdate=zdate,
                   chi2_clock=chi2c, chi2_speed=chi2s, chi2_joint=chi2_joint,
                   dchi2_joint_raw=d_raw, p_joint_raw=p_raw, dof=3,
                   red_clock=red_c, red_speed=red_s,
                   dchi2_joint_scaled=d_sc, p_joint_scaled=p_sc,
                   joint_P=Pj, joint_e=ej, joint_phi=phij, joint_t_peri=tperi_j,
                   joint_P_scaled=Pjs, joint_e_scaled=ejs,
                   clock_alt_P=c.alt_P, clock_alt_e=c.alt_e, clock_alt_dchi2=c.alt_dchi2_vs_best,
                   speed_alt_P=sp.alt_P, speed_alt_e=sp.alt_e, speed_alt_dchi2=sp.alt_dchi2,
                   sign_corr=corr, chi2red_clock=c.chi2red_orb, chi2red_speed=chi2s / (n_s - k_s),
                   )
        rows.append(row)
        print(tic, "clock P %.1f e %.3f | speed P %.1f e %.3f | zP %.2f ze %.2f zdate %.2f | "
              "dchi2 raw %.1f p %.3g | scaled %.1f p %.3g | joint P %.1f e %.3f | r %.2f"
              % (c.P_out, c.e, sp.P, sp.e, zP, ze, zdate, d_raw, p_raw, d_sc, p_sc,
                 Pj, ej, corr), flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(TEAM / "new_hidden_joint.csv", index=False)
    print("WROTE new_hidden_joint.csv")


if __name__ == "__main__":
    main()
