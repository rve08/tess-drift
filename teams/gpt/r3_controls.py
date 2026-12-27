"""Cross-target coincidences, edge effects, and pointing checks."""
from r3_dips import *
def controls(s,tc,dt):
    out=[]
    for tic in inner:
        if (tic,s) not in obs:continue
        with np.load(base/'cache'/'clean'/(tic+'.npz')) as file:
            if str(s) not in file:continue
            t,y,u=file[str(s)]
        keep=(abs(t-tc)<2*dt/1440)
        if sum(keep)<10:continue
        with fits.open(obs[tic,s]) as hd:
            D=hd[1].data
            loc=(D['QUALITY']==0)&np.isfinite(D['TIME'])
            times=D['TIME'][loc]
            cx,cy=[D[k][loc] for k in ('POS_CORR1','POS_CORR2')]
            def shift(v):return contrast(med(times,v,np.isfinite(v),tc,dt))
            out.append(dict(tic=tic,sector=s,tc=tc,dt=dt,cam=hd[0].header['CAMERA'],ccd=hd[0].header['CCD'],
                edge=min(tc-t[0],t[-1]-tc),raw_pdc=contrast(med(t,y*1000,keep,tc,dt)),dx=shift(cx),dy=shift(cy),
                bkg=shift(D['SAP_BKG'][loc]),bkg_med=np.nanmedian(D['SAP_BKG'][loc])))
    return out
if __name__=='__main__':
    allrows=[]
    for s,tc,dt in [(16,1738.946,120),(16,1739.177,120),(8,1541.108,120),(64,3054.668,720),(3,1392.664,120)]:
        rows=controls(s,tc,dt)
        allrows+=rows
        print(tc,[(r['tic'],r['cam'],r['ccd'],round(r['edge'],2),round(r['raw_pdc'],2),round(r['dx'],3),round(r['dy'],3)) for r in rows if r['tic'] in TICS])
        for cam in set(r['cam'] for r in rows if r['tic'] in TICS):
            a=np.array([r['raw_pdc'] for r in rows if r['cam']==cam and np.isfinite(r['raw_pdc'])])
            if len(a):print(cam,len(a),sum(a>0),np.median(a),sum(a>.5))
    save('r3_controls.csv',allrows)
