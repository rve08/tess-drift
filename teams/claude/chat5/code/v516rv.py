# V516 Cam: Gaia's velocities of both stars. Orbit shape free, period and main eclipse from TESS
import sys,csv;sys.path.insert(0,'code')
import numpy as np
from scipy.optimize import least_squares
from v516c import Mconj,kep,P,T0,ecos
import io,contextlib
csv.field_size_limit(10**9)
D=list(csv.DictReader(open('data/v516_EPOCH_PARAMETERS_RVS_DOUBLE.csv')));S=list(csv.DictReader(open('data/v516_EPOCH_PARAMETERS_RVS_SINGLE.csv')))
if __name__=='__main__':
    print(len(D),'double rows',len(S),'single rows');print([k for k in D[0]][:40]);tk=[k for k in D[0] if 'time' in k.lower()];print(tk)
    for r in D[:4]:print({k:r[k][:24] for k in D[0] if k not in('solution_id','source_id')})
    for r in S[:3]:print({k:r[k][:24] for k in S[0] if k not in('solution_id','source_id')})
    G=[]
    for r in D:
        if r['rv_validity_flag_primary']!='true' or r['rv_validity_flag_secondary']!='true':continue
        try:G.append((float(r['obs_time_rv'])-1802.5+float(r['obs_time_bary_corr'])/86400e9,float(r['radial_velocity_primary']),float(r['radial_velocity_primary_error']),float(r['radial_velocity_secondary']),float(r['radial_velocity_secondary_error'])))
        except ValueError:pass
    G=np.array(G);G=G[np.abs(G[:,1])<200];t,a,ea,b,eb=G.T;print('valid visits',len(G),'from %.0f to %.0f'%(t.min(),t.max()));ph=((t-T0)/P)%1
    for p,x,y in sorted(zip(ph,a,b)):print('   phase %.3f  %7.1f %7.1f'%(p,x,y))
    def vel(h,c,K,g,sgn):
        e=np.hypot(c,h);w=np.arctan2(h,c);M=Mconj(np.pi/2-w,e)+2*np.pi*(t-T0)/P;E=kep(M,e);nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));return g+sgn*K*(np.cos(nu+w)+e*np.cos(w))
    def res(q,jit,sw):
        h,c,K1,K2,g=q;v1,v2=vel(h,c,K1,g,1),vel(h,c,K2,g,-1)
        A,EA,B_,EB=(a,ea,b,eb) if not sw else (b,eb,a,ea)
        # Gaia may have swapped the two stars in a visit: take the better way round
        r1=np.r_[(A-v1)/np.hypot(EA,jit),(B_-v2)/np.hypot(EB,jit)];r2=np.r_[(B_-v1)/np.hypot(EB,jit),(A-v2)/np.hypot(EA,jit)];n=len(t);k=(r1[:n]**2+r1[n:]**2)<=(r2[:n]**2+r2[n:]**2)+30;return np.r_[np.where(k,r1[:n],r2[:n]),np.where(k,r1[n:],r2[n:])]
    for sw in(0,1):
        best=None
        for h0 in(-.3,0,.33):
            for c0 in(.15,.25):
                f=least_squares(lambda q:res(q,2.,sw),[h0,c0,90,95,-5],loss='soft_l1',bounds=([-.8,-.8,5,5,-100],[.8,.8,250,250,100]))
                if best is None or f.cost<best.cost:best=f
        r=res(best.x,2.,sw);J=best.jac;C=np.linalg.inv(J.T@J);h,c,K1,K2,g=best.x;s=np.sqrt(np.diag(C))*max(1,np.sqrt((r**2).sum()/(len(r)-5)));print('star eclipsed in the main eclipse = Gaia\'s',('first','second')[sw],'| chi2 %.0f for %d'%((r**2).sum(),len(r)),'e sin w %.3f+-%.3f e cos w %.3f+-%.3f K1 %.1f+-%.1f K2 %.1f+-%.1f centre %.1f'%(h,s[0],c,s[1],K1,s[2],K2,s[3],g))
        e=np.hypot(h,c);f_=1.036149e-7*(1-e*e)**1.5*P;si=np.sin(np.radians(81.73));print('     e %.3f w %.1f deg; masses %.2f and %.2f Suns; distance between the stars %.2f solar radii'%(e,np.degrees(np.arctan2(h,c)),f_*(K1+K2)**2*K2/si**3,f_*(K1+K2)**2*K1/si**3,.0197628*np.sqrt(1-e*e)*P*(K1+K2)/si))
    # the old reading forced: e sin w = -0.008
    f=least_squares(lambda q:res([-.008,*q],2.,0),[.19,90,95,-5]);print('with e sin w = -0.008 forced: chi2 %.0f'%(res([-.008,*f.x],2.,0)**2).sum());f=least_squares(lambda q:res([-.008,*q],2.,1),[.19,90,95,-5]);print('   stars swapped: chi2 %.0f'%(res([-.008,*f.x],2.,1)**2).sum())
