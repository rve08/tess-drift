"""68-ds-a: TESScut difference-image centroid checks for the best odd candidates."""
from __future__ import annotations
import pathlib, sys
import numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
CUT = OUT / "cutouts"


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


def measure(f, ra0, dec0, P, phase, width_bins, sign):
    with fits.open(f, memmap=False) as h:
        hd = h[1].header
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        q = np.asarray(d["QUALITY"]).astype(int)
        F = np.asarray(d["FLUX"], float)
    w = make_wcs(hd)
    good = (q == 0) & np.isfinite(t) & np.all(np.isfinite(F), axis=(1, 2))
    tg, Fg = t[good], F[good]
    ph = (tg / P) % 1.0
    dphi = wrap(ph - phase)
    half = max(width_bins, 1) / 200.0 / 2.0
    inw = np.abs(dphi) < half
    out = (np.abs(dphi) > 2.5 * half) & (np.abs(dphi) < 0.25)
    if inw.sum() < 5 or out.sum() < 20:
        return dict(ok=False, n_in=int(inw.sum()), n_out=int(out.sum()),
                    reason="too few frames")
    ref = np.median(Fg[out], axis=0)
    resid = Fg - ref
    n = int(inw.sum())
    img = resid[inw].mean(axis=0)
    noise = resid[out].std(axis=0, ddof=1) / np.sqrt(n)
    dec = -sign * img  # sign=+1 for a dip (img negative), -1 for a brightening
    px, py = w.all_world2pix(ra0, dec0, 0)
    yy, xx = np.indices(img.shape)
    rr = np.hypot(xx - px, yy - py)
    region = rr <= 1.5
    wgt = np.where(region & np.isfinite(dec) & (dec > np.maximum(noise, 0)), dec, 0.0)
    sw = wgt.sum()
    if sw <= 0:
        return dict(ok=False, n_in=n, n_out=int(out.sum()), reason="no positive signal")
    cx = float((wgt * xx).sum() / sw)
    cy = float((wgt * yy).sum() / sw)
    # bootstrap over in-window frames
    rng = np.random.default_rng(1234 + int(round(phase * 10000)))
    bs = []
    resid_in = resid[inw]
    for _ in range(200):
        idx = rng.integers(0, n, n)
        im = resid_in[idx].mean(axis=0)
        dd = -sign * im
        ww = np.where(region & np.isfinite(dd) & (dd > np.maximum(noise, 0)), dd, 0.0)
        if ww.sum() > 0:
            bs.append(((ww * xx).sum() / ww.sum(), (ww * yy).sum() / ww.sum()))
    bs = np.array(bs)
    sx = float(np.std(bs[:, 0])) if len(bs) else np.nan
    sy = float(np.std(bs[:, 1])) if len(bs) else np.nan
    skyv = w.all_pix2world([[cx, cy]], 0)[0]
    d_target = 3600 * np.hypot((skyv[0] - ra0) * np.cos(np.radians(dec0)), skyv[1] - dec0)
    return dict(ok=True, n_in=n, n_out=int(out.sum()), cx=cx, cy=cy, sx=sx, sy=sy,
                ra=float(skyv[0]), dec=float(skyv[1]), d_target_arcsec=float(d_target),
                peak=float(dec[region].max()), total=float(sw))


def main():
    a = pd.read_csv(OUT / "odd_slow_recheck.csv").set_index("tic")
    sga = pd.read_csv(OUT / "sample_gaia.csv", low_memory=False).drop_duplicates("tic").set_index("tic")
    # windows: (label, phase, width_bins, sign: +1 dips, -1 brightening)
    windows = {
        76764109: [("primary", None, None, 1)],
        258973039: [("primary", None, None, 1), ("bright", 0.425, 2, -1)],
        382672776: [("primary", None, None, 1), ("secondary", 0.548, 4, 1)],
        121310961: [("primary", None, None, 1)],
        239574473: [("primary", None, None, 1)],
        150398573: [("primary", None, None, 1)],
        380501281: [("primary", None, None, 1)],
    }
    rows = []
    for tic, wins in windows.items():
        r = a.loc[tic]; ra0 = float(sga.loc[tic, "ra"]); dec0 = float(sga.loc[tic, "dec"])
        for f in sorted((CUT / str(tic)).glob("sector_*.fits")):
            sec = int(f.stem.split("_")[1])
            for label, phase, wbins, sign in wins:
                if phase is None:
                    phase = r.s_phase; wbins = max(int(r.s_width), 2)
                m = measure(f, ra0, dec0, r.P_slow, phase, wbins, sign)
                m.update(tic=int(tic), sector=sec, label=label, phase=float(phase),
                         width=wbins)
                rows.append(m)
                print(tic, sec, label, {k: (round(v, 3) if isinstance(v, float) else v)
                                        for k, v in m.items() if k not in ("tic", "sector")},
                      flush=True)
    pd.DataFrame(rows).to_csv(OUT / "odd_slow_diffimg.csv", index=False)


if __name__ == "__main__":
    main()
