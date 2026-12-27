import requests, zipfile, os, io, sys
tic, sector, ra, dec = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
p = 'teams/deepseek4/cache/tpf/%s_s%03d_tesscut.fits' % (tic, sector)
if not os.path.exists(p):
    r = requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut', params=dict(ra=ra, dec=dec, y=11, x=11, sector=sector), timeout=(30, 300))
    print(r.status_code, len(r.content), r.headers.get('content-type'))
    z = zipfile.ZipFile(io.BytesIO(r.content)); names = z.namelist(); print(names)
    open(p, 'wb').write(z.read(names[0]))
    print('saved', p, os.path.getsize(p))
else:
    print('cached', p, os.path.getsize(p))
