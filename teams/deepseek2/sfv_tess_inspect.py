"""Look more closely at the positive TESS T's (130730352, 184312567, 210325050)."""
import numpy as np, pandas as pd
import sfv_lib as L
import sfv_followup_tess as F

for tic in [130730352, 184312567, 210325050]:
    t, m, sec = F.build_lightcurve(tic)
    r, orow = F.get_orbit(tic)
    rng = np.random.default_rng(1)
    P, e, om, Tp, Pd, ed, omd, Tpd = L.sample_params(orow, rng)
    Ppair = float(r.pair_lap_d)
    phi = ((t - Tp) / Ppair) % 1.0
    res, s, nk = L.fit_resid(t, m, phi, None)
    u, tc, sig, du90, du270, use270 = L.phase_geometry(t, P, e, om, Tp, Pd, ed, omd, Tpd)
    print('\n====', tic, 'P', round(P, 2), 'e', round(e, 2), 'Ppair', round(Ppair, 3), 'n', len(t), 's', round(s, 4))
    print('t range', round(t.min(), 1), round(t.max(), 1), 'sigma med', round(np.median(sig), 2))
    # phase bins by outer u
    ub = np.linspace(0, 360, 25)
    ii = np.digitize(((u + 180) % 360) - 180, ub) - 1
    print('outer-phase bin means (deg, n, mean res):')
    for b in range(24):
        k = ii == b
        if k.sum() >= 30:
            print('  %4.0f %5d %+.5f' % (-180 + b * 15, k.sum(), res[k].mean()), 'SIG' if (k.mean() > 0) else '')
    # per-conjunction
    print('conjunctions:')
    for uc in np.unique(np.round(tc, 2)):
        k = np.round(tc, 2) == uc
        inw = np.abs(t - tc) < 2 * sig + 0.5
        # the subset near this conjunction
        kk = inw & (np.abs(t - uc) < P / 2)
        print('  tc %.1f n_in %d mean %+.4f ; narrow .5d n %d mean %+.4f' % (
            uc, kk.sum(), res[kk].mean() if kk.sum() else np.nan,
            (np.abs(t - uc) < 0.5).sum(), res[np.abs(t - uc) < 0.5].mean() if (np.abs(t - uc) < 0.5).sum() else np.nan))
    # per sector
    for sc in np.unique(sec):
        k = sec == sc
        print('  sector', sc, 'n', k.sum(), 't %.1f-%.1f' % (t[k].min(), t[k].max()),
              'meanres %.5f' % res[k].mean(), 'mean-in %.5f' % (res[k & (np.abs(t - tc) < 2 * sig + 0.5)].mean() if (k & (np.abs(t - tc) < 2 * sig + 0.5)).sum() else np.nan),
              'n_in', (k & (np.abs(t - tc) < 2 * sig + 0.5)).sum())
    # time-binned means
    print('time bins:')
    edges = np.linspace(t.min(), t.max(), 9)
    for j in range(8):
        k = (t >= edges[j]) & (t < edges[j + 1])
        print('  %.1f-%.1f n %d mean %+.5f med %+.5f' % (edges[j], edges[j + 1], k.sum(), res[k].mean(), np.median(res[k])))
