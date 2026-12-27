"""66-ds2-a: third-star SED from Gaia+2MASS+WISE, with pair light subtracted.

Approximate filter-integrated black-body photometry (pivot wavelengths) and
CCM89 Rv=3.1 extinction; used only for stellar scale, not for a precision colour.
"""
from __future__ import annotations
import json, pathlib, sys
import numpy as np, pandas as pd
from scipy.optimize import least_squares
TEAM=pathlib.Path(__file__).resolve().parent
OUT=TEAM/'cache'/'contact_weight'
PLX=0.87528013741584 - (-0.0613167824921446)
PLXERR=0.011795486
D=1000/PLX; DSIG=D*PLXERR/PLX
AG=0.9577
RV=3.1

def ccm(lmicron):
    x=1/lmicron
    if x>=1.1:
        y=x-1.82
        a=1+0.17699*y-0.50447*y**2-0.02427*y**3+0.72085*y**4+0.01979*y**5-0.77530*y**6+0.32999*y**7
        b=1.41338*y+2.28305*y**2+1.07233*y**3-5.38434*y**4-0.62251*y**5+5.30260*y**6-2.09002*y**7
    else:
        a=.574*x**1.61; b=-.527*x**1.61
    return a+b/RV

# bands: pivot wavelengths micron; zero point in Jy; AB->Vega offset observed m = m_AB - offset
BANDS={
 'G':dict(lam=.622,zp=3228.,off=.128,seg='gaia'),
 'BP':dict(lam=.512,zp=3552.5,off=.024,seg='gaia'),
 'RP':dict(lam=.777,zp=2553.6,off=.382,seg='gaia'),
 'J':dict(lam=1.235,zp=1594.,off=.894,seg='ir'),
 'H':dict(lam=1.662,zp=1024.,off=1.372,seg='ir'),
 'Ks':dict(lam=2.159,zp=666.7,off=1.839,seg='ir'),
 'W1':dict(lam=3.368,zp=309.54,off=2.699,seg='ir'),
 'W2':dict(lam=4.618,zp=171.79,off=3.339,seg='ir'),
 'W3':dict(lam=12.082,zp=31.674,off=5.174,seg='ir'),
}
OBS={'G':13.976925,'BP':14.600765,'RP':13.195535,'J':12.169,'H':11.656,'Ks':11.546,'W1':11.490,'W2':11.517,'W3':11.214}
OBSERR={'G':.0012,'BP':.0040,'RP':.0040,'J':.022,'H':.021,'Ks':.024,'W1':.022,'W2':.020,'W3':.136}
GAIA_AG_RATIO=ccm(.622)
AV_FROM_G=AG/GAIA_AG_RATIO
print('plx',PLX,'d',D,'d_sig',DSIG,'A_G/A_V',GAIA_AG_RATIO,'AV from AG',AV_FROM_G)
print('A_band/AV',{k:round(ccm(v['lam']),4) for k,v in BANDS.items()})

def Bnu(T,lnu):
    # SI: fnu = (2 h nu^3/c^2)/(exp(h nu/kT)-1)
    h=6.62607015e-34; c=2.99792458e8; kb=1.380649e-23
    nu=c/(lnu*1e-6)
    return 2*h*nu**3/c**2/np.expm1(h*nu/(kb*T))

def m_ab(T,R,lam,av=AV_FROM_G):
    # Radius Rsun -> cm, distance pc -> cm. Flux density Fnu=pi Bnu (R/d)^2
    f=Bnu(T,lam)*np.pi*(R*6.957e10/(D*3.08567758e18))**2*10**(-0.4*av*ccm(lam))
    return -2.5*np.log10(f*1e26)+8.90  # fnu SI -> Jy (1 Jy = 1e-26 W m^-2 Hz^-1), AB zero 3631 Jy

def pred_mags(T,R,av=AV_FROM_G):
    return {k:m_ab(T,R,v['lam'],av)-v['off'] for k,v in BANDS.items()}

def fit_sed(subtract=None,mask=None,T3=5200,R3=2.8,av=None):
    if av is None: av=AV_FROM_G
    keys=[k for k in OBS if (mask is None or k in mask)]
    if subtract is not None:
        pair = subtract # dict of fractional flux in each band
    def residual(par,return_m=False):
        T,R=par[:2]
        pm=pred_mags(T,R,av)
        out=[]; model={}
        for k in keys:
            m=pm[k]
            if subtract is not None and pair.get(k,0)>0:
                # observed flux = third + pair; pair fraction fpair of total -> m_model = -2.5log((1-f)*10^-0.4m3 + f*10^-0.4mp)
                fp=pair[k]
                # relative pair SED mode is given as pair magnitude (assumed already extincted) in subtract['mag']
                mp=pair['mag'][k]
                mm=-2.5*np.log10((1-fp)*10**(-.4*m)+fp*10**(-.4*mp))
            else: mm=m
            model[k]=mm
            out.append((mm-OBS[k])/OBSERR[k])
        return out
    res=least_squares(residual,[T3,R3],bounds=([3000,0.2],[9000,15]),x_scale=[100,.5],max_nfev=150)
    T,R=res.x; pm=pred_mags(T,R,av); r=res.fun
    L=(R**2)*(T/5772)**4
    return dict(T=float(T),R=float(R),L=float(L),AV=float(av),models={k:float(pm[k]) for k in BANDS},
                chi2=float(np.sum(r*r)),n=len(keys),rmsmag=float(np.sqrt(np.mean((np.array(r)*np.array([OBSERR[k] for k in keys]))**2))),
                residuals={k:float(pm[k]-OBS[k]) for k in keys})

if __name__=='__main__':
    out={}
    out['no_pair']=fit_sed(); print('NO PAIR',{k:v for k,v in out['no_pair'].items() if k not in ('models','residuals')});print(' models',np.round(list(out['no_pair']['models'].values()),3),'res',np.round(list(out['no_pair']['residuals'].values()),3))
    # simple pair models: fixed Tpair, pair G fraction; generate Vega mags relative to pair G so pair G=0, then scale fraction
    for betaG in (.13,.19,.243):
        for Tp in (4000,4300,4600):
            pm=pred_mags(Tp,1.,AV_FROM_G) # same extinction; normalise G mag0
            mag={k:pm[k]-pm['G'] for k in BANDS}
            frac={}
            # Vega flux fraction relative G: f_k/f_G = 10^-0.4(m_k-m_G)
            for k in BANDS:
                # pair flux fraction of the TOTAL observed flux in band k, from its G share and colours
                frac[k]=betaG*10**(-0.4*(mag[k]-0.0))*10**(0.4*(OBS[k]-OBS['G']))
                if frac[k]>=.95: frac[k]=.95
            lab=f'betaG{betaG:.3f}_Tp{Tp}'
            rec=fit_sed(subtract={'mag':mag}); # fractional flux as function of band needs per-band fp not betaG only
            # refit with band-dependent fractions
            keys=list(OBS)
            def rr(par):
                T,R=par[:3] if len(par) else par
                pm3=pred_mags(T,R,AV_FROM_G); return [(((-2.5*np.log10((1-frac[k])*10**(-.4*pm3[k])+frac[k]*10**(-.4*mag[k])))-OBS[k])/OBSERR[k]) for k in keys]
            # implement by calling replacement below
            def resid(par):
                T,R=par; pm3=pred_mags(T,R,AV_FROM_G); out=[]
                for k in keys:
                    mm=-2.5*np.log10((1-frac[k])*10**(-.4*pm3[k])+frac[k]*10**(-.4*(OBS['G']+mag[k])))
                    out.append((mm-OBS[k])/OBSERR[k])
                return out
            res=least_squares(resid,[5200,2.8],bounds=([3000,.2],[9000,15]),x_scale=[100,.5],max_nfev=150)
            T,R=res.x; prm=pred_mags(T,R,AV_FROM_G); L=R*R*(T/5772)**4
            rec=dict(T=float(T),R=float(R),L=float(L),betaG=betaG,Tpair=Tp,chi2=float(np.sum(res.fun**2)),rmsmag=float(np.sqrt(np.mean((res.fun*np.array([OBSERR[k] for k in keys]))**2))),
                     frac={k:float(frac[k]) for k in keys},residuals={k:float((-2.5*np.log10((1-frac[k])*10**(-.4*prm[k])+frac[k]*10**(-.4*(OBS['G']+mag[k])))-OBS[k])) for k in keys})
            out[lab]=rec
            print(lab,'T %.0f R %.2f L %.2f chi2 %.1f rmsmag %.3f fracG %.3f fracK %.3f'%(T,R,L,rec['chi2'],rec['rmsmag'],frac['G'],frac['Ks']))
    # extinction sensitivity: scale AV 0.85..1.15
    for f in (.85,1.,1.15):
        rec=fit_sed(av=AV_FROM_G*f); print('AVx',f,'T %.0f R %.2f chi2 %.1f'%(rec['T'],rec['R'],rec['chi2']));out[f'no_pair_AVx{f}']=rec
    (OUT/'cw_sed.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
