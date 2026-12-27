import json,requests,time,zipfile,io,os,csv,sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'claude')
from gaia4 import q
d=json.load(open('data/gaia_dr4_all.json'))['dr4']
F={r['tic']:r['class'] for f in('claude/flags.csv','claude/flags_extended.csv') for r in csv.DictReader(open(f))}
if not os.path.exists('data/rvn.csv'):
    s=q(f"SELECT source_id,rv_nb_transits,rvs_mag FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(map(str,d.values()))})",500);print(s[:200])
    if 'source_id' in s[:40]:open('data/rvn.csv','w').write(s)
N={}
if os.path.exists('data/rvn.csv'):
    for r in csv.DictReader(open('data/rvn.csv')):N[r['source_id']]=int(float(r['rv_nb_transits'] or 0))
L=[(t,str(s)) for t,s in d.items() if N.get(str(s),99)>=10 and not os.path.exists(f'data/rvs/{t}.csv')]
L.sort(key=lambda x:(F.get(x[0],'') not in('T','A'),x[0]))
print('stars',len(d),'with >=10 RVS transits',len(L),'flagged',sum(F.get(t,'') in('T','A') for t,_ in L),flush=True)
def get(b):
    for k in range(3):
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=','.join(s for _,s in b),RELEASE='Gaia DR4',RETRIEVAL_TYPE='EPOCH_PARAMETERS_RVS_SINGLE',FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=300)
            if r.ok and r.content[:2]==b'PK':
                z=zipfile.ZipFile(io.BytesIO(r.content));m={n.split('_')[-1][:-4]:n for n in z.namelist()}
                for t,s in b:open(f'data/rvs/{t}.csv','wb').write(z.read(m[s]) if s in m else b'')
                return
            e=f'{r.status_code} {r.content[:80]}'
        except Exception as x:e=str(x)[:80]
        time.sleep(5)
    print('FAILED',[t for t,_ in b],e,flush=True)
t0=time.time();B=[L[i:i+3] for i in range(0,len(L),3)]
with ThreadPoolExecutor(4) as p:
    for i,_ in enumerate(p.map(get,B)):
        if i%5==0:print(i,'/',len(B),round(time.time()-t0),'s',flush=True)
print('DONE',len(os.listdir('data/rvs')))
