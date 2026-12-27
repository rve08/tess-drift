from no_tap import *
import numpy as np,json
controls={'5404908173836312448':Path('../deepseek2/cache/darkdisc/epoch_full_135917659.csv'),'427087807010098048':Path('../deepseek3/cache/epoch/427087807010098048_EPOCH_PHOTOMETRY.csv')}
def phot(p):
    rows=list(csv.DictReader(open(p)))
    f=np.array([[float(r[j] or np.nan) for j in ('g_obs_time','g_flux','bp_flux','rp_flux')] for r in rows if int(r['g_n_obs'] or 0)>=5 and float(r['g_flux_over_error'] or 0)>20]).reshape(-1,4)
    f=f[np.isfinite(f[:,0]+f[:,1])&(f[:,1]>0)]
    f=f[np.argsort(f[:,0])]
    return f[:,0],f[:,1:]
def dips(f):
    y=1-f/np.nanmedian(f,axis=0)
    g,b,r=y.T
    mad=np.median(abs(g))
    low=(g>=max(.06,2.5*mad))&(b>=.4*g)&(r>=.4*g)&(abs(b-r)<=np.maximum(.06,.5*g))
    return g,mad,low
def runs(t,g,mad,low,allruns=False):
    k=np.flatnonzero(low)
    best=(0.,0,0.,0.,0.,0.);rr=[]
    if len(k)<2 or mad>.05:return (best,rr) if allruns else best[0]
    for i in np.flatnonzero(np.diff(k)==1):
        a=k[i]
        if i and k[i-1]+1==a and t[k[i+1]]-t[k[i-1]]<=60 and t[k[-1]]-t[k[i-1]]<=60:continue
        j=i+1
        while j+1<len(k) and k[j+1]==k[j]+1 and t[k[j+1]]-t[a]<=60:j+=1
        b=k[j];span=t[b]-t[a];dep=np.median(g[a:b+1]);n=b-a+1
        score=np.sqrt(n)*dep*(1+min(span,10)/5)/(.015+mad)*(1+int(span>=1))
        v=(float(score),int(n),float(span),float(dep),float(t[a]),float(t[b]))
        best=max(best,v)
        if allruns:rr.append(v)
    return (best,rr) if allruns else best[0]
def simulate(t,f,seed,N=500):
    rng=np.random.default_rng(seed)
    g,mad,low=dips(f)
    best,rr=runs(t,g,mad,low,True)
    # Group contiguous transits with gaps below half a day. Shuffle groups as units
    # within equal-size strata to preserve the cadence and grouping at each date.
    blocks=np.split(np.arange(len(t)),np.flatnonzero(np.diff(t)>.5)+1)
    groups=[np.array([a for a in blocks if len(a)==j]) for j in set(map(len,blocks))]
    seq=np.arange(len(t))
    sh=np.zeros((2,N),np.float32)
    if sum(low)>=2 and mad<=.05:
        for i in range(N):
            j=rng.permutation(len(t))
            sh[0,i]=runs(t,g[j],mad,low[j])
            for group in groups:
                if len(group)>1:seq[group]=rng.permutation(group)
            sh[1,i]=runs(t,g[seq],mad,low[seq])
    inj=[]
    for width in [3,7,14,30,60]:
        for start in rng.uniform(t[0],t[-1]-width,10):
            mask=(t>=start)&(t<start+width)
            if not mask.any():
                inj.append((width,0,0,0,0));continue
            u=f.copy();u[mask]*=.8
            ng,nm,nl=dips(u)
            bst,rs=runs(t,ng,nm,nl,True)
            hit=max((a[0] for a in rs if sum(mask&(t>=a[4])&(t<=a[5]))>=2 and np.any(mask&nl&~low&(t>=a[4])&(t<=a[5]))),default=0)
            inj.append((width,int(mask.sum()),int(np.ptp(t[mask])>=1),int(hit>0),hit))
    return [len(t),mad,int(low.sum()),float(max(g)),*best,*[(1+int(sum(u>=best[0])))/(N+1) for u in sh]],rr,sh,inj
def process(u,path):
    L=C/'tests';L.mkdir(exist_ok=True)
    file=L/(u+'.npz')
    if file.exists():return
    t,f=phot(path)
    if len(t)<25 or np.ptp(t)<61:
        with open('failed.csv','a',newline='') as h:csv.writer(h).writerow([u,'','','no orbit',f'only {len(t)} good G observations or short span'])
        np.savez(file,skip=True);return
    row,rr,sh,inj=simulate(t,f,int(u)+390)
    np.savez(file,row=row,rr=rr,sh=sh,inj=inj)
def summary():
    fields='source_id control n mad faint deepest score count span depth start end shuffle_p grouped_p'.split()
    out=[];runsall=[]
    for file in (C/'tests').glob('*.npz'):
        with np.load(file) as h:
            if 'skip' in h:continue
            out.append([file.stem,int(file.stem in controls),*h['row']])
            runsall.extend([[file.stem,*v] for v in h['rr']])
    out.sort(key=lambda r:(r[8]>=1,r[6]),reverse=True)
    with open('no_scores.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(fields);w.writerows(out)
    with open('no_runs.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('source_id score count span depth start end'.split());w.writerows(runsall)
    print('tested',len(out),'multi',sum(r[8]>=1 for r in out))
    for j,r in enumerate(out):
        if j<3 or r[1]:print(j+1,r[0],np.round(r[2:],4))
if __name__=='__main__':
    for u,f in controls.items():process(u,f)
    if 'controls' not in sys.argv:
        for i,f in enumerate((C/'epoch').glob('*.csv')):
            process(f.stem,f)
            if i%100==99:print(i+1,flush=True)
    summary()
