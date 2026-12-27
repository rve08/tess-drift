# Fast fits (scatter fixed at my joint values): leave-one-out, subsets, and rival periods.
import numpy as np
from scipy.optimize import least_squares
from check_model import *
import check_model as model
JT,JV=(15.12,12.25),.95
def resid(q,mode,mt,mv,Pfix,extra,out=False):
    if Pfix: q=np.r_[Pfix,q]
    P,h,k,ph=q; e=min(h*h+k*k,.97); w=np.arctan2(k,h); Tp=1950+ph*P; R=[]; c={}
    if mode!='rv':
        st=np.sqrt(e_t**2+np.where(s,JT[1],JT[0])**2)[mt]; D=design_t(P,e,Tp,w,mt,extra)[0]/st[:,None]; b=np.linalg.lstsq(D,y[mt]/st,rcond=None)[0]; R.append(y[mt]/st-D@b); c['t']=b
    if mode!='time':
        sv=np.sqrt(e_v**2+JV**2)[mv]; D=design_v(P,e,Tp,w,mv)[0]/sv[:,None]; b=np.linalg.lstsq(D,v[mv]/sv,rcond=None)[0]; R.append(v[mv]/sv-D@b); c['v']=b
    R=np.concatenate(R); return (R,c,e,w,Tp,P) if out else R
def fit(mode='joint',mt=None,mv=None,Pfix=None,extra=None,starts=None,emax=.95):
    mt=np.ones(len(t),bool) if mt is None else mt; mv=np.ones(len(tv),bool) if mv is None else mv; best=None
    starts=starts or [[750,.70,.09,.006],[754,.61,.08,-.008],[748,.6,.3,.03]]
    for q0 in starts:
        q0=q0[1:] if Pfix else q0; lo=[600,-.97,-.97,-.6];hi=[940,.97,.97,.6]
        if not Pfix and not 600<q0[0]<940: lo[0],hi[0]=q0[0]*.8,q0[0]*1.2
        r=least_squares(resid,q0,args=(mode,mt,mv,Pfix,extra),x_scale=[4,.05,.05,.01][1 if Pfix else 0:],bounds=(lo[1:] if Pfix else lo,hi[1:] if Pfix else hi),max_nfev=100)
        if best is None or 2*r.cost<best[0]: best=(2*r.cost,r.x)
    R,c,e,w,Tp,P=resid(best[1],mode,mt,mv,Pfix,extra,True); o=dict(chi2=best[0],P=P,e=e,w=np.degrees(w),Tp=Tp,c=c)
    if 't' in c: o['A']=c['t'][3]
    if 'v' in c: o['K']=c['v'][1]
    if len(c)==2: o.update(zip(('Kab','semi','f','Mc','Mab'),derived(P,e,w,o['A'],o['K'])))
    return o
def line(n,o): print('%-34s'%n,' '.join('%s=%.4g'%(k,o[k]) if k!='P' else 'P=%.1f'%o[k] for k in('P','e','A','K','Kab','semi','Mc','Mab','chi2') if k in o),flush=True)
if __name__=='__main__':
    line('all',fit()); al=np.ones(len(tv),bool); R=[]
    for k in range(len(tv)):
        m=al.copy(); m[k]=False; o=fit(mv=m); R.append((o['Mc'],o['K'],o['P'],o['e'],tv[k],v[k]))
    R=np.array(R)
    for r in R[np.argsort(R[:,0])][[0,1,2,-2,-1]]: print('   drop v=%6.1f at %.1f: M=%.3f K=%.2f P=%.1f e=%.3f'%(r[5],r[4],r[0],r[1],r[2],r[3]))
    print('   leave one velocity out: M %.3f to %.3f, P %.1f to %.1f, e %.3f to %.3f'%(R[:,0].min(),R[:,0].max(),R[:,2].min(),R[:,2].max(),R[:,3].min(),R[:,3].max()))
    m=v>5; line('drop both lowest velocities',fit(mv=m)); line('velocities before BTJD 1000',fit(mv=tv<1000)); line('velocities after BTJD 1000',fit(mv=tv>1000))
    R=[]
    for q in sorted(set(sec)):
        o=fit(mt=sec!=q); R.append((o['Mc'],o['P'],o['e'],q))
    R=np.array(R); print('   leave one sector out: M %.3f to %.3f, P %.1f to %.1f, e %.3f to %.3f'%(R[:,0].min(),R[:,0].max(),R[:,1].min(),R[:,1].max(),R[:,2].min(),R[:,2].max()))
    line('no full-frame sectors',fit(mt=~ffi)); line('separate full-frame offset',fit(extra='ffi')); line('primary only',fit(mt=~s)); line('secondary only',fit(mt=s))
    o=fit(); R_,c,e,w,Tp,P=resid(np.r_[o['P'],np.sqrt(o['e'])*np.cos(np.radians(o['w'])),np.sqrt(o['e'])*np.sin(np.radians(o['w'])),(o['Tp']-1950)/o['P']],'joint',al.repeat(1) if 0 else np.ones(len(t),bool),al,None,None,True)
    rt=R_[:len(t)]*np.sqrt(e_t**2+np.where(s,JT[1],JT[0])**2); print('rms p %.1f s %.1f all %.1f'%(np.sqrt((rt[~s]**2).mean()),np.sqrt((rt[s]**2).mean()),np.sqrt((rt**2).mean())),'median quoted error %.1f'%np.median(e_t))
    a={k:x for k,x in zip(sec[~s],rt[~s])}; b={k:x for k,x in zip(sec[s],rt[s])}; kk=sorted(a); print('correlation of primary and secondary misfit in the same sector %.2f'%np.corrcoef([a[k] for k in kk],[b[k] for k in kk])[0,1])
    # rival periods
    st=[[0,h,k,p] for h,k in((.3,.1),(.7,.1),(.5,-.5),(-.5,.5),(-.6,-.2),(.85,.1)) for p in(-.4,-.2,0,.2,.4)]
    print('--- fixed rival periods: chi2 for joint / times / velocities (best is',round(o['chi2'],1),')')
    for Pf in (376,500,650,690,700,710,720,730,740,750,760,770,780,800,850,1000,1127,1500):
        print('   P=%5d  joint %.1f  times %.1f  velocities %.1f'%(Pf,*[fit(md,Pfix=Pf,starts=st)['chi2'] for md in('joint','time','rv')]),flush=True)
