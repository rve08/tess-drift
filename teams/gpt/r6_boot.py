"""Parametric common-orbit test, separate-fit sampling errors, and a block wild bootstrap."""
from r6_fit import *
from concurrent.futures import ProcessPoolExecutor
def sim(job):
    index,N,jit=job
    rng=np.random.default_rng(20261224+index)
    models=[Problem(name,jit) for name in ['joint','time','rv']]
    jo,to,ro=[p.fit() for p in models]
    pred=jo['pred']
    pred_sep=np.where(kind==2,ro['pred'],to['pred'])
    u=noise(jit)
    jac=np.column_stack([design(jo['q'])[1],X])/u[:,None]
    hat=np.sum(np.linalg.qr(jac)[0]**2,axis=1)
    wild=jo['res']/np.sqrt(1-hat)
    # One asymmetric, zero-mean unit-variance multiplier per two consecutive sectors
    # (reset on long gaps), or per set of Gaia visits grouped within a day.
    a=tess.t[::2]
    assert np.all(tess.sector[::2]==tess.sector[1::2])
    block=np.zeros(len(y),int)
    for i in range(1,len(a)):
        block[2*i:2*i+2]=block[2*i-2]+int(a[i]-a[i-1]>70 or (i+index)%2==0)
    block[nt:]=block[nt-1]+1+np.cumsum(np.r_[0,np.diff(tr)>1])
    out=[]
    for i in range(N):
        eps=rng.normal(size=len(u))*u
        fits=[p.fit(pred+eps,jo['q']) for p in models]
        delta=fits[0]['chi']-fits[1]['chi']-fits[2]['chi']
        # Refit simulated data around separate best fits for the individual error intervals.
        st=models[1].fit(pred_sep+eps,to['q'])
        sr=models[2].fit(pred_sep+eps,ro['q'])
        perturbed=pred+wild*rng.choice([-1.,1.],size=1+max(block))[block]
        w=models[0].fit(perturbed,jo['q'])
        row=dict(batch=index,i=i,dchi=delta)
        for tag,fit in zip(['joint','timing','velocity','block'],[fits[0],st,sr,w]):
            for k,v in derived(fit['q']).items():
                if tag=='timing' and k in ('K_C','ratio','M_C_proj','M_AB_proj'):continue
                if tag=='velocity' and k not in ('P','e','Tperi','omega','K_C'):continue
                row[tag+'_'+k]=v
        out.append(row)
    return out
def report(rows,jit):
    a=triple(jit,sample=full)
    delta=a[0]['chi']-a[1]['chi']-a[2]['chi']
    result=[]
    for k in rows[0]:
        if k in ['i','batch']:continue
        z=np.array([float(r[k]) for r in rows])
        if k=='dchi':print('common shape test',delta,sum(z>=delta),len(z),np.mean(z>=delta),np.percentile(z,[50,90,95,99]))
        if k.endswith('omega'):z=(z+180)%360-180
        result.append(dict(key=k,**dict(zip(['q025','q16','q50','q84','q975'],np.percentile(z,[2.5,16,50,84,97.5])))))
    save('r6_intervals.csv',result)
if __name__=='__main__':
    jit=jitfit()
    with ProcessPoolExecutor(3) as pool:
        out=[]
        for i,chunk in enumerate(pool.map(sim,[(i,100,jit) for i in range(24)])):
            out.extend(chunk)
            if (i+1)%6==0:
                save('r6_draws.csv',out)
                print(len(out),flush=True)
    report(out,jit)
