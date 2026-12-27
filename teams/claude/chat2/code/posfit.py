import csv,re,numpy as np,sys
sys.path.insert(0,'/home/claude/rv/et');from rvonly import E_
T2=2*np.pi;csv.field_size_limit(10**9)
def arr(s): return [x.strip() for x in s.strip().strip('()[]{}"').split(',')]
def load(f):
    V=[];global V0;V0=[]
    for r in csv.DictReader(open(f)):
        if not r['parallax_factor_al'].strip(): V0.append(1);continue
        t=arr(r['obs_time_tcb']);psi=arr(r['scan_pos_angle']);w=arr(r['centroid_pos_al']);e=arr(r['centroid_pos_error_al']);u=arr(r['used_by_agis_al']);pf=float(r['parallax_factor_al'])
        k=[i for i in range(len(t)) if i>0 and u[i].lower() in('true','1','t') and w[i].lower() not in('nan','null','') and e[i].lower() not in('nan','null','')]
        if len(k)<3: continue
        ww=np.array([float(w[i]) for i in k]);m=np.median(ww);g=abs(ww-m)<5*max(.05,1.48*np.median(abs(ww-m)))
        V.append((np.mean([int(t[i]) for i in k])/86400e9-1802.5+float(r['obs_time_bary_corr'])/86400e9,np.radians(float(psi[k[0]])),pf,ww[g].mean(),max(.05,ww[g].std()/np.sqrt(g.sum())),r['multipeak'][:5],r['blended'][:5]))
    V.sort();return V
def design(t,psi,pf,orb=None,poly=1):
    y=(t-1200)/365.25;s,c=np.sin(psi),np.cos(psi);X=[s,c,pf]
    for k in range(1,poly+1): X+=[y**k*s,y**k*c]
    if orb is not None:
        P,e,tp=orb;E=E_((T2*(t-tp)/P)%T2,e);x=np.cos(E)-e;z=np.sqrt(1-e*e)*np.sin(E);X+=[x*c,x*s,z*c,z*s]  # A,B,F,G
    return np.array(X).T
def TI(A,B,F,G):
    p=(A*A+B*B+F*F+G*G)/2;q=A*G-B*F;a=np.sqrt(p+np.sqrt(max(0,(p-q)*(p+q))));ci=q/a**2;wpO=np.arctan2(B-F,A+G);wmO=np.arctan2(-B-F,A-G);w=np.degrees((wpO+wmO)/2)%180;O=np.degrees((wpO-wmO)/2)%180;return a,np.degrees(np.arccos(np.clip(ci,-1,1))),w,O
def fit(X,y,s): 
    q=np.linalg.lstsq(X/s[:,None],y/s,rcond=None)[0];return q,((y-X@q)/s)
if __name__=='__main__':
    V=load('/home/claude/rv/et/astro/1121970222222273280_EPOCH_ASTROMETRY.csv');t,psi,pf,w,e=np.array([v[:5] for v in V]).T;print(len(V),'visits',t.min(),t.max(),'median err',np.median(e),'multipeak',sum('t' in v[5].lower() for v in V))
    jit=0.
    for poly in(1,2,3):
        q,r=fit(design(t,psi,pf,poly=poly),w,np.ones_like(e));print('motion of degree',poly,'rms %.2f mas'%r.std(),'parallax %.2f'%q[2])
    rng=np.random.default_rng(1);n=len(t)
    for lab,orb,wp,ax in(('4170',(4170,.13,1323),26,3.5),('4741',(4741,.17,1612),52,5.0),('5389',(5389,.23,1684),56,6.4)):
        X=design(t,psi,pf,orb);s=np.ones_like(e);q,r=fit(X,w,s);mad=1.48*np.median(abs(r));k=abs(r)<5*mad;q,r=fit(X[k],w[k],s[k]);a,i,om,O=TI(*q[-4:]);B=[]
        for _ in range(2000):
            j=rng.choice(np.where(k)[0],k.sum());qq,_r=fit(X[j],w[j],s[j]);aa,ii,oo,OO=TI(*qq[-4:]);B.append((aa/qq[2]*np.sin(np.radians(ii)),(oo-om+90)%180-90,qq[2],ii,aa))
        B=np.array(B);sd=(np.percentile(B,84,0)-np.percentile(B,16,0))/2;d=(om-wp+90)%180-90
        print(f'P {lab}: rms {r.std():.2f} mas ({k.sum()} of {n}) parallax {q[2]:.2f}+-{sd[2]:.2f} | w {om:.0f}+-{sd[1]:.0f} predicted {wp} (diff {d:.0f}) | size x sin i {a/q[2]*np.sin(np.radians(i)):.2f}+-{sd[0]:.2f} AU predicted {ax} (ratio {a/q[2]*np.sin(np.radians(i))/ax:.2f}) | a {a:.1f} mas i {i:.0f}+-{sd[3]:.0f} node {O:.0f} pm {q[3]:.1f} {q[4]:.1f}')
