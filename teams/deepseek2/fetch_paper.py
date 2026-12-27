import requests,re
u='https://arxiv.org/html/2612.32025v1'
r=requests.get(u,timeout=120); print(r.status_code,len(r.text)); open('teams/deepseek2/cache/arxiv_2612.32025.html','w',encoding='utf-8').write(r.text)
for key in ['158631654','6936699','2102510053312028928']:
    i=r.text.find(key); print('KEY',key,'at',i)
    if i>=0: print(re.sub('<[^>]+>',' ',r.text[max(0,i-1500):i+2000])[:3500])
