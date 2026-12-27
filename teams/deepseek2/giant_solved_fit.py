"""Fit Gaia DR4 single RVS speeds of the giant C with a Keplerian orbit.

Writes giant_solved_fit.json and giant_solved_boot.npz.
"""
import json, pathlib, sys
import numpy as np
import pandas as pd
from scipy.optimize import least_squares, minimize_scalar, brentq

TEAM = pathlib.Path(__file__).resolve().parent
DATA = TEAM / "cache" / "giant_solved" / "5593826360487373696_RVS_SINGLE.csv"
OUT = TEAM / "giant_solved_fit.json"
BOOT = TEAM / "giant_solved_boot.npz"

T_REF = 1066.931585
T_DIP = 1066.931585
W_DIP = 0.0594
P_GAIA = 299.109647
E_GAIA = 0.304230
I_GAIA = np.deg2rad(88.7302)
OMEGA_GAIA = np.deg2rad(35.7554)
A_PHOT_MAS = 0.349226
A_PHOT_ERR = 0.009178
R1_GSP = 53.15
R1_PAR = 66.0
D_GSP = 4263.0
D_PAR = 5731.0
AU_KM = 1.495978707e8
G_SI = 6.67430e-11
MSUN = 1.98847e30
DAY = 86400.0

def kepler_E(M, e):
    M = np.asarray(M, float)
    E = M + e * np.sin(M) + 0.5 * e * e * np.sin(2 * M)
    for _ in range(60):
        f = E - e * np.sin(E) - M
        fp = 1 - e * np.cos(E)
        dE = -f / fp
        E = E + dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    return E

def rv_model(t, th):
    P, e, om, K, gam, M0 = th
    n = 2 * np.pi / P
    M = M0 + n * (t - T_REF)
    E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return gam + K * (np.cos(nu + om) + e * np.cos(om))

def chi2_of(t, v, err, th):
    return np.sum(((v - rv_model(t, th)) / err) ** 2)

def fit_ls(t, v, err, starts, bounds=None):
    if bounds is None:
        bounds = ([250, 0, -20, 0, -1000, -50], [350, 0.95, 20, 300, 1000, 50])
    best = None
    for x0 in starts:
        x0 = np.clip(x0, np.array(bounds[0]) + 1e-6, np.array(bounds[1]) - 1e-6)
        try:
            r = least_squares(lambda th: (v - rv_model(t, th)) / err, x0,
                              bounds=bounds, max_nfev=4000, xtol=1e-13, ftol=1e-13,
                              gtol=1e-13)
        except Exception:
            continue
        if best is None or r.cost < best.cost:
            best = r
    return best

def fit_with_jitter(t, v, err, th0):
    th = th0.copy()
    s = 0.0
    for _ in range(12):
        se = np.sqrt(err ** 2 + s ** 2)
        r = least_squares(lambda x: (v - rv_model(t, x)) / se, th, bounds=(
            [250, 0, -20, 0, -1000, -50], [350, 0.95, 20, 300, 1000, 50]),
            max_nfev=5000, xtol=1e-13, ftol=1e-13, gtol=1e-13)
        th = r.x
        res = v - rv_model(t, th)

        def nll(logs):
            ss = np.exp(logs[0]) ** 2
            return 0.5 * np.sum(res ** 2 / (err ** 2 + ss) + np.log(err ** 2 + ss))
        ms = minimize_scalar(lambda x: nll([x]), bounds=(-8, 4), method="bounded")
        s_new = float(np.exp(ms.x))
        if abs(s_new - s) < 1e-8:
            s = s_new
            break
        s = s_new
    se = np.sqrt(err ** 2 + s ** 2)
    chi2 = np.sum((res / se) ** 2)
    return th, s, chi2

def mass_function(P_d, K_kms, e):
    P = P_d * DAY
    K = K_kms * 1000.0
    return P * K ** 3 * (1 - e * e) ** 1.5 / (2 * np.pi * G_SI) / MSUN

def solve_m2(fm, m1, sini):
    f = fm * sini ** 3
    fn = lambda m2: m2 ** 3 / (m1 + m2) ** 2 - f
    lo, hi = 1e-5, 200.0
    if fn(lo) > 0:
        return 0.0
    for _ in range(200):
        if fn(hi) > 0:
            break
        hi *= 2
    return brentq(fn, lo, hi)

def conj_times(th, n=40):
    P, e, om, K, gam, M0 = th
    out = {}
    for name, target in (("front", np.pi / 2), ("back", 3 * np.pi / 2)):
        nu = target - om
        E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
        M = E - e * np.sin(E)
        ts = []
        for k in range(-n, n + 1):
            t = T_REF + (M - M0 + 2 * np.pi * k) / (2 * np.pi / P)
            ts.append(t)
        ts = np.array(ts)
        tc = ts[np.argmin(np.abs(ts - T_DIP))]
        out[name] = float(tc)
    return out

def a1_au(th, sini):
    P, e, om, K, gam, M0 = th
    return K * 1000.0 * P * DAY * np.sqrt(1 - e * e) / (2 * np.pi * sini) / (AU_KM * 1000.0)

def main():
    d = pd.read_csv(DATA)
    ok = np.isfinite(d["radial_velocity"]) & np.isfinite(d["radial_velocity_error"]) & d["rv_validity_flag"]
    d = d[ok].reset_index(drop=True)
    # obs_time_rv is the BTJD-like visit time (1765..3566); obs_time_bary_corr
    # is in TCB seconds/nanoseconds (huge values) and is NOT BTJD.
    # Gaia epoch times (g_obs_time / obs_time_rv) are days since J2010.0;
    # BTJD = JD - 2457000, so subtract the same 1802.5 d as the old sweep.
    t = d["obs_time_rv"].to_numpy(float) - 1802.5
    v = d["radial_velocity"].to_numpy(float)
    err = d["radial_velocity_error"].to_numpy(float)
    print("N", len(t), "t range", t.min(), t.max(), "v range", v.min(), v.max())
    rng = np.random.default_rng(20261226)
    starts = []
    for _ in range(300):
        starts.append([rng.uniform(270, 330), rng.uniform(0.02, 0.75),
                       rng.uniform(-np.pi, np.pi), rng.uniform(10, 120),
                       rng.uniform(0, 100), rng.uniform(-np.pi, np.pi)])
    # include the Gaia NSS elements as a start; M0 from Tp guess
    M0_guess = 2 * np.pi * (T_REF - (-94.4310)) / P_GAIA
    starts.append([P_GAIA, E_GAIA, OMEGA_GAIA, 50.0, 50.0, M0_guess])
    starts.append([P_GAIA, E_GAIA, np.pi - OMEGA_GAIA, 50.0, 50.0, M0_guess])

    best = fit_ls(t, v, err, starts)
    print("global LS:", best.x, "chi2", 2 * best.cost)
    th_all, s_all, chi2_all = fit_with_jitter(t, v, err, best.x)
    print("all w/jitter th", th_all, "s", s_all, "chi2", chi2_all)
    res_all = v - rv_model(t, th_all)

    phase_dip = ((t - T_DIP) / P_GAIA + 0.5) % 1 - 0.5
    infade = np.abs(phase_dip) <= W_DIP
    print("in-fade visits:", np.where(infade)[0].tolist(), t[infade].tolist(),
          v[infade].tolist(), "phases", phase_dip[infade].tolist())
    # out fit
    starts2 = [th_all] + [s for s in starts[:80]]
    best_out = fit_ls(t[~infade], v[~infade], err[~infade], starts2)
    th_out, s_out, chi2_out = fit_with_jitter(t[~infade], v[~infade], err[~infade], best_out.x)
    print("out w/jitter th", th_out, "s", s_out, "chi2", chi2_out)

    # bootstrap all: resample residuals
    nb = 1000
    boot_all = []
    n = len(t)
    best_th = th_all
    s = s_all
    se = np.sqrt(err ** 2 + s ** 2)
    for b in range(nb):
        idx = rng.integers(0, n, n)
        vb = rv_model(t, best_th) + res_all[idx]
        try:
            r = least_squares(lambda x: (vb - rv_model(t, x)) / se, best_th,
                              bounds=([250, 0, -20, 0, -1000, -50], [350, 0.95, 20, 300, 1000, 50]),
                              max_nfev=2000, xtol=1e-11, ftol=1e-11, gtol=1e-11)
            boot_all.append(r.x)
        except Exception:
            pass
        if (b + 1) % 100 == 0:
            print("boot all", b + 1, flush=True)
    boot_all = np.array(boot_all)

    # bootstrap out: residual resample among out-of-fade points
    to, vo, ero = t[~infade], v[~infade], err[~infade]
    res_out = vo - rv_model(to, th_out)
    seo = np.sqrt(ero ** 2 + s_out ** 2)
    boot_out = []
    no = len(to)
    for b in range(nb):
        idx = rng.integers(0, no, no)
        vb = rv_model(to, th_out) + res_out[idx]
        try:
            r = least_squares(lambda x: (vb - rv_model(to, x)) / seo, th_out,
                              bounds=([250, 0, -20, 0, -1000, -50], [350, 0.95, 20, 300, 1000, 50]),
                              max_nfev=2000, xtol=1e-11, ftol=1e-11, gtol=1e-11)
            boot_out.append(r.x)
        except Exception:
            pass
        if (b + 1) % 100 == 0:
            print("boot out", b + 1, flush=True)
    boot_out = np.array(boot_out)

    # leave one out (all)
    loo = []
    for i in range(n):
        m = np.ones(n, bool); m[i] = False
        r = least_squares(lambda x: (v[m] - rv_model(t[m], x)) / np.sqrt(err[m] ** 2 + s_all ** 2),
                          th_all, bounds=([250, 0, -20, 0, -1000, -50], [350, 0.95, 20, 300, 1000, 50]),
                          max_nfev=2000, xtol=1e-11, ftol=1e-11, gtol=1e-11)
        loo.append(r.x)
    loo = np.array(loo)

    def summary(th, boot, s, chi2, nptr, label):
        P, e, om, K, gam, M0 = th
        fm = mass_function(P, K, e)
        ct = conj_times(th)
        a1_i = a1_au(th, np.sin(I_GAIA)); a1_1 = a1_au(th, 1.0)
        out = dict(label=label, n=nptr, P=P, e=e, omega_deg=np.rad2deg(om) % 360,
                   K=K, gamma=gam, M0=M0, jitter=s, chi2=chi2,
                   rms=float(np.sqrt(np.mean((rv_model(t if label == "all" else to, th) -
                                               (v if label == "all" else vo)) ** 2))),
                   mass_function=fm, a1_au_sini=a1_i, a1_au_sin1=a1_1,
                   t_front=ct["front"], t_back=ct["back"],
                   dT_front=ct["front"] - T_DIP, dT_back=ct["back"] - T_DIP,
                   v_at_T_minus_gamma=float(rv_model(T_DIP, th) - gam),
                   boot_P=[float(np.percentile(boot[:, 0], q)) for q in (2.5, 16, 50, 84, 97.5)],
                   boot_e=[float(np.percentile(boot[:, 1], q)) for q in (2.5, 16, 50, 84, 97.5)],
                   boot_omega_deg=[float(np.percentile(np.rad2deg(boot[:, 2]) % 360, q)) for q in (2.5, 16, 50, 84, 97.5)],
                   boot_K=[float(np.percentile(boot[:, 3], q)) for q in (2.5, 16, 50, 84, 97.5)],
                   boot_gamma=[float(np.percentile(boot[:, 4], q)) for q in (2.5, 16, 50, 84, 97.5)])
        fm_b = mass_function(boot[:, 0], boot[:, 3], boot[:, 1])
        out["fm_boot"] = [float(np.percentile(fm_b, q)) for q in (2.5, 16, 50, 84, 97.5)]
        out["m2"] = {}
        for m1 in (0.5, 1, 3, 7, 9):
            m2s = np.array([solve_m2(f, m1, np.sin(I_GAIA)) for f in
                            np.r_[fm, fm_b[::5]]])
            mm = np.array([solve_m2(f, m1, np.sin(I_GAIA)) for f in fm_b])
            out["m2"][str(m1)] = dict(m2=m2s[0], lo=float(np.percentile(mm, 16)),
                                      med=float(np.percentile(mm, 50)),
                                      hi=float(np.percentile(mm, 84)),
                                      lo95=float(np.percentile(mm, 2.5)),
                                      hi95=float(np.percentile(mm, 97.5)),
                                      m2_sin1=solve_m2(fm, m1, 1.0),
                                      mtot=m1 + m2s[0])
        tf = np.array([conj_times(x)["front"] for x in boot])
        tb = np.array([conj_times(x)["back"] for x in boot])
        out["boot_t_front"] = float(np.std(tf))
        out["boot_t_back"] = float(np.std(tb))
        out["boot_t_front_pct"] = [float(np.percentile(tf - T_DIP, q)) for q in (2.5, 16, 50, 84, 97.5)]
        out["boot_t_back_pct"] = [float(np.percentile(tb - T_DIP, q)) for q in (2.5, 16, 50, 84, 97.5)]
        vt = np.array([rv_model(T_DIP, x) - x[4] for x in boot])
        out["boot_v_at_T_minus_gamma"] = [float(np.percentile(vt, q)) for q in (2.5, 16, 50, 84, 97.5)]
        out["boot_omega_center_deg"] = out["omega_deg"]
        # omega values may wrap around 0; check spread circular
        return out

    sum_all = summary(th_all, boot_all, s_all, chi2_all, n, "all")
    sum_out = summary(th_out, boot_out, s_out, chi2_out, no, "out")
    # direct in-fade rv stats
    infade_stats = dict(t=t[infade].tolist(), v=v[infade].tolist(), err=err[infade].tolist(),
                        phase=phase_dip[infade].tolist(),
                        mean_resid=float(np.mean(res_all[infade])) if infade.any() else None,
                        mean_resid_over_err=float(np.mean(res_all[infade] / err[infade])) if infade.any() else None)
    result = dict(N=n, tmin=float(t.min()), tmax=float(t.max()), vmin=float(v.min()), vmax=float(v.max()),
                  all=sum_all, out=sum_out, infade=infade_stats,
                  loo_K=[float(np.percentile(loo[:, 3], q)) for q in (2.5, 16, 50, 84, 97.5)],
                  loo_P=[float(np.percentile(loo[:, 0], 1)) , float(np.percentile(loo[:, 0], 99))],
                  loo_omega=[float(np.percentile(np.rad2deg(loo[:, 2]) % 360, q)) for q in (2.5, 50, 97.5)],
                  threads=dict(rule_sha=pathlib.Path(TEAM / "RULE_giant_solved.sha256").read_text().strip(),
                               addendum_sha=pathlib.Path(TEAM / "RULE_giant_solved_addendum.sha256").read_text().strip()))
    OUT.write_text(json.dumps(result, indent=2))
    np.savez(BOOT, boot_all=boot_all, boot_out=boot_out, loo=loo)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
