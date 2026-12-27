"""Cross-event shape test using disjoint eclipses for drift and distortion."""
from r2_common import *
from scipy.ndimage import gaussian_filter1d
from scipy.stats import binned_statistic
from astropy.io import fits

def get_levels(tic,j,t,y):
    d=diag[tic]
    width=d['p_hwhm']*d['period'] if tic!='167692429' else .08
    rows=[]
    for n,tc,_ in ev[tic,j,'p']:
        x=(t-tc)/width
        use=abs(x)<3.15
        f=y[use];x=x[use]
        good=abs(x)>2.05
        if not (x.min()<-2.25 and x.max()>2.25) or good.sum()<10:continue
        if np.max(np.diff(x))>.23:continue
        for _ in range(3):
            bg=np.polyfit(x[good],f[good],2)
            v=np.polyval(bg,x)-f
            good=(abs(x)>2.05)&(abs(v)<5*max(mad(v[good]),1e-6))
        profile=gaussian_filter1d(v,max(.75,.05*width*720))
        depth=np.median(profile[abs(x)<.16])
        midpoints=[]
        for lev in (.25,.75):
            ix=np.where((profile[:-1]-depth*lev)*(profile[1:]-depth*lev)<=0)[0]
            mid=[]
            for sign in [-1,1]:
                if not len(ix):break
                g=ix[np.argmin(abs(x[ix]-sign))]
                if abs(x[g]-sign)>.84:break
                mid.append(x[g]+(x[g+1]-x[g])*(depth*lev-profile[g])/(profile[g+1]-profile[g]))
            if len(mid)==2:midpoints.append(np.mean(mid)*width*DAY)
        if len(midpoints)!=2:continue
        oc=(tc-d['p']-n*d['period'])*DAY
        rows.append(dict(tic=tic,sector=j,cycle=n,oc=oc,outer=midpoints[0]+oc,inner=midpoints[1]+oc,
                         asym=midpoints[1]-midpoints[0]))
    return rows

def split(tic):
    events=[];details=[];diff=[]
    d=diag[tic]
    for j,(t,y,_) in data(tic).items():
        rows=get_levels(tic,j,t,y)
        events.extend(rows)
        if len(rows)>=4:
            rec=dict(tic=tic,sector=j,n=len(rows))
            for i in [0,1]:
                for k in ('oc','outer','inner','asym'):
                    rec[k+str(i)]=np.median([r[k] for r in rows[i::2]])
            details.append(rec)
        # Compare actual fractional flux lost in SAP with total catalogued contamination.
        with fits.open(filename(obs[tic][j])) as h:
            z=h[1].data
            good=(z['QUALITY']==0)&np.isfinite(z['SAP_FLUX']+z['TIME'])
            tt=z['TIME'][good];yy=z['SAP_FLUX'][good]
            w=d['period']*d['p_hwhm'] if tic!='167692429' else .08
            losses=[]
            for n,mid,_ in ev[tic,j,'p']:
                x=(tt-mid)/w
                masks=[abs(x)<.5,(x>1.9)&(x<2.8),(x< -1.9)&(x> -2.8)]
                if min(a.sum() for a in masks)<4:continue
                center,right,left=[np.median(yy[m]) for m in masks]
                losses.append(1-center*2/(right+left))
            if losses:
                diff.append(dict(tic=tic,sector=j,loss=np.median(losses),contam=1-h[1].header['CROWDSAP']))
    return events,details,diff
if __name__=='__main__':
    allrows=[];allchanges=[];light=[]
    with ProcessPoolExecutor(4) as pool:
        for tic,(evs,series,losses) in zip(tics,pool.map(split,tics)):
            allrows.extend(evs);allchanges.extend(series);light.extend(losses)
            res=[]
            if len(series)>=5:
                x=np.array([team['gpt'][tic,'p'][r['sector']]['time_btjd'] for r in series])
                for i in [0,1]:
                    y=residual(x,[r['oc'+str(i)] for r in series])
                    for k in ['oc','outer','inner','asym']:
                        z=residual(x,[r[k+str(1-i)] for r in series])
                        res.extend([corr(y,z),y@z/(y@y)])
            print(tic,len(series),np.round(res,2),round(np.median([r['loss'] for r in losses]),4),
                  sum(r['loss']>r['contam'] for r in losses),len(losses),flush=True)
    save('r2_split_events.csv',allrows);save('r2_split.csv',allchanges);save('r2_budget.csv',light)
