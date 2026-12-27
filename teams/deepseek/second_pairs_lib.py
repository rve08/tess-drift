"""Second-pair search: SPOC cleaning, per-sector BLS and cluster tests.

Written from teams/deepseek/second_pairs_rule.md and its addendum.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
from scipy.signal import find_peaks

DT_DAY = 10.0 / 1440.0
NB_PHASE = 400
DURS_H = np.geomspace(1.0, 6.0, 6)
DURS_D = DURS_H / 24.0
P_MIN, P_MAX = 0.30, 15.0
SINGLE_PEAK = 7.0
S_CAND = 10.0
S_DIP = 4.0
F_CLUSTER = 0.02  # d^-1


def circular_runs(mask: np.ndarray) -> list[tuple[int, int]]:
    """Return (start, length) of True runs on a circular boolean array."""
    nb = len(mask)
    if not mask.any():
        return []
    if mask.all():
        return [(0, nb)]
    starts = [i for i in range(nb) if mask[i] and not mask[(i - 1) % nb]]
    out = []
    for s in starts:
        e = s
        while mask[e % nb] and e - s < nb:
            e += 1
        out.append((s, e - s))
    return out


def load_tess(path: pathlib.Path, prov: str = "SPOC", sector: int | None = None,
              ra: float | None = None, dec: float | None = None):
    """Load SPOC/TESS-SPOC PDCSAP or QLP flux with quality==0.

    QLP times are repaired with claude4's CADENCENO map when available.
    """
    with fits.open(path, memmap=True) as hdul:
        d = hdul[1].data
        t = np.asarray(d["TIME"], dtype=float)
        names = list(d.columns.names)
        if prov in ("SPOC", "TESS-SPOC"):
            fc = "PDCSAP_FLUX"
            f = np.asarray(d[fc], dtype=float)
        elif prov == "TARS":
            fc = "FLUX"
            f = np.asarray(d[fc], dtype=float)
        else:
            for cand in ("DET_FLUX", "KSPSAP_FLUX", "SAP_FLUX"):
                if cand in names:
                    fc = cand
                    break
            else:
                raise KeyError("no QLP flux column")
            f = np.asarray(d[fc], dtype=float)
            if sector is not None and ra is not None and dec is not None and "CADENCENO" in names:
                try:
                    import sys
                    qdir = pathlib.Path(__file__).resolve().parents[1] / "claude" / "chat4" / "qlp_clock"
                    if str(qdir) not in sys.path:
                        sys.path.insert(0, str(qdir))
                    from qlp_time import true_time
                    t = true_time(int(sector), np.asarray(d["CADENCENO"], float), float(ra), float(dec))
                except Exception:
                    pass
        q = np.asarray(d["QUALITY"]) if "QUALITY" in names else np.zeros(len(t), dtype=int)
    m = np.isfinite(t) & np.isfinite(f) & (q == 0)
    if prov not in ("SPOC", "TESS-SPOC"):
        m &= f > 0
    t, f = t[m], f[m]
    ii = np.argsort(t)
    return t[ii], f[ii]


def clean_sector(path: pathlib.Path, pair_period_d: float, prov: str = "SPOC",
                 sector: int | None = None, ra: float | None = None,
                 dec: float | None = None):
    """Remove the known eclipse pair and slow trend from one sector.

    Returns dict with binned time, residual flux, validation diagnostics.
    """
    t, f = load_tess(path, prov=prov, sector=sector, ra=ra, dec=dec)
    if len(t) < 500:
        return {"ok": False, "reason": f"only {len(t)} quality-0 points"}
    med = np.median(f)
    if not np.isfinite(med) or med <= 0:
        return {"ok": False, "reason": "bad median flux"}
    f = f / med
    phi = np.mod(t / pair_period_d, 1.0)
    bins = np.minimum((phi * NB_PHASE).astype(int), NB_PHASE - 1)
    prof = np.full(NB_PHASE, np.nan)
    for b in range(NB_PHASE):
        v = f[bins == b]
        if len(v) >= 2:
            prof[b] = np.median(v)
    n_good = int(np.isfinite(prof).sum())
    if n_good < NB_PHASE * 0.5:
        return {"ok": False, "reason": f"phase profile sparse ({n_good}/{NB_PHASE} bins)"}
    # circular interpolation of empty bins for division only
    if n_good < NB_PHASE:
        x = np.arange(NB_PHASE)
        good = np.isfinite(prof)
        xx = np.concatenate([x[good] - NB_PHASE, x[good], x[good] + NB_PHASE])
        yy = np.concatenate([prof[good]] * 3)
        prof = np.interp(x, xx, yy)
    out = np.median(prof)
    prof = prof / out
    mad = 1.4826 * np.median(np.abs(prof - 1.0))
    if not np.isfinite(mad) or mad <= 0:
        mad = 1e-5
    # literal rule: >3 robust sigma below out-of-eclipse median
    bad = prof < (1.0 - 3.0 * mad)
    mask_bins = np.zeros(NB_PHASE, dtype=bool)
    for s, L in circular_runs(bad):
        margin = max(int(round(0.015 * NB_PHASE)), int(round(0.20 * L)))
        ind = (np.arange(s - margin, s + L + margin)) % NB_PHASE
        mask_bins[ind] = True
    good_sample = ~mask_bins[bins]
    res = np.full(len(t), np.nan)
    res[good_sample] = f[good_sample] / prof[bins[good_sample]] - 1.0
    res[~np.isfinite(res)] = np.nan
    frac_kept = float(good_sample.mean())
    # bin to 10 minutes
    idx = np.floor((t - t[0]) / DT_DAY).astype(int)
    df = pd.DataFrame({"idx": idx, "t": t, "r": res}).groupby("idx").agg(
        t=("t", "mean"), r=("r", "mean"), n=("r", "size")
    )
    df = df[np.isfinite(df.r)].reset_index(drop=True)
    if len(df) < 100:
        return {"ok": False, "reason": "fewer than 100 10-min bins after masking"}
    # running median 0.75 d (18 h) on binned light curve
    try:
        s = pd.Series(df.r.to_numpy(), index=pd.to_timedelta(df.t.to_numpy(), unit="D"))
        trend = s.rolling("18h", center=True, min_periods=20).median().to_numpy()
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "reason": f"detrend failed: {exc!r}"}
    y = df.r.to_numpy() - trend
    tt = df.t.to_numpy()
    good = np.isfinite(y)
    if good.sum() < 100:
        return {"ok": False, "reason": "detrending left <100 finite points"}
    sig = 1.4826 * np.median(np.abs(y[good] - np.median(y[good])))
    if not np.isfinite(sig) or sig <= 0:
        return {"ok": False, "reason": "zero/noise-free residual"}
    # only positive outliers (flares) are clipped, never faint dips
    good &= y < 4.0 * sig
    tt, y = tt[good], y[good]
    if len(tt) < 100:
        return {"ok": False, "reason": "too few points after flare clip"}
    return {
        "ok": True,
        "t": tt.astype(float),
        "y": y.astype(float),
        "sigma_point": float(sig),
        "frac_kept": frac_kept,
        "profile_depth": float(1.0 - np.nanmin(prof)),
        "n_bins": int(len(tt)),
        "baseline_d": float(tt.max() - tt.min()),
    }


def sigma_box(tt: np.ndarray, yy: np.ndarray, durs_h=DURS_H) -> np.ndarray:
    """Robust scatter of running box means of each duration in this sector."""
    if len(tt) < 20:
        return np.full(len(durs_h), np.nan)
    cs = np.concatenate([[0.0], np.cumsum(yy)])
    dtmed = float(np.median(np.diff(tt)))
    out = []
    for dh in durs_h:
        dur = dh / 24.0
        right = np.searchsorted(tt, tt + dur, side="right")
        left = np.arange(len(tt))
        counts = right - left
        expected = max(2.0, dur / dtmed)
        use = counts >= max(2.0, 0.4 * expected)
        if use.sum() < 20:
            out.append(np.nan)
            continue
        sums = cs[right[use]] - cs[left[use]]
        means = sums / counts[use]
        s = 1.4826 * np.median(np.abs(means - np.median(means)))
        out.append(float(s) if np.isfinite(s) and s > 0 else np.nan)
    return np.array(out)


def grid_search_sector(tt: np.ndarray, yy: np.ndarray):
    """Per-sector BLS grid and peaks of the red-noise-aware S=depth/sigma_box."""
    T = float(tt.max() - tt.min())
    if T <= 1.0 or len(tt) < 100:
        return None
    fmin, fmax = 1.0 / P_MAX, 1.0 / P_MIN
    # log-frequency grid: fractional step chosen so phase drift over one
    # step across the whole sector is <= 1/4 of the shortest (1 h) box.
    step = (1.0 / 24.0) / (4.0 * T)
    nf = int(np.ceil(np.log(fmax / fmin) / np.log1p(step))) + 1
    freqs = np.geomspace(fmax, fmin, nf)  # high to low frequency
    periods = 1.0 / freqs
    sig = sigma_box(tt, yy)
    if not np.isfinite(sig).any():
        return None
    bls = BoxLeastSquares(tt, yy, np.ones_like(yy))
    res = bls.power(periods, DURS_D, objective="snr")
    # res.duration is chosen among DURS_D; map it to sigma_box
    di = np.argmin(np.abs(res.duration[:, None] - DURS_D[None, :]), axis=1)
    sig_used = sig[di]
    with np.errstate(invalid="ignore", divide="ignore"):
        S = np.where((res.depth > 0) & np.isfinite(sig_used) & (sig_used > 0),
                     res.depth / sig_used, 0.0)
    pk, _ = find_peaks(S, height=SINGLE_PEAK, distance=2)
    peaks = []
    for i in pk:
        peaks.append({
            "freq": float(freqs[i]),
            "period_d": float(periods[i]),
            "S": float(S[i]),
            "depth": float(res.depth[i]),
            "duration_d": float(res.duration[i]),
            "t0": float(res.transit_time[i]),
        })
    return {
        "T": T,
        "dfreq_rel": step,
        "peaks": sorted(peaks, key=lambda p: -p["S"]),
        "sig": sig,
        "bls": bls,
        "tt": tt,
        "yy": yy,
    }


def count_dips_at_phase(t: np.ndarray, y: np.ndarray, P: float, t0: float,
                        dur: float, sig: float) -> int:
    """Count predicted dips at t0+kP with a local box S>=4 and positive depth."""
    if not np.isfinite(P) or P <= 0 or not np.isfinite(t0) or not np.isfinite(sig) or sig <= 0:
        return 0
    kmin = int(np.ceil((t.min() - t0) / P))
    kmax = int(np.floor((t.max() - t0) / P))
    if kmax < kmin:
        return 0
    dtmed = float(np.median(np.diff(t))) if len(t) > 1 else DT_DAY
    expected = max(2.0, 0.4 * (dur / dtmed))
    n = 0
    for k in range(kmin, kmax + 1):
        tk = t0 + k * P
        sel = np.abs(t - tk) <= 0.5 * dur
        if sel.sum() < expected:
            continue
        # y is relative-flux residual: eclipses are negative, so the dip
        # depth is minus the mean box flux.
        dep = -float(np.mean(y[sel]))
        if dep > 0 and dep / sig >= S_DIP:
            n += 1
    return n


def cluster_peaks(peaks: list[dict]) -> list[dict]:
    """Group per-sector peaks in frequency; keep best peak per sector."""
    rem = list(peaks)
    out = []
    while rem:
        seed = max(rem, key=lambda p: p["S"])
        # main rule: periods agree to |dP|/P <= 0.2% (|df|/f <= 0.002)
        grp = [p for p in rem if abs(p["freq"] - seed["freq"]) / seed["freq"] <= 0.002]
        rem = [p for p in rem if not (abs(p["freq"] - seed["freq"]) / seed["freq"] <= 0.002)]
        best = {}
        for p in grp:
            s = p["sector"]
            if s not in best or p["S"] > best[s]["S"]:
                best[s] = p
        g = list(best.values())
        S = np.array([p["S"] for p in g])
        f = np.array([p["freq"] for p in g])
        w = S ** 2
        out.append({
            "freq": float(np.sum(w * f) / np.sum(w)),
            "period_d": float(1.0 / (np.sum(w * f) / np.sum(w))),
            "S_joint": float(np.sqrt(np.sum(S ** 2))),
            "members": g,
        })
    return sorted(out, key=lambda c: -c["S_joint"])


def evaluate_cluster(cluster: dict, secdata: dict[int, dict], pair_period: float):
    """Apply the frozen dips/halves tests using each kept sector's own peak."""
    mem = cluster["members"]
    rows = []
    for p in mem:
        sd = secdata[p["sector"]]
        # sigma for the duration actually used
        sig = sd["sig"]
        di = int(np.argmin(np.abs(DURS_D - p["duration_d"])))
        # Use the sector peak's own stored sigma in S already; for dip count use matching
        s_dur = float(sig[di]) if np.isfinite(sig[di]) and sig[di] > 0 else np.nan
        nd = count_dips_at_phase(sd["tt"], sd["yy"], p["period_d"], p["t0"],
                                 p["duration_d"], s_dur)
        rows.append({**p, "S": p["S"], "n_dips": nd, "t_mid": sd.get("t_mid", 0.0)})
    n_dips = int(sum(r["n_dips"] for r in rows))
    n_pos = len(rows)
    # split kept sectors by time into two roughly equal halves
    order = sorted(rows, key=lambda r: r.get("t_mid", 0.0))
    half = (len(order) + 1) // 2
    first, second = order[:half], order[half:]
    def half_stat(part):
        if not part:
            return 0.0, np.nan
        ss = float(np.sqrt(sum(r["S"] ** 2 for r in part)))
        dd = float(np.median([r["depth"] for r in part]))
        return ss, dd
    S1, d1 = half_stat(first)
    S2, d2 = half_stat(second)
    depth_ratio = (max(d1, d2) / min(d1, d2)) if (np.isfinite(d1) and np.isfinite(d2) and d1 > 0 and d2 > 0) else np.inf
    fails = []
    if cluster["S_joint"] < S_CAND:
        fails.append("joint_S<10")
    if n_pos < 2:
        fails.append("fewer_than_2_sectors")
    if n_dips < 3:
        fails.append("fewer_than_3_dips")
    if S1 < S_DIP or S2 < S_DIP:
        fails.append("half_S<4")
    if not (0.5 <= depth_ratio <= 2.0):
        fails.append("half_depth_ratio")
    P = cluster["period_d"]
    for n in range(1, 7):
        if abs(P - pair_period / n) / P <= 0.005 or abs(P - n * pair_period) / P <= 0.005:
            fails.append(f"pair_harmonic_{n}")
            break
    for n in range(1, 7):
        if abs(P - 13.7 / n) / P <= 0.01:
            fails.append(f"tess_13.7_harmonic_{n}")
            break
    return {
        **{k: v for k, v in cluster.items() if k != "members"},
        "members": rows,
        "n_sectors_kept": n_pos,
        "n_dips": n_dips,
        "S_first": S1,
        "S_second": S2,
        "depth_first": d1,
        "depth_second": d2,
        "depth_ratio": depth_ratio,
        "fails": fails,
        "pass": len(fails) == 0,
    }


def broad_families(peaks: list[dict], t_typ: float) -> list[dict]:
    """Greedy broad families of per-sector peaks (width ~ 1/T_sector).

    These are seeds for the phase-coherent global search, not candidates.
    """
    tol = 1.0 / max(t_typ, 5.0)
    rem = list(peaks)
    out = []
    while rem:
        seed = max(rem, key=lambda p: p["S"])
        grp = [p for p in rem if abs(p["freq"] - seed["freq"]) <= tol]
        rem = [p for p in rem if not (abs(p["freq"] - seed["freq"]) <= tol)]
        best = {}
        for p in grp:
            s = p["sector"]
            if s not in best or p["S"] > best[s]["S"]:
                best[s] = p
        g = list(best.values())
        S = np.array([p["S"] for p in g])
        out.append({
            "S_local": float(np.sqrt(np.sum(S ** 2))),
            "members": g,
            "f_lo": float(min(p["freq"] for p in g)),
            "f_hi": float(max(p["freq"] for p in g)),
            "freq_mean": float(np.sum(S ** 2 * np.array([p["freq"] for p in g])) / np.sum(S ** 2)),
        })
    return sorted(out, key=lambda x: -x["S_local"])


def phase_locked_stats(period: float, t0: float, dur: float,
                       secdata: dict[int, dict]):
    """Measure the phase-locked box depths at t0 + kP in every usable sector.

    Uses each sector's own red-noise sigma_box for this duration.
    Returns per-sector rows, individual dips and the combined Z statistics.
    """
    rows = []
    dips = []
    for sector, sd in sorted(secdata.items()):
        t, y = sd["tt"], sd["yy"]
        di = int(np.argmin(np.abs(DURS_D - dur)))
        sig = float(sd["sig"][di]) if np.isfinite(sd["sig"][di]) else np.nan
        if not np.isfinite(sig) or sig <= 0:
            rows.append({"sector": sector, "t_mid": sd["t_mid"], "n_valid": 0,
                         "Z": 0.0, "mean_depth": np.nan})
            continue
        dtmed = float(np.median(np.diff(t))) if len(t) > 1 else DT_DAY
        expected = max(2.0, 0.4 * (dur / dtmed))
        kmin = int(np.ceil((t.min() - t0) / period))
        kmax = int(np.floor((t.max() - t0) / period))
        n_valid = 0
        ssum = 0.0
        dep_sum = 0.0
        for k in range(kmin, kmax + 1):
            tk = t0 + k * period
            sel = np.abs(t - tk) <= 0.5 * dur
            if sel.sum() < expected:
                continue
            dep = -float(np.mean(y[sel]))
            s = dep / sig
            n_valid += 1
            ssum += s
            dep_sum += dep
            dips.append({"sector": sector, "time": float(tk), "depth": dep,
                         "S": float(s), "valid": True})
        if n_valid:
            z = ssum / np.sqrt(n_valid)
            mean_depth = dep_sum / n_valid
        else:
            z = 0.0
            mean_depth = np.nan
        rows.append({"sector": sector, "t_mid": sd["t_mid"], "n_valid": n_valid,
                     "Z": float(z), "mean_depth": float(mean_depth),
                     "sigma_box_dur": sig})
    n_good = sum(1 for d in dips if d["S"] >= S_DIP and d["depth"] > 0)
    good_sectors = sorted({d["sector"] for d in dips if d["S"] >= S_DIP and d["depth"] > 0})
    total_valid = sum(r["n_valid"] for r in rows)
    Z_total = float(sum(r["Z"] * np.sqrt(r["n_valid"]) for r in rows) / np.sqrt(total_valid)) if total_valid else 0.0
    # split sectors into time halves by median time
    order = sorted(rows, key=lambda r: r["t_mid"])
    half = (len(order) + 1) // 2
    first, second = order[:half], order[half:]
    def zhalf(part):
        nv = sum(r["n_valid"] for r in part)
        if nv == 0:
            return 0.0, np.nan
        z = sum(r["Z"] * np.sqrt(r["n_valid"]) for r in part) / np.sqrt(nv)
        # depth-weighted mean of valid dips in these sectors
        dd = []
        for r in part:
            if r["n_valid"] and np.isfinite(r["mean_depth"]):
                dd.extend([r["mean_depth"]] * r["n_valid"])
        md = float(np.mean(dd)) if dd else np.nan
        return float(z), md
    Z1, d1 = zhalf(first)
    Z2, d2 = zhalf(second)
    return {
        "sectors": rows, "dips": dips,
        "Z_total": Z_total, "n_dips_good": int(n_good),
        "good_sectors": good_sectors, "n_good_sectors": len(good_sectors),
        "n_valid_dips": int(total_valid),
        "Z_first": Z1, "Z_second": Z2,
        "mean_depth_first": d1, "mean_depth_second": d2,
        "n_first_valid": int(sum(r["n_valid"] for r in first)),
        "n_second_valid": int(sum(r["n_valid"] for r in second)),
    }


def global_refine_family(family: dict, secdata: dict[int, dict],
                         all_t: np.ndarray, all_y: np.ndarray,
                         dy_all: np.ndarray, sig_global: np.ndarray | None,
                         T_total: float):
    """Fine global BLS around one broad family; return best global trial."""
    from astropy.timeseries import BoxLeastSquares
    span = family["f_hi"] - family["f_lo"]
    margin = max(0.003, 0.3 * span)
    f_lo = max(1.0 / P_MAX, family["f_lo"] - margin)
    f_hi = min(1.0 / P_MIN, family["f_hi"] + margin)
    if f_hi <= f_lo:
        return None
    # fractional grid step as in addendum 2, now for the total baseline
    step = (1.0 / 24.0) / (4.0 * max(T_total, 1.0))
    nf = int(np.ceil(np.log(f_hi / f_lo) / np.log1p(step))) + 1
    # cap absurd grids: widen step only if >300k frequencies (never expected for 1-15 d)
    if nf > 300000:
        step = np.expm1(np.log(f_hi / f_lo) / 300000.0)
        nf = 300001
    freqs = np.geomspace(f_hi, f_lo, nf)
    periods = 1.0 / freqs
    bls = BoxLeastSquares(all_t, all_y, dy_all)
    res = bls.power(periods, DURS_D, objective="snr")
    # Evaluate the highest local maxima (separated by at least 2/T_total in
    # frequency) with the phase-locked red-noise statistic and keep the best Z.
    order = np.argsort(res.power)[::-1]
    chosen = []
    sep = 2.0 / max(T_total, 1.0)
    for idx in order:
        f = float(freqs[idx])
        if all(abs(f - ff) > sep for ff, _ in chosen):
            chosen.append((f, int(idx)))
            if len(chosen) >= 8:
                break
    best = None
    for _, i in chosen:
        P = float(periods[i])
        trial = {
            "P": P, "freq": float(freqs[i]), "t0": float(res.transit_time[i]),
            "dur": float(res.duration[i]), "depth_bls": float(res.depth[i]),
            "S_global_bls": float(res.power[i]), "nfreq": int(nf),
            "f_lo": float(f_lo), "f_hi": float(f_hi),
        }
        st = phase_locked_stats(P, trial["t0"], trial["dur"], secdata)
        trial["phase"] = st
        trial["Z_total"] = st["Z_total"]
        trial["n_dips_good"] = st["n_dips_good"]
        trial["n_good_sectors"] = st["n_good_sectors"]
        if best is None or st["Z_total"] > best["Z_total"]:
            best = trial
    trial = best
    st = trial["phase"]
    fails = []
    if st["Z_total"] < S_CAND:
        fails.append("Z_total<10")
    if st["n_good_sectors"] < 2:
        fails.append("fewer_than_2_sectors")
    if st["n_dips_good"] < 3:
        fails.append("fewer_than_3_dips")
    if st["Z_first"] < S_DIP or st["Z_second"] < S_DIP:
        fails.append("half_Z<4")
    d1, d2 = st["mean_depth_first"], st["mean_depth_second"]
    ratio = (max(d1, d2) / min(d1, d2)) if (np.isfinite(d1) and np.isfinite(d2) and d1 > 0 and d2 > 0) else np.inf
    if not (0.5 <= ratio <= 2.0):
        fails.append("half_depth_ratio")
    # period rules are checked in the caller (needs pair period)
    trial["depth_ratio"] = ratio
    trial["fails"] = fails
    trial["pass_noperiod"] = len(fails) == 0
    return trial


def period_exclusion_fails(P: float, pair_period: float) -> list[str]:
    fails = []
    for n in range(1, 7):
        if abs(P - pair_period / n) / P <= 0.005 or abs(P - n * pair_period) / P <= 0.005:
            fails.append(f"pair_harmonic_{n}")
            break
    for n in range(1, 7):
        if abs(P - 13.7 / n) / P <= 0.01:
            fails.append(f"tess_13.7_harmonic_{n}")
            break
    return fails
