"""Parse the ASAS-3 light curve file into per-dataset tables and inspect them."""
import os
import re

import numpy as np
import pandas as pd

TEAM = 'teams/deepseek'
FN = os.path.join(TEAM, 'cache/old_plates/asas3_A_lightcurve.txt')
RA, DEC = 150.6917, -52.3028


def parse(fn):
    lines = open(fn, encoding='utf-8', errors='replace').read().splitlines()
    blocks = []
    cur = None
    header = None
    for ln in lines:
        if ln.startswith('#dataset='):
            if cur is not None:
                blocks.append(cur)
            cur = dict(meta={}, rows=[])
        if cur is None:
            continue
        if ln.startswith('#') and '=' in ln and not ln.startswith('#dataset='):
            k, v = ln[1:].split('=', 1)
            cur['meta'][k.strip()] = v.strip()
        elif ln.startswith('#') and 'HJD' in ln:
            header = ln[1:].split()
            cur['columns'] = header
        elif ln and not ln.startswith('#') and cur is not None:
            cur['rows'].append(ln)
    if cur is not None:
        blocks.append(cur)
    return blocks


blocks = parse(FN)
print('blocks', len(blocks))
for i, b in enumerate(blocks):
    m = b['meta']
    ra = float(m['ra'].split()[0]) * 15 if ':' not in m['ra'].split()[0] and float(m['ra'].split()[0]) < 24 else float(m['ra'].split()[0])
    # #ra is in hours with second part hh:mm:ss.s
    ra_deg = float(m['ra'].split()[0]) * 15
    dec = float(m['dec'].split()[0])
    sep = np.hypot((ra_deg - RA) * np.cos(np.radians(DEC)), dec - DEC) * 3600
    cols = b.get('columns', [])
    print(i, m.get('dataset'), m.get('desig'), m.get('ra'), m.get('dec'), 'sep %.1f' % sep, 'ndata', m.get('ndata'),
          'rows', len(b['rows']), 'cols', cols)
    if b['rows']:
        print('  first', b['rows'][0])
        print('  last ', b['rows'][-1])
