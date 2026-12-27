import requests
for tic,c in [('249892331','38.450178 53.535560'),('143603179','284.963662 -47.196586')]:
 r=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-source':'B/vsx/vsx','-c':c,'-c.rs':'60','-out':'Name,Type,Period,max,min'},timeout=60)
 print('\n===',tic); print('\n'.join(r.text.splitlines()[-8:]))
