"""Apply the pre-registered good-point cuts to the DASCH light curves and
inspect the basic sample (no search yet).  Rule: rule_old_plates.md.
"""
import csv
import io
import json
import os

import numpy as np
import pandas as pd

OUT = 'teams/deepseek/cache/old_plates'
TEAM = 'teams/deepseek'
BAD_AFLAGS = 64 + 2048 + 4096 + 8192 + 32768


def load(name):
    j = json.load(open(os.path.join(OUT, name + '_lightcurve.json')))
    rows = list(csv.DictReader(io.StringIO('\n'.join(j))))
    d = pd.DataFrame(rows)
    for c in ['date_jd', 'magcal_magdep', 'magcal_local_rms', 'limiting_mag_local', 'aflags', 'a2flags',
              'bflags', 'b2flags', 'reject_flag', 'time_accuracy_days', 'fwhm_deg', 'drad_rms2',
              'blended_mag', 'npoints_local', 'x_image']:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors='coerce')
    return d


def good(d):
    ok = np.isfinite(d['date_jd']) & np.isfinite(d['magcal_magdep']) & np.isfinite(d['magcal_local_rms'])
    ok &= d['magcal_local_rms'] > 0
    ok &= (d['aflags'].fillna(0).astype('int64') & BAD_AFLAGS) == 0
    ok &= d['reject_flag'].fillna(0) == 0
    ok &= d['magcal_local_rms'] <= 0.5
    return ok


if __name__ == '__main__':
    for name in ['A_primary', 'B_primary', 'B_neighbour15']:
        d = load(name)
        det = np.isfinite(d['magcal_magdep'])
        ok = good(d)
        g = d[ok].copy()
        print('=' * 80)
        print(name, 'rows', len(d), 'detections', det.sum(), 'good after cuts', len(g))
        if len(g) == 0:
            continue
        print('years %.1f - %.1f' % ((g.date_jd.min() - 2415020.5) / 365.25 + 1900,
                                     (g.date_jd.max() - 2415020.5) / 365.25 + 1900))
        print('mag median %.3f std %.3f min %.2f max %.2f' % (g.magcal_magdep.median(), g.magcal_magdep.std(),
                                                             g.magcal_magdep.min(), g.magcal_magdep.max()))
        print('rms median %.3f' % g.magcal_local_rms.median())
        print('reject_flag good:', g.reject_flag.value_counts().head().to_dict())
        print('aflags good:', g.aflags.value_counts().head().to_dict())
        # tricky: aflags may be float due NaN
        print('kept per step: aflags pass %d, reject pass %d, rms pass %d' % (
            ((d.aflags.fillna(0).astype('int64') & BAD_AFLAGS) == 0).sum(),
            (d.reject_flag.fillna(0) == 0).sum(),
            (d.magcal_local_rms <= 0.5).sum()))
        g.to_csv(os.path.join(TEAM, 'plate_good_' + name + '.csv'), index=False)
