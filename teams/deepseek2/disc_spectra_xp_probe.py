import requests, time, os

base = 'https://gea.esac.esa.int/data-server/data'
sid = 5404908173836312448
os.makedirs('cache/disc_spectra/gaia', exist_ok=True)
tests = []
for typ in ['MEAN_SPECTRUM_XP', 'MEAN_SPECTRUM_XP_SAMPLED', 'EPOCH_SPECTRUM_XP', 'MEAN_SPECTRA_XP']:
    for ds in ['DATAMODEL_GAIA', 'DATAMODEL_STANDARD', 'RAW', 'INDIVIDUAL']:
        tests.append((typ, ds, 'csv'))
# only try subset to avoid long waits
tests = [('MEAN_SPECTRUM_XP', 'DATAMODEL_GAIA', 'csv'),
         ('MEAN_SPECTRUM_XP', 'DATAMODEL_GAIA', 'fits'),
         ('MEAN_SPECTRUM_XP_SAMPLED', 'DATAMODEL_STANDARD', 'csv'),
         ('EPOCH_SPECTRUM_XP', 'DATAMODEL_STANDARD', 'csv'),
         ('MEAN_SPECTRA_XP', 'DATAMODEL_STANDARD', 'csv')]
for typ, ds, fmt in tests:
    params = dict(ID=str(sid), RELEASE='Gaia DR4', RETRIEVAL_TYPE=typ, FORMAT=fmt, DATA_STRUCTURE=ds)
    t0 = time.time()
    try:
        r = requests.get(base, params=params, timeout=(15, 45), stream=True)
        first = next(r.iter_content(500), b'')
        print(typ, ds, fmt, r.status_code, r.headers.get('content-type'), round(time.time()-t0, 1), len(first), repr(first[:180]), flush=True)
        if r.status_code == 200 and len(first) >= 400:
            out = 'cache/disc_spectra/gaia/test_%s_%s.%s' % (typ, ds, fmt)
            with open(out, 'wb') as f:
                f.write(first)
                for chunk in r.iter_content(65536):
                    f.write(chunk)
            print('  saved', out, os.path.getsize(out), flush=True)
        r.close()
    except Exception as e:
        print(typ, ds, fmt, 'ERR', repr(e)[:150], round(time.time()-t0, 1), flush=True)
