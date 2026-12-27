"""Explore joint Fourier decomposition of overlapping eclipses in the two lap stars."""
from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd
from astropy.io import fits

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"quad_laps"

PERIODS={459959916:(1.05448,8.76824),95928255:(2.36543,4.42659)}
CHOOSE={
 459959916:{5:("QLP",5),32:("TESS-SPOC",32),98:("SPOC",98)},
 95928255:{8:("QLP",8),35:("QLP",35),61:("QLP",61),88:("QLP",88)},
}

def load_choice(m,tic,prov,seq):
    r=m[(m.tic==tic)&(m.provenance==prov)&(m.seq==seq)].iloc[0]
    with fits.open(r.path) as h:
        d=h[1].data
        names=h[1].columns.names
        q=np.asarray(d['QUALITY'])
        if 'PDCSAP_FLUX' in names:
            fc,ec='PDCSAP_FLUX','PDCSAP_FLUX_ERR'; provuse='PDCSAP'
        elif 'KSPSAP_FLUX' in names:
            fc,ec='KSPSAP_FLUX','KSPSAP_FLUX_ERR'; provuse='KSPSAP'
        else:
            fc,ec='DET_FLUX','DET_FLUX_ERR'; provuse='DET'
        t=np.asarray(d['TIME'],float); f=np.asarray(d[fc],float)
        good=(q==0)&np.isfinite(t)&np.isfinite(f)&(f>0)
        t=t[good]; f=f[good]; y=f/np.median(f)-1
        return t,y,provuse

def design(t,PA,PB,KA,KB,deg=2,gap=0.3):
    x=(t-t.mean())/np.ptp(t)
    cuts=np.flatnonzero(np.diff(t)>gap)+1; bounds=np.r_[0,cuts,len(t)]
    cols=[]; groups=[]
    for a,b in zip(bounds[:-1],bounds[1:]):
        xs=(t[a:b]-t[a:b].mean())/max(np.ptp(t[a:b]),0.01)
        for k in range(deg+1): cols.append(np.pad(xs**k,(a,len(t)-b))); groups.append(('base',a,k))
    for P,K,name in [(PA,KA,'A'),(PB,KB,'B')]:
        for k in range(1,K+1):
            cols.append(np.cos(2*np.pi*k*t/P)); groups.append((name,k,'c'))
            cols.append(np.sin(2*np.pi*k*t/P)); groups.append((name,k,'s'))
    return np.column_stack(cols),groups

def waveform(coef,groups,t,PA,PB,KAs):
    # returns model contributions arrays evaluated on fine phase grid
    N=2000; out={}
    for name,P,K in [('A',PA,KAs[0]),('B',PB,KAs[1])]:
        arr=np.zeros(N); ph=np.arange(N)/N
        for k in range(1,K+1):
            ic=next(i for i,g in enumerate(groups) if g[0]==name and g[1]==k and g[2]=='c')
            is_=next(i for i,g in enumerate(groups) if g[0]==name and g[1]==k and g[2]=='s')
            arr += coef[ic]*np.cos(2*np.pi*k*ph)+coef[is_]*np.sin(2*np.pi*k*ph)
        out[name]=arr
    return out

def fit_one(t,y,PA,PB,KA,KB,deg=2):
    X,groups=design(t,PA,PB,KA,KB,deg)
    coef=np.linalg.lstsq(X,y,rcond=None)[0]
    res=y-X@coef
    waves=waveform(coef,groups,t,PA,PB,(KA,KB))
    return coef,groups,res,waves

if __name__=="__main__":
    m=pd.read_csv(CACHE/"chosen_files.csv")
    settings={
      (459959916,'SPOC',98):(40,60),
      (459959916,'TESS-SPOC',32):(30,50),
      (459959916,'QLP',5):(20,40),
      (95928255,'QLP',8):(20,30),
      (95928255,'QLP',35):(40,40),
      (95928255,'QLP',61):(80,60),
      (95928255,'QLP',88):(80,60),
    }
    for tic in [459959916,95928255]:
        for seq,(prov,pseq) in CHOOSE[tic].items():
            t,y,typ=load_choice(m,tic,prov,pseq)
            KA,KB=settings[(tic,prov,seq)]
            PA,PB=PERIODS[tic]
            coef,groups,res,waves=fit_one(t,y,PA,PB,KA,KB)
            print(f"\nTIC {tic} sec{seq} {prov} {typ} N={len(t)} KA={KA} KB={KB} rms_res={res.std():.4f} rms_y={y.std():.4f}")
            for name in ['A','B']:
                arr=waves[name]; N=len(arr)
                # minima below -0.003
                mins=[]
                for j in range(N):
                    if arr[j]<=arr[(j-1)%N] and arr[j]<arr[(j+1)%N] and arr[j]<-.003:
                        mins.append((j/N,arr[j]))
                print(' ',name,'minima',[(round(float(a),4),round(float(b),4)) for a,b in mins])
            # save fitted choices with params for later reuse
