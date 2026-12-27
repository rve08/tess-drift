from length_tap import *
import re
from concurrent.futures import ThreadPoolExecutor
stars={'136272989':'5887322645791811584','182835633':'5527430980754786048','412318976':'6060039395437002624'}
eb={r['source_id']:r for r in csv.DictReader(open(L/'eb.csv'))}
def err(tic,label,exc):
    with open('failed.csv','a',newline='') as h:csv.writer(h).writerow([tic,'','',label,str(exc)[:180]])
    print('fail',tic,label,str(exc)[:180],flush=True)
def ground():
    from obs_stars import resolve
    for tic,sid in stars.items():
        try:
            print(tic,resolve(dict(eb[sid],source_id='tic'+tic)),flush=True)
        except Exception as e:
            err(tic,'ASAS-SN',e)
            if '429' in str(e):break
def asas():
    for tic,sid in stars.items():
        d=Path('cache/tri')/tic;d.mkdir(exist_ok=True,parents=True)
        r=eb[sid];ra=float(r['ra']);dec=float(r['dec'])
        try:
            cat=d/'catalog.html'
            if not cat.exists():
                a=requests.post('https://www.astrouw.edu.pl/cgi-asas/asas_cat_input',data=dict(source='asas3',coo=f'{ra/15:.7f} {dec:.7f}',equinox='2000',nmin='4',box='30',submit='Search'),timeout=150)
                a.raise_for_status();cat.write_bytes(a.content)
            hits=[]
            for m in re.finditer(r'>(\d\d)(\d\d)(\d\d)([+-])(\d\d)(\d\d\.\d)</a>',cat.read_text(errors='replace')):
                h,mi,s,sign,de,mm=m.groups();u=m[0][1:-4]
                dist=3600*math.hypot((ra-15*(int(h)+int(mi)/60+int(s)/3600))*math.cos(math.radians(dec)),dec-float(sign+de)-float(sign+mm)/60)
                hits.append((dist,u))
            dist,u=min(hits)
            print(tic,dist,u,flush=True)
            if dist>15:raise ValueError('no match')
            (d/'asas_id.txt').write_text(u)
            if not (d/'asas3.txt').exists():
                a=requests.get('https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?'+u.replace('+','%2B')+',asas3',timeout=200);a.raise_for_status()
                if '#ra=' not in a.text:raise ValueError(a.text[:100])
                (d/'asas3.txt').write_bytes(a.content)
        except Exception as e:err(tic,'ASAS-3',e)
def gaia():
    from no_link import get
    for k,name in [('tri','EPOCH_PHOTOMETRY'),('tri_ast','EPOCH_ASTROMETRY')]:
        try:get(list(stars.values()),C/k,name)
        except Exception as e:
            for tic,s in stars.items():
                if not (C/k/(s+'.csv')).exists():err(tic,name,e)
            break
if __name__=='__main__':
    if 'gaia' in sys.argv:gaia()
    else:
        with ThreadPoolExecutor(2) as pool:list(pool.map(lambda f:f(),[asas,ground]))
