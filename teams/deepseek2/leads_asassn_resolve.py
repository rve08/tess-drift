import requests,json,time
for tic in ['238878215','76748236']:
    for url in [f'https://asassn-v3.ifa.hawaii.edu/v3/resolve?q=TIC%20{tic}', f'https://asassn-v3.ifa.hawaii.edu/v3/resolve?q={tic}']:
        try:
            r=requests.get(url,timeout=60); print(tic,url,r.status_code,len(r.text),r.text[:500])
            if r.status_code==200:
                try: print(r.json())
                except: pass
                break
        except Exception as e: print('ERR',e)
    time.sleep(1)
