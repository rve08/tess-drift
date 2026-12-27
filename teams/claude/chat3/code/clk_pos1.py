from tri import *
for t,sid in(('255921197','2274766275128228352'),):
    s=F(t,sid);d=pickle.load(open(f'tri_{t}.pkl','rb'));W=s.W;print(t,'visits',len(W),'yrs',np.round(2015.5+(W[[0,-1],0]-206.5)/365.25,2),'median err',np.median(W[:,4]),'multipeak',(W[:,5]>0).sum())
    s.ea=np.hypot(W[:,4],.0);rng=np.random.default_rng(1);out=[];o0=d['B']
    def one(orb,idx=None):
        c,r,A=s.pos(orb);k=abs(r)<6*1.48*np.median(abs(r));W0,e0=s.W,s.ea;s.W=W0[k] if idx is None else W0[idx];s.ea=e0[k] if idx is None else e0[idx];c,r,A=s.pos(orb);s.W,s.ea=W0,e0;a,i,w,O=ti(*c[5:9]);return c[2],a,i,w,O,np.sqrt(np.mean(r**2)),c
    P,e,tp,w=np.exp(d['x'][0]),*d['x'][1:];q=one((P,e,tp));print('best clock orbit: plx %.3f a %.3f mas i %.1f w %.1f node %.1f rms/err %.2f'%q[:6]);
    # no orbit
    A=np.c_[np.sin(W[:,1]),np.cos(W[:,1]),W[:,2],(W[:,0]-1200)/YR*np.sin(W[:,1]),(W[:,0]-1200)/YR*np.cos(W[:,1])];ww=1/s.ea;c=np.linalg.lstsq(A*ww[:,None],W[:,3]*ww,rcond=None)[0];print('without orbit rms/err %.2f, %.2f mas'%(np.sqrt(np.mean(((W[:,3]-A@c)*ww)**2)),np.std(W[:,3]-A@c)))
    R=[]
    for b in o0:
        idx=rng.integers(0,len(W),len(W));q=one(b[:3],idx);dw=(q[3]-b[3]+90)%180-90;R.append([q[1]*np.sin(np.radians(q[2]))/q[0]*C_AU_S/b[5],dw,q[2],q[0],q[1]])
    R=np.array(R)
    for j,n in enumerate(('size ratio','w(positions)-w(clocks)','tilt','parallax','a mas')):print('  ',n,np.round(np.percentile(R[:,j],[2.5,16,50,84,97.5]),2))
