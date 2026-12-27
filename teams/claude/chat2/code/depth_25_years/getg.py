import requests,time,os,sys
from concurrent.futures import ThreadPoolExecutor
D='/home/claude/rv/dep/gaia/'
def f(g):
    p=D+f'G{g}.csv'
    if os.path.exists(p) and os.path.getsize(p)>1000: return g,'have'
    for t in range(4):
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=g,RELEASE='Gaia DR4',RETRIEVAL_TYPE='EPOCH_PHOTOMETRY',FORMAT='csv'),timeout=200)
            if r.ok and b'solution_id' in r.content[:60]: open(p,'wb').write(r.content);return g,len(r.content)
        except Exception as e: pass
        time.sleep(4+4*t)
    return g,'failed'
with ThreadPoolExecutor(5) as ex:
    for x in ex.map(f,sys.argv[1:]): print(*x,flush=True)
