import urllib.request, urllib.parse, time, re, io, zipfile, os
import pandas as pd, numpy as np

CANDS = [
    '6761074883886230016',  # G=6.64, P=1.4517d, z_odd=-8.6, z_even=-19.7, outer=342.8d
    '6243197244960789888',  # G=12.00, P=2.9493d, z_odd=-4.4, d2/d1=0.30, 3 visits in 1 night!
    '2169847886307673472',  # G=12.06, P=4.6764d, z_odd=-10.8, d1=1.25 mag
    '5845606178173190272',  # G=7.80, P=2.1237d, z_odd=-7.0 (u<0.95), vbroad=168
    '426187238263273344',   # G=11.97, P=0.8488d, z_odd=-4.4, z_even=-4.8
    '316730580832862080',   # G=9.65, P=4.7833d, z_even=-7.0, d2/d1=0.16, scat=0.63!
    '3737730061399511936',  # G=12.08, P=2.8880d, z_even=+6.4, d2/d1=0.27
    '4054252452283369984',  # G=11.35, P=2.1926d, z_even=-5.4, d2/d1=0.11
    '3200137083794043264',  # G=12.71, P=2.8064d, z_even=+5.0, d2/d1=0.26
    '2029662352793694208',  # G=12.19, P=2.8323d, z_even=-9.0, d2/d1=0.34
    '2041725958153906176',  # G=11.23, P=2.1144d, z_even=+5.7, d2/d1=0.29
    '5715735884751813248',  # G=10.68, P=3.1555d, z_even=-5.1, outer=1644d
    '6080781510473583616',  # G=11.60, P=2.7855d, z_even=+5.1, outer=1859d
    '5332344765776480896',  # G=12.01, P=1.7400d, z_even=-4.7, outer=458d
    '5796631967425008512',  # G=11.90, P=34.086d, d1=1.35, d2=0.18
]

# Use synchronous TAP for tiny 15-ID queries!
TAP_SYNC = 'https://gea.esac.esa.int/tap-server/tap/sync'
def tap_sync(sql):
    data = urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=sql)).encode('utf-8')
    req = urllib.request.Request(TAP_SYNC, data=data)
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read().decode('utf-8')

os.makedirs('teams/gemini/cache/gaia', exist_ok=True)
id_list = ','.join(CANDS)

print('1. gaiadr4.gaia_source:')
try:
    q_src = tap_sync(f"SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe,radial_velocity,radial_velocity_error,rv_nb_transits,vbroad FROM gaiadr4.gaia_source WHERE source_id IN ({id_list})")
    open('teams/gemini/cache/gaia/cands_source.csv', 'w', encoding='utf-8').write(q_src)
    print(q_src)
except Exception as e:
    print('gaia_source err:', e)

print('2. gaiadr4.nss_two_body_orbit:')
try:
    q_nss = tap_sync(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({id_list})")
    open('teams/gemini/cache/gaia/cands_nss.csv', 'w', encoding='utf-8').write(q_nss)
    print(q_nss)
except Exception as e:
    print('nss err:', e)

print('3. gaiadr4.nss_acceleration_astro:')
try:
    q_acc = tap_sync(f"SELECT * FROM gaiadr4.nss_acceleration_astro WHERE source_id IN ({id_list})")
    open('teams/gemini/cache/gaia/cands_acc.csv', 'w', encoding='utf-8').write(q_acc)
    print(q_acc)
except Exception as e:
    print('acc err:', e)
