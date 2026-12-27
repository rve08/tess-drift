import requests,time
for tic in ['39293717','401771087']:
 r=requests.get('https://asassn-v3.ifa.hawaii.edu/v3/resolve',params={'q':'TIC '+tic},timeout=60); print(tic,r.status_code,r.text[:200])
 try:
  j=r.json(); c=j.get('candidates',[])
  if c:
   sid=c[0]['star_id']; rr=requests.get(f'https://asassn-v3.ifa.hawaii.edu/v3/stars/{sid}/lc',params={'format':'csv','cols':'full'},timeout=120); print('lc',len(rr.text)); open(f'teams/deepseek2/cache/tip/asassn_{tic}.csv','w',encoding='utf-8').write(rr.text)
 except Exception as e: print(e)
 time.sleep(1)
