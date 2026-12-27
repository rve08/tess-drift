"""Linear ephemeris, sector averages, O-C, and the frozen detection rule."""
from __future__ import annotations

import math
from collections import defaultdict

import numpy as np

DAY = 86400.0
ERR_FLOOR_S = 5.0


def _fit_primary_line(p):
    E = np.array([e.cycle for e in p], dtype=float)
    T = np.array([e.time_btjd for e in p], dtype=float)
    W = 1.0 / np.array([e.err_days for e in p], dtype=float) ** 2
    A = np.column_stack([np.ones_like(E), E])
    sw = np.sqrt(W)
    coef, *_ = np.linalg.lstsq(A * sw[:, None], T * sw, rcond=None)
    t0_p, period = float(coef[0]), float(coef[1])
    if not np.isfinite(period) or period <= 0:
        raise RuntimeError("linear ephemeris fit returned a bad period")
    return t0_p, period


def _fit_secondary_offset(s, period):
    if not s:
        return None
    # t0_s = weighted mean of (t - cycle * P)
    num = 0.0
    den = 0.0
    for e in s:
        w = 1.0 / e.err_days**2
        num += w * (e.time_btjd - e.cycle * period)
        den += w
    return float(num / den)


def fit_linear_ephemeris(eclipses):
    """One shared period, separate offsets for primary and secondary.

    The period is set by the primary times. Secondary times can be much
    noisier, and letting them pull P leaves a false linear O-C trend.
    A few clipped iterations keep a handful of bad times from dragging the fit.
    """
    p = [e for e in eclipses if e.kind == "p"]
    s = [e for e in eclipses if e.kind == "s"]
    if len(p) < 3:
        raise RuntimeError("need at least 3 primary times for a linear ephemeris")

    def clip(items, eph, min_keep):
        if len(items) < 4:
            return items
        oc = np.array([eclipse_oc_seconds(e, eph) for e in items])
        err = np.array([e.err_days * DAY for e in items])
        med = np.median(oc)
        mad = 1.4826 * np.median(np.abs(oc - med))
        lim = 4.0 * max(mad, np.median(err), 20.0)
        kept = [e for e, o in zip(items, oc) if abs(o - med) <= lim]
        return kept if len(kept) >= min_keep else items

    t0_p, period = _fit_primary_line(p)
    eph = {"t0_p": t0_p, "t0_s": _fit_secondary_offset(s, period), "period": period}
    for _ in range(3):
        p_k = clip(p, eph, 3)
        s_k = clip(s, eph, 3) if s else []
        t0_p, period = _fit_primary_line(p_k)
        eph = {"t0_p": t0_p, "t0_s": _fit_secondary_offset(s_k, period), "period": period}
    return eph


def eclipse_oc_seconds(e, eph):
    t0 = eph["t0_p"] if e.kind == "p" else eph["t0_s"]
    calc = t0 + e.cycle * eph["period"]
    return (e.time_btjd - calc) * DAY


def sector_average(eclipses, eph):
    """Average individually timed eclipses in each sector, separately for p and s."""
    groups = defaultdict(list)
    for e in eclipses:
        groups[(e.kind, e.sector)].append(e)

    rows = []
    for (kind, sector), items in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        ocs = np.array([eclipse_oc_seconds(e, eph) for e in items], dtype=float)
        errs = np.array([e.err_days * DAY for e in items], dtype=float)
        cycles = np.array([e.cycle for e in items], dtype=float)
        if len(items) >= 3:
            med = np.median(ocs)
            mad = 1.4826 * np.median(np.abs(ocs - med))
            lim = 4.0 * max(mad, np.median(errs), 15.0)
            keep = np.abs(ocs - med) <= lim
            if np.any(keep):
                ocs, errs, cycles = ocs[keep], errs[keep], cycles[keep]
                items = [e for e, k in zip(items, keep) if k]
        n = len(items)
        oc = float(np.mean(ocs))
        # error on the mean: combine formal errors, and inflate if the
        # eclipse-to-eclipse scatter is larger than those errors predict
        err_mean = float(np.sqrt(np.sum(errs**2)) / n)
        if n >= 2:
            scatter = float(np.std(ocs, ddof=1) / math.sqrt(n))
            err = max(err_mean, scatter)
        else:
            err = err_mean
        err = max(err, 2.0)
        cycle = int(np.round(np.mean(cycles)))
        t0 = eph["t0_p"] if kind == "p" else eph["t0_s"]
        time_btjd = t0 + cycle * eph["period"] + oc / DAY
        rows.append(
            {
                "type": kind,
                "sector": int(sector),
                "time_btjd": float(time_btjd),
                "cycle": cycle,
                "oc_seconds": oc,
                "err_seconds": err,
                "n_eclipses": n,
            }
        )
    return rows


def _floored(err):
    err = np.asarray(err, dtype=float)
    return np.sqrt(err**2 + ERR_FLOOR_S**2)


def _wls(X, y, err):
    w = 1.0 / np.asarray(err, dtype=float) ** 2
    sw = np.sqrt(w)
    coef, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    resid = y - X @ coef
    chi2 = float(np.sum(w * resid**2))
    return coef, chi2, resid


def _bic(chi2, n, k):
    # chi-square form; constant terms cancel in delta-BIC
    return chi2 + k * math.log(n)


def fit_models(time, oc, err):
    t = np.asarray(time, dtype=float)
    y = np.asarray(oc, dtype=float)
    e = _floored(err)
    n = len(t)
    t0 = np.mean(t)
    dt = t - t0

    Xlin = np.column_stack([np.ones(n), dt])
    _, chi_lin, _ = _wls(Xlin, y, e)
    bic_lin = _bic(chi_lin, n, 2)

    Xquad = np.column_stack([np.ones(n), dt, dt**2])
    _, chi_quad, _ = _wls(Xquad, y, e)
    bic_quad = _bic(chi_quad, n, 3)

    # sinusoid: offset + slope + sin + cos, period scanned
    span = float(t.max() - t.min())
    p_min = 20.0
    p_max = max(40.0, 2.0 * span)
    periods = np.unique(np.geomspace(p_min, p_max, 240))
    best = None
    for period in periods:
        ang = 2.0 * math.pi * t / period
        Xsin = np.column_stack([np.ones(n), dt, np.sin(ang), np.cos(ang)])
        coef, chi, _ = _wls(Xsin, y, e)
        # period is a scanned parameter
        bic = _bic(chi, n, 5)
        if best is None or bic < best[0]:
            amp = math.hypot(coef[2], coef[3])
            best = (bic, chi, period, amp)
    bic_sin, chi_sin, per_sin, amp_sin = best

    dbic_quad = bic_lin - bic_quad
    dbic_sin = bic_lin - bic_sin
    if dbic_quad >= dbic_sin:
        winner = "quadratic"
        dbic = dbic_quad
    else:
        winner = "sinusoid"
        dbic = dbic_sin
    return {
        "bic_lin": bic_lin,
        "bic_quad": bic_quad,
        "bic_sin": bic_sin,
        "delta_bic": float(dbic),
        "winner": winner,
        "sin_period": float(per_sin),
        "sin_amp": float(amp_sin),
        "chi_lin": chi_lin,
        "n": n,
    }


def drop_one_min_delta_bic(time, oc, err):
    n = len(time)
    worst = None
    for i in range(n):
        mask = np.ones(n, dtype=bool)
        mask[i] = False
        if mask.sum() < 6:
            continue
        fit = fit_models(time[mask], oc[mask], err[mask])
        db = fit["delta_bic"]
        if worst is None or db < worst:
            worst = db
    return float(worst) if worst is not None else float("-inf")


def pearson_r(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) < 3:
        return float("nan")
    if np.std(x) == 0 or np.std(y) == 0:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def detect(sector_rows):
    """Apply the frozen SPEC detection rule to sector-averaged times."""
    prim = [r for r in sector_rows if r["type"] == "p"]
    sec = [r for r in sector_rows if r["type"] == "s"]
    result = {
        "class": "",
        "delta_bic": float("nan"),
        "peak_to_peak_s": float("nan"),
        "median_err_s": float("nan"),
        "r_ps": float("nan"),
        "note": "",
        "flagged": False,
        "n_primary_sectors": len(prim),
        "n_secondary_sectors": len(sec),
    }
    if len(prim) < 7:
        result["note"] = f"only {len(prim)} primary sectors"
        if prim:
            oc = np.array([r["oc_seconds"] for r in prim])
            err = _floored([r["err_seconds"] for r in prim])
            result["peak_to_peak_s"] = float(oc.max() - oc.min())
            result["median_err_s"] = float(np.median(err))
        return result

    time = np.array([r["time_btjd"] for r in prim])
    oc = np.array([r["oc_seconds"] for r in prim])
    err = np.array([r["err_seconds"] for r in prim])
    err_f = _floored(err)
    fit = fit_models(time, oc, err)
    p2p = float(oc.max() - oc.min())
    med_err = float(np.median(err_f))
    drop_min = drop_one_min_delta_bic(time, oc, err)

    result["delta_bic"] = fit["delta_bic"]
    result["peak_to_peak_s"] = p2p
    result["median_err_s"] = med_err

    # secondary correlation on shared sectors
    pmap = {r["sector"]: r["oc_seconds"] for r in prim}
    smap = {r["sector"]: r["oc_seconds"] for r in sec}
    shared = sorted(set(pmap) & set(smap))
    r_ps = float("nan")
    if len(shared) >= 3:
        r_ps = pearson_r([pmap[s] for s in shared], [smap[s] for s in shared])
    result["r_ps"] = r_ps

    reasons = []
    if fit["delta_bic"] <= 20:
        reasons.append(f"delta-BIC {fit['delta_bic']:.1f} <= 20")
    if p2p < 5.0 * med_err:
        reasons.append(f"p2p {p2p:.1f}s < 5x median err {med_err:.1f}s")
    if drop_min <= 10:
        reasons.append(f"drop-one min delta-BIC {drop_min:.1f} <= 10")

    if reasons:
        result["note"] = (
            f"not flagged; {fit['winner']} delta-BIC {fit['delta_bic']:.1f}; "
            + "; ".join(reasons)
        )
        return result

    result["flagged"] = True
    if len(shared) >= 7 and np.isfinite(r_ps) and r_ps > 0.7:
        klass = "T"
    elif np.isfinite(r_ps) and r_ps < -0.5:
        klass = "A"
    else:
        klass = "U"
    result["class"] = klass
    result["note"] = (
        f"{fit['winner']} delta-BIC {fit['delta_bic']:.1f}; "
        f"drop-one min {drop_min:.1f}; shared sectors {len(shared)}"
    )
    if fit["winner"] == "sinusoid":
        result["note"] += f"; sinusoid P={fit['sin_period']:.1f} d amp={fit['sin_amp']:.1f} s"
    return result
