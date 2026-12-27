import re
s=open('teams/deepseek2/cache/v498_southworth2022.html',encoding='utf-8').read(); t=re.sub('<[^>]+>',' ',s); t=re.sub(r'\s+',' ',t)
for kw in ['third light','light contribution','Light contribution','fractional light','luminosity ratio','masses of']:
    print('KW',kw,[m.start() for m in re.finditer(kw,t,flags=re.I)][:5])
for m in list(re.finditer('third light',t,flags=re.I))[:8]:
    print('---',m.start(),t[max(0,m.start()-350):m.start()+450].encode('ascii','replace').decode())
