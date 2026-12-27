import requests, os, io, pandas as pd, time

OUT = 'cache/disc_spectra/phot'
os.makedirs(OUT, exist_ok=True)
IRSA = 'https://irsa.ipac.caltech.edu/TAP/sync'
targets = {'A': (150.6916509141691, -52.30277619958889),
           'B': (9.490717619498879, 60.373201233679865)}

def run(sql, tag, timeout=180):
    p = os.path.join(OUT, tag + '.csv')
    if os.path.exists(p) and os.path.getsize(p) > 0:
        df = pd.read_csv(p); print('cached', tag, df.shape); return df
    t0 = time.time()
    try:
        r = requests.get(IRSA, params={'QUERY': sql, 'FORMAT': 'csv'}, timeout=timeout)
        print('GET', tag, r.status_code, len(r.text), round(time.time()-t0,1), flush=True)
        if r.status_code == 200 and not r.text.lstrip().startswith('<'):
            with open(p, 'w', encoding='utf-8') as f: f.write(r.text)
            df = pd.read_csv(p); print(' shape', df.shape, list(df.columns)[:15], flush=True)
            return df
        else:
            print(r.text[:300], flush=True)
    except Exception as e:
        print('ERR', tag, repr(e)[:180], flush=True)
    return pd.DataFrame()

def cone(ra, dec, radius_deg):
    return "CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.8f,%.8f,%.8f))=1" % (ra, dec, radius_deg)

for name, (ra, dec) in targets.items():
    for cat, rad in [('twomass_psc', 0.004), ('allwise_p3as_psd', 0.004), ('akari_irc', 0.010),
                     ('akari_fis', 0.02)]:
        run('SELECT * FROM %s WHERE %s' % (cat, cone(ra, dec, rad)), '%s_%s' % (name, cat))
    # neighbour context
    for cat, rad in [('twomass_psc', 0.02), ('allwise_p3as_psd', 0.02), ('akari_irc', 0.03)]:
        run('SELECT * FROM %s WHERE %s' % (cat, cone(ra, dec, rad)), '%s_%s_wide' % (name, cat))

# probe Spitzer table names
sql = "SELECT table_name, description FROM TAP_SCHEMA.tables WHERE LOWER(table_name) LIKE '%mipsgal%' OR LOWER(table_name) LIKE '%glimpse360%'"
try:
    r = requests.get(IRSA, params={'QUERY': sql, 'FORMAT': 'csv'}, timeout=120)
    print('=== mipsgal/glimpse360 tables ===')
    print(r.text[:3000])
except Exception as e: print(e)

# Try Spitzer/GLIMPSE cones
for name, (ra, dec) in targets.items():
    for cat in ['glimpse360c', 'glimpsepropc', 'deepglimpsec']:
        run('SELECT * FROM %s WHERE %s' % (cat, cone(ra, dec, 0.0008)), '%s_%s' % (name, cat), timeout=120)
