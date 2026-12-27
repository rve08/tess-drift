"""Derived numbers for the five-laps report (correlations, pull/LTT split,
chi2 at the claimed period)."""
import os
import sys
import json
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import five_laps_fitlib as F

TEAM = os.path.dirname(os.path.abspath(__file__))
PGRID = np.geomspace(40.0, 6000.0, 140)
EGRID = np.linspace(0.0, 0.85, 18)
PHIGRID = np.linspace(0.0, 2 * np.pi, 24, endpoint=False)
TICS = ['271186951', '414475823', '466187603', '29046597', '458740670']
CLAIM = {'271186951': 488.22, '414475823': 1149.99, '466187603': 2507.76,
         '29046597': 3080.26, '458740670': 245.66}


def prepare(df, tic):
    gs = {}; t0 = None
    for pair in 'AB':
        g, d = F.prepare_pair(df, tic, pair, t0=t0)
        if t0 is None and len(g):
            t0 = float(np.mean(g.t_ref))
        gs[pair] = (g, d)
    pd_ = {}
    for pair in 'AB':
        g, d = gs[pair]
        d['B'] = F.build_baseline(d['t'], d['is_tess'], d['is_v'], t0)
        d['t0'] = t0
        pd_[pair] = d
    return pd_


def refine_fixed_P(pairdata, P, e0, phi0):
    pairs = list(pairdata.values())

    def resid(th):
        e, phi = th
        out = []
        for d in pairs:
            X = F.design_pair(d, P, e, phi)
            w = 1.0 / d['sig']
            co, *_ = np.linalg.lstsq(X * w[:, None], d['y'] * w, rcond=None)
            out.append((d['y'] - X @ co) * w)
        return np.concatenate(out)

    sol = least_squares(resid, [float(np.clip(e0, 0, 0.84)), float(phi0)],
                        bounds=([0.0, -np.inf], [0.85, np.inf]), max_nfev=400,
                        xtol=1e-11, ftol=1e-11)
    return float(sol.fun @ sol.fun), float(sol.x[0]), float(sol.x[1])


def main():
    rows = []
    for tic in TICS:
        df = pd.read_csv(os.path.join(TEAM, f'five_laps_times_{tic}.csv'), dtype={'tic': str})
        pairdata = prepare(df, tic)
        out, _, total = F.fit_laps(df, tic, PGRID, EGRID, PHIGRID, verbose=False)
        t0 = pairdata['A']['t0']
        tg = np.linspace(min(pairdata['A']['t'].min(), pairdata['B']['t'].min()),
                         max(pairdata['A']['t'].max(), pairdata['B']['t'].max()), 2000)
        M = 2 * np.pi * (tg - t0) / out['P'] + out['phi']
        E = F.kepler_E(M, out['e'])
        b1 = np.cos(E) - out['e']; b2 = np.sqrt(1 - out['e'] ** 2) * np.sin(E)
        orbit = {}
        for p in 'AB':
            co = out['best_coefs'][p]
            nB = pairdata[p]['B'].shape[1]
            orbit[p] = co[nB] * b1 + co[nB + 1] * b2
        c = float(np.corrcoef(orbit['A'], orbit['B'])[0, 1])
        common = 0.5 * (orbit['A'] + orbit['B'])
        anti = 0.5 * (orbit['A'] - orbit['B'])
        ampA = 0.5 * (orbit['A'].max() - orbit['A'].min())
        ampB = 0.5 * (orbit['B'].max() - orbit['B'].min())
        rmsA = float(np.sqrt(np.mean(orbit['A'] ** 2)))
        rmsB = float(np.sqrt(np.mean(orbit['B'] ** 2)))
        rmsC = float(np.sqrt(np.mean(common ** 2)))
        rmsX = float(np.sqrt(np.mean(anti ** 2)))
        chi2red = out['chi2_red']
        scale = float(np.sqrt(max(1.0, chi2red)))
        # chi2 at the claimed period, e/phi re-optimized
        c2c, ec, phic = refine_fixed_P(pairdata, CLAIM[tic], out['e'], out['phi'])
        # try other starts too
        best_fixed = c2c
        for e_try in (0.0, 0.25, 0.5, 0.75):
            c2a, ea, pha = refine_fixed_P(pairdata, CLAIM[tic], e_try, out['phi'])
            if c2a < best_fixed:
                best_fixed, ec, phic = c2a, ea, pha
        row = dict(tic=tic, n_A=out['n_A'], n_B=out['n_B'],
                   P=out['P'], P_err=out['P_err'], P_err_scaled=out['P_err'] * scale,
                   e=out['e'], e_err=out['e_err'], phi=out['phi'],
                   chi2_base=out['chi2_base'], chi2_best=out['chi2_best'],
                   dchi2=out['dchi2'], chi2_red=chi2red, scale=scale,
                   alt_P=out['alt_P'], alt_e=out['alt_e'],
                   alt_dchi2=out['dchi2'] - (out['chi2_base'] - out['alt_chi2']),
                   alt_gap=out['alt_chi2'] - out['chi2_best'],
                   alt_gap_scaled=(out['alt_chi2'] - out['chi2_best']) / max(1.0, chi2red),
                   corr_AB=c, ampA_s=ampA, ampB_s=ampB, amp_ratio=ampB / ampA,
                   rms_A=rmsA, rms_B=rmsB, rms_common=rmsC, rms_anti=rmsX,
                   claim_P=CLAIM[tic], claim_e=ec, chi2_at_claim=best_fixed,
                   dchi2_at_claim=best_fixed - out['chi2_best'],
                   dchi2_best_vs_claim=out['chi2_best'] - best_fixed)
        rows.append(row)
        print(tic, 'P %.1f +- %.1f (scaled %.1f) e %.2f chi2red %.2f alt %.1f gap %.1f (scaled %.1f) corr %.2f '
              'rms A/B %.0f/%.0f common %.0f anti %.0f | claim %.1f dchi2 %.1f' % (
                  row['P'], row['P_err'], row['P_err_scaled'], row['e'], row['chi2_red'],
                  row['alt_P'], row['alt_gap'], row['alt_gap_scaled'], c, rmsA, rmsB, rmsC, rmsX,
                  CLAIM[tic], row['dchi2_at_claim']), flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(TEAM, 'five_laps_summary.csv'), index=False)


if __name__ == '__main__':
    main()
