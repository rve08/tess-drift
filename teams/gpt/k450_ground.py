from k450_tess import *
from pathlib import Path
import re
clk=np.loadtxt('k450_clock.csv',delimiter=',')
def old():
    raw=Path('cache/tri/450662599/asas3.txt').read_text()
    out=[]
    for b in re.split(r'^#dataset=',raw,flags=re.M)[1:]:
        def key(k):return re.search('^#'+k+r'=\s*(\S+)',b,re.M)[1]
        r=float(key('ra'))*15;d=float(key('dec'));u=key('desig')
        sep=3600*np.hypot((r-186.92979016)*np.cos(np.deg2rad(d)),d+61.55067978)
        good=sep<20 and u=='122743-6133.0'
        print('ASAS3',b.splitlines()[0],u,round(sep,2),good)
        if not good:continue
        for line in b.splitlines()[1:]:
            a=line.split()
            if len(a)!=13 or a[11] not in ['A','B']:continue
            for ap,j in enumerate([2,3,1,4,5]):
                v=float(a[j]);e=float(a[j+5])
                if 8<v<13 and 0<e<.13:out.append(['old'+str(ap),b.split()[0],float(a[0])-7000,v,e])
    return out
def new():
    rows=[]
    with open('cache/noorbit/obs/a145529102.csv') as h:
        for a in csv.DictReader(s for s in h if not s.startswith('#')):
            if a['detected']=='1' and a['quality']=='0' and 0<float(a['mag_err'])<.08:
                rows.append([a['band'],a['camera'],float(a['bjd'])-2457000,float(a['mag']),float(a['mag_err'])])
    return rows
def phase(t):
    return np.array([((t-ep+p/2)%p)-p/2 for ep,p,w,h in clk]).T
def prep(rows,tag,cam=None):
    a=[r for r in rows if r[0]==tag and (cam is None or r[1]==cam)]
    k=np.array([r[1] for r in a])
    t,m,e=np.array([r[2:] for r in a]).T
    x=phase(t)
    y=m.copy()
    ok=np.zeros(len(t),bool)
    for cc in np.unique(k):
        j=k==cc
        if sum(j)<30:continue
        med=np.median(m[j&(np.min(abs(x),axis=1)>.25)])
        y[j]=1-10**(-.4*(m[j]-med));ok[j]=True
        if cam or tag=='old0':print('baseline',tag,cc,sum(j),round(med,4),round(t[j].min()),round(t[j].max()))
    return t[ok],y[ok],k[ok]
def fit(t,y,k,shift=True):
    x=phase(t);u=np.unique(k)
    X=(k[:,None]==u).astype(float)
    def res(q):
        m=np.exp(-np.log(2)*abs(2*(x-q[2:4])/q[4:6])**3.25)
        return X@q[6:]+m@q[:2]-y
    f=least_squares(res,np.r_[.17,.085,0,0,.19,.19,np.zeros(len(u))],bounds=(np.r_[-.05,-.05,-.08,-.08,.06,.06,np.full(len(u),-.15)],np.r_[.4,.4,.08,.08,.32,.32,np.full(len(u),.15)]),loss='soft_l1',f_scale=.018 if min(t)>-1500 else .04)
    if not f.success:raise RuntimeError('ground fit failed')
    return f.x[:6]
def analyze(rows,tag,cam=None):
    t,y,k=prep(rows,tag,cam)
    if len(t)<50:return
    day=np.floor(t+.5);days,j=np.unique(day,return_inverse=True)
    mid=(t.max()+t.min())/2
    ar=[t<=mid,t>mid]
    a,b=[fit(t[i],y[i],k[i]) for i in ar]
    x=phase(t);names=np.unique(k)
    # Test core and the complete fixed profile separately with camera-specific offsets and depths.
    tests=[]
    rng=np.random.default_rng(450662599)
    samples=rng.multinomial(len(days),np.ones(len(days))/len(days),size=2000)
    for mode in ['profile','core']:
        v=np.exp(-np.log(2)*abs(2*x/.195)**3.25) if mode=='profile' else (abs(x)<.055).astype(float)
        ok=np.ones(len(t),bool) if mode=='profile' else ((abs(x).min(axis=1)>.24)|(abs(x).min(axis=1)<.055))
        X=(k[:,None]==names).astype(float)
        age=(t-mid)/365.25
        A=np.c_[X,X*age[:,None],X*v[:,0,None],X*v[:,1,None],(v[:,0]+.53*v[:,1])*age]
        Z=A[ok];Y=y[ok]
        co=np.linalg.lstsq(Z,Y,rcond=None)[0]
        for _ in range(7):
            rr=Z@co-Y;w=np.minimum(1,max(.012,2*mad(rr))/np.maximum(abs(rr),1e-8))
            co=np.linalg.lstsq(Z*w[:,None]**.5,Y*w**.5,rcond=None)[0]
        # paired night bootstrap via weighted normal equations with robust weights frozen
        def stack(mat):
            out=np.zeros((len(days),mat.shape[1]))
            np.add.at(out,j[ok],mat)
            return samples@out
        M=stack((Z[:,:,None]*Z[:,None,:]*w[:,None,None]).reshape(len(Y),-1)).reshape(len(samples),Z.shape[1],-1)
        rhs=stack(Z*(w*Y)[:,None])
        est=(np.linalg.pinv(M)@rhs[:,:,None])[:,-1,0]
        se=est.std()
        tests.extend([co[-1],se,np.mean(est*co[-1]<=0)])
    hits=[len(set(day[z&(abs(x[:,i])<.055)])) for z in ar for i in range(2)]
    print(tag,cam,'days',len(days),'core',hits,'split',round(mid),'early late',np.round([a,b],4),'per yr',np.round(tests,5),flush=True)
    return [tag,cam,len(days),mid,*hits,*a,*b,*tests]
if __name__=='__main__':
    rows=old()+new()
    with open('k450_ground.csv','w',newline='') as h:
        w=csv.writer(h);w.writerow('survey camera nights split h1 h2 h3 h4 earlyA earlyB dt1 dt2 w1 w2 lateA lateB dt3 dt4 w3 w4 slope se tail core_slope core_se core_tail'.split())
        for tag in sorted(set(r[0] for r in rows)):
            for cam in [None]+sorted(set(r[1] for r in rows if r[0]==tag and tag in ['old0','old2','g','V'])):
                result=analyze(rows,tag,cam)
                if result:w.writerow(result);h.flush()
