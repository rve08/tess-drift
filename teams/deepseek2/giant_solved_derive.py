"""Derived numbers for 43-ds2-a: masses, size, light budget, dates."""
import json, pathlib
import numpy as np
from scipy.optimize import brentq
from astropy.time import Time

TEAM = pathlib.Path(__file__).resolve().parent
PJ = json.load(open(TEAM / "giant_solved_fit.json"))
BOOT = np.load(TEAM / "giant_solved_boot.npz")
DAY = 86400.0
G = 6.67430e-11
MSUN = 1.98847e30
AU = 1.495978707e11
RSUN = 6.957e8
A_PHOT = 0.349226
A_PHOT_ERR = 0.009178
SINI = np.sin(np.deg2rad(88.7302))

def massf(P_d, K, e):
    P = P_d * DAY; K = K * 1000.0
    return P * K ** 3 * (1 - e * e) ** 1.5 / (2 * np.pi * G) / MSUN

def m2solve(fm, m1):
    fn = lambda m2: m2 ** 3 / (m1 + m2) ** 2 - fm
    lo, hi = 1e-6, 500.0
    if fn(lo) > 0: return 0.0
    while fn(hi) < 0: hi *= 2
    return float(brentq(fn, lo, hi))

def derived(th):
    P, e, om, K, gam, M0 = th
    fm = massf(P, K, e)
    vals = {}
    for m1 in (0.5, 1, 3, 7.29, 8.94, 9):
        m2 = m2solve(fm, m1); mtot = m1 + m2
        a = (G * mtot * MSUN * (P * DAY) ** 2 / (4 * np.pi ** 2)) ** (1 / 3) / AU
        # conjunction in front: nu + omega = pi/2
        nu = np.pi / 2 - om
        rc = a * (1 - e * e) / (1 + e * np.cos(nu))
        vsky = (2 * np.pi * a * AU / (P * DAY)) * np.sqrt(1 - e * e) * (a / rc) / 1000.0
        R1s = [53.15, 66.0]
        out = {}
        for R1 in R1s:
            tcent = 2 * R1 * RSUN / (vsky * 1000.0) / DAY
            tmax = 2 * (2 * R1) * RSUN / (vsky * 1000.0) / DAY
            r2_256 = max(0.0, vsky * 1000 * 25.6 * DAY / 2 / RSUN - R1)
            r2_355 = max(0.0, vsky * 1000 * 35.5 * DAY / 2 / RSUN - R1)
            r2_35 = max(0.0, vsky * 1000 * 35.2 * DAY / 2 / RSUN - R1)
            out[str(R1)] = dict(t_cent=tcent, t_max_equal=tmax, R2_min_25p6=r2_256,
                                R2_min_35p5=r2_355, R2_min_35p2=r2_35)
        vals[str(m1)] = dict(m2=m2, mtot=mtot, a_rel_au=a, r_conj_au=rc, vsky_kms=vsky,
                             R1=out, fm=fm)
    return vals

def main():
    res = {}
    for lab in ("all", "out"):
        s = PJ[lab]
        th = np.array([s["P"], s["e"], np.deg2rad(s["omega_deg"]), s["K"], s["gamma"], s["M0"]])
        res[lab] = dict(vals=derived(th),
                        a1_au=s["a1_au_sini"], a1_au_sin1=s["a1_au_sin1"],
                        t_front=s["t_front"], t_back=s["t_back"],
                        t_front_date=str(Time(s["t_front"] + 2457000, format="jd", scale="tdb").iso),
                        t_back_date=str(Time(s["t_back"] + 2457000, format="jd", scale="tdb").iso),
                        T_date=str(Time(1066.931585 + 2457000, format="jd", scale="tdb").iso))
        # light budget MC
        boot = BOOT["boot_all"] if lab == "all" else BOOT["boot_out"]
        rng = np.random.default_rng(12345)
        a1b = boot[:, 3] * 1000 * boot[:, 0] * DAY * np.sqrt(1 - boot[:, 1] ** 2) / (2 * np.pi * SINI) / AU
        fmb = massf(boot[:, 0], boot[:, 3], boot[:, 1])
        for M1 in (7.2875, 8.94):
            m2b = np.array([m2solve(f, M1) for f in fmb])
            for d in (3000.0, 4000.0, 4263.1367, 4500.0, 5000.0, 5731.0, 6500.0):
                apb = rng.normal(A_PHOT, A_PHOT_ERR, len(a1b)) * d / 1000.0
                rb = apb / a1b
                Lb = (1 - rb) / (rb + M1 / m2b)
                res[lab].setdefault("light", {})[f"M1_{M1}_d_{d}"] = dict(
                    r=float(np.median(rb)), r_lo=float(np.percentile(rb, 16)), r_hi=float(np.percentile(rb, 84)),
                    L=float(np.median(Lb)), L_lo=float(np.percentile(Lb, 16)), L_hi=float(np.percentile(Lb, 84))
                )
        # distance at which r=1 with MC
        db = a1b / (A_PHOT * 1e-3)
        res[lab]["d_rmax1_pc"] = dict(med=float(np.median(db)), lo=float(np.percentile(db, 16)),
                                      hi=float(np.percentile(db, 84)),
                                      p2=float(np.percentile(db, 2.5)), p97=float(np.percentile(db, 97.5)))
        # f(m) floor over M1 >= 0
        res[lab]["fm_floor_m2"] = float(np.median(fmb))
        res[lab]["fm_floor"] = [float(np.percentile(fmb, q)) for q in (2.5, 16, 50, 84, 97.5)]
    (TEAM / "giant_solved_derived.json").write_text(json.dumps(res, indent=2, default=float))
    for lab in ("all", "out"):
        print("====", lab, res[lab]["T_date"], res[lab]["t_front_date"], res[lab]["t_back_date"])
        for m1 in ("7.29", "8.94"):
            v = res[lab]["vals"][m1]
            print("M1", m1, "M2", round(v["m2"], 3), "Mtot", round(v["mtot"], 2),
                  "a", round(v["a_rel_au"], 3), "rconj", round(v["r_conj_au"], 3), "vsky", round(v["vsky_kms"], 2),
                  "t_cent(53)", round(v["R1"]["53.15"]["t_cent"], 2), "tmax(53)", round(v["R1"]["53.15"]["t_max_equal"], 2),
                  "R2min25.6(53/66)", round(v["R1"]["53.15"]["R2_min_25p6"], 1), round(v["R1"]["66.0"]["R2_min_25p6"], 1),
                  "R2min35.5(53/66)", round(v["R1"]["53.15"]["R2_min_35p5"], 1), round(v["R1"]["66.0"]["R2_min_35p5"], 1),
                  "R2min35.2", round(v["R1"]["53.15"]["R2_min_35p2"], 1), round(v["R1"]["66.0"]["R2_min_35p2"], 1))
        print("distance ceiling", res[lab]["d_rmax1_pc"])
        for k, v in res[lab]["light"].items():
            if k.startswith("M1_7.2875_"):
                print(k, "r %.3f [%.3f,%.3f] L %.3f [%.3f,%.3f]" % (v["r"], v["r_lo"], v["r_hi"], v["L"], v["L_lo"], v["L_hi"]))

if __name__ == "__main__":
    main()
