"""Quadratic-null clock-only scan (addendum 1) for all ten stars."""
import sys, time
import pandas as pd
import kte_clock as C

SH = 'teams/deepseek2/kill_the_eight_shifts.csv'
OUT = 'teams/deepseek2/kill_the_eight_clock_quad.csv'
s = pd.read_csv(SH, dtype={'tic': str})
tics = list(dict.fromkeys(s.tic.astype(str)))
try:
    old = pd.read_csv(OUT, dtype={'tic': str})
except Exception:
    old = pd.DataFrame()
rows = []
for tic in tics:
    d = s[(s.tic.astype(str) == tic) & (s.flux == 'SAP_FLUX')].reset_index(drop=True)
    t0 = time.time()
    out, gains, periods, chunks = C.scan(tic, 'SAP_FLUX', d, nfake=500, deg=2)
    rows.append(out)
    print('quad', tic, 'P', round(out['P_clock'], 2), 'gain', round(out['gain'], 1),
          'p', round(out['p_clock'], 4), 'time', round(time.time() - t0, 1), flush=True)
    print('   tops', [(round(p, 2), round(g, 0)) for p, g in out['top_peaks'][:6]], flush=True)
    pd.DataFrame(rows).to_csv(OUT, index=False)
print('saved', OUT)
