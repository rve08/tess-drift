"""Difference-image centroids for the claimed dips using a phase-matched
neighbour-cycle baseline (not the folded mean): for every in-event frame the
reference is the mean of frames one and two inner periods before/after.
"""
from __future__ import annotations
import pathlib
import numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

TEAM = pathlib.Path(__file__).resolve().parent
CUT = TEAM / "cache" / "kill_two_more" / "cutouts"
TARGETS = {396654438: (214.684423, -77.531612), 170740143: (298.409827, 40.156761)}
INNER = {396654438: 1.57099, 170740143: 2.1513777}
EVENTS = {396654438: [2372.2566, 2372.6663, 3089.3788, 3089.7793,
                      4093.2485, 4093.7347],
          170740143: [1711.8892]}
NEIGH = {396654438: (214.684904, -77.529647),
         170740143: (298.405988, 40.149037)}
R_CENT = 1.5
HALF = 0.10


def make_wcs(hd):
    w = WCS(naxis=2)
    w.wcs.crpix = [hd["1CRPX5"], hd["2CRPX5"]]
    w.wcs.crval = [hd["1CRVL5"], hd["2CRVL5"]]
    w.wcs.pc = [[hd["11PC5"], hd["12PC5"]], [hd["21PC5"], hd["22PC5"]]]
    w.wcs.ctype = [hd["1CTYP5"], hd["2CTYP5"]]
    return w


def main():
    rows = []
    for tic, times in EVENTS.items():
        ra0, dec0 = TARGETS[tic]; P = INNER[tic]
        for p in sorted((CUT / str(tic)).glob("sector_*.fits")):
            sec = int(p.stem.split("_")[1])
            with fits.open(p, memmap=True) as h:
                hd = h[1].header; d = h[1].data
                t = np.array(d["TIME"], float); q = np.array(d["QUALITY"], int)
                F = np.asarray(d["FLUX"], float)
            evs = [tt for tt in times if t.min() - 0.3 <= tt <= t.max() + 0.3]
            if not evs: continue
            g = (q == 0) & np.all(np.isfinite(F), axis=(1, 2))
            tg = t[g]; Fg = F[g]
            w = make_wcs(hd)
            px, py = map(float, w.all_world2pix(ra0, dec0, 0))
            nxp, nyp = map(float, w.all_world2pix(*NEIGH[tic], 0))
            yy, xx = np.indices(Fg.shape[1:])
            rr = np.hypot(xx - px, yy - py)
            for ev in evs:
                idx = np.where(np.abs(tg - ev) <= HALF)[0]
                diffs = []
                for j in idx:
                    bs = []
                    for k in (-2, -1, 1, 2):
                        jj = int(np.argmin(np.abs(tg - (tg[j] + k * P))))
                        if abs(tg[jj] - (tg[j] + k * P)) < 0.015:
                            bs.append(Fg[jj])
                    if bs:
                        diffs.append(Fg[j] - np.mean(bs, axis=0))
                if len(diffs) < 3:
                    rows.append(dict(tic=tic, sector=sec, event=ev, n=len(diffs), ok=False)); continue
                diffs = np.array(diffs)
                img = diffs.mean(axis=0)
                bg = np.median(img[(rr > 4) & (rr < 7.5)])
                s = img - bg
                bgsig = 1.4826 * np.median(np.abs(img[(rr > 4) & (rr < 7.5)] - bg))
                # centroid in R_CENT with weights where -s > bgsig
                ww = np.where((rr <= R_CENT) & (-s > bgsig), -s, 0.0)
                sw = ww.sum()
                if sw <= 0:
                    ww = np.where((rr <= R_CENT), np.clip(-s, 0, None), 0.0)
                    sw = ww.sum()
                cx = float((ww * xx).sum() / sw); cy = float((ww * yy).sum() / sw)
                # bootstrap over event frames
                rng = np.random.default_rng(4242 + int(round(ev * 100)))
                bs_xy = []
                for _ in range(200):
                    sel = rng.integers(0, len(diffs), len(diffs))
                    im = diffs[sel].mean(axis=0)
                    b2 = np.median(im[(rr > 4) & (rr < 7.5)])
                    s2 = im - b2
                    w2 = np.where((rr <= R_CENT) & (-s2 > bgsig), -s2, 0.0)
                    if w2.sum() > 0:
                        bs_xy.append(((w2 * xx).sum() / w2.sum(), (w2 * yy).sum() / w2.sum()))
                bs_xy = np.array(bs_xy)
                sx = float(np.std(bs_xy[:, 0])); sy = float(np.std(bs_xy[:, 1]))
                sky = w.all_pix2world([[cx, cy]], 0)[0]
                # angular distance to target and neighbour from pixel offsets
                c = np.cos(np.radians(dec0))
                d_target_px = float(np.hypot(cx - px, cy - py))
                d_neigh_px = float(np.hypot(cx - nxp, cy - nyp))
                # pixel scale ~ 21"/px: report pixel distances and the actual
                # arcsec via WCS
                def sep_sky(a, b):
                    return 3600 * np.hypot((sky[0] - a) * c, sky[1] - b)
                rows.append(dict(tic=tic, sector=sec, event=float(ev), n=int(len(diffs)),
                                 ok=True, cx=float(cx), cy=float(cy), sx=float(sx), sy=float(sy),
                                 ra=float(sky[0]), dec=float(sky[1]),
                                 d_target_px=d_target_px, d_neigh_px=d_neigh_px,
                                 d_target_arcsec=float(sep_sky(ra0, dec0)),
                                 d_neigh_arcsec=float(sep_sky(*NEIGH[tic])),
                                 boot_err_px=float(np.hypot(sx, sy))))
                print(tic, sec, round(ev, 3), "n", len(diffs), "off target px",
                      round(d_target_px, 3), "+-", round(np.hypot(sx, sy), 3),
                      "off neighbour px", round(d_neigh_px, 3), flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(TEAM / "kill_two_more_diffimg2.csv", index=False)
    print("WROTE", TEAM / "kill_two_more_diffimg2.csv")


if __name__ == "__main__":
    main()
