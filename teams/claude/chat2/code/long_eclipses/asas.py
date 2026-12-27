import requests,sys,os,json,time,io,csv,concurrent.futures as cf
D='/home/claude/rv/le/as/';os.makedirs(D,exist_ok=True)
def one(a):
    k,ra,de=a;f=f'{D}{k}.csv'
    if os.path.exists(f) and os.path.getsize(f)>500: return k,'have'
    e=''
    for i in range(4):
        try:
            r=requests.get('https://asassn-v3.ifa.hawaii.edu/v3/stars/cone',params=dict(ra=ra,dec=de,r=15),timeout=90)
            j=r.json();L=j if isinstance(j,list) else j.get('rows') or j.get('stars') or j.get('data') or j.get('results') or [];json.dump(j,open(f'{D}{k}.json','w'))
            if not L: return k,'no star '+r.text[:120]
            s=L[0];sid=s.get('star_id') or s.get('asas_sn_id') or s.get('id');q=requests.get(f'https://asassn-v3.ifa.hawaii.edu/v3/stars/{sid}/lc',params=dict(format='csv'),timeout=180)
            if q.ok and len(q.content)>300: open(f,'wb').write(q.content);return k,sid,len(q.content)
            e=str(q.status_code)
        except Exception as x: e=repr(x)[:100]
        time.sleep(5+5*i)
    return k,'FAILED '+e
A=json.load(open(sys.argv[1]))
with cf.ThreadPoolExecutor(4) as ex:
    for x in ex.map(one,A): print(x,flush=True)
