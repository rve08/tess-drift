"""control stars: (1) as they are, positions only, with the turning and lap of their partner; (2) with a star of 0.1, 0.3 or 0.8 Suns planted at the distance that the turning demands"""
from fit import *
def signal(pr,x,o,ta,tc):
    P,e,ci,w,Om,M0=np.exp(x[0]),*x[1:6];si=np.sqrt(1-ci*ci);cw,sw,cO,sO=np.cos(w),np.sin(w),np.cos(Om),np.sin(Om)
    A=(cw*cO-sw*sO*ci,cw*sO+sw*cO*ci,sw*si);B=(-sw*cO-cw*sO*ci,-sw*sO+cw*cO*ci,cw*si);am=o[4]*o[2]
    def xy(t): E=kep(M0+tau*(t-2400.)/P,e);return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E)
    X,Y=xy(ta);s=am*(1-o[6]/o[2])*pr.plx;N,Ea=s*(A[0]*X+B[0]*Y),s*(A[1]*X+B[1]*Y);X,Y=xy(tc);return N,Ea,am*499.004784*(A[2]*X+B[2]*Y)
def quick(pr,rng,which='all',n=300000,it=110,m=160):
    p=pr.draw(n,rng);o,a,b=gof(pr,p);c,x,q=pr.best(p,o,STAR,rng,which,it,m)
    if x is None: return None
    A,B=pr.chi(q[None]);return dict(gain=(pr.g0 if which=='pos' else pr.g0+pr.c0)-c,pos=pr.g0-float(A[0]),clk=pr.c0-float(B[0]),P3=float(np.exp(x[0])),M3=float(q[3]))
if __name__=='__main__':
    out=D+'ctl.json';O=json.load(open(out)) if os.path.exists(out) else {}
    for k in TAB:
        for i,c in enumerate(ST[k]['ctl']):
            s=c['source_id'];key=f'{k}_{i}'
            if key in O or not os.path.exists(D+f'ep/{s}_EPOCH_ASTROMETRY.csv'): continue
            try:
                a=gaia(s)
                if a is None: O[key]=dict(fail='few');continue
                rng=np.random.default_rng(int(s)%2**31);an,sa,lg,lb=noise(a,EC[k]['P']);pr=Prob(k,a=an,sa=sa,useclock=False);r=dict(src=s,n=an.shape[1],noise=sa,lib=lg,libP=float(lb[0]),real=quick(pr,rng,'pos'))
                # planted
                mm=(.1,.3,.8)[i];full=Prob(k,a=an,sa=sa);p=full.draw(400000,rng);o=full.run(p);j=np.where(np.isfinite(o[:,0])&(abs(np.log(o[:,3]/mm))<.12)&(p[:,1]<.7))[0]
                if len(j):
                    j=j[0];N,Ea,lt=signal(full,p[j],o[j],an[0],full.R[0]);b=an.copy();b[1]=an[1]+Ea*np.sin(an[3])+N*np.cos(an[3]);R=full.R.copy();R[1]=lt+rng.normal(0,np.hypot(R[2],full.fl));b2,sb,_,_=noise(b,EC[k]['P']);pp=Prob(k,a=b2,sa=sb,R=R);z=quick(pp,rng);r['plant']=dict(M=float(o[j,3]),P3=float(np.exp(p[j,0])),e=float(p[j,1]),a3=float(o[j,4]),wob=float(o[j,7]),g0=pp.g0,c0=pp.c0,res=z)
                O[key]=r;json.dump(O,open(out,'w'));q=r.get('plant',{});print(key,'n%d s%.3f lib %.0f'%(r['n'],sa,lg),'real',r['real'] and np.round(r['real']['gain'],1),'| planted M %.2f P3 %.0f wob %.2f -> '%(q.get('M',0),q.get('P3',0),q.get('wob',0)),q.get('res') and {u:round(v,1) for u,v in q['res'].items()},flush=True)
            except Exception as x: print(key,'FAIL',repr(x)[:150],flush=True)
