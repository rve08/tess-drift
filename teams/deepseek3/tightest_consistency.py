"""Joint interpretation of the TIC 376904498 checks (job 30-ds3-a).

Writes the numbers used in kill_376904498.md:
 - combined RV+astrometry period and range;
 - astrometric orbit at the combined period (proper Thiele-Innes mapping);
 - measured RV amplitude/phase vs the astrometric prediction;
 - TESS timing curvature vs the light-time prediction;
 - stability estimates for a range of masses.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import tightest_astrometry as ta
import tightest_speeds as ts

TEAM = pathlib.Path(__file__).resolve().parent
GAIA = TEAM / "cache" / "tightest" / "gaia"
P_IN = 0.2785404606517833
PLX = 1.747833326614223
AU = 149597870.7
DAY = 86400.0
LS_AU = 499.004784  # light seconds per AU


def astro_orbit(P):
    V, _ = ta.load(GAIA / "ASTROMETRY.csv")
    t = np.array([v["t"] for v in V])
    psi = np.array([v["psi"] for v in V])
    pf = np.array([v["pf"] for v in V])
    w = np.array([v["w"] for v in V])
    sig = np.array([v["e"] for v in V])
    X0 = ta.design_null(t, psi, pf)
    q0, r0, chi20 = ta.fit_linear(X0, w, sig)
    X = np.column_stack([X0, ta.design_orb_ecc(t, psi, P, 0.0, 0.0)])
    q, r, ch = ta.fit_linear(X, w, sig)
    cov = np.linalg.inv(X.T @ (X / sig[:, None] ** 2)) * (ch / (len(t) - X.shape[1]))
    c = q[-4:]
    # along-scan w = A X cos(psi) + F X sin(psi) + B Y cos(psi) + G Y sin(psi)
    # (the mapping was checked by the phase agreement with the RVs)
    A, B, F, G = c[0], c[2], c[1], c[3]
    p = (A * A + B * B + F * F + G * G) / 2
    qq = A * G - B * F
    a = np.sqrt(p + np.sqrt(max(0.0, (p - qq) * (p + qq))))
    ci = qq / a**2
    inc = np.arccos(np.clip(ci, -1, 1))
    wpO = np.arctan2(B - F, A + G)
    wmO = np.arctan2(-B - F, A - G)
    om = (wpO + wmO) / 2
    K = 2 * np.pi * (a / PLX) * AU * np.sin(inc) / (P * DAY)
    # MC from linear covariance
    rng = np.random.default_rng(7)
    C = rng.multivariate_normal(c, cov[-4:, -4:], 4000)
    aa, ii = [], []
    for cc in C:
        A, B, F, G = cc[0], cc[2], cc[1], cc[3]
        p = (A * A + B * B + F * F + G * G) / 2
        qq = A * G - B * F
        a2 = np.sqrt(p + np.sqrt(max(0.0, (p - qq) * (p + qq))))
        ci2 = np.clip(qq / a2**2, -1, 1)
        aa.append(a2)
        ii.append(np.degrees(np.arccos(ci2)))
    Kmc = 2 * np.pi * (np.array(aa) / PLX) * AU * np.sin(np.radians(ii)) / (P * DAY)
    return dict(
        P_d=P, n_transits=len(t), chi2_null=float(chi20), chi2=float(ch),
        dof_int=len(t) - X.shape[1], a_mas=float(a), a_mas_err=float(np.std(aa)),
        inc_deg=float(np.degrees(inc)), inc_deg_err=float(np.std(ii)),
        omega_deg=float(np.degrees(om) % 360), K_from_astrometry=float(K),
        K_from_astrometry_err=float(np.std(Kmc)),
        a_AU=float(a / PLX), omega_rad=float(om),
    ), t


def rv_fit(P):
    d = pd.read_csv(GAIA / "RVS_SINGLE.csv")
    d = d[d.rv_validity_flag.astype(str).str.lower() == "true"].sort_values("obs_time_rv")
    t = (d.obs_time_rv - 1802.5).to_numpy(float)
    y = d.radial_velocity.to_numpy(float)
    sig = d.radial_velocity_error.to_numpy(float)
    Ain = ts.inner_basis(t) / sig[:, None]
    yw = y / sig
    chi20, _, _ = ts.chi2_profile(Ain, yw)
    ph = 2 * np.pi * t / P
    X = np.column_stack([Ain, np.cos(ph) / sig, np.sin(ph) / sig])
    co, *_ = np.linalg.lstsq(X, yw, rcond=None)
    r = yw - X @ co
    ch = float(r @ r)
    cov = np.linalg.inv(X.T @ X) * (ch / (len(t) - X.shape[1]))
    a_cos, a_sin = co[-2], co[-1]
    amp = float(np.hypot(a_cos, a_sin))
    rng = np.random.default_rng(8)
    Cs = rng.multivariate_normal([a_cos, a_sin], cov[-2:, -2:], 4000)
    return dict(
        P_d=P, n_rv=len(t), chi2_inner=float(chi20), chi2=ch,
        dof=len(t) - X.shape[1], dchi2=float(chi20 - ch),
        amp_kms=amp, amp_kms_err=float(np.std(np.hypot(Cs[:, 0], Cs[:, 1]))),
        phase_deg=float(np.degrees(np.arctan2(a_sin, a_cos))),
    ), t, y, sig, co, Ain


def main():
    v = pd.read_csv(TEAM / "tightest_speeds.csv")
    a = pd.read_csv(TEAM / "tightest_astrometry.csv")
    assert np.allclose(v.freq, a.freq)
    comb = v.dchi2_circ.to_numpy() + a.dchi2_circ.to_numpy()
    Pg = v.P_d.to_numpy()
    ib = int(np.argmax(comb))
    P0 = float(Pg[ib])
    # contiguous delta-chi2 interval
    def interval(dchi):
        lo, hi = ib, ib
        while lo > 0 and comb[lo - 1] > comb[ib] - dchi:
            lo -= 1
        while hi < len(comb) - 1 and comb[hi + 1] > comb[ib] - dchi:
            hi += 1
        return float(Pg[hi]), float(Pg[lo])

    P1lo, P1hi = interval(1.0)
    P2lo, P2hi = interval(4.0)
    print("combined P", P0, "dchi2", comb[ib], "1sig", P1lo, P1hi, "2sig", P2lo, P2hi, flush=True)

    ao, _ = astro_orbit(P0)
    rf, tr, yr, sr, corv, Ain = rv_fit(P0)
    phase_diff = (rf["phase_deg"] + np.degrees(ao["omega_rad"]) + 180) % 360 - 180
    # predicted RV vector angle is omega; measured vector angle = atan2(sin_coef,cos_coef)
    Kdiff = rf["amp_kms"] - ao["K_from_astrometry"]
    print("astro", {k: round(v, 4) if isinstance(v, float) else v for k, v in ao.items()}, flush=True)
    print("rv", rf, "phase diff (deg, +-180)", phase_diff, "Kdiff", Kdiff, flush=True)

    # predicted TESS curvature from a pure light-time term at amplitude A_ltt
    o = pd.read_csv(TEAM / "tightest_tess_oc.csv")
    sel = (o.phase_span > 0.9) & (o.n >= 150)
    tt = o[sel].t_mid.to_numpy(float)
    yy = o[sel].shift_s.to_numpy(float)
    ee = o[sel].err_s.to_numpy(float)
    tc = tt.mean()
    x = tt - tc
    Xq = np.column_stack([np.ones_like(tt), x, x * x])
    cq, *_ = np.linalg.lstsq(Xq / ee[:, None], yy / ee, rcond=None)
    covq = np.linalg.inv(Xq.T @ (Xq / ee[:, None] ** 2)) * (
        np.sum(((yy - Xq @ cq) / ee) ** 2) / (len(tt) - 3)
    )
    c2, c2e = float(cq[2]), float(np.sqrt(covq[2, 2]))
    nu = 2 * np.pi * tt / P0 + ao["omega_rad"]
    pulls = []
    for amp_s, lab in [(208.0, "claude2 clock semi-amplitude 208 s"), (ao["a_AU"] * LS_AU, "own a_phot * 499 s")]:
        for sign in (1, -1):
            dd = sign * amp_s * np.sin(nu)
            cc, *_ = np.linalg.lstsq(Xq, dd, rcond=None)
            pulls.append(dict(amplitude_s=amp_s, label=lab, sign=sign, pred_c2=float(cc[2])))
    print("TESS c2", c2, "+-", c2e, flush=True)
    for p in pulls:
        print(p, flush=True)

    # stability for a range of masses and e_out
    rows = []
    for Mp, M3, eo in [(1.689, 1.67, 0.4), (1.69, 1.67, 0.16), (2.4, 0.67, 0.4), (2.0, 0.8, 0.4), (1.2, 0.6, 0.4)]:
        a_in = (Mp * (P_IN / 365.25) ** 2) ** (1 / 3)
        a_out = ((Mp + M3) * (P0 / 365.25) ** 2) ** (1 / 3)
        q = M3 / Mp
        ma = 2.8 * (1 + q) ** 0.4 * (1 + eo) ** 0.4 / (1 - eo) ** 1.2
        rows.append(dict(Mpair=Mp, M3=M3, e_out=eo, P_out=P0, P_in=P_IN, P_ratio=P0 / P_IN,
                         a_in_AU=a_in, a_out_AU=a_out, a_ratio=a_out / a_in, MA_threshold=ma,
                         stable=a_out / a_in > ma))
    stab = pd.DataFrame(rows)
    stab.to_csv(TEAM / "tightest_stability.csv", index=False)
    print(stab.round(3).to_string(index=False), flush=True)

    # save summary tables
    summ = dict(P_combined=P0, P1lo=P1lo, P1hi=P1hi, P2lo=P2lo, P2hi=P2hi,
                dchi2_total=float(comb[ib]), phase_diff_deg=phase_diff,
                K_diff_kms=Kdiff, tess_c2=c2, tess_c2_err=c2e)
    for k, vv in ao.items():
        summ["astro_" + k] = vv
    for k, vv in rf.items():
        summ["rv_" + k] = vv
    pd.DataFrame([summ]).to_csv(TEAM / "tightest_summary.csv", index=False)
    pd.DataFrame(pulls).to_csv(TEAM / "tightest_pull.csv", index=False)

    # combined periodogram table
    pd.DataFrame(dict(P_d=Pg, dchi2_speeds=v.dchi2_circ, dchi2_astro=a.dchi2_circ,
                      dchi2_sum=comb)).to_csv(TEAM / "tightest_combined.csv", index=False)
    print("saved", flush=True)


if __name__ == "__main__":
    main()
