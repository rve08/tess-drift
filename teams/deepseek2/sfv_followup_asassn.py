"""64-ds2-a: ASAS-SN check of the best-15 faint-visit phase for the 7 stars with light curves.
quality==0, detected==1, mag_err<0.3; g and V bands separately; 4-harmonic pair-phase
Fourier + linear time removed; T=(mean in - mean out) in the line-up window
(2 sigma + 0.5 d from the same orbit / draws).  T>0 = fainter in window."""
import glob, pathlib
import numpy as np
import pandas as pd

import sfv_lib as L
import sfv_followup_tess as F

OUT = L.OUT
TOP = pd.read_csv(OUT / 'sfv_best15.csv')
ASD = OUT / 'sfv_asassn'
rng = np.random.default_rng(20261226)

files = sorted(glob.glob(str(ASD / 'lc_*.csv')))
rows = []
for f in files:
    sid = int(pathlib.Path(f).stem.replace('lc_', ''))
    tr = TOP[TOP.gaia_dr4.astype('int64') == sid]
    if not len(tr):
        continue
    tic = int(tr.iloc[0].tic)
    r, orow = F.get_orbit(tic)
    P, e, om, Tp, Pd, ed, omd, Tpd = L.sample_params(orow, rng)
    txt = open(f, errors='replace').read().splitlines()
    h = [i for i, l in enumerate(txt) if not l.startswith('#')][0]
    d = pd.read_csv(f, skiprows=h, low_memory=False)
    d = d[(d.quality == 0) & (d.detected == 1) & np.isfinite(d.mag) & (d.mag_err > 0) & (d.mag_err < 0.3)
          & (d.mag > 5) & (d.mag < 20)]
    for band in ('g', 'V'):
        q = d[d.band == band].sort_values('bjd')
        if len(q) < 100:
            continue
        t = q.bjd.values.astype(float) - 2457000.0
        mag = q.mag.values.astype(float)
        u, tc, sig, du90, du270, use270 = L.phase_geometry(t, P, e, om, Tp, Pd, ed, omd, Tpd)
        inw = np.abs(t - tc) < 2 * sig + 0.5
        nin = int(inw.sum()); nout = int((~inw).sum())
        phi = ((t - Tp) / float(r.pair_lap_d)) % 1.0
        res, s, nk = L.fit_resid(t, mag, phi, None)
        rec = dict(tic=tic, gaia_dr4=sid, band=band, n=len(t), tmin=float(t.min()), tmax=float(t.max()),
                   n_in=nin, n_out=nout, med_sigma_d=float(np.median(sig)), scatter=float(s),
                   snr=float(1 / np.median(q.mag_err.values)))
        if nin >= 15 and nout >= 50:
            rec['depth_mean'] = float(res[inw].mean() - res[~inw].mean())
            rec['T'] = float(rec['depth_mean'] / (s * np.sqrt(1 / nin + 1 / nout)))
            rec['depth_med'] = float(np.median(res[inw]) - np.median(res[~inw]))
            # robust clip 5 sigma around median
            keep = np.abs(res - np.median(res)) < 5 * s
            ki = inw & keep; ko = (~inw) & keep
            rec['depth_clip'] = float(res[ki].mean() - res[ko].mean())
            rec['T_clip'] = float(rec['depth_clip'] / (s * np.sqrt(1 / ki.sum() + 1 / ko.sum())))
        else:
            rec['depth_mean'] = rec['T'] = rec['depth_med'] = rec['depth_clip'] = rec['T_clip'] = np.nan
        # fake p: 5000 random outer-phase shifts, same window width in angle
        duthr = 360.0 * (2 * sig + 0.5) / P

        def inw_shift(delta):
            us = (u + delta) % 360
            return (np.abs((us - 90 + 180) % 360 - 180) < duthr) | (np.abs((us - 270 + 180) % 360 - 180) < duthr)

        obs = rec.get('depth_mean', np.nan)
        if np.isfinite(obs):
            fs = []
            for j in range(2000):
                sh = rng.uniform(0, 360)
                m = inw_shift(sh)
                if m.sum() >= 15 and (~m).sum() >= 50:
                    fs.append(res[m].mean() - res[~m].mean())
            fs = np.array(fs)
            rec['p_fake'] = float((1 + (fs >= obs).sum()) / (1 + len(fs))) if len(fs) else np.nan
        else:
            rec['p_fake'] = np.nan
        rows.append(rec)
        print(tic, band, 'n', len(t), 'nin', nin, 'depth %.4f' % rec['depth_mean'] if np.isfinite(rec['depth_mean']) else 'depth nan',
              'T %.2f' % rec['T'] if np.isfinite(rec['T']) else 'T nan',
              'Tclip %.2f' % rec['T_clip'] if np.isfinite(rec['T_clip']) else 'Tclip nan',
              'pfake %.3f' % rec['p_fake'] if np.isfinite(rec['p_fake']) else 'pfake nan', flush=True)

df = pd.DataFrame(rows)
df.to_csv(OUT / 'sfv_asassn_followup.csv', index=False)
print('saved', df.shape)
print(df.round(3).to_string())
