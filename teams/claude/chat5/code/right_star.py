# Which star eclipses? Shift of the light centre during eclipse (TESS), and dips seen by Gaia in the star itself
import sys,glob,pickle;sys.path.insert(0,'code')
from glight import *
CK=pickle.load(open('data/clocks.pkl','rb'))
for t in (260502102,141685465,373915220):
    o=CK[t];T,hw,cs=o['x'];hw=hw/24;ck=o['ck'];R=[]
    for f in glob.glob(f'lc4/{t}_*.npz'):
        z=np.load(f);s=int(z['meta'][0])
        if s not in ck['p'][2]:continue
        x=ph(z['t'],ck['p'][0]+ck['p'][2][s]/86400,ck['p'][1]);y=z['sap'].astype(float);y=y/np.nanmedian(y);i=np.abs(x)<.35*hw;u=(np.abs(x)>1.25*hw)&(np.abs(x)<2.2*hw)
        if i.sum()<10 or u.sum()<30:continue
        d=1-np.nanmean(y[i])/np.nanmean(y[u]);r=[]
        for k in('x','y'):
            c=z[k].astype(float);b=np.polyfit(x[u],c[u],1) if np.isfinite(c[u]).all() else None
            if b is None:continue
            r.append(-(np.mean(c[i]-np.polyval(b,x[i])))*(1-d)/d)
        if len(r)==2:R.append((s,d,*r))
    R=np.array(R);print(t,'sectors',len(R),'eclipsed star minus light centre (TESS pixels of 21 arcsec): x %.3f +- %.3f, y %.3f +- %.3f'%(np.median(R[:,2]),R[:,2].std()/np.sqrt(len(R)),np.median(R[:,3]),R[:,3].std()/np.sqrt(len(R))),' typical |offset| per sector %.3f px'%np.median(np.hypot(R[:,2],R[:,3])))
    g=star(t,'ps')
    if g is not None:
        m,_=slopes(g,0);q=m>.2*np.where(g['ty']==1,g['tp']['p'].depth,g['tp']['s'].depth);print('   Gaia G points inside predicted eclipses:',[(('p','s')[a-1],round(float(b),1),'seen %.4f predicted %.4f'%(c,d)) for a,b,c,d in zip(g['ty'][q],g['t'][q],g['y'][q],m[q])])
from gq import q
I=ids();print(q(f"SELECT * FROM gaiadr4.nss_resolved_pair WHERE source_id={I[373915220]}") if True else '')
r=q("SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,pmra,pmdec,ruwe,DISTANCE(POINT(81.752601,-67.994381),POINT(ra,dec))*3600 AS sep FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(81.752601,-67.994381,0.012)) ORDER BY sep");print(r if isinstance(r,str) else r.to_string())
