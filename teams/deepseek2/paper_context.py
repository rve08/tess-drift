import re
s=open('teams/deepseek2/cache/arxiv_2612.32025.html',encoding='utf-8').read()
i=s.find('2102510053312028928')
t=re.sub('<[^>]+>',' ',s[max(0,i-4000):i+5000]); t=re.sub(r'\s+',' ',t)
print(t.encode('ascii','replace').decode()[:6000])
