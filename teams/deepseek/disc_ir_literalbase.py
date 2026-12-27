import numpy as np
import pandas as pd

v = pd.read_csv('teams/deepseek/disc_ir_visits.csv')


def wm(m, e):
    w = 1.0 / e ** 2
    return np.sum(w * m) / np.sum(w), 1 / np.sqrt(np.sum(w))


for k in ['A', 'B']:
    for b in ['W1', 'W2']:
        g = v[(v.target == k) & (v.band == b)]
        inn = g[g.in_narrow]
        for label, base in [('literal', g[(~g.in_narrow) & (~g.in_wide)]),
                            ('excl_opp', g[(~g.in_narrow) & (~g.in_wide) & (~g.in_opposite)])]:
            mb, eb = wm(base.mag_wmean.values, base.err_eff.values)
            mi, ei = wm(inn.mag_wmean.values, inn.err_eff.values)
            print(k, b, label, 'nbase', len(base), 'mean %.4f' % mb, 'dmag %.4f +- %.4f' % (mi - mb, np.sqrt(eb ** 2 + ei ** 2)))
        # era NEOWISE only baseline
        base = g[(~g.in_narrow) & (~g.in_wide) & (~g.in_opposite) & (g.tables == 'NEOWISE')]
        mb, eb = wm(base.mag_wmean.values, base.err_eff.values)
        mi, ei = wm(inn.mag_wmean.values, inn.err_eff.values)
        print(k, b, 'NEOWISE-only baseline nbase', len(base), 'mean %.4f' % mb, 'dmag %.4f +- %.4f' % (mi - mb, np.sqrt(eb ** 2 + ei ** 2)))
