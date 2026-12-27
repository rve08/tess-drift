import requests
for base in ['https://vizier.cfa.harvard.edu/viz-bin/asu-tsv','https://vizier.u-strasbg.fr/viz-bin/asu-tsv']:
  for name,c in [('238878215','40.213721 -73.437168'),('76748236','140.749880 -45.962251')]:
    try:
      r=requests.get(base,params={'-source':'B/vsx/vsx','-c':c,'-c.rs':'10','-out':'*'},timeout=40)
      print(base.split('/')[2],name,r.status_code,len(r.text),r.text[:150].replace('\n',' '))
      if r.status_code==200 and len(r.text)>300 and '#' not in r.text[:10]: print(r.text[:800])
    except Exception as e: print('ERR',base,name,repr(e)[:80])
