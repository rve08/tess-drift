import requests
for name,c in [('238878215','40.213721 -73.437168'),('76748236','140.749880 -45.962251')]:
 r=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-source':'B/vsx/vsx','-c':c,'-c.rs':'10','-out':'*'},timeout=60)
 lines=r.text.splitlines(); print('\n===',name); print('\n'.join(lines[-30:])[:3000])
