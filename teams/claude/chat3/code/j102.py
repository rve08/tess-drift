"""claude3: independent joint fit for TIC 102929927. Thiele-Innes-free, all parameters physical."""
import sys,csv,json,pickle,re,numpy as np
from scipy.optimize import least_squares
csv.field_size_limit(10**9)
AU_KMS=4.740470463*365.25/365.25;C_AU_S=499.004784
def kep(M,e):
    M=np.mod(M,2*np.pi);E=M+e*np.sin(M)
    for _ in range(60):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def lst(s):return [x.strip() for x in s.strip().strip('"()[]{}').split(',')]
def loadpos(sid,d='.'):
    o=[]
    for r in csv.DictReader(open(f'{d}/{sid}_EPOCH_ASTROMETRY.csv')):
        try:pf=float(r['parallax_factor_al']);tb=float(r['obs_time_bary_corr'])
        except ValueError:continue
        t=np.array([int(x) for x in lst(r['obs_time_tcb'])],float);psi=np.array(lst(r['scan_pos_angle']),float)
        f=lambda k:np.array([float(x) if x.lower() not in('nan','null','') else np.nan for x in lst(r[k])])
        w,e=f('centroid_pos_al'),f('centroid_pos_error_al');u=np.array([x.lower().startswith('t') or x=='1' for x in lst(r['used_by_agis_al'])])
        k=u&np.isfinite(w)&np.isfinite(e)&(np.arange(len(w))>0)
        if k.sum()<3:continue
        m=np.median(w[k]);s=max(.05,1.4826*np.median(abs(w[k]-m)));k&=abs(w-m)<5*s
        o.append((np.mean(t[k])/86400e9-1802.5+tb/86400e9,np.radians(psi[0]),pf,w[k].mean(),max(.05,w[k].std()/np.sqrt(k.sum())),r['multipeak'].lower().count('t'),r['blended'].lower().count('t')))
    return np.array(sorted(o))
def loadrv(sid,d='.'):
    o=[(float(r['obs_time_rv'])-1802.5,float(r['radial_velocity']),float(r['radial_velocity_error'])) for r in csv.DictReader(open(f'{d}/{sid}_EPOCH_PARAMETERS_RVS_SINGLE.csv')) if r['rv_validity_flag']=='true' and r['radial_velocity'] not in('','NaN')]
    return np.array(sorted(o))
def loadt():
    o=pickle.load(open('t102.pkl','rb'));a=[]
    for n,k in(('p',0),('s',1)):
        for r in o[n]:a.append((r[1],r[2],max(r[3],15.),k))
    return np.array(a)
class J:
    """x = lnP,e,tp,w3,  then linear parts solved per data set. w3 = argument of the bright (third) star"""
    def __init__(s,T,V,W,jt=0,jv=0,jp=.0,extra=None):
        s.T,s.V,s.W=T,V,W;s.st=np.hypot(T[:,2],jt);s.sv=np.hypot(V[:,2],jv);s.sp=np.hypot(W[:,4],jp);s.extra=extra
    def xy(s,t,p):
        P,e=np.exp(p[0]),p[1];E=kep(2*np.pi*(t-p[2])/P,e);return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E),E
    def los(s,t,p):   # z/a sin i of the bright star, positive away
        X,Y,_=s.xy(t,p);return X*np.sin(p[3])+Y*np.cos(p[3])
    def lt(s,p,t=None):   # design for times: pair is opposite to the bright star
        T=s.T;return np.c_[T[:,3]==0,T[:,3]==1,(T[:,0]-2500)/1000,-s.los(T[:,0],p)].astype(float)
    def lv(s,p):
        P,e=np.exp(p[0]),p[1];X,Y,E=s.xy(s.V[:,0],p);n=2*np.pi/P;d=1-e*np.cos(E);vx=-np.sin(E)/d;vy=np.sqrt(1-e*e)*np.cos(E)/d
        return np.c_[np.ones(len(E)),(vx*np.sin(p[3])+vy*np.cos(p[3]))*n*C_AU_S*0+(vx*np.sin(p[3])+vy*np.cos(p[3]))*n*149597870.7/86400]   # coefficient = a sin i in AU
    def lp(s,p):
        W=s.W;sn,c=np.sin(W[:,1]),np.cos(W[:,1]);y=(W[:,0]-1200)/365.25;X,Y,_=s.xy(W[:,0],p);u=X*np.cos(p[3])-Y*np.sin(p[3]);v=X*np.sin(p[3])+Y*np.cos(p[3])
        A=[sn,c,W[:,2],y*sn,y*c]
        # u along node, v*cos i perpendicular: four TI-like terms with w fixed -> x_node(2) , v(2)
        A+=[u*c,u*sn,v*c,v*sn]
        if s.extra is not None:A+=list(s.extra.T)
        return np.array(A).T
    @staticmethod
    def sol(A,y,s):
        q=np.linalg.lstsq(A/s[:,None],y/s,rcond=None)[0];return q,(y-A@q)/s
    def res(s,p,use='tvp',free=False):
        r=[]
        if 't' in use:r.append(s.sol(s.lt(p),s.T[:,1],s.st)[1])
        if 'v' in use:r.append(s.sol(s.lv(p),s.V[:,1],s.sv)[1])
        if 'p' in use:r.append(s.sol(s.lp(p),s.W[:,3],s.sp)[1])
        return np.concatenate(r)
    def fit(s,use,Ps=np.geomspace(2500,9000,9),es=(.1,.4),nT=5):
        b=None
        for P in Ps:
            for e in es:
                for k in range(nT):
                    for w in(0.5,2.6,4.7) :
                        try:r=least_squares(s.res,[np.log(P),e,1500+k*P/nT,w],args=(use,),bounds=([np.log(1000),0,-3e4,-20],[np.log(40000),.93,3e4,20]),x_scale=[.05,.05,100,.2],max_nfev=40)
                        except Exception:continue
                        if b is None or r.cost<b.cost:b=r
        return b
    def phys(s,p):
        q=s.sol(s.lt(p),s.T[:,1],s.st)[0];v=s.sol(s.lv(p),s.V[:,1],s.sv)[0];h=s.sol(s.lp(p),s.W[:,3],s.sp)[0]
        P=np.exp(p[0]);ap=q[3]/C_AU_S;a3=v[1];plx=h[2];n=(h[5]+1j*h[6]);m=(h[7]+1j*h[8]);sz=abs(n)      # n = a (cos O + i sin O); m= a cos i * (-sin O + i cos O)
        ci=(m/(1j*n)).real if sz else 0;bad=(m/(1j*n)).imag;i=np.degrees(np.arccos(np.clip(ci,-1,1)));si=np.sin(np.radians(i));M=((ap+a3)/si)**3/(P/365.25)**2 if ap+a3>0 else np.nan
        return dict(P=P,Pyr=P/365.25,e=p[1],tp=p[2],w=np.degrees(p[3])%360,ap_sini=ap,a3_sini=a3,plx=plx,a_mas=sz,i=i,skew=bad,node=np.degrees(np.angle(n))%360,m3=M*ap/(ap+a3),mp=M*a3/(ap+a3),size=sz/plx*si/a3 if a3 else np.nan,gamma=v[0],pm=(h[3],h[4]))
if __name__=='__main__':
    T,V,W=loadt(),loadrv('1121970222222273280'),loadpos('1121970222222273280')
    print(len(T),len(V),len(W),'pos span',W[0,0],W[-1,0],'rv span',V[0,0],V[-1,0],'multipeak',(W[:,5]>0).sum(),'blended',(W[:,6]>0).sum())
    A0=np.c_[np.sin(W[:,1]),np.cos(W[:,1]),W[:,2],W[:,0]*np.sin(W[:,1]),W[:,0]*np.cos(W[:,1])]
    j=J(T,V,W,jt=8,jv=.5,jp=.3);o={}
    for u in('t','v','p','tv','tp','vp','tvp'):
        b=j.fit(u);o[u]=b.x;rr=[np.sqrt(np.mean(j.res(b.x,k)**2)) for k in 'tvp'];print(u,'chi2 %.1f'%(2*b.cost),'norm rms t/v/p',np.round(rr,2),{k:(np.round(v,2) if not isinstance(v,tuple) else np.round(v,1)) for k,v in j.phys(b.x).items()},flush=True)
    pickle.dump(o,open('j102.pkl','wb'))
