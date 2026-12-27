import json,glob,csv,numpy as np
from collections import Counter
from dates import g
R=[];[R.extend(json.load(open(f))) for f in glob.glob('q1/*.json')];print(len(R),'rows',len({r['source_id'] for r in R}),'stars')
print(Counter(r['solution_type'] for r in R).most_common(12))
LE={x.split(',')[0] for x in open('/mnt/user-data/outputs/chat2/long_eclipses.csv')}|{y for x in csv.DictReader(open('/mnt/user-data/outputs/chat2/long_eclipses.csv')) for y in x.values() if len(y)>15 and y.isdigit()}
R=[r for r in R if r['source_id'] not in LE];print('without the long eclipsers',len({r['source_id'] for r in R}))
E=[];F=[];N=[]
for r in R:
    i,s=g(r['inclination']),g(r['inclination_error']);P=g(r['period'])
    if i==i and r['solution_type'][:3] not in('Ecl','SB1','SB2'):
        d=abs(i-90)
        if s<=10 and d<=1.5*s+1: E.append(r)
        elif s<=5 and d>=20: F.append(r)
    elif r['solution_type'][:3] in('SB1','SB2','Non') : N.append(r)
for nm,L in(('EDGE',E),('FAR',F),('NO TILT',N)): 
    P=np.array([g(r['period']) for r in L]);G=np.array([g(r['phot_g_mean_mag']) for r in L]);print(nm,len(L),'stars',len({r['source_id'] for r in L}),'lap pct',np.percentile(P,[5,25,50,75,95]).round(),'G<13.5',np.sum(G<13.5),Counter(r['solution_type'] for r in L).most_common(5),'pair lap med',np.median([1/g(r['frequency']) for r in L]).round(2))
json.dump(dict(E=E,F=F,N=N),open('groups.json','w'))
