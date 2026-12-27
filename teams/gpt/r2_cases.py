"""Audit disputed timings, using raw windows and a second clock convention."""
from r2_common import *
from r2_time import fit
from r2_spots import analyze
from detect import detect
from astropy.io import fits

def rawchecks():
    checks=[]
    for tic in tics[-3:]:
        d=diag[tic];p=d['period'];origin=d['p']
        for j,(t,y,e) in data(tic).items():
            for n in range(round((t[0]-origin)/p),round((t[-1]-origin)/p)+1):
                mid=origin+p*n
                # Allow time for the known rapidly moving system.
                width=.08 if tic=='167692429' else p*d['p_hwhm']
                shift=team['gpt'][tic,'p'][j]['oc_seconds'] if tic=='167692429' else 0
                dt=(t-mid)*DAY
                center=shift
                use=abs(dt-center)<width*DAY*2
                if not use.any():continue
                h=np.where(use)[0]
                rec=dict(tic=tic,sector=j,cycle=n,predicted=mid,ndat=len(h),
                         peak_depth=1-y[h].min(),max_gap=np.diff(dt[h]).max() if len(h)>1 else None)
                for m,tc,err in ev[tic,j,'p']:
                    if m==n:rec.update(gpt_s=(tc-mid)*DAY,gpt_err=err)
                if tic=='364186197':
                    a=team['grok'][tic,'p'][j]
                    tm=a['time_btjd']+p*round((mid-a['time_btjd'])/p)
                    rec['grok_offset_s']=(tm-mid)*DAY
                    for label,offset in [('center',0),('grok',rec['grok_offset_s'])]:
                        inside=abs(dt-offset)<.4*width*DAY
                        if inside.any():rec[label+'_deficit']=1-np.median(y[inside])
                checks.append(rec)
    save('r2_windows.csv',checks)

def s82():
    tic='256368884'
    d=diag[tic];p=d['period'];width=p*d['p_hwhm']
    with fits.open(out/(obs[tic][82]['obs_id']+'_tp.fits')) as f:
        x=f[1].data
        good=x['QUALITY']==0
        t=x['TIME'][good];im=x['FLUX'][good]
        mask=(f[2].data&2)>0
        print('S82 median by column',np.round(np.nanmedian(im,axis=(0,1)),2))
        print('mask pixels lost',mask[:,6:8].sum(),mask.sum())
        mask[:,6:8]=False
        y=np.sum(im[:,mask],axis=1);y/=np.nanmedian(y)
        keep=np.isfinite(t+y)
        t,y=t[keep],y[keep]
        noise=mad(np.diff(y))/np.sqrt(2)
        for n in range(441,447):
            mid=d['p']+n*p
            u=(t-mid)/width
            z=abs(u)<3.1
            if min(np.sum(abs(u-i)<.4) for i in [-1,1])<.38*720*width:continue
            val=fit(u[z],y[z],np.full(z.sum(),noise),d['p_exponent'],d['p_depth'],3)
            if val:print('usable column fit',n,np.round([val[0]*width*DAY,val[1]*width*DAY,val[2]],3))
    for group in team:
        rows=[dict(v,type='p',sector=j) for j,v in team[group][tic,'p'].items() if j!=82]
        test=detect(rows,p)
        print(group,'without 82',test['flag'],test['delta_bic'],test['min_loo'],test['peak_to_peak_s'],test['median_err_s'])
    for j in [81,82,83]:
        with fits.open(filename(obs[tic][j])) as f:
            a=f[1].data
            ok=(a['QUALITY']==0)&np.isfinite(a['SAP_FLUX']+a['SAP_BKG'])
            print(j,np.median(a['SAP_FLUX'][ok]),corr(a['SAP_FLUX'][ok],a['SAP_BKG'][ok]))

def activity():
    controls=[]
    for tic in tics:
        d=diag[tic];p=team['gpt'][tic,'p']
        js=sorted(p)
        arr=np.array([[p[j][k] for j in js] for k in ('cycle','oc_seconds','err_seconds','time_btjd')])
        x,y,e,t=arr
        X=np.array([r['quad_diff'] for r in load('r2_contrast.csv') if r['tic']==tic and int(r['sector']) in js],float)
        assert np.isfinite(X).all()
        w=1/np.hypot(5,e)
        A=np.column_stack([np.ones(len(t)),(t-t.mean())/np.ptp(t),X/np.std(X)])
        group=np.cumsum(np.r_[0,np.diff(t)>100])
        base=analyze(tic,[dict(cycle=a,shift=b,err=c,contrast=v) for a,b,c,v in zip(x,y,e,X)])
        loo=[];dur=[];plain=[]
        for g in np.unique(group):
            use=group!=g
            if use.sum()<3:continue
            for order,bag in [(2,plain),(3,loo)]:
                design=A[:,:order]
                coef=np.linalg.lstsq(design[use]*w[use,None],y[use]*w[use],rcond=None)[0]
                bag.extend(y[~use]-design[~use]@coef)
            if use.sum()>=7:
                others=[dict(p[j],sector=j,type='p') for i,j in enumerate(js) if use[i]]
                dur.append(detect(others,d['period'])['flag'])
        controls.append(dict(tic=tic,n_groups=group.max()+1,plain_holdout=rms(plain) if plain else None,
                            activity_holdout=rms(loo) if loo else None,survive=sum(dur),tested=len(dur),
                            **{k:base[k] for k in ['r_quad','chi2_red','loo_rms_s','cond_q','cond_h','passes']}))
    save('r2_seasons.csv',controls)
if __name__=='__main__':
    rawchecks();s82();activity()
