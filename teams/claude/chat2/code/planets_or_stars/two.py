"""the two best planet candidates again: gap between main and second eclipse, two ways of timing"""
from ecl import *
E=json.load(open(D+'ecl.json'))
def half(t,y,T0,L):
    """middle of the eclipse from the two half-depth crossings, straight lines through the walls"""
    k=abs(t-T0)<1.3*L;t,y=t[k],y[k];o=abs(t-T0)>.75*L
    if o.sum()<4: return np.nan
    q=np.polyfit(t[o]-T0,y[o],1);y=y/np.polyval(q,t-T0);d=1-np.min(np.convolve(y,np.ones(3)/3,'valid')) if len(y)>5 else np.nan;R=[]
    for sgn in(-1,1):
        m=(sgn*(t-T0)>0)&(1-y>.25*d)&(1-y<.75*d)
        if m.sum()<2: return np.nan
        p=np.polyfit(1-y[m],t[m],1);R.append(np.polyval(p,.5*d))
    return np.mean(R)
for k in sys.argv[1:]:
    o=E[k];P=o['P'];ra,dec=POS[k];S=[x for x in(raw(f,ra,dec) for f in sorted(glob.glob(D+f'lc/T{k}/s*.fits'))) if x];SS={s:(t,y,te) for s,t,y,te in S};L=[x/24 for x in o['len_h']]
    if o['depth'][1]>o['depth'][0]: L=L[::-1]
    print(k,'P',P)
    X=[]
    for x in o['times']:
        t,y,te=SS[x['s']];h=half(t,y,x['t'],L[x['k']]);X.append((x['s'],x['k'],x['c'],x['t'],h,x['e'],x['d']))
    X=np.array(X)
    for col,nm in((3,'shape'),(4,'half depth')):
        m=np.isfinite(X[:,col]);c,kd,t=X[m,2],X[m,1],X[m,col];cc=c-c.mean();A=np.c_[kd==0,(kd==0)*cc,kd==1,(kd==1)*cc].astype(float);g=np.ones(len(t),bool)
        for _ in range(3): q=np.linalg.lstsq(A[g],t[g],rcond=None)[0];r=(t-A@q)*86400;g=abs(r)<max(5*1.4826*np.median(abs(r[g])),30)
        C=np.linalg.inv(A[g].T@A[g])*np.sum(r[g]**2)/(g.sum()-4);print('  ',nm,'second minus main lap %.2f +- %.2f s'%((q[3]-q[1])*86400,np.sqrt(C[3,3]+C[1,1])),'scatter %.0f s, %d eclipses'%(np.sqrt(np.sum(r[g]**2)/(g.sum()-4)),g.sum()))
        print('    ',' '.join('S%d%s:%+.0f'%(a,'ms'[int(b)],v) for a,b,v in zip(X[m,0],kd,r)))
        # leaving out one sector at a time
        out=[]
        for s in np.unique(X[m,0]):
            h=g&(X[m,0]!=s)
            if np.linalg.matrix_rank(A[h])<4 or h.sum()<5: continue
            z=np.linalg.lstsq(A[h],t[h],rcond=None)[0];out.append('S%d %.1f'%(s,(z[3]-z[1])*86400))
        print('     without one sector:',', '.join(out))
