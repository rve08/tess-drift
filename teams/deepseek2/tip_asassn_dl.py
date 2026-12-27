import requests,time,os
for tic in ['201634173','239649334','265274458','288623219','185615681','356787834']:
 r=requests.get('https://asassn-v3.ifa.hawaii.edu/v3/resolve',params={'q':'TIC '+tic},timeout=60); print(tic,r.status_code,r.text[:250])
 try:
  j=r.json(); cand=j.get('candidates',[]); 
  if len(cand):
   sid=cand[0]['star_id']; rr=requests.get(f'https://asassn-v3.ifa.hawaii.edu/v3/stars/{sid}/lc',params={'format':'csv','cols':'full'},timeout=120); print(' lc',sid,rr.status_code,len(rr.text)); open(f'teams/deepseek2/cache/tip/asassn_{tic}.csv','w',encoding='utf-8').write(rr.text)
 except Exception as e: print('err',e)
 time.sleep(1)
