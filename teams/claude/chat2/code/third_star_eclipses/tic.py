import json,os,sys,time,concurrent.futures as cf
sys.path.insert(0,'/home/claude/rv/dep')
from tess2 import mast,js
G=json.load(open('groups.json'));R={}
for k in 'ENF':
    for r in G[k]: R.setdefault(r['source_id'],(float(r['ra']),float(r['dec']),float(r['phot_g_mean_mag']),k))
T=json.load(open('tic.json')) if os.path.exists('tic.json') else {}
import random;random.seed(5)
E=[s for s in R if R[s][3] in 'EN'];F=[s for s in R if R[s][3]=='F'];random.shuffle(F);L=[s for s in E+F if s not in T];print(len(L),flush=True)
def one(s):
    ra,dec,G_,_=R[s]
    try:
        d=None
        for k in range(4):
            try: d=mast('Mast.Catalogs.Tic.Cone',{'ra':ra,'dec':dec,'radius':.0014})['data'];break
            except Exception: time.sleep(2+3*k)
        if d is None: return s,None
        d=[x for x in d if x.get('Tmag') and abs(x['Tmag']-G_)<1.7]
        if not d: return s,dict(tic='',Tmag=99.,sec=[])
        x=min(d,key=lambda x:x.get('dstArcSec') or 9);se=sorted({int(r['sector']) for r in js('https://mast.stsci.edu/tesscut/api/v0.1/sector?ra=%.5f&dec=%.5f'%(ra,dec))['results'] if int(r['sector'])<200})
        return s,dict(tic=str(x['ID']),Tmag=x['Tmag'],sec=se,Teff=x.get('Teff'),rad=x.get('rad'),mass=x.get('mass'))
    except Exception as e: return s,None
with cf.ThreadPoolExecutor(6) as ex:
    for i,(s,v) in enumerate(ex.map(one,L)):
        if v is not None: T[s]=v
        if i%200==0: json.dump(T,open('tic.json','w'));print(i,flush=True)
json.dump(T,open('tic.json','w'));print('END',len(T))
