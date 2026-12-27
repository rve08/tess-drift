# stars whose eclipse times curve (orbit longer than the data): joint fit, then a shuffle test that repeats the joint choice of period
import sys;sys.argv=['x','ours','/tmp/none.json'];exec(open('/home/claude/rv/tools2/ratio.py').read().split("\nif __name__=='__main__'")[0])
L={r['tic']:r for r in json.load(open('/home/claude/rv/lead.json'))};C_=[]
for t,r in L.items():
    n=sum(1 for k in'cgd' if k+'P' in r and (r[k+'c0']-min(r[k+'cs'],r[k+'cq']))/max(1,r[k+'red'])>60)
    if n>=2 and t in V and len(V[t])>=12: C_.append(t)
print(len(C_),'stars with curving times and >=12 velocities');rows=[]
# timing family: for each fixed P,e the timing fixes the rest. scan P (1500..9000) and e, keep timing chi2 and predicted velocity shape
for tic in sorted(C_,key=int):
    for team in('claude','gpt'):
        T=times(tic,team)
        if len(T)<10: continue
        a=np.array(sorted(V[tic]));z=res.get(tic,{});nh=z.get('nh',1);mu=z.get('mult',1);t0,P0=EP[tic];R=np.c_[a,((a[:,0]-t0)/(P0*mu))%1]
        t,y,s,sec=T.T;w=1/np.hypot(s,8.);X=np.c_[tuple([np.ones_like(t)*(sec<1),(t-2600)/1000]+([sec] if sec.sum()>2 else []))]*w[:,None];q=np.linalg.lstsq(X,y*w,rcond=None)[0];l0=((y*w-X@q)**2).sum()
        fam=[]
        for P in(1200,1500,1900,2400,3000,3700,4600,5800,7300):
            for e in(.05,.3,.6,.8):
                best=None
                for k in range(6):
                    try:x=least_squares(lambda p:tonly((P,e,p[0]),T,8.),[2000+k*P/6],x_scale=[P*.05],max_nfev=30)
                    except Exception:continue
                    if best is None or x.cost<best[0]:best=(x.cost,x.x[0])
                if best: fam.append((2*best[0],P,e,best[1]))
        m=min(f[0] for f in fam);red=max(1,m/max(1,len(t)-7));fam=[f for f in fam if (f[0]-m)/red<16]
        # velocity vectors for each family member
        tv,v,ev,ph=R.T;wv=1/np.hypot(ev,2.);H=np.c_[tuple([np.ones_like(tv)]+[f(T2*k*ph) for k in range(1,nh+1) for f in(np.sin,np.cos)])]*wv[:,None];Q=np.linalg.qr(H)[0];z0=v*wv;z0=z0-Q@(Q.T@z0);Bv=[]
        for c,P,e,tp in fam:
            r,al,be=tonly((P,e,tp),T,8.,True);_,_,da,db=geom(tv,P,e,tp);b=(al*da+be*db)/86400*C*wv;Bv.append(b-Q@(Q.T@b))
        Bv=np.array(Bv);nb=(Bv**2).sum(1)
        g=(Bv@z0)**2/nb;tot=np.array([f[0]/red for f in fam])-g;i=tot.argmin();ratio=(Bv[i]@z0)/nb[i];c1=z0@z0-g[i];es=np.sqrt(max(1,c1/(len(v)-H.shape[1]-1))/nb[i])
        cl=np.array(clusters(tv));mm=np.array([z0[cl==c].mean() for c in range(cl.max()+1)]);d=z0-mm[cl];cnt=0;st=g[i]/c1
        for _ in range(3000):
            u=rng.permutation(mm)[cl]+d;u=u-Q@(Q.T@u);gg=(Bv@u)**2/nb;x=gg.max()
            if x/(u@u-x)>=st:cnt+=1
        c=(tic,team,fam[i][1],fam[i][2],l0,m,len(t),len(v),ratio,es,z0@z0,c1,(cnt+1)/3001,len(fam));rows.append(c)
        print('%10s %-6s P~%5.0f e~%.2f | times %8.0f -> %6.0f (n %2d) | n_rv %2d ratio %6.2f +- %5.2f chi2 %.1f -> %.1f p %.4f (family %d)'%c,flush=True)
json.dump(rows,open('slow_ours.json','w'))
