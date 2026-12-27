import re
s=open('teams/deepseek2/cache/v498_southworth2022.html',encoding='utf-8').read(); t=re.sub('<[^>]+>',' ',s); t=re.sub(r'\s+',' ',t)
for a,b in [(23000,29500),(7000,8000)]:
    print('==========') ; print(t[a:b].encode('ascii','replace').decode())
