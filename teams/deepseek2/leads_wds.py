import requests
for name,c in [('238878215','40.213721 -73.437168'),('76748236','140.749880 -45.962251')]:
 for cat in ['B/wds/wds','B/msc/msc']:
  try:
   r=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-source':cat,'-c':c,'-c.rs':'60','-out.all':'1'},timeout=60)
   lines=[l for l in r.text.splitlines() if l and not l.startswith('#') and not l.startswith('---') and not l.startswith(' ')]
   print(name,cat,r.status_code,'lines',len(lines)); 
   for l in lines[:6]: print(' ',l[:300])
  except Exception as e: print('ERR',name,cat,e)
