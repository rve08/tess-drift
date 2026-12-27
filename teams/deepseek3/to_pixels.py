"""Job 72-ds3-a: pixel-level check that the 0.374 d signal is on TIC 100945834."""
from __future__ import annotations

import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

from to_clock_test import P_ORB, FREQ, T0, P_OUT, E_OUT, TP_BTJD, OMEGA_OUT

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "tight_one"
CUT = D / "cut"
OUT = D / "pixel"
OUT.mkdir(exist_ok=True)
RA, DEC = 129.389052, -15.570351
# Use the dominant photometric frequency (two minima per 0.37422 d orbit).
F_PIX = 2.0 * FREQ

phased = np.load(TEAM / "tight_one_phase_data.npz")
PH = phased["phi"]  # cycles at FREQ; includes fitted drift
T_ = phased["t"]


def load(sec):
    h = fits.open(CUT / f"tic100945834_s{sec:04d}.fits")
    d = h[1].data
    t = np.asarray(d["TIME"], float)
    q = np.asarray(d["QUALITY"]).astype(int)
    fl = np.asarray(d["FLUX"], float)
    w = WCS(h[2].header)
    x, y = w.all_world2pix([[RA, DEC]], 0)[0]
    return h, d, t, q, fl, x, y


def fit_pixel_amplitudes():
    all_maps = []
    for sec in [8, 34, 61, 88, 99]:
        h, d, t, q, fl, x, y = load(sec)
        # exact same good flags and observations as the light-curve fit (we use T order)
        # select quality==0; T in the aggregated array is in sector order 8,34,61,88,99
        good = (q == 0) & np.isfinite(t)
        tt = t[good]
        # PH has all sectors concatenated in the same original order; for this sector
        # recover its slice by sector IDs saved in ISEC.
        secs = np.load(TEAM / "tight_one_phase_data.npz")["sec"]
        ph = PH[secs == [8, 34, 61, 88, 99].index(sec)]
        if len(ph) != len(tt):
            print("WARN length mismatch", sec, len(ph), len(tt))
        # fit a sinusoid at 2*f_orb + a constant, plus a second harmonic to absorb shape
        # use a linear model with cos/sin at f,2f,3f and constant
        X = [np.ones(len(tt))]
        for k in range(1, 4):
            a = 2 * np.pi * k * F_PIX * (tt - T0)
            X += [np.cos(a), np.sin(a)]
        X = np.column_stack(X)
        # Solve all pixel light curves at once: pixels x params
        Yp = fl[good].reshape(len(tt), -1)  # n,pix
        coef, *_ = np.linalg.lstsq(X, Yp, rcond=None)
        amp = np.hypot(coef[1], coef[2])
        # phase of the dominant harmonic
        phase = np.arctan2(coef[2], coef[1]).reshape(15, 15)
        amp = amp.reshape(15, 15)
        coef_c0 = coef[0].reshape(15, 15)
        # difference image: use all data; phased min (near phase of the strongest harmonic)
        # phase of the fitted light curve at target: use target pixel amplitude phase
        # pixel coordinates are 0-indexed; target is at (x,y)
        # identify the amplitude peak within 2.5 px of the WCS target
        yy, xx = np.mgrid[0:15, 0:15]
        rr = np.hypot(xx - x, yy - y)
        m = rr <= 2.5
        # centroid of positive amplitudes in this aperture
        wgt = np.where(m, amp, 0.0)
        # don't subtract a local background here; subtract 10th percentile of map
        wgt2 = np.where(m, np.maximum(amp - np.percentile(amp, 20), 0), 0)
        cx = float((wgt2 * xx).sum() / wgt2.sum())
        cy = float((wgt2 * yy).sum() / wgt2.sum())
        # peak location
        pk = np.unravel_index(np.argmax(wgt), amp.shape)
        rec = dict(sector=sec, x_target=float(x), y_target=float(y),
                   x_amp_centroid=cx, y_amp_centroid=cy,
                   amp_centroid_offset_px=float(np.hypot(cx - x, cy - y)),
                   amp_peak_x=int(pk[1]), amp_peak_y=int(pk[0]),
                   amp_peak_offset_px=float(np.hypot(pk[1] - x, pk[0] - y)),
                   amp_target_pixel=float(amp[int(round(y)), int(round(x))]),
                   amp_peak=float(amp[pk]),
                   amp_median=float(np.median(amp)),
                   amp_snr_peak=float(amp[pk] / np.median(amp)),
                   phase_target=float(phase[int(round(y)), int(round(x))]))
        all_maps.append(dict(sec=sec, amp=amp, phase=phase, x=x, y=y, rec=rec,
                             coef=coef, fl=fl, good=good, t=t, q=q))
        print(rec, flush=True)
        np.savez(OUT / f"pixel_s{sec:04d}.npz", amp=amp, phase=phase,
                 coef_const=coef[0].reshape(15, 15), x=x, y=y)
    df = pd.DataFrame([a["rec"] for a in all_maps])
    df.to_csv(OUT / "pixel_amplitude_stats.csv", index=False)
    # figure of amplitude maps
    fig, axes = plt.subplots(1, 5, figsize=(20, 4))
    for ax, a in zip(axes, all_maps):
        im = ax.imshow(a["amp"], origin="lower")
        ax.plot(a["x"], a["y"], "r+", ms=12)
        ax.set_title(f"s{a['sec']} amplitude at 2 f_orb")
        fig.colorbar(im, ax=ax, fraction=0.046)
    plt.tight_layout()
    plt.savefig(TEAM / "tight_one_pixel_amp.png", dpi=170)
    plt.close(fig)
    # Combined average amplitude map (scaled per sector by target amp)
    amap = np.mean([a["amp"] / np.nanmax(a["amp"]) for a in all_maps], axis=0)
    x = all_maps[0]["x"]; y = all_maps[0]["y"]
    fig, ax = plt.subplots(figsize=(5, 4.5))
    im = ax.imshow(amap, origin="lower")
    ax.plot(x, y, "r+", ms=18, mew=2)
    ax.set_title("Mean 0.374 d Fourier amplitude map (5 sectors)")
    fig.colorbar(im, ax=ax, label="normalized amplitude")
    plt.tight_layout()
    plt.savefig(TEAM / "tight_one_pixel_amp_mean.png", dpi=180)
    plt.close(fig)
    print("mean amp centroid:", end=" ")
    w = amap.copy(); yy, xx = np.mgrid[0:15, 0:15]; rrm = np.hypot(xx - x, yy - y); w[rrm > 3] = 0
    print((w * xx).sum() / w.sum(), (w * yy).sum() / w.sum(), "target", x, y, flush=True)


if __name__ == "__main__":
    fit_pixel_amplitudes()
