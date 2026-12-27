import json,os,requests,time
D='/home/claude/rv/ob/';S={q['key']:q for q in json.load(open(D+'list.json'))};T=json.load(open(D+'tic.json'));W=['313490382','155891372','291633809','182835633','448077444','163559588','136272989','411135282','412318976','149812114'];n=0
for k in [k for w in W for k in S if T.get(k) and T[k]['tic']==w]:
    s=S[k];f=D+f'sn/{k}.csv'
    if os.path.exists(f) and os.path.getsize(f)>2000: continue
    try:
        r=requests.get('https://asassn-v3.ifa.hawaii.edu/v3/stars/cone',params=dict(ra=s['ra'],dec=s['dec'],r=15),timeout=90);n+=1
        if r.status_code==429: print('limit');break
        A=r.json().get('rows') or []
        if not A: print(T[k]['tic'],'not there',r.status_code);continue
        a=min(A,key=lambda x:x.get('sep_arcsec',9));q=requests.get(f"https://asassn-v3.ifa.hawaii.edu/v3/stars/{a['star_id']}/lc",params=dict(format='csv'),timeout=240);n+=1
        if q.ok: open(f,'w').write(q.text)
        print(T[k]['tic'],q.status_code,len(q.text),a.get('mag'),round(a.get('sep_arcsec',9),1),a.get('n_epochs_g'),a.get('n_epochs_V'),flush=True)
    except Exception as e: print(k,repr(e)[:120],flush=True)
    time.sleep(1)
print('requests',n)
