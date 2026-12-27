import requests, time
params = dict(ra=298.06383, dec=37.00159, y=11, x=11, sector=81)
for base in ['https://mast.stsci.edu/tesscut/api/v0.1/astrocut', 'https://mast.stsci.edu/tesscut/api/v0.1/astrocut/']:
    try:
        r = requests.get(base, params=params, timeout=(30, 300), stream=True)
        print(base, r.status_code, r.headers.get('content-type'), r.headers.get('content-length'), flush=True)
        chunk = next(r.iter_content(200), b'')
        print(' first', chunk[:200])
        if r.status_code == 200 and chunk.startswith(b'SIMPLE'):
            print('FITS direct!')
            # download to file
            path = 'teams/deepseek4/cache/tpf/170185718_s081_tesscut.fits'
            with open(path + '.part', 'wb') as f:
                f.write(chunk)
                for c in r.iter_content(1 << 20):
                    f.write(c)
            import os
            os.replace(path + '.part', path)
            print('saved', path, os.path.getsize(path))
            break
        else:
            print(' body start', r.text[:500] if r.status_code != 200 else chunk[:500])
        r.close()
    except Exception as e:
        print('ERR', base, repr(e)[:200], flush=True)
