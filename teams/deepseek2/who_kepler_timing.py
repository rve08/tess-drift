import numpy as np, pandas as pd, glob, time, sys, os
from astropy.io import fits
from scipy.optimize import minimize_scalar
from pathlib import Path
BASE=Path('teams/deepseek2')
CACHE=BASE/'cache/who_is_right'
NG=2000

def load_kepler(k):
    # group all files (long and short cadence) by FITS QUARTER; one time per quarter
    groups={}
    for fn in sorted(glob.glob(str(CACHE/f'kepler/kic_{k}/*.fits'))):
        hdu=fits.open(fn); qn=hdu[0].header.get('QUARTER'); d=hdu[1].data
        m=(d['SAP_QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])&np.isfinite(d['TIME'])
        tt=np.array(d['TIME'][m],float); ff=np.array(d['PDCSAP_FLUX'][m],float)
        med=np.median(ff)
        good=(ff>0.2*med)&(ff<5*med)
        groups.setdefault(int(qn),[]).append((tt[good],ff[good]/med,os.path.basename(fn)))
    t=[];f=[];q=[];names=[]
    for qi,qn in enumerate(sorted(groups)):
        tt=np.concatenate([x[0] for x in groups[qn]])
        ff=np.concatenate([x[1] for x in groups[qn]])
        # sort by time; if both cadences overlap, keep all (one quarter, extra weight in the short-cadence part only)
        order=np.argsort(tt)
        t.append(tt[order]); f.append(ff[order]); q.append(np.full(len(tt),qi))
        names.append('Q%d'%qn)
    return np.concatenate(t),np.concatenate(f),np.concatenate(q),names

def interp_template(template,phase):
    x=(phase%1.0)*NG
    i=np.floor(x).astype(int)%NG; fr=x-np.floor(x)
    return template[i]*(1-fr)+template[(i+1)%NG]*fr

def build_template(t,f,q,shifts,ng=NG):
    ph=(t/shifts['P']-shifts['s'][q])%1.0
    idx=np.minimum((ph*ng).astype(int),ng-1)
    med=np.full(ng,np.nan); cnt=np.zeros(ng,int)
    for i in range(ng):
        m=idx==i
        if m.any(): med[i]=np.median(f[m]); cnt[i]=m.sum()
    good=np.isfinite(med); xx=np.arange(ng)
    return np.interp(xx,xx[good],med[good],period=ng), cnt

def measure_quarter(tq,fq,P,template,span,center=0.0,ng=NG):
    ph=tq/P
    def chi2(s):
        mod=interp_template(template,ph-s)
        r=fq-mod
        return float(np.dot(r,r))
    ss=np.linspace(center-span,center+span,241)
    cs=np.array([chi2(s) for s in ss])
    j=int(cs.argmin())
    lo=ss[max(0,j-2)]; hi=ss[min(len(ss)-1,j+2)]
    res=minimize_scalar(chi2,bounds=(lo,hi),method='bounded',options={'xatol':1e-8})
    s=res.x
    mod=interp_template(template,ph-s)
    r=fq-mod
    # derivative
    eps=1e-4
    dm=(interp_template(template,ph-s+eps)-interp_template(template,ph-s-eps))/(2*eps)
    J=-dm   # d model / d s  (model = T(ph-s)) => -T'
    sigf=np.sqrt(np.mean(r*r))
    den=np.sum(J*J)
    sigs=sigf/np.sqrt(den) if den>0 else np.nan
    return s, sigs, len(tq), float(cs[j])

def measure_star(k,P):
    t,f,q,names=load_kepler(k)
    nq=len(names)
    tm=np.array([t[q==i].mean() for i in range(nq)])
    counts=np.array([int((q==i).sum()) for i in range(nq)])
    ref=int(counts.argmax())
    # initial template from reference quarter
    ph=(t[q==ref]/P)%1.0
    idx=np.minimum((ph*NG).astype(int),NG-1)
    med=np.full(NG,np.nan)
    for i in range(NG):
        m=idx==i
        if m.any(): med[i]=np.median(f[q==ref][m])
    good=np.isfinite(med); xx=np.arange(NG)
    template=np.interp(xx,xx[good],med[good],period=NG)
    span=min(0.24,max(0.06,0.08/P))
    total=np.zeros(nq)
    for qq in range(nq):
        m=q==qq
        s,sig,n,unused=measure_quarter(t[m],f[m],P,template,span)
        total[qq]=s
    diag=[('ref',total.std())]
    # iterate: build a global template in the current shift frame, then re-measure absolute shifts in that frame
    for it in range(4):
        template,cnt=build_template(t,f,q,{'P':P,'s':total})
        new=np.zeros(nq)
        for qq in range(nq):
            m=q==qq
            s,sig,n,unused=measure_quarter(t[m],f[m],P,template,0.015,center=total[qq])
            new[qq]=s
        delta=float(np.std(new-total))
        total=new
        diag.append(('iter%d'%it,delta))
        if delta*P*86400<0.5: break
    # final template and measure again for errors
    template,cnt=build_template(t,f,q,{'P':P,'s':total})
    errs=np.zeros(nq)
    for qq in range(nq):
        m=q==qq
        s,sig,n,unused=measure_quarter(t[m],f[m],P,template,0.01,center=total[qq])
        total[qq]=s; errs[qq]=sig*P*86400
    # Find primary phase from global template (deepest bin); bin full curve
    # template is median binned, find min bin; use parabolic around it for sub-bin
    imin=int(np.argmin(template)); 
    y0,y1,y2=template[(imin-1)%NG],template[imin],template[(imin+1)%NG]
    denom=(y0-2*y1+y2)
    off=0.5*(y0-y2)/denom if denom!=0 else 0.0
    phi_pri=((imin+0.5+off)/NG)%1.0
    # per-quarter marker time: primary time nearest quarter mean
    tq=np.zeros(nq); tmid=np.zeros(nq)
    for qq in range(nq):
        m=q==qq
        tmid[qq]=t[m].mean()
        phmid=(tmid[qq]/P)%1.0
        dphi=((phi_pri + total[qq] - phmid + 0.5)%1.0)-0.5
        tq[qq]=tmid[qq]+dphi*P
        # number of primary eclipses in quarter
    # cycle numbers relative to first
    E=np.round((tq-tq[0])/P).astype(int)
    # n eclipses folded in quarter (approx quarter length from data)
    rows=[]
    for qq in range(nq):
        m=q==qq
        dur=t[m].max()-t[m].min()
        ne=max(1,int(round(dur/P)))
        rows.append(dict(kic=k,star=f'KIC {k}',instrument='Kepler',quarter=names[qq],
                         t_bkjd=tq[qq],t_btjd=tq[qq]+2454833-2457000,err_s=errs[qq],
                         cycle=int(E[qq]),n_eclipses=ne,n_points=counts[qq],
                         phase_shift=total[qq],span=span,phase_pri=phi_pri))
    df=pd.DataFrame(rows)
    return df,diag,total,errs

if __name__=='__main__':
    per=pd.read_csv(CACHE/'kepler_periods.csv')
    master=[]
    for _,row in per.iterrows():
        k=int(row.kic); P=float(row.P_refined)
        st=time.time()
        df,diag,total,errs=measure_star(k,P)
        fn=BASE/f'who_times_kepler_{k}.csv'; df.to_csv(fn,index=False)
        # master per star
        df.to_csv(BASE/f'who_times_kepler_{k}.csv',index=False)
        print(k,'P',P,'diag',diag,'err med',np.median(errs),'range',errs.min(),errs.max(),'time',round(time.time()-st,1),flush=True)
        print(df[['quarter','t_bkjd','err_s','cycle','n_eclipses']].to_string(index=False),flush=True)
        master.append(df)
    pd.concat(master).to_csv(BASE/'who_times_kepler.csv',index=False)
    print('saved',flush=True)
