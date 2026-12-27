import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/claude/rv/et/c557b.py').read())
# rotation of the bright star from TESS, then removed from its Gaia points
t=np.concatenate([l['t'][::15] for l in L]);y=np.concatenate([l['y'][::15] for l in L]);k=abs(y-1)<.03;t,y=t[k],y[k]
fr=np.arange(.2,1.2,.00005);b=[]
z=np.exp(-2j*np.pi*fr[0]*t)*(y-y.mean());st=np.exp(-2j*np.pi*(fr[1]-fr[0])*t);o=[]
for f in fr: o.append(abs(z.sum()));z=z*st
o=np.array(o)*2/len(t);f0=fr[o.argmax()];print('bright star rhythm %.5f d, half-size %.0f ppm; next: '%(1/f0,o.max()*1e6),[(round(1/fr[i],4),round(o[i]*1e6)) for i in np.argsort(-o)[:400:80]])
A,_=gph('4761540210523636608');tot=[]
for bnd,j in(('G',0),('BP',3),('RP',6)):
    T=A[:,j]-1802.5;f=A[:,j+1];k=np.isfinite(T+f)&(f>0);T,f=T[k],f[k];x=(((T-T0-.0077)/P+.5)%1-.5)*P*24;yy=(((T-T0+.0230)/P)%1-.5)*P*24;im=abs(x)<1.46;is_=abs(yy)<1.44;out=~(im|is_);f=f/np.median(f);best=None
    for ff in f0+np.arange(-.0004,.0004,.00001):
        X=np.column_stack([np.ones(len(T))]+[g(2*np.pi*h*ff*T) for h in(1,2) for g in(np.cos,np.sin)]);w=out.copy()
        for _ in range(3): q=np.linalg.lstsq(X[w],f[w],rcond=None)[0];r=f-X@q;s=1.48*np.median(abs(r[w]));w=out&(abs(r)<4*s)
        if best is None or s<best[0]: best=(s,r,1/ff)
    s,r,pr=best;print(bnd,'scatter after removing the %.4f d rhythm: %.4f'%(pr,s),'main dip visit: %.4f'%-r[im][0],'second:',(-r[is_]).round(4))
print('needed if the bright star did it: main 0.0029, second 0.0020')
# neighbour positions
import posfit
V=posfit.load('astro/4761540214820969216_EPOCH_ASTROMETRY.csv');T,psi,pf,w,e=np.array([v[:5] for v in V]).T;print('\nneighbour positions: visits',len(V),'without parallax factor',len(posfit.V0),'double peak flags',sum('t' in v[5].lower() for v in V),'blended',sum('t' in v[6].lower() for v in V))
yr=(T-1200)/365.25;s,c=np.sin(psi),np.cos(psi);B=lambda n:np.column_stack([s,c,pf]+[yr**k*f for k in range(1,n+1) for f in(s,c)])
def rob(X,y,it=8):
    k=np.ones(len(y),bool)
    for _ in range(it): q=np.linalg.lstsq(X[k],y[k],rcond=None)[0];r=y-X@q;sd=1.48*np.median(abs(r[k]));k=abs(r)<4*sd
    return q,r,k
for lab,X in(('straight',B(1)),('+acceleration, jerk',B(3)),('straight + scan-angle terms',np.c_[B(1),np.column_stack([g(h*psi) for h in(2,3,4) for g in(np.cos,np.sin)])]),('jerk + scan-angle terms',np.c_[B(3),np.column_stack([g(h*psi) for h in(2,3,4) for g in(np.cos,np.sin)])])):
    q,r,k=rob(X,w);print('  %-32s scatter (robust) %.2f mas, kept %d, rms kept %.2f, parallax %.2f'%(lab,1.48*np.median(abs(r)),k.sum(),r[k].std(),q[2]))
# where is the bright star along the scan? projected separation
sep=nb[0]*s+nb[1]*c;q,r,k=rob(B(1),w);i=np.argsort(sep)
print('residual (mas) by along-scan distance to the bright star:',[(round(float(sep[j].mean()),2),round(float(np.median(r[j])),1),round(float(1.48*np.median(abs(r[j]-np.median(r[j])))),1)) for j in np.array_split(i,8)])
