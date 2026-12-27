"""Evaluate observable LP 107-25 windows, including ingress immediately after the gap."""
from r3_geometry import *
from r3_dips import mask,raw,scan,residual,data,mad
from r3_cov import outer,ephem,conj
def segments(t,sel):
    u=t[sel]
    return [(round(float(x[0]),5),round(float(x[-1]),5),len(x)) for x in np.split(u,np.where(np.diff(u)>.002)[0]+1) if len(x)]
def measure_lp():
    t,y,err=data(tic)[77]
    f=mask(tic,77,t)
    r=residual(t,y,Pin)
    a=residual(t,raw(tic,77,t)[0],Pin)
    tc=3417.395164
    valid=lambda b:abs(impact(b)-a2*inner_sep(b))<=R2+R3
    grid=np.arange(tc-2,tc+2,1/1440)
    print('all',segments(grid,valid(grid)))
    print('seen',segments(t,valid(t)),segments(t,valid(t)&f))
    for arr in [r,a]:
        v=arr[valid(t)]
        print('eligible',np.percentile(v,[0,16,50,84,100]),'near median',np.median(arr[f&(abs(t-tc)<2)]))
    rows=[]
    for start in np.arange(3417.15,3418.16,1/72):
        sel=(t>=start)&(t<start+1/72)
        if not sel.any():continue
        rows.append(dict(btjd=t[sel].mean(),n=sum(sel),outside=sum(sel&f),eligible=sum(sel&valid(t)),PDCSAP=np.median(r[sel]),SAP=np.median(a[sel]),flux=np.median(y[sel])))
    save('r3_lp_flux.csv',rows)
    for width in [20,60,120,240,480,720]:
        z,d,s,l,h=scan(t,r,f,width,np.median(err)*1000)
        pairs=[]
        for sel in [valid(t),abs(t-tc)<10]:
            ok=sel&np.isfinite(z)
            pairs.append((sum(ok),np.max(z[ok],initial=-np.inf),np.max(d[ok],initial=-np.inf)))
        print(width,pairs)
    # Inject one event at a time in measured flux, refit template and threshold at matching width.
    trials=[]
    for dt in [20,60,120]:
        for depth in [5,10]:
            centers=t[valid(t)][::6]
            count=0;covered=0
            for center in centers:
                injected=y-depth*.001*(abs(t-center)<dt/2880)
                v=residual(t,injected,Pin)
                z,d,s,l,h=scan(t,v,f,dt,1000*np.median(err))
                sel=(abs(t-center)<dt/5760)&np.isfinite(z)
                passed=bool(np.any(z[sel]>=5))
                count+=passed;covered+=sel.any()
                trials.append(dict(width=dt,ppt=depth,center=center,searchable=int(sel.any()),recovered=int(passed)))
            print(dt,depth,count,covered,len(centers),flush=True)
    save('r3_injections.csv',trials)
def others():
    for key in ['256368884','220397947','261746657','278296621']:
        r=outer[key]
        p,ec,t0=ephem(r);w=float(r['arg_periastron']);i=float(r['inclination'])
        tt=np.concatenate([t for t,y,err in data(key).values()])
        rows=[]
        for side in [90,270]:
            tc,b=conj(p,ec,t0,np.array(w),i,side,0)
            for n in range(-4,50):
                mid=tc+n*p
                if 1200<mid<4300:rows.append((mid,min(abs(tt-mid)),side,b/aout))
        print(key,sorted(rows,key=lambda a:a[1])[:4])
        for tc in [1738.937,3054.668,1392.664]:
            print(tc,min(abs(tc-a[0]) for a in rows) if rows else '-')
if __name__=='__main__':
    others()
    measure_lp()
