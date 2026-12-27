"""Known-error BIC tests. Each primary-only model refits offset and slope."""
import numpy as np
from measure import DAY

def ephemeris(rows,star):
    kinds=sorted(set(r['type'] for r in rows))
    if not kinds: return {}
    x=np.array([r['cycle'] for r in rows])
    t=np.array([r['time_btjd'] for r in rows])
    w=1/np.hypot([r['err_seconds'] for r in rows],5.)
    X=np.column_stack([x]+[[r['type']==k for r in rows] for k in kinds])
    delta=(t-float(star['t0_btjd'])-x*float(star['period_d']))*DAY
    coef,_,rank,_=np.linalg.lstsq(X*w[:,None],delta*w,rcond=None)
    if rank<len(coef):
        # A single point per type cannot determine a period.
        return {}
    for row,v in zip(rows,delta-X@coef): row['oc_seconds']=v
    out={'period':float(star['period_d'])+coef[0]/DAY}
    out.update({k:float(star['t0_btjd'])+v/DAY for k,v in zip(kinds,coef[1:])})
    return out

def scores(x,y,e,angles):
    n=len(x)
    w=1/e
    Q=np.linalg.qr(np.column_stack([w,w*x]))[0]
    z=y*w
    res=z-Q@(Q.T@z)
    def orth(a):
        b=a*w
        return b-(b@Q)@Q.T
    quad=orth(x*x)
    dq=(quad@res)**2/(quad@quad)-np.log(n)
    a=orth(np.sin(angles))
    b=orth(np.cos(angles))
    aa=(a*a).sum(axis=1)
    b-=(((a*b).sum(axis=1)/aa)[:,None])*a
    bb=(b*b).sum(axis=1)
    power=(a@res)**2/aa+(b@res)**2/bb
    return dq,np.max(power)-3*np.log(n),int(np.argmax(power))

def detect(rows,period):
    p={r['sector']:r for r in rows if r['type']=='p'}
    s={r['sector']:r for r in rows if r['type']=='s'}
    common=sorted(p.keys()&s.keys())
    corr=None
    if len(common)>=2:
        pair=np.array([[a[i]['oc_seconds'] for i in common] for a in [p,s]])
        if np.all(np.ptp(pair,axis=1)>0): corr=np.corrcoef(pair)[0,1]
    result=dict(n_p=len(p),n_s=len(s),shared=len(common),r_ps=corr,flag=False)
    if len(p)<7: return result
    y=np.array([r['oc_seconds'] for r in p.values()])
    x=np.array([r['cycle'] for r in p.values()])*period
    e=np.hypot([r['err_seconds'] for r in p.values()],5.)
    span=np.ptp(x)
    x=(x-x.mean())/span
    # Fixed grid across deletions. 40 samples per Fourier resolution element.
    freq=np.arange(.5,max(1.0,span/90.)+.00001,.025)
    angles=2*np.pi*freq[:,None]*x
    q,h,idx=scores(x,y,e,angles)
    leave=[]
    for i in range(len(x)):
        keep=np.arange(len(x))!=i
        leave.append(scores(x[keep],y[keep],e[keep],angles[:,keep])[:2])
    qmin,hmin=np.min(leave,axis=0)
    okq=q>20 and qmin>10
    okh=h>20 and hmin>10
    useq=okq and not okh or (okq==okh and q>=h)
    ptp=np.ptp(y)
    med=np.median(e)
    flag=bool((okq or okh) and ptp>=5*med)
    label='U'
    if corr is not None and corr>.7 and len(common)>=7: label='T'
    if corr is not None and corr<-.5: label='A'
    result.update(flag=flag,delta_bic=q if useq else h,peak_to_peak_s=ptp,median_err_s=med,
                  quad=q,sine=h,sine_period=span/freq[idx],quad_min=qmin,sine_min=hmin,
                  model='quadratic' if useq else 'sinusoid',min_loo=qmin if useq else hmin,
                  **{'class':label if flag else ''})
    return result
