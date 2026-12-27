# Absolute sky position of both kinds of dips, corrected with the measured position of the star itself in the same pixels.
import sys,glob,csv,io,math,json,requests,numpy as np;sys.path.insert(0,'claude');import centroid as C
from astropy.io import fits
from astropy.wcs import WCS
E={r['tic']:r for r in csv.DictReader(open('data/all_eligible.csv'))}
def tap(q):
    for k in range(4):
        try:
            r=requests.post('https://gea.esac.esa.int/tap-server/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=150)
            if r.ok and r.text.startswith('source_id'):return list(csv.DictReader(io.StringIO(r.text)))
        except Exception:pass
    return []
def nb(ra,dec,r=75,g=19):
    L=[]
    for x in tap(f"SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{r/3600})) AND phot_g_mean_mag<{g}"):
        e=(float(x['ra'])-ra)*math.cos(math.radians(dec))*3600;n=(float(x['dec'])-dec)*3600;L.append((e,n,float(x['phot_g_mean_mag']),x))
    return L
for t in sys.argv[1:]:
    ra,dec=float(E[t]['ra']),float(E[t]['dec']);O={'main':[],'extra':[]};print('=====',t)
    for f in sorted(glob.glob(f'tp/{t}_s*_diff.npz')):
        s=int(f.split('_s')[-1].split('_')[0]);z=np.load(f);tp=[g for g in glob.glob(f'tp/tess*-s{s:04d}-{int(t):016d}-*_tp.fits')][0];h=fits.open(tp);w=WCS(h[2].header)
        med=z['med']-np.nanpercentile(z['med'],10);q0=C.fitc(med,np.full(med.shape,np.nanmax(med)*.01),float(z['x0']),float(z['y0']))
        for k,q in(('main',z['q1']),('extra',z['q2'])):
            a=w.all_pix2world(q[1]-(q0[1]-z['x0']),q[2]-(q0[2]-z['y0']),0);O[k].append(((float(a[0])-ra)*math.cos(math.radians(dec))*3600,(float(a[1])-dec)*3600))
        print('  sector',s,'star image itself off by %.2f, %.2f px'%(q0[1]-z['x0'],q0[2]-z['y0']),'| main %.0f" E %.0f" N'%O['main'][-1],'| extra %.0f" E %.0f" N'%O['extra'][-1])
    P={}
    for k,v in O.items():v=np.array(v);P[k]=np.median(v,0);print('  ',k,'median position %.1f" E, %.1f" N, scatter %.1f, %.1f'%(*P[k],*v.std(0)))
    L=nb(ra,dec);best=min(L,key=lambda l:math.hypot(l[0]-P['main'][0],l[1]-P['main'][1])) if L else None
    for e,n,g,x in sorted(L,key=lambda l:math.hypot(l[0]-P['main'][0],l[1]-P['main'][1]))[:6]:print('     Gaia star G %.2f at %.1f" E %.1f" N: %.1f" from main, %.1f" from extra | %s plx %s pm %s %s ruwe %s bp-rp %s'%(g,e,n,math.hypot(e-P['main'][0],n-P['main'][1]),math.hypot(e-P['extra'][0],n-P['extra'][1]),x['source_id'],x['parallax'][:6],x['pmra'][:6],x['pmdec'][:6],x['ruwe'][:5],x['bp_rp'][:5]))
