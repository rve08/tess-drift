import requests, json, time, io
import pandas as pd

BASE = 'https://gea.esac.esa.int/tap-server/tap/sync'
SID = '427087807010098048'

def tap(adql, fmt='json', tries=4, timeout=180):
    last = None
    for k in range(tries):
        try:
            r = requests.get(BASE, params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT=fmt,
                                               QUERY=adql, PHASE='RUN'), timeout=timeout)
            if r.status_code != 200:
                print('HTTP', r.status_code, r.text[:500])
            r.raise_for_status()
            return r
        except Exception as e:
            last = e
            print('retry', k, repr(e)[:200], flush=True)
            time.sleep(3 * (k + 1))
    raise RuntimeError(last)

# 1. all columns of the target source
r = tap("SELECT * FROM gaiadr4.gaia_source WHERE source_id = %s" % SID)
open('teams/deepseek3/cache/gaia_source_target.json', 'w').write(r.text)
j = r.json()
cols = [m['name'] for m in j['metadata']]
row = j['data'][0] if j['data'] else None
print('target columns n=', len(cols))
if row:
    d = dict(zip(cols, row))
    keys = ['source_id','ra','dec','l','b','parallax','parallax_error','pmra','pmdec',
            'phot_g_mean_mag','phot_bp_mean_mag','phot_rp_mean_mag','phot_variable_flag',
            'variability_flag_g','ruwe','radial_velocity','teff_gspphot','logg_gspphot',
            'radius_gspphot','mass_gspphot','dist_gspphot','distance_gspphot','ebpminrp_gspphot',
            'ag_gspphot','phot_g_mean_flux','phot_g_mean_flux_error','phot_g_n_obs']
    for k in keys:
        if k in d:
            print(k, '=', d[k])

# 2. neighbours within 40 arcsec
q = """SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec,
 phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, ruwe,
 DISTANCE( POINT('ICRS', ra, dec), POINT('ICRS', 9.490717619498877, 60.37320123367985) ) * 3600 AS sep
 FROM gaiadr4.gaia_source
 WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 9.490717619498877, 60.37320123367985, 0.02))
 ORDER BY sep"""
# CONTAINS circle radius is degrees: 0.02 deg = 72 arcsec
r = tap(q, fmt='csv')
open('teams/deepseek3/cache/gaia_neighbours_72arcsec.csv', 'w').write(r.text)
print('\nneighbours CSV:', len(r.text.splitlines()), 'lines')
print(r.text[:4000])
