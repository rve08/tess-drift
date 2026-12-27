from astropy.io import fits
import glob
for f in sorted(glob.glob('teams/deepseek2/cache/lc/*.fits')):
    h=fits.open(f)
    d=h[1].data
    print(f.split('\\')[-1][:65], 'rows',len(d),'cols',list(d.columns.names))
    print('  ', {k:h[0].header.get(k) for k in ['TICID','SECTOR','TESSMAG','RADIUS','TEFF','LOGG','GAIAID','OBJECT','TIMEDEL','EXPOSURE']})
    print('  hdu names', h[1].name if len(h)>1 else '')
