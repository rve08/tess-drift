from no_catalog import *
from scipy.optimize import minimize
from astropy.timeseries import BoxLeastSquares
from collections import defaultdict
def curve(r):
    u=r['source_id'];out=defaultdict(list)
    for a in ztf(r):
        out[('z'+a['filtercode'],a['oid'])].append([float(a['hjd'])-2455197.5,float(a['mag'])])
    assoc=Z/(u+'.sp')
    if assoc.exists():
        with open(C/'obs'/('a'+assoc.read_text()+'.csv')) as f:
            for a in csv.DictReader(s for s in f if not s.startswith('#')):
                if a['quality']=='0' and a['detected']=='1' and 0<float(a['mag_err'] or 0)<.1:
                    out[('A'+a['band'],a['camera'])].append([float(a['bjd'])-2455197.5,float(a['mag'])])
    obs=defaultdict(list)
    for key,rows in out.items():
        if len(rows)<15:continue
        t,m=np.array(rows).T
        d=1-10**(-.4*(m-np.median(m)))
        for a,b in zip(t,d):obs[round(a)].append([a,b])
    return np.array(sorted(np.median(rows,axis=0).tolist() for rows in obs.values())).reshape(-1,2).T
def search(t,y):
    # Log-spaced grid, fractional phase resolution near 1/5 of narrowest duration per band
    out=[]
    span=np.ptp(t)
    for lo,hi,dur in [(.4,2,[.045,.09,.16]),(2,7,[.09,.18,.35]),(7,25,[.17,.35,.7,1.3]),(25,100,[.45,.9,1.8,3.6,7]),(100,400,[.8,1.6,3.2,6.4,12.8,24]),(400,2000,[1.5,3,6,12,24,48,60])]:
        if hi>span:hi=span
        if hi<=lo:continue
        p=np.exp(np.arange(np.log(lo),np.log(hi),dur[0]/(span*4)))
        B=BoxLeastSquares(t,-y)
        r=B.power(p,dur,objective='snr',oversample=5)
        skip=np.zeros(len(p),bool)
        for k in range(6):
            i=np.argmax(np.where(skip,-np.inf,r.power))
            if skip[i]:break
            out.append((r.power[i],p[i],r.transit_time[i],r.duration[i]))
            skip|=abs(p-p[i])<max(.002,2*r.duration[i]/span)*p[i]
    return sorted(out,reverse=True)
def score_mode(t,y,p,tc,w,thr):
    cyc=np.rint((t-tc)/p)
    z=t-tc-cyc*p
    j=abs(z)<=w/2
    dep=np.median(y[j]) if j.any() else 0
    return [int(sum(j)),int(sum(j&(y>=thr))),len(set(cyc[j&(y>=thr)])),dep,int(sum((~j)&(y>=thr)))]
def assess_one(r,run=True):
    u=r['source_id']
    t,y=curve(r)
    if not len(t):return [u,0]
    mad=1.4826*np.median(abs(y-np.median(y)))
    thr=max(.06,3.5*mad,min(.16,float(r['depth'])*.38))
    low=y>=thr
    a=[u,len(t),mad,thr,int(sum(low))]
    np.savetxt(Z/(u+'_nights.csv'),np.c_[t,y,low],delimiter=',',header='day_from_2455197p5,loss,low')
    if len(t)<30 or sum(low)<2:return a
    tg,fg=phot(C/'epoch'/(u+'.csv'))
    g,m,lg=dips(fg)
    cap=max(.09,min(.55,1.3*float(r['depth'])))
    if run:
        modes=search(t,np.clip(y,-.05,cap))
        rows=[]
        for power,p,tc,w in modes:
            test=score_mode(t,y,p,tc,w,thr)
            # Gaia receives one extra half-width for passband and phase extrapolation uncertainty
            geo=score_mode(tg,g,p,tc,2*w,max(.06,2.5*m))
            rows.append([power,p,tc,w,*test,*geo])
        with open(Z/(u+'_modes.csv'),'w',newline='') as h:
            w=csv.writer(h);w.writerow('power period day duration n low cycles depth missing Gaia_n Gaia_low Gaia_cycles Gaia_depth Gaia_missing'.split());w.writerows(rows)
    else:
        with open(Z/(u+'_modes.csv')) as h:rows=list(csv.reader(h))[1:]
    return a+rows[0] if rows else a
if __name__=='__main__':
    with open('no_ground.csv','w',newline='') as h:
        w=csv.writer(h);w.writerow('source_id nights mad threshold lows power period day duration n low cycles depth missing Gaia_n Gaia_low Gaia_cycles Gaia_depth Gaia_missing'.split())
        for r in targets():
            u=r['source_id']
            row=assess_one(r,not (Z/(u+'_modes.csv')).exists())
            print(u,len(row),row[1:5],row[6:9],flush=True)
            w.writerow(row);h.flush()
