"""Fit the shared linear ephemeris and apply the frozen detection rule.

Reads cache/measure_measurements.csv, cache/measure_status.csv and the pilot
table; writes deliverable times.csv, flags.csv, failed.csv and a detailed
internal flag table cache/flag_details.csv.
"""

from __future__ import annotations

import argparse
import math
import pathlib

import numpy as np
import pandas as pd


TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]
CACHE = TEAM / "cache"
SIGMA_FLOOR = 5.0


def wls_chi2(X, y, sigma):
    """Weighted least-squares chi-square for design X (n,k)."""
    Xw = X / sigma[:, None]
    yw = y / sigma
    beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    r = y - X @ beta
    return float(np.sum((r / sigma) ** 2)), beta


def models_bic(t, y, sigma):
    """Compare straight line with quadratic and a sinusoidal drift.

    Time is scaled to the primary baseline.  The sinusoid is searched over
    periods from 0.5 to 5 times that baseline on a 401-point frequency grid.
    BIC = chi2 + k ln(n) (fixed floored Gaussian errors); k=2 linear, k=3
    quadratic, k=5 sinusoid (offset, slope, two amplitudes, frequency).
    Returns delta-BIC = BIC(linear) - BIC(best alternative), the two model
    improvements, and the best sinusoidal period in days.
    """
    t = np.asarray(t, float)
    y = np.asarray(y, float)
    sigma = np.asarray(sigma, float)
    n = len(y)
    if n < 5:
        return dict(dbic=np.nan, dbic_quad=np.nan, dbic_sin=np.nan,
                    p_sin=np.nan, bic_lin=np.nan)
    T = float(np.ptp(t))
    if not np.isfinite(T) or T <= 0:
        return dict(dbic=np.nan, dbic_quad=np.nan, dbic_sin=np.nan,
                    p_sin=np.nan, bic_lin=np.nan)
    x = (t - np.mean(t)) / T
    Xlin = np.column_stack([np.ones(n), x])
    Xquad = np.column_stack([np.ones(n), x, x * x])
    chi_lin, _ = wls_chi2(Xlin, y, sigma)
    chi_quad, _ = wls_chi2(Xquad, y, sigma)
    best_chi = np.inf
    best_f = np.nan
    for f in np.linspace(0.2, 2.0, 401):
        Xsin = np.column_stack(
            [np.ones(n), x, np.cos(2 * np.pi * f * x),
             np.sin(2 * np.pi * f * x)]
        )
        chi_sin, _ = wls_chi2(Xsin, y, sigma)
        if chi_sin < best_chi:
            best_chi = chi_sin
            best_f = f
    bic_lin = chi_lin + 2 * math.log(n)
    bic_quad = chi_quad + 3 * math.log(n)
    bic_sin = best_chi + 5 * math.log(n)
    dbic_quad = bic_lin - bic_quad
    dbic_sin = bic_lin - bic_sin
    return dict(
        dbic=float(max(dbic_quad, dbic_sin)),
        dbic_quad=float(dbic_quad), dbic_sin=float(dbic_sin),
        p_sin=float(T / best_f) if np.isfinite(best_f) else np.nan,
        bic_lin=float(bic_lin), chi_lin=float(chi_lin),
        chi_quad=float(chi_quad), chi_sin=float(best_chi),
    )


def pearson(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def fit_shared_ephemeris(meas):
    """Joint WLS: one shared period, separate offsets for p and s."""
    m = meas.copy()
    m["type"] = m["type"].str.strip()
    m["sigma_s"] = np.sqrt(m["raw_err_s"].astype(float) ** 2 + SIGMA_FLOOR ** 2)
    m["cycle"] = m["cycle"].astype(int)
    m["sector"] = m["sector"].astype(int)
    p = m[m["type"] == "p"]
    s = m[m["type"] == "s"]
    N = len(m)
    if len(p) < 2 and len(m) < 2:
        return None, m, None
    c0 = int(round(float(np.mean(m["cycle"]))))
    nc = (m["cycle"].to_numpy(float) - c0)
    has_s = len(s) > 0
    if has_s:
        X = np.zeros((N, 3))
        X[:, 0] = (m["type"] == "p").to_numpy(float)
        X[:, 1] = (m["type"] == "s").to_numpy(float)
        X[:, 2] = nc
    else:
        X = np.zeros((N, 2))
        X[:, 0] = (m["type"] == "p").to_numpy(float)
        X[:, 1] = nc
    t = m["time_btjd"].to_numpy(float)
    sig = m["sigma_s"].to_numpy(float)
    beta, *_ = np.linalg.lstsq(X / sig[:, None], t / sig, rcond=None)
    model = X @ beta
    slope = float(beta[-1])
    Tp = float(beta[0] - slope * c0)
    Ts = float(beta[1] - slope * c0) if has_s else np.nan
    m["oc_seconds"] = (t - model) * 86400.0
    m["err_seconds"] = sig
    m["model_btjd"] = model
    eph = dict(Tp_btjd=Tp, Ts_btjd=Ts, P_d=slope, c0=c0,
               n_rows=N, n_p=int(len(p)), n_s=int(len(s)))
    return eph, m, beta


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prefix", default=str(CACHE / "measure"))
    parser.add_argument("--out", default=str(TEAM))
    args = parser.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(exist_ok=True)
    pilot = pd.read_csv(ROOT / "data" / "pilot.csv", dtype={"tic": int})
    tics = list(pilot["tic"].astype(int))
    status = pd.read_csv(args.prefix + "_status.csv", dtype={"tic": int})
    meas = pd.read_csv(args.prefix + "_measurements.csv")
    diag = pd.read_csv(args.prefix + "_diagnostics.csv")
    times_rows = []
    flag_rows = []
    failed_rows = []
    eph_rows = []

    for tic in tics:
        mm = meas[meas["tic"] == tic].copy() if len(meas) else meas.copy()
        st = status[status["tic"] == tic]
        if len(mm) == 0:
            reason = (str(st.iloc[0].get("reason", "no measurements"))
                      if len(st) else "no status row")
            failed_rows.append(dict(tic=int(tic), reason=reason))
            flag_rows.append(dict(
                tic=int(tic), **{"class": "N"}, delta_bic=np.nan,
                peak_to_peak_s=np.nan, median_err_s=np.nan, r_ps=np.nan,
                note=f"not flagged: no usable primary timing ({reason})",
                n_p=0, n_s=0, n_shared=0, rule1=False, rule2=False,
                rule3=False, rule4=False, dbic_quad=np.nan,
                dbic_sin=np.nan, p_sin=np.nan, min_loo=np.nan,
            ))
            continue
        eph, m, beta = fit_shared_ephemeris(mm)
        if eph is None or not np.isfinite(eph["P_d"]) or eph["P_d"] <= 0:
            if len(mm) == 1:
                reason = ("only 1 usable primary sector time; at least 2 are "
                          "needed for the shared linear ephemeris")
            else:
                reason = "shared linear ephemeris fit failed"
            failed_rows.append(dict(tic=int(tic), reason=reason))
            flag_rows.append(dict(
                tic=int(tic), **{"class": "N"}, delta_bic=np.nan,
                peak_to_peak_s=np.nan, median_err_s=np.nan, r_ps=np.nan,
                note=f"not flagged: {reason}",
                n_p=0, n_s=0, n_shared=0, rule1=False, rule2=False,
                rule3=False, rule4=False, dbic_quad=np.nan,
                dbic_sin=np.nan, p_sin=np.nan, min_loo=np.nan,
            ))
            continue
        # Deliverable rows (only measured, successful rows are present here).
        for _, r in m.iterrows():
            times_rows.append(dict(
                tic=int(tic), type=str(r["type"]).strip(), sector=int(r["sector"]),
                time_btjd=float(r["time_btjd"]), cycle=int(r["cycle"]),
                oc_seconds=float(r["oc_seconds"]),
                err_seconds=float(r["err_seconds"]),
                n_eclipses=int(r["n_eclipses"]),
            ))
        eph_rows.append(dict(tic=int(tic), **eph))
        p = m[m["type"] == "p"].sort_values("sector")
        s = m[m["type"] == "s"].sort_values("sector")
        n_p = len(p)
        ocp = p["oc_seconds"].to_numpy(float)
        errp = p["err_seconds"].to_numpy(float)
        tp = p["time_btjd"].to_numpy(float)
        p2p = float(np.max(ocp) - np.min(ocp)) if n_p else np.nan
        med_err = float(np.median(errp)) if n_p else np.nan
        model = models_bic(tp, ocp, errp) if n_p >= 5 else dict(
            dbic=np.nan, dbic_quad=np.nan, dbic_sin=np.nan, p_sin=np.nan
        )
        # Leave-one-out: delta-BIC must stay >10 after dropping any single
        # primary sector.
        loo = []
        if n_p >= 6:
            for i in range(n_p):
                keep = np.ones(n_p, dtype=bool)
                keep[i] = False
                loo.append(models_bic(tp[keep], ocp[keep], errp[keep])["dbic"])
        min_loo = float(np.nanmin(loo)) if loo else np.nan
        # Correlation on shared sectors.
        shared = sorted(set(p["sector"]) & set(s["sector"]))
        r_ps = np.nan
        if len(shared) >= 3:
            mp = p.set_index("sector")["oc_seconds"]
            ms = s.set_index("sector")["oc_seconds"]
            r_ps = pearson(mp.loc[shared].to_numpy(float),
                           ms.loc[shared].to_numpy(float))
        rule1 = n_p >= 7
        rule2 = bool(np.isfinite(model["dbic"]) and model["dbic"] > 20)
        rule3 = bool(np.isfinite(p2p) and np.isfinite(med_err)
                     and p2p >= 5.0 * med_err)
        rule4 = bool(np.isfinite(min_loo) and min_loo > 10)
        flagged = bool(rule1 and rule2 and rule3 and rule4)
        cls = "N"
        note_parts = []
        if flagged:
            if len(shared) >= 7 and np.isfinite(r_ps) and r_ps > 0.7:
                cls = "T"
            elif len(shared) >= 7 and np.isfinite(r_ps) and r_ps < -0.5:
                cls = "A"
            else:
                cls = "U"
            best = "quad" if model["dbic_quad"] >= model["dbic_sin"] else "sin"
            note_parts.append(
                f"flagged: n_p={n_p}; best={best} dbic={model['dbic']:.1f}; "
                f"loo_min={min_loo:.1f}; p2p/med_err={p2p/med_err:.1f}; "
                f"shared={len(shared)}; r_ps={r_ps:.3f}"
            )
        else:
            fails = []
            if not rule1:
                fails.append(f"n_p={n_p}<7")
            if not rule2:
                fails.append(f"dbic={model['dbic']:.1f}<=20")
            if not rule3:
                fails.append(f"p2p/med_err={p2p/med_err:.1f}<5")
            if not rule4:
                fails.append(f"loo_min={min_loo:.1f}<=10")
            note_parts.append("not flagged: " + ", ".join(fails))
        flag_rows.append(dict(
            tic=int(tic), **{"class": cls},
            delta_bic=float(model["dbic"]) if np.isfinite(model["dbic"]) else np.nan,
            peak_to_peak_s=p2p, median_err_s=med_err,
            r_ps=float(r_ps) if np.isfinite(r_ps) else np.nan,
            note="; ".join(note_parts),
            n_p=int(n_p), n_s=int(len(s)), n_shared=int(len(shared)),
            rule1=bool(rule1), rule2=bool(rule2), rule3=bool(rule3),
            rule4=bool(rule4),
            dbic_quad=model.get("dbic_quad", np.nan),
            dbic_sin=model.get("dbic_sin", np.nan),
            p_sin=model.get("p_sin", np.nan), min_loo=min_loo,
        ))

    times = pd.DataFrame(times_rows)
    cols = ["tic", "type", "sector", "time_btjd", "cycle", "oc_seconds",
            "err_seconds", "n_eclipses"]
    if len(times):
        times = times[cols]
        times["_tord"] = times["type"].map({"p": 0, "s": 1})
        times = times.sort_values(["tic", "_tord", "sector"]).drop(columns="_tord")
    else:
        times = pd.DataFrame(columns=cols)
    times.to_csv(out / "times.csv", index=False, float_format="%.10f")
    allflags = pd.DataFrame(flag_rows)
    flagcols = ["tic", "class", "delta_bic", "peak_to_peak_s", "median_err_s", "r_ps", "note"]
    flags = allflags[flagcols]
    flags.to_csv(out / "flags.csv", index=False, float_format="%.6f")
    pd.DataFrame(failed_rows, columns=["tic", "reason"]).to_csv(
        out / "failed.csv", index=False
    )
    pd.DataFrame(eph_rows).to_csv(CACHE / "ephemerides.csv", index=False)
    # Detailed internal table for audit and diagnostics only.
    allflags.to_csv(CACHE / "flag_details.csv", index=False, float_format="%.6f")
    print(f"times rows={len(times)} stars={times.tic.nunique() if len(times) else 0}")
    print("flags classes:", flags["class"].value_counts().to_dict())
    print("failed stars:", len(failed_rows))
    return times, flags


if __name__ == "__main__":
    main()
