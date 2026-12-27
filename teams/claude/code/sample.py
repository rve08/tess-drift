import json,random,csv
from astropy.coordinates import SkyCoord
import astropy.units as u
D=[d for d in json.load(open('/home/claude/tess/details.json')) if 'P' in d]
g=[]
for d in D:
    b=SkyCoord(d['ra']*u.deg,d['dec']*u.deg).barycentrictrueecliptic.lat.deg; d['elat']=round(b,2)
    if d['nsig']==1 and .7<d['P']<12 and d['tmag']<12.5 and b<78: g.append(d)
g.sort(key=lambda d:d['tic']);random.Random(20261224).shuffle(g)
print(len(g),'eligible; south zone',sum(d['elat']<-78 for d in g))
for name,L in(('pilot',g[:100]),('all_eligible',g)):
    w=csv.writer(open(f'data/{name}.csv','w'));w.writerow('tic ra dec elat tmag t0_btjd period_d morph n_sectors'.split())
    for d in L:w.writerow([d['tic'],d['ra'],d['dec'],d['elat'],d['tmag'],d['t0'],d['P'],d['morph'],len(d['sectors'])])
