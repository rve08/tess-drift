"""Neighbours within 12 arcsec of both targets (WISE / AllWISE / 2MASS)."""
import io

import numpy as np
import pandas as pd
import requests

URL = 'https://irsa.ipac.caltech.edu/TAP/sync'
T = {'A': (150.6917, -52.3028), 'B': (9.4907176, 60.3732012)}
pd.set_option('display.width', 400)
pd.set_option('display.max_columns', 80)

show = ['cntr', 'ra', 'dec', 'sep_arcsec', 'w1mpro', 'w1sigmpro', 'w2mpro', 'w2sigmpro',
        'w3mpro', 'w3sigmpro', 'w4mpro', 'w4sigmpro', 'ph_qual', 'cc_flags', 'nb', 'na',
        'w1sat', 'w2sat', 'w3sat', 'w4sat', 'ext_flg', 'var_flg', 'w1cc_map_str', 'w2cc_map_str',
        'j_m_2mass', 'h_m_2mass', 'k_m_2mass', 'r_2mass', 'w1flux', 'w2flux', 'w1snr', 'w2snr',
        'w1mpro_ep', 'w2mpro_ep']

for key, (ra, dec) in T.items():
    q = (f"SELECT * FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS',ra,dec),"
         f"CIRCLE('ICRS',{ra},{dec},{12/3600.0}))=1")
    r = requests.get(URL, params=dict(QUERY=q, FORMAT='CSV'), timeout=180)
    print('===', key, 'allwise within 12 arcsec', r.status_code, len(r.text.splitlines()) - 1)
    d = pd.read_csv(io.StringIO(r.text))
    d['sep_arcsec'] = np.hypot((d.ra - ra) * np.cos(np.radians(dec)), d.dec - dec) * 3600
    d = d.sort_values('sep_arcsec')
    cols = [c for c in show if c in d.columns]
    print(d[cols].to_string(index=False))
    d.to_csv(f'teams/deepseek/cache/disc_ir/{key}_allwise_neighbours_12arcsec.csv', index=False)

    # 2MASS catalog is not in IRSA TAP; its JHK are in the AllWISE row above (j_m_2mass ...).
