import sys;sys.argv=['x','ours','/tmp/none.json'];exec(open('/home/claude/rv/tools2/joint.py').read().split("if __name__=='__main__'")[0])
res={}
for f in('ours0.json','ours1.json'): res.update(json.load(open(f)))
def sol2(p,T,R,nh,jt,jv,fix):
    P,e,tp=p;t,y,s,sec=T.T;w=1/np.hypot(s,jt);tv,v,ev,ph=R.T;wv=1/np.hypot(ev,jv);x=(t-2600)/1000;a,b,_,_=geom(t,P,e,tp);_,_,da,db=geom(tv,P,e,tp)
    nT,nV=len(t),len(v);H=[np.ones_like(tv)]+[f(T2*k*ph) for k in range(1,nh+1) for f in(np.sin,np.cos)];c1=[np.ones_like(t)*(sec<1),x]+([sec] if sec.sum()>2 else [])
    # ratio fixed: alpha,beta shared linearly between both data sets
    X=np.zeros((nT+nV,len(c1)+len(H)+2));
    for i,q in enumerate(c1): X[:nT,i]=q*w
    for i,q in enumerate(H): X[nT:,len(c1)+i]=q*wv
    X[:nT,-2]=a*w;X[:nT,-1]=b*w;X[nT:,-2]=fix*da/86400*C*wv;X[nT:,-1]=fix*db/86400*C*wv;z=np.r_[y*w,v*wv];q=np.linalg.lstsq(X,z,rcond=None)[0];return z-X@q,q,nT
def prof(tic,team,fix,Ps,nh):
    T=times(tic,team);a=np.array(sorted(V[tic]));z=res.get(tic,{});t0,P0=EP[tic];R=np.c_[a,((a[:,0]-t0)/(P0*z.get('mult',1)))%1];jt,jv=8.,2.
    # scale errors so that each set has reduced chi2 about 1 at the best solution
    out=[]
    for it in range(2):
        out=[]
        for P in Ps:
            best=None
            for e in(.1,.4,.7):
                for k in range(5):
                    try:s=least_squares(lambda p:sol2((P,p[0],p[1]),T,R,nh,jt,jv,fix)[0],[e,2000+k*P/5],bounds=([0,-1e5],[.93,1e5]),x_scale=[.1,P*.1],max_nfev=40)
                    except Exception:continue
                    if best is None or 2*s.cost<best[0]:best=(2*s.cost,P,*s.x)
            out.append(best)
        b=min(out);r,q,nT=sol2(b[1:4],T,R,nh,jt,jv,fix);rt=(r[:nT]**2).sum()/(nT-7);rv=(r[nT:]**2).sum()/max(1,len(r)-nT-2*nh-2)
        if it==0 and rt>1.2: jt=jt*np.sqrt(rt)*1.0
    c=min(o[0] for o in out);ok=[o for o in out if o[0]-c<4*max(1,rv)];K=np.hypot(q[-1],q[-2]);f=(K/499.0048)**3/(b[1]/365.25)**2
    e_=[o[2] for o in ok];print('%s %-6s ratio fixed %+.2f: P %.0f (%.0f-%.0f) d, e %.2f (%.2f-%.2f), delay size %.0f s, f(m) %.4f | red.chi2 times %.2f (extra %.0f s) velocities %.2f'%(tic,team,fix,b[1],ok[0][1],ok[-1][1],b[2],min(e_),max(e_),K,f,rt,jt,rv),flush=True);return b,f
if __name__=='__main__':
    g=lambda a,b,n:np.geomspace(a,b,n)
    for tic,nh,fix,Ps in(('141685465',1,1.,g(2300,3300,21)),('268404844',1,1.,g(2600,6000,23)),('278296621',1,1.,g(1500,9000,25)),('30313682',2,1.,g(2700,9000,23))):
        for team in('claude','gpt'): prof(tic,team,fix,Ps,nh)
    for tic,fix,Ps in(('198076334',-1.05,g(3000,7000,19)),('278861826',-.95,g(2700,7000,19))):
        for team in('claude','gpt') if tic!='278861826' else ('gpt',): prof(tic,team,fix,Ps,0)
