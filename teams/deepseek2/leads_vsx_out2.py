import requests,re
for name,c in [('238878215','40.213721 -73.437168'),('76748236','140.749880 -45.962251')]:
 r=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-source':'B/vsx/vsx','-c':c,'-c.rs':'60','-out':'Name,Type,Period,max,min'},timeout=60)
 print('\n===',name,r.status_code,len(r.text));
 for l in r.text.splitlines():
  if l and not l.startswith('#') and not l.startswith('---'): print(l[:300])
