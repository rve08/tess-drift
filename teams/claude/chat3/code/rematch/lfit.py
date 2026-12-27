from gtest import *
X=['82580956','315777423','359552377','142618244','441804888','336434532','140736015','280321964','260003467','238196979','167812449','307488184','233193944']
out=pickle.load(open('gtest.pkl','rb'));acc={r['tic']:r for f in('multi','acc') for r in json.load(open(GD+f+'.json'))};pair={}
for r in json.load(open(GD+'pair.json')):pair.setdefault(r['tic'],r)
res=json.load(open(GD+'resolved.json'))['one']
def fitall(t):
    r=out[t]
    if r.get('fail') or 'S' not in r:return t,None
    S=r['S'];span=np.ptp(S[:,0]);n=len(S);best=[]
    Ps=np.exp(np.linspace(np.log(200),np.log(20000),70));es=(0,.2,.4,.6,.75,.88)
    x=(S[:,0]-2700)/1000;y=S[:,1]
    def chi(j,P,e,T):
        w=1/np.hypot(S[:,2],j);u,v=U(S[:,0],P,e,T);A=np.c_[np.ones_like(x),x,u,v];c,*_=np.linalg.lstsq(A*w[:,None],y*w,rcond=None);q=(y-A@c)*w;return q@q,c
    grid=[(P,e,T0) for P in Ps for e in es for T0 in (2700+P*np.linspace(-.5,.5,1 if e==0 else 36,endpoint=False))]
    j=max(1.,.3*r['err']);Z=np.array([chi(j,*g)[0] for g in grid])
    for _ in range(4):                                     # scatter so that the best orbit has chi2/dof 1
        i=Z.argmin();d=max(n-7,1)
        if Z[i]/d<1.05:break
        j=float(np.hypot(j,np.median(S[:,2]))*np.sqrt(Z[i]/d));j=np.sqrt(max(j*j-np.median(S[:,2])**2,1));Z=np.array([chi(j,*g)[0] for g in grid])
    ok=[];
    for g,z in zip(grid,Z):
        if z<Z.min()+4:
            c=chi(j,*g)[1];A=np.hypot(c[2],c[3])/499.;w=np.arctan2(c[2],c[3]);f=A**3/(g[0]/365.25)**2;m=np.roots([1,-f,-2*f*2,-f*4]);m=max(m[np.abs(m.imag)<1e-9].real)
            if A<40 and m<20:ok.append((g[0]/365.25,g[1],A*499*np.sqrt(1-(g[1]*np.cos(w))**2),m))
    w=1/np.hypot(S[:,2],j);A=np.vander(x,2);c=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0];zl=np.sum(((y-A@c)*w)**2);A=np.vander(x,3);c=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0];zp=np.sum(((y-A@c)*w)**2)
    return t,dict(j=j,chi=Z.min(),line=zl,par=zp,ok=np.array(ok),best=grid[Z.argmin()])
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as ex:F=dict(ex.map(fitall,X))
    pickle.dump(F,open('lfit.pkl','wb'))
    for t in X[:-1]:
        a=acc[t];px=float(a.get('parallax') or res[t]['parallax'] or 0);ar,ad=float(a['acceleration_ra']),float(a['acceleration_dec']);k=1.496e13/3.156e7/100/px;s=np.hypot(ar,ad)*k
        p=pair.get(t);nb='-'
        if p:
            sep=float(p['separation_au']);g=1.327e26*1.5/(sep*1.496e13)**2*3.156e7/100;nb='%.0f AU (%.2f as), at most %.0f m/s/yr from 1.5 Msun'%(sep,float(p['separation'])/1000,g)
        f=F[t]
        if f is None:print(t,'no timing in gtest','sky %.0f m/s/yr'%s,nb);continue
        q=f['ok'];rng=lambda i:'%.2g-%.2g'%(q[:,i].min(),q[:,i].max()) if len(q) else '?'
        print(t,'G',res[t]['phot_g_mean_mag'][:5],'plx %.2f'%px,'sky %.0f+-%.0f m/s/yr'%(s,np.hypot(float(a['acceleration_ra_error']),float(a['acceleration_dec_error']))*k),'| line %.0f parabola %.0f orbit %.0f (n %d, scatter %.0f) | P yr'%(f['line'],f['par'],f['chi'],out[t]['n'],f['j']),rng(0),'e',rng(1),'half swing',rng(2),'min mass',rng(3),'| neighbour',nb)
