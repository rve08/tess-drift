
import sys,numpy as np,pandas as pd,os
W='/home/claude/tess-drift/bulk/'; sys.path.insert(0,W); sys.path.insert(0,W+'tb'); import quadcheck,etv
from tbfit import BT
from confirm import delay
from dark import REF,AU,D
EB=pd.read_csv(W+'eb_g15.csv').drop_duplicates('source_id').set_index('source_id')
OR=pd.concat([pd.read_csv(W+'eb_orbital.csv'),pd.read_csv(W+'eb_outer.csv').query("solution_type=='AstroSpectroSB1'")],ignore_index=True).drop_duplicates('source_id').set_index('source_id')
def single(tic,sid,w=None,W2=None,which=0,nit=4,span=None,z=None):
    """time of every single eclipse (which=0 main, 1 second): own symmetric template, each eclipse on its own parabola; returns rows cycle, BTJD, late(d), error(d), sector"""
    e=EB.loc[sid]; f0=float(e.frequency); P=1/f0; ph=float(e.derived_primary_ecl_phase if which==0 else e.derived_secondary_ecl_phase); tr=float(e.reference_time); du=float(e.derived_primary_ecl_duration)*P
    if w is None: w=min(.55*du,.09*P) if du>0 else .06*P
    if W2 is None: W2=min(2.4*w,.23*P)
    if z is None: z=quadcheck.get(tic,60)
    t,f,s=etv.prep(z); X=(t-BT-tr)*f0-ph; E=np.round(X).astype(int); x=(X-E)*P; R=[]; span=span or min(.03,.5*w)
    order=np.argsort(E,kind='stable'); Eo=E[order]; uq,st=np.unique(Eo,return_index=True); idx={int(q):order[a:b] for q,a,b in zip(uq,st,np.r_[st[1:],len(Eo)])}
    for it in range(nit):
        sh={int(r[0]):r[2] for r in R}; ay,af=[],[]
        for q,i in idx.items():
            y=x[i]-sh.get(q,0.); m=np.abs(y)<W2; o=m&(np.abs(y)>w)
            if m.sum()<20 or (y[o]<0).sum()<5 or (y[o]>0).sum()<5: continue
            a=np.polyfit(y[o],f[i][o],2); ay.append(y[m]); af.append(f[i][m]/np.polyval(a,y[m]))
        if not ay: return np.zeros((0,5)),(w,W2,P,np.nan)
        tc,tv=etv.binmed(np.concatenate(ay).astype(float),np.concatenate(af).astype(float),-W2,W2,90); g=np.isfinite(tv); tv=np.interp(tc,tc[g],tv[g]); tv=np.where(np.abs(tc)>w,1.,(tv+tv[::-1])/2); R2=[]
        for q,i in idx.items():
            d0=sh.get(q,0.); xx=x[i]; m=np.abs(xx-d0)<W2; xm=xx[m]; fm=f[i][m]
            if m.sum()<20 or (xm-d0<-.35*w).sum()<5 or (xm-d0>.35*w).sum()<5 or (np.abs(xm-d0)<.4*w).sum()<3: continue
            G=d0+np.linspace(-span,span,121); C=[]
            for d in G:
                u=xm-d; M=np.interp(u,tc,tv); A=np.stack([M,M*u,M*u*u]); cf,*_=np.linalg.lstsq(A.T,fm,rcond=None); C.append(float(np.sum((fm-cf@A)**2)))
            j=int(np.argmin(C))
            if j in (0,120): continue
            pf=np.polyfit(G[j-1:j+2]-G[j],C[j-1:j+2],2)
            if pf[0]<=0: continue
            R2.append((float(q),float(np.median(t[i][m])),float(G[j]-pf[1]/(2*pf[0])),float(np.sqrt(C[j]/(m.sum()-4)/pf[0])),float(np.median(s[i][m]))))
        R=R2
    return np.array(R,float).reshape(-1,5),(w,W2,P,1-tv.min())
def orbit(sid):
    r=OR.loc[sid]; v=lambda c:float(r[c]); a=v('semi_major_axis')/v('parallax'); ec=v('eccentricity'); wv=np.radians(v('arg_periastron')); K=2*np.pi*a*AU*np.sin(np.radians(v('inclination')))/(v('period')*D*np.sqrt(1-ec**2)); return np.array([K,v('period'),np.sqrt(ec)*np.cos(wv),np.sqrt(ec)*np.sin(wv),REF+v('t_periastron')],float),a
def fit(R,p,floor=10,clip=4):
    y=R[:,2]*86400; er=np.hypot(R[:,3]*86400,floor); g=np.asarray(delay(p,R[:,1]),float); k=np.ones(len(R),bool); n=R[:,0]-R[:,0].mean()
    for _ in range(5):
        A=np.stack([np.ones(len(R)),n,g]); cf,*_=np.linalg.lstsq((A[:,k]/er[k]).T,y[k]/er[k],rcond=None); res=y-cf@A; k2=np.abs(res)<clip*max(1.4826*np.median(np.abs(res[k])),floor)
        if (k2==k).all() or k2.sum()<6: break
        k=k2
    C=np.linalg.inv((A[:,k]/er[k])@(A[:,k]/er[k]).T); ch=float(np.sum((res[k]/er[k])**2)/max(k.sum()-3,1)); y0=y-cf[:2]@A[:2]; s0=np.std(y[k]-np.polyval(np.polyfit(n[k],y[k],1,w=1/er[k]),n[k]))
    return dict(s=float(cf[2]),se=float(np.sqrt(C[2,2]*max(ch,1))),rms=float(np.std(res[k])),rms0=float(s0),n=int(k.sum()),N=len(k),y0=y0,res=res,er=er,g=cf[2]*g,k=k)
