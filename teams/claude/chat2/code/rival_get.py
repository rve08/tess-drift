# download every plausible record's files (<45 MB each) into its own folder; nothing is executed or extracted to disk
import json,os,requests,time,re
from concurrent.futures import ThreadPoolExecutor
R=json.load(open('zen.json'))
skip=re.compile(r'Rabies|Consumption|HIV|Steam|pension|sensilla|heat islands|livestock|MACE|Energy \(Section|collision models|Cosmic Ray|Household',re.I)
J=[]
for i,x in R.items():
    if skip.search(x['title']): continue
    for k,s,u in x['files']:
        if s<45e6: J.append((i,k,s,u))
print(len(J),'files',round(sum(j[2] for j in J)/1e6),'MB',flush=True)
def g(j):
    i,k,s,u=j;d='z/'+i;os.makedirs(d,exist_ok=True);f=d+'/'+re.sub(r'[^A-Za-z0-9._-]','_',k)
    if os.path.exists(f) and os.path.getsize(f)==s: return 1
    for a in range(6):
        try:
            r=requests.get(u,timeout=120)
            if r.ok and len(r.content)==s: open(f,'wb').write(r.content);return 1
            if r.status_code==429: time.sleep(20)
        except requests.RequestException: pass
        time.sleep(3+4*a)
    print('FAILED',i,k,flush=True);return 0
with ThreadPoolExecutor(4) as ex: ok=sum(ex.map(g,J))
print('done',ok,'of',len(J))
