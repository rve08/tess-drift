from four_pos import raw,orbit
from tri_light import cat
import numpy as np
for tic,use in [('187663930','gV'),('202664216','GgV')]:
    t,A,y,e=raw(cat[tic]['gaia_dr4'])
    def chi(B):
        c=np.linalg.lstsq(B/e[:,None],y/e,rcond=None)[0]
        u=(y-B@c)/e
        return np.round([u@u,2*np.sum(2**2*(np.hypot(1,u/2)-1))],1)
    print(tic,len(t),chi(A))
    for mode in ['exact','modes']:
        rows=np.loadtxt('tri_'+tic+'_'+use+'_'+mode+'.csv',delimiter=',',ndmin=2)
        seen=[]
        for row in rows:
            p,ec,m=row[1:4] if mode=='exact' else row[:3]
            if any(abs(p/r-1)<.01 for r in seen):continue
            seen.append(p)
            x,z=orbit(t-400,p,ec,m)
            print(mode,round(p,2),chi(np.c_[A,x[:,None]*A[:,:2],z[:,None]*A[:,:2]]))
            if len(seen)==4:break
