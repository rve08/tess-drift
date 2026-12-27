from astropy.io import fits
import numpy as np
for sec in [7,34,88,111]:
    h=fits.open(f"cache/odd_eclipses/tesscut/s{sec:04d}.fits"); d=h[1].data
    fl=np.asarray(d["FLUX"],float); med=np.median(fl,axis=0); std=np.std(fl,axis=0)
    mm=np.where(med < -50)
    print("S",sec,"pixels med<-50:",[(int(r),int(c),round(float(med[r,c]),1),round(float(std[r,c]),2)) for r,c in zip(*mm)])
    q=np.asarray(d["QUALITY"]).astype(np.int64)
    if sec==111:
        # how many -142 values per bad pixel and are they equal in q==0 points?
        for r,c in zip(*mm):
            vals=fl[:,r,c]; print("   pixel",r,c,"unique",np.unique(vals)[:5],"n",len(vals),"q0 strips?",np.median(q[vals<-100]) if (vals<-100).any() else None)
        # check good-time span of q==0
        t=np.asarray(d["TIME"],float)
        print("   q==0 time range",t[q==0].min(),t[q==0].max(),"all",t.min(),t.max())
        # median image of q==0 rows
        im=np.median(fl[q==0],axis=0); print(np.round(im).astype(int))
