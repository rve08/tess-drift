"""one orbit for eclipses, pulses and Gaia positions. size on the sky free (sign too: light may follow either side)"""
from tri import *
class G3(F):
    def res(s,q,full=False):
        # q: lnP,e,tp,w(pair),O,ci   ; w of the pulsating star = w+pi
        r1,c1=s.clocks(q[:4],True);W=s.W;P,e,tp=np.exp(q[0]),q[1],q[2];E=kep(T2*(W[:,0]-tp)/P,e);X,Y=np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E);sn,cs=np.sin(W[:,1]),np.cos(W[:,1]);y=(W[:,0]-1200)/YR
        u=X*np.cos(q[3])-Y*np.sin(q[3]);v=(X*np.sin(q[3])+Y*np.cos(q[3]))*np.cos(q[5]);O=q[4];h=(u*np.sin(O)+v*np.cos(O))*sn+(u*np.cos(O)-v*np.sin(O))*cs;A=np.c_[sn,cs,W[:,2],y*sn,y*cs,h];w=s.wa/s.ea;c=np.linalg.lstsq(A*w[:,None],W[:,3]*w,rcond=None)[0];r2=(W[:,3]-A@c)*w
        return (r1,c1,r2,c) if full else np.r_[r1,r2]
    def fit(s,starts,n=80):
        b=None
        for x in starts:
            r=least_squares(s.res,x,bounds=([5,0,-1e5,-20,-20,.02],[11,.95,1e5,20,20,np.pi-.02]),x_scale=[.05,.1,100,.3,.3,.3],max_nfev=n)
            if b is None or r.cost<b.cost:b=r
        return b
    def phys(s,q):
        r1,c1,r2,c=s.res(q,True);P=np.exp(q[0])/YR;si=np.sin(q[5]);sg=np.sign(c1[4]);ap=abs(c1[4])/C_AU_S/si;a3=-c1[5]*sg/C_AU_S/si;M=(ap+a3)**3/P**2;m3=M*ap/(ap+a3);ph=c[5]*sg/c[2]    # photocentre in AU, + = moves with the pair
        beta=(ph+a3)/(ap+a3)    # light share of the pair (photocentre = -a3+beta(ap+a3))
        return dict(P=P*YR,e=q[1],tp=q[2],i=np.degrees(q[5]),ap=ap,a3=a3,ratio=a3/ap,m3=m3,mp=M-m3,plx=c[2],a_ph=abs(c[5]),light_pair=beta,light_pair_alt=(-ph+a3)/(ap+a3))
def grid(s,Pr,es=(.1,.4,.7)):
    c=[]
    for P in Pr:
        for e in es:
            for k in range(8):
                for w in(0,1.6,3.1,4.7):
                    for O in(0,.8,1.6,2.4):
                        for i in(.6,1.57,2.5):q=[np.log(P),e,2000+k*P/8,w,O,i];c.append((np.sum(s.res(q)**2),q))
    c.sort(key=lambda a:a[0]);return [x for _,x in c[:40:2]]
if __name__=='__main__':
    t,sid,a,b_=sys.argv[1:5];s=G3(t,sid);s.wa=1.;s.ea=np.hypot(s.W[:,4],.05);k=pickle.load(open(f'tri_{t}.pkl','rb'))['k'];s.eo*=k[0];s.ep*=k[1]
    b=s.fit(grid(s,np.geomspace(float(a),float(b_),10)));
    for _ in range(2):
        r1,c1,r2,c=s.res(b.x,True);bad=abs(r2)>5*1.48*np.median(abs(r2));s.wa=(~bad).astype(float);n=s.wa.sum()-10;f=np.sqrt(max(1,(r2**2).sum()/n));s.ea*=f;b=s.fit([b.x])
    r1,c1,r2,c=s.res(b.x,True);m=len(s.x);print('==',t,'clock chi2 %.1f (eclipses %.1f pulses %.1f) of %d; positions chi2 %.1f of %d, left out %d, err %.2f mas'%((r1**2).sum(),(r1[:m]**2).sum(),(r1[m:]**2).sum(),2*m,(r2**2).sum(),s.wa.sum(),(s.wa==0).sum(),np.median(s.ea)));print({k_:round(float(v),3) for k_,v in s.phys(b.x).items()})
    A=np.c_[np.sin(s.W[:,1]),np.cos(s.W[:,1]),s.W[:,2],s.W[:,0]*np.sin(s.W[:,1])/1e3,s.W[:,0]*np.cos(s.W[:,1])/1e3];w=s.wa/s.ea;z=np.linalg.lstsq(A*w[:,None],s.W[:,3]*w,rcond=None)[0];print('positions without orbit chi2 %.0f'%(((s.W[:,3]-A@z)*w)**2).sum())
    rng=np.random.default_rng(2);B=[];S0=(s.x,s.o,s.eo,s.p,s.ep,s.W,s.ea,s.wa);yo=s.o-r1[:m]*s.eo;yp=s.p-r1[m:]*s.ep
    for _ in range(200):
        s.o=yo+rng.normal(0,s.eo);s.p=yp+rng.normal(0,s.ep);j=rng.integers(0,len(S0[5]),len(S0[5]));s.W,s.ea,s.wa=S0[5][j],S0[6][j],S0[7][j];z=s.fit([b.x],60);B.append(s.phys(z.x))
    s.x,s.o,s.eo,s.p,s.ep,s.W,s.ea,s.wa=S0
    for k_ in B[0]:print('  ',k_,np.round(np.percentile([x[k_] for x in B],[2.5,16,50,84,97.5]),3))
    pickle.dump(dict(x=b.x,B=B,q=s.phys(b.x)),open(f'joint3_{t}.pkl','wb'))
