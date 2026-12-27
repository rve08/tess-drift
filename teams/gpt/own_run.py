"""Alternating orbital signatures in the 100-star SPOC pilot. Run from teams/gpt."""
from pathlib import Path
import numpy as np, csv, hashlib
H=np.arange(1.5,13,1)
amps=[200,1000,3000]
trials=[(j,a) for j in (0,5) for a in amps]
def table(file):
    with open(file,newline='') as f:return {r['tic']:r for r in csv.DictReader(f)}
def save(file,header,rows):
    with open(file,'w',newline='') as f:
        w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
pilot=table('../../data/pilot.csv')
diag=table('diagnostics.csv')
def params(tic):
    r=diag[tic]; a=pilot[tic]
    P=float(r['period'] or a['period_d']); t0=float(r['p'] or a['t0_btjd'])
    sec=((float(r['s'])-t0)/P)%1 if r['s'] else .5
    w=float(r['p_hwhm'] or 0)
    return t0,P,sec,w,float(r['s_hwhm'] or w)
def measure(tic,arr,phases=None,mask=1,grid=128,ret=False):
    t0,P,sec,w1,w2=params(tic)
    t,y,_=arr
    assert np.all(np.diff(t)>0)
    a=np.arange(np.floor((t[0]-t0)/P),np.floor((t[-1]-t0)/P)+1,dtype=int)
    g=(np.arange(grid)+.5)/grid
    g=g[(np.minimum(g,1-g)>mask*max(.055,3*w1))&(abs((g-sec+.5)%1-.5)>mask*max(.055,3*w2))]
    q=t0+(a[:,None]+g)*P
    b=np.searchsorted(t,q).clip(1,len(t)-1)
    ok=(q>=t[0])&(q<=t[-1])&(t[b]-t[b-1]<=.003)
    ix,j=np.where(ok[:-2]&ok[1:-1]&ok[2:])
    if len(j)<180 or len(set(ix))<3:return None
    n=a[ix+1]; u=g[j]
    c=2*np.pi*H[:,None]*u
    X=np.stack([np.cos(c),np.sin(c)],axis=1)
    normal=X@X.transpose(0,2,1)
    if np.max(np.linalg.cond(normal))>=10:return None
    k=ix[:,None]+np.arange(3)
    r=b[k,j[:,None]]
    ft=(q[k,j[:,None]]-t[r-1])/(t[r]-t[r-1])
    coef=np.array([-.25,.5,-.25])*(1-2*(n%2))[:,None]
    def transform(v):
        return np.sum(coef*((1-ft)*v[r-1]+ft*v[r]),axis=1)
    values=transform((y-1)*1e6)
    if ret:return n+u,values,n
    Y=[values]
    if phases is not None:
        for (h,A),phase in zip(trials,phases):
            Y.append(values+transform(A*np.cos(2*np.pi*H[h]*((t-t0)/P)-phase)))
    out=np.linalg.solve(normal,X@np.array(Y).T)
    return (out[:,0]+1j*out[:,1]).T,len(j),len(set(ix))
def assess(z):
    # (..., sector, frequency), complex cosine + i sine
    n=z.shape[-2]; m=n//2
    total=z.sum(-2); A=abs(total)/n
    r2=abs(total)**2/(n*np.sum(abs(z)**2,axis=-2)+1e-30)
    score=-(n-1)*np.log(np.maximum(1-r2,1e-15))
    x=z[...,:m,:].mean(-2); y=z[...,m:,:].mean(-2)
    angle=abs(np.angle(x*y.conj(),deg=True))
    drop=np.min(abs(total[...,None,:]-z),axis=-2)/(n-1)/(A+1e-30)
    passed=(score>=14)&(A>=100)&(abs(x)>=60)&(abs(y)>=60)&(angle<=30)&(drop>=.7)
    return passed,score,A,np.angle(total,deg=True),abs(x),abs(y),angle,drop
def main():
    assert hashlib.sha256(Path('RULE_own.md').read_bytes()).hexdigest().upper()==Path('RULE_own.sha256').read_text(encoding='ascii').split()[0]
    rng=np.random.default_rng(382026)
    eligible={};coverage=[];failed=[];plants=[];detail=[]
    for tic in pilot:
        ph=rng.uniform(-np.pi,np.pi,len(trials))
        v=[]
        with np.load('cache/clean/'+tic+'.npz') as raw:
            for sector in raw.files:
                a=raw[sector]
                ans=measure(tic,a,ph)
                if ans is None:continue
                z,count,n=ans
                v.append(((a[0,0]+a[0,-1])/2,int(sector),z,count,n))
        v.sort()
        span=v[-1][0]-v[0][0] if v else 0
        ok=len(v)>=8 and span>=365
        coverage.append([tic,*params(tic),len(raw.files),len(v),span,int(ok)])
        if not ok:
            failed.append([tic,'','','alternating pilot',f'{len(v)} usable sectors over {span:.0f} days below coverage cuts'])
            continue
        t=np.array([x[0] for x in v])
        z=np.stack([x[2] for x in v],axis=1)
        for l,(h,A) in enumerate(trials):
            res=assess(z[l+1,:,h:h+1])
            err=abs((res[3][0]-np.degrees(ph[l])+180)%360-180)
            plants.append([tic,H[h],A,ph[l],res[1][0],res[2][0],err,int(res[0][0] and err<=30)])
        eligible[tic]=t,z[0]
        for tm,se,c,num,n in v:
            for h,val in zip(H,c[0]):detail.append((tic,se,tm,num,n,h,val.real,val.imag))
    save('own_coverage.csv','tic epoch period secondary_phase w1 w2 input_sectors valid_sectors span_d eligible',coverage)
    save('own_plants.csv','tic harmonic ppm phase_rad score fitted_ppm phase_error_deg recovered',plants)
    save('own_failed.csv','tic type sector stage reason',failed)
    print('eligible',len(eligible),'out of',len(pilot),flush=True)
    for h,A in trials:
        print('planted',H[h],A,sum(r[-1] for r in plants if r[1]==H[h] and r[2]==A),flush=True)
    for mode,N in [('sign',5000),('near',100)]:
        counts=np.zeros(N,int);maxima=np.zeros(N);by=[]
        for tic,(t,z) in eligible.items():
            n=len(t)
            phase=rng.choice([-1,1],(N,n)) if mode=='sign' else np.exp(2j*np.pi*(t-t.mean())/np.ptp(t)*(rng.choice([-1,1],(N,1))*rng.uniform(3,30,(N,1))))
            hit=0
            for i in range(0,N,125):
                sl=slice(i,i+125)
                f,sc,*_=assess(phase[sl,:,None]*z)
                stars=f.any(-1)
                counts[sl]+=stars
                hit+=sum(stars)
                maxima[sl]=np.maximum(maxima[sl],sc.max(-1))
            by.append([tic,hit,N])
        print(mode,counts.sum(),sum(counts>0),np.percentile(maxima,[50,95,99]),flush=True)
        save('own_'+mode+'.csv','trial n_stars max_score',zip(range(N),counts,maxima))
        save('own_'+mode+'_by_star.csv','tic false_hits trials',by)
    # Reveal the original unplanted results last.
    save('own_sector.csv','tic sector btjd triples center_orbits harmonic cos_ppm sin_ppm',detail)
    rows=[]
    for tic,(t,z) in eligible.items():
        f,*rest=assess(z)
        for i,h in enumerate(H):rows.append([tic,h,len(t),int(f[i]),*[a[i] for a in rest]])
    rows.sort(key=lambda r:r[4],reverse=True)
    save('own_results.csv','tic harmonic n pass score amplitude_ppm phase_deg early_ppm late_ppm delta_deg min_drop_ratio',rows)
    print('hits',sum(a[3] for a in rows),'tests',len(rows))
    for a in rows[:8]:print(a[0],np.round(a[1:],3))
if __name__=='__main__':main()
