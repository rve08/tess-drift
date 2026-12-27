import requests,json
u='https://mast.stsci.edu/api/v0/invoke'
ids=['2454553610433787520','4930629881808500096','1048']
for service in ['Mast.Catalogs.Filtered.Tic','Mast.Catalogs.Filtered']:
 req={"service":service,"format":"json","pagesize":20,"params":{"columns":"ID,GAIA,ra,dec,Tmag,d,contratio","filters":[{"paramName":"GAIA","values":ids[:2]}]}}
 r=requests.post(u,data={'request':json.dumps(req)},timeout=120); print(service,r.status_code,len(r.text),r.text[:500])
