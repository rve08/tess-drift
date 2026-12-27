import requests,time
for tic,sid in [('238878215',91989388),('76748236',108911891)]:
    url=f'https://asassn-v3.ifa.hawaii.edu/v3/stars/{sid}/lc'
    for params in [{'format':'csv','cols':'full'}]:
        r=requests.get(url,params=params,timeout=180); print(tic,r.status_code,len(r.text),r.text[:300])
        if r.status_code==200 and len(r.text)>100:
            open(f'teams/deepseek2/cache/leads/asassn_{tic}.csv','w',encoding='utf-8').write(r.text)
    time.sleep(2)
