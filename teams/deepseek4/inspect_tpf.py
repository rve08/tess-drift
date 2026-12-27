import os, sys
sys.path.insert(0, os.path.abspath('teams/deepseek4/pylibs'))
from astropy.io import fits
for p in sys.argv[1:]:
    print('\n===', p, os.path.getsize(p))
    h = fits.open(p)
    for i, x in enumerate(h):
        print(i, x.name, getattr(x, 'shape', None), getattr(x.data, 'names', None) if getattr(x, 'data', None) is not None and hasattr(x.data, 'names') else '')
    d = h[1].data
    print('nrows', len(d), 'columns', d.names)
    print('time', d['TIME'][0], d['TIME'][-1])
    if 'FLUX' in d.names:
        print('FLUX shape', d['FLUX'].shape, 'median total', __import__('numpy').nanmedian(__import__('numpy').sum(d['FLUX'], axis=1)))
    print('header keys:', {k: h[1].header.get(k) for k in ['TELESCOP','INSTRUME','TICID','RA_OBJ','DEC_OBJ','CAMERA','CCD','SECTOR','EXPOSURE','TIMEDEL','CROWDSAP']})
    h.close()
