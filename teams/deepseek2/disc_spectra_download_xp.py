import requests, time, os

base = 'https://gea.esac.esa.int/data-server/data'
os.makedirs('cache/disc_spectra/gaia', exist_ok=True)
for sid in [5404908173836312448, 427087807010098048]:
    out = 'cache/disc_spectra/gaia/%s_EPOCH_SPECTRUM_XP.csv' % sid
    if os.path.exists(out) and os.path.getsize(out) > 5000:
        print('cached', out, os.path.getsize(out)); continue
    params = dict(ID=str(sid), RELEASE='Gaia DR4', RETRIEVAL_TYPE='EPOCH_SPECTRUM_XP', FORMAT='csv', DATA_STRUCTURE='DATAMODEL_STANDARD')
    t0 = time.time()
    try:
        r = requests.get(base, params=params, timeout=(30, 300), stream=True)
        print(sid, r.status_code, r.headers.get('content-type'), r.headers.get('content-length'), round(time.time()-t0,1), flush=True)
        if r.status_code == 200:
            with open(out, 'wb') as f:
                for chunk in r.iter_content(1024*128):
                    f.write(chunk)
            print('saved', out, os.path.getsize(out), round(time.time()-t0,1), flush=True)
        else:
            print(r.text[:500], flush=True)
        r.close()
    except Exception as e:
        print('ERR', sid, repr(e)[:200], round(time.time()-t0,1), flush=True)
