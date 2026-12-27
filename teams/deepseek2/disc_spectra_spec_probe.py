import requests, time, os, sys

os.makedirs('cache/disc_spectra/gaia', exist_ok=True)
base = 'https://gea.esac.esa.int/data-server/data'
for sid in [5404908173836312448, 427087807010098048]:
    for typ in ['MEAN_SPECTRUM_XP']:
        out = 'cache/disc_spectra/gaia/%s_%s.bin' % (sid, typ)
        if os.path.exists(out) and os.path.getsize(out) > 1000:
            print('cached', out, os.path.getsize(out)); continue
        params = dict(ID=str(sid), RELEASE='Gaia DR4', RETRIEVAL_TYPE=typ, FORMAT='csv', DATA_STRUCTURE='DATAMODEL_STANDARD')
        t0 = time.time()
        try:
            r = requests.get(base, params=params, timeout=(30, 240), stream=True)
            print('status', sid, typ, r.status_code, r.headers.get('content-type'), round(time.time()-t0,1), flush=True)
            if r.status_code == 200:
                with open(out, 'wb') as f:
                    for chunk in r.iter_content(1024*64):
                        f.write(chunk)
                    print('saved', out, os.path.getsize(out), round(time.time()-t0,1), flush=True)
            else:
                print(r.text[:500], flush=True)
            r.close()
        except Exception as e:
            print('ERR', sid, typ, repr(e)[:200], round(time.time()-t0,1), flush=True)
