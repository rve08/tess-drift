import requests,re
r=requests.get('https://arxiv.org/html/2201.02516v1',timeout=120); print(r.status_code,len(r.text)); open('teams/deepseek2/cache/v498_southworth2022.html','w',encoding='utf-8').write(r.text)
t=re.sub('<[^>]+>',' ',r.text); t=re.sub(r'\s+',' ',t)
for kw in ['3.48','1.44','ephemeris','245','BJD','TESS']:
    print('KW',kw, [m.start() for m in re.finditer(kw,t)][:5])
i=t.find('ephemeris'); print(t[i-1000:i+2500].encode('ascii','replace').decode())
