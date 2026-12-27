import requests
for tic in ['238878215','76748236']:
    for q in [f'TIC {tic}', f'http://www.aavso.org/vsx/index.php?view=api.object&ident=TIC%20{tic}']:
        try:
            if q.startswith('http'):
                r=requests.get(q,timeout=60); print(tic,r.status_code,len(r.text),r.text[:300])
            else:
                r=requests.get('https://www.aavso.org/vsx/index.php',params={'view':'api.object','ident':q},timeout=60); print(tic,r.status_code,len(r.text),r.text[:300])
        except Exception as e: print('ERR',e)
