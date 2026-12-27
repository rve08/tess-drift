import numpy as np
import pandas as pd

from plate_vec import CFG, WINDOWS, canonical_check

for name in ['A', 'B']:
    d = pd.read_csv(f'teams/deepseek/plate_good_{name}_primary.csv')
    t = d.date_jd.values - 2457000.0
    m = d.magcal_magdep.values
    af = d.aflags.values.astype(np.int64)
    masks = {}
    masks['primary'] = np.ones(len(d), bool)
    if name == 'B':
        masks['no_CASE_B_blend(bit20)'] = (af & (1 << 20)) == 0
        masks['no_defect(bit25)'] = (af & (1 << 25)) == 0
        masks['no_badplate(bit7)'] = (af & (1 << 7)) == 0
        masks['no_bit7_20_25'] = (af & ((1 << 7) | (1 << 20) | (1 << 25))) == 0
        masks['only_bit19'] = af == (1 << 19)
        masks['no_blendedmag'] = d.blended_mag.isna().values
    for mn, mk in masks.items():
        if mk.sum() < 20:
            print(name, mn, 'N', mk.sum(), 'skip')
            continue
        for wn, wf in WINDOWS[name].items():
            res, sw = canonical_check(t[mk], m[mk], name, wn, wf, CFG[name], nwrong=1000,
                                      seed=2468, tag=mn)
            print('%s %-22s %-7s N=%3d Sobs %.2f dP %.2f D %.3f nin %d p %.4f pnom %.4f' % (
                name, mn, wn, mk.sum(), res['S_obs'], res['dP_best'], res['D_best'], res['n_in_best'],
                res['p'], res['p_nom']))
