import requests, zipfile, os, io, sys
p = 'teams/deepseek4/cache/tpf/170185718_s081_tesscut.fits'
if not os.path.exists(p):
    r = requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut', params=dict(ra=298.06383, dec=37.00159, y=11, x=11, sector=81), timeout=(30, 300))
    print(r.status_code, len(r.content), r.headers.get('content-type'))
    z = zipfile.ZipFile(io.BytesIO(r.content))
    names = z.namelist(); print(names)
    data = z.read(names[0])
    open(p, 'wb').write(data)
    print('saved', p, len(data))
else:
    print('cached', p, os.path.getsize(p))
