import sys,json;sys.path.insert(0,'code')
from lc_get import *
m={int(k):v for k,v in json.load(open('data/sector_names.json')).items()};T=int(sys.argv[1])
def t_(s):
    if os.path.exists(f'lc4/{T}_{s}.npz'):return s
    u=f'mast:TESS/product/tess{m[s][0]}-s{s:04d}-{T:016d}-{m[s][1]}-s_lc.fits'
    for k in range(3):
        try:
            r=S.head('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':u},timeout=60,allow_redirects=True)
            if r.status_code==200:return s if one((T,s,u)) else None
            if r.status_code in(404,400,401,403):return None
        except Exception:time.sleep(3)
with ThreadPoolExecutor(3) as p:print(T,'sectors',[s for s in p.map(t_,sorted(m)) if s])
