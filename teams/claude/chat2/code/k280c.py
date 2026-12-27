import sys;sys.path.insert(0,'/home/claude/rv/et');from k280b import *
mod=1-np.interp(phase(m.pt),gm,pr,period=1);ecl=mod>.004;qui=mod<.001;print('visits in eclipse',ecl.sum(),'outside',qui.sum())
FULL={a:getattr(m,a).copy() for a in('pt','psi','pf','pw','ps','s','c','B')}
def cut(k):
    for a,v in FULL.items(): setattr(m,a,v[k])
cut(qui);c,xq=go(m,x,'linear',P0=3900,n=300);r=m.parts(xq);print('fit without eclipse visits: chi2',round(c,1),[(round(float((a**2).sum()),1),len(a)) for a in r[:3]])
# rescale so that each set fits well
m.j.w*=min(1,np.sqrt((len(m.j.t)-5)/(r[1]**2).sum()));sp=np.sqrt((r[2]**2).sum()/(len(m.pt)-9));print('position error scale %.2f'%sp)
if sp>1: FULL['ps']=FULL['ps']/sp;cut(qui)
H=[]
for s in range(3): ch,a=mcmc(m,xq,40000,s,st=(120,.03,80,.06,.02));H.append(ch);print('chain',s,'accept %.2f'%a,'P %.0f'%np.median(ch[:,0]),flush=True)
H=np.concatenate(H)[::40];np.save('k280_chain.npy',H);D=[m.derived(h[:5]) for h in H]
for k in D[0]: v=np.percentile([d[k] for d in D],[2.5,16,50,84,97.5]);print('%-11s %9.3f  68%% %.3f .. %.3f   95%% %.3f .. %.3f'%(k,v[2],v[1],v[3],v[0],v[4]))
# slide test: residual of eclipse visits against predicted slide
cut(np.ones(len(qui),bool))
def slide(h,md):
    r=m.parts(h[:5]);qp=r[5];sg=1.;P,e,tp,w,O=h[:5];d=m.derived(h[:5])
    E=E_((T2*(m.pt-tp)/P)%T2,e);X=np.cos(E)-e;Z=np.sqrt(1-e*e)*np.sin(E);u=X*np.cos(w)-Z*np.sin(w);v=X*np.sin(w)+Z*np.cos(w)
    ci=qp[6]/qp[5];s_=np.sign(qp[5]);N=(u*np.cos(O)-v*np.sin(O)*ci)*s_;Ea=(u*np.sin(O)+v*np.cos(O)*ci)*s_   # third star relative to pair, unit of semi-major axis
    al=N*m.c+Ea*m.s;return al*md/(1-md)
def resid(h):
    # residuals with the linear part fitted outside eclipses only
    cut(qui);q=m.parts(h[:5])[5];cut(np.ones(len(qui),bool));P,e,tp,w,O=h[:5];E=E_((T2*(m.pt-tp)/P)%T2,e);X=np.cos(E)-e;Z=np.sqrt(1-e*e)*np.sin(E);u=X*np.cos(w)-Z*np.sin(w);v=X*np.sin(w)+Z*np.cos(w)
    return m.pw-np.c_[m.B,u*(m.c*np.cos(O)+m.s*np.sin(O)),v*(-m.c*np.sin(O)+m.s*np.cos(O))]@q
R=[];RR=[]
sd=1/FULL['ps']
for h in H[::15]:
    s_=slide(h,.84*mod);y=resid(h);k=mod>.002;a=(s_[k]*y[k]/sd[k]**2).sum()/(s_[k]**2/sd[k]**2).sum();e_=1/np.sqrt((s_[k]**2/sd[k]**2).sum());d=m.derived(h[:5]);lp=d['light_pair'];pred=d['a_AU']*d['plx']*(1-lp);R.append((a,e_,pred,d['m3'],d['mpair'],d['ratio']))
R=np.array(R);print('slide size: %.1f +- %.1f mas (= distance third star-pair x light share of third star); orbit predicts %.1f (95%% %.1f .. %.1f)'%(np.median(R[:,0]),np.hypot(np.median(R[:,1]),R[:,0].std()),*np.percentile(R[:,2],[50,2.5,97.5])))
h=H[np.argmin(H[:,5])];s_=slide(h,.84*mod);y=resid(h)
for i in np.where(mod>.004)[0]: print('   BTJD %.1f depth %.4f predicted slide for 16 mas %.2f, seen %.2f +- %.2f mas'%(m.pt[i],mod[i],16*s_[i],y[i],sd[i]))
# control: random eclipse phases
rng=np.random.default_rng(0);z0=np.median(R[:,0]/R[:,1]);C=[]
while len(C)<500:
    sh=rng.uniform(.07,.93);md=1-np.interp((phase(m.pt)-sh+.5)%1-.5,gm,pr,period=1);md=np.where(md<.004,0,md);k=(md>0)&qui
    if k.sum()<3: continue
    s_=slide(h,.84*md);C.append((s_[k]*y[k]/sd[k]**2).sum()/np.sqrt((s_[k]**2/sd[k]**2).sum()))
C=np.array(C);print('significance %.1f sigma; 500 random phases: scatter %.2f, as high in %d'%(z0,C.std(),(C>=z0).sum()))
