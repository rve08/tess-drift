import os, sys, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
TEAM = os.path.abspath('teams/deepseek4')
sys.path.insert(0, os.path.join(TEAM, 'pylibs'))
from astropy.io import fits
from astropy.wcs import WCS

events = [
 dict(tic='441738417', sector=54, tc=2785.958889, L=23.832683/24, file='441738417_s054.fits'),
 dict(tic='441738417', sector=86, tc=3649.310318, L=17.498699/24, file='441738417_s086.fits'),
 dict(tic='387107961', sector=104, tc=4201.551088, L=8.006517/24, file='387107961_s104.fits'),
 dict(tic='387107961', sector=104, tc=4202.388271, L=7.361986/24, file='387107961_s104.fits'),
 dict(tic='170185718', sector=81, tc=3508.622447, L=8.328777/24, file='170185718_s081_tesscut.fits'),
 dict(tic='176615103', sector=6, tc=1475.432591, L=22.000971/24, file='176615103_s006_tesscut.fits'),
 dict(tic='187261476', sector=59, tc=2917.717942, L=17.328775/24, file='187261476_s059.fits'),
 dict(tic='289335451', sector=88, tc=3707.118937, L=21.664715/24, file='289335451_s088_tesscut.fits'),
 dict(tic='430002604', sector=56, tc=2843.361060, L=13.168621/24, file='430002604_s056_tesscut.fits'),
 dict(tic='431878376', sector=88, tc=3691.958794, L=34.057292/24, file='431878376_s088_tesscut.fits'),
]
info = pd.read_csv(os.path.join(TEAM, 'unsearched_ranked.csv'), dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
info = info.set_index('tic')
rows = []
os.makedirs(os.path.join(TEAM, 'diffimg'), exist_ok=True)
for ev in events:
    p = os.path.join(TEAM, 'cache', 'tpf', ev['file'])
    h = fits.open(p)
    d = h[1].data
    t = np.asarray(d['TIME'], float)
    flux = np.asarray(d['FLUX'], float)
    qual = np.asarray(d['QUALITY']).astype(np.int64)
    good = np.isfinite(t) & np.all(np.isfinite(flux), axis=(1, 2)) & (qual & ~4096 == 0) & (np.sum(flux, axis=(1, 2)) > 0)
    tc, L = ev['tc'], ev['L']
    ind = good & (np.abs(t - tc) < 0.42 * L)
    out = good & (np.abs(t - tc) > 1.0 * L) & (np.abs(t - tc) < 4.0)  # local out-of-dip, same orbits
    if out.sum() < 20:
        out = good & (np.abs(t - tc) > 1.0 * L)
    # median in-dip image minus a linear-in-time per-pixel baseline fitted to the local out-of-dip frames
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
    # target pixel from WCS in HDU 2
    w = WCS(h[2].header)
    ra, dec = float(info.loc[ev['tic'], 'ra']), float(info.loc[ev['tic'], 'dec'])
    try:
        xta, yta = w.world_to_pixel_values(ra, dec)
        xt, yt = float(np.asarray(xta).ravel()[0]), float(np.asarray(yta).ravel()[0])
    except Exception:
        xt, yt = w.wcs_world2pix([[ra, dec]], 0)[0]
    # peak of negative difference (lost light)
    ky, kx = np.unravel_index(np.argmin(diff), diff.shape)
    dist = np.hypot(kx - xt, ky - yt)
    # total flux change inside 3x3 around target
    y0, y1 = int(round(yt)) - 1, int(round(yt)) + 2
    x0, x1 = int(round(xt)) - 1, int(round(xt)) + 2
    lost_total = -np.sum(diff)
    lost_tar = -np.sum(diff[max(y0, 0):y1, max(x0, 0):x1])
    lost_pos = float(np.sum(np.clip(-diff, 0, None)))
    print('TIC %s s%03d t=%.3f frames in %d out %d  target=(%.2f,%.2f) peak=(%d,%d) dist=%.2f px  diffpeak %.1f e/s  lost_total %.1f  at-target %.1f (%.1f%% of positive lost)  sig_min %.1f' % (
        ev['tic'], ev['sector'], tc, ind.sum(), out.sum(), xt, yt, kx, ky, dist, diff[ky, kx], lost_total, lost_tar, 100 * lost_tar / max(lost_pos, 1e-9), sig[ky, kx]))
    rows.append(dict(tic=ev['tic'], sector=ev['sector'], t=tc, L_h=L*24, n_in=int(ind.sum()), n_out=int(out.sum()),
                     xt=float(xt), yt=float(yt), peak_x=int(kx), peak_y=int(ky), dist_px=float(dist),
                     diff_peak=float(diff[ky, kx]), lost_total=float(lost_total), lost_target=float(lost_tar),
                     frac_target=float(lost_tar / max(lost_pos, 1e-9)), frac_target_net=float(lost_tar / max(lost_total, 1e-9)), sig_peak=float(sig[ky, kx])))
    # plot
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.5))
    v = np.max(np.abs(diff))
    im = ax[0].imshow(-diff, origin='lower', cmap='viridis', vmin=0, vmax=v)
    ax[0].plot(xt, yt, 'rx', ms=12, mew=2, label='target WCS')
    ax[0].plot(kx, ky, 'w+', ms=12, mew=2, label='deepest')
    ax[0].set_title('lost light  -diff  (e/s)'); ax[0].legend(fontsize=7)
    ax[1].imshow(sig, origin='lower', cmap='RdBu_r', vmin=-8, vmax=8)
    ax[1].plot(xt, yt, 'kx', ms=12, mew=2); ax[1].set_title('significance of diff')
    ax[2].imshow(med_in, origin='lower', cmap='magma'); ax[2].plot(xt, yt, 'cx', ms=12, mew=2); ax[2].set_title('median in-dip image')
    fig.suptitle('TIC %s sector %d t=%.3f  target (%.2f,%.2f) peak (%.1f,%d) dist %.2f px' % (ev['tic'], ev['sector'], tc, xt, yt, kx, ky, dist))
    fig.tight_layout()
    fn = os.path.join(TEAM, 'diffimg', '%s_s%03d_%.2f.png' % (ev['tic'], ev['sector'], tc))
    fig.savefig(fn, dpi=120); plt.close(fig)
    print('  saved', fn)
    h.close()
pd.DataFrame(rows).to_csv(os.path.join(TEAM, 'diffimg_summary.csv'), index=False)
