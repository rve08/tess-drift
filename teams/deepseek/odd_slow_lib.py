"""68-ds-a: light-curve loading and fold/box statistics for the odd slow eclipsers."""
from __future__ import annotations

import glob
import pathlib
import re
import sys

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
LC = OUT / "lc"
WIDTHS = [1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64]
QLP_TIME_DIR = str(TEAM.parent / "claude" / "chat4" / "qlp_clock")


def robust_sigma(y):
    med = np.median(y)
    return 1.4826 * np.median(np.abs(y - med))


def _sector_from_name(name):
    m = re.search(r"[-_]s(\d{4,})[-_]", name)
    return int(m.group(1)) if m else 0


def load_star(tic, ra=None, dec=None, verbose=False):
    files = sorted(glob.glob(str(LC / str(int(tic)) / "*.fits")))
    T, Y, SEC, PROV = [], [], [], []
    if not files:
        return None
    from astropy.io import fits
    if QLP_TIME_DIR not in sys.path:
        sys.path.insert(0, QLP_TIME_DIR)
    for f in files:
        name = pathlib.Path(f).name
        try:
            with fits.open(f, memmap=False) as h:
                d = h[1].data
                names = d.columns.names
                q = np.asarray(d["QUALITY"]).astype(int)
                t = np.asarray(d["TIME"], float)
                isqlp = "qlp" in name.lower()
                isspoc = "tess-spoc" in name.lower()
                if isqlp:
                    fc = next((c for c in ("DET_FLUX", "KSPSAP_FLUX", "SAP_FLUX") if c in names), None)
                    flux = np.asarray(d[fc], float) if fc else None
                    sec = _sector_from_name(name)
                    if "CADENCENO" in names and ra is not None and dec is not None:
                        try:
                            from qlp_time import true_time
                            tt = true_time(sec, np.asarray(d["CADENCENO"], float), float(ra), float(dec))
                            ok = np.isfinite(tt)
                            if ok.sum() > 0.5 * len(tt):
                                t = tt
                        except Exception:
                            pass
                    prov = "QLP"
                else:
                    flux = np.asarray(d["PDCSAP_FLUX"], float) if "PDCSAP_FLUX" in names else None
                    if flux is None and "SAP_FLUX" in names:
                        flux = np.asarray(d["SAP_FLUX"], float)
                    prov = "SPOC" if not isspoc else "TESS-SPOC"
                    sec = _sector_from_name(name)
            if flux is None:
                continue
            good = (q == 0) & np.isfinite(t) & np.isfinite(flux) & (flux > 0)
            if good.sum() < 50:
                continue
            t = t[good]
            flux = flux[good]
            med = np.median(flux)
            if med <= 0:
                continue
            y = flux / med - 1.0
            sig = robust_sigma(y)
            if not np.isfinite(sig) or sig <= 0:
                continue
            keep = y < max(0.05, 8 * sig)
            T.append(t[keep]); Y.append(y[keep])
            SEC.append(np.full(keep.sum(), sec)); PROV.append(np.full(keep.sum(), prov))
        except Exception as exc:  # noqa: BLE001
            if verbose:
                print("skip", f, repr(exc)[:100], flush=True)
            continue
    if not T:
        return None
    t = np.concatenate(T); y = np.concatenate(Y)
    order = np.argsort(t)
    return {"t": t[order], "y": y[order], "sec": np.concatenate(SEC)[order],
            "prov": np.concatenate(PROV)[order], "files": files}


def dip_full(t, y, sec, P, nbins=200, widths=WIDTHS, kdata=None):
    """Best box dip at period P plus cycle/sector counts of its window."""
    out = dict(z=0.0, depth=0.0, phase=0.0, width=0, nwin=0, ncyc=0, nsec=0, sigma=0.0)
    if not np.isfinite(P) or P <= 0 or len(t) < 50:
        return out
    ph = (t / P) % 1.0
    idx = np.minimum((ph * nbins).astype(int), nbins - 1)
    s = np.bincount(idx, weights=y, minlength=nbins)
    n = np.bincount(idx, minlength=nbins)
    sg = robust_sigma(y)
    out["sigma"] = float(sg)
    if not np.isfinite(sg) or sg <= 0:
        return out
    best = None
    for w in widths:
        ww = min(w, nbins // 2)
        ss = np.r_[s, s[:ww]]
        nn = np.r_[n, n[:ww]]
        cs = np.r_[0, np.cumsum(ss)]
        cn = np.r_[0, np.cumsum(nn)]
        sy = cs[ww:ww + nbins] - cs[:nbins]
        ns = cn[ww:ww + nbins] - cn[:nbins]
        z = np.where(ns > 0, -sy / (sg * np.sqrt(np.maximum(ns, 1))), -1.0)
        i = int(np.argmax(z))
        if best is None or z[i] > best[0]:
            best = (float(z[i]), float(-sy[i] / ns[i]), float((i + ww / 2.0) % nbins / nbins),
                    int(ww))
    z, depth, phase, width = best
    dphi = (ph - phase + 0.5) % 1.0 - 0.5
    inw = np.abs(dphi) < max(width, 1) / nbins / 2.0
    out.update(z=z, depth=depth, phase=phase, width=width, nwin=int(inw.sum()),
               ncyc=int(len(np.unique(np.floor(t[inw] / P)))) if inw.any() else 0,
               nsec=int(len(np.unique(sec[inw]))) if inw.any() else 0)
    return out


def anchored_box(t, y, P, phase0, nbins=200, widths=WIDTHS, sigma=None, sign=1.0,
                 want_cycles=False):
    """Box statistic centred on a fixed phase. sign=+1 for dips, -1 for brightenings.

    Returns best (z, amplitude, n, ncyc, nsec, width_bins) where z has the sign convention
    amplitude = -mean for dips / +mean for brightenings.
    """
    if sigma is None:
        sigma = robust_sigma(y)
    if not np.isfinite(sigma) or sigma <= 0 or len(t) < 50:
        return dict(z=0.0, amp=0.0, n=0, ncyc=0, nsec=0, width=0)
    ph = (t / P) % 1.0
    dphi = (ph - phase0 + 0.5) % 1.0 - 0.5
    best = None
    for w in widths:
        ww = min(w, nbins // 2)
        m = np.abs(dphi) < ww / nbins / 2.0
        nl = int(m.sum())
        if nl < 10:
            continue
        mean = float(y[m].mean())
        amp = -mean * sign
        z = amp * np.sqrt(nl) / sigma
        if best is None or z > best[0]:
            best = (z, amp, nl, ww, m)
    if best is None:
        return dict(z=0.0, amp=0.0, n=0, ncyc=0, nsec=0, width=0)
    z, amp, nl, ww, m = best
    cyc = int(len(np.unique(np.floor(t[m] / P)))) if want_cycles else 0
    return dict(z=float(z), amp=float(amp), n=nl, ncyc=cyc, width=int(ww))


def per_cycle_depths(t, y, P, phase, width_bins, nbins=200, sigma=None):
    """Depth, error and n in the fixed phase window, split by orbit cycle."""
    if sigma is None:
        sigma = robust_sigma(y)
    ph = (t / P) % 1.0
    dphi = (ph - phase + 0.5) % 1.0 - 0.5
    m = np.abs(dphi) < max(width_bins, 1) / nbins / 2.0
    rows = []
    if m.sum() == 0:
        return pd.DataFrame(rows)
    cyc = np.floor(t[m] / P).astype("int64")
    for c in np.unique(cyc):
        yy = y[m][cyc == c]
        n = len(yy)
        rows.append(dict(cycle=int(c), n=n, depth=float(-yy.mean()),
                         err=float(sigma / np.sqrt(n)) if n > 0 else np.nan,
                         z=float(-yy.mean() * np.sqrt(n) / sigma) if sigma > 0 else np.nan))
    return pd.DataFrame(rows)


def conjunctions_phase(period, tperi_btjd, e, omega_deg):
    """Phases (0..1) of the two conjunctions theta+omega=90,270 deg."""
    out = []
    e = float(np.clip(e, 0.0, 0.999))
    for s in (1.0, -1.0):
        th = np.deg2rad(s * 90.0 - omega_deg)
        E = 2.0 * np.arctan2(np.sqrt(1 - e) * np.sin(th / 2), np.sqrt(1 + e) * np.cos(th / 2))
        M = E - e * np.sin(E)
        phase_from_peri = M / (2 * np.pi)
        phase = (tperi_btjd / period + phase_from_peri) % 1.0
        out.append(float(phase))
    return out
