# Own check of the position orbit of TIC 32000625. Rule: RULE_check_32000625.md
import sys;sys.path.insert(0,'code')
import numpy as np,ap,time
from scipy.optimize import least_squares
SIDX='4642053159495176576';V=ap.load(SIDX);print('visits',len(V),'multipeak %d blended %d'%(V[:,6].sum(),V[:,7].sum()),'span %.0f-%.0f'%(V[:,0].min(),V[:,0].max()),'median err %.3f'%np.median(V[:,5]))
class P2(ap.Pos):
    """fixed noise floor, chosen visits, optional extra terms in the scan angle"""
    def __init__(s,V,floor,harm=0,keep=None):
        s.V=V;s.t,s.s,s.c,s.pf,s.w,s.e=V[:,:6].T;s.yr=(s.t-900)/365.25;psi=np.arctan2(s.s,s.c);s.keep=np.ones(len(V),bool) if keep is None else keep.copy();s.base=np.c_[s.s,s.c,s.pf,s.yr*s.s,s.yr*s.c]
        if harm:s.base=np.c_[s.base,*[f(k*psi) for k in range(2,harm+1) for f in(np.cos,np.sin)]]
        s.floor=floor;s.W=1/np.hypot(s.e,floor)*s.keep;s.Q=np.linalg.qr(s.base*s.W[:,None])[0];y=s.w*s.W;s.y=y-s.Q@(s.Q.T@y);s.chi_line=(s.y**2).sum();s.n=int(s.keep.sum())
def res(p,q):
    X,Y=ap.kep(p.t,np.exp(q[0]),q[1],q[2]*np.exp(q[0]));H=p.pr(np.c_[X*p.c,X*p.s,Y*p.c,Y*p.s]);z=np.linalg.lstsq(H,p.y,rcond=None)[0];return (p.y-H@z)[p.keep]
def search(p,lo=200,hi=3000,nP=70,top=6,fine=True):
    B=[]
    for P in np.geomspace(lo,hi,nP):
        for e in(0.,.35,.65):
            for k in range(1 if e==0 else 8):B.append((p.free(P,e,1000+k*P/8)[0],P,e,(1000+k*P/8)/P))
    B.sort();out=[];used=[]
    for c,P,e,ph in B:
        if any(abs(np.log(P/u))<.03 for u in used):continue
        used.append(P)
        if not fine:return c,P,e,ph*P
        r=least_squares(lambda q:res(p,q),[np.log(P),e,ph],bounds=([np.log(lo*.8),0,-50],[np.log(hi*1.5),.9,50]),x_scale=[.02,.1,.05],max_nfev=60);out.append((2*r.cost,np.exp(r.x[0]),r.x[1],r.x[2]*np.exp(r.x[0])))
        if len(used)>=top:break
    return min(out)
def clip(V,floor,harm=0,flags=False,nocut=False):
    k=np.ones(len(V),bool)
    if flags:k&=(V[:,6]==0)&(V[:,7]==0)
    for _ in range(4):
        p=P2(V,floor,harm,k);b=search(p);r=np.full(len(V),0.);X,Y=ap.kep(p.t,b[1],b[2],b[3]);H=np.c_[p.base,X*p.c,X*p.s,Y*p.c,Y*p.s];W=1/np.hypot(p.e,floor);z=np.linalg.lstsq(H[k]*W[k,None],p.w[k]*W[k],rcond=None)[0];r=(p.w-H@z)*W
        n=k&(abs(r)<5)
        if nocut or (n==k).all():break
        k=n
    return p,b,k,r,z
if __name__=='__main__':
    t0=time.time();f=.1
    for _ in range(6):   # floor so that the best orbit has reduced chi2 1
        p,b,k,r,z=clip(V,f);n=k.sum()-12;c=b[0]/n;f=f*np.sqrt(c) if abs(c-1)>.03 else f
    print('a. best period %.1f d e %.2f Tp %.0f chi2 %.0f for %d visits (straight line %.0f), floor %.3f, dropped %d'%(b[1],b[2],b[3],b[0],k.sum(),p.chi_line,f,(~k).sum()),round(time.time()-t0),'s',flush=True);a,i,w,O=ap.TI(z[-4:]);print('   size %.2f mas tilt %.1f w %.1f node %.1f parallax %.3f'%(a,i,w,O,z[2]),flush=True)
    for P in(300,375,500,600,750,900,1100,1500,2200):print('   near %d d: %.0f'%(P,search(p,P*.93,P*1.07,5,2)[0]),end='')
    print()
    # shuffle: leftovers of the straight-line fit are swapped between visits
    rng=np.random.default_rng(1);q=np.linalg.lstsq(p.base[k]*p.W[k,None],p.w[k]*p.W[k],rcond=None)[0];rr=(p.w-p.base@q)*p.W;g=[];real=search(p,nP=45,fine=False)
    for j in range(200):
        V2=V.copy();o=np.where(k)[0];V2[:,4]=p.base@q;V2[o,4]+=rr[rng.permutation(o)]/p.W[o];pp=P2(V2,f,0,k);x=search(pp,nP=45,fine=False);g.append(1-x[0]/pp.chi_line)
    print('   share of the wiggle explained: real %.3f, shuffled median %.3f max %.3f'%(1-real[0]/p.chi_line,np.median(g),max(g)),round(time.time()-t0),'s',flush=True)
    for h in(2,3,4):
        p2,b2,k2,_,z2=clip(V,f,h);a,i,w,O=ap.TI(z2[-4:]);print('b. scan-angle terms up to %d: best %.1f d e %.2f chi2 %.0f line %.0f | size %.2f tilt %.1f w %.1f plx %.3f'%(h,b2[1],b2[2],b2[0],p2.chi_line,a,i,w,z2[2]),flush=True)
    nf=((V[:,6]==0)&(V[:,7]==0)).sum();print('   visits without flags',nf)
    if nf>=25:
        p3,b3,k3,_,z3=clip(V,f,0,True);a,i,w,O=ap.TI(z3[-4:]);print('   only those: best %.1f d e %.2f chi2 %.0f (n %d) line %.0f | size %.2f tilt %.1f w %.1f'%(b3[1],b3[2],b3[0],k3.sum(),p3.chi_line,a,i,w),flush=True)
    p4,b4,k4,_,z4=clip(V,f,0,False,True);a,i,w,O=ap.TI(z4[-4:]);print('c. every visit in: best %.1f d e %.2f chi2 %.0f line %.0f | size %.2f tilt %.1f w %.1f'%(b4[1],b4[2],b4[0],p4.chi_line,a,i,w),flush=True)
    c,qq=p.free(750.4,.50,1955.3);a,i,w,O=ap.TI(qq);print('d. with the orbit of times and speeds (750.4 d, 0.50, 1955.3): chi2 %.0f (best free %.0f) size %.2f tilt %.1f w %.1f'%(c,b[0],a,i,w),flush=True)
    B=[]
    for j in range(300):
        o=np.where(k)[0];m=rng.choice(o,len(o));V5=V[m];pp=P2(V5,f);x=least_squares(lambda q:res(pp,q),[np.log(b[1]),b[2],b[3]/b[1]],bounds=([np.log(400),0,-50],[np.log(1500),.9,50]),x_scale=[.02,.1,.05],max_nfev=40);X,Y=ap.kep(pp.t,np.exp(x.x[0]),x.x[1],x.x[2]*np.exp(x.x[0]));H=np.c_[pp.base,X*pp.c,X*pp.s,Y*pp.c,Y*pp.s]*pp.W[:,None];z=np.linalg.lstsq(H,pp.w*pp.W,rcond=None)[0];a,i,w,O=ap.TI(z[-4:]);B.append((np.exp(x.x[0]),x.x[1],a,i,(w-7+90)%180-83,z[2]))
    B=np.array(B);print('e. resampled visits: '+', '.join('%s %.2f (%.2f to %.2f)'%(l,*np.percentile(B[:,j],[50,2.5,97.5])) for j,l in enumerate(('period','e','size','tilt','w','parallax'))),round(time.time()-t0),'s')
