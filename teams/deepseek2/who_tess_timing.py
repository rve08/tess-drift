import numpy as np, pandas as pd, glob, os, re, sys, time
from astropy.io import fits
from scipy.optimize import minimize_scalar
from pathlib import Path
BASE=Path('teams/deepseek2'); CACHE=BASE/'cache/who_is_right'
sys.path.insert(0,str(BASE.parent/'claude/chat4/qlp_clock'))
from qlp_time import true_time
NG=1200

# TIC metadata (RA, Dec) from MAST query (TESS observations)
RA={'229910746':287.3495,'243337122':290.0098,'356014478':254.3070,'230012179':291.0914,'259168350':291.9726}
DEC={'229910746':61.8378,'243337122':58.2742,'356014478':66.9555,'230012179':62.8509,'259168350':66.1517}
P0s={'229910746':2.506324,'243337122':10.937295,'356014478':9.531384,'230012179':8.9234907,'259168350':1.477009}
SRC={'229910746':'SPOC','243337122':'QLP','356014478':'QLP','230012179':'SPOC','259168350':'SPOC'}

def load_tess(tic):
    prov=SRC[tic]; out=[]
    if prov=='SPOC':
        files=sorted(glob.glob(str(CACHE/f'tess/tic_{tic}/*.fits')))
        for fn in files:
            h=fits.open(fn); d=h[1].data
            t=np.asarray(d['TIME'],float); q=np.asarray(d['QUALITY'],int); y=np.asarray(d['PDCSAP_FLUX'],float)
            m=np.isfinite(t)&np.isfinite(y)&(q==0)
            if m.sum()<100: continue
            sec=int(re.search(r'-s(\d{4})-',os.path.basename(fn)).group(1))
            out.append(dict(sector=sec,t=t[m],y=y[m]/np.median(y[m]),file=os.path.basename(fn),prov=prov))
    else:
        files=sorted(glob.glob(str(CACHE/f'qlp/tic_{tic}/*.fits')))
        by={}
        for fn in files:
            m0=re.search(r'_s(\d{4})-',os.path.basename(fn)); sec=int(m0.group(1))
            # prefer v02 or larger file
            if sec not in by or os.path.getsize(fn)>os.path.getsize(by[sec]): by[sec]=fn
        for sec,fn in sorted(by.items()):
            h=fits.open(fn); d=h[1].data
            t=np.asarray(d['TIME'],float); cad=np.asarray(d['CADENCENO'],float); q=np.asarray(d['QUALITY'],int)
            y=np.asarray(d['SAP_FLUX'],float)
            m=np.isfinite(t)&np.isfinite(y)&(q==0)&(y>0)
            if m.sum()<100: continue
            tt=true_time(sec,cad[m],RA[tic],DEC[tic])
            out.append(dict(sector=sec,t=np.asarray(tt,float),y=y[m]/np.median(y[m]),file=os.path.basename(fn),prov=prov))
    out.sort(key=lambda z:z['sector'])
    return out

def interp_template(template,phase):
    x=(phase%1.0)*NG; i=np.floor(x).astype(int)%NG; fr=x-np.floor(x)
    return template[i]*(1-fr)+template[(i+1)%NG]*fr

def build_template(t,f,q,ng=NG):
    ph=(t/q['P'])%1.0
    idx=np.minimum((ph*ng).astype(int),ng-1)
    med=np.full(ng,np.nan)
    for i in range(ng):
        m=idx==i
        if m.any(): med[i]=np.median(f[m])
    good=np.isfinite(med); xx=np.arange(ng)
    return np.interp(xx,xx[good],med[good],period=ng)

def measure(tq,fq,P,template,span=0.05,center=0.0):
    ph=tq/P
    def chi2(s):
        r=fq-interp_template(template,ph-s); return float(np.dot(r,r))
    ss=np.linspace(center-span,center+span,241); cs=np.array([chi2(s) for s in ss]); j=int(cs.argmin())
    res=minimize_scalar(chi2,bounds=(ss[max(0,j-2)],ss[min(len(ss)-1,j+2)]),method='bounded',options={'xatol':1e-8})
    s=res.x; r=fq-interp_template(template,ph-s)
    eps=1e-4
    J=-(interp_template(template,ph-s+eps)-interp_template(template,ph-s-eps))/(2*eps)
    sigf=np.sqrt(np.mean(r*r)); den=np.sum(J*J)
    sigs=sigf/np.sqrt(den) if den>0 else np.nan
    return s,sigs,len(tq),float(cs[j])

def measure_tic(tic):
    sectors=load_tess(tic)
    P=P0s[tic]
    t=np.concatenate([x['t'] for x in sectors]); f=np.concatenate([x['y'] for x in sectors])
    q=np.concatenate([np.full(len(x['t']),i) for i,x in enumerate(sectors)])
    # clip extreme outliers in flux only
    good=(f>0.5)&(f<1.5); t=t[good]; f=f[good]; q=q[good]
    template=build_template(t,f,{'P':P})
    # find deepest phase
    imin=int(np.argmin(template)); y0,y1,y2=template[(imin-1)%NG],template[imin],template[(imin+1)%NG]
    den=y0-2*y1+y2; off=0.5*(y0-y2)/den if den else 0
    phi_pri=((imin+0.5+off)/NG)%1.0
    depth=1-y1
    span=min(0.24,max(0.06,0.08/P))
    s=np.zeros(len(sectors)); errs=np.zeros(len(sectors)); 
    for i,x in enumerate(sectors):
        m=q==i
        si,ei,n,unused=measure(t[m],f[m],P,template,span=span)
        s[i]=si; errs[i]=ei*P*86400
    # linear trend check / period refinement: if shift slope large, update P and redo once
    tm=np.array([x['t'].mean() for x in sectors])
    A=np.vstack([np.ones_like(tm),tm-tm.mean()]).T
    co=np.linalg.lstsq(A,s,rcond=None)[0]
    print(tic,'nsec',len(sectors),'depth',round(depth,4),'phi',round(phi_pri,3),'span',round(span,3),
          'raw shift range',round(s.min(),4),round(s.max(),4),'slope',co[1],'dPfrac',co[1]*P,flush=True)
    # if linear drift > 0.02 phase over baseline, refine period and reddo
    drift=abs(co[1])*(tm.max()-tm.min())
    if drift>0.015:
        P2=P*(1+co[1]*P)
        print('  refine P',P,'->',P2,'drift',drift,flush=True)
        # rebuild template at P2 on linearly detrended phases? simply refold all and remeasure
        template=build_template(t,f,{'P':P2}); imin=int(np.argmin(template)); y0,y1,y2=template[(imin-1)%NG],template[imin],template[(imin+1)%NG]
        den=y0-2*y1+y2; off=0.5*(y0-y2)/den if den else 0; phi_pri=((imin+0.5+off)/NG)%1.0
        P=P2
        for i,x in enumerate(sectors):
            m=q==i
            si,ei,n,unused=measure(t[m],f[m],P,template,span=span)
            s[i]=si; errs[i]=ei*P*86400
        tm=np.array([x['t'].mean() for x in sectors]); A=np.vstack([np.ones_like(tm),tm-tm.mean()]).T
        co=np.linalg.lstsq(A,s,rcond=None)[0]
        print('  after refine slope',co[1],'range',round(s.min(),4),round(s.max(),4),flush=True)
    # marker times
    rows=[]
    t0=None
    for i,x in enumerate(sectors):
        tt=x['t']; tm0=tt.mean(); phmid=(tm0/P)%1.0
        dphi=((phi_pri + s[i] - phmid +0.5)%1.0)-0.5
        ti=tm0+dphi*P
        if t0 is None: t0=ti
        dur=tt.max()-tt.min(); ne=max(1,int(round(dur/P)))
        rows.append(dict(tic=int(tic),star=f'TIC {tic}',instrument=x['prov'],sector=x['sector'],
                         t_btjd=ti,t_bkjd=ti+2457000-2454833,err_s=errs[i],
                         n_eclipses=ne,n_points=int((q==i).sum()),phase_shift=s[i],
                         depth=depth,file=x['file'],span=span,P_inner=P))
    df=pd.DataFrame(rows)
    df['cycle']=np.round((df.t_btjd-t0)/P).astype(int)
    return df

if __name__=='__main__':
    allr=[]
    for tic in ['229910746','243337122','356014478','230012179','259168350']:
        st=time.time(); df=measure_tic(tic)
        df.to_csv(BASE/f'who_times_tess_{tic}.csv',index=False)
        allr.append(df)
        print(df[['sector','t_btjd','err_s','cycle','n_eclipses']].to_string(index=False),flush=True)
        print('time',round(time.time()-st,1),flush=True)
    pd.concat(allr).to_csv(BASE/'who_times_tess.csv',index=False)
    print('saved',flush=True)
