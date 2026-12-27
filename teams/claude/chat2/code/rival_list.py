# Collect every Zenodo record that could overlap (Gaia DR4 + triples / timing / velocities), list its files
import requests,json,time,sys
Q=['title:(triple OR triples OR tertiary OR "eclipse timing" OR "third body" OR hierarchical) AND "Gaia DR4"',
   '"Gaia DR4" AND "eclipsing" AND (triple OR tertiary OR "outer orbit" OR "third star")',
   '"Gaia DR4" AND ("epoch radial velocities" OR "epoch RV" OR "epoch velocities") AND (triple OR eclipsing OR tertiary)',
   '"TESS" AND "eclipse timing" AND (triple OR tertiary OR "third body")',
   '"light-travel time" AND (Gaia OR TESS) AND (triple OR tertiary)',
   'creators.name:Flanagan AND Gaia','creators.name:(Boubee OR Boubée) AND Gaia','creators.name:Tsybin','creators.name:Taubenheim AND Gaia','creators.name:(Ceballos OR Rastello)']
R={}
for q in Q:
    for page in range(1,9):
        for a in range(5):
            try:
                r=requests.get('https://zenodo.org/api/records',params=dict(q=q,size=25,page=page,sort='mostrecent'),timeout=60)
                if r.ok: break
            except requests.RequestException as e: pass
            time.sleep(4+4*a)
        else: print('gave up',q[:60],page);break
        h=r.json()['hits']
        for x in h['hits']:
            if x['metadata'].get('publication_date','')>='2026-11-01': R[x['id']]=dict(date=x['metadata']['publication_date'],title=x['metadata']['title'],who=[c['name'] for c in x['metadata'].get('creators',[])][:3],files=[(f['key'],f['size'],f['links']['self']) for f in x.get('files',[])],doi=x.get('doi'),q=q[:40])
        if page*25>=h['total'] or not h['hits'] or min(x['metadata'].get('publication_date','9') for x in h['hits'])<'2026-06': break
        time.sleep(.5)
    print(q[:70],'->',h['total'],'kept so far',len(R),flush=True)
json.dump(R,open('zen.json','w'),indent=0)
for i,x in sorted(R.items(),key=lambda t:t[1]['date']): print(i,x['date'],x['who'][:1],x['title'][:110],'| files',len(x['files']),round(sum(f[1] for f in x['files'])/1e6,1),'MB')
