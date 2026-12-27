import csv, io, json
import numpy as np

T = {'A': (150.6917, -52.3028), 'B': (9.4907176, 60.3732012)}
for key, (ra, dec) in T.items():
    j = json.load(open(f'teams/deepseek/cache/old_plates/{key}_querycat.json'))
    rows = list(csv.DictReader(io.StringIO('\n'.join(j))))
    print('=' * 80)
    print(key, 'n candidates', len(rows))
    for r in rows:
        r['sep'] = np.hypot((float(r['ra_deg']) - ra) * np.cos(np.radians(dec)),
                            float(r['dec_deg']) - dec) * 3600
    for r in sorted(rows, key=lambda x: x['sep']):
        print('%-16s ref %-16s gsc %-9s sep %6.2f  ra %.6f dec %.6f stdmag %6s color %4s class %s vflag %s magflag %s nummatch %s' % (
            r['ref_text'], r['ref_number'], r['gsc_bin_index'], r['sep'], float(r['ra_deg']), float(r['dec_deg']),
            r['stdmag'], r['color'], r['class'], r['v_flag'], r['mag_flag'], r['num_matches']))
