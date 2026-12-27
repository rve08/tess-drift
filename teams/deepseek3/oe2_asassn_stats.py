"""57-ds3-b: fit Gaia SB1ScanAngleK1 light-time curves to the TESS eclipse clock and
compare with all other SB1ScanAngleK1 orbits as fair fakes (rule + addendum)."""
from __future__ import annotations

import pathlib
import time

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
C = TEAM / "cache" / "odd_eclipses"
OUT = C / "scanangle"
OUT.mkdir(exist_ok=True)
u = pd.read_csv(C / "scanangle_sample.csv", dtype={"source_id": str, "tic": str})
oc = pd.read_csv(OUT / "oc_asassn.csv", dtype={"tic": str, "source_id": str})

probe = pd.read_csv(C / "scanangle_probe.csv", dtype={"source_id": str})
for col in ["period", "semi_amplitude_primary", "eccentricity", "arg_periastron", "t_periastron"]:
    probe[col] = pd.to_numeric(probe[col], errors="coerce")
probe = probe.rename(columns={"period": "P", "semi_amplitude_primary": "K",
                              "eccentricity": "e", "arg_periastron": "om", "t_periastron": "tp"})
probe = probe[["source_id", "P", "K", "e", "om", "tp"]].dropna()
probe = probe[(probe.P > 0) & (probe.e >= 0) & (probe.e < 0.99) & (probe.K > 0)]


def L_curve(t_btjd, P, e, om_deg, tp_gaia, K):
    """Light-time delay in seconds, positive for a farther star (is = integral RV/c).
    t_btjd: TESS BTJD (= BJD-2457000); Gaia orbit-table tp counts from 2017.5 per board correction: tp_btjd=tp+936.875."""
    om = np.radians(om_deg)
    tp = tp_gaia + 936.875
    M = (2 * np.pi * (t_btjd - tp) / P) % (2 * np.pi)
    E = M.copy()
    for _ in range(25):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    amp = K * P * 86400.0 * np.sqrt(1 - e * e) / (2 * np.pi * 299792.458)
    return amp * ((1 - e * e) * np.sin(nu + om) / (1 + e * np.cos(nu)) + e * np.sin(om))


def wls_fit(y, w, X):
    A = X.T @ (w[:, None] * X)
    try:
        b = np.linalg.solve(A, X.T @ (w * y))
    except np.linalg.LinAlgError:
        return None, np.inf
    r = y - X @ b
    return b, float(np.sum(w * r * r))


rows = []
for _, s in u.iterrows():
    tic = str(s.tic)
    g = oc[oc.tic == tic].sort_values("t_centre") if pd.notna(s.tic) else pd.DataFrame()
    if len(g) < 3:
        rows.append(dict(source_id=s.source_id, tic=tic, n_blocks=int(len(g)), P_outer=float(s.P_outer),
                         K=float(s.K), eccentricity=float(s.ecc), A_expected_s=np.nan,
                         dchi2=np.nan, A_fit=np.nan, sign_ok=np.nan, p_fair=np.nan,
                         dchi2_sin=np.nan, sin_amp_s=np.nan, sin_corr_L=np.nan, verdict="no usable ASAS-SN clock (<3 sectors)"))
        print("skip ASAS-SN", tic, len(g), flush=True)
        continue
    t = g.t_centre.values.astype(float)
    y = g.delay_s.values.astype(float)
    er = g.delay_err_s.values.astype(float)
    w = 1.0 / er ** 2
    x = t - t.mean()
    X0 = np.column_stack([np.ones(len(t)), x])
    b0, chi0 = wls_fit(y, w, X0)
    L = L_curve(t, float(s.P_outer), float(s.ecc), float(s.argperi), float(s.tperi), float(s.K))
    Aexp = float(0.5 * (np.max(L) - np.min(L)))  # semi-amplitude of my L curve
    X1 = np.column_stack([np.ones(len(t)), x, L])
    b1, chi1 = wls_fit(y, w, X1)
    dchi = chi0 - chi1
    Afit = float(b1[2])
    # free sinusoid at P_out
    th = 2 * np.pi * t / float(s.P_outer)
    Xs = np.column_stack([np.ones(len(t)), x, np.cos(th), np.sin(th)])
    bs, chis = wls_fit(y, w, Xs)
    dchi_sin = chi0 - chis
    sin_curve = bs[2] * np.cos(th) + bs[3] * np.sin(th)
    cov = np.cov(np.column_stack([L, sin_curve]).T) if len(t) > 2 else np.eye(2)
    corr = float(cov[0, 1] / np.sqrt(max(cov[0, 0] * cov[1, 1], 1e-30)))
    sin_amp = float(np.hypot(bs[2], bs[3]))
    # fair fakes: all other SB1ScanAngleK1 orbits
    t0 = time.time()
    n_pass = 0
    n_valid = 0
    n_pass_any = 0
    for i in range(len(probe)):
        pr = probe.iloc[i]
        if pr.source_id == s.source_id:
            continue
        Lf = L_curve(t, float(pr.P), float(pr.e), float(pr.om), float(pr.tp), float(pr.K))
        if not np.all(np.isfinite(Lf)):
            continue
        Xf = np.column_stack([np.ones(len(t)), x, Lf])
        bf, chif = wls_fit(y, w, Xf)
        if bf is None:
            continue
        n_valid += 1
        if chi0 - chif >= dchi:
            n_pass_any += 1
        bfA = float(bf[2])
        # SAME acceptance as the real orbit: larger-or-equal gain, positive, 0.2-5 expected size
        if (chi0 - chif >= dchi) and (bfA > 0) and (0.2 <= bfA <= 5.0):
            n_pass += 1
    pfair = n_pass / max(n_valid, 1)
    pfair_any = n_pass_any / max(n_valid, 1)
    sign_ok = Afit > 0
    in_amp = Afit  # L already carries the Gaia K,P,e amplitude; expected scale = 1
    passed = (dchi >= 25) and sign_ok and (0.2 <= in_amp <= 5) and (pfair <= 0.05)
    if passed:
        verdict = "CLOCK PASS"
    elif dchi >= 25 and (not sign_ok or in_amp < 0.2 or in_amp > 5) and pfair <= 0.05:
        verdict = "strong but fails sign/size" if not sign_ok else "strong but fails size"
    elif dchi >= 25:
        verdict = "moderate (fails p_fair/size)"
    else:
        verdict = "WEAK (dchi<25)"
    rows.append(dict(source_id=s.source_id, tic=tic, n_blocks=len(g), P_outer=float(s.P_outer),
                     K=float(s.K), eccentricity=float(s.ecc), A_expected_s=Aexp,
                     dchi2=dchi, A_fit=Afit, amplitude_ratio=Afit/Aexp*s.Aexp if False else Afit, sign_ok=sign_ok, p_fair=pfair, p_fair_any=pfair_any,
                     dchi2_sin=dchi_sin, sin_amp_s=sin_amp, sin_corr_L=corr, verdict=verdict))
    print(tic, s.source_id, "n", len(t), "dchi2", round(dchi, 1), "A", round(Afit, 3),
          "A/Aexp", round(in_amp, 2), "signok", sign_ok, "p_fair", round(pfair, 4),
          "dchi2sin", round(dchi_sin, 1), "corr", round(corr, 3), verdict, "time", round(time.time() - t0, 1), flush=True)
    pd.DataFrame(rows).to_csv(OUT / "asassn_clock_stats.csv", index=False)

pd.DataFrame(rows).to_csv(OUT / "asassn_clock_stats.csv", index=False)
print("done", flush=True)
