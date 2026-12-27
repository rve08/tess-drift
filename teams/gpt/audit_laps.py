from audit_match import *
from itertools import product
items,files=load()
def diff(t,s,u):
    x,y=fix(files[t,s,'qlp'],s)
    return float(np.interp(u,x,y-x))*86400
def audit(t,mode):
    nor=t=='216088118'
    cat='../claude/'+('chat4/more_laps.csv' if nor else 'shared/quad_laps.csv')
    g=next(r for r in d.read(cat) if r['tic']==t)
    P,dp,e,tp,dt,w,pa,pb=[float(g[k]) for k in ['P_out_d','P_out_err','e','t_peri_btjd_tcb','t_peri_err','omega_deg','pair_A_d','pair_B_d']]
    w=np.deg2rad(w)
    r=[v for v in d.read('../claude/'+('chat4/more_laps/eclipse_times.csv' if nor else 'chat5/quad_laps_times.csv')) if v['tic']==t]
    key='pair' if nor else 'eclipse'
    sec=np.array([int(v['sector']) for v in r])
    u,y,sig=np.array([[float(v[k]) for k in ['btjd','late_s','error_s']] for v in r]).T
    masks={'216088118':[103],'273919067':[15,83],'309025182':[100],'250119205':[101,102]}
    suspect=np.isin(sec,masks[t])
    change=np.array([diff(t,s,x) if flag else 0 for flag,s,x in zip(suspect,sec,u)])
    if mode=='drop':sig[suspect & (sec!=83)]=1.e9
    if mode=='correct':y+=change
    k=np.array([v[key] for v in r])
    ab=np.array([np.char.startswith(k,p) for p in 'AB'])
    grav=np.array([pa,pb])**2*86400/(2*np.pi*P)>30
    if 'travel' in sys.argv:grav[:]=False
    X=np.stack([*(k==i for i in np.unique(k)),*[(u-2700)/1000*p for p in ab]],axis=1)/sig[:,None]
    proj=np.eye(len(r))-X@np.linalg.pinv(X)
    b=proj@(y/sig)
    def grid(p,e,ep,w,n):
        grid=np.linspace(-2,2,n)
        a,c=np.meshgrid(grid,grid)
        m=2*np.pi*(u[None,:]-ep-dt*p/P*c.reshape(-1,1))/(p+dp*p/P*a.reshape(-1,1))
        E=m.copy()
        for _ in range(9):E-=(E-e*np.sin(E)-m)/(1-e*np.cos(E))
        g=(np.cos(E)-e)*np.sin(w)+np.sqrt(1-e*e)*np.sin(E)*np.cos(w)
        v=np.arctan2(np.sqrt(1-e*e)*np.sin(E),np.cos(E)-e)
        M=(v-m+np.pi)%(2*np.pi)-np.pi+e*np.sin(v)
        best=(1e100,)
        for inc in product(*[[0,1] if x else [0] for x in grav]):
            Z=np.stack([g*j for j in ab]+[M*j for j,x in zip(ab,inc) if x],axis=2)/sig[None,:,None]
            Z=proj@Z
            inv=np.linalg.pinv(Z)
            co=inv@b
            q=np.sum(((Z@co[:,:,None])[:,:,0]-b)**2,axis=1)
            q[(co[:,2:]<0).any(1)]=np.inf
            i=q.argmin()
            if q[i]<best[0]:best=q[i],co[i],np.linalg.norm(inv[i],axis=1)
        return best
    q,co,er=grid(P,e,tp,w,5)
    gen=np.random.default_rng(7)
    count=0
    for _ in range(300):
        p=gen.uniform(100,1500)
        z=grid(p,gen.uniform(0,.8),gen.uniform(0,p)+1000,gen.uniform(0,2*np.pi),5)
        count+=int(z[0]<=q)
    print(t,mode,len(r),round(b@b,1),round(q,1),np.round(co,1),np.round(er,1),count,'shift',change[suspect].round(1),flush=True)
for t in ['216088118','273919067','309025182','250119205']:
    for m in ['before','correct','drop']:audit(t,m)
