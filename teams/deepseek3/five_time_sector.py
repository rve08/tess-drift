import numpy as np, glob, sys, os, json

tic = sys.argv[1] if len(sys.argv) > 1 else '458740670'
periods = {'458740670': (6.262763, 7.020949), '271186951': (1.731640, 2.094467),
           '414475823': (3.478030, 3.657508), '466187603': (2.215994, 3.821443),
           '29046597': (2.231111, 3.094958)}[tic]
d = f'teams/deepseek3/cache/five_laps/{tic}'
out = {}
for which, P in zip('AB', periods):
    t=[]; y=[]; sec=[]; typ=[]
    for f in sorted(glob.glob(d + '/qlp_*.npz') + glob.glob(d + '/spoc_*.npz')):
        z = np.load(f)
        tt = z['t'].astype(float); yy = z['f'].astype(float)
        m = np.isfinite(tt) & np.isfinite(yy) & (yy > 0)
        t.append(tt[m]); y.append(yy[m] / np.median(yy[m]))
        si = int(os.path.basename(f).split('_')[1].split('.')[0])
        sec.append(np.full(m.sum(), si)); typ.append(np.full(m.sum(), os.path.basename(f).split('_')[0]))
    t = np.concatenate(t); y = np.concatenate(y); sec = np.concatenate(sec); typ = np.concatenate(typ)
    ph = (t / P) % 1.0
    nb = 500; idx = np.minimum((ph * nb).astype(int), nb - 1)
    med = np.array([np.median(y[idx == i]) if np.any(idx == i) else np.nan for i in range(nb)])
    # find two deepest distinct eclipses (primary and secondary)
    i0 = np.nanargmin(med); c0 = (i0 + 0.5) / nb
    # check the profile 0.5 away
    io = (i0 + nb // 2) % nb
    print(tic, which, 'P', P, 'primary phase', round(c0, 4), 'depth', round(1 - med[i0], 4),
          '| opposite phase depth', round(1 - med[io], 4), 'at', round((io + .5) / nb, 4))
    rows = []
    for s in sorted(set(sec)):
        m = (sec == s)
        phs = ph[m]; ys = y[m]
        rel = ((phs - c0 + 0.5) % 1.0) - 0.5
        sel = np.abs(rel) < 0.03
        if sel.sum() < 20:
            continue
        # binned profile with 0.002 phase bins
        edges = np.arange(-0.03, 0.0301, 0.002); ctr = 0.5 * (edges[1:] + edges[:-1])
        profiles = []
        for i in range(len(ctr)):
            mm = sel & (rel >= edges[i]) & (rel < edges[i + 1])
            profiles.append(np.median(ys[mm]) if mm.sum() else np.nan)
        profiles = np.array(profiles)
        base = np.nanmedian(np.concatenate([profiles[:2], profiles[-2:]]))
        w = np.clip(base - profiles, 0, None)
        w[np.isnan(w)] = 0
        if w.sum() <= 0:
            continue
        cen = np.sum(w * ctr) / np.sum(w)
        # bootstrap by resampling residuals about the mean profile
        resid = []
        for i in range(len(ctr)):
            mm = sel & (rel >= edges[i]) & (rel < edges[i + 1])
            if mm.sum():
                resid.extend((ys[mm] - profiles[i]).tolist())
        resid = np.array(resid)
        rng = np.random.default_rng(12345)
        bs = []
        for _ in range(200):
            # resample the binned profile values with noise (draw from residuals)
            sim = profiles + rng.choice(resid, len(profiles))
            ww = np.clip(base - sim, 0, None); ww[np.isnan(ww)] = 0
            if ww.sum() > 0:
                bs.append(np.sum(ww * ctr) / np.sum(ww))
        cstd = np.std(bs) if bs else np.nan
        rows.append(dict(sector=int(s), source=str(typ[m][0]), n_pts=int(sel.sum()),
                         t_mean=float(t[m].mean()), shift_min=float(cen * P * 1440),
                         err_min=float(cstd * P * 1440), depth=float(1 - np.nanmin(profiles)),
                         base=float(base)))
        print(f'  sector {s:4d} n={sel.sum():4d} t={t[m].mean():8.2f} shift={cen*P*1440:+8.2f} +- {cstd*P*1440:5.2f} min  depth={1-np.nanmin(profiles):.3f}')
    out[which] = dict(P=P, c0=float(c0), rows=rows)

json.dump(out, open(f'teams/deepseek3/cache/five_laps/{tic}/timing_tess.json', 'w'), indent=1)
print('saved', f'teams/deepseek3/cache/five_laps/{tic}/timing_tess.json')
