"""65-ds-a: TESS light-curve loading and the phase-fold dip statistics."""
from __future__ import annotations

import glob
import pathlib
import re
import sys

import numpy as np

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps"
LC = OUT / "lc"
WIDTHS = [1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64]
QLP_TIME_DIR = str(TEAM.parent / "claude" / "chat4" / "qlp_clock")


def robust_sigma(y):
    med = np.median(y)
    return 1.4826 * np.median(np.abs(y - med))


def dip_stat(t, y, P, nbins=200, widths=WIDTHS):
    """Best box-dip over phase bins. Returns (z, depth, phase, width_bins)."""
    if not np.isfinite(P) or P <= 0 or len(t) < 50:
        return 0.0, 0.0, 0.0, 0
    idx = np.minimum((((t / P) % 1.0) * nbins).astype(int), nbins - 1)
    s = np.bincount(idx, weights=y, minlength=nbins)
    n = np.bincount(idx, minlength=nbins)
    sg = robust_sigma(y)
    if not np.isfinite(sg) or sg <= 0:
        return 0.0, 0.0, 0.0, 0
    best = (0.0, 0.0, 0.0, 0)
    for w in widths:
        ww = min(w, nbins // 2)
        ss = np.r_[s, s[:ww]]
        nn = np.r_[n, n[:ww]]
        cs = np.r_[0, np.cumsum(ss)]
        cn = np.r_[0, np.cumsum(nn)]
        sy = cs[ww:ww + nbins] - cs[:nbins]
        ns = cn[ww:ww + nbins] - cn[:nbins]
        ok = ns > 0
        z = np.where(ok, -sy / (sg * np.sqrt(np.maximum(ns, 1))), -1.0)
        i = int(np.argmax(z))
        if z[i] > best[0]:
            best = (float(z[i]), float(-sy[i] / ns[i]), float((i + ww / 2.0) % nbins / nbins), int(ww))
    return best


def _sector_from_name(name):
    m = re.search(r"[-_]s(\d{4,})[-_]", name)
    return int(m.group(1)) if m else 0


def dip_full(t, y, sec, P, nbins=200, widths=WIDTHS):
    """Box-dip plus the number of distinct cycles/sectors contributing to the best window."""
    if not np.isfinite(P) or P <= 0 or len(t) < 50:
        return dict(z=0.0, depth=0.0, phase=0.0, width=0, nwin=0, ncyc=0, nsec=0,
                    z2=0.0, depth2=0.0, phase2=0.0)
    idx = np.minimum((((t / P) % 1.0) * nbins).astype(int), nbins - 1)
    s = np.bincount(idx, weights=y, minlength=nbins)
    n = np.bincount(idx, minlength=nbins)
    sg = robust_sigma(y)
    if not np.isfinite(sg) or sg <= 0:
        return dict(z=0.0, depth=0.0, phase=0.0, width=0, nwin=0, ncyc=0, nsec=0,
                    z2=0.0, depth2=0.0, phase2=0.0)
    best = dict(z=0.0, depth=0.0, phase=0.0, width=0)
    for w in widths:
        ww = min(w, nbins // 2)
        ss = np.r_[s, s[:ww]]
        nn = np.r_[n, n[:ww]]
        cs = np.r_[0, np.cumsum(ss)]
        cn = np.r_[0, np.cumsum(nn)]
        sy = cs[ww:ww + nbins] - cs[:nbins]
        ns = cn[ww:ww + nbins] - cn[:nbins]
        ok = ns > 0
        z = np.where(ok, -sy / (sg * np.sqrt(np.maximum(ns, 1))), -1.0)
        i = int(np.argmax(z))
        if z[i] > best["z"]:
            best = dict(z=float(z[i]), depth=float(-sy[i] / ns[i]),
                        phase=float((i + ww / 2.0) % nbins / nbins), width=int(ww))
    ph = (t / P) % 1.0
    dphi = (ph - best["phase"] + 0.5) % 1.0 - 0.5
    inw = np.abs(dphi) < max(best["width"], 1) / nbins / 2.0
    best["nwin"] = int(inw.sum())
    best["ncyc"] = int(len(np.unique(np.floor(t[inw] / P)))) if inw.any() else 0
    best["nsec"] = int(len(np.unique(sec[inw]))) if inw.any() else 0
    # second-best independent window: mask a broad zone around the best phase and redo
    # (cheap version: just leave zeros; kept for future use)
    best.update(z2=0.0, depth2=0.0, phase2=0.0)
    return best


def load_star(tic, ra=None, dec=None, verbose=False):
    """Return a dict of concatenated arrays and per-sector metadata."""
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
            # drop huge positive outliers (flares, junk), keep any deep negative dip
            sig = robust_sigma(y)
            if not np.isfinite(sig) or sig <= 0:
                continue
            keep = y < max(0.05, 8 * sig)
            T.append(t[keep]); Y.append(y[keep]); SEC.append(np.full(keep.sum(), sec)); PROV.append(np.full(keep.sum(), prov))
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


def epoch_fold(t, y, P, nbins=200, widths=WIDTHS, mask=None):
    if mask is not None:
        t = t[mask]; y = y[mask]
    return dip_stat(t, y, P, nbins, widths)
