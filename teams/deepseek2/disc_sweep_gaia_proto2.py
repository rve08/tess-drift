import pandas as pd, numpy as np
exec(open('disc_sweep_gaia_proto.py').read().split("ctrl={")[0])

def analyze(file,row,label,sdef='halfmad'):
    d=pd.read_csv(file)
    t=d['g_obs_time'].values-1802.5
    f=d['g_flux'].values/np.median(d['g_flux'].values); err=d['g_flux_error'].values/np.median(d['g_flux'].values)
    k=np.isfinite(t)&np.isfinite(f)&np.isfinite(err)&(f>0.02)&(err>0)
    t,f,err=t[k],f[k],err[k]
    mad=1.4826*np.median(abs(f-np.median(f)))
    if sdef=='formal': s=np.maximum(err,0.002)
    elif sdef=='halfmad': s=np.maximum(err,max(0.5*mad,0.002))
    elif sdef=='mad': s=np.full(len(f),max(mad,0.002))
    b=box(t,f,s,row['period'],min(4*row['period_error'],.02*row['period']))
    sn,P,T,L,D=b
    if sn<=0: return None
    T=T+np.round((np.median(t)-T)/P)*P
    # self conjunctions and miss
    cj=[]
    for nu in (90,270):
        cc=nu_t(row,np.radians(nu-row['arg_periastron'])); c0=T+np.round((cc-T)/P)*P; cj.append((c0-cc)/row['period'])
    j=int(np.argmin(np.abs(cj))); R,lim=limit(row,j)
    # coverage in window half-width max(0.5L,0.8)
    hw=max(0.5*L,0.8)
    E=np.round((t-T)/P); x=t-T-E*P; inw=abs(x)<hw
    cov=0;hit=0
    for e in np.unique(E[inw]):
        i=inw&(E==e)
        if i.sum()>=1:
            cov+=1
            hit += (np.median(f[i]) < 1-0.4*D)
    # color
    bpr=d['bp_flux'].values/np.nanmedian(d['bp_flux'].values) if 'bp_flux' in d else np.full(len(t),np.nan)
    rpr=d['rp_flux'].values/np.nanmedian(d['rp_flux'].values) if 'rp_flux' in d else np.full(len(t),np.nan)
    # Need map original k mask to arrays; easier recompute from original arrays
    bpr0=d['bp_flux'].values/np.nanmedian(d['bp_flux'].values) if 'bp_flux' in d else np.full(len(t),np.nan)
    rpr0=d['rp_flux'].values/np.nanmedian(d['rp_flux'].values) if 'rp_flux' in d else np.full(len(t),np.nan)
    # original full arrays need same k mask; recompute k from original d
    # (do directly using d lengths)
    t0=d['g_obs_time'].values-1802.5; f0=d['g_flux'].values/np.median(d['g_flux'].values); e0=d['g_flux_error'].values/np.median(d['g_flux'].values)
    k0=np.isfinite(t0)&np.isfinite(f0)&np.isfinite(e0)&(f0>0.02)&(e0>0)
    bp=bpr0[k0]; rp=rpr0[k0]
    inb=inw
    okbp=np.isfinite(bp[inb])&(bp[inb]>0); okrp=np.isfinite(rp[inb])&(rp[inb]>0)
    bpd = np.median(bp[inb][okbp]) if okbp.sum() else np.nan
    rpd = np.median(rp[inb][okrp]) if okrp.sum() else np.nan
    color_ok = (okbp.sum()>=1 and okrp.sum()>=1 and bpd < 1-0.4*D and rpd < 1-0.4*D)
    return dict(label=label,sdef=sdef,n=len(t),mad=mad,sn=round(float(sn),1),P=round(P,2),T=round(float(T),1),L=round(float(L),1),
                frac=round(L/P,3),D=round(float(D),3),cov=cov,hit=hit,miss=round(float(cj[j]),3),R=round(float(R),2),lim=round(float(lim),2),
                ratio=round(float(L/lim),1),bp_med=round(float(bpd),3),rp_med=round(float(rpd),3),nb=int(okbp.sum()),nr=int(okrp.sum()),color_ok=bool(color_ok))

ctrl={'A':dict(file='cache/darkdisc/epoch_full_135917659.csv', row=dict(teff=7612.8,phot_g_mean_mag=13.3662,parallax=0.48379,bp_rp=1.0446,period=581.514,period_error=2.8036,eccentricity=0.33144,t_periastron=-2.4370,arg_periastron=130.3556)),
      'B':dict(file='cache/disc_spectra/gaia/427087807010098048_EPOCH_PHOTOMETRY.csv', row=dict(teff=8302.2,phot_g_mean_mag=13.6267,parallax=0.47701,bp_rp=1.0403,period=241.20175,period_error=1.17058,eccentricity=0.45675,t_periastron=-75.3771,arg_periastron=108.696))}
for sd in ['formal','halfmad','mad']:
    for name,c in ctrl.items():
        print(analyze(c['file'],c['row'],name,sd))
# top20 negative controls
S=pd.read_csv('../claude/code/dark_disc_sweep/sample.csv').set_index('source_id')
import glob,os
for f in glob.glob('cache/darkdisc/epoch2/*.csv'):
    sid=int(os.path.basename(f)[:-4])
    if sid not in S.index:
        print('skip not in sample',sid); continue
    row=S.loc[sid].to_dict()
    for sd in ['halfmad']:
        try: print(analyze(f,row,str(sid),sd))
        except Exception as e: print('ERR',sid,repr(e)[:100])
