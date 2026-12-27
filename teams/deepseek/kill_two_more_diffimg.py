"""Difference images for the extra-dip events (60-ds-a).

For each event: fold the cutout on the inner period, subtract the phase-binned
median image pixel by pixel, average the residual frames in the event window,
and measure the flux-decrement centroid.  The out-of-event reference is the
folded mean curve itself.
"""
from __future__ import annotations
import pathlib
import numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

TEAM = pathlib.Path(__file__).resolve().parent
CUT = TEAM / "cache" / "kill_two_more" / "cutouts"
OUT = TEAM / "cache" / "kill_two_more" / "diffimg"
OUT.mkdir(parents=True, exist_ok=True)

TARGETS = {
    396654438: (214.684423, -77.531612),
    170740143: (298.409827, 40.156761),
}
# events from the two-aperture box scan (peak times, best half widths): we use
# a common window of 0.10 d for the difference image.
EVENTS = {
    396654438: [2372.26, 2372.67, 3089.38, 3089.78, 4093.29, 4093.73,
                4126.08, 4086.89, 3849.83, 3855.87],
    170740143: [1711.91, 1687.66, 2782.21, 3361.42, 1728.58, 1719.49],
}
INNER_P = {396654438: 1.57099, 170740143: 2.1513777}


def make_wcs(hd):
    w = WCS(naxis=2)
    w.wcs.crpix = [hd["1CRPX5"], hd["2CRPX5"]]
    w.wcs.crval = [hd["1CRVL5"], hd["2CRVL5"]]
    w.wcs.pc = [[hd["11PC5"], hd["12PC5"]], [hd["21PC5"], hd["22PC5"]]]
    w.wcs.ctype = [hd["1CTYP5"], hd["2CTYP5"]]
    return w


def main():
    gaia = pd.read_csv(TEAM / "cache" / "kill_two_more" / "gaia_neigh_396654438.csv")
    gaia2 = pd.read_csv(TEAM / "cache" / "kill_two_more" / "gaia_neigh_170740143.csv")
    allg = pd.concat([gaia.assign(tic=396654438), gaia2.assign(tic=170740143)], ignore_index=True)
    rows = []
    for tic, times in EVENTS.items():
        ra0, dec0 = TARGETS[tic]
        for p in sorted((CUT / str(tic)).glob("sector_*.fits")):
            sec = int(p.stem.split("_")[1])
            with fits.open(p, memmap=True) as h:
                hd = h[1].header
                d = h[1].data
                t = np.array(d["TIME"], float)
                q = np.array(d["QUALITY"], int)
                F = np.asarray(d["FLUX"], float)
            w = make_wcs(hd)
            ev = [tt for tt in times if t.min() - 0.3 <= tt <= t.max() + 0.3]
            if not ev:
                continue
            good = (q == 0) & np.isfinite(t) & np.all(np.isfinite(F), axis=(1, 2))
            tg, Fg = t[good], F[good]
            # phase-binned median image on the inner period
            ph = (tg / INNER_P[tic]) % 1.0
            nb = 200
            bi = np.clip((ph * nb).astype(int), 0, nb - 1)
            med = np.empty((nb,) + Fg.shape[1:], dtype=np.float32)
            for b in range(nb):
                m = bi == b
                if m.any():
                    med[b] = np.median(Fg[m], axis=0)
                else:
                    med[b] = np.nan
            # fill empty bins by nearest in phase
            for b in range(nb):
                if not np.isfinite(med[b]).all():
                    k = 1
                    while k < nb and not np.isfinite(med[(b - k) % nb]).all():
                        k += 1
                    med[b] = med[(b - k) % nb]
            resid = Fg - med[bi]
            for tt in ev:
                win = np.abs(tg - tt) <= 0.10
                n = int(win.sum())
                if n < 3:
                    rows.append(dict(tic=tic, sector=sec, event=tt, n=n, ok=False,
                                     reason="too few frames")); continue
                img = resid[win].mean(axis=0)
                # noise image of the mean
                noise = resid[win].std(axis=0, ddof=1) / np.sqrt(n) if n > 1 else np.zeros_like(img)
                px, py = w.all_world2pix(ra0, dec0, 0)
                yy, xx = np.indices(img.shape)
                rr = np.hypot(xx - px, yy - py)
                # centroid: flux decrement is -img.  Use a 3.5 px radius and
                # weights = positive decrement above 1 sigma (clipped).
                region = rr <= 3.5
                dec = -img
                sig = np.where(np.isfinite(noise), noise, 0.0)
                wgt = np.where(region & (dec > sig), dec, 0.0)
                sw = wgt.sum()
                if sw <= 0:
                    rows.append(dict(tic=tic, sector=sec, event=tt, n=n, ok=False,
                                     reason="no positive decrement")); continue
                # weighted centroid, x/y are 0-based cutout pixels
                cx = float((wgt * xx).sum() / sw)
                cy = float((wgt * yy).sum() / sw)
                # bootstrap centroid error: resample the event frames
                rng = np.random.default_rng(12345 + int(round(tt * 100)))
                bs = []
                for _ in range(300):
                    sel = rng.integers(0, n, n)
                    im = resid[win][sel].mean(axis=0)
                    dd = -im
                    ww = np.where(region & (dd > sig), dd, 0.0)
                    if ww.sum() > 0:
                        bs.append(((ww * xx).sum() / ww.sum(), (ww * yy).sum() / ww.sum()))
                bs = np.array(bs)
                sx = float(np.std(bs[:, 0])); sy = float(np.std(bs[:, 1]))
                sky = w.all_pix2world([[cx, cy]], 0)[0]
                # compare to neighbours from Gaia (within 62 arcsec was stored)
                g = allg[allg.tic == tic].copy()
                if tic == 396654438:
                    g = gaia; g["tic"] = 396654438
                else:
                    g = gaia2; g["tic"] = 170740143
                gxy = w.all_world2pix(g[["ra", "dec"]].values, 0)
                g["x"] = gxy[:, 0]; g["y"] = gxy[:, 1]
                g["d_pix"] = np.hypot(g.x - cx, g.y - cy)
                g["sep_from_tgt_arcsec"] = 3600 * np.hypot((g.ra - ra0) * np.cos(np.radians(dec0)), g.dec - dec0)
                near = g.sort_values("sep_from_tgt_arcsec").iloc[0]
                best = g.sort_values("d_pix").iloc[0]
                rows.append(dict(tic=tic, sector=sec, event=float(tt), n=int(n), ok=True,
                                 cx=float(cx), cy=float(cy), sx=float(sx), sy=float(sy),
                                 ra=float(sky[0]), dec=float(sky[1]),
                                 d_target_pix=float(np.hypot(cx - px, cy - py)),
                                 d_target_arcsec=float(3600 * np.hypot((sky[0] - ra0) * np.cos(np.radians(dec0)), sky[1] - dec0)),
                                 nearest_gaia_id=int(best.source_id),
                                 nearest_gaia_pix=float(best.d_pix),
                                 nearest_gaia_arcsec=float(best.sep_from_tgt_arcsec),
                                 nearest_gaia_G=float(best.phot_g_mean_mag),
                                 dec_peak=float((wgt * dec).max() / max(sw, 1e-9)),
                                 dec_total=float(sw)))
                print(tic, sec, round(tt, 2), "n", n, "centroid", round(cx, 2), round(cy, 2),
                      "d_target", round(rows[-1]["d_target_arcsec"], 2), "arcsec; nearest", best.source_id,
                      "at", round(float(best.sep_from_tgt_arcsec), 1), "arcsec; G", round(float(best.phot_g_mean_mag), 1), flush=True)
    pd.DataFrame(rows).to_csv(TEAM / "kill_two_more_diffimg.csv", index=False)
    print("WROTE", TEAM / "kill_two_more_diffimg.csv")


if __name__ == "__main__":
    main()
