import csv
import io
import json
import os

import numpy as np
import pandas as pd

pd.set_option('display.width', 250)
pd.set_option('display.max_columns', 80)
OUT = 'teams/deepseek/cache/old_plates'
for name in ['A_primary', 'B_primary', 'B_neighbour15']:
    j = json.load(open(os.path.join(OUT, name + '_lightcurve.json')))
    rows = list(csv.DictReader(io.StringIO('\n'.join(j))))
    d = pd.DataFrame(rows)
    print('=' * 90)
    print(name, 'rows', len(d))
    for c in ['date_jd', 'magcal_magdep', 'magcal_local_rms', 'limiting_mag_local', 'aflags', 'a2flags',
              'bflags', 'b2flags', 'reject_flag', 'pass_bits', 'local_bin_index', 'magdep_bin', 'time_accuracy_days',
              'series', 'plate_number', 'x_image', 'fwhm_deg', 'blended_mag', 'drad_rms2', 'npoints_local']:
        if c in d.columns:
            x = pd.to_numeric(d[c], errors='coerce')
            nnum = np.isfinite(x).sum()
            print('%-22s nonblank %5d numeric %5d  %s' % (c, (d[c] != '').sum(), nnum,
                  ('min %.4g max %.4g med %.4g' % (np.nanmin(x), np.nanmax(x), np.nanmedian(x)) if nnum else
                   str(d[c].replace('', np.nan).dropna().unique()[:8]))))
    m = pd.to_numeric(d['magcal_magdep'], errors='coerce')
    print('detections (finite magcal_magdep):', np.isfinite(m).sum())
    t = pd.to_numeric(d['date_jd'], errors='coerce')
    print('date range', np.nanmin(t), np.nanmax(t), ' -> years',
          (np.nanmin(t) - 2415020.5) / 365.25 + 1900, (np.nanmax(t) - 2415020.5) / 365.25 + 1900)
    det = d[m.notna()].copy()
    print('detections aflags value counts:', det['aflags'].value_counts().head(12).to_dict())
    print('detections reject_flag:', det['reject_flag'].value_counts().head(10).to_dict())
    print('detections pass_bits:', det['pass_bits'].value_counts().head(10).to_dict())
    print('detections magcal_local_rms describe:')
    print(pd.to_numeric(det['magcal_local_rms'], errors='coerce').describe().to_string())
    print('detections magcal_magdep median/min/max:', np.nanmedian(pd.to_numeric(det['magcal_magdep'], errors='coerce')), pd.to_numeric(det['magcal_magdep'], errors='coerce').min(), pd.to_numeric(det['magcal_magdep'], errors='coerce').max())
    print('series top:', d['series'].value_counts().head(20).to_dict())
