import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/claude/rv/et/b329.py').read().split("print('half-sector clocks")[0])
H=np.load('b329_times.npy');src=open('/home/claude/rv/et/b329.py').read();exec('tt,a,ea'+src.split('tt,a,ea',1)[1].split("def chi0()")[0])
rng=np.random.default_rng(2)
# lap with Gaia's own values and errors as starting knowledge
pr=lambda q:np.r_[lin(q),(q[0]-283.987)/1.887,(q[1]-.468)/.209,(q[2]-848.05)/20.6]
R=[]
for P_ in(281,284,287):
    for w in np.arange(0,6.28,.8): R.append(least_squares(pr,[P_,.4,848,w],x_scale=[1,.1,20,.3],bounds=([270,0,600,-20],[300,.85,1100,20])))
r=min(R,key=lambda z:z.cost);rr,Kk=lin(r.x,True);print('with Gaia: lap %.1f d e %.2f closest %.0f, chi2 %.1f for %d (straight 108)'%(r.x[0],r.x[1],r.x[2],2*r.cost,2*len(tt)))
KK=[];ya,yb=a.copy(),b.copy()
fa,fb=[ (y-ri*e_) for y,ri,e_ in((a,rr[0],ea),(b,rr[1],eb))]
for _ in range(300):
    a=fa+rng.normal(size=len(tt))*ea;b=fb+rng.normal(size=len(tt))*eb
    q=least_squares(lambda z:np.r_[lin(z),(z[0]-283.987-1.887*g_[0])/1.887,(z[1]-.468-.209*g_[1])/.209,(z[2]-848.05-20.6*g_[2])/20.6],r.x,x_scale=[1,.1,20,.3],bounds=([270,0,600,-20],[300,.85,1100,20])) if not globals().update(g_=rng.normal(size=3)) else 0
    _,k=lin(q.x,True);KK.append((*q.x[:3],k[0][2],k[1][2]))
KK=np.array(KK);sg=np.sign(KK[:,4]);A_,B_=KK[:,3]*sg,KK[:,4]*sg;print('lap %.1f+-%.1f d, e %.2f+-%.2f | delay A %.1f+-%.1f min, B %.1f+-%.1f min (opposite signs in %d%%)'%(KK[:,0].mean(),KK[:,0].std(),KK[:,1].mean(),KK[:,1].std(),A_.mean(),A_.std(),B_.mean(),B_.std(),100*(A_<0).mean()))
sumd=(B_-A_)*60/499.005;Po=KK[:,0]/365.25;io=np.radians(rng.normal(113.96,5.43,len(KK)));M=(sumd/np.sin(io))**3/Po**2;print('total mass from the lap: %.1f Suns (68%%: %.1f..%.1f)'%(np.median(M),*np.percentile(M,[16,84])))
# gravity limit
def omega(Pin,mo_frac,P2,e2): return .75*360/(P2**2/Pin)*mo_frac/(1-e2**2)**1.5*365.25   # degrees per year for cos(im)=1
for w,Pin,sp in(('A',PA,.307),('B',PB,.170)):
    V=[]
    for k in range(4000):
        e2=np.clip(rng.normal(.40,.12),.05,.8);fr=rng.uniform(.4,.6);om=omega(Pin,fr,rng.normal(283.5,1.5),e2);i=np.radians(77.4 if w=='A' else 77.1);i=i if rng.random()<.5 else np.pi-i;o_=np.radians(rng.normal(113.96,5.43));dO=rng.uniform(0,2*np.pi);cm=np.cos(i)*np.cos(o_)+np.sin(i)*np.sin(o_)*np.cos(dO);V.append((om*cm*np.sin(o_)*np.sin(dO),om,np.degrees(np.arccos(cm))))
    V=np.array(V);d=abs(V[:,0]);print('pair',w,'full turning speed %.1f deg/yr (68%% %.1f..%.1f); fastest tipping possible %.2f; median for random directions %.2f; share of directions as slow as measured (%.3f): %.0f%%'%(np.median(V[:,1]),*np.percentile(V[:,1],[16,84]),np.percentile(d,99),np.median(d),sp,100*(d<=sp).mean()))
