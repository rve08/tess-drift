# timing-only orbit -> predicted velocity of the pair -> compare with Gaia, nothing refitted except zero point, inner orbit and one scale (ratio)
import sys;sys.argv=['x','ours','/tmp/none.json'];exec(open('/home/claude/rv/tools2/joint.py').read().split("if __name__=='__main__'")[0])
res={}
for f in('ours0.json','ours1.json'): res.update(json.load(open(f)))
def tonly(p,T,jt,full=False):
    P,e,tp=p;t,y,s,sec=T.T;w=1/np.hypot(s,jt);x=(t-2600)/1000;a,b,_,_=geom(t,P,e,tp);X=np.c_[tuple([np.ones_like(t)*(sec<1),x]+([sec] if sec.sum()>2 else [])+[a,b])]*w[:,None];q=np.linalg.lstsq(X,y*w,rcond=None)[0];r=y*w-X@q
    return (r,q[-2],q[-1]) if full else r
def timing_fits(T,ps,jt):
    out=[]
    for P in ps:
        for f in(.93,1,1.07):
            for e in(.05,.35,.65):
                for k in range(5):
                    try:s=least_squares(tonly,[P*f,e,2000+k*P/5],args=(T,jt),bounds=([20,0,-1e5],[9000,.93,1e5]),x_scale=[P*.02,.1,P*.1],max_nfev=60)
                    except Exception: continue
                    out.append((2*s.cost,*s.x))
    out.sort();return out
rng=np.random.default_rng(4)
def rvtest(P,e,tp,al,be,R,nh,jv=2.,ns=4000):
    tv,v,ev,ph=R.T;wv=1/np.hypot(ev,jv);_,_,da,db=geom(tv,P,e,tp);vp=(al*da+be*db)/86400*C
    H=np.c_[tuple([np.ones_like(tv)]+[f(T2*k*ph) for k in range(1,nh+1) for f in(np.sin,np.cos)])]*wv[:,None];Q=np.linalg.qr(H)[0];z=v*wv;z=z-Q@(Q.T@z);b=vp*wv;b=b-Q@(Q.T@b);bb=b@b
    s=(b@z)/bb;c0=z@z;c1=c0-(b@z)**2/bb;dof=len(v)-H.shape[1]-1;es=np.sqrt(max(1,c1/dof)/bb)
    cl=np.array(clusters(tv));m=np.array([z[cl==c].mean() for c in range(cl.max()+1)]);d=z-m[cl];g=(b@z)**2/bb;cnt=0
    for _ in range(ns):
        u=rng.permutation(m)[cl]+d;u=u-Q@(Q.T@u);x=(b@u)**2/bb
        if x/(u@u-x)>=g/(c0-g): cnt+=1
    c_1=((z-b)**2).sum()  # ratio fixed at +1
    return s,es,c0,c1,c_1,(cnt+1)/(ns+1)
def clusters(t):
    c=[0]
    for i in range(1,len(t)): c.append(c[-1]+(t[i]-t[i-1]>.5))
    return c
if __name__=='__main__':
    rows=[]
    for tic in sorted(W,key=int):
        if tic not in V or len(V[tic])<10: continue
        best=None
        for team in('claude','gpt'):
            T=times(tic,team)
            if len(T)<9: continue
            ps=[p for p in W[tic] if p>25];B=timing_fits(T,ps,8.)
            if not B: continue
            c,P,e,tp=B[0];r,al,be=tonly((P,e,tp),T,8.,True)
            t,y,s,sec=T.T;w=1/np.hypot(s,8.);X=np.c_[tuple([np.ones_like(t)*(sec<1),(t-2600)/1000]+([sec] if sec.sum()>2 else []))]*w[:,None];q=np.linalg.lstsq(X,y*w,rcond=None)[0];l0=((y*w-X@q)**2).sum()
            a=np.array(sorted(V[tic]));z=res.get(tic,{});mu=z.get('mult',1);nh=max(z.get('nh',1),0);t0,P0=EP[tic];R=np.c_[a,((a[:,0]-t0)/(P0*mu))%1]
            x=rvtest(P,e,tp,al,be,R,nh);K=np.hypot(al,be)
            rows.append((tic,team,P,e,K,l0,c,len(t),len(a),*x));print('%10s %-6s P %6.0f e %.2f A %6.0f s | times %7.0f -> %5.0f (n %2d) | n_rv %2d ratio %6.2f +- %5.2f  chi2 none %.1f fit %.1f ratio=1 %.1f p %.4f'%rows[-1],flush=True)
    json.dump(rows,open('ratio_ours.json','w'))
