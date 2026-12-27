import requests, pathlib, time
OUT=pathlib.Path(__file__).resolve().parent/'cache'/'contact_weight'
RA,DEC=86.38077004716996,58.989389265345146
hosts=['https://vizier.cds.unistra.fr/viz-bin/asu-tsv','https://vizier.cfa.harvard.edu/viz-bin/asu-tsv','https://vizier.u-strasbg.fr/viz-bin/asu-tsv','https://vizier.nao.ac.jp/viz-bin/asu-tsv']
for host in hosts:
    for name,src in [('twomass','II/246/out'),('wise','II/328/allwise')]:
        dest=OUT/f'{name}_direct.tsv'
        if dest.exists() and dest.stat().st_size>200 and name=='twomass':
            print('cached',name); continue
        try:
            t=time.time(); r=requests.get(host,params={'-source':src,'-c':f'{RA} {DEC}','-c.rm':'5','-out.all':'1'},timeout=(6,20))
            print(host.split('/')[2],name,r.status_code,len(r.content),round(time.time()-t,1),r.text[:120].replace('\n',' | '),flush=True)
            if r.status_code==200 and len(r.content)>500 and b'#RESOURCE' in r.content[:150]:
                dest.write_bytes(r.content)
        except Exception as e: print(host.split('/')[2],name,type(e).__name__,flush=True)
