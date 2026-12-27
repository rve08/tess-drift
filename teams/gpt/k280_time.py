from k280_data import *
import measure as m, numpy as np,sys
d.getlist=lambda:[]
import r5_time as time
from astropy.io import fits
P=2.1733723
t0=1800+.655*P
curves={}
for file in sorted(root.glob('tess*_lc.fits')):
    s=fits.getheader(file)['SECTOR']
    time.paths[tic,s,'spoc']=file
    t,y,cad,name=time.light((tic,s,'spoc'))
    curves[s]=(t,y,np.full(len(t),.0008))
fold=m.fold(curves,t0,P)
info={'period':P}
for k in 'ps':
    mu,w,p,h=m.shape(fold,k)
    print(k,t0+mu*P,w,p,h)
    info.update({k:t0+mu*P,k+'_hwhm':w,k+'_exponent':p})
time.diag[tic]=info
if 'ffi' in sys.argv:
    for file in sorted(root.glob('hlsp*llc.fits')):
        s=int(file.name.split('_s0')[1].split('-')[0])
        time.paths[tic,s,'qlp']=file
out=[]
for key in sorted(time.paths):
    for col in (['auto','SAP_FLUX'] if key[-1]=='spoc' else ['auto']):
        a=time.run(key,col)
        out.extend(a)
        print(key[1],a[0]['flux'],round(a[0]['t']),*(np.round([r['oc'],r['err'],r['depth']*1e3],2) for r in a))
d.save('k280_ffi.csv' if 'ffi' in sys.argv else 'k280_times.csv',out)
