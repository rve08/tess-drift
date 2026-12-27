"""Stress tests for sector clocks, aliasing and eclipse-shape variability."""
from r2_common import *
from detect import detect
from itertools import combinations
def clock():
    bytarget=defaultdict(list)
    for suffix in ('','_extended'):
        exclude={r['tic'] for r in load('flags'+suffix+'.csv')}
        for r in load('times'+suffix+'.csv'):
            if r['type']=='p' and r['tic'] not in exclude and r['tic'] not in tics:
                bytarget[r['tic']].append(r)
    refs=defaultdict(list)
    for group in bytarget.values():
        if len(group)<7:continue
        x,y,e,j=np.array([[float(r[k]) for k in ('cycle','oc_seconds','err_seconds','sector')] for r in group]).T
        w=1/np.hypot(e,5)
        z=residual(x,y,w)
        q=np.linalg.qr(np.column_stack([w,w*x]))[0]
        leverage=(q*q).sum(axis=1)
        for jj,v,err,h in zip(j,z,e,leverage):
            if err<=60 and h<.8:refs[int(jj)].append(v/(1-h))
    clocks={}
    for j in sorted({j for tic in tics for j in obs[tic]}):
        a=np.array(refs[j])
        clocks[j]=dict(sector=j,n=len(a),offset=np.median(a) if len(a) else None,
                       sem=1.253*mad(a)/np.sqrt(len(a)) if len(a)>=3 else None)
    save('r2_clocks.csv',list(clocks.values()))
    return clocks

def series(a,keys,col='oc_seconds'):
    return np.array([a[j][col] for j in keys])
def summary():
    clocks=clock()
    alt=defaultdict(dict)
    for r in load('r2_refits.csv'):
        alt[r['tic'],r['type'],int(r['degree'])][int(r['sector'])]=numeric(r)
    contrast={(r['tic'],int(r['sector'])):float(r['quad_diff']) for r in load('r2_contrast.csv')}
    events=defaultdict(list)
    for r in load('r2_events.csv'):
        if r['degree']=='3':events[r['tic'],int(r['sector']),r['type']].append(numeric(r))
    results=[];pairwise=[];series_rows=[]
    for tic in tics:
        d=diag[tic]
        p=team['gpt'][tic,'p'];s=team['gpt'][tic,'s']
        result=dict(tic=tic,n_p=len(p),n_s=len(s))
        keys=sorted(p)
        x=series(p,keys,'cycle')
        y=residual(x,series(p,keys))
        result['p_detrended_range']=np.ptp(y)
        common=sorted(p.keys()&s.keys())
        if len(common)>=3:
            yp=residual(series(p,common,'cycle'),series(p,common))
            ys=residual(series(s,common,'cycle'),series(s,common))
            result.update(r_shared=d['r_ps'],r_curvature=corr(yp,ys),common_rms=rms((yp+ys)/2),diff_rms=rms((yp-ys)/2),
                          sec_err=np.median(series(s,common,'err_seconds')))
        # Conservative clock correction from other unflagged binaries only.
        adjusted=[]
        for j in keys:
            cl=clocks[j]
            if cl['n']<3:continue
            r=p[j]
            adjusted.append(dict(r,type='p',sector=j,oc_seconds=r['oc_seconds']-cl['offset'],
                          err_seconds=np.hypot(r['err_seconds'],cl['sem'])))
        test=detect(adjusted,d['period'])
        result.update(ctrl_min=min(clocks[j]['n'] for j in keys),clock_n=len(adjusted),
                      clock_range=np.ptp([clocks[r['sector']]['offset'] for r in adjusted]),
                      clock_pass=test['flag'],clock_bic=test.get('delta_bic'),clock_min=test.get('min_loo'))
        # Adjacent-cycle depth alternation, paired inside each sector.
        shifts=[];secdepth=[];primarydepth=[];widths=[];depths=[];slopes=[]
        for j in keys:
            a=events[tic,j,'p']
            dep={int(r['cycle']):r['depth'] for r in a}
            for c,v in dep.items():
                if c%2==0 and c+1 in dep:shifts.append(2*(v-dep[c+1])/(v+dep[c+1]))
            primarydepth.extend(dep.values())
            secdepth.extend(r['depth'] for r in events[tic,j,'s'])
            for col,arr in [('depth',depths),('hwhm_d',widths),('slope',slopes)]:
                arr.append(np.median([r[col] for r in a]) if a else np.nan)
        result.update(odd_pairs=len(shifts),odd_frac=np.median(shifts) if shifts else None,
                      odd_se=1.253*mad(shifts)/np.sqrt(len(shifts)) if len(shifts)>1 else None,
                      primary_depth=np.median(primarydepth),secondary_depth=np.median(secdepth) if secdepth else None,
                      halfphase=((d['s']-d['p'])/d['period'])%1 if d['s'] else None)
        delta=np.array([contrast[tic,j] for j in keys])
        for name,val in [('contrast',delta),('width',widths),('depth',depths),('slope',slopes)]:
            use=np.isfinite(val)
            result['r_'+name]=corr(residual(x[use],y[use]),residual(x[use],np.array(val)[use]))
        result['contrast_ppm']=1e6*mad(delta[np.isfinite(delta)])
        for degree in [1,3]:
            a=alt[tic,'p',degree]
            kk=sorted(a.keys()&p.keys());xx=series(p,kk,'cycle')
            y1=residual(xx,series(p,kk));y2=residual(xx,series(a,kk))
            result[f'r_{degree}']=corr(y1,y2)
            result[f'rms_{degree}']=rms(y1-y2)
            result[f'amp_{degree}']=np.ptp(y2)
            result[f'n_{degree}']=len(kk)
        for j in keys:
            series_rows.append(dict(tic=tic,sector=j,primary=p[j]['oc_seconds'],secondary=s.get(j,{}).get('oc_seconds'),
                          linear=alt[tic,'p',1].get(j,{}).get('oc_seconds'),cubic=alt[tic,'p',3].get(j,{}).get('oc_seconds'),
                          clock=clocks[j]['offset'],quad_diff=contrast[tic,j]))
        # Compare on common sectors using the project's exact line-removal convention.
        groups={q:team[q][tic,'p'] for q in team}
        groups.update(linear=alt[tic,'p',1],cubic=alt[tic,'p',3])
        for i,k in combinations(groups,2):
            a=groups[i];b=groups[k];js=sorted(a.keys()&b.keys())
            if len(js)<5:continue
            xx=series(a,js,'time_btjd')
            dz=series(a,js)-series(b,js)
            err=np.sqrt(series(a,js,'err_seconds')**2+series(b,js,'err_seconds')**2+25)
            for drop in [None]+js:
                use=np.array([j!=drop for j in js])
                res=residual(xx[use],dz[use])
                pairwise.append(dict(tic=tic,a=i,b=k,n=use.sum(),drop=drop,rms_s=rms(res),
                    score=np.linalg.norm(res/err[use])/np.sqrt(use.sum()-2),
                    worst=np.array(js)[use][np.argmax(abs(res))],peak=max(abs(res))))
        results.append(result)
    save('r2_checks.csv',results);save('r2_pairs.csv',pairwise);save('r2_series.csv',series_rows)
if __name__=='__main__':summary()
