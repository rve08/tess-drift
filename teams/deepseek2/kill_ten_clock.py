"""37-ds2-b-kill-ten: own eclipse-clock test from TESS and Gaia epoch brightness.

Model (pre-registered): a Fourier series at the inner pair period, with a small
phase modulation delta(t) = a*cos(2*pi*t/Pout) + b*sin(...).  Linearising the
Fourier curve gives two extra columns -F'(phi)*cos and -F'(phi)*sin, whose
least-squares chi2 reduction is the statistic.  The same full period search
(300-6000 d) is repeated for each of 500 residual permutations (fake clocks),
with the same amplitude and sign freedom.
"""
from __future__ import annotations

import glob
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "kill_ten"
sys.path.insert(0, str(TEAM.parent / "claude" / "chat4" / "qlp_clock"))
from qlp_time import true_time  # noqa: E402

BAD = {14, 15, 80, 85, 99, 100, 101, 102, 103, 104}
PINS = {"51172131": 0.354397, "272082148": 0.264103, "263306118": 0.393021,
        "450338244": 0.247140, "63219967": 0.280624, "383190695": 0.259167,
        "419472072": 0.442189, "24077360": 0.358835, "288549085": 0.392880,
        "243569925": 0.534202, "26271720": 0.333880}
ORDER = ["51172131", "272082148", "263306118", "450338244", "63219967",
         "383190695", "419472072", "24077360", "288549085", "243569925", "26271720"]
TESS_H = 10
GAIA_H = 6
P_MIN, P_MAX = 300.0, 6000.0


def tess_arrays(tic):
    prod = CACHE / f"tess_{tic}_products.csv"
    prod = pd.read_csv(prod, dtype={"target_name": str})
    ra = float(prod.s_ra.iloc[0]); dec = float(prod.s_dec.iloc[0])
    ts, ys, ss = [], [], []
    for f in sorted(glob.glob(str(CACHE / "tess" / tic / "*qlp*.fits"))):
        h = fits.open(f)
        x = h[1].data
        sec = int(h[0].header["SECTOR"])
        nam = x.columns.names
        col = None
        for c in ("PDCSAP_FLUX", "DET_FLUX", "KSPSAP_FLUX", "SAP_FLUX"):
            if c in nam:
                col = c
                break
        if col is None:
            h.close(); continue
        t = np.array(x["TIME"], float)
        if sec in BAD and "CADENCENO" in nam:
            c = np.array(x["CADENCENO"], float)
            t = np.asarray(true_time(sec, c, ra, dec), float)
        q = np.array(x["QUALITY"], int)
        y = np.array(x[col], float)
        m = np.isfinite(t) & np.isfinite(y) & ((q & ~4096) == 0)
        if m.sum() < 100:
            h.close(); continue
        yy = y[m] / np.median(y[m]) - 1.0
        # obvious photometry outliers (e.g. QLP sector 50 of TIC 450338244 has
        # flux up to 5.8e10): drop anything outside +-50% of the median before
        # fitting.  This is applied identically to real data and all fakes.
        ok = np.abs(yy) < 0.5
        ts.append(t[m][ok]); ys.append(yy[ok]); ss.append(np.full(ok.sum(), sec))
        h.close()
    return np.concatenate(ts), np.concatenate(ys), np.concatenate(ss)


def gaia_arrays(tic):
    d = pd.read_csv(CACHE / f"{tic}_PHOTOMETRY.csv")
    d = d[np.isfinite(d.g_obs_time) & np.isfinite(d.g_flux)].copy()
    t = d.g_obs_time.to_numpy(float)
    y = d.g_flux.to_numpy(float)
    y = y / np.median(y) - 1.0
    e = d.g_flux_error.to_numpy(float) / np.median(d.g_flux)
    return t, y, e


def fdesign(t, P, H, groups=None):
    ph = (t / P) % 1.0
    cols = []
    names = []
    for k in range(1, H + 1):
        cols += [np.cos(2 * np.pi * k * ph), np.sin(2 * np.pi * k * ph)]
        names += [f"c{k}", f"s{k}"]
    if groups is not None:
        for g in np.unique(groups):
            cols.append((groups == g).astype(float)); names.append(f"g_{g}")
    X = np.column_stack(cols)
    return X, ph


def deriv_fourier(t, P, H, coef):
    """d F / d phase for F = sum c_k cos(k phi) + s_k sin(k phi)."""
    ph = (t / P) % 1.0
    out = np.zeros(len(t))
    for k in range(1, H + 1):
        c = coef[2 * (k - 1)]; s = coef[2 * (k - 1) + 1]
        out += 2 * np.pi * k * (-c * np.sin(2 * np.pi * k * ph) + s * np.cos(2 * np.pi * k * ph))
    return out


def qr_orth(X):
    Q, _ = np.linalg.qr(X)
    return Q


def scan_gain(t, resid, s, Q, periods):
    """resid is already orthogonal to Q (possibly not exactly); s = -F'(phi). Return dchi2 per P."""
    out = np.empty(len(periods))
    for i, p in enumerate(periods):
        c = np.cos(2 * np.pi * t / p); sn = np.sin(2 * np.pi * t / p)
        G = np.column_stack([s * c, s * sn])
        G = G - Q @ (Q.T @ G)
        # least squares on residual
        coef, *_ = np.linalg.lstsq(G, resid, rcond=None)
        rr = resid - G @ coef
        out[i] = float(resid @ resid - rr @ rr)
    return out


def periods_for(span):
    fmin, fmax = 1 / P_MAX, 1 / P_MIN
    df = 1.0 / (8.0 * span)
    nf = int(np.ceil((fmax - fmin) / df)) + 1
    fs = fmin + np.arange(nf) * df
    return 1.0 / fs


def scan_best(t, resid, s, Q, span, nfine=41):
    """Grid (df=1/(8 span)) plus the same local refinement for every scan."""
    ps = periods_for(span)
    g = scan_gain(t, resid, s, Q, ps)
    i = int(np.argmax(g))
    best = float(g[i]); bestP = float(ps[i])
    df = 1.0 / (8.0 * span)
    f0 = 1.0 / bestP
    fine = 1.0 / np.linspace(f0 - df, f0 + df, nfine)
    gf = scan_gain(t, resid, s, Q, fine)
    j = int(np.argmax(gf))
    if gf[j] > best:
        best = float(gf[j]); bestP = float(fine[j])
    return best, bestP


def base_design(t, y, P, H, groups, niter=1):
    """Fourier curve + one linear phase-drift column (-F' * (t - t0)), iterated.

    A linear phase drift is what a small error in the inner period produces;
    it must be in the baseline, otherwise a long-period wave just fits that drift.
    """
    t0 = t.mean()
    X, ph = fdesign(t, P, H, groups)
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    s = -deriv_fourier(t, P, H, coef[:2 * H])
    Xb = np.column_stack([X, s * (t - t0)])
    for _ in range(niter):
        cb, *_ = np.linalg.lstsq(Xb, y, rcond=None)
        s = -deriv_fourier(t, P, H, cb[:2 * H])
        Xb = np.column_stack([X, s * (t - t0)])
    cb, *_ = np.linalg.lstsq(Xb, y, rcond=None)
    resid = y - Xb @ cb
    return Xb, cb, s, resid


def analyse_stream(t, y, P, H, groups=None, nshuf=500, seed=0, label=""):
    t = np.asarray(t, float); y = np.asarray(y, float)
    if groups is None:
        groups = np.zeros(len(t), int)
    for g in np.unique(groups):
        m = groups == g
        y[m] -= np.median(y[m])
    Xb, cb, s, resid = base_design(t, y, P, H, groups)
    mad = 1.4826 * np.median(np.abs(resid - np.median(resid)))
    keep = np.abs(resid) < 5 * max(mad, 1e-6)
    if keep.sum() < 0.8 * len(t):
        keep = np.ones(len(t), bool)
    t, y, groups = t[keep], y[keep], groups[keep]
    Xb, cb, s, resid = base_design(t, y, P, H, groups)
    Q = qr_orth(Xb)
    span = float(t.max() - t.min())
    periods = periods_for(span)
    obs_gain, best_P = scan_best(t, resid, s, Q, span)
    # amplitude at best period (linear fit)
    c = np.cos(2 * np.pi * t / best_P); sn = np.sin(2 * np.pi * t / best_P)
    G = np.column_stack([s * c, s * sn]); G = G - Q @ (Q.T @ G)
    coef2, *_ = np.linalg.lstsq(G, resid, rcond=None)
    amp_phase = float(np.hypot(*coef2))
    amp_sec = amp_phase * P * 86400.0
    dof = len(t) - Xb.shape[1] - 2
    chi2red = float((resid @ resid) / max(dof, 1))
    try:
        cov = np.linalg.pinv(G.T @ G) * chi2red
        amp_err_phase = float(np.sqrt(max(
            (coef2[0] ** 2 * cov[0, 0] + coef2[1] ** 2 * cov[1, 1] + 2 * coef2[0] * coef2[1] * cov[0, 1])
            / max(amp_phase ** 2, 1e-30), 0.0)))
    except Exception:
        amp_err_phase = np.nan
    # 500 fake clocks: permute residuals, refit baseline + derivative, rescan
    rng = np.random.default_rng(seed)
    fake_gain = np.empty(nshuf)
    for k in range(nshuf):
        yf = Xb @ cb + resid[rng.permutation(len(resid))]
        Xbf, cbf, sf_, rf = base_design(t, yf, P, H, groups)
        Qf = qr_orth(Xbf)
        gf, _ = scan_best(t, rf, sf_, Qf, span)
        fake_gain[k] = gf
    p = (1 + int((fake_gain >= obs_gain - 1e-9).sum())) / (1 + nshuf)
    return dict(label=label, n=int(len(t)), n_used=int(len(t)), span=span,
                H=H, n_periods=int(len(periods)), best_P=best_P, gain=obs_gain,
                amp_phase=amp_phase, amp_sec=amp_sec, amp_sec_err=float(amp_err_phase * P * 86400),
                chi2red=chi2red, p=p, nshuf=nshuf,
                fake_med=float(np.median(fake_gain)), fake_p95=float(np.percentile(fake_gain, 95)),
                fake_max=float(np.max(fake_gain)), nfake_ge=int((fake_gain >= obs_gain - 1e-9).sum()))


def run_star(tic, nshuf=500, which=("tess", "gaia")):
    P = PINS[tic]
    out = {"tic": tic, "P_in": P}
    if "tess" in which:
        try:
            t, y, s = tess_arrays(tic)
            print(tic, "TESS points", len(t), "sectors", sorted(set(s.astype(int))), flush=True)
            st = time.time()
            out["tess"] = analyse_stream(t, y, P, TESS_H, groups=s, nshuf=nshuf,
                                         seed=20261226 + int(tic), label="tess")
            out["tess"]["elapsed"] = round(time.time() - st, 1)
            print("  tess", {k: out["tess"][k] for k in ("n", "best_P", "gain", "amp_sec", "p", "chi2red")}, flush=True)
        except Exception as e:
            import traceback; traceback.print_exc()
            out["tess"] = {"error": repr(e)[:300]}
    if "gaia" in which:
        try:
            t, y, e = gaia_arrays(tic)
            print(tic, "Gaia points", len(t), flush=True)
            st = time.time()
            out["gaia"] = analyse_stream(t, y, P, GAIA_H, groups=None, nshuf=nshuf,
                                         seed=20261226 + int(tic) + 1000, label="gaia")
            out["gaia"]["elapsed"] = round(time.time() - st, 1)
            print("  gaia", {k: out["gaia"][k] for k in ("n", "best_P", "gain", "amp_sec", "p", "chi2red")}, flush=True)
        except Exception as e:
            import traceback; traceback.print_exc()
            out["gaia"] = {"error": repr(e)[:300]}
    return out


if __name__ == "__main__":
    nshuf = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    only = sys.argv[2:] if len(sys.argv) > 2 else ORDER
    outfile = TEAM / "kill_ten_clock.json"
    results = json.loads(outfile.read_text()) if outfile.exists() else {}
    for tic in only:
        if tic in results and nshuf >= 500 and results[tic].get("tess", {}).get("nshuf") == 500:
            print("already done", tic, flush=True); continue
        res = run_star(tic, nshuf=nshuf)
        results[tic] = res
        outfile.write_text(json.dumps(results, indent=1, default=float))
        print("saved", outfile.name, tic, flush=True)
