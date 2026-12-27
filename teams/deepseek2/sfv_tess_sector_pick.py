"""Pick a QLP sector for the TESS check: the sector covering the most outer-orbit line-up dates."""
import numpy as np, pandas as pd
import sfv_lib as L
OUT = L.OUT
dates = pd.read_csv(OUT / 'gaia_dates_1554.csv').set_index('gaia_dr4')

def sector_window(s):
    a = 1325.0 + (s - 1) * 27.4
    return a, a + 27.4

def lining_times(P, e, om, Tp, t0, t1):
    ev = []
    for u in (np.pi / 2, 3 * np.pi / 2):
        t0c = float(L.conj_time(u, P, e, om, Tp))
        n = np.arange(np.floor((t0 - t0c) / P) - 1, np.ceil((t1 - t0c) / P) + 1)
        for tt in t0c + n * P:
            if t0 <= tt <= t1:
                ev.append((tt, u))
    return ev

if __name__ == '__main__':
    stars = [167389970, 294001292, 130730352, 189151409, 256366514]
    for tic in stars:
        p = OUT / f'sfv_tess_products_{tic}.csv'
        try: d = pd.read_csv(p)
        except Exception: d = pd.read_csv(OUT / f'sfv_tess_products_{tic}_cone.csv')
        d = d[(d.dataproduct_type == 'timeseries') & (d.target_name.astype(str) == str(tic))]
        q = d[d.provenance_name == 'QLP']
        row = dates.loc[int(q.iloc[0].gaia_dr4)] if 'gaia_dr4' in q.columns else None
        # use the dates row by tic
        r = dates[dates.tic == tic].iloc[0]
        P, e, om, Tp = float(r.P), float(r.e), np.radians(r.omega_deg), float(r.Tp_btjd)
        print('\n', tic, 'P', round(P, 2), 'e', round(e, 2), 'G', r.G)
        for i, qq in q.iterrows():
            s = int(qq.sequence_number)
            a, b = sector_window(s)
            ev = lining_times(P, e, om, Tp, a - 1, b + 1)
            print('  sec', s, 'exp', qq.t_exptime, 'window', round(a, 1), round(b, 1), 'lineups', len(ev),
                  [round(x[0], 1) for x in ev])
