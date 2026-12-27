"""Check if candidate flux losses resemble the inner-binary image in calibrated TPFs."""
from r3_dips import *
from r3_pixels import items,out
def project(img,ref):
    coef=np.sum(img*ref)/np.sum(ref*ref)
    return coef,np.sum(img*ref)/np.sqrt(np.sum(img*img)*np.sum(ref*ref))
def check(tic,s,tc,width,edge=False):
    with fits.open(out/(items[tic,s]['obs_id']+'_tp.fits')) as hd:
        D=hd[1].data
        ap=(hd[2].data&2)>0
        ok=(D['QUALITY']==0)&np.isfinite(D['TIME'])
        t=D['TIME'][ok]
        cube=D['FLUX'][ok][:,ap].astype(float)
        valid=np.all(np.isfinite(cube),axis=1)
        t=t[valid];cube=cube[valid]
    d=inner[tic];p=float(d['period'])
    ph=abs(((t-float(d['p']))/p+.5)%1-.5)
    ooe=mask(tic,s,t)
    w=float(d['p_hwhm'])
    nearby=(ph>w*2.7)&(ph<4*w)
    ref=np.median(cube[nearby],axis=0)-np.median(cube[ph<.55*w],axis=0)
    ref/=ref.sum()
    baseflux=np.median(cube[ooe],axis=0)
    def loss(tc):
        b=(t-tc)*1440/width
        if edge:
            ix=np.flatnonzero(t>=tc)
            return cube[ix[20:40]].mean(axis=0)-cube[ix[:10]].mean(axis=0)
        sel=[ooe&(abs(b-z)<.5) for z in [-1,0,1]]
        if min(sum(q) for q in sel)<width*.2:return
        left,dip,right=[cube[q].mean(axis=0) for q in sel]
        return (left+right)/2-dip
    z=loss(tc)
    other=[loss(tc+n*p) for n in range(-20,21) if n!=0 and t[0]<tc+n*p<t[-1]] if not edge else []
    other=[v for v in other if v is not None]
    corr=z-np.median(other,axis=0) if len(other) else z
    amp,cos=project(corr,ref)
    core=ref>=.5*max(ref)
    def norm(a):return 1000*a/baseflux.sum()
    return dict(tic=tic,sector=s,tc=tc,width=width,nother=len(other),n_pixels=sum(ap.ravel()),uncorrected_ppt=norm(z.sum()),corrected_ppt=norm(corr.sum()),
        proj_ppt=norm(amp),cosine=cos,core_ppt=norm(corr[core].sum()/ref[core].sum()),wing_ppt=norm(corr[~core].sum()/ref[~core].sum()) if (~core).any() else '',
        positive_pixels=sum(corr>0),core_n=sum(core),peak_position=int(ref.argmax()),loss_position=int(corr.argmax()))
if __name__=='__main__':
    rows=[check('427240420',77,3417.15055,20,True),check('30313682',8,1541.108,120),check('220397947',3,1392.664,120),check('278296621',64,3054.668,720)]
    save('r3_pixels.csv',rows)
