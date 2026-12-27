import sys,json,time,urllib.request,csv
sys.path.insert(0,'.')
from data import cat
B='https://asassn-v3.ifa.hawaii.edu/v3'
def get(u):
    for k in range(4):
        try:return json.load(urllib.request.urlopen(u,timeout=60))
        except Exception as x:
            if k==3:return {'error':repr(x)[:120]}
            time.sleep(5)
out={}
for tic in sys.argv[1:]:
    c=cat[tic];d=get(f"{B}/stars/cone?ra={c['ra']}&dec={c['dec']}&r=5");time.sleep(2.2)
    L=[v for v in d.values() if isinstance(v,list)];s=L[0][0] if L and L[0] else None
    if not s:print(tic,'not in ASAS-SN catalogue',str(d)[:150]);out[tic]=None;continue
    g=get(f"{B}/stars/{s['star_id']}/gaia");time.sleep(2.2);u=g.get('summary',{});out[tic]=dict(star_id=s['star_id'],source_id=g.get('source_id'),**u)
    print(tic,s['star_id'],g.get('source_id'),'sep %.2f'%s['sep_arcsec'],'G',u.get('g_mean'),'plx',u.get('parallax'),'RUWE',u.get('ruwe'),'RV',u.get('rv'),'Teff',(u.get('teff') or {}).get('value'),'multiplicity',json.dumps(u.get('multiplicity')))
json.dump(out,open('gaia_info.json','w'))
