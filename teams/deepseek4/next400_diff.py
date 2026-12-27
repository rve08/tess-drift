"""Pixel difference-image check for each surviving next-400 candidate (strongest dip)."""
import os
import sys
TEAM = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TEAM, "pylibs"))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.wcs import WCS
args = sys.argv[1:]
lo, hi = (int(args[0]), int(args[1])) if len(args) >= 2 else (301, 400)
info = pd.read_csv(os.path.join(TEAM, "next_400_info.csv"), dtype={"tic": str}).set_index("tic")
E = pd.read_csv(os.path.join(TEAM, f"next400_pixel_events_{lo}_{hi}.csv"), dtype={"tic": str})
outdir = os.path.join(TEAM, "diffimg_next400")
os.makedirs(outdir, exist_ok=True)
rows = []
for _, ev in E.iterrows():
    tic, sector = str(ev.tic), int(ev.sector)
    tc, Lh = float(ev.t), float(ev.L_h)
    L = Lh / 24.0
    path = os.path.join(TEAM, "cache", "tpf_next400", f"{tic}_s{sector:03d}_tesscut.fits")
    try:
        h = fits.open(path)
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        flux = np.asarray(d["FLUX"], float)
        qual = np.asarray(d["QUALITY"]).astype(np.int64)
        good = (np.isfinite(t) & np.all(np.isfinite(flux), axis=(1, 2)) &
                ((qual & ~4096) == 0) & (np.sum(flux, axis=(1, 2)) > 0))
        ind = good & (np.abs(t - tc) < 0.42 * L)
        out = good & (np.abs(t - tc) > 1.0 * L) & (np.abs(t - tc) < 4.0)
        if out.sum() < 20:
            out = good & (np.abs(t - tc) > 1.0 * L)
        med_in = np.nanmedian(flux[ind], axis=0) if ind.sum() else np.zeros_like(flux[0])
        u = t[out] - tc
        Xu = np.column_stack([np.ones(len(u)), u])
        Y = flux[out].reshape(len(u), -1)
        coef = np.linalg.lstsq(Xu, Y, rcond=None)[0]
        base = coef[0].reshape(flux.shape[1:])
        diff = med_in - base
        resid = Y - Xu @ coef
        mad = (1.4826 * np.nanmedian(np.abs(resid), axis=0)).reshape(flux.shape[1:])
        nout = max(len(u), 1); ubar = float(np.mean(u)); Sxx = float(np.sum((u - ubar) ** 2))
        sefac = np.sqrt(1.0 / nout + (ubar ** 2) / max(Sxx, 1e-9))
        se = np.maximum(mad * sefac, 1e-6)
        sig = diff / se
        w = WCS(h[2].header)
        ra, dec = float(info.loc[tic, "ra"]), float(info.loc[tic, "dec"])
        try:
            xx, yy = w.world_to_pixel_values(ra, dec)
            xt, yt = float(np.asarray(xx).ravel()[0]), float(np.asarray(yy).ravel()[0])
        except Exception:
            xt, yt = w.wcs_world2pix([[ra, dec]], 0)[0]
        ky, kx = np.unravel_index(np.argmin(diff), diff.shape)
        dist = float(np.hypot(kx - xt, ky - yt))
        y0, y1 = int(round(yt)) - 1, int(round(yt)) + 2
        x0, x1 = int(round(xt)) - 1, int(round(xt)) + 2
        lost_total = float(-np.sum(diff))
        lost_tar = float(-np.sum(diff[max(y0, 0):y1, max(x0, 0):x1]))
        lost_pos = float(np.sum(np.clip(-diff, 0, None)))
        rec = dict(tic=tic, sector=sector, t=tc, L_h=Lh, n_in=int(ind.sum()), n_out=int(out.sum()),
                   xt=xt, yt=yt, peak_x=int(kx), peak_y=int(ky), dist_px=dist,
                   diff_peak=float(diff[ky, kx]), lost_total=lost_total, lost_target=lost_tar,
                   frac_target=float(lost_tar / max(lost_pos, 1e-9)),
                   frac_target_net=float(lost_tar / max(lost_total, 1e-9)),
                   sig_peak=float(sig[ky, kx]))
        # same acceptance as the previous vetting: lost light on target (peak within 1 pixel) and positive 3x3 loss
        rec["pixel_ok"] = bool(dist <= 1.0 and lost_tar > 0 and diff[ky, kx] < 0)
        rows.append(rec)
        fig, ax = plt.subplots(1, 3, figsize=(15, 4.5))
        v = np.max(np.abs(diff))
        ax[0].imshow(-diff, origin="lower", cmap="viridis", vmin=0, vmax=v)
        ax[0].plot(xt, yt, "rx", ms=12, mew=2); ax[0].plot(kx, ky, "w+", ms=12, mew=2)
        ax[0].set_title("lost light -diff")
        ax[1].imshow(sig, origin="lower", cmap="RdBu_r", vmin=-8, vmax=8); ax[1].plot(xt, yt, "kx", ms=12)
        ax[1].set_title("significance")
        ax[2].imshow(med_in, origin="lower", cmap="magma"); ax[2].plot(xt, yt, "cx", ms=12)
        ax[2].set_title("median in-dip")
        fig.suptitle("TIC %s s%03d t=%.3f dist %.2f px lost3x3 %.1f (%.2f%% pos) sig %.1f" %
                     (tic, sector, tc, dist, lost_tar, 100 * rec["frac_target"], rec["sig_peak"]))
        fig.tight_layout()
        fig.savefig(os.path.join(outdir, f"{tic}_s{sector:03d}_{tc:.2f}.png"), dpi=110)
        plt.close(fig)
        h.close()
        print("TIC", tic, "s", sector, "dist", round(dist, 2), "peaksig", round(float(sig[ky, kx]), 1),
              "lost3x3", round(lost_tar, 1), "ok", rec["pixel_ok"], flush=True)
    except Exception as e:
        rows.append(dict(tic=tic, sector=sector, t=tc, L_h=Lh, pixel_ok=False, error=repr(e)[:180]))
        print("FAILED", tic, sector, repr(e)[:180], flush=True)
pd.DataFrame(rows).to_csv(os.path.join(TEAM, f"next400_pixel_checks_{lo}_{hi}.csv"), index=False)
