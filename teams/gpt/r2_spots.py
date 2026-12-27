"""Check for shape-dependent shifts, and predict primary timings from independent phases."""
from r2_common import *
from scipy.ndimage import gaussian_filter1d
from scipy.stats import binned_statistic
from detect import detect

def run(tic):
    p=team['gpt'][tic,'p'];d=diag[tic];P=d['period'];a=[]
    for j,(t,y,e) in data(tic).items():
        if j not in p:continue
        r=p[j]
        w=d['p_hwhm']*P if tic!='167692429' else .08
        tc=d['p']+r['oc_seconds']/DAY
        ph=((t-tc)/P+.5)%1-.5
        u=ph*P/w
        left=y[(ph>-.3)&(ph<-.2)]
        right=y[(ph>.2)&(ph<.3)]
        if min(len(left),len(right))<10:continue
        contrast=np.median(right)-np.median(left)
        rec=dict(tic=tic,sector=j,cycle=r['cycle'],shift=r['oc_seconds'],err=r['err_seconds'],contrast=contrast)
        # Reconstruct a folded dip with a baseline determined outside it.
        use=abs(u)<3.15
        x=u[use];f=y[use]
        good=abs(x)>2.05
        if good.sum()<10:continue
        for _ in range(3):
            bg=np.polyfit(x[good],f[good],2)
            v=np.polyval(bg,x)-f
            good=(abs(x)>2.05)&(abs(v)<5*max(mad(v[good]),1e-6))
        edges=np.linspace(-2,2,161);xx=(edges[1:]+edges[:-1])/2
        means=binned_statistic(x,v,bins=edges,statistic='median')[0]
        ok=np.isfinite(means)
        if ok.sum()>80:
            profile=gaussian_filter1d(np.interp(xx,xx[ok],means[ok]),2)
            depth=np.median(profile[abs(xx)<.15])
            for lev in [.25,.5,.75]:
                mid=[]
                for sign in [-1,1]:
                    hit=np.where((profile[:-1]-depth*lev)*(profile[1:]-depth*lev)<=0)[0]
                    if not len(hit):break
                    g=hit[np.argmin(abs(xx[hit]-sign))]
                    if abs(xx[g]-sign)>.84:break
                    mid.append(xx[g]+.025*(depth*lev-profile[g])/(profile[g+1]-profile[g]))
                if len(mid)==2:rec[str(int(lev*100))]=np.mean(mid)*w*DAY+r['oc_seconds']
        a.append(rec)
    return a

def analyze(tic,records):
    x,y,e,v=np.array([[r[k] for r in records] for k in ('cycle','shift','err','contrast')])
    err=np.hypot(e,5)
    w=1/err
    tt=(x-x.mean())/np.ptp(x)
    X=np.column_stack([np.ones(len(x)),tt,v/np.std(v)])
    model=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0]
    z=(y-X@model)*w
    Q=np.linalg.qr(X*w[:,None])[0]
    loo=z/(1-(Q**2).sum(axis=1))
    outrow=dict(tic=tic,n=len(x),r_quad=corr(residual(x,y),residual(x,v)),
                contrast_ppm=mad(v)*1e6,chi2_red=z@z/(len(x)-3),loo_z=rms(loo),
                loo_rms_s=rms(loo*err),raw_rms_s=rms(residual(x,y)))
    for k in ['25','50','75']:
        sel=[r for r in records if k in r]
        if len(sel)<4:continue
        t,b,c=np.array([[r[f] for r in sel] for f in ('cycle','shift',k)])
        base=residual(t,b);result=residual(t,c)
        outrow['r'+k]=corr(base,result);outrow['gain'+k]=base@result/(base@base)
        outrow['noise'+k]=rms(result-base)
    # Condition the primary line on quadrature asymmetry before testing for curvature.
    # This is diagnostic only. Keep the extra regressor in *both* competing models.
    from detect import scores
    q,h=[],[]
    freq=np.arange(.5,max(1.,np.ptp(x)*diag[tic]['period']/90)+1.e-5,.025)
    angles=2*np.pi*freq[:,None]*tt
    for drop in [-1]+list(range(len(x))):
        keep=np.arange(len(x))!=drop
        Q=np.linalg.qr((X*w[:,None])[keep])[0]
        def ortho(b):
            b=(b*w)[...,keep]
            return b-b@Q@Q.T
        yy=ortho(y);qq=ortho(tt**2)
        sa=ortho(np.sin(angles));sb=ortho(np.cos(angles))
        aa=(sa**2).sum(axis=1)
        sb-=sa*((sa*sb).sum(axis=1)/aa)[:,None]
        q.append((qq@yy)**2/(qq@qq)-np.log(keep.sum()))
        h.append(np.max((sa@yy)**2/aa+(sb@yy)**2/(sb**2).sum(axis=1))-3*np.log(keep.sum()))
    outrow.update(cond_q=q[0],cond_h=h[0],cond_q_min=min(q[1:]),cond_h_min=min(h[1:]),
                  passes=(q[0]>20 and min(q[1:])>10) or (h[0]>20 and min(h[1:])>10))
    return outrow
if __name__=='__main__':
    rows=[];times=[]
    for tic in tics:
        rec=run(tic);times.extend(rec);rows.append(analyze(tic,rec))
    save('r2_activity.csv',rows)
    save('r2_levels.csv',times)
