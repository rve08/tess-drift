from no_link import *
import numpy as np
O=C/'obs'
def targets():
    F=tap("""SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',9.490718,60.373201,0.26)) AND phot_g_mean_mag<17.5""",'field',False)
    rows=list(csv.DictReader(open(F)))
    a,d,g,c=np.array([[float(r[k] or 'nan') for k in ['ra','dec','phot_g_mean_mag','bp_rp']] for r in rows]).T
    x=(a-9.490718)*np.cos(np.deg2rad(60.3732))*3600;y=(d-60.373201)*3600
    q=[]
    for j,r in enumerate(rows):
        dist=np.hypot(x[j],y[j])
        if not (12.3<g[j]<14.3 and .4<c[j]<1.7 and 40<dist<890 and float(r['ruwe'] or 1)<1.4):continue
        sep=np.hypot(x-x[j],y-y[j])
        if np.any((sep<25)&(sep>0)&(g<g[j]+3)):continue
        q.append((dist/500+abs(c[j]-1.04)+.35*abs(g[j]-13.15),r))
    return [r for s,r in sorted(q,key=lambda a:a[0])]
if __name__=='__main__':
    stars=targets()
    print(len(stars),stars[:1])
    batch([r['source_id'] for r in stars[:int(sys.argv[1])]],O,1,sys.argv[2] if len(sys.argv)>2 else 'comma')
