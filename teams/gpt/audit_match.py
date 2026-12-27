from audit_extra import *
import numpy as np
from astropy.coordinates import get_body_barycentric
from astropy.time import Time
sys.dont_write_bytecode=True
sys.path.insert(0,'../claude/chat4/qlp_clock')
from qlp_time import true_time
def get(path):
    with d.fits.open(path) as h:
        a=h[1].data
        c=a['CADENCENO'].astype(int)
        t=a['TIME'].astype(float)
        return c,t,h[0].header
def fix(f,s):
    c,t,h=get(f)
    return t,true_time(s,c,h['RA_OBJ'],h['DEC_OBJ'])
def match(f,s,tic,ref,raw):
    c,t,h=get(f)
    b,z,_=get(ref)
    repaired=true_time(s,c,h['RA_OBJ'],h['DEC_OBJ'])
    if raw:
        sc=z-d.fits.getdata(ref,1)['TIMECORR']
        ra,de=np.radians([h['RA_OBJ'],h['DEC_OBJ']])
        u=np.array([np.cos(ra)*np.cos(de),np.sin(ra)*np.cos(de),np.sin(de)])
        g=np.arange(np.nanmin(sc)-1,np.nanmax(sc)+1,.02)
        p=get_body_barycentric('earth',Time(2457000+g,format='jd',scale='tdb')).xyz.to_value('m')
        z=sc+np.interp(sc,g,u@p)/299792458/86400
        # TESScut returns all-zero CADENCENO. Match gap patterns independently.
        b=c[0]+np.rint((sc-sc[0])*432).astype(int)
        assert b[-1]==c[-1] and np.isin(c,b).mean()>.995,(s,len(b),len(c),b[-1],c[-1])
    same,i,j=np.intersect1d(c,b,return_indices=True)
    ok=np.isfinite(t[i]+z[j])&(same>0)
    i,j=i[ok],j[ok]
    diff=86400*(t[i]-z[j])
    r=86400*(repaired[i]-z[j])
    print(s,tic,'cut' if raw else 'ffi',len(i),len(c)-len(i),np.round([min(diff),np.median(diff),max(diff),max(abs(r))],2),flush=True)
    return dict(sector=s,tic=tic,ref='cut' if raw else 'ffi',N=len(i),excluded_qlp=len(c)-len(i),excluded_ref=len(b)-len(j),min=min(diff),median=np.median(diff),max=max(diff),p95=np.percentile(abs(diff),95),over5=sum(abs(diff)>5),repairMax=max(abs(r)))
if __name__=='__main__':
    items,files=load()
    rows=[]
    for s in special:
        for t in targets:
            f=files.get((t,s,'qlp'))
            if not f or not f.exists():continue
            ref=files.get((t,s,'ffi'))
            if ref and ref.exists():rows.append(match(f,s,t,ref,False))
            cut=l.g.root/f'cut{s}.fits'
            if check.get(s)==t and cut.exists():rows.append(match(f,s,t,cut,True))
    with open('audit_match.csv','w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
