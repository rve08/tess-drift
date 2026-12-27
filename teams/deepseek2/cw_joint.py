"""66-ds2-a: mass-budget arithmetic, Rømer amplitudes and joint consistency table."""
from __future__ import annotations
import json, pathlib, sys
import numpy as np
from scipy.optimize import brentq
TEAM=pathlib.Path(__file__).resolve().parent; OUT=TEAM/'cache'/'contact_weight'
sys.path.insert(0,str(TEAM)); import cw_roche as cr
PLX0=0.87528013741584; BIAS=-0.0613167824921446; PLX=PLX0-BIAS; PLXERR=0.011795486
M1=1.98847e30; MSUN=1.98847e30; RSUN=6.957e10; AU=1.495978707e11; C=2.99792458e8; DAY=86400.
P=154.731230442647; PERR=.29277188; E=.30641214454239385; INC=90.6503
APHOT=.358201597214894; APHOTERR=.021970952
APAR_AU=APHOT/PLX # because mas/plx mas * AU
APAR_ERR=np.sqrt((APHOTERR/PLX)**2+(APHOT/PLX**2*PLXERR)**2)
PYR=P/365.25

def arel(Mtot):
    return (Mtot*PYR**2)**(1/3)

def aphoto(m,M,beta):
    tot=m+M; return abs(m/tot-beta)*arel(tot)

def mass_for_path(M,beta,aph=APAR_AU):
    # aphoto asymptotes to (1-beta)*arel as m grows: minimum may fall below target
    f=lambda m: aphoto(m,M,beta)-aph
    mm=np.linspace(.3,12,1200); yy=np.array([f(x) for x in mm])
    roots=[]
    for i in range(len(mm)-1):
        if np.isfinite(yy[i])*np.isfinite(yy[i+1]) and yy[i]*yy[i+1]<0:
            roots.append(brentq(f,mm[i],mm[i+1]))
    return roots

def romer_char(m,M):
    tot=m+M; a=arel(tot); ap=a*M/tot
    return ap*np.sin(np.radians(INC))*AU/C, a*M/tot, ap

if __name__=='__main__':
    res={'plx_corr':PLX,'plx_err':PLXERR,'d_pc':1000/PLX,'d_err_pc':1000*PLXERR/PLX**2,'a_phot_au':APAR_AU,'a_phot_au_err':APAR_ERR,'beta_scan':{},'romer':{}}
    print('corrected plx',PLX,'d pc',1000/PLX,'a_phot AU',APAR_AU,'+-',APAR_ERR)
    for beta in (.10,.13,.15,.20,.243):
        res['beta_scan'][str(beta)]={}
        print('BETA',beta)
        for M in (.8,1.0,1.1,1.2,1.3,1.4,1.6,1.8):
            roots=mass_for_path(M,beta); r=roots[0] if roots else np.nan
            # normal/touch pair prediction
            apnorm=aphoto(1.4,M,beta)
            res['beta_scan'][str(beta)][str(M)]={'m_required':float(r) if np.isfinite(r) else None,'a1.4_pred_au':float(apnorm),'a1.4_pred_mas':float(apnorm*PLX)}
            print(' M %.1f -> m %.2f | a(m=1.4)=%.3f AU=%.3f mas'%(M,r,apnorm,apnorm*PLX))
    print('ROEMER characteristic (a_pair sin i/c seconds); one sinusoidal semi-amplitude is of this order')
    for m,M in [(1.4,1.0),(1.4,1.2),(1.4,1.3),(1.4,1.5),(1.88,1.3),(1.9,1.4),(2.1,1.6),(2.6,1.3)]:
        tau,_,ap=romer_char(m,M); res['romer'][f'{m}_{M}']={'tau_seconds':float(tau),'M_over_total':float(M/(m+M)),'a_pair_au':float(ap)}
        print(' m %.2f M %.2f Mfrac %.3f tau_char %.1f s a_pair %.3f AU'%(m,M,M/(m+M),tau,ap))
    # Roche model: best detached fit and critical at q=.83853
    q=.8385310
    for label,delta in [('best_underfill',-.24313834),('critical_touch',0.)]:
        v,f,oc,xl,com=cr.make_mesh(q,delta,nt=26,np_=48); n1=len(v)//2
        rec={'omegaL1':oc,'xL1':xl,'stars':[]}
        for vv,ff in [(v[:n1],f[f[:,0]<n1]),(v[n1:],f[f[:,0]>=n1]-n1)]:
            p0=vv[ff[:,0]];p1=vv[ff[:,1]];p2=vv[ff[:,2]]
            area=.5*np.linalg.norm(np.cross(p1-p0,p2-p0),axis=1).sum()
            vol=abs(np.sum(np.einsum('ij,ij->i',p0,np.cross(p1,p2)))/6)
            rvol=(3*vol/(4*np.pi))**(1/3); rec['stars'].append({'r_volume_over_a':float(rvol),'r_area_over_a':float(np.sqrt(area/(4*np.pi))),'z_pole_over_a':float(abs(vv[:,2]).max())})
        res[label]=rec
        print(label,rec)
    (OUT/'cw_joint.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
