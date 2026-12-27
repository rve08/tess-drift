import requests, time, pandas as pd
info = pd.read_csv('teams/deepseek4/star_info.csv', dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
for tic in ['441738417', '170185718', '387107961', '176615103', '187261476', '289335451', '430002604', '431878376']:
    r = info[info.tic == tic].iloc[0]
    q = ("SELECT source_id, ra, dec, phot_g_mean_mag, pmra, pmdec, ruwe FROM gaiadr4.gaia_source "
         "WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%f,%f,0.012)) ORDER BY phot_g_mean_mag" % (r.ra, r.dec))
    for k in range(5):
        try:
            resp = requests.get('https://gea.esac.esa.int/tap-server/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='json', QUERY=q), timeout=180)
            print('\nTIC', tic, 'http', resp.status_code)
            if resp.status_code == 200:
                j = resp.json(); cols = [m['name'] for m in j['metadata']]
                df = pd.DataFrame(j['data'], columns=cols)
                if len(df):
                    import numpy as np
                    df['sep_arcsec'] = np.hypot((df.ra - r.ra) * np.cos(np.radians(r.dec)) * 3600, (df.dec - r.dec) * 3600)
                    print(df.sort_values('phot_g_mean_mag').to_string(index=False))
                else:
                    print('no rows')
                break
            time.sleep(5)
        except Exception as e:
            print('retry', repr(e)[:150]); time.sleep(5)
