"""ASAS-SN (2 requests per star) and Gaia DR4 single brightness for the best ten"""
import json,os,requests,time,sys
D='/home/claude/rv/dep/';S={q['key']:q for q in json.load(open(D+'stars.json'))}
K=['G4533913957533027328','G6064520386343724032','G6054925704310074112','G3411497990709162624','G5332955102162460544','G4321738724821613824','G5615836663438325632','A110401-5936.2','G3028014688866810880','G5543427431838493440']
n=0
for k in K:
    s=S[k];f=D+f'sn/{k}.csv'
    if os.path.exists(f) and os.path.getsize(f)>2000: continue
    try:
        r=requests.get('https://asassn-v3.ifa.hawaii.edu/v3/stars/cone',params=dict(ra=s['ra'],dec=s['dec'],r=15),timeout=90);n+=1
        if r.status_code==429: print('limit');break
        j=r.json();A=j.get('rows') or []
        if not A: print(k,'not there',r.status_code);continue
        a=min(A,key=lambda x:x.get('sep_arcsec',9));q=requests.get(f"https://asassn-v3.ifa.hawaii.edu/v3/stars/{a['star_id']}/lc",params=dict(format='csv'),timeout=240);n+=1
        if q.ok: open(f,'w').write(q.text)
        print(k,q.status_code,len(q.text),a.get('mag'),round(a.get('sep_arcsec',9),1),a.get('n_epochs_g'),a.get('n_epochs_V'),flush=True)
    except Exception as e: print(k,repr(e)[:120],flush=True)
    time.sleep(1)
print('ASAS-SN requests',n)
ids={k:S[k].get('gaia') for k in K}
ids['A110401-5936.2']='5338514439107686144'
extra={'G5336166260239050752':'5336166260239050752'}
for k,g in {**ids,**extra}.items():
    f=D+f'gaia/{k}.csv'
    if os.path.exists(f) and os.path.getsize(f)>1000: continue
    for t in range(4):
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=g,RELEASE='Gaia DR4',RETRIEVAL_TYPE='EPOCH_PHOTOMETRY',FORMAT='csv'),timeout=200)
            if r.ok and b'solution_id' in r.content[:60]: open(f,'wb').write(r.content);print(k,g,len(r.content),flush=True);break
            print(k,r.status_code,r.content[:80],flush=True)
        except Exception as e: print(k,repr(e)[:90],flush=True)
        time.sleep(4+4*t)
