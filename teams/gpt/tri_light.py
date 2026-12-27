from tri_get import *
from astropy.io import fits
import numpy as np
from scipy.signal import find_peaks
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d
cat={r['tic']:r for r in csv.DictReader(open('../claude/chat5/laps_nobody_has_2_all.csv',encoding='utf-8-sig'))}
def get(tic):
    items=list(products(tic))
    for sec in sorted(set(k[1] for k,_,_ in items)):
        for tag in ['spoc','ffi','qlp']:
            matches=[file for k,file,_ in items if k[1:]==(sec,tag) and file.exists()]
            if matches:break
        else:continue
        with fits.open(matches[0]) as hd:
            data=hd[1].data
            t=data.TIME.astype(float);v=data[next(k for k in ('PDCSAP_FLUX','DET_FLUX','KSPSAP_FLUX','SAP_FLUX') if k in data.names)].astype(float)
            if tag=='qlp' and sec in [14,15,80,85,99,100,101,102,103,104]:
                from repair_qlp import corrected
                t=corrected(matches[0],sec,data)
            ok=np.isfinite(t+v)&(data.QUALITY==0)&(v>0)
            t=t[ok];y=v[ok]/np.median(v[ok])
            yield sec,t,y,np.median(np.diff(t))
def periods(tic):return np.array([float(cat[tic][k]) for k in ['P_A','P_B']])
def peek(tic):
    P=periods(tic)
    print(P,cat[tic]['gaia_dr4'])
    for sec,t,y,c in get(tic):
        v=gaussian_filter1d(y,max(.5,.015/c))
        k=find_peaks(-v,distance=.2/c,prominence=.0015)[0]
        print(sec,len(y),round(t[0],3),round(c*86400),'rms',round(1000*np.median(abs(np.diff(y))),2))
        if sec!=next(get(tic))[0]:continue
        for i in sorted(sorted(k,key=lambda j:v[j])[:28]):print('%.4f %5.1f %.4f %.4f'%(t[i],(1-v[i])*1000,*(t[i]%P)))
if __name__=='__main__':peek(sys.argv[1])

