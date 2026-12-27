import os, sys, json, glob
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
TEAM = os.path.abspath('teams/deepseek4')
sys.path.insert(0, TEAM)
import search_lib
info = pd.read_csv(os.path.join(TEAM, 'unsearched_ranked.csv'), dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
info = info.set_index('tic')
C = pd.read_csv(os.path.join(TEAM, 'edge_candidates.csv'), dtype={'tic': str})
C = C[C.rep < 0.5]
os.makedirs(os.path.join(TEAM, 'plots'), exist_ok=True)
for tic, g in C.groupby('tic'):
    P = float(info.loc[tic, 'pair_lap_d'])
    S = search_lib.load_star(tic)
    Cc = search_lib.clean(S, P)
    Z = search_lib.signal(Cc)
    # dict by sector: t, r
    for i, d in g.sort_values('t').iterrows():
        sec = int(d.sector)
        x = None
        for xc in Cc:
            if xc[0] == sec:
                x = xc; break
        if x is None:
            continue
        t, r = x[1], x[2]
        tc = float(d.t); L = float(d.L_h) / 24
        win = max(1.0, 1.5 * L)
        k = abs(t - tc) < win
        if k.sum() < 10:
            k = abs(t - tc) < 3.0
        fig, ax = plt.subplots(2, 1, figsize=(12, 6), sharex=True)
        ax[0].plot(t[k], r[k], '.', ms=3, color='C0')
        ax[0].axvline(tc - L / 2, color='r', ls='--', lw=0.8)
        ax[0].axvline(tc + L / 2, color='r', ls='--', lw=0.8)
        ax[0].set_ylabel('residual')
        ax[0].set_title(f'TIC {tic} sector {sec} t={tc:.3f} L={L*24:.1f}h depth={d.depth*100:.1f}% z={d.z:.0f} p={d.p_emp:.3f}')
        # raw sector full
        s = [q for q in S if q['sector'] == sec][0]
        ax[1].plot(s['t'], s['flux'], '.', ms=1, color='0.5')
        ax[1].axvline(tc - L / 2, color='r', ls='--', lw=0.8)
        ax[1].axvline(tc + L / 2, color='r', ls='--', lw=0.8)
        ax[1].set_ylabel('raw flux')
        ax[1].set_xlabel('BTJD')
        fig.tight_layout()
        fn = os.path.join(TEAM, 'plots', f'{tic}_s{sec:03d}_{tc:.2f}.png')
        fig.savefig(fn, dpi=110)
        plt.close(fig)
        print(fn)
