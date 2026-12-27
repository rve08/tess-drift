import re
s=open('teams/deepseek2/cache/arxiv_2612.32025.html',encoding='utf-8').read(); t=re.sub('<[^>]+>',' ',s); t=re.sub(r'\s+',' ',t)
for kw in ['mass','dark','white dwarf','luminosity','Table B.1','light-time','light travel']:
    idxs=[m.start() for m in re.finditer(kw,t,flags=re.I)]
    print(kw,len(idxs))
    for j in idxs[:3]:
        print('  ',t[max(0,j-150):j+220].encode('ascii','replace').decode())
