import requests, io, os, pandas as pd, time

OUT = 'cache/disc_spectra/vizier'
os.makedirs(OUT, exist_ok=True)
TAP = 'https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync'
targets = {'A': (150.6916509141691, -52.30277619958889),
           'B': (9.490717619498879, 60.373201233679865)}

def get(sql, timeout=180):
    return requests.post(TAP, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': sql}, timeout=timeout)

print('=== catalog names ===')
for pat in ['iphas', 'vphas', 'lamost']:
    r = get("SELECT table_name, description FROM TAP_SCHEMA.tables WHERE LOWER(table_name) LIKE '%%%s%%' OR LOWER(description) LIKE '%%%s%%'" % (pat, pat))
    print('---', pat, r.status_code, len(r.text))
    print(r.text[:4000])

def cone(ra, dec, rad):
    return "CONTAINS(POINT('ICRS',RAJ2000,DEJ2000),CIRCLE('ICRS',%.8f,%.8f,%.8f))=1" % (ra, dec, rad)

def val(last):
    return '1' if last == 1 else '(1=1)'  # unused

# exact queries for known catalogs
cats = {
 'iphas2': 'II/321/iphas2',
 'vphas': 'II/358/vphas',
 'twomass': 'II/246/out',
 'akari': 'II/298/akari',
 'allwise': 'II/328/allwise',
 # lamost candidate catalogs added after listing if needed
}
for name, (ra, dec) in targets.items():
    for tag, table in cats.items():
        # use RAJ2000/DEJ2000 if exist; some catalogs use RA_ICRS / DE_ICRS; try fallback later
        sql = 'SELECT TOP 20 * FROM "%s" WHERE CONTAINS(POINT(\'ICRS\',RAJ2000,DEJ2000),CIRCLE(\'ICRS\',%.8f,%.8f,0.005))=1' % (table, ra, dec)
        try:
            r = get(sql)
            ok = r.status_code == 200 and not r.text.lstrip().startswith('<')
            print('---', name, tag, r.status_code, len(r.text), 'ok', ok)
            if ok:
                p = os.path.join(OUT, '%s_%s.csv' % (name, tag))
                open(p, 'w', encoding='utf-8').write(r.text)
                df = pd.read_csv(p)
                print(' shape', df.shape, 'cols', list(df.columns)[:40])
                if len(df): print(df.head(3).to_string()[:3000])
            else:
                print(r.text[:400])
        except Exception as e: print('ERR', name, tag, repr(e)[:160])
