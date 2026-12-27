"""all TESS sectors of the 150 pairs, by file name"""
import sys;sys.path.insert(0,'/home/claude/rv/dep')
import tess2,json,os
from tess2 import *
D='/home/claude/rv/ob/';S=json.load(open(D+'list.json'));F=D+'tic.json';T=json.load(open(F)) if os.path.exists(F) else {}
def one(s):
    k0=s['key'];d=D+'lc/'+k0+'/';os.makedirs(d,exist_ok=True)
    try:
        if not T.get(k0):
            q=mast('Mast.Catalogs.Tic.Cone',{'ra':s['ra'],'dec':s['dec'],'radius':.003})['data'];c=[x for x in q if x.get('GAIAmag') and abs(x['GAIAmag']-s['G'])<.8]
            if not c: T[k0]=None;return k0,'no TIC'
            x=min(c,key=lambda x:x['dstArcSec']);T[k0]=dict(tic=str(x['ID']),sep=x['dstArcSec'],Tmag=x['Tmag'],Vmag=x.get('Vmag'),teff=x.get('Teff'),ra=x['ra'],dec=x['dec'],near=[(round(y['dstArcSec'],1),y['Tmag']) for y in q if y['ID']!=x['ID'] and y.get('Tmag')][:15])
        x=T[k0];x['all']=x.get('all') or sorted({int(r['sector']) for r in js('https://mast.stsci.edu/tesscut/api/v0.1/sector?ra=%.5f&dec=%.5f'%(x['ra'],x['dec']))['results'] if int(r['sector'])<200});n=0
        for se in x['all']:
            for p,u in names(x['tic'],se):
                if grab(u,d+f's{se:04d}_{p}.fits'): n+=1;break
        return k0,x['tic'],n,len(x['all'])
    except Exception as e: return k0,'ERR',repr(e)[:100]
if __name__=='__main__':
    with cf.ThreadPoolExecutor(4) as p:
        for r in p.map(one,S): print(*r,flush=True)
    json.dump(T,open(F,'w'));print('END')
