# ASAS-SN light (V and g) through Sky Patrol V3, one star at a time
import sys,csv,json,os,time,requests
S={r['tic']:r for r in csv.DictReader(open('nob/stars.csv'))};os.makedirs('nob/as',exist_ok=True);B='https://asassn-v3.ifa.hawaii.edu/v3/stars/'
for t in sys.argv[1:]:
    f=f'nob/as/{t}.csv'
    if os.path.exists(f):continue
    for k in range(4):
        try:
            r=requests.get(B+'cone',params=dict(ra=S[t]['ra'],dec=S[t]['dec'],r=15),timeout=90);j=r.json();L=j if isinstance(j,list) else j.get('rows') or j.get('results') or j.get('stars') or []
            if not L:print(t,'not in ASAS-SN',str(j)[:150],flush=True);break
            sid=L[0].get('star_id') or L[0].get('asas_sn_id') or L[0].get('id');q=requests.get(f'{B}{sid}/lc',params=dict(format='csv'),timeout=240)
            if q.status_code==200 and len(q.text)>500:open(f,'w').write(q.text);json.dump(L,open(f'nob/as/{t}.json','w'));print(t,len(L),'stars in 15 arcsec',len(q.text.splitlines()),'lines',flush=True);break
            print(t,q.status_code,q.text[:100],flush=True)
        except Exception as e:print(t,repr(e)[:120],flush=True)
        time.sleep(5)
