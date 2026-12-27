"""76-ds-a: pixel check of 20 stars where my blind TESS verdict is ORBIT.

For each star: take the N-family trial with the largest z, find the sector with most in-window
points, download a TESScut FFI cutout (13x13), and measure the in-eclipse minus out-of-eclipse
difference image: its centroid relative to the target position / PSF centroid, with a frame
bootstrap.  Result: repeat_gaia_pixels.csv.
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "repeat_gaia"
CUT = OUT / "cutouts"
CUT.mkdir(parents=True, exist_ok=True)


def wrap(a):
    return (a + 0.5) % 1.0 - 0.5


def make_wcs(hd):
    try:
        w = WCS(naxis=2)
        w.wcs.crpix = [hd["1CRPX5"], hd["2CRPX5"]]
        w.wcs.crval = [hd["1CRVL5"], hd["2CRVL5"]]
        w.wcs.pc = [[hd["11PC5"], hd["12PC5"]], [hd["21PC5"], hd["22PC5"]]]
        w.wcs.ctype = [hd["1CTYP5"], hd["2CTYP5"]]
        return w
    except Exception:
        return WCS(hd)


def measure(f, ra0, dec0, P, phase, nbins, width_bins, seed=1234):
    with fits.open(f, memmap=False) as h:
        hd = h[1].header
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        q = np.asarray(d["QUALITY"]).astype(int)
        F = np.asarray(d["FLUX"], float)
    w = make_wcs(hd)
    good = (q == 0) & np.isfinite(t) & np.all(np.isfinite(F), axis=(1, 2))
    tg, Fg = t[good], F[good]
    px, py = w.all_world2pix(ra0, dec0, 0)
    yy, xx = np.indices(Fg.shape[1:])
    # per-frame background from quiet pixels (median below the 50th pct, >2 px from target)
    medimg = np.median(Fg, axis=0)
    bgpix = (medimg < np.percentile(medimg, 50)) & (np.hypot(xx - px, yy - py) > 2.0)
    if bgpix.sum() >= 10:
        bg = np.median(Fg[:, bgpix], axis=1)
        Fg = Fg - bg[:, None, None]
    ph = (tg / P) % 1.0
    dphi = wrap(ph - phase)
    half = max(width_bins, 1) / nbins / 2.0
    inw = np.abs(dphi) < half
    out = (np.abs(dphi) > 2.5 * half) & (np.abs(dphi) < 0.25)
    res = dict(ok=False, n_in=int(inw.sum()), n_out=int(out.sum()), n_frames=int(len(tg)))
    if inw.sum() < 3 or out.sum() < 10:
        res["reason"] = "too few frames"
        return res, w
    ref = np.median(Fg[out], axis=0)
    resid = Fg - ref
    n = int(inw.sum())
    img = resid[inw].mean(axis=0)
    noise = resid[out].std(axis=0, ddof=1) / np.sqrt(n)
    dec = -img  # positive for a dip
    yy, xx = np.indices(img.shape)
    rr = np.hypot(xx - px, yy - py)
    region = rr <= 1.5
    wgt = np.where(region & np.isfinite(dec) & (dec > np.maximum(noise, 0)), dec, 0.0)
    sw = wgt.sum()
    # PSF centroid of the out-of-eclipse reference (flux above background, within 2.5 px)
    bg = np.median(ref[rr > 2.5]) if np.any(rr > 2.5) else np.median(ref)
    wref = np.where(rr <= 2.5, np.clip(ref - bg, 0, None), 0.0)
    swr = wref.sum()
    if swr > 0:
        refcx = float((wref * xx).sum() / swr)
        refcy = float((wref * yy).sum() / swr)
        ref_sky = w.all_pix2world([[refcx, refcy]], 0)[0]
        d_ref_target = 3600 * np.hypot((ref_sky[0] - ra0) * np.cos(np.radians(dec0)),
                                       ref_sky[1] - dec0)
    else:
        refcx = refcy = np.nan
        ref_sky = (np.nan, np.nan)
        d_ref_target = np.nan
    res.update(ref_cx=refcx, ref_cy=refcy, ref_ra=float(ref_sky[0]), ref_dec=float(ref_sky[1]),
               d_ref_target_arcsec=float(d_ref_target), peak=float(np.nanmax(dec[region])),
               noise_med=float(np.nanmedian(noise[region])), target_x=float(px), target_y=float(py))
    if sw <= 0:
        res["reason"] = "no positive signal"
        return res, w
    cx = float((wgt * xx).sum() / sw)
    cy = float((wgt * yy).sum() / sw)
    rng = np.random.default_rng(seed + int(round(phase * 10000)))
    bs = []
    resid_in = resid[inw]
    for _ in range(200):
        idx = rng.integers(0, n, n)
        im = resid_in[idx].mean(axis=0)
        dd = -im
        ww = np.where(region & np.isfinite(dd) & (dd > np.maximum(noise, 0)), dd, 0.0)
        if ww.sum() > 0:
            bs.append(((ww * xx).sum() / ww.sum(), (ww * yy).sum() / ww.sum()))
    bs = np.array(bs)
    sx = float(np.std(bs[:, 0])) if len(bs) else np.nan
    sy = float(np.std(bs[:, 1])) if len(bs) else np.nan
    skyv = w.all_pix2world([[cx, cy]], 0)[0]
    d_target = 3600 * np.hypot((skyv[0] - ra0) * np.cos(np.radians(dec0)), skyv[1] - dec0)
    d_ref = 3600 * np.hypot((skyv[0] - ref_sky[0]) * np.cos(np.radians(dec0)),
                            skyv[1] - ref_sky[1]) if np.isfinite(ref_sky[0]) else np.nan
    res.update(ok=True, cx=cx, cy=cy, sx=sx, sy=sy, ra=float(skyv[0]), dec=float(skyv[1]),
               d_target_arcsec=float(d_target), d_ref_arcsec=float(d_ref), total=float(sw),
               off_pix=float(np.hypot(cx - px, cy - py)),
               off_ref_pix=float(np.hypot(cx - refcx, cy - refcy)))
    return res, w


def main():
    v = pd.read_csv(TEAM / "repeat_gaia_verdicts.csv")
    s = pd.read_csv(OUT / "sample_with_tics.csv")[["source_id", "ra", "dec"]]
    v = v.drop(columns=[c for c in ["ra", "dec"] if c in v.columns]).merge(s, on="source_id", how="left")
    tr = pd.read_csv(TEAM / "repeat_gaia_trials.csv")
    orb = v[v.verdict == "orbit"].sort_values("source_id")
    print("orbit verdicts:", len(orb), flush=True)
    rng = np.random.default_rng(20261229)
    ids = rng.permutation(orb.source_id.astype("int64").to_numpy())
    chosen = ids[:20] if len(ids) >= 20 else ids
    print("chosen", len(chosen), list(map(int, chosen)), flush=True)
    choice = pd.read_csv(OUT / "lc_choice.csv")
    outcsv = TEAM / "repeat_gaia_pixels.csv"
    rows = []
    for sid in chosen:
        vr = v[v.source_id == sid].iloc[0]
        tic = int(vr.tic)
        # best N-family trial (largest z)
        tt = tr[(tr.source_id == sid) & (tr.family == "N")].sort_values("z", ascending=False).iloc[0]
        P, phase, nbins, width = float(tt.P_best), float(tt.phase), int(tt.nbins), int(tt.width_bins)
        # find the sector with the most in-window points
        files = sorted((OUT / "lc" / str(tic)).glob("*.fits"))
        bestsec, bestn = None, -1
        for f in files:
            try:
                with fits.open(f, memmap=False) as h:
                    d = h[1].data
                    t = np.asarray(d["TIME"], float)
                    q = np.asarray(d["QUALITY"]).astype(int)
                good = (q == 0) & np.isfinite(t)
                tg = t[good]
                dphi = wrap((tg / P) % 1.0 - phase)
                n = int((np.abs(dphi) < max(width, 1) / nbins / 2.0).sum())
                if n > bestn:
                    bestn = n
                    fn = f.name
                    secrow = choice[(choice.tic == tic) & (choice.filename == fn)]
                    if len(secrow):
                        bestsec = int(secrow.iloc[0].sector)
            except Exception as exc:  # noqa: BLE001
                print("sector err", tic, f.name, repr(exc)[:80], flush=True)
        print(sid, tic, "best sector", bestsec, "in-window points", bestn, flush=True)
        if bestsec is None or bestn < 3:
            rows.append({"source_id": int(sid), "tic": tic, "sector": -1, "ok": False,
                         "reason": "no sector with in-window points"})
            continue
        d = CUT / str(tic)
        d.mkdir(parents=True, exist_ok=True)
        p = d / f"sector_{bestsec}.fits"
        if not (p.exists() and p.stat().st_size > 10000):
            for k in range(4):
                try:
                    t0 = time.time()
                    res = Tesscut.get_cutouts(coordinates=SkyCoord(vr.ra, vr.dec, unit="deg"),
                                             size=13, sector=bestsec)
                    if not res:
                        print("empty cutout", tic, bestsec, flush=True)
                        break
                    res[0].writeto(p, overwrite=True, output_verify="ignore")
                    print("saved", tic, bestsec, p.stat().st_size, round(time.time() - t0, 1), flush=True)
                    break
                except Exception as exc:  # noqa: BLE001
                    print("cutout retry", tic, bestsec, repr(exc)[:160], flush=True)
                    time.sleep(4 * (k + 1))
        if not p.exists():
            rows.append({"source_id": int(sid), "tic": tic, "sector": bestsec, "ok": False,
                         "reason": "cutout download failed"})
            continue
        try:
            m, w = measure(p, float(vr.ra), float(vr.dec), P, phase, nbins, width)
        except Exception as exc:  # noqa: BLE001
            print("measure err", tic, repr(exc)[:200], flush=True)
            m = {"ok": False, "reason": "measure error " + repr(exc)[:100]}
        m.update(source_id=int(sid), tic=tic, sector=bestsec, P_best=P, phase=phase,
                 nbins=nbins, width_bins=width, z=float(tt.z), depth_tt=float(tt.depth))
        rows.append(m)
        pd.DataFrame(rows).to_csv(outcsv, index=False)
        print(" ->", {k: (round(v2, 3) if isinstance(v2, float) else v2)
                      for k, v2 in m.items() if k in ("ok", "n_in", "d_target_arcsec", "d_ref_arcsec",
                                                     "off_pix", "off_ref_pix", "peak", "reason")},
              flush=True)
    pd.DataFrame(rows).to_csv(outcsv, index=False)
    print("wrote", outcsv, len(rows), flush=True)


if __name__ == "__main__":
    from astroquery.mast import Tesscut
    main()
