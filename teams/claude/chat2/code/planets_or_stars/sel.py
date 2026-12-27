"""the 36 stars in Gaia DR4 and three random control stars for each"""
import sys,json,random;sys.path.insert(0,'/home/claude/rv/nh')
from atap import atap
T=json.load(open('/home/claude/rv/cbp/tic.json'));out={}
C='source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe,tentative_parallax_bias'
u=' OR '.join(f"1=CONTAINS(POINT(ra,dec),CIRCLE({t['ra']:.6f},{t['dec']:.6f},0.0012))" for t in T)
import concurrent.futures as cf
def cone(t):
    for _ in range(4):
        r=atap(f"SELECT {C} FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({t['ra']:.6f},{t['dec']:.6f},0.0012))")
        if isinstance(r,list): break
    g=[x for x in r if x['phot_g_mean_mag'] and abs(float(x['phot_g_mean_mag'])-t['GAIAmag'])<.5];return t,g[0] if g else None
def ctl(a):
    t,g=a
    if not g: return None
    m,c=float(g['phot_g_mean_mag']),float(g['bp_rp'] or .7)
    for _ in range(4):
        r=atap(f"SELECT {C} FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({t['ra']:.5f},{t['dec']:.5f},3.0)) AND 0=CONTAINS(POINT(ra,dec),CIRCLE({t['ra']:.5f},{t['dec']:.5f},0.3)) AND phot_g_mean_mag BETWEEN {m-.3} AND {m+.3} AND bp_rp BETWEEN {c-.3} AND {c+.3}")
        if isinstance(r,list): break
    random.seed(int(g['source_id'])%2**31);return r if isinstance(r,list) else []
with cf.ThreadPoolExecutor(4) as ex:
    A=list(ex.map(cone,T));B=list(ex.map(ctl,A))
for (t,g),c in zip(A,B):
    if not g: print(t['ID'],'NOT FOUND');continue
    random.seed(int(g['source_id'])%2**31);c=sorted(c or [],key=lambda x:x['source_id']);out[str(t['ID'])]=dict(gaia=g,pool=len(c),ctl=random.sample(c,min(3,len(c))),mass=t['mass'],teff=t['Teff'],ra=t['ra'],dec=t['dec'],G=float(g['phot_g_mean_mag']),tmag=t['Tmag']);print(t['ID'],g['source_id'],g['phot_g_mean_mag'][:6],g['ruwe'][:5],g['parallax'][:6],'pool',len(c))
json.dump(out,open('stars.json','w'))
