"""Constrained anti-phase light-travel-only variant at the best general fit.

delta_B = -q * delta_A (same Keplerian shape, q>0).  Compares its chi2 with
the general independent-coefficient model at the same best (P,e,phi).
"""
import os
import sys
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import five_laps_fitlib as F
import five_laps_summary as S
import five_laps_lib as L

TEAM = os.path.dirname(os.path.abspath(__file__))


def main():
    summ = pd.read_csv(os.path.join(TEAM, 'five_laps_summary.csv'), dtype={'tic': str}).set_index('tic')
    rows = []
    for tic in S.TICS:
        df = pd.read_csv(os.path.join(TEAM, f'five_laps_times_{tic}.csv'), dtype={'tic': str})
        pd_ = S.prepare(df, tic)
        row = summ.loc[tic]
        P, e, phi, cbg = float(row['P']), float(row['e']), float(row['phi']), float(row['chi2_best'])
        nA = pd_['A']['B'].shape[1]; nB = pd_['B']['B'].shape[1]
        rowsA = len(pd_['A']['t']); rowsB = len(pd_['B']['t'])
        bA = F.design_pair(pd_['A'], P, e, phi); bB = F.design_pair(pd_['B'], P, e, phi)
        y = np.r_[pd_['A']['y'], pd_['B']['y']]
        sig = np.r_[pd_['A']['sig'], pd_['B']['sig']]

        def chi(q):
            X = np.zeros((rowsA + rowsB, nA + nB + 2))
            X[:rowsA, :nA] = pd_['A']['B']; X[:rowsA, nA + nB:] = bA[:, nA:]
            X[rowsA:, nA:nA + nB] = pd_['B']['B']; X[rowsA:, nA + nB:] = -q * bB[:, nB:]
            co, c2 = L.weighted_fit(X, y, sig)
            return c2

        qs = np.geomspace(0.01, 20, 80)
        vals = np.array([chi(q) for q in qs])
        j = int(vals.argmin())
        r = minimize_scalar(chi, bounds=(max(0.001, qs[max(0, j - 2)]),
                                         qs[min(len(qs) - 1, j + 2)]), method='bounded')
        c2a = min(r.fun, vals[j]); q = r.x if r.fun < vals[j] else qs[j]
        rows.append(dict(tic=tic, P=P, e=e, phi=phi, q_anti=float(q),
                         chi2_general=cbg, chi2_antiphase=float(c2a),
                         dchi2_anti_minus_general=float(c2a - cbg),
                         dchi2_anti_vs_baseline=float(row['chi2_base'] - c2a)))
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(TEAM, 'five_laps_antiphase.csv'), index=False)


if __name__ == '__main__':
    main()
