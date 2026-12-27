from no_score import *
def sparse(path):
    t,F=phot(path)
    if len(t)<25:return
    g,b,r=(1-F/np.nanmedian(F,axis=0)).T
    base=g[g<=.06];mad=np.median(abs(base-np.median(base)))
    c=((b>=.4*g)&(r>=.4*g)&(abs(b-r)<=np.maximum(.06,.5*g)))|(np.isnan(b)&(abs(r-g)<.06)&(r>.4*g))|(np.isnan(r)&(abs(b-g)<.06)&(b>.4*g))
    score=runs(t,g,mad,c&(g>=max(.06,2.5*mad)),True)[0]
    j=c&(g>max(.1,3*mad))
    groups=np.split(t[j],np.flatnonzero(np.diff(t[j])>=1)+1) if j.any() else []
    flag=mad<=.05 and len(groups)>=3 and max(map(len,groups))>=2 and max(g[j])>=.25
    return [mad,len(groups),int(flag),*score]
if __name__=='__main__':
    with open('no_sparse.csv','w',newline='') as h:
        w=csv.writer(h);w.writerow('source_id quiet_mad groups sparse score n span depth start end'.split())
        for u,f in list(controls.items())+[(f.stem,f) for f in (C/'epoch').glob('*.csv')]:
            row=sparse(f)
            if row:
                w.writerow([u,*row])
                if u in controls:print(u,np.round(row,4))
