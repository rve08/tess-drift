import requests,json,time,os,sys
D='/home/claude/rv/sp/';L={c['gaia_dr4']:c for f in('list3.json','ctl3.json') for c in json.load(open(D+f))};n=0
for g in sys.argv[1:]:
    s=L[g];f=D+f"sn/{g}.csv"
    if os.path.exists(f) and os.path.getsize(f)>2000: print(g,'have');continue
    try:
        r=requests.get('https://asassn-v3.ifa.hawaii.edu/v3/stars/cone',params=dict(ra=s['ra'],dec=s['dec'],r=15),timeout=90);n+=1
        if not r.ok: print(g,'cone',r.status_code,r.text[:150],flush=True)
        if r.status_code==429: break
        j=r.json();A=j.get('rows') or j.get('results') or []
        if not A: print(g,'not there',flush=True);continue
        a=min(A,key=lambda x:x.get('sep_arcsec',9));sid=a.get('star_id') or a.get('asas_sn_id') or a.get('id');q=requests.get(f'https://asassn-v3.ifa.hawaii.edu/v3/stars/{sid}/lc',params=dict(format='csv'),timeout=240);n+=1
        if q.ok: open(f,'w').write(q.text)
        print(g,q.status_code,len(q.text),a.get('mag'),a.get('sep_arcsec'),{k:v for k,v in q.headers.items() if 'imit' in k},flush=True)
        if q.status_code==429: break
    except Exception as e: print(g,repr(e)[:120],flush=True)
    time.sleep(1)
print('requests',n)
